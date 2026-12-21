---
id: a5d804dc-5db2-4536-aeac-ee18d2a4bc1e
---

# Distributed Caching 1: Three Servers, Three Memories

**With several API servers, each server's own cache is fastest but can disagree with the others, so it's paired with a shared Redis and kept in step by messages.**

## What a two-level cache is
<!-- bite: 6eebc9c6-20de-47c5-b549-de6d740e390f -->

Why not just give each API server its own cache? It's the fastest cache there is, but three servers mean three memories that can disagree. A shared Redis behind them, with messages to keep the local copies in step, fixes that.

## Where the cache lives
<!-- bite: 170d457a-ea97-4f67-b04e-54e1018b2f63 -->

Mama Put's API now runs on three servers behind a load balancer, which sends each request to any of them. Each server could keep its own cache, a `Map` in its own memory. Reading it takes no network at all, nanoseconds instead of a fraction of a millisecond. But when server A changes jollof's price and clears its own copy, servers B and C don't know. Two in three requests still see the old price.

A **shared** cache, one Redis that every server uses, agrees with itself: clear the key once and everyone sees it gone. Every read is a network round trip, though, and on a hot key that's thousands of trips a second to one Redis. The usual answer is **two levels**: each server checks its own memory first, then Redis, then the database. On a change, a message tells every server to drop its local copy. This lesson builds all three on three `ApiServer` objects and counts stale reads and trips to Redis.

## Before you start
<!-- bite: c562887d-4e07-4381-969d-118598b5f3e1 -->

You should have finished [[backend/09-caching/06-invalidation-2/index|Invalidation 2]]: you can invalidate one key, or many.

After this lesson you will be able to:

1. Explain why per-server caches disagree after a change.
2. Measure stale reads across servers behind a round-robin load balancer.
3. Build a two-level cache: in-process in front of Redis.
4. Keep local caches in step with Redis pub/sub, and say what happens when a message is missed.

## Where we stopped
<!-- bite: 1188f3b1-cced-465d-84c2-56cf77d22cf2 -->

`cache/` has used one Redis from one process. The lab now makes three `ApiServer` objects in one test process, each with its own memory, standing in for three servers, and sends requests to them in turn as a load balancer would.

## Think of it like this
<!-- bite: 33859819-5c65-4d7b-947c-89eb849ad0e1 -->

Mama Put's stall gets so busy she opens three counters, each with its own boy, and each boy keeps his own slip with jollof's price. She changes the price and tells the boy at counter A, who updates his slip. Customers at counters B and C still pay the old price.

So she puts one big board in the middle that all three boys read. Now everyone agrees, but each boy walks to the board for every customer.

Finally, each boy keeps his own slip again, and Mama Put rings a bell whenever a price changes. At the bell, every boy throws his slip away and checks the board.

**Where the picture stops working.** A boy who's out of the room misses the bell. A server whose connection to Redis drops for a second misses the message just the same, and nobody tells it again.

## Terms used in this lesson
<!-- bite: 7a6d7d6d-d8a6-4f5f-af37-c8c58a4807e9 -->

1. **In-process cache** (or **local cache**): This is a cache in the server's own memory, such as a `Map`. Fastest, but only that server sees it.
2. **Shared cache**: This is one cache, such as Redis, that every server reads and writes.
3. **Two-level cache**: This is a local cache in front of a shared one. L1 is the server's memory, L2 is Redis.
4. **Pub/sub**: This is Redis's messaging: a client `PUBLISH`es a message to a channel, and every client `SUBSCRIBE`d to it receives it.
5. **Round robin**: This is a load balancer sending requests to each server in turn: A, B, C, A, B, C.

## Step 1: one server, both levels
<!-- bite: 230dd1d3-a0d6-448c-95ad-b12667023969 -->

The lab's `prices.sql` has three dishes. In `cache/`, create `servers.ts`:

```ts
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
```

## Step 1: what each piece does
<!-- bite: f3129981-6cd6-4b49-85b0-87b1a2ce121b -->

1. **`LocalCache`** is a `Map` with an expiry on each entry: the in-process cache.
2. **`ApiServer`** takes options: `local` gives it a `LocalCache`, `shared` makes it use Redis.
3. **`price`** reads local, then Redis, then the database, filling the faster levels on the way back. `redisGets` and `dbQueries` count trips.
4. **`setPrice`** updates the database, deletes the Redis key and its own local copy, then publishes the key on the `invalidate` channel.
5. **`listen`** subscribes on a separate connection, because a subscribed connection can only receive. Each message deletes that key from this server's local cache.

