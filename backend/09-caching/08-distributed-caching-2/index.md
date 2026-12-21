---
id: f1af3b48-c297-4955-a313-17372e10be1d
---

# Distributed Caching 2: Keys Spread Over Several Cache Nodes

**When one cache server isn't enough, keys are spread over several, and the way each key's node is chosen decides how many keys miss when a node dies or a new one is added.**

## What spreading keys over cache nodes involves
<!-- bite: 5881ae04-b35f-4cb3-bb93-fcb2f7acee0f -->

What happens when one Redis isn't enough? The keys are spread over several. The rule that picks each key's node decides what happens when a node dies or a new one joins: a few keys miss, or almost all of them do.

## Why spread a cache
<!-- bite: 9f9c767b-9208-4155-b111-c4583a548d7d -->

One Redis holds what fits in its memory and serves what one machine can. When Mama Put's cache outgrows that, the keys are split over several cache **nodes**. Each key lives on one node, and every API server must agree which.

The simplest rule is the one from [[backend/06-data-modelling/09-sharding-1/index|Sharding 1]]: hash the key, divide by the number of nodes. For a cache there's a twist. When a node dies, nothing is lost for good, because the database has it all. But every key that now maps somewhere else misses, and every miss is a database query. A rule that moves most keys when one node goes turns a small failure into a flood of queries. This lesson spreads 10,000 keys over real cache nodes, kills one and adds one, and counts the misses under two rules: `hash % n` and a **hash ring**.

## Before you start
<!-- bite: 191e117a-e203-4724-ae2e-fa853429fea1 -->

You should have finished [[backend/09-caching/07-distributed-caching-1/index|Distributed Caching 1]], and [[backend/06-data-modelling/10-sharding-2/index|Sharding 2]], which counted how many keys `hash % n` moves.

After this lesson you will be able to:

1. Choose a cache node per key with `hash % n`, and with a hash ring.
2. Count the misses when a node is removed or added, under each.
3. Keep serving when a node dies before anyone removes it.
4. Spread one hot key's reads by keeping several copies.

## Where we stopped
<!-- bite: c6c7d9a9-ff51-4cc9-b852-9b59398aa7df -->

`cache/` has a two-level cache with one Redis behind it. Today's lab starts four Redis servers, `cache-1` to `cache-4`, and `nodes.ts` decides which one each key goes to. The "database" in this lab is a counter: every miss adds 1, which is the number we care about.

## Think of it like this
<!-- bite: 729ee11c-8559-4c68-aeea-51eaaf90c1bd -->

Mama Put's slips no longer fit on one counter, so she uses three: slips for some dishes on counter 1, some on 2, some on 3. The rule for which counter: add up the letters of the dish's name in a special way, divide by 3, and use the remainder.

Counter 3's table collapses. Now there are 2 counters, so she divides by 2, and almost every slip's remainder changes. Slips that were sitting safely on counters 1 and 2 are now "on the wrong counter", and the boys go to the kitchen for nearly everything.

Her cleverer rule: draw a big circle on the floor, and mark each counter at many places round it. Each dish goes to the next counter mark round the circle from its own spot. When counter 3 collapses, only the dishes that were going to counter 3 need a new home; everything else stays put.

**Where the picture stops working.** The circle doesn't share the dishes out perfectly evenly. With a few marks per counter, one counter can end up with noticeably more than another.

## Terms used in this lesson
<!-- bite: 8a68db36-947b-4aa2-b715-fc295d9d1f5c -->

1. **Cache node**: This is one cache server holding part of the keys.
2. **Client-side sharding**: This is the API server, not the cache, deciding which node a key lives on.
3. **Hash ring** (or **consistent hashing**): This is placing each node at many points around a circle of hash values. A key goes to the first node point at or after its own hash.
4. **Virtual node**: This is one of the many points a real node has on the ring. More points spread keys more evenly.
5. **Hot key**: This is one key read far more than others, which loads the one node holding it.

## Step 1: two ways to pick a node
<!-- bite: 31f53713-1a94-4d4d-9912-49a93b7a6b1d -->

In `cache/`, create `nodes.ts`:

```ts
import { crc32 } from "node:zlib";
import type { createClient } from "redis";

type Redis = ReturnType<typeof createClient>;

// Way 1: hash the key, divide by the number of nodes. Even, but change the number of nodes and most keys move.
export function byModulo(nodes: string[]) {
  return (key: string) => nodes[crc32(key) % nodes.length];
}

// Way 2: a hash ring. Each node is placed at 200 points around a circle of numbers; a key goes to the first
// point at or after its own hash. Adding or removing a node only moves the keys next to its points.
export function byRing(nodes: string[], pointsPerNode = 200) {
  const ring = nodes
    .flatMap((node) => Array.from({ length: pointsPerNode }, (_, i) => ({ at: crc32(`${node}#${i}`), node })))
    .sort((a, b) => a.at - b.at);
  return (key: string) => {
    const h = crc32(key);
    let lo = 0, hi = ring.length;               // binary search for the first point at or after h
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (ring[mid].at < h) lo = mid + 1; else hi = mid;
    }
    return ring[lo % ring.length].node;         // past the last point, wrap round to the first
  };
}

// A cache spread over several Redis nodes. A node that errors is treated as a miss, so the request
// goes to the database instead of failing.
export class SpreadCache {
  clients: Map<string, Redis>;
  pick: (key: string) => string;
  gets = new Map<string, number>();
  constructor(clients: Map<string, Redis>, pick: (key: string) => string) {
    this.clients = clients;
    this.pick = pick;
  }

  async get(key: string): Promise<string | null> {
    const node = this.pick(key);
    this.gets.set(node, (this.gets.get(node) ?? 0) + 1);
    return this.clients.get(node)!.get(key).catch(() => null);
  }

  async set(key: string, value: string) {
    await this.clients.get(this.pick(key))!.set(key, value, { expiration: { type: "EX", value: 3600 } })
      .catch(() => {});
  }
}
```

## Step 1: what each piece does
<!-- bite: 247a2136-d665-467b-8494-75d44024e6ed -->

1. **`byModulo`** returns a function that picks `nodes[crc32(key) % nodes.length]`.
2. **`byRing`** builds the ring once: 200 points per node, each at the hash of `name#i`, sorted. To pick, it hashes the key and binary-searches for the first point at or after it, wrapping round to the start past the end.
3. **`SpreadCache`** sends each `get` and `set` to the chosen node's client, and counts gets per node.
4. **`.catch`** treats a node that errors as a miss, so a dead node slows requests down instead of failing them.

Nodes are given fixed names (`cache-1` …) rather than addresses, so every API server builds the same ring, and moving a node to a new address doesn't move its keys.

## Step 2: 10,000 keys over 3 nodes
<!-- bite: 5f69e5da-29ea-4c03-950b-73d2fbabd20e -->

Count how many of `order:1` to `order:10000` each rule puts on each of `cache-1`, `cache-2` and `cache-3`.

<details><summary>What you should see</summary>

Modulo: 3,232, 3,346 and 3,422. The ring: 3,680, 2,920 and 3,400. Modulo is more even here. The ring is lumpier because 200 points per node still leaves uneven gaps between them. More points, or a better hash than `crc32`, evens it out.

</details>

![A hash ring: each node is placed at 200 points around a circle, and a key goes to the next point clockwise](../../images/bc-ring.svg)

**Done when** you have both spreads.

## Step 3: a node is removed
<!-- bite: 67b3b0bd-517f-4e72-82c8-81ef7aa4fe2b -->

Warm the cache: read all 10,000 keys through 3 nodes, so each is loaded once and cached. Now remove `cache-3` from the list, as an operator would after it died, and read all 10,000 again. Count the misses, first with modulo, then (from a fresh warm cache) with the ring. Predict both.

<details><summary>What you should see</summary>

Modulo: 6,672 misses. That's `cache-3`'s 3,422 keys, which are gone, plus 3,250 keys from the healthy nodes that now divide by 2 and land somewhere else. The ring: 3,400, exactly `cache-3`'s keys. Every other key's next point round the ring hasn't changed.

</details>

## Step 4: a node is added
<!-- bite: fa045e95-24cd-4c88-8180-d6b9b580ac50 -->

Warm 3 nodes again, then add `cache-4` and read everything.

<details><summary>What you should see</summary>

