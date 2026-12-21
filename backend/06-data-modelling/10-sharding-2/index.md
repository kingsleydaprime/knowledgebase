---
id: 21500234-6958-4ac0-a767-27be5b17e55a
---

# Sharding 2: Adding a Shard Without Moving Everyone

**Adding a shard means moving some customers to it, and the design decides whether that's a fifth of them or four-fifths.**

## What adding a shard involves
<!-- bite: 7e72c94e-39e3-4f4f-a19e-a756fb1129e2 -->

What happens to the customers when a fifth database joins four? Some of them have to move to it. With a good design about a fifth move; with routing by `% 4` turned into `% 5`, most of them do.

## Why adding a shard is the hard part
<!-- bite: 7dcbe31a-aebe-4b8f-b223-8d1fdf4c156f -->

[[backend/06-data-modelling/09-sharding-1/index|Sharding 1]] put each customer on shard `crc32(phone) % 4`. It spreads evenly, and it's simple. Then Mama Put needs a fifth shard. The formula becomes `% 5`, and a customer stays put only if their hash gives the same remainder divided by 4 and by 5. Most don't. Almost every customer would have to be copied to a different server, while orders keep arriving.

The fix is to stop tying customers to shards directly. Hash each customer into one of a fixed number of **buckets**, 64 here, which never changes. Then keep a small map of which shard holds which bucket. Adding a shard moves a few whole buckets onto it, and every other customer stays where they are. This lesson counts the moves both ways, moves the buckets for real across five databases, and fixes a second problem along the way: two shards handing out the same order id.

## Before you start
<!-- bite: 0ed4a38c-d0c5-4502-8923-f77be74921f0 -->

You should have finished [[backend/06-data-modelling/09-sharding-1/index|Sharding 1]]: you've routed customers to four databases and counted fan-out queries.

After this lesson you will be able to:

1. Work out how many keys move when `hash % n` gains a shard.
2. Route through a fixed set of buckets and a bucket map, and add a shard by reassigning buckets.
3. Move a bucket's rows from one database to another, and say what has to happen during the move.
4. Make ids that are unique across shards.

## Where we stopped
<!-- bite: f7a093b2-a7f6-4944-b776-6152fc10d6d0 -->

`store/model/` has `shards.ts`, routing by `crc32(phone) % 4` over four databases. Today it gains `buckets.ts`, a fifth database, and a new `shard.sql` in which every row records its bucket.

## Think of it like this
<!-- bite: 6d1cf0c9-b753-471f-80d4-29cc34dd090e -->

Mama Put has four order books, and puts each customer in a book by working out "their number, divided by 4, what's left over". She buys a fifth book. Now it's "divided by 5", and nearly every customer's leftover changes. She'd have to recopy four-fifths of every book.

So she does it differently. She sorts customers into 64 small folders, by "their number divided by 64", and that never changes. Then she puts 16 folders in each book. When the fifth book arrives, she takes 3 folders out of each of the four books and puts those 12 into the new one. Only the customers in those 12 folders have moved.

**Where the picture stops working.** On a shelf, moving a folder is one move. Between servers, a bucket's rows are copied while orders keep coming in, and for a moment the bucket's orders are in two places. The moment has to be managed.

## Terms used in this lesson
<!-- bite: c595b97b-d292-415f-92ad-360537ac81a2 -->

1. **Resharding**: This is changing how data is split across shards, such as adding a shard, and moving the rows that end up somewhere new.
2. **Bucket**: This is one of a fixed set of groups the keys are hashed into, sometimes called a virtual shard or slot. A key's bucket never changes.
3. **Bucket map**: This is the small table saying which shard holds each bucket. The router reads it; resharding changes it.
4. **Consistent hashing**: This is another way to get the same effect, placing shards and keys on a ring so adding a shard moves only the keys next to it.
5. **Cutover**: This is the moment the map switches and new writes for a moved bucket start going to its new shard.

## Step 1: what `% 5` would move
<!-- bite: 38d517e9-9d29-4de3-8a4f-765e047770a1 -->

In a scratch file, count how many of Sharding 1's 2,000 customers would change shard if `% 4` became `% 5`:

```ts
import { crc32 } from "node:zlib";
const phones = Array.from({ length: 2000 }, (_, c) => "080" + String(c).padStart(8, "0"));
console.log(phones.filter((p) => crc32(p) % 4 !== crc32(p) % 5).length);
```

Predict first: a fifth shard should end up with a fifth of the customers, 400. How many move?

<details><summary>What you should see</summary>

1,602, about 80%. Only about 1 in 5 customers keeps the same remainder. 400 move to the new shard, as they must; the other 1,200 move between the old shards for no reason except that the arithmetic changed.

</details>

**Done when** you've seen 1,602.

## Step 2: buckets and a bucket map
<!-- bite: b982332e-6b97-487f-8062-966dee3c71f2 -->

In `store/model/`, create `buckets.ts`:

```ts
import pg from "pg";
import { crc32 } from "node:zlib";

// A fixed number of buckets, chosen once and never changed. A customer's bucket never changes either.
export const BUCKETS = 64;
export const bucketOf = (phone: string) => crc32(phone) % BUCKETS;

// Which shard holds each bucket. Adding a shard moves a few whole buckets onto it; every other bucket stays put.
export class BucketMap {
  shardOfBucket: number[];

  constructor(shardOfBucket: number[]) {
    this.shardOfBucket = shardOfBucket;
  }

  static even(shards: number) {
    return new BucketMap(Array.from({ length: BUCKETS }, (_, b) => b % shards));
  }

  get shards() { return Math.max(...this.shardOfBucket) + 1; }

  shardOf(phone: string) { return this.shardOfBucket[bucketOf(phone)]; }

  // Give a new shard its fair share, taking one bucket at a time from whichever shard has the most.
  addShard(): number[] {
    const fresh = this.shards, share = Math.floor(BUCKETS / (fresh + 1)), moved: number[] = [];
    while (moved.length < share) {
      const sizes = Array.from({ length: fresh }, (_, s) => this.shardOfBucket.filter((x) => x === s).length);
      const biggest = sizes.indexOf(Math.max(...sizes));
      const bucket = this.shardOfBucket.lastIndexOf(biggest);
      this.shardOfBucket[bucket] = fresh;
      moved.push(bucket);
    }
    return moved.sort((a, b) => a - b);
  }
}

// Copy one bucket's customers and orders to another shard, then delete them from the old one.
// Between the two, the map must be switched, so new writes for the bucket go to the new shard.
export async function moveBucket(bucket: number, from: pg.Pool, to: pg.Pool): Promise<number> {
  const customers = (await from.query("SELECT phone, name, bucket FROM customers WHERE bucket = $1", [bucket])).rows;
  const orders = (await from.query("SELECT id, phone, bucket, dish FROM orders WHERE bucket = $1", [bucket])).rows;
  const target = await to.connect();
  try {
    await target.query("BEGIN");
    await target.query(`INSERT INTO customers SELECT * FROM unnest($1::text[], $2::text[], $3::int[])`,
      [customers.map((c) => c.phone), customers.map((c) => c.name), customers.map((c) => c.bucket)]);
    await target.query(`INSERT INTO orders SELECT * FROM unnest($1::uuid[], $2::text[], $3::int[], $4::text[])`,
      [orders.map((o) => o.id), orders.map((o) => o.phone), orders.map((o) => o.bucket), orders.map((o) => o.dish)]);
    await target.query("COMMIT");
  } catch (err) {
    await target.query("ROLLBACK");
    throw err;
  } finally {
    target.release();
  }
  await from.query("DELETE FROM orders WHERE bucket = $1", [bucket]);
  await from.query("DELETE FROM customers WHERE bucket = $1", [bucket]);
  return customers.length;
}
```

## Step 2: what each piece does
<!-- bite: 1cdf4607-8c1e-4a1f-9fe0-036980120729 -->

1. **`BUCKETS` and `bucketOf`** hash each phone into one of 64 buckets. Neither the number nor a phone's bucket ever changes.
2. **`BucketMap`** holds one shard number per bucket. `even(4)` starts with bucket `b` on shard `b % 4`, 16 buckets each.
3. **`shardOf`** is two steps now: the phone's bucket, then that bucket's shard.
4. **`addShard`** gives the new shard its fair share, `64 / 5` rounded down, which is 12 buckets. It takes them one at a time from whichever shard has the most, so the old shards stay level.
5. **`moveBucket`** copies a bucket's customers and orders to the new shard in one transaction, then deletes them from the old one. The next section is about what happens in between.

