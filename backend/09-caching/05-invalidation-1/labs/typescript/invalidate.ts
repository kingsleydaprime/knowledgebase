import pg from "pg";
import type { createClient } from "redis";

type Redis = ReturnType<typeof createClient>;
type Row = { price_kobo: number; version: number };

// A dish's price, cached with cache-aside and cleared on every write.
// `between` lets the lab pause a reader after it has read the database but before it fills the cache:
// exactly the gap where the race happens.
export class PriceCache {
  db: pg.Pool;
  r: Redis;
  ttlSeconds: number;
  constructor(db: pg.Pool, r: Redis, ttlSeconds: number) {
    this.db = db;
    this.r = r;
    this.ttlSeconds = ttlSeconds;
  }

  async read(dish: string, between?: () => Promise<void>): Promise<number> {
    const cached = await this.r.get(`price:${dish}`);
    if (cached) return JSON.parse(cached).price_kobo;
    const { rows } = await this.db.query("SELECT price_kobo, version FROM dishes WHERE dish = $1", [dish]);
    if (between) await between();
    await this.fill(dish, rows[0]);
    return rows[0].price_kobo;
  }

  async fill(dish: string, row: Row) {
    await this.r.set(`price:${dish}`, JSON.stringify(row), { expiration: { type: "EX", value: this.ttlSeconds } });
  }

  // Change the database first, then delete the copy, after the change is committed.
  async write(dish: string, priceKobo: number): Promise<Row> {
    const { rows } = await this.db.query(
      "UPDATE dishes SET price_kobo = $2, version = version + 1 WHERE dish = $1 RETURNING price_kobo, version",
      [dish, priceKobo]);
    await this.r.del(`price:${dish}`);
    return rows[0];
  }

  // The same, plus a second delete a moment later, to clear a stale copy a slow reader put back.
  async writeAndDeleteAgain(dish: string, priceKobo: number, afterMs: number) {
    const row = await this.write(dish, priceKobo);
    await new Promise((z) => setTimeout(z, afterMs));
    await this.r.del(`price:${dish}`);
    return row;
  }
}

// Only store a copy if it's newer than the one already there. Redis runs the whole script as one step,
// so nothing can slip in between the check and the write.
const FILL_IF_NEWER = `
  local current = redis.call('GET', KEYS[1])
  if current and cjson.decode(current).version >= tonumber(ARGV[1]) then return 0 end
  redis.call('SET', KEYS[1], ARGV[2], 'EX', ARGV[3])
  return 1`;

// Writers put the new version in the cache instead of deleting, through the same check,
// so a slow reader's older copy is refused.
export class VersionedPriceCache extends PriceCache {
  async fill(dish: string, row: Row) {
    await this.r.eval(FILL_IF_NEWER, {
      keys: [`price:${dish}`],
      arguments: [String(row.version), JSON.stringify(row), String(this.ttlSeconds)],
    });
  }

  async write(dish: string, priceKobo: number): Promise<Row> {
    const { rows } = await this.db.query(
      "UPDATE dishes SET price_kobo = $2, version = version + 1 WHERE dish = $1 RETURNING price_kobo, version",
      [dish, priceKobo]);
    await this.fill(dish, rows[0]);
    return rows[0];
  }
}
