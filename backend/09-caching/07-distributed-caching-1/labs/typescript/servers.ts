import pg from "pg";
import type { createClient } from "redis";

type Redis = ReturnType<typeof createClient>;

// A cache inside one server's memory: a Map with an expiry on each entry. No network, but only this server sees it.
export class LocalCache {
  entries = new Map<string, { value: string; until: number }>();
  get(key: string) {
    const e = this.entries.get(key);
    if (!e || e.until < Date.now()) return null;
    return e.value;
  }
  set(key: string, value: string, ttlMs: number) { this.entries.set(key, { value, until: Date.now() + ttlMs }); }
  delete(key: string) { this.entries.delete(key); }
}

// One API server. `local` turns on its in-memory cache, `shared` the Redis cache behind it.
// Reads try local, then Redis, then the database, filling each on the way back.
export class ApiServer {
  db: pg.Pool;
  r: Redis;
  local: LocalCache | null;
  shared: boolean;
  localTtlMs: number;
  redisGets = 0;
  dbQueries = 0;
  constructor(db: pg.Pool, r: Redis, opts: { local: boolean; shared: boolean; localTtlMs?: number }) {
    this.db = db;
    this.r = r;
    this.local = opts.local ? new LocalCache() : null;
    this.shared = opts.shared;
    this.localTtlMs = opts.localTtlMs ?? 60_000;
  }

  async price(dish: string): Promise<number> {
    const key = `price:${dish}`;
    const mine = this.local?.get(key);
    if (mine) return Number(mine);
    if (this.shared) {
      this.redisGets++;
      const cached = await this.r.get(key);
      if (cached) { this.local?.set(key, cached, this.localTtlMs); return Number(cached); }
    }
    this.dbQueries++;
    const { rows } = await this.db.query("SELECT price_kobo FROM dishes WHERE dish = $1", [dish]);
    const value = String(rows[0].price_kobo);
    if (this.shared) await this.r.set(key, value, { expiration: { type: "EX", value: 3600 } });
    this.local?.set(key, value, this.localTtlMs);
    return rows[0].price_kobo;
  }

  // Change the price, clear the shared copy and this server's own, and tell every other server to clear theirs.
  async setPrice(dish: string, priceKobo: number) {
    const key = `price:${dish}`;
    await this.db.query("UPDATE dishes SET price_kobo = $2 WHERE dish = $1", [dish, priceKobo]);
    if (this.shared) await this.r.del(key);
    this.local?.delete(key);
    await this.r.publish("invalidate", key);
  }

  // Listen on a separate connection (a subscribed connection can't send other commands).
  async listen(subscriber: Redis) {
    await subscriber.subscribe("invalidate", (key) => this.local?.delete(key));
  }
}
