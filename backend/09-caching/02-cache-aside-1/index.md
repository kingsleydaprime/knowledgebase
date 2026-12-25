---
id: 04e3da4d-1ba4-4990-affe-5eb39a45e5f5
---

# Cache-Aside 1: Look in the Cache, Then the Database

**Cache-aside is the usual way to cache: look in the cache first, and on a miss, load from the database and leave a copy for next time.**

## What cache-aside is
<!-- bite: ef86d21b-988e-47e0-a7f7-df58fa32de8d -->

Mama Put's menu changes a few times a day, and is read on every visit. The menu query takes about 50 milliseconds. Every request pays that, and every request adds load to the database, for an answer that was the same a second ago.

**Cache-aside** puts the cache beside the database, with the API in charge. On each request the API asks Redis for the menu. If it's there (a **hit**), that's the answer. If not (a **miss**), the API runs the query, stores the result in Redis with an expiry, and returns it. The next request hits. This lesson builds it, measures what it saves, and shows its two costs: a copy that's out of date until it expires, and a cache that must never take the site down with it.

## Before you start
<!-- bite: 2cedecf2-8184-4f33-a5f6-1b21c318a74c -->

You should have finished [[backend/09-caching/01-redis-1/index|Redis 1]]: `cache/` connects to Redis, and you've set keys with an expiry.

After this lesson you will be able to:

1. Put cache-aside in front of a slow query.
2. Measure the hit ratio and the time a request takes, with and without the cache.
3. Choose a TTL, and say what it costs in staleness.
4. Keep serving when Redis is down.

## Where we stopped
<!-- bite: 38c59ed8-6e71-438b-9951-a3c56d89f048 -->

`cache/` has `keys.ts`. Today it gets `menu.ts`: the menu query, and the same query behind a cache. Its lab gives PostgreSQL a small `dishes` table and adds `pg_sleep(0.05)` to the query, standing in for the joins and stock checks the real one does.

## Think of it like this
<!-- bite: c673f631-9bcb-4059-b351-1755d6fa000e -->

Customers keep asking the boy at the counter "what's on today?". Each time he walks to the kitchen and asks Mama Put, who stops cooking to answer.

So the first time he asks, he writes the answer on a slip and sticks it to the counter, with "throw away after 1 hour" on it. Every customer after that, he just reads the slip. When the hour's up he throws it away, and the next customer's question sends him to the kitchen again for a fresh answer.

**Where the picture stops working.** If egusi sells out at 1:10, the slip still says egusi until 2:00. The boy has no idea the kitchen changed anything. That gap is staleness, and the rest of this section is mostly about making it smaller.

## Terms used in cache-aside
<!-- bite: cc5ada6f-7612-4ff4-bcd0-f5ddbefbb421 -->

1. **Hit**: This is a request whose answer was found in the cache.
2. **Miss**: This is a request whose answer wasn't in the cache, so it went to the database.
3. **Hit ratio**: This is hits divided by all requests. 199 hits out of 200 is a hit ratio of 99.5%.
4. **Cache-aside** (or **lazy loading**): This is the pattern where the application checks the cache and fills it on a miss. The cache never talks to the database itself.
5. **Stale**: This describes a cached copy that's older than the data it was copied from.

## Step 1: the menu, uncached
<!-- bite: 69fb3279-f78c-4709-9c34-a217c5c1b7ee -->

In `cache/`, create `menu.sql` and load it into PostgreSQL:

```sql
CREATE TABLE dishes (
  dish       text PRIMARY KEY,
  price_kobo int  NOT NULL,
  portions   int  NOT NULL
);
INSERT INTO dishes VALUES ('jollof', 250000, 40), ('egusi', 300000, 25), ('suya', 200000, 60),
                          ('moi moi', 80000, 30), ('fried rice', 270000, 35);
```

## Step 1: the cached menu
<!-- bite: 67f0ed0e-fdb1-40a1-8d20-57c845bdce2d -->

Then create `menu.ts`:

```ts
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
```

## Step 1: what each piece does
<!-- bite: f1932b58-3c34-4dd2-8f56-8e783844a566 -->

1. **`Menu.load`** is the uncached endpoint: one trip to the database every call, counted in `queries`.
2. **`CachedMenu.get`** does cache-aside. `r.get("menu")` looks for a copy; a hit parses it and returns.
3. **On a miss** it loads from the database, stores the result as JSON with `EX`, and returns it.
4. **The two `.catch`es** make Redis optional. If reading fails, it's a miss; if writing fails, the request still gets its answer.