Modulo: 7,546 misses, three-quarters of the cache. The ring: 2,487, the keys whose nearest point is now one of `cache-4`'s. Those are about what a fourth node should take.

</details>

## Misses, drawn
<!-- bite: 8881759c-ee8a-4fcd-83ff-0ea05bda09a2 -->

![Of 10,000 cached keys, how many miss after the nodes change: 6,672 and 3,400 when cache-3 is removed, 7,546 and 2,487 when cache-4 is added](../../images/bc-node-changes.svg)

With a cache, each of those misses is a database query, all arriving the moment the node list changes: the stampede from [[backend/09-caching/03-cache-aside-2/index|Cache-Aside 2]], across the whole cache. That's why caches spread over nodes use a ring, or the fixed slots Redis Cluster uses (16,384 of them, the same idea as Sharding 2's buckets), and never plain modulo.

**Done when** you have all four miss counts.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py distributed-caching-2/typescript` starts a throwaway PostgreSQL and four Redis servers, runs the checks, and checks this page still shows the same code.

## Step 5: a node dies before anyone notices
<!-- bite: 5f0fa7b9-351b-41c5-9a86-d87628545d18 -->

Removing a node is a decision. Before it's made, the node is just gone. The lab warms 3 nodes with modulo, then shuts `cache-3` down for real (`SHUTDOWN NOSAVE`) and reads all 10,000 keys with the list unchanged.

<details><summary>What you should see</summary>

3,422 misses, `cache-3`'s keys, and no request fails: each `get` to the dead node errors, the `.catch` makes it a miss, and the value comes from the database. Its `set` fails silently too, so those keys miss again on every read until the node is back or removed.

</details>

Notice the trade. Leaving the dead node in the list costs its keys on every read, but moves nothing else. Removing it under modulo would cost 6,672 misses at once. In practice a client marks a node dead after a few failures, waits, and tries again, and a ring makes removing it cheap.

**Done when** you've seen 3,422 misses and no errors.

## Step 6: one hot key
<!-- bite: 5a8a5b40-66f6-4fd3-be28-4093b2a98785 -->

The menu is read on every page. Read `menu` 3,000 times, then count gets per node.

<details><summary>What you should see</summary>

All 3,000 on one node, `cache-1`; the others get nothing. Then read three copies, `menu#0`, `menu#1` and `menu#2`, choosing one per request in turn: 1,000 on each node.

</details>

## The hot key, drawn
<!-- bite: 350a88f0-44d7-4dd6-96c0-256ef85e4526 -->

![A hot key: 3,000 reads of one key all hit one node; three copies of it spread the reads](../../images/bc-hot-key.svg)

No spreading rule helps one key: it has one hash, so it lives on one node, and that node takes all its traffic. Copies under different names put it on several nodes, at the cost that a change must update or delete every copy. The other fix is the one from [[backend/09-caching/07-distributed-caching-1/index|Distributed Caching 1]]: a local cache on each API server, so the hottest keys rarely leave the server at all.

**Done when** you've seen 3,000 on one node, then 1,000 on each.

## Step 7: your turn
<!-- bite: 86ea9be3-27b4-4850-b7ef-8f92144ca2cc -->

On your own, without the lab: change `byRing`'s points per node to 20, then to 1,000, and print the spread of 10,000 keys over 3 nodes for each. Then, for each, count how many keys move when `cache-4` is added. What do more points buy, and what do they cost?

<details><summary>What you should see</summary>

With 20 points the spread is very uneven, one node holding far more than a third. With 1,000 it's close to even. The number of moved keys stays roughly what the new node takes, about a quarter, whatever the points. More points cost memory and build time for the ring, still tiny at a few thousand entries, and a slightly longer binary search. Libraries usually use 100 to 200 points with a better hash than `crc32`.

</details>

**Done when** you can say how points per node changes the spread.

## Check your understanding
<!-- bite: c08aa532-152d-45f5-b7e9-d17cc7922093 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8d3c1f05" -->
   A cache uses `hash(key) % 5` over 5 nodes. One node dies and is removed, leaving `% 4`. Roughly what share of all keys miss?

   - [ ] about 20%
   - [ ] about 25%
   - [x] about 80%
   - [ ] none

   <details><summary>Answer</summary>

   About 80%. A key keeps its node only if its hash gives the same remainder divided by 5 and by 4, which is about 1 key in 5. The rest, including keys whose node is healthy, now map elsewhere and miss.

   </details>

