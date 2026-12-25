---
id: a4562b6e-f92b-43a1-ae68-183cbf570809
---

# Redis 1: A Store Kept in Memory

**Redis is a database that keeps everything in memory, so it answers in a fraction of a millisecond, which makes it the usual place to keep a cache.**

## What Redis is
<!-- bite: eeacdb9f-a8cc-432d-9369-3eae9b0a2ae9 -->

PostgreSQL keeps its data on disk, in tables, and answers questions with a planner and indexes. That's what you want for orders. But many requests ask the same simple thing again and again ("what's on the menu?"), and running a query each time is wasted work.

**Redis** is a different kind of store. It holds keys and values in memory, has no tables or joins, and answers a lookup by key in microseconds. Each key can expire by itself after a set time. When it's full, it can throw old keys away to make room. Those three things, speed, expiry and making room, are what make it a good cache. This lesson uses Redis directly before caching anything: its kinds of value, counting safely, expiry, and what happens when memory runs out.

## Before you start
<!-- bite: 6d6083d0-1c18-4985-8c22-0edd7a3f1433 -->

You should have finished [[backend/06-data-modelling/10-sharding-2/index|Sharding 2]]. You also need Redis, or Valkey, the open-source fork that answers the same commands: `sudo dnf install valkey`, `brew install valkey`, or `docker run -d -p 6379:6379 valkey/valkey:9`. Check with `redis-cli ping` (or `valkey-cli ping`): it should answer `PONG`.

After this lesson you will be able to:

1. Store strings, counters and hashes in Redis from TypeScript.
2. Give a key an expiry and see it disappear.
3. Explain why `INCR` counts correctly when "read, add 1, write" doesn't.
4. Set a memory limit and choose what Redis does when it's reached.

## Where we stopped
<!-- bite: e8d43aeb-048e-498e-bc3f-ddae82839e24 -->

`store/` has Mama Put's PostgreSQL, shaped and split in section 06. This section adds a second folder beside it, `cache/`, with a Redis connection and the caching code the API will use. The labs start a throwaway PostgreSQL and a throwaway Redis for every run.

## Think of it like this
<!-- bite: fcda6511-949b-4ebb-95a9-d2ecf0f7744d -->

PostgreSQL is Mama Put's big ledger in the back office: everything written down properly, but you have to walk there and look things up. Redis is the chalkboard by the counter. It's quick to read and quick to change, but it only holds what fits, and it gets wiped now and then.

Some things on the chalkboard rub themselves out at the end of the day, like "today's special: ofada". And when the board is full, Mama Put rubs out whatever nobody has looked at for longest, to make room.

**Where the picture stops working.** If the chalkboard is wiped, nothing is lost for good, because the ledger still has it all. That's only true if you use Redis as a cache. If it's the only place something is kept, a wipe loses it, and [[backend/09-caching/04-write-through-and-write-behind/index|lesson 04]] shows exactly that.

## Terms used with Redis
<!-- bite: b976a5bd-ee44-4b3a-aca3-90731acf36b3 -->

1. **Key**: This is the name a value is stored under, such as `dish:jollof`. Redis is one big table of keys.
2. **String**: This is the simplest value: text or a number, stored under one key.
3. **Hash**: This is a value made of named fields, like a small object: `{ price_kobo, portions }` under `dish:jollof`.
4. **TTL** (time to live): This is how long a key has before Redis deletes it. `EX 60` sets 60 seconds.
5. **Atomic**: This describes a command that happens in one step. Nothing else can run in the middle of it.
6. **Eviction**: This is Redis deleting keys on its own to stay under its memory limit.

## Step 1: connect
<!-- bite: 8a286e4a-ba13-48ff-8fe1-3d45ee87071d -->

In `cache/`, run `npm init -y && npm install redis pg`, then create `keys.ts`:

```ts
import { createClient } from "redis";

export type Redis = ReturnType<typeof createClient>;

export async function connect(url = process.env.REDIS_URL): Promise<Redis> {
  const r = createClient({ url });
  await r.connect();
  return r;
}

// Today's special: a string that deletes itself after `seconds`.
export async function setSpecial(r: Redis, dish: string, seconds: number) {
  await r.set("special", dish, { expiration: { type: "EX", value: seconds } });
}

// Counting how often a dish's page is viewed, two ways.
// By hand: read the number, add 1, write it back. Two requests at once both read the same number.
export async function addViewByHand(r: Redis, dish: string) {
  const n = Number((await r.get(`views:${dish}`)) ?? 0);
  await r.set(`views:${dish}`, String(n + 1));
}

// INCR: Redis adds 1 itself, one command at a time, so no request's +1 is lost.
export async function addView(r: Redis, dish: string): Promise<number> {
  return r.incr(`views:${dish}`);
}

// A dish as a hash: several named fields under one key, each readable and changeable on its own.
export async function saveDish(r: Redis, dish: string, priceKobo: number, portions: number) {
  await r.hSet(`dish:${dish}`, { price_kobo: String(priceKobo), portions: String(portions) });
}

export async function sellPortion(r: Redis, dish: string): Promise<number> {
  return r.hIncrBy(`dish:${dish}`, "portions", -1);
}
```

## Step 1: what each piece does
<!-- bite: 21989384-955b-4ac9-aec9-37a61d703045 -->

1. **`createClient({ url })`** makes a connection; `REDIS_URL` is `redis://127.0.0.1:6379` on a default install. `await r.connect()` opens it.
2. **`r.set(key, value, { expiration })`** stores a string; `EX` is seconds, `PX` milliseconds.
3. **`addViewByHand`** reads a count, adds 1 in TypeScript, and writes it back. **`addView`** asks Redis to add 1 itself, with `INCR`.
4. **`hSet` and `hIncrBy`** store a hash and change one of its fields without touching the others.

Values come back as strings: Redis doesn't store numbers as their own type, so `INCR` works on a string that looks like a whole number.

## Step 2: a key that expires
<!-- bite: 7bee765d-fffc-4c5c-9219-39e5c42d1076 -->

Write `look.ts` that connects, calls `setSpecial(r, "ofada", 1)`, prints `await r.get("special")` and `await r.ttl("special")`, waits 1.1 seconds, and prints `get` again.

<details><summary>What you should see</summary>

`ofada` and a TTL of `1` (or `0`, a moment later), then `null`. Redis deleted the key by itself. You didn't run a job, and nothing in your code remembers it had an expiry.

</details>

This is what makes a cache safe to fill: every copy can carry its own deadline, after which it's gone and the next read goes back to the source.

**Done when** you've seen `ofada`, then `null`.

## Step 3: 100 views at once
<!-- bite: 53e81b06-c971-4739-a719-c380bdb87d79 -->

Two requests that each read a count, add 1 and write it back can both read the same number. Predict, then run both:

```ts
await Promise.all(Array.from({ length: 100 }, () => addViewByHand(r, "jollof")));
await Promise.all(Array.from({ length: 100 }, () => addView(r, "suya")));
console.log(await r.get("views:jollof"), await r.get("views:suya"));
```

<details><summary>What you should see</summary>

`1` and `100`. All 100 by-hand requests sent their `GET` before any of them sent a `SET`, so all read 0 and all wrote 1. `INCR` is one atomic command: Redis runs commands one at a time, so each `INCR` sees the one before.

</details>

## Step 3: the counts, drawn
<!-- bite: da296b86-1a21-41e3-a423-2ae20029576b -->

![100 views counted at the same moment: read, add 1, write back counts 1; INCR counts 100](../../images/bc-incr-race.svg)

It's the lost update from [[backend/05-database-internals/08-transactions-2/index|Transactions 2]] again, and the fix is the same idea: let the store do the change in one step.

**Done when** you've seen 1 and 100.

## Step 4: a hash, and how much memory it takes
<!-- bite: e46722da-da2c-4313-ae51-83f0de6a2ecb -->

