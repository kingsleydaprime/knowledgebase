---
id: a83f9289-cdad-4413-b843-e89d0b002f3e
---

# Write-Through and Write-Behind: What a Write Does to the Cache

**When data changes, a cache can delete its copy, take the new value (write-through), or take the write first and pass it on later (write-behind).**

## What a write does to the cache
<!-- bite: 71356600-ac9f-4b07-8b30-1abc681c21b5 -->

When a price changes, what happens to the cached copy? Delete it and let the next read fetch the new one, overwrite it with the new value straight away, or let the cache take the write and pass it to the database later. Prices that must be right and page views that change every second need different answers.

## Three ways to handle a write
<!-- bite: 9de78120-d205-4b23-ae42-a1d67b527cd9 -->

Cache-aside is about reads. When Mama Put changes jollof's price, the cached copy is now wrong, and something has to happen to it. In [[backend/09-caching/02-cache-aside-1/index|Cache-Aside 1]] we waited for it to expire. The quicker answer is for the code that changes the price to deal with the copy itself.

It can **delete** the copy, so the next read misses and loads the new price. It can **write through**: put the new price into the cache straight away, so the next read hits. Or, for data that changes very often and matters less, such as view counts, it can **write behind**: record the change only in Redis, and send batches to the database now and then. This lesson measures what each saves, and what each can lose.

## Before you start
<!-- bite: 6ecd6818-af47-4479-a465-2b44011d4c7f -->

You should have finished [[backend/09-caching/03-cache-aside-2/index|Cache-Aside 2]]: you've caused and stopped a stampede.

After this lesson you will be able to:

1. Update a cache on write, by deleting the copy or writing the new value through.
2. Count the read queries each approach causes.
3. Batch frequent writes in Redis and flush them to the database (write-behind).
4. Say what each approach can lose, and which data each suits.

## Where we stopped
<!-- bite: 9ef18d50-d3be-4c50-987b-ac4508efba4c -->

`cache/` reads through Redis with cache-aside, guarded against stampedes. Today it gets `writes.ts`, with two pieces of Mama Put: dish prices, which change now and then and must be right, and dish page views, which change constantly and don't have to be exact.

## Think of it like this
<!-- bite: b3717f7c-03a6-43c2-8c29-136871bf1950 -->

Mama Put changes the price of jollof. The boy at the counter has the old price on a slip.

Way one: she tells him "throw the slip away", and the next customer's question sends him to the kitchen for the new price. Way two: she hands him a new slip with the new price, and nobody needs to ask the kitchen at all.

Way three is for counting how many people looked at the jollof photo on the wall. Running to the back office to add 1 to the ledger every time someone looks would be silly. So the boy keeps a tally on his hand and adds it to the ledger once an hour.

**Where the picture stops working.** If the boy washes his hands before the hour is up, the tally is gone. Redis without persistence is the same: whatever hasn't been flushed lives only there.

## Terms used in this lesson
<!-- bite: fcb97203-e799-4ece-bfa4-2daa77a16bb8 -->

1. **Write-through**: This is writing a change to the database and then putting the new value in the cache, so the cache always has the latest copy.
2. **Invalidate**: This is making a cached copy go away, usually by deleting its key, so the next read reloads it.
3. **Write-behind** (or **write-back**): This is recording a change in the cache first and writing it to the database later, in batches.
4. **Flush**: This is sending the pending changes from the cache to the database.
5. **Dual write**: This is one change written to two places, the database and the cache, as two separate steps. Either can fail without the other.

## Step 1: prices and views
<!-- bite: 5603d21e-f623-4902-854f-36a0976b0725 -->

In `cache/`, the lab's `menu.sql` is Cache-Aside 1's dishes plus a `dish_views` table with a `views` count for each dish. Create `writes.ts`:

```ts
import pg from "pg";
import type { createClient } from "redis";

type Redis = ReturnType<typeof createClient>;

// One dish's price, read through the cache. Writes go to the database, then the cache is updated or cleared.
export class Prices {
  db: pg.Pool;
  r: Redis;
  queries = 0;
  constructor(db: pg.Pool, r: Redis) {
    this.db = db;
    this.r = r;
  }

  async get(dish: string): Promise<number> {
    const cached = await this.r.get(`price:${dish}`);
    if (cached) return Number(cached);
    this.queries++;
    const { rows } = await this.db.query("SELECT price_kobo FROM dishes WHERE dish = $1", [dish]);
    await this.r.set(`price:${dish}`, String(rows[0].price_kobo), { expiration: { type: "EX", value: 3600 } });
    return rows[0].price_kobo;
  }

  // Cache-aside's write: change the database, delete the copy. The next read misses and loads it.
  async setAndDelete(dish: string, priceKobo: number) {
    await this.db.query("UPDATE dishes SET price_kobo = $2 WHERE dish = $1", [dish, priceKobo]);
    await this.r.del(`price:${dish}`);
  }

  // Write-through: change the database, then write the new value into the cache. The next read hits.
  async setThrough(dish: string, priceKobo: number) {
    await this.db.query("UPDATE dishes SET price_kobo = $2 WHERE dish = $1", [dish, priceKobo]);
    await this.r.set(`price:${dish}`, String(priceKobo), { expiration: { type: "EX", value: 3600 } });
  }
}

// Write-behind: views are counted in Redis, and written to the database in batches.
// Fast, and the database sees a handful of writes instead of one per view. Anything not yet flushed
// lives only in Redis, so if Redis loses it, it's gone.
export class ViewCounter {
  db: pg.Pool;
  r: Redis;
  writes = 0;
  constructor(db: pg.Pool, r: Redis) {
    this.db = db;
    this.r = r;
  }

  async record(dish: string) {
    await this.r.hIncrBy("views:pending", dish, 1);
  }

  async flush() {
    // Take the pending counts and clear them in one step, so a view recorded meanwhile isn't lost.
    const [pending] = await this.r.multi().hGetAll("views:pending").del("views:pending").exec() as any;
    const dishes = Object.keys(pending);
    if (dishes.length === 0) return 0;
    this.writes++;
    await this.db.query(
      `UPDATE dish_views v SET views = v.views + p.n
       FROM unnest($1::text[], $2::bigint[]) AS p (dish, n) WHERE v.dish = p.dish`,
      [dishes, dishes.map((d) => pending[d])]);
    return dishes.length;
  }
}
```

## Step 1: what each piece does
<!-- bite: ff8878ad-641e-4ce6-8ec8-bc1c347141aa -->

1. **`Prices.get`** is cache-aside for one dish's price, with an hour's TTL.
2. **`setAndDelete`** updates the database, then deletes the copy.
3. **`setThrough`** updates the database, then writes the new price into the cache.
4. **`ViewCounter.record`** only touches Redis: `HINCRBY views:pending <dish> 1`.
5. **`flush`** takes every pending count and deletes it in one `MULTI` transaction, so a view recorded between the two isn't lost. Then it adds them all to the database in one `UPDATE … FROM unnest(…)`.

Both price writes go to the database first. If the cache step fails, the database is still right, and the worst case is a stale copy until its TTL, not a cache claiming a price the database never had.

## Step 2: a busy day of price changes
<!-- bite: 2976bb3b-3cb2-4cb7-9641-63b7d958cb32 -->

The lab runs a day of 100 price changes. Each is followed by 10 reads of the changed dish, 1,000 reads in all, once with `setAndDelete` and once with `setThrough`. Every read must return the new price. Predict how many reads reach the database each way.

<details><summary>What you should see</summary>

Delete on write: 100 queries. Each change leaves no copy, so the first read after it misses. Write-through: 0. Each change leaves the new price in the cache, so every read hits.

</details>

![Read queries in a day of 100 price changes and 1,000 reads: 100 with delete on write, 0 with write-through](../../images/bc-write-reads.svg)

**Done when** you've seen 100 and 0, and every read returned the new price.

## Which to choose for writes
<!-- bite: 1700ca04-8411-4523-87f6-11786665d116 -->

![Three ways to handle a write when there is a cache](../../images/bc-write-paths.svg)

Write-through looks strictly better here, but it has two costs:

1. **It caches things nobody reads.** Every write fills the cache, wanted or not. Delete-on-write only caches what readers actually ask for.
2. **The writer has to build the cached value.** For a price that's easy. For a cached menu page built from five tables, the writer would have to rebuild the whole page on every change. Deleting is one command.

So the usual default is cache-aside with delete on write. Write through only for values that are cheap to build, read soon after they change, and costly to miss.

## Step 3: when the second write fails
<!-- bite: 15b96153-fee2-4e80-9225-fb7dc1292bd0 -->

Each write is a **dual write**: database, then cache, two separate steps. The lab caches jollof at ₦2,500, then runs `setThrough("jollof", 300000)` through a Redis client that can't connect.

<details><summary>What you should see</summary>

The call fails, but the database already says 300,000. Readers using the working cache still get 250,000, because the old copy is still there until its hour is up.

</details>

There's no way to make two separate systems change together. What you can do is choose which way it goes wrong (database first, so the truth is right), keep TTLs short enough that a missed update heals itself, and retry the cache step. [[backend/09-caching/05-invalidation-1/index|Invalidation 1]] finds a nastier version of this, where both steps succeed and the cache is still wrong.

**Done when** you've seen the database at 300,000 and the cache at 250,000.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py write-through-and-write-behind/typescript` starts a throwaway PostgreSQL and Redis, runs the checks, and checks this page still shows the same code.

## Step 4: write-behind for view counts
<!-- bite: 414bc284-40ad-4429-86a2-e3cc846d661b -->

Every visit to a dish page records a view. Written straight to PostgreSQL, that's one `UPDATE` per visit, all on the same five rows: the hot row from [[backend/06-data-modelling/03-denormalisation-1/index|Denormalisation 1]]. With `ViewCounter`, record 10,000 views across the five dishes and flush after every 1,000.

<details><summary>What you should see</summary>

10 flushes, each updating 5 dishes: 10 database writes instead of 10,000. Every dish ends at 2,000 views, exactly what was recorded.

</details>

![10,000 dish views, flushed every 1,000: 10,000 views counted in Redis, 10 writes to the database](../../images/bc-write-behind.svg)

**Done when** the database has 2,000 views for each dish after 10 writes.

## Step 5: what write-behind loses
<!-- bite: 393cb690-0b29-4145-950e-d85bd8f6bbbd -->

Record 1,500 views and flush them. Then record 700 more jollof views, and before the next flush, Redis loses its memory. The lab runs `FLUSHALL`, standing in for a Redis restart with no persistence. Flush again, and read jollof's count.

<details><summary>What you should see</summary>

300: jollof's share of the first 1,500. The 700 recorded after the flush were only in Redis, and they're gone.

</details>

## The loss, drawn
<!-- bite: aaf30a0e-2310-4e90-8cb1-76ab178a9eb9 -->