JSON is how most caches store structured results. The cache holds the answer to a query, not the tables it came from.

## Step 2: 200 requests, without and with the cache
<!-- bite: 522d1cb7-2c23-4c28-bb04-62fbf9e5c855 -->

Write `look.ts` that times 200 calls one after another, first to `menu.load()`, then to a `new CachedMenu(menu, r, 60)`'s `get()`, and prints the average milliseconds, `queries`, `hits` and `misses`. Predict both averages first.

<details><summary>What you should see</summary>

Without the cache: 200 queries, about 52 ms each. With it: 1 query, 199 hits and 1 miss, about 1 ms each on average (that one miss took 50 ms of it). The database did 1/200th of the work.

</details>

![Average time for one GET /menu, over 200 requests: about 52 ms with no cache, about 1 ms with cache-aside](../../images/bc-menu-latency.svg)

**Done when** you have both averages and the hit and miss counts.

## How it works, drawn
<!-- bite: eeac5cf9-b8ee-4673-a4b9-389216279ee7 -->

![Cache-aside: look in the cache; on a miss, load from the database and leave a copy with an expiry](../../images/bc-cache-aside.svg)

Two things make cache-aside the default. It only caches what someone actually asked for, so the cache fills with the popular things by itself. And the database is still the source of truth: empty the cache and nothing is lost, just slower for a moment.

## The number to watch
<!-- bite: 3e462e92-e6ff-472b-96ff-a0722d633c06 -->

The hit ratio is the number to watch in production. At 99.5%, the database sees 1 request in 200. At 90%, it sees 1 in 10, 20 times as much. A cache's value is almost all in the last few percent.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py cache-aside-1/typescript` starts a throwaway PostgreSQL and Redis, runs the checks, and checks this page still shows the same code.

## Step 3: the copy expires
<!-- bite: ea6c5f8c-52f5-4970-9d6b-55f6513ff307 -->

With a 1-second TTL, make 25 requests 100 ms apart, 2.5 seconds in all. Predict how many reach the database.

<details><summary>What you should see</summary>

3: at the start, after about 1 second, and after about 2 seconds. Each time the copy expires, the next request misses and refreshes it.

</details>

![With a 1-second TTL, 25 requests over 2.5 seconds reach the database 3 times](../../images/bc-ttl-queries.svg)

So the TTL sets the database's load from this key: at most one query per TTL, however busy the site is. A 60-second TTL is one menu query a minute, whether 10 people visit or 10,000.

**Done when** you've counted 3 queries.

## Step 4: the copy is stale
<!-- bite: 65a6870c-c9b6-49cc-af71-350434d3ceae -->

Cache the menu with a 60-second TTL. Then egusi sells out: `UPDATE dishes SET portions = 0 WHERE dish = 'egusi'`. Ask the cached menu again.

<details><summary>What you should see</summary>

Egusi still shows 25 portions. The database changed; the cache didn't know. It will say 25 until the copy expires, up to 60 seconds.

</details>

That's the price of the 1 ms. Choosing a TTL is choosing how stale you can afford to be:

1. **The menu's prices and descriptions**: minutes are fine.
2. **Portions left**: seconds at most, or don't cache it. A customer ordering something sold out is worse than a slower page.
3. **A customer's own order status**: don't serve it stale at all. They just changed it, which is [[backend/09-caching/04-write-through-and-write-behind/index|lesson 04]] and [[backend/09-caching/05-invalidation-1/index|lesson 05]].

**Done when** you've seen the stale 25.

## Step 5: when Redis is down
<!-- bite: 2b81b54f-7b1c-4764-b779-4da8d025de0a -->

A cache is there to make things faster. It mustn't become a reason the site is down. Point a `CachedMenu` at a Redis that isn't running (the lab uses port 1), and call `get()` five times.

<details><summary>What you should see</summary>

All five return the menu, and `queries` is 5: every request went to the database. Slower, but working. Without the two `.catch`es, every request would fail with a connection error, though the database was fine.

</details>

One warning comes with this. If Redis has been taking 199 of every 200 requests, the database suddenly gets all 200 when Redis fails. Size the database for that, or make sure the fallback can't flatten it. The next lesson's stampede is a smaller version of the same flood.

**Done when** five requests succeed with Redis down.

## Step 6: your turn
<!-- bite: 1abb710a-dadd-4106-bf5a-18cfb9c83999 -->

On your own, without the lab: add `GET /dishes/:dish` with cache-aside, one key per dish (`dish:jollof`), and a TTL of 30 seconds. Then request jollof 100 times and egusi 100 times, and print `queries`.