`saveDish(r, "jollof", 250000, 40)` stores a hash; `r.hGetAll("dish:jollof")` returns `{ price_kobo: '250000', portions: '40' }`. `sellPortion(r, "jollof")` returns 39 and leaves the price alone.

![Redis keeps keys in memory; each key holds a string, a counter or a hash, and any key can have an expiry](../../images/bc-redis-types.svg)

Now ask how big each key is: `await r.memoryUsage("dish:jollof")` and `await r.memoryUsage("views:suya")`.

<details><summary>What you should see</summary>

72 bytes for the jollof hash and 32 for the counter. That includes the key's name and Redis's own bookkeeping, so a million small keys take tens of megabytes. Memory is the budget a cache is planned against.

</details>

**Done when** you have both sizes.

## Step 5: when memory runs out
<!-- bite: efd1e113-02b3-46ee-95f4-abba34775742 -->

A cache has a limit, and should behave sensibly at it. Set one, then write 20,000 keys of 100 bytes each:

```ts
await r.configSet({ maxmemory: "2mb", "maxmemory-policy": "noeviction" });
```

<details><summary>What you should see</summary>

About 5,700 keys are stored, then every write fails with `OOM command not allowed when used memory > 'maxmemory'`. About 14,300 writes are refused. `noeviction` is the default: Redis won't delete anything you didn't ask it to.

</details>

Now flush, set `"maxmemory-policy": "allkeys-lru"`, and write the same 20,000 keys.

<details><summary>What you should see</summary>

No errors. About 7,300 keys remain, and `INFO stats` shows `evicted_keys` for the rest. `k:0`, the first key written, is gone: LRU means "least recently used", so the keys nobody has read for longest go first.

</details>

## Eviction, drawn
<!-- bite: 6c068bb1-1714-4a0c-b8b6-207349bba1bd -->

![Writing 20,000 small keys into 2 MB: noeviction refuses writes once full; allkeys-lru throws out the least recently used keys instead](../../images/bc-eviction.svg)

For a cache, `allkeys-lru` (or `allkeys-lfu`, least *frequently* used) is right. An evicted copy just means a miss, and the next read reloads it from the database. An error on write would break the request that tried to cache something. For data that lives only in Redis, `noeviction` is right, because silently deleting it would lose it. That's why one Redis shouldn't be both a cache and a store for something that matters.

## Why the counts vary
<!-- bite: ee6ced31-bf7b-47a2-b65c-a209119090ce -->

The counts are "about" because Redis's LRU is an estimate. It samples a few keys and evicts the oldest of the sample, so the exact numbers move a little from run to run.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py redis-1/typescript` starts a throwaway PostgreSQL and Redis, runs the checks, and checks this page still shows the same code.

## Step 6: your turn
<!-- bite: 142cf28c-edf3-4d6d-a436-492dcd9f41e0 -->

On your own, without the lab: Mama Put wants to limit each phone number to 5 orders a minute. Write `allowOrder(r, phone)` using `INCR` and an expiry, so the first order in a minute starts a count that disappears 60 seconds later. Call it 7 times quickly for one phone and print the results.

<details><summary>What you should see</summary>

```ts
const n = await r.incr(`orders:${phone}`);
if (n === 1) await r.expire(`orders:${phone}`, 60);
return n <= 5;
```

That gives `true` 5 times, then `false` twice. This is a fixed-window rate limiter, the one from [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting 1]], now kept in Redis so every API server shares the count.

</details>

**Done when** the sixth and seventh calls return `false`.

## Check your understanding
<!-- bite: 5ec57c16-1313-444a-b1a8-5c08a0d4ca9c -->

Try each one before you open the answer.

1. <!-- q: mcq id="5d2a8c17" -->
   A key is set with `SET session:9 "..." EX 1800`. What happens after 30 minutes if nobody touches it?

   - [ ] it stays until Redis restarts
   - [x] Redis deletes it
   - [ ] it moves to disk
   - [ ] it's renamed

   <details><summary>Answer</summary>

   `EX 1800` gives it 1,800 seconds, 30 minutes, to live. After that Redis deletes it by itself, and `GET` returns nothing.

   </details>

