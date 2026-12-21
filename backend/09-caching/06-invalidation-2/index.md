---
id: ee4dbb62-2ffa-4be5-b13c-68aea43c32c8
---

# Invalidation 2: One Change, Many Cached Pages

**When one fact appears in many cached pages, changing it means finding all of those keys, and the way you find them decides whether that's 2 commands or a thousand.**

## What invalidating many pages involves
<!-- bite: 08340348-34e8-4b0b-8116-9cdc2d032e1a -->

What happens when one dish's price appears on ten cached menu pages? Changing it means clearing every page that shows it. How you find those keys, by tracking them or by searching for them, decides how much work each change costs.

## When one change touches many keys
<!-- bite: a24b22d8-c940-4814-b4c6-7f7276c22835 -->

Mama Put delivers to 10 areas, and each area's menu page is cached under its own key, because each shows a different delivery fee. Every one of those 10 pages also shows jollof's price. Change the price, and all 10 cached pages are wrong.

[[backend/09-caching/05-invalidation-1/index|Invalidation 1]] dealt with one fact in one key. Now the writer has to know which keys hold jollof, and on a real site that could be thousands: pages per area, per language, per device. This lesson finds them three ways. **Tags** record which keys depend on each dish. **Versioned key names** make every old key unreachable with one command. **Searching by pattern** walks the whole cache. It measures each on a Redis holding 100,000 other keys.

## Before you start
<!-- bite: 1d7a132b-05c9-4bcc-bd56-d7b9817021c0 -->

You should have finished [[backend/09-caching/05-invalidation-1/index|Invalidation 1]]: you've reproduced the invalidation race and fixed it.

After this lesson you will be able to:

1. Tag cached values with the facts they depend on, and invalidate by tag.
2. Put a version number in key names and invalidate everything at once by bumping it.
3. Explain why deleting keys by pattern is slow, with a measurement.
4. Choose between the three for a given set of pages.

## Where we stopped
<!-- bite: 18bed63e-ac5a-4267-87f4-c52c54e2f5a6 -->

`cache/` invalidates one key per fact. Today it gets `pages.ts`, with the 10 area menu pages and three ways to clear them.

## Think of it like this
<!-- bite: 94cdf4d4-55f6-45ab-aec7-bce7069bd58a -->

Mama Put has a slip on the counter for each delivery area: "Yaba menu", "Ikeja menu" and so on. Every slip lists jollof. Jollof's price changes.

Way one: she keeps a little list, "slips that mention jollof", and throws away exactly those. Way two: she writes "menu version 2" on the wall, and the boy only reads slips marked version 2, so the old ones are ignored and binned at the end of the day. Way three: she goes through every piece of paper on the counter, receipts and notes included, looking for menus.

**Where the picture stops working.** Mama Put's counter has a few dozen papers. A busy Redis has millions of keys, so way three is a much longer search than it looks.

## Terms used in this lesson
<!-- bite: 39cfa47f-a029-4a4f-ae2b-52978811ad31 -->

1. **Tag**: This is a label for a fact a cached value depends on, such as `dish:jollof`. Here it's a Redis set listing every key that shows jollof.
2. **Set**: This is a Redis value holding unique strings. `SADD` adds one, `SMEMBERS` lists them, `SCARD` counts them.
3. **Namespace version**: This is a number that's part of every key name, such as `page:v2:Yaba`. Bumping it changes every key name at once.
4. **SCAN**: This is the Redis command that walks through all keys a batch at a time, optionally keeping only those matching a pattern.
5. **Orphan**: This is a key nobody will read again, still taking memory until its TTL ends.

## Step 1: 10 cached area pages
<!-- bite: 5c06c0e5-836f-48ea-84c7-39c23c73a91c -->

The lab's `shop.sql` has 5 dishes and 10 areas, each with its own fee. In `cache/`, create `pages.ts`:

```ts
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
```

## Step 1: what each piece does
<!-- bite: d7dba6e3-8b00-4df3-9b61-27167618f159 -->

1. **`buildPage`** makes one area's page: every dish with its price, plus the area's fee.
2. **`TaggedPages.get`** caches the page and, in the same `MULTI`, adds its key to a tag set for every dish on it.
3. **`invalidateDish`** reads the tag's set, deletes every key in it, then the set itself.
4. **`VersionedPages`** puts the current `menu:version` in every key. `invalidateMenu` adds 1 to it.
5. **`deleteMatching`** uses `SCAN … MATCH` to find keys by pattern and delete them. `COUNT 100` asks for about 100 keys a step.

## Step 2: change jollof, see 10 wrong pages
<!-- bite: ec23fd80-a941-4aab-9653-77f63b337e19 -->

Load all 10 pages with `TaggedPages`, then change jollof's price in the database only, and load all 10 again.