<details><summary>What you should see</summary>

2 queries: one miss per dish, then 99 hits each. Per-item keys mean a change to one dish can later be cleared without throwing away the others, which [[backend/09-caching/06-invalidation-2/index|lesson 06]] builds on.

</details>

**Done when** 200 requests make 2 queries.

## Check your understanding
<!-- bite: 3a75b2e5-ceda-45a7-acbb-a4bdcaac863a -->

Try each one before you open the answer.

1. <!-- q: exact id="7c0e2f94" answer="98" -->
   An endpoint served 1,000 requests: 980 were hits and the rest misses. What was the hit ratio, as a percentage?

   <details><summary>Answer</summary>

   98%: 980 hits out of 1,000 requests.

   </details>

2. <!-- q: mcq id="a4d81b6e" -->
   A cached value has a TTL of 120 seconds. The data behind it changes 10 seconds after it was cached. How long can readers see the old value?

   - [ ] not at all
   - [ ] 10 seconds
   - [x] up to 110 more seconds, until the copy expires
   - [ ] for ever

   <details><summary>Answer</summary>

   The copy lives for 120 seconds from when it was stored. The change came 10 seconds in, so readers get the old value for up to 110 more seconds. Then the next request misses and loads the new value.

   </details>

3. <!-- q: exact id="3f9b62c0" answer="60" -->
   The menu is cached with a 60-second TTL, and the site gets 50 requests a second all hour. At most how many times an hour does the menu query run?

   <details><summary>Answer</summary>

   60: at most one miss each time the copy expires, once a minute, however many requests arrive.

   </details>

4. <!-- q: mcq id="d2a7c591" -->
   Redis goes down. What should a cache-aside endpoint do?

   - [ ] return an error, so someone notices
   - [x] treat it as a miss and answer from the database
   - [ ] return an empty menu
   - [ ] wait until Redis comes back

   <details><summary>Answer</summary>

   Answer from the database. The cache is only there to save work; the database still has everything. Alert on the Redis failure separately, and make sure the database can take the extra load.

   </details>

5. <!-- q: open id="6b13e8fa" -->
   A product page is cached for 10 minutes. The team wants to add "only 3 left!" stock counts to the same cached page. Explain the problem, and suggest a design that keeps most of the cache's benefit.

   <details><summary>Answer</summary>

   Stock changes with every sale, so a 10-minute copy would show "3 left" long after they've gone, and people would order things that are sold out. Split the page: cache the slow-changing product details for 10 minutes, and read stock separately, either from the database each time or from a Redis counter kept right on every sale with `DECR`. Most of the page still comes from the cache; only the small, fast-changing part doesn't.

   </details>

## Before moving on
<!-- bite: 97f935f0-7496-449d-8b40-d2af6a2a6d8a -->

Cache-aside cut 200 menu queries to 1. But that one miss is a weak spot. When the copy expires on a busy site, every request that arrives before it's reloaded misses at once and runs the query, a **stampede**. Requests for things that don't exist miss every time. In [[backend/09-caching/03-cache-aside-2/index|Cache-Aside 2]] we cause both and fix both.

## Related
<!-- bite: 3c04bea5-ff89-4e40-ab36-df42ea21b882 -->

- [[architecture/02-building-blocks/02-caching/index|Caching]]: hit ratios, where caches live and cache-aside, in depth.
- [[backend/09-caching/01-redis-1/index|Redis 1]]: keys, expiry and eviction.
- [[backend/05-database-internals/05-query-plans-1/index|Query Plans 1]]: making the query itself cheaper, the other way to save the 50 ms.

## About this lesson
<!-- bite: bd34eda5-83a0-4aa6-a04e-a9389059e86e -->

- **Level:** intermediate. Part 1 of 2 on cache-aside, backend section 09.
- **Checked:** the lab runs against a throwaway PostgreSQL 18.6 and Valkey 9.0.7 and asserts: 200 uncached requests make 200 queries averaging at least 50 ms; 200 cached requests make 1 query, 199 hits and 1 miss, averaging under 5 ms, and return egusi first; with a 1-second TTL, 25 requests 100 ms apart make between 2 and 4 queries; after egusi sells out, the cached menu still says 25; with Redis unreachable, 5 requests succeed and make 5 queries. The "about 52 ms" and "about 1 ms" are averages from three runs (51.7 to 51.9 ms and 0.9 to 1.1 ms), and the 3 queries came up in each of them. `pg_sleep(0.05)` stands in for a slow query. Step 6 is the learner's own and isn't in the lab.
