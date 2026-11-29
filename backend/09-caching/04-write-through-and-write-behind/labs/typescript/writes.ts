import pg from "pg";
import type { createClient } from "redis";

type Redis = ReturnType<typeof createClient>;

// One dish's price, read through the cache. Writes go to the database, then the cache is updated or cleared.
export class Prices {
  db: pg.Pool;
  r: Redis;
  queries = 0;
  constructor(db: pg.Pool, r: Redis) {
    this.db = db;
    this.r = r;
  }

  async get(dish: string): Promise<number> {
    const cached = await this.r.get(`price:${dish}`);
    if (cached) return Number(cached);
    this.queries++;
    const { rows } = await this.db.query("SELECT price_kobo FROM dishes WHERE dish = $1", [dish]);
    await this.r.set(`price:${dish}`, String(rows[0].price_kobo), { expiration: { type: "EX", value: 3600 } });
    return rows[0].price_kobo;
  }

  // Cache-aside's write: change the database, delete the copy. The next read misses and loads it.
  async setAndDelete(dish: string, priceKobo: number) {
    await this.db.query("UPDATE dishes SET price_kobo = $2 WHERE dish = $1", [dish, priceKobo]);
    await this.r.del(`price:${dish}`);
  }

  // Write-through: change the database, then write the new value into the cache. The next read hits.
  async setThrough(dish: string, priceKobo: number) {
    await this.db.query("UPDATE dishes SET price_kobo = $2 WHERE dish = $1", [dish, priceKobo]);
    await this.r.set(`price:${dish}`, String(priceKobo), { expiration: { type: "EX", value: 3600 } });
  }
}

// Write-behind: views are counted in Redis, and written to the database in batches.
// Fast, and the database sees a handful of writes instead of one per view. Anything not yet flushed
// lives only in Redis, so if Redis loses it, it's gone.
export class ViewCounter {
  db: pg.Pool;
  r: Redis;
  writes = 0;
  constructor(db: pg.Pool, r: Redis) {
    this.db = db;
    this.r = r;
  }

  async record(dish: string) {
    await this.r.hIncrBy("views:pending", dish, 1);
  }

  async flush() {
    // Take the pending counts and clear them in one step, so a view recorded meanwhile isn't lost.
    const [pending] = await this.r.multi().hGetAll("views:pending").del("views:pending").exec() as any;
    const dishes = Object.keys(pending);
    if (dishes.length === 0) return 0;
    this.writes++;
    await this.db.query(
      `UPDATE dish_views v SET views = v.views + p.n
       FROM unnest($1::text[], $2::bigint[]) AS p (dish, n) WHERE v.dish = p.dish`,
      [dishes, dishes.map((d) => pending[d])]);
    return dishes.length;
  }
}