![Write-behind's risk: views counted in Redis but not yet flushed are lost if Redis loses its memory](../../images/bc-lost-views.svg)

That's the deal write-behind makes. For view counts, likes, "last seen" times and rough analytics, losing a few minutes now and then is fine, and the database is spared thousands of writes. For orders, payments, stock or anything someone acts on, it isn't. Those go to the database first, always. Redis can be set to save to disk (`appendonly yes`), which narrows the gap but doesn't close it: flush often, and treat what's pending as at risk.

**Done when** you've seen 300, and can say which 700 views were lost.

## Step 6: your turn
<!-- bite: 26a5c2b8-c087-4e53-8862-7d5ff8d5ad94 -->

On your own, without the lab: run `flush` on a timer instead of after every 1,000 views: `setInterval(() => counter.flush(), 5000)`. Then record views at random for 20 seconds while reading the database's totals every second. How far behind the real count can the database be?

<details><summary>What you should see</summary>

Up to 5 seconds of views: everything recorded since the last flush. The database's numbers jump every 5 seconds, by however many views came in. If a page shows the count, read it from Redis plus the database (`pending + saved`) to show the live number.

</details>

**Done when** you've seen the database lag by up to 5 seconds' worth of views.

## Check your understanding
<!-- bite: 49d308ed-a8c1-4274-ad6c-57ac4b0c4a2e -->

Try each one before you open the answer.

1. <!-- q: mcq id="0e7b3d82" -->
   A product's price is updated with write-through. What does the next read do?

   - [ ] misses, and loads the price from the database
   - [x] hits, and gets the new price
   - [ ] hits, and gets the old price
   - [ ] fails until the cache is refreshed

   <details><summary>Answer</summary>

   Write-through put the new price in the cache as part of the write, so the next read hits and gets it.

   </details>

2. <!-- q: exact id="c39a5f61" answer="20" -->
   A day has 20 price changes, each followed by 50 reads of that product, using cache-aside with delete on write. How many reads reach the database?

   <details><summary>Answer</summary>

   20: the first read after each change misses and reloads; the other 49 hit.

   </details>

3. <!-- q: mcq id="7d16e0b4" -->
   Which data suits write-behind?

   - [ ] customer orders
   - [ ] payment records
   - [x] how many times each article was read
   - [ ] stock levels used at checkout

   <details><summary>Answer</summary>

   Read counts: they change constantly, nobody acts on the exact number, and losing a few minutes of them in a rare failure does no harm. The others must reach the database before the request is answered.

   </details>

4. <!-- q: mcq id="3a9e5c07" -->
   A write updates the database, then sets the cache, and the cache step fails. What do readers see?

   - [ ] the new value, from the database
   - [x] the old cached value, until it expires or is replaced
   - [ ] an error
   - [ ] nothing

   <details><summary>Answer</summary>

   The old copy is still in the cache, so readers hit it and get the old value. That lasts until its TTL ends, which is one reason to keep TTLs as short as the data needs.

   </details>

5. <!-- q: open id="8b20f4d6" -->
   A social app counts likes with write-behind, flushing every 10 seconds. Product now wants likes to decide which posts get promoted to a paid "trending" slot. Explain what has changed and what you'd do.

   <details><summary>Answer</summary>

   The like count has become money: a promotion decision, and a slot someone may be charged for. Losing up to 10 seconds of likes in a failure, or a few posts' counts being briefly off, now affects real outcomes. Keep write-behind for the live display, but base promotion on numbers that have reached the database. Either decide from the flushed totals only, or write likes durably first (to the database, or a durable queue) and count from there. Make Redis persistence and flush frequency part of the design, not a default.

   </details>

## Before moving on
<!-- bite: 398b0a19-a355-400e-bed8-b0167fe29b9c -->

Delete on write is the default, and Step 3 showed one way it goes wrong: the delete fails. There's a worse one where every step succeeds. A slow reader loads the old price just before the writer deletes the copy, then writes that old price back into the cache just after, where it stays for the whole TTL. In [[backend/09-caching/05-invalidation-1/index|Invalidation 1]] we step through that race exactly and fix it three ways.

## Related
<!-- bite: b7284225-123d-44cd-9034-209d03b1faf2 -->

- [[architecture/02-building-blocks/02-caching/index|Caching]]: write-through, write-behind and refresh-ahead, in depth.
- [[backend/06-data-modelling/03-denormalisation-1/index|Denormalisation 1]]: the hot row that write-behind avoids.
- [[backend/09-caching/01-redis-1/index|Redis 1]]: atomic commands like `HINCRBY`, which write-behind relies on.

## About this lesson
<!-- bite: 9e28294a-b74b-4821-ae6b-4a7c3c7c7ab4 -->

- **Level:** intermediate. Backend section 09.
- **Checked:** the lab runs against a throwaway PostgreSQL 18.6 and Valkey 9.0.7 and asserts: 100 changes each followed by 10 reads make 100 read queries with `setAndDelete` and 0 with `setThrough`, every read returning the new price; 10,000 views flushed every 1,000 make 10 database writes of 5 dishes and leave 2,000 views each; 1,500 flushed views and 700 unflushed jollof views lost to `FLUSHALL` leave jollof at 300; a `setThrough` through an unreachable Redis throws, leaves the database at 300,000 and the working cache at 250,000. Redis's `appendonly` persistence is from its documentation, not run here. Step 6 is the learner's own and isn't in the lab.