## Step 3: what the buckets move
<!-- bite: 349dcf7b-7412-4100-b8b8-1e6ce8555879 -->

Run `addShard` on a map made by `BucketMap.even(4)`, and count the customers whose shard changed:

```ts
const map = BucketMap.even(4);
const before = phones.map((p) => map.shardOf(p));
const moved = map.addShard();
console.log(moved.length, phones.filter((p, i) => map.shardOf(p) !== before[i]).length);
```

<details><summary>What you should see</summary>

12 buckets, and 378 customers, about 19%. Every one of them moved to the new shard, none between the old ones. The shards now hold 13, 13, 13, 13 and 12 buckets.

</details>

![Customers that move when a fifth shard is added, of 2,000: 1,602 with hash % 5, 378 with 64 buckets and 12 reassigned](../../images/bm-reshard-moves.svg)

**Done when** you've seen 12 buckets and 378 customers.

## The bucket map, drawn
<!-- bite: fb058eb8-61dc-4683-8bf4-3260eeaf691b -->

![The bucket map before and after adding shard 4: 12 of the 64 buckets change shard, the other 52 stay where they were](../../images/bm-bucket-grid.svg)

Each square is a bucket, coloured by its shard. The outlined squares on the right are the 12 that moved. Everyone in the other 52 buckets has the same shard as before.

## How many buckets?
<!-- bite: 0c520d21-05a1-4e2b-8a7f-bfefeae4ef62 -->

