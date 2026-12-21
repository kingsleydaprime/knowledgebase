---
id: 790d39f2-e265-414d-b9da-ba57e170c4d1
---

# Invalidation 1: The Race That Leaves a Stale Copy

**Deleting a cached copy when the data changes usually works, but a slow reader can put the old value back just after the delete, where it stays for the whole TTL.**

## What the stale-copy race is
<!-- bite: 72bf0156-2ea6-4fb1-a9f0-30a971870810 -->

Can deleting a cached copy still leave old data behind? Yes. A reader that fetched the old value just before the change can write it back just after the delete, and nothing removes it until the TTL runs out.

## Why invalidation is hard
<!-- bite: 57daa2c9-4b27-49ec-baa4-4f0f8026dcb7 -->

"Change the database, then delete the copy" is the rule from [[backend/09-caching/04-write-through-and-write-behind/index|Write-Through and Write-Behind]]. It's simple, and when one request runs at a time it's always right.

Requests don't run one at a time. A reader can miss the cache and read jollof's price from the database (₦2,500). Then, before it stores that, a writer changes the price to ₦3,000 and deletes the copy, which isn't there yet. Then the reader, a few milliseconds late, stores ₦2,500. Every step succeeded, and the cache now says ₦2,500 for an hour. This lesson makes that race happen on purpose, in the same order every time, and then fixes it three ways: a shorter TTL, a second delete, and a version number the cache checks.

## Before you start
<!-- bite: 159f8342-10b0-4592-8179-8a502afbb2d6 -->

You should have finished [[backend/09-caching/04-write-through-and-write-behind/index|Write-Through and Write-Behind]]: you've updated a cache on write, by deleting and by writing through.

After this lesson you will be able to:

1. Explain, step by step, how delete-on-write can leave a stale copy.
2. Reproduce the race in a test by pausing a reader at the right moment.
3. Bound the damage with a short TTL or a delayed second delete.
4. Prevent it with versions checked in a Redis Lua script.

## Where we stopped
<!-- bite: be0a7f76-5be5-4c0e-9918-9d924a613e78 -->

`cache/` has `writes.ts`, with prices read through the cache and deleted on write. Today it gets `invalidate.ts`, the same idea with one addition: a way to pause the reader in the gap where the race happens, so the lab can make it happen every time instead of once in a million requests.

## Think of it like this
<!-- bite: dab569a3-169c-4b0f-9c99-a306b7fee791 -->

A customer asks the boy for jollof's price. He walks to the kitchen and Mama Put says "₦2,500". On his way back, he stops to chat.

Meanwhile Mama Put changes the price to ₦3,000 and sends her niece to tear up any jollof slip on the counter. There isn't one yet, so the niece does nothing.

Then the boy gets back and pins up a slip: "jollof ₦2,500". It stays there all afternoon.

**Where the picture stops working.** Mama Put could just shout the new price across. The database and the cache don't talk to each other: the only thing that changes the cache is your code, and it can't see the boy chatting.

## Terms used in this lesson
<!-- bite: d09ccd67-3b3c-4389-ab0d-a2034b2acc7e -->

1. **Invalidation**: This is removing or replacing a cached copy because its source has changed.
2. **Race condition**: This is a bug that only happens when two operations interleave in a particular order.
3. **Delayed double delete**: This is deleting the cached copy on write, and again a short time later, to clear a stale copy put back in between.
4. **Version**: This is a number on a row that goes up by 1 on every change. A copy with a lower version is older.
5. **Lua script**: This is a small program Redis runs as one atomic step, so no other command can happen in the middle of it.

## Step 1: a price with a version
<!-- bite: 7ff0b399-1c1e-47d6-9ed5-ec34c24634c6 -->

In `cache/`, create `prices.sql` and load it:

```sql
CREATE TABLE dishes (
  dish       text PRIMARY KEY,
  price_kobo int  NOT NULL,
  version    int  NOT NULL DEFAULT 1     -- goes up by 1 on every change
);
INSERT INTO dishes (dish, price_kobo) VALUES ('jollof', 250000), ('egusi', 300000), ('suya', 200000);
```

## Step 1: the cache code
<!-- bite: 2482d3ce-3cbf-4c42-8527-c619fad77043 -->

Then create `invalidate.ts`:

```ts
import pg from "pg";
import type { createClient } from "redis";

type Redis = ReturnType<typeof createClient>;
type Row = { price_kobo: number; version: number };

// A dish's price, cached with cache-aside and cleared on every write.
// `between` lets the lab pause a reader after it has read the database but before it fills the cache:
// exactly the gap where the race happens.
export class PriceCache {
  db: pg.Pool;
  r: Redis;
  ttlSeconds: number;
  constructor(db: pg.Pool, r: Redis, ttlSeconds: number) {
    this.db = db;
    this.r = r;
    this.ttlSeconds = ttlSeconds;
  }

  async read(dish: string, between?: () => Promise<void>): Promise<number> {
    const cached = await this.r.get(`price:${dish}`);
    if (cached) return JSON.parse(cached).price_kobo;
    const { rows } = await this.db.query("SELECT price_kobo, version FROM dishes WHERE dish = $1", [dish]);
    if (between) await between();
    await this.fill(dish, rows[0]);
    return rows[0].price_kobo;
  }

  async fill(dish: string, row: Row) {
    await this.r.set(`price:${dish}`, JSON.stringify(row), { expiration: { type: "EX", value: this.ttlSeconds } });
  }

  // Change the database first, then delete the copy, after the change is committed.
  async write(dish: string, priceKobo: number): Promise<Row> {
    const { rows } = await this.db.query(
      "UPDATE dishes SET price_kobo = $2, version = version + 1 WHERE dish = $1 RETURNING price_kobo, version",
      [dish, priceKobo]);
    await this.r.del(`price:${dish}`);
    return rows[0];
  }

  // The same, plus a second delete a moment later, to clear a stale copy a slow reader put back.
  async writeAndDeleteAgain(dish: string, priceKobo: number, afterMs: number) {
    const row = await this.write(dish, priceKobo);
    await new Promise((z) => setTimeout(z, afterMs));
    await this.r.del(`price:${dish}`);
    return row;
  }
}

// Only store a copy if it's newer than the one already there. Redis runs the whole script as one step,
// so nothing can slip in between the check and the write.
const FILL_IF_NEWER = `
  local current = redis.call('GET', KEYS[1])
  if current and cjson.decode(current).version >= tonumber(ARGV[1]) then return 0 end
  redis.call('SET', KEYS[1], ARGV[2], 'EX', ARGV[3])
  return 1`;

// Writers put the new version in the cache instead of deleting, through the same check,
// so a slow reader's older copy is refused.
export class VersionedPriceCache extends PriceCache {
  async fill(dish: string, row: Row) {
    await this.r.eval(FILL_IF_NEWER, {
      keys: [`price:${dish}`],
      arguments: [String(row.version), JSON.stringify(row), String(this.ttlSeconds)],
    });
  }

  async write(dish: string, priceKobo: number): Promise<Row> {
    const { rows } = await this.db.query(
      "UPDATE dishes SET price_kobo = $2, version = version + 1 WHERE dish = $1 RETURNING price_kobo, version",
      [dish, priceKobo]);
    await this.fill(dish, rows[0]);
    return rows[0];
  }
}
```

## Step 1: what each piece does
<!-- bite: a1e4c3ec-d256-428b-a4ea-81d77e6d4320 -->

1. **`read`** is cache-aside, storing `{ price_kobo, version }`. Its optional `between` runs after the database read and before the cache fill: the gap where the race happens.
2. **`write`** updates the price and bumps the version in one statement, then deletes the copy.
3. **`writeAndDeleteAgain`** is the same, plus a second delete `afterMs` later.
4. **`VersionedPriceCache`** changes two things. Its `fill` runs `FILL_IF_NEWER`, which only stores a copy if it's newer than the one already there. And its `write` stores the new version through that same check, instead of deleting.

## Step 2: no race, everything's fine
<!-- bite: d88d7547-d87c-4528-afee-9bf87aa3bbcd -->

Read jollof (₦2,500, cached), write ₦3,000, read again.

<details><summary>What you should see</summary>

250000, then 300000. The write deleted the copy, and the next read loaded the new price. This is the case your tests usually check, and it passes.

</details>

**Done when** you've seen the new price after the write.

## Step 3: the race, on purpose
<!-- bite: 643949cc-20e6-47f3-9777-a848885f5aad -->

Now pass the write as the reader's `between`, so it runs in the gap:

```ts
const cache = new PriceCache(db, r, 3600);
await cache.read("jollof", () => cache.write("jollof", 300000));
console.log(await cache.read("jollof"), await r.ttl("price:jollof"));
```

Predict what the second read returns.

<details><summary>What you should see</summary>

250000, and a TTL of about 3,600 seconds. The database says ₦3,000. The cache will say ₦2,500 for the next hour, and nothing in the code will notice.

</details>

## The race, drawn
<!-- bite: de55ecb5-3523-44e7-ad32-60d4099630a2 -->

![The race that leaves a stale copy: a slow reader fills the cache with the old price after the writer deleted it](../../images/bc-race.svg)

In production, the reader's "pause" is a garbage-collection pause, a busy CPU, or a slow network: a few milliseconds. The write has to land in exactly those milliseconds, right after a miss. That's rare per request and certain over millions of them, especially on a popular key that's written often.

**Done when** you've seen 250000 after the write, with an hour to run.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py invalidation-1/typescript` starts a throwaway PostgreSQL and Redis, runs the checks, and checks this page still shows the same code.

## Step 4: fix one, a short TTL
<!-- bite: 8eefd6e8-5745-4457-826a-a2091aaf408a -->

The race can't be stopped by TTL, but a TTL limits how long it lasts. Run Step 3 with `new PriceCache(db, r, 1)`, then wait 1.1 seconds and read again.

<details><summary>What you should see</summary>

250000 straight after the race, then 300000 a second later: the stale copy expired, and the next read loaded the truth.

</details>

That's why every cached value should have a TTL, even one you also delete on write. The TTL is the backstop for every invalidation bug you haven't found yet. The cost is more misses: a 1-second TTL on the menu is 3,600 queries an hour.

**Done when** the price corrects itself after a second.

## Step 5: fix two, delete again a moment later
<!-- bite: 9196f8f9-0e51-4127-83ed-2bbe62bde789 -->

Keep the hour's TTL, but write with `writeAndDeleteAgain(…, 200)`. The lab runs it as the reader's `between`, lets the reader finish, and waits for the second delete.

<details><summary>What you should see</summary>

250000 just after the race, and 300000 once the second delete has run, 200 ms after the write.

</details>

The second delete catches any reader that read the old value before the write and filled the cache within the next 200 ms. Choose the delay to be longer than a slow read normally takes. It narrows the window from an hour to 200 ms, but doesn't close it: a reader slower than 200 ms still wins.

**Done when** the stale copy is gone after the second delete.

## Step 6: fix three, versions
<!-- bite: 72d44200-2f9f-4829-b0e5-466415b4c7dd -->

Run Step 3 with `VersionedPriceCache`.

<details><summary>What you should see</summary>

300000, straight away. Redis holds `{ price_kobo: 300000, version: 2 }`. The writer stored version 2 through `FILL_IF_NEWER`. When the slow reader tried to store version 1, the script saw 2 ≥ 1 and refused.

</details>

## Why the version check works
<!-- bite: 91a1a539-5b9e-4eca-98c5-19dd174c4f1b -->

The check has to be inside Redis. If the reader did `GET`, compared versions in TypeScript, then `SET`, the writer could slip in between the `GET` and the `SET`, which is the same race one level down. A Lua script runs as one step: no other command runs while it does.

![How long the stale copy from the race lasts, with each fix](../../images/bc-fixes.svg)

Versions need the version number in the database and a writer that stores the new value. For most keys, delete-on-write plus a TTL you can live with is enough. Use versions for the keys where serving an old value causes real harm: prices at checkout, permissions, anything a user acts on.

**Done when** the versioned cache shows the new price after the race.

## Step 7: your turn
<!-- bite: e57e7b64-e002-488d-9eff-5b399d02e2ae -->

On your own, without the lab: there's a second race in delete-on-write. The writer deletes the copy *before* updating the database, inside a transaction that takes a moment to commit. Write a test where the writer deletes, a reader misses and reads the database before the commit, and the writer then commits. What's cached? Then say why "update, commit, then delete" avoids it.

<details><summary>What you should see</summary>

