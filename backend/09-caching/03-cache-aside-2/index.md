---
id: 8ec81b4d-c7c9-4605-9832-fc0e9ee4815e
---

# Cache-Aside 2: Stampedes, Missing Keys and Expiring Together

**Cache-aside fails in three ways: everyone misses at the same moment, a missing thing misses every time, and keys cached together expire together.**

## What goes wrong with cache-aside
<!-- bite: e25e6abf-30db-4495-b2a3-d35bb4f2cd3d -->

When does a cache make things worse? Three ways show up again and again: everyone misses at the same moment and hits the database together, something that doesn't exist is looked up over and over, and keys cached at the same time all expire at the same time. Each has its own guard.

## Where plain cache-aside breaks
<!-- bite: 14dc8cdf-940c-40b1-bd8e-b1d8171b4a72 -->

[[backend/09-caching/02-cache-aside-1/index|Cache-Aside 1]] cut 200 menu requests to 1 query. That worked because requests came one at a time. On a busy site, 100 requests can arrive in the 50 milliseconds it takes to reload the menu. Each looks in the cache, finds nothing, and runs the query: 100 queries at once, at exactly the moment the cache was meant to be protecting the database. That's a **stampede**.

Two more holes come from the same place. A request for an order that doesn't exist finds nothing in the cache and nothing in the database, so nothing is cached, and the next request for it goes to the database again. And 1,000 keys cached in the same second with the same TTL all expire in the same second, a stampede spread across many keys. This lesson causes all three on the lab's PostgreSQL and Redis, then fixes each.

## Before you start
<!-- bite: c435c4ff-bdd8-4678-9971-e37bfa88aa5e -->

You should have finished [[backend/09-caching/02-cache-aside-1/index|Cache-Aside 1]]: `cache/menu.ts` has `Menu` and `CachedMenu`.

After this lesson you will be able to:

1. Cause a stampede and stop it with a lock in Redis.
2. Cache "not found" so missing things don't reach the database every time.
3. Spread expiry times with jitter.
4. Say which of the three a given traffic pattern is at risk of.

## Where we stopped
<!-- bite: 06bda5ac-a6fd-49e9-af76-91cf484118cd -->

`cache/` has `CachedMenu`, which reads through Redis and survives Redis being down. Today it gets `guarded.ts`: the same pattern with three guards added. The lab also loads 10,000 orders, so there's something to look up and something that's missing.

## Think of it like this
<!-- bite: 13277d21-112f-4d74-9ffa-490bc4a79a8f -->

The slip with today's menu falls off the counter at lunchtime. Twenty customers ask at once, and the boy, not seeing a slip, sends all twenty questions to the kitchen. Mama Put gets twenty interruptions in one minute.

So the boy makes a rule: when there's no slip, the first person to ask gets the kitchen's answer, and he hangs a "checking…" sign. Everyone else waits a moment and reads the new slip.

And when someone asks for a dish that doesn't exist, like "ofada stew?", he writes "no ofada stew" on a slip too, so the next person asking gets the answer without bothering the kitchen.

**Where the picture stops working.** The boy can see the "checking…" sign. Requests on different servers can't see each other at all, so the sign has to live somewhere they all share: Redis.

## Terms used in this lesson
<!-- bite: 7b34e0ee-095e-4f2e-a59b-4363c543ad4f -->

1. **Stampede** (or **thundering herd**): This is many requests missing the same key at once and all going to the database.
2. **Lock**: This is a key that only one request can create, used to say "I'm loading this". Here it's `SET … NX`.
3. **NX**: This is the `SET` option meaning "only if the key doesn't exist yet". Exactly one of many requests succeeds.
4. **Negative caching**: This is caching the fact that something doesn't exist, usually for a short time.
5. **Jitter**: This is a small random change added to a TTL, so keys cached together don't expire together.

## Step 1: cause a stampede
<!-- bite: fc0e8565-3993-4851-afeb-d77946192dff -->

Copy `menu.ts` and `menu.sql` from Cache-Aside 1. With an empty cache, fire 100 requests at once:

```ts
const menu = new Menu(db);
await Promise.all(Array.from({ length: 100 }, () => new CachedMenu(menu, r, 60).get()));
console.log(menu.queries);
```

Predict first.

<details><summary>What you should see</summary>

100. All 100 looked in Redis before the first query finished, all found nothing, and all ran the 50 ms query. On a cold start, or the moment a popular key expires, the database gets the whole burst.

</details>

**Done when** you've seen 100 queries.

## Step 2: three guards
<!-- bite: b3707bed-0e4b-4571-8e9b-eb76b466687d -->

In `cache/`, create `guarded.ts`:

```ts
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
```

## Step 2: what the lock does
<!-- bite: 183bbf52-2b99-46b3-93a2-25ade63d0af3 -->

