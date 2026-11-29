import pg from "pg";
import type { createClient } from "redis";

type Redis = ReturnType<typeof createClient>;

// The menu page for one delivery area: every dish's price, plus the area's fee. One cached key per area,
// and every one of them contains every dish's price, so changing one price makes all of them wrong.
async function buildPage(db: pg.Pool, area: string) {
  const dishes = (await db.query("SELECT dish, price_kobo FROM dishes ORDER BY dish")).rows;
  const fee = (await db.query("SELECT fee_kobo FROM areas WHERE area = $1", [area])).rows[0].fee_kobo;
  return { area, fee_kobo: fee, dishes };
}

// Way 1: tags. Each cached page is listed in a set for every dish it shows.
// Invalidating a dish deletes every key in its set, and nothing else.
export class TaggedPages {
  db: pg.Pool;
  r: Redis;
  builds = 0;
  constructor(db: pg.Pool, r: Redis) {
    this.db = db;
    this.r = r;
  }

  async get(area: string) {
    const key = `page:${area}`;
    const cached = await this.r.get(key);
    if (cached) return JSON.parse(cached);
    this.builds++;
    const page = await buildPage(this.db, area);
    const tx = this.r.multi().set(key, JSON.stringify(page), { expiration: { type: "EX", value: 3600 } });
    for (const d of page.dishes) tx.sAdd(`tag:dish:${d.dish}`, key);
    await tx.exec();
    return page;
  }

  async invalidateDish(dish: string): Promise<number> {
    const keys = await this.r.sMembers(`tag:dish:${dish}`);
    if (keys.length) await this.r.del(keys);
    await this.r.del(`tag:dish:${dish}`);
    return keys.length;
  }
}

// Way 2: a version number in every key. Changing the menu bumps the version; old keys are never read
// again, and their TTL removes them later.
export class VersionedPages {
  db: pg.Pool;
  r: Redis;
  builds = 0;
  constructor(db: pg.Pool, r: Redis) {
    this.db = db;
    this.r = r;
  }

  async get(area: string) {
    const version = (await this.r.get("menu:version")) ?? "1";
    const key = `page:v${version}:${area}`;
    const cached = await this.r.get(key);
    if (cached) return JSON.parse(cached);
    this.builds++;
    const page = await buildPage(this.db, area);
    await this.r.set(key, JSON.stringify(page), { expiration: { type: "EX", value: 3600 } });
    return page;
  }

  async invalidateMenu() {
    await this.r.set("menu:version", "1", { condition: "NX" });
    await this.r.incr("menu:version");
  }
}

// Way 3, the one to avoid: find the keys by pattern. SCAN walks the whole keyspace, a batch at a time.
export async function deleteMatching(r: Redis, pattern: string) {
  let cursor = "0", calls = 0, deleted = 0;
  do {
    const reply = await r.scan(cursor, { MATCH: pattern, COUNT: 100 });
    calls++;
    cursor = String(reply.cursor);
    if (reply.keys.length) deleted += await r.del(reply.keys);
  } while (cursor !== "0");
  return { calls, deleted };
}