## Step 2: local caches only
<!-- bite: ab7023c6-38fb-4455-843b-158deb24bf3c -->

Make three servers with `{ local: true, shared: false }`, send each one request for jollof, then change the price through server A. Now send 300 requests round robin and count how many see ₦2,500.

<details><summary>What you should see</summary>

200 of 300. Server A dropped its copy and reloaded the new price; B and C still had ₦2,500 and served it to every request they got.

</details>

## Stale reads, drawn
<!-- bite: 12e9a753-6228-427c-9858-fb43ad815900 -->

![Of 300 requests after the price change, how many saw the old price: 200 with local caches only, 0 with shared Redis, 0 with local, Redis and pub/sub](../../images/bc-local-stale.svg)

The worse part is what the user sees: refresh the page and the price flips between old and new depending on which server answers. Per-server caches are only safe for data that never changes while the server runs, such as configuration loaded at start-up.

**Done when** you've seen 200 stale reads.

## Step 3: a shared Redis only
<!-- bite: 60a616db-b0f1-433e-ada9-30718912d549 -->

Do the same with `{ local: false, shared: true }`.

<details><summary>What you should see</summary>

0 stale reads: one delete in Redis, and every server misses and loads the new price. But send 3,000 requests and `redisGets` adds up to 3,000. Every request crossed the network to Redis.

</details>

**Done when** you've seen 0 stale reads and 3,000 trips to Redis.

## Step 4: two levels
<!-- bite: d942889a-910c-458e-927c-fdd6f559a605 -->

Now `{ local: true, shared: true }`, and 3,000 requests.

<details><summary>What you should see</summary>

3 trips to Redis, one per server, and 1 database query, from whichever server asked first. The other 2,997 requests were answered from the servers' own memory.

</details>

## Trips to Redis, drawn
<!-- bite: 0ae44c5d-b940-4601-8be8-a3fc88bf0668 -->

![Trips to Redis for 3,000 requests over 3 servers: 3,000 with shared Redis only, 3 with a local cache in front](../../images/bc-redis-gets.svg)

But the local copies are back, so after a change, B and C are stale again. That's what pub/sub is for.

**Done when** you've seen 3 trips to Redis.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py distributed-caching-1/typescript` starts a throwaway PostgreSQL and Redis, runs the checks, and checks this page still shows the same code.

## Step 5: telling every server
<!-- bite: ce635fe2-d74b-4c3f-a323-4837fd1bbc83 -->

Give each server a subscriber connection (`r.duplicate()`, then `connect()`) and call `listen`. Change the price through A, wait 50 ms for the message to arrive, and send 300 requests.

<details><summary>What you should see</summary>

0 stale reads. A published `price:jollof`; B and C received it and dropped their local copies; their next request went to Redis, which A had cleared, then to the database.

</details>

![Two levels: each server checks its own memory, then Redis, then the database; a change is published so every server drops its local copy](../../images/bc-two-level.svg)

**Done when** you've seen 0 stale reads with all three local caches on.

## Step 6: a missed message
<!-- bite: b9ad5d99-45e4-42b6-bdf9-e3e7c523fe15 -->

Pub/sub delivers to whoever is listening at that moment, and nobody else. The lab gives the servers a local TTL of 500 ms, unsubscribes server C (standing in for a connection that dropped for a moment), and changes the price.

<details><summary>What you should see</summary>

100 of 300 requests are stale, every one that went to C. 500 ms later, C's local copy expires and it reads the new price: 0 stale.

</details>

So the local TTL is the backstop, as in [[backend/09-caching/05-invalidation-1/index|Invalidation 1]]: it limits how long a missed message can matter. Keep local TTLs short, seconds rather than minutes, because local copies are where staleness hides. When a subscriber reconnects, it should clear its whole local cache, since it can't know what it missed. For messages that must not be missed, use a stream or queue that keeps them until they're read, which section 10 covers.

**Done when** you've seen 100 stale reads, then 0 after the local TTL.

## Step 7: your turn
<!-- bite: 7f44b6fa-b06f-48d8-9c4c-298fdb50ba17 -->

On your own, without the lab: add a `reconnected()` method to `ApiServer` that empties its whole local cache, and call it from the subscriber's `ready` event (`subscriber.on("ready", …)`). Then repeat Step 6, but have C resubscribe and call `reconnected()` before the 500 ms are up. How many stale reads now?

<details><summary>What you should see</summary>

0 after the reconnect. C threw away everything local, so its next read went to Redis, which had the change. Clearing on reconnect costs a burst of Redis reads from that one server, which is much better than serving stale prices until the TTL.