The reader reads the old, committed price (the new one isn't visible until commit, as [[backend/05-database-internals/09-isolation-levels-1/index|Isolation Levels 1]] showed) and caches it after the delete, so it's stale for the TTL. Deleting after the commit means any read that misses afterwards sees the new value. That's why `write` deletes after its `UPDATE` has finished, never before or inside the transaction.

</details>

**Done when** your test shows the stale copy, and moving the delete after the commit fixes it.

## Check your understanding
<!-- bite: 100a01b6-bedb-429f-bcc0-9d5f3395d207 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4f8a1e60" -->
   In the race, which step stores the stale value?

   - [ ] the writer's `UPDATE`
   - [ ] the writer's `DEL`
   - [x] the slow reader's `SET`, after the delete
   - [ ] the TTL expiring

   <details><summary>Answer</summary>

   The reader read the old value before the write, and stored it after the writer's delete, so nothing was left to remove it.

   </details>

2. <!-- q: exact id="d17c9b3a" answer="3600" -->
   A key's TTL is 3,600 seconds and the race leaves a stale copy just after it's set. With no other fix, for at most how many seconds can readers see the stale value?

   <details><summary>Answer</summary>

   3,600: until the copy expires. Nothing else removes it.

   </details>

3. <!-- q: mcq id="a62e0f85" -->
   Why must the "only store if newer" check run inside Redis as a Lua script?

   - [ ] Lua is faster than TypeScript
   - [x] so nothing can run between reading the current version and writing the new copy
   - [ ] Redis can't compare numbers otherwise
   - [ ] so the TTL is kept

   <details><summary>Answer</summary>

   A script runs as one atomic step. Done as `GET`, compare, then `SET` from the app, a writer could store a newer copy between the `GET` and the `SET`, and the reader would overwrite it, which is the same race again.

   </details>

4. <!-- q: mcq id="1c5d78e9" -->
   A writer deletes the cached copy, then updates the database in a transaction that commits 50 ms later. What can go wrong?

   - [ ] nothing: the delete came first
   - [x] a reader can miss in those 50 ms, read the old committed value, and cache it
   - [ ] the transaction fails
   - [ ] the delete is undone by the rollback

   <details><summary>Answer</summary>

   Until the commit, readers see the old value. One that misses in those 50 ms caches it, after the delete, so it stays stale. Delete after the commit instead.

   </details>

5. <!-- q: open id="e09b4d27" -->
   Users occasionally see an old profile picture for exactly an hour after changing it, then it fixes itself. It can't be reproduced in testing. Explain the likely cause and what you'd change, giving one cheap fix and one thorough one.

   <details><summary>Answer</summary>

   Most likely the invalidation race: a reader missed, read the old picture URL, and stored it just after the update's delete, so the stale copy lives for the full one-hour TTL. It depends on timing under load, which is why tests don't hit it. Cheap fix: a delayed second delete a few hundred milliseconds after the write, plus a shorter TTL to bound what's left. Thorough fix: version the profile row, have the writer store the new value, and fill the cache through a Lua script that refuses older versions.

   </details>

## Before moving on
<!-- bite: 3f41ff13-5cc5-4ed9-b015-d7ccb0357ebe -->

One fact, one key: delete it, or version it. Real caches are rarely that tidy. Jollof's price appears on the menu page for every one of Mama Put's 10 delivery areas, each cached under its own key, and one price change makes all 10 wrong. In [[backend/09-caching/06-invalidation-2/index|Invalidation 2]] we find those keys three ways (tags, versioned key names, and searching by pattern) and measure what each costs.

## Related
<!-- bite: 34e351e8-b6cf-41d2-a7bd-6c3a258289e6 -->

- [[architecture/02-building-blocks/02-caching/index|Caching]]: invalidation and the race, as theory.
- [[backend/05-database-internals/09-isolation-levels-1/index|Isolation Levels 1]]: why a reader can't see a write until it commits.
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: a version column, used there to stop lost updates.

## About this lesson
<!-- bite: ef93ac64-d28f-472f-9531-12006e01a23b -->

- **Level:** intermediate. Part 1 of 2 on invalidation, backend section 09.
- **Checked:** the lab runs against a throwaway PostgreSQL 18.6 and Valkey 9.0.7, pausing the reader with `between` so the race happens in the same order every run, and asserts: without the race, a read after the write returns 300000; with it, the database says 300000 and the cache 250000 with more than 3,500 seconds left; with a 1-second TTL, 300000 after 1.1 seconds; with `writeAndDeleteAgain(…, 200)`, 250000 just after and 300000 once the second delete has run; with `VersionedPriceCache`, 300000 straight away and the cache holding version 2. Step 7 is the learner's own and isn't in the lab.
