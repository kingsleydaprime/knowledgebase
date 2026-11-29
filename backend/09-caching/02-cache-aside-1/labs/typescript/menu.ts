import pg from "pg";
import type { createClient } from "redis";

type Redis = ReturnType<typeof createClient>;
export type Dish = { dish: string; price_kobo: number; portions: number };

// The menu query. pg_sleep(0.05) stands in for the real work: joins, today's stock, the kitchen's notes.
// Every call is one trip to the database, and `queries` counts them.
export class Menu {
  db: pg.Pool;
  queries = 0;
  constructor(db: pg.Pool) { this.db = db; }

  async load(): Promise<Dish[]> {
    this.queries++;
    const { rows } = await this.db.query(
      "SELECT dish, price_kobo, portions FROM dishes, pg_sleep(0.05) ORDER BY dish");
    return rows;
  }
}

// Cache-aside: look in the cache first; on a miss, load from the database and put a copy in the cache,
// with an expiry so it can't stay wrong for ever. If Redis is down, serve from the database.
export class CachedMenu {
  menu: Menu;
  r: Redis;
  ttlSeconds: number;
  hits = 0;
  misses = 0;
  constructor(menu: Menu, r: Redis, ttlSeconds: number) {
    this.menu = menu;
    this.r = r;
    this.ttlSeconds = ttlSeconds;
  }

  async get(): Promise<Dish[]> {
    const cached = await this.r.get("menu").catch(() => null);
    if (cached) {
      this.hits++;
      return JSON.parse(cached);
    }
    this.misses++;
    const fresh = await this.menu.load();
    await this.r.set("menu", JSON.stringify(fresh), { expiration: { type: "EX", value: this.ttlSeconds } })
      .catch(() => {}); // a cache that can't be written is a miss next time, not an error now
    return fresh;
  }
}