1. **`set("menu:lock", "1", { condition: "NX" })`** only succeeds if no lock exists, so of 100 requests exactly one gets `OK` and the rest get `null`.
2. **The winner** loads the menu, fills the cache, and deletes the lock in `finally`, so it's released even if the query throws.
3. **Everyone else** sleeps 20 ms and looks in the cache again. Usually the second look is a hit.
4. **`PX 2000`** makes the lock expire by itself after 2 seconds. If the winner's server dies mid-load, the lock doesn't block everyone for ever.
5. **After 2 seconds of waiting**, a request gives up and loads the menu itself, so a stuck lock means a slow request, not a failed one.

## Step 3: the same 100 requests, with the lock
<!-- bite: 462353db-a25c-4e1e-9ffc-6533bbb53860 -->

Run Step 1 again with `GuardedMenu` instead of `CachedMenu`.

<details><summary>What you should see</summary>

1 query. All 100 requests get the 5-dish menu, and `menu:lock` is gone afterwards.

</details>

![Database queries when 100 requests arrive while the menu isn't cached: 100 with plain cache-aside, 1 with a SET NX lock](../../images/bc-stampede.svg)

The cost: 99 requests waited about 50 ms, the time of one query, plus up to 20 ms for their next look. Without the lock they'd have waited for their own query anyway, behind 99 others.

**Done when** 100 concurrent requests make 1 query.

## The lock, drawn
<!-- bite: 390b7557-659b-42be-bb10-a4dbb2ff3880 -->

![The lock: one request wins SET NX and loads the menu; the others wait and read the copy](../../images/bc-lock-flow.svg)

Use this for keys that are both popular and expensive to rebuild. For a key read twice an hour, a stampede is two queries and the lock is wasted effort. Another fix for the hottest keys is never to let them expire: a background job refreshes the menu every 30 seconds, and requests only ever read.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py cache-aside-2/typescript` starts a throwaway PostgreSQL and Redis, runs the checks, and checks this page still shows the same code.

## Step 4: lookups of things that don't exist
<!-- bite: d55463ae-0358-4d51-bd85-3b715c85459f -->

`OrderLookup` caches orders by id. With `rememberMissing` off, look up order 999,999, which doesn't exist, 1,000 times. Then do it again with `rememberMissing` on. Predict both query counts.

<details><summary>What you should see</summary>

Off: 1,000 queries. Nothing was found, so nothing was cached, so every lookup missed. On: 1 query. The first lookup stored `none` for 30 seconds, and the other 999 read it. `lookup.get(42)` still finds order 42.

</details>

## Missing keys, drawn
<!-- bite: 50a9b743-53b2-4f8c-b45f-cd4aa7ecef94 -->

![Database queries for 1,000 lookups of an order that doesn't exist: 1,000 when only what was found is cached, 1 when "none" is cached for 30 seconds](../../images/bc-negative.svg)

This matters most when someone is doing it on purpose: a script asking for random ids skips the cache entirely and lands on the database every time. Keep the "none" TTL short. If order 999,999 is created a moment later, it should show up within seconds, not after the order's own 5-minute TTL.

**Done when** you've seen 1,000 queries, then 1.

## Step 5: keys that expire together
<!-- bite: 5eb06dae-0307-4686-a2d8-2fc55c94093d -->

At 9 am a job warms the cache with all 1,000 dishes on the menu, each with `EX 60`. At 9:01, all 1,000 expire in the same second, and the next minute's traffic sends 1,000 misses at once. Cache 1,000 keys both ways, plain and with `withJitter(60)`, and count how many different TTLs you see.

<details><summary>What you should see</summary>

Plain: every key has a TTL of 60 (or 59, if the loop crossed a second). With jitter: TTLs from 54 to 66, about 13 different seconds, about 77 keys in each.

</details>

## Expiry, drawn
<!-- bite: 46490ec1-cf1d-4154-825c-b49987956e8e -->

![When 1,000 keys cached together expire: all in the same second, or spread over about 13 with 10% jitter](../../images/bc-jitter.svg)

The database still reloads all 1,000 dishes, just spread over 13 seconds instead of one. Add jitter whenever many keys are written together: a warm-up job, a deploy that clears the cache, a nightly import.

**Done when** you've seen 1 TTL value without jitter and about 13 with it.

## Step 6: your turn
<!-- bite: 6ae9e0bd-a668-49c7-b0d7-b8d374599b7b -->

On your own, without the lab: `GuardedMenu` uses a lock in Redis, so it works across servers. Within one server you can do better before Redis is even asked: write `singleFlight(key, load)`, which keeps a `Map<string, Promise>` of loads in progress and makes concurrent callers for the same key share one promise. Put it in front of `CachedMenu.get` and fire 100 requests at once from one process.

<details><summary>What you should see</summary>

1 query and only a handful of Redis commands: the 100 calls share one promise, so only one of them looks in Redis or the database. Remove the key from the map when the promise settles, or a failed load is shared for ever. With several servers, each does its own single flight, so the database sees at most one query per server. Add the Redis lock to bring that to one overall.

</details>

**Done when** 100 concurrent calls in one process make 1 query.

## Check your understanding
<!-- bite: a3526ab7-a017-444c-9c6d-8a85de47b1a3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2e5c90a7" -->
   A popular product's cache key expires at noon, and 300 requests arrive in the next 100 ms. With plain cache-aside, roughly how many go to the database?

   - [ ] 1
   - [ ] 2
   - [x] most of the 300, every one that arrives before the first reload finishes
   - [ ] none

   <details><summary>Answer</summary>

   Every request that looks before the key is refilled misses and queries. If the reload takes 100 ms, that's most of the 300: a stampede.

   </details>

2. <!-- q: mcq id="b07d4e19" -->
   Why does the lock in `GuardedMenu` have an expiry (`PX 2000`)?

   - [ ] to make it faster
   - [x] so that if the request holding it crashes, the lock doesn't stay for ever and block everyone
   - [ ] because Redis requires one on every key
   - [ ] so the menu expires too

   <details><summary>Answer</summary>

   A lock holder can die mid-load: the server restarts, the process is killed. Without an expiry, the lock would stay, and every request would wait the full 2 seconds and then load the menu itself.

   </details>

3. <!-- q: exact id="5a8f1c3d" answer="1" -->
   A bot requests user id 0, which doesn't exist, 5,000 times in 10 seconds. "Not found" is cached for 30 seconds. How many database queries does it cause?

   <details><summary>Answer</summary>

   1: the first lookup finds nothing and caches "none"; the other 4,999 read that within its 30 seconds.

   </details>

4. <!-- q: mcq id="9c4e27b0" -->
   A deploy clears the cache, and a warm-up job then caches 50,000 product pages in one minute, each with a 1-hour TTL. What should the job add?

   - [ ] a longer TTL
   - [ ] a lock on every key
   - [x] jitter on the TTL, so the 50,000 don't all expire in the same minute an hour later
   - [ ] negative caching

   <details><summary>Answer</summary>

   Jitter. Without it, all 50,000 expire within the same minute an hour later and the database reloads them all at once. With ±10%, they expire over about 12 minutes.

   </details>

5. <!-- q: open id="f6d38a52" -->
   A team's dashboard query takes 4 seconds and is cached for 5 minutes. Every 5 minutes, the database's CPU spikes and the dashboard times out for some users. Explain what's happening, and give two fixes with their trade-offs.

   <details><summary>Answer</summary>

   When the copy expires, every request that arrives during the 4-second reload misses and runs the 4-second query too, a stampede, which loads the database and makes the reloads slower still. Fix one: a lock (`SET NX` with an expiry), so one request reloads and the rest wait for the copy. Users waiting during a reload are delayed by up to 4 seconds. Fix two: never let the key expire for readers. A background job recomputes it every 4 minutes and overwrites the copy, so requests always hit, at the cost of running the query on schedule even when nobody looks. Serving the old copy while one request refreshes it ("stale while revalidate") is a third option.

   </details>

## Before moving on
<!-- bite: c11ed80b-6381-4b60-bbc8-2af6c77c6183 -->

Every fix so far is about reads. Writes have been simple: change the database and let the copy expire, or wait. Waiting a whole TTL after a price change isn't always acceptable. In [[backend/09-caching/04-write-through-and-write-behind/index|Write-Through and Write-Behind]] we look at what a write should do to the cache: delete the copy, write the new value into it, or write to the cache first and the database later.

## Related
<!-- bite: 750991d2-d769-4ca9-b753-a1b204cf5609 -->

- [[architecture/02-building-blocks/02-caching/index|Caching]]: the stampede, cold starts and their fixes, in depth.
- [[backend/09-caching/02-cache-aside-1/index|Cache-Aside 1]]: the pattern these guards protect.
- [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting 1]]: slowing down a bot that asks for missing ids, from the other side.

## About this lesson
<!-- bite: 1aab5cbd-4e6d-4059-8212-4d95ef54a05e -->

- **Level:** intermediate. Part 2 of 2 on cache-aside, backend section 09.
- **Checked:** the lab runs against a throwaway PostgreSQL 18.6 and Valkey 9.0.7 and asserts: 100 concurrent plain cache-aside requests make 100 queries; with `GuardedMenu`, 1 query, all 100 get 5 dishes, and the lock is deleted; 1,000 lookups of order 999,999 make 1,000 queries without negative caching and 1 with it, which stores `none`, and order 42 is still found; 1,000 keys set with `EX 60` have at most 2 different TTLs, and with `withJitter(60)` between 12 and 14, no second holding 150 or more, all between 53 and 66. The "about 77 a second" is 1,000 / 13. Step 6 is the learner's own and isn't in the lab.