The number of buckets is chosen once and caps how far you can grow: 64 buckets can be spread over at most 64 shards. The lab grows the map to 8 shards and gets 8 buckets each. Choose many more buckets than you expect to need shards; systems like Vitess and Redis Cluster use thousands. A larger map is still tiny, a few kilobytes, and every API server can keep a copy.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py sharding-2/typescript` starts a throwaway PostgreSQL with five databases, runs the checks, and checks this page still shows the same code.

## Step 4: tables that know their bucket
<!-- bite: 5be26608-e936-4094-93c2-bbbed7177989 -->

To move a bucket's rows, you have to find them. Recomputing `crc32` inside SQL is awkward, so each row stores its bucket when it's written. Rewrite `shard.sql`:

```sql
-- Lesson 09's tables, with two changes: every row records its bucket, so a bucket can be moved as a group,
-- and order ids are UUIDv7s, made on any shard without asking the others.
CREATE TABLE customers (
  phone  text PRIMARY KEY,
  name   text NOT NULL,
  bucket int  NOT NULL
);
CREATE TABLE orders (
  id     uuid PRIMARY KEY DEFAULT uuidv7(),
  phone  text NOT NULL REFERENCES customers,
  bucket int  NOT NULL,
  dish   text NOT NULL
);
CREATE INDEX ON customers (bucket);
CREATE INDEX ON orders (bucket);
CREATE INDEX ON orders (phone);
```

## Step 4: five databases
<!-- bite: 28c99a56-f97b-444a-8d12-84fde1455e81 -->

Make five databases, `shard_0` to `shard_4`, and run it in each. Load the 2,000 customers onto shards 0 to 3 by `BucketMap.even(4)`, each with their `bucket`, and give every customer 10 orders. Shard 4 starts empty.

## Step 5: moving the buckets for real
<!-- bite: 76b511fb-5978-4834-b530-7f0649ac6943 -->

Keep a copy of the old map, add the shard, and move each reassigned bucket from where it was to shard 4:

```ts
const old = new BucketMap([...map.shardOfBucket]);
for (const b of map.addShard()) await moveBucket(b, pools[old.shardOfBucket[b]], pools[4]);
```

Then count customers on each shard, and look up a sample of customers through the new map. Predict first: how many customers on shard 4?

<details><summary>What you should see</summary>

378 on shard 4, 2,000 in all, and every customer checked has their 10 orders on the shard the new map points to.

</details>

**Done when** shard 4 holds 378 customers and no customer lost an order.

## Moving while orders keep coming
<!-- bite: 3d694d3f-12b2-4471-8dce-21a321cabe95 -->

The lab moves buckets while nothing else is happening. On a live system, Ada might order while her bucket is mid-copy. The usual order of events:

1. **Copy** the bucket's rows to the new shard, while the old shard still takes its writes.
2. **Catch up**: copy anything written to the bucket since the copy started. Doing this from the old shard's WAL, by logical replication, is how real tools do it.
3. **Cut over**: for a moment, hold writes for that one bucket, copy the last few rows, and switch the map so the bucket points at the new shard.
4. **Clean up**: delete the bucket's rows from the old shard, as `moveBucket` does at the end.

Only one bucket's customers pause, for a moment, at step 3. That's the second reason for many small buckets: each move is small and quick.

## Step 6: ids across shards
<!-- bite: fa92b35f-0a8d-4372-afd8-532b60cf53c6 -->

Sharding 1's `orders` used `GENERATED ALWAYS AS IDENTITY`, a counter in each database. The lab gives four shards a table with an identity column, inserts 100 orders on each, and collects every id:

<details><summary>What you should see</summary>

400 orders, 100 different ids. Order 1 exists four times, once on each shard. Move a bucket, and two different orders with the same id would end up in one table; even without moving, "order 1" no longer means one order.

</details>

![Ids across shards: an identity column counts 1, 2, 3 … on every shard, so the same id means four different orders](../../images/bm-shard-ids.svg)

## Ids that can't clash
<!-- bite: e28aae24-3bb3-46b0-8bd4-028392ca69b8 -->

That's why the new `shard.sql` uses `uuid DEFAULT uuidv7()`. Any shard can make a UUIDv7 without asking the others, and they don't repeat: the lab's 20,000 orders, across all five shards after the move, have 20,000 different ids. Because a UUIDv7 starts with a timestamp, it also keeps the B-tree friendly to inserts, as [[backend/05-database-internals/03-btrees-and-lsm-trees-1/index|B-Trees and LSM Trees 1]] measured. The alternative is a `bigint` with the shard or bucket number in some of its bits, which stays smaller but has to be designed carefully.

**Done when** you've seen 100 different ids among 400, and 20,000 among 20,000.

## Consistent hashing, briefly
<!-- bite: 16c34059-e05c-47b1-b275-42d8578a1904 -->

Buckets are one way to move only what has to move. **Consistent hashing** is the other common one. Picture a ring of numbers. Each shard is placed at several points around it, and each key goes to the next shard point clockwise from its hash. Adding a shard places its points on the ring, and it takes only the keys just before each one.

Both designs move about the same share: roughly what the new shard should hold. Buckets are easier to reason about, since you can list exactly which bucket is where and move them one at a time. That's why many databases use them. Consistent hashing needs no map to store, which suits caches spread over many machines, such as Memcached clients.

## Step 7: your turn
<!-- bite: c3f546ce-9307-4a05-b05c-bf84e31d53a0 -->

On your own, without the lab: write `removeShard(map, s)`, which moves every bucket on shard `s` onto the remaining shards, one at a time, each to whichever has the fewest. Run it on the 5-shard map to remove shard 2, and count how many customers move.

<details><summary>What you should see</summary>

Shard 2's 13 buckets go to the other four shards, three or four each, and only shard 2's customers move: about 13 × 31, roughly 400. Everyone else stays put. With `hash % 5` becoming `% 4`, about 80% would have moved again.

</details>

**Done when** only shard 2's customers moved.

## Check your understanding
<!-- bite: f095b0dd-1b7e-48be-8230-f4fe30743141 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6c2a9e04" -->
   A system shards by `hash % 10` and adds an eleventh shard. Roughly what share of keys move?

   - [ ] about 9%: a fair share for the new shard
   - [ ] about 50%
   - [x] about 90%
   - [ ] none

   <details><summary>Answer</summary>

   About 90%. A key keeps its shard only if its hash leaves the same remainder divided by 10 and by 11, which is true for about 1 key in 11. The new shard only needs about 9%.

   </details>

2. <!-- q: exact id="b9f40d17" answer="16" -->
   1,024 buckets are spread evenly over 64 shards. How many buckets does each shard hold?

   <details><summary>Answer</summary>

   16: 1,024 / 64.

   </details>

3. <!-- q: mcq id="2e8d7c51" -->
   Why must the number of buckets never change?

   - [ ] the bucket map would get too big
   - [x] each key's bucket comes from `hash % BUCKETS`, so changing it moves keys between buckets, like `hash % n` did
   - [ ] PostgreSQL limits the number of databases
   - [ ] buckets are stored in the primary key

   <details><summary>Answer</summary>

   A key's bucket is `hash % BUCKETS`. Change `BUCKETS` and most keys land in a different bucket, which brings back the very problem buckets solve. So it's set once, larger than the most shards you'll ever want.

   </details>

4. <!-- q: mcq id="74b1f0a6" -->
   Four shards each use an identity column for order ids. What goes wrong?

   - [ ] the ids get too large
   - [x] each shard counts from 1, so the same id names different orders on different shards
   - [ ] inserts become slower
   - [ ] the ids aren't sorted

   <details><summary>Answer</summary>

   Each shard's counter is separate, so order 1, order 2 and so on exist once on every shard. Ids made without coordination, such as UUIDv7, or with the shard number built in, avoid it.

   </details>

5. <!-- q: open id="d1c63e8f" -->
   You're designing sharding for a service expected to need 3 shards now and maybe 40 in five years. Describe how you'd route keys, how you'd add a shard, what each row would store, and how ids would be made.

   <details><summary>Answer</summary>

   Hash each key into a fixed, generous number of buckets, say 1,024, chosen now and never changed, and keep a small bucket map from bucket to shard, starting with about 341 buckets on each of 3 shards. Every row stores its bucket, so a bucket's rows can be found and moved. To add a shard: reassign a fair share of buckets to it from the fullest shards, copy each bucket's rows, catch up on writes made during the copy, briefly hold that bucket's writes while the map switches, then delete the old copy. Only the moved buckets' keys move, roughly 1 in (number of shards). Ids are made without asking other shards: UUIDv7, or a `bigint` with the bucket in some of its bits, so they never clash and survive moves.

   </details>

## Before moving on
<!-- bite: 443d05bf-477b-4ce3-837e-e4fb47f89189 -->

That's the section. Data modelling started with the shape of a single table (one fact, one place, each column where it depends), then copied facts back on purpose where reads needed it, and finally split tables that had outgrown one file (partitions), one server's reads (replicas), and one server altogether (shards). Each step cost something: joins, drift, staleness, lag, fan-out. The skill is knowing which cost you're paying. The next sections build on it. Auth stores users and sessions, and caching is the next copy, one that lives outside the database entirely.

## Related
<!-- bite: a24bb376-9449-4e88-933a-911489e70e92 -->

- [[backend/06-data-modelling/09-sharding-1/index|Sharding 1]]: routing, fan-out and hot keys.
- [[databases/32-replication-and-scaling-1|Replication and scaling]]: sharding and rebalancing, as theory.
- [[backend/05-database-internals/03-btrees-and-lsm-trees-1/index|B-Trees and LSM Trees 1]]: UUIDv7 and why it suits a B-tree.

## About this lesson
<!-- bite: 091518b5-e5fb-4e53-b005-63e25ec32a67 -->

- **Level:** intermediate. Part 2 of 2 on sharding, and the last lesson of backend section 06.
- **Checked:** the lab makes five databases in a throwaway PostgreSQL 18.6 and asserts: `hash % 4` to `% 5` moves 1,602 of 2,000 customers; `addShard` on 64 buckets moves 12 buckets, leaving 13, 13, 13, 13 and 12, and 378 customers, all to the new shard; moving those buckets with `moveBucket` puts 378 customers on shard 4, keeps 2,000 in all, and every sampled customer has 10 orders on the shard the new map gives; an identity column on four shards gives 100 different ids among 400 orders, and `uuidv7()` 20,000 among 20,000 across all five shards; growing to 8 shards gives 8 buckets each. `scripts/diagrams/backend_model.py` recomputes the 1,602, the 12 buckets and the 378 with Python's `zlib.crc32`. The live-move steps, consistent hashing, Vitess, Redis Cluster and Memcached are described from their documentation, not run here. Step 7 is the learner's own and isn't in the lab.