2. <!-- q: exact id="8f41b0e3" answer="50" -->
   50 requests each run `INCR likes:7` at the same moment, starting from nothing. What is `likes:7` afterwards?

   <details><summary>Answer</summary>

   50. `INCR` is atomic, so every request's +1 counts, however many arrive together.

   </details>

3. <!-- q: mcq id="c6e93a20" -->
   A Redis used only as a cache hits its memory limit and every write starts failing with `OOM`. What should change?

   - [ ] nothing: OOM is expected
   - [x] the eviction policy, to `allkeys-lru` or `allkeys-lfu`
   - [ ] the TTLs, to longer ones
   - [ ] the client library

   <details><summary>Answer</summary>

   It's running with `noeviction`, the default, so it refuses writes when full. For a cache, evicting the least recently (or frequently) used keys is right: a lost copy is only a miss.

   </details>

4. <!-- q: mcq id="1b7f4d95" -->
   Why should Redis not be the only place an order is stored, when it's set up as a cache?

   - [ ] Redis can't store JSON
   - [ ] Redis is slower than PostgreSQL for writes
   - [x] with eviction or a restart without persistence, the order can be deleted and nothing else has it
   - [ ] Redis keys can't be longer than 64 characters

   <details><summary>Answer</summary>

   A cache is allowed to lose things: eviction deletes keys to make room, and a restart without persistence starts empty. That's fine for copies, and a lost order for anything only stored there.

   </details>

5. <!-- q: open id="e3a07c58" -->
   A teammate writes a "seats left" counter for an event as: read the number from Redis, subtract 1 in code, write it back. Under load, more tickets are sold than there are seats. Explain why, and fix it in one Redis command, including how to stop it going below zero.

   <details><summary>Answer</summary>

   Two requests read the same number before either writes, so both subtract from it and one sale is lost from the count: a lost update. `DECR seats:event9` does the subtraction atomically in Redis. To stop at zero, check the result: if `DECR` returns a negative number, `INCR` it back and refuse the sale. Or use a short Lua script that checks and decrements in one step.

   </details>

## Before moving on
<!-- bite: 5e284d46-c9c4-44fc-bb5a-3bf8cebbcb6b -->

Redis can store a value, count safely, forget on schedule, and make room when full. Next we put it in front of PostgreSQL. In [[backend/09-caching/02-cache-aside-1/index|Cache-Aside 1]] the menu endpoint, which runs a 50-millisecond query on every request, learns to look in Redis first, and we count how many of 200 requests still reach the database.

## Related
<!-- bite: 1fdf08bc-e687-4e5c-85bc-921b584aae2c -->

- [[architecture/02-building-blocks/02-caching/index|Caching]]: the ideas behind every lesson in this section, with a cache built from scratch.
- [[databases/40-nosql-models-1|NoSQL Models]]: key-value stores, and where Redis sits among them.
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: the lost update that `INCR` avoids.

## About this lesson
<!-- bite: 1308f4a3-7fc1-4055-a20f-4a7bd32eeb34 -->

- **Level:** intermediate. Part 1 of the Redis lessons, and the first lesson of backend section 09.
- **Checked:** the lab runs against a throwaway Valkey 9.0.7 (which reports itself as Redis 7.2.4) with the `redis` client 6.3.1, and asserts: `special` reads `ofada`, then `null` after 1.1 seconds; 100 concurrent by-hand increments leave `1` and 100 `INCR`s leave `100`; the jollof hash reads back as stored and `hIncrBy` returns 39; `MEMORY USAGE` is 72 bytes for the hash and 32 for the counter; with 2 MB and `noeviction`, between 5,000 and 6,500 of 20,000 keys are kept and the rest refused with `OOM`; with `allkeys-lru`, none is refused, between 6,500 and 8,000 are kept, the evicted count covers the rest, and `k:0` is gone. The "about 5,700" and "about 7,300" are typical runs. Step 6 is the learner's own and isn't in the lab.