<details><summary>What you should see</summary>

All 10 still show ₦2,500, and `builds` is 10: every page came from the cache. One change to one row made 10 cached pages wrong.

</details>

**Done when** all 10 pages show the old price.

## Step 3: invalidate by tag
<!-- bite: 48a0a5dc-72b3-40e2-840b-4058b3d5374b -->

Load the 10 pages, add an unrelated key `unrelated`, change jollof's price, then call `invalidateDish("jollof")`.

<details><summary>What you should see</summary>

It returns 10. All 10 pages are rebuilt with ₦3,000 (`builds` goes to 20), `unrelated` is still there, and `tag:dish:jollof` has 10 members again, because the rebuilt pages tagged themselves.

</details>

## Tags, drawn
<!-- bite: f00a197c-6d0d-438b-a38a-71b1c6170707 -->

![A tag: every cached page that shows jollof is listed in one set, so invalidating jollof deletes exactly those](../../images/bc-tags.svg)

Tags are exact: they delete what depends on the change and nothing else. The cost is bookkeeping on every cache fill, and tag sets that keep growing unless something trims them, since a page key that expired by TTL is still listed. Give tag sets a TTL longer than their pages', or remove expired keys from them when invalidating.

**Done when** `invalidateDish` returns 10 and the unrelated key survives.

## Step 4: invalidate by version
<!-- bite: 6db2a611-3129-4fbf-b822-bc1c74e1f050 -->

Load the 10 pages with `VersionedPages`, change jollof's price, call `invalidateMenu()`, and load them again.

<details><summary>What you should see</summary>

All 10 show ₦3,000, `builds` is 20, and `menu:version` is now `2`. The 10 old keys, `page:v1:…`, are still in Redis: nothing will read them again, and they'll go when their hour is up.

</details>

One `INCR` invalidated every page, however many there are, without knowing any of their names. That makes versions ideal when a change affects nearly everything, such as a redesign, a new menu, or a deploy. It's wasteful when it doesn't: changing jollof also throws away every page that didn't mention it. The old keys are orphans, using memory until they expire, so keep their TTL modest.