2. <!-- q: exact id="f60e2b8d" answer="3400" -->
   On the lab's ring, `cache-3` held 3,400 of 10,000 keys. It's removed. How many keys miss on the next full read?

   <details><summary>Answer</summary>

   3,400: only the removed node's keys. Every other key's next point on the ring belongs to the same node as before.

   </details>

3. <!-- q: mcq id="2b7a9e64" -->
   Why give cache nodes fixed names like `cache-1` on the ring, rather than their addresses?

   - [ ] names hash faster
   - [x] so moving a node to a new address doesn't move its keys, and every server builds the same ring
   - [ ] Redis requires names
   - [ ] addresses can't be hashed

   <details><summary>Answer</summary>

   The ring's points come from hashing the names. If they came from addresses, replacing a machine (a new IP) would move all of its points, and its keys, around the ring.

   </details>

4. <!-- q: mcq id="c95e0d13" -->
   One key, `homepage`, gets 50,000 reads a second, and its node is overloaded while others are idle. What helps?

   - [ ] switching from modulo to a ring
   - [ ] adding more nodes
   - [x] a local cache on each API server, or several copies of the key under different names
   - [ ] a longer TTL

   <details><summary>Answer</summary>

   One key always lives on one node, whatever the rule or the number of nodes. Serving it from each API server's memory, or spreading copies (`homepage#0` to `#n`) over nodes, spreads the load.

   </details>

5. <!-- q: open id="0a4d7c96" -->
   A team runs 6 cache nodes with client-side `hash % 6`. During a deploy, one node restarts, the client config briefly lists 5 nodes, and the database is overwhelmed. Explain what happened, and two changes that would have kept the database safe.

   <details><summary>Answer</summary>

   With 5 nodes listed, `hash % 5` sent about 5 in 6 keys to a different node from where they were cached. Nearly the whole cache missed at once, and every miss became a database query: a cache-wide stampede. Changes: use a hash ring (or fixed slots, like Redis Cluster) so only the restarting node's keys, about 1 in 6, miss. And don't remove a node from the list for a brief restart: treat its errors as misses for those keys only, and protect the database with request coalescing (a lock or single flight) so each missed key is loaded once.

   </details>

## Before moving on
<!-- bite: 8bad98fa-9112-403c-b44a-84efd560a994 -->

That's the section. A cache is a copy kept closer than the database: in Redis, in a server's own memory, or spread over many nodes. Every lesson came back to the same two costs: the copy can be wrong (staleness, races, missed messages), and when it's missing, the database pays (stampedes, missing keys, nodes changing). Next, section 10 takes on the other half of making a backend scale: work that doesn't have to happen inside the request at all, handed to queues and background workers.

## Related
<!-- bite: b342bf9e-484f-46ef-aa09-0be1d4ccd434 -->

- [[backend/06-data-modelling/10-sharding-2/index|Sharding 2]]: buckets and moving keys, for data that must not be lost.
- [[backend/09-caching/07-distributed-caching-1/index|Distributed Caching 1]]: local caches, which also help hot keys.
- [[architecture/02-building-blocks/02-caching/index|Caching]]: hot keys and distributed caches, in depth.

## About this lesson
<!-- bite: fcdfd67f-2b4a-493b-a93e-57c9718697ef -->

- **Level:** intermediate. Part 2 of 2 on distributed caching, and the last lesson of backend section 09.
- **Checked:** the lab starts four throwaway Valkey 9.0.7 servers and asserts: 10,000 keys spread 3,232, 3,346 and 3,422 under modulo and 3,680, 2,920 and 3,400 on the ring; after warming, removing `cache-3` causes 6,672 misses under modulo and 3,400 on the ring; adding `cache-4` causes 7,546 and 2,487; with `cache-3` shut down and still listed, 3,422 misses and no errors; 3,000 reads of `menu` all go to one node, and three copies get 1,000 each. `scripts/diagrams/backend_cache.py` recomputes every spread and miss count with Python's `zlib.crc32`, and finds `menu` on `cache-1`. Redis Cluster's 16,384 slots are from its documentation, not run here. Step 7 is the learner's own and isn't in the lab.
