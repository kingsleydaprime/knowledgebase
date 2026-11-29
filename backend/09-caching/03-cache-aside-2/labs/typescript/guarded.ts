import pg from "pg";
import type { createClient } from "redis";
import type { Dish, Menu } from "./menu.ts";

type Redis = ReturnType<typeof createClient>;
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// Cache-aside with a lock, so that when the menu isn't cached only one request loads it.
// The others wait for the cache to fill instead of all going to the database at once.
export class GuardedMenu {
  menu: Menu;
  r: Redis;
  ttlSeconds: number;
  constructor(menu: Menu, r: Redis, ttlSeconds: number) {
    this.menu = menu;
    this.r = r;
    this.ttlSeconds = ttlSeconds;
  }

  async get(): Promise<Dish[]> {
    for (let waited = 0; waited < 2000; waited += 20) {
      const cached = await this.r.get("menu");
      if (cached) return JSON.parse(cached);
      // SET … NX: only succeeds if the key doesn't exist, so exactly one request gets the lock.
      // PX: the lock deletes itself after 2 seconds, in case its holder crashes.
      const won = await this.r.set("menu:lock", "1", { condition: "NX", expiration: { type: "PX", value: 2000 } });
      if (won) {
        try {
          const fresh = await this.menu.load();
          await this.r.set("menu", JSON.stringify(fresh), { expiration: { type: "EX", value: this.ttlSeconds } });
          return fresh;
        } finally {
          await this.r.del("menu:lock");
        }
      }
      await sleep(20);                       // someone else is loading it: look again shortly
    }
    return this.menu.load();                 // waited 2 seconds and still nothing: load it ourselves
  }
}

// Looking an order up through the cache, remembering "no such order" too.
// Without that, every request for a missing id goes to the database.
export class OrderLookup {
  db: pg.Pool;
  r: Redis;
  rememberMissing: boolean;
  queries = 0;
  constructor(db: pg.Pool, r: Redis, rememberMissing: boolean) {
    this.db = db;
    this.r = r;
    this.rememberMissing = rememberMissing;
  }

  async get(id: number) {
    const cached = await this.r.get(`order:${id}`);
    if (cached === "none") return null;      // we looked recently, and it wasn't there
    if (cached) return JSON.parse(cached);
    this.queries++;
    const { rows } = await this.db.query("SELECT id, phone, dish FROM orders WHERE id = $1", [id]);
    if (rows[0]) {
      await this.r.set(`order:${id}`, JSON.stringify(rows[0]), { expiration: { type: "EX", value: 300 } });
    } else if (this.rememberMissing) {
      await this.r.set(`order:${id}`, "none", { expiration: { type: "EX", value: 30 } });
    }
    return rows[0] ?? null;
  }
}

// An expiry of `seconds`, give or take up to 10%, so keys cached together don't all expire together.
export function withJitter(seconds: number): number {
  return Math.round(seconds * (0.9 + Math.random() * 0.2));
}