</details>

**Done when** C serves the new price as soon as it reconnects.

## Check your understanding
<!-- bite: ae4319d2-4c00-4508-8408-5348101b2435 -->

Try each one before you open the answer.

1. <!-- q: exact id="1a6e8d0c" answer="300" -->
   Four servers each keep a local cache only. One of them changes a value and clears its own copy. Of the next 400 requests, sent round robin, how many see the old value?

   <details><summary>Answer</summary>

   300: the three servers that didn't make the change each still have the old copy and serve it to their 100 requests.

   </details>

2. <!-- q: mcq id="c2b95f40" -->
   What does a local cache in front of Redis save?

   - [ ] database queries only
   - [x] the network trip to Redis on most reads
   - [ ] memory on each server
   - [ ] the need to invalidate

   <details><summary>Answer</summary>

   Reads answered from the server's own memory don't go to Redis at all. In the lab, 3,000 requests made 3 Redis trips instead of 3,000.

   </details>

3. <!-- q: mcq id="7e04b3a9" -->
   Why does `listen` use a separate Redis connection?

   - [ ] Redis allows only one channel per connection
   - [x] a connection in subscribe mode can only receive messages, not run other commands
   - [ ] to make messages faster
   - [ ] so messages are saved to disk

   <details><summary>Answer</summary>

   Once a connection subscribes, it only receives. The server needs its normal connection for `GET`, `SET` and `PUBLISH`, so the subscription gets its own.

   </details>

4. <!-- q: mcq id="5f3d1a72" -->
   A server's subscriber is disconnected for 3 seconds, during which a price changes. Its local TTL is 60 seconds. How long can it serve the old price?

   - [ ] 3 seconds
   - [ ] not at all
   - [x] up to 60 seconds, until its local copy expires
   - [ ] for ever

   <details><summary>Answer</summary>

   Pub/sub doesn't keep messages for absent subscribers, so the server never hears about the change. Its local copy lives until its 60-second TTL. Clearing the local cache on reconnect would end it at 3 seconds.

   </details>

5. <!-- q: open id="d48f6b21" -->
   An API on 20 servers caches user permissions in each server's memory for 10 minutes. After an admin removes a user's access, the user can still do things on some requests for up to 10 minutes. Explain why, and design a fix, including what happens if a message is missed.

   <details><summary>Answer</summary>

   The change cleared, at best, one server's copy. The other 19 still hold the old permissions until their 10-minute TTL, so requests that land on them are allowed. Fix: keep the local cache but publish an invalidation (the user's id) whenever permissions change, and have every server subscribe and drop that user's entry. As a backstop for missed messages, shorten the local TTL to seconds for permissions, and clear the whole local cache when a subscriber reconnects. For something as sensitive as access, consider not caching it locally at all, or checking a version number in Redis on each request.

   </details>

## Before moving on
<!-- bite: f5f89d22-d208-476e-8335-763b649e82ea -->

Two levels made reads fast and pub/sub kept them in step, all with one Redis. When the cache itself outgrows one Redis server, in memory or in requests a second, the keys have to be spread over several. In [[backend/09-caching/08-distributed-caching-2/index|Distributed Caching 2]] we spread 10,000 keys over several real cache nodes. We compare the two ways of choosing a node by how many keys miss when a node dies or one is added, and look at the one hot key no spreading can help.

## Related
<!-- bite: 8608a6a1-8840-4230-bea1-3362c8de41c0 -->

- [[backend/09-caching/06-invalidation-2/index|Invalidation 2]]: invalidating many keys in Redis itself.
- [[architecture/02-building-blocks/02-caching/index|Caching]]: in-process against shared caches, in depth.
- [[backend/02-networking-and-protocols/index|Networking and protocols]]: what one network round trip costs.

## About this lesson
<!-- bite: 4b18b5b3-cb32-4896-96b7-45a06772ad23 -->

- **Level:** intermediate. Part 1 of 2 on distributed caching, backend section 09.
- **Checked:** the lab runs against a throwaway PostgreSQL 18.6 and Valkey 9.0.7, with three `ApiServer` objects in one process, and asserts: with local caches only, 200 of 300 round-robin requests after a change see the old price; with shared Redis only, 0, and 3,000 requests make 3,000 Redis `GET`s; with both, 3,000 requests make 3 `GET`s and 1 query; with pub/sub, 0 stale after a 50 ms wait; with one subscriber unsubscribed and a 500 ms local TTL, 100 stale, then 0 after the TTL. Durable streams are from Redis's documentation, not run here. Step 7 is the learner's own and isn't in the lab.