**Done when** the version is 2 and the 10 old keys are still there.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py invalidation-2/typescript` starts a throwaway PostgreSQL and Redis, runs the checks, and checks this page still shows the same code.

## Step 5: invalidate by pattern
<!-- bite: 8806b0ba-11ff-4b8e-821e-84537f42542f -->

Why not just delete `page:*`? Load the 10 pages, then add 100,000 other keys (`session:0` to `session:99999`, as a busy cache would have), and call `deleteMatching(r, "page:*")`. Predict how many round trips it takes.

<details><summary>What you should see</summary>

It deletes 10 keys, in about 970 `SCAN` calls. `SCAN` walks the whole keyspace, about 100 keys a step, whatever the pattern matches. Finding 10 keys meant looking at all 100,010.

</details>

## Three ways compared
<!-- bite: c2512b19-05fa-4a1f-afe0-add06707ca3b -->

![Three ways to clear the 10 area pages when jollof's price changes](../../images/bc-invalidate-ways.svg)

The cost grows with the size of the cache, not the size of the change. On a cache of 10 million keys, that's about 100,000 calls for one price change. Never use `KEYS page:*` instead: it does the same walk in one command, and Redis does nothing else until it's finished, so every other request waits. Pattern deletes are for one-off maintenance scripts, not for writes on the hot path.

**Done when** you've seen 10 keys deleted in about 970 calls.

## Choosing between them
<!-- bite: 95141a1f-0b2c-470d-bac8-9dc7012192f3 -->

1. **One fact, one key**: delete the key, as in Invalidation 1.
2. **A fact on a known, modest set of pages**: tags. Exact, and the cost is a set per fact.
3. **A change that affects most of the cache**: a namespace version. One command, at the price of rebuilding everything.
4. **Searching by pattern**: only in a script, never in a request.

You can combine them: a version for the whole menu (bumped on a redesign) and tags per dish (used on a price change).

## Step 6: your turn
<!-- bite: 39965224-8a88-462f-bbce-a63c16df733e -->

On your own, without the lab: add a second kind of page, `top:<area>`, showing the 3 most expensive dishes in that area. Cache it with `TaggedPages`-style tags, but tag it only with the 3 dishes it shows. Then change moi moi's price (the cheapest dish) and invalidate moi moi. How many keys are deleted, and why is that right?

<details><summary>What you should see</summary>

10: the 10 area menu pages, which show every dish. No `top:` page shows moi moi, so none are tagged with it, and they're rightly kept. Careful, though: if moi moi's new price were high enough to enter the top 3, those pages would need to change too, and nothing tagged them. A tag covers what a page shows now, not what it might show after a change, so for rankings, tag the page with what decides it (here, every dish's price) or use a version.

</details>

**Done when** you can say why the `top:` pages need a broader tag.

## Check your understanding
<!-- bite: 2dc8d431-b58d-4970-8116-8cca56638fa8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6a1f9c34" -->
   A blog caches each article page, and each sidebar lists the 5 newest posts. A new post is published. Which approach invalidates every page with the old sidebar most simply?

   - [ ] a tag per article
   - [x] a version in the sidebar's (or page's) key, bumped on publish
   - [ ] `SCAN` for every key
   - [ ] waiting for the TTL

   <details><summary>Answer</summary>

   Every page shows the sidebar, so a new post affects them all. Bumping a version in the key invalidates them in one command, without listing them.

   </details>

2. <!-- q: exact id="b84d2e7f" answer="3" -->
   `invalidateDish` runs `SMEMBERS` on the tag set, one `DEL` listing every key in it, then a `DEL` of the set. How many round trips to Redis is that when the tag lists 500 keys?

   <details><summary>Answer</summary>

   3, the same as for 5 keys: one `DEL` can take any number of keys. (Folding the set into the first `DEL` would make it 2.)

   </details>

3. <!-- q: mcq id="0d73a5c8" -->
   Why is `KEYS page:*` dangerous on a busy Redis?

   - [ ] it deletes the keys
   - [ ] it only returns 100 keys
   - [x] it walks every key in one command, and Redis serves nothing else until it finishes
   - [ ] it's not supported any more

   <details><summary>Answer</summary>

   Redis runs one command at a time. `KEYS` looks at every key in the database before returning, so on millions of keys every other request waits behind it. `SCAN` does the same walk in small steps, which is slower overall but doesn't block.

   </details>

4. <!-- q: mcq id="e5b07316" -->
   After bumping a namespace version from 4 to 5, what happens to the keys named `…:v4:…`?

   - [ ] Redis renames them to v5
   - [ ] they're deleted at once
   - [x] nothing reads them again, and they stay until their TTL ends
   - [ ] they're served as stale copies

   <details><summary>Answer</summary>

   They're orphans: every reader now builds `v5` names, so the old keys are never read again. They use memory until their TTL removes them, which is why versioned keys need a TTL.

   </details>

5. <!-- q: open id="91c6f0e2" -->
   A shop caches product pages in 4 languages and 3 currencies, 12 keys per product. Changing a product's price must clear its 12 pages, and a redesign must clear all of them. Design the invalidation, naming the keys and the commands.

   <details><summary>Answer</summary>

   Key names carry a site-wide version and the product: `page:v{site}:{product}:{lang}:{currency}`. For a price change, use a tag per product: when caching a page, `SADD tag:product:{id}` its key, and on a change `SMEMBERS` the tag and `DEL` the 12 keys (2 round trips). For a redesign, `INCR site:version`: every key name changes at once, and the old pages expire by TTL. Give every page and tag set a TTL, so orphans and stale tag entries clean themselves up. Never use `SCAN` or `KEYS` in the request path.

   </details>

## Before moving on
<!-- bite: f7b0992b-8abe-425d-9efc-0cf74f770ae1 -->

Every cache so far has been one Redis, shared by everything. Mama Put's API runs on three servers, and a request to Redis is still a network round trip. The fastest cache is the server's own memory, with no network at all. In [[backend/09-caching/07-distributed-caching-1/index|Distributed Caching 1]] we give each server its own in-memory cache, watch them disagree after a price change, and use Redis pub/sub to keep them in step.

## Related
<!-- bite: 08bc8dc4-23a5-49d8-93a2-f60c1e094835 -->

- [[backend/09-caching/05-invalidation-1/index|Invalidation 1]]: one key, the race and versions.
- [[architecture/02-building-blocks/02-caching/index|Caching]]: invalidation strategies, in depth.
- [[backend/09-caching/01-redis-1/index|Redis 1]]: Redis values, of which sets are one more kind.

## About this lesson
<!-- bite: 71585453-d585-4e88-be77-bba25e41a854 -->

- **Level:** intermediate. Part 2 of 2 on invalidation, backend section 09.
- **Checked:** the lab runs against a throwaway PostgreSQL 18.6 and Valkey 9.0.7 and asserts: after a price change in the database alone, all 10 cached pages show the old price with 10 builds; `invalidateDish("jollof")` deletes 10 keys, the pages rebuild with the new price (20 builds), an unrelated key survives, and the tag has 10 members again; `invalidateMenu()` sets the version to 2, the pages rebuild with the new price, and 10 `page:v1:` keys remain; `deleteMatching` with 100,000 other keys deletes 10 keys in between 900 and 1,200 `SCAN` calls (971, 970 and 971 in three runs). Step 6 is the learner's own and isn't in the lab.
