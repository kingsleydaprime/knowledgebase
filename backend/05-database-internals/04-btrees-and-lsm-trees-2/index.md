---
id: 10c2c1f1-7dbb-4640-bff5-efa2cc5c8266
---

# B-Trees and LSM Trees 2: Writing Everything Down, Tidying Up Later

**An LSM tree never changes data in place: it collects writes in memory, writes them out as sorted files that never change, and merges the files later, so writes are cheap and reads do the extra work.**

## What an LSM tree is
<!-- bite: aaacc903-a8d4-4feb-a8e6-7b5c10547a5c -->

[[backend/05-database-internals/03-btrees-and-lsm-trees-1/index|Part 1]] showed the B-tree's cost: every write changes a page in place, and random writes change hundreds of different pages. Some services write far more than they read: an order-event log, delivery riders' GPS points every few seconds, metrics, chat messages. For them there's another design.

An **LSM tree** (log-structured merge tree) keeps new writes in a sorted table in memory. When that's full, it writes the whole table to disk in one go, as a sorted file that is never changed again. Reads look in memory first, then in the files, newest to oldest. In the background, the files are merged so there aren't too many. Cassandra, ScyllaDB, RocksDB and LevelDB work this way, and so do the storage layers of CockroachDB and TiDB. In this lesson you build a small one and watch where the costs go.

## Before you start
<!-- bite: 380912ff-d87a-4669-ba55-2bbd59b97527 -->

You should have finished [[backend/05-database-internals/03-btrees-and-lsm-trees-1/index|B-Trees and LSM Trees 1]]. This lesson's code needs only Node; no database.

After this lesson you will be able to:

1. Describe the write path of an LSM tree: memtable, flush, runs.
2. Explain why a read may check many files, and why a missing key is the worst case.
3. Explain how a delete works when files never change.
4. Say what compaction does, what it costs, and choose between a B-tree and an LSM tree for a workload.

## Where we stopped
<!-- bite: d75c9ac2-eebb-4916-9583-5e49eec2a383 -->

`store/` measured PostgreSQL's B-tree: random ids changed about 460 pages for 1,000 inserts. Today we add `store/lsm.ts`, a small LSM tree in memory, and feed it a day of Mama Put order updates.

## Think of it like this
<!-- bite: 8010a657-8d82-4ef4-97d0-61bc1e9d86cb -->

Mama Put's cashier has no time to find the right page of the receipts book for every sale. So she writes each sale on a notepad, in any order, as it happens. When the notepad is full, she copies it out neatly, sorted by order number, onto one clean sheet, and puts the sheet on top of a pile. She never changes a sheet once it's on the pile.

To find order 42, she checks the notepad, then the top sheet, then the next, until she finds it. The newest note is the true one. At night, when the shop is quiet, she merges the whole pile into one sorted sheet and throws away the old copies.

**Where the picture stops working.** The cashier can see the whole pile at a glance. A database has to open each file to look inside, which is why it keeps a small "definitely not in this file" filter beside each one.

## Terms used in LSM trees
<!-- bite: a17a350f-16c8-45f7-844a-f40ba7c13ab8 -->

1. **Memtable**: This is the sorted table in memory where new writes go first.
2. **Flush**: This is writing a full memtable to disk as one sorted file.
3. **Run** (or **SSTable**, sorted string table): This is one of those sorted files. It is never changed after it's written.
4. **Tombstone**: This is an entry that says "this key was deleted". It's written like any other value, because the old copies can't be removed from their files.
5. **Compaction**: This is merging several runs into one, keeping only the newest copy of each key and dropping tombstones that have nothing left to hide.
6. **Read amplification**: This is how many places one read has to look. **Space amplification** is how much more disk the data takes than one copy of each key.

## The write path
<!-- bite: 1559fcd9-1fb6-4564-9826-2dec0692f589 -->

A write never looks for anything on disk. It's logged, put in the memtable, and done:

![An LSM tree never changes data in place: writes go to a memtable, full memtables are written out as sorted runs, and compaction merges runs later](../../images/bd-lsm-write-path.svg)

When the memtable is full, it's sorted and written out as a new run, one sequential write to one new file. Compare part 1: the B-tree with random ids changed about 460 scattered pages for 1,000 inserts. An LSM tree writes those 1,000 as one sorted file, in one place.

The log (the same idea as PostgreSQL's WAL) is there for crashes: if the power goes, the memtable is rebuilt from it.

## Step 1: the store
<!-- bite: 9f9ecfc8-18ce-4aa4-97cb-94c51087086f -->

In `store/`, create `lsm.ts`:

```ts
// A tiny LSM tree. Writes go to a memtable in memory; when it's full it is written out once, sorted, as a
// run that is never changed again. A read checks the memtable, then the runs from newest to oldest.
// `null` is a tombstone: "this key was deleted".
type Entry = [key: string, value: string | null];

export class LsmStore {
  memtable = new Map<string, string | null>();
  runs: Entry[][] = []; // newest first; each run is sorted by key
  written = { flushed: 0, compacted: 0 }; // entries written to disk, by flushes and by compaction
  memLimit: number;

  constructor(memLimit: number) {
    this.memLimit = memLimit;
  }

  put(key: string, value: string | null): void {
    this.memtable.set(key, value);
    if (this.memtable.size >= this.memLimit) this.flush();
  }

  delete(key: string): void {
    this.put(key, null); // can't remove it from an old run, so write a tombstone
  }

  flush(): void {
    const run = [...this.memtable].sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0));
    this.runs.unshift(run); // one sorted file, written in one go
    this.written.flushed += run.length;
    this.memtable.clear();
  }

  get(key: string): { value: string | undefined; runsChecked: number } {
    if (this.memtable.has(key)) return { value: this.memtable.get(key) ?? undefined, runsChecked: 0 };
    let runsChecked = 0;
    for (const run of this.runs) {
      runsChecked++;
      const found = find(run, key);
      if (found) return { value: found[1] ?? undefined, runsChecked }; // the newest copy wins
    }
    return { value: undefined, runsChecked };
  }

  // Merge every run into one: keep only the newest copy of each key, and drop tombstones,
  // since no older run is left for them to hide.
  compact(): void {
    const newest = new Map<string, string | null>();
    for (const run of [...this.runs].reverse()) for (const [k, v] of run) newest.set(k, v); // newer overwrite older
    const merged = [...newest].filter(([, v]) => v !== null).sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0));
    this.runs = [merged];
    this.written.compacted += merged.length;
  }
}

// Binary search in one sorted run: about log2(n) steps, like a B-tree inside one file.
function find(run: Entry[], key: string): Entry | undefined {
  let lo = 0;
  let hi = run.length - 1;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    if (run[mid][0] === key) return run[mid];
    if (run[mid][0] < key) lo = mid + 1;
    else hi = mid - 1;
  }
  return undefined;
}
```

## Step 1: what each piece does
<!-- bite: 4ed62bab-da86-4203-b31f-c53c6fc2bd28 -->

1. **`memtable`** is a `Map` standing in for the sorted structure real stores use (often a skip list). Writing the same key again just replaces it, in memory, for free.
2. **`flush`** sorts the memtable and puts it at the front of `runs`. In a real store, that's one new file on disk.
3. **`get`** checks the memtable, then each run from newest to oldest, and stops at the first copy it finds. `runsChecked` counts the files it had to open.
4. **`delete`** writes `null`, a tombstone. `get` treats a tombstone as "not there" and stops looking, so older copies stay hidden.
5. **`compact`** merges every run into one. Real stores merge a few at a time, level by level, but the idea is the same.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py btrees-and-lsm-trees-2/typescript` runs the tests and checks this page still shows the same code.

## Step 2: a busy day
<!-- bite: cb5d3157-8e12-4955-958d-40d001ba757c -->

Write `day.ts`. Make an `LsmStore` with room for 1,000 entries in memory. Then play a day: 10,000 orders, keys `order:00001` to `order:10000`, each written 4 times as it moves through `pending`, `cooking`, `ready` and `paid` (all the orders reach `pending`, then all reach `cooking`, and so on). That's 40,000 writes.

Before you run it, predict:

1. How many runs are on disk at the end?
2. How many runs does `get("order:10000")` check? And `get("order:00001")`?
3. How many does `get("order:99999")` check, a key that was never written?

<details><summary>What you should see</summary>

1. 40 runs: 40,000 writes, 1,000 per flush.
2. `order:10000` was the last write of the day, so it's in the newest run: 1 run checked. `order:00001` was paid at the start of the `paid` round, 10 runs ago: 10 runs checked. Both say `paid`.
3. All 40. A key that isn't anywhere can only be ruled out by checking every run.

</details>

**Done when** your script prints the run count and the three reads, and they match what you predicted, or you can say why they don't.

## Reads pay the cost
<!-- bite: 37fa1b7b-a69d-42a3-a435-2e5ae8bb4c2c -->

![Reading from 40 runs: check the memtable, then each run from newest to oldest, and stop at the first copy](../../images/bd-lsm-read-path.svg)

A B-tree read is always the same: two or three pages down one tree. An LSM read depends on how long ago the key was written, and on how many runs there are. The worst case is a key that isn't there, such as "has this idempotency key been seen before?", which is a question an API asks all the time.

## How real stores read less
<!-- bite: a3710d04-c3f8-46df-9faa-e83c9917a0e5 -->

Real stores fix most of this in two ways:

1. **A filter per run** (a **Bloom filter**): a few bytes per key that answer "definitely not in this file" or "maybe". It never says "not here" when the key is there. With it, a missing key costs almost no file reads.
2. **Compaction** keeps the number of runs small.

## Deletes are writes too
<!-- bite: c1464667-836b-4c3d-a892-047cf40495b3 -->

Runs never change, so `delete("order:00042")` can't remove anything. It writes a tombstone, which `get` finds first:

![Deleting in an LSM tree writes a tombstone: a newer entry that hides every older copy](../../images/bd-tombstone.svg)

All four old copies of order 42 are still on disk. The delete made the data bigger, not smaller. Only compaction removes them, and only once no older run is left that the tombstone needs to hide. This is why services that delete a lot on Cassandra (a queue table, say) are a well-known trap: reads wade through piles of tombstones until compaction catches up.

## Step 3: compact
<!-- bite: 926fdae7-68d4-42b0-ae50-e3b1d1334d27 -->

Delete `order:00042`, flush, and compact. Predict: how many runs remain, how many entries are in it, and how many runs does `get("order:00001")` check now? Also print `written`.

<details><summary>What you should see</summary>

1 run with 9,999 entries: one per order, newest copy only, and no order 42 (its tombstone had nothing older left to hide, so it went too). `get("order:00001")` checks 1 run. `written` is `{ flushed: 40001, compacted: 9999 }`.

</details>

![Entries on disk for 10,000 orders: 40,001 before compaction across 41 runs, 9,999 after in 1 run](../../images/bd-compaction.svg)

**Done when** compaction leaves one run, and you can say what happened to order 42's five entries.

## Compaction is the hidden write
<!-- bite: 46f957c8-f883-47bd-b6e5-abc157b37293 -->

Before compaction, the disk held 40,001 entries for 9,999 live orders: four times the space. Compaction brought that down, but it did it by reading every run and writing the 9,999 entries again. Those 9,999 are writes the app never asked for.

Here it's one compaction for one day. A real store compacts all the time, and a key may be rewritten many times as it moves down the levels. Published figures for RocksDB-style levelled compaction are often 10 to 30 times the data the app wrote. The difference from a B-tree is when and how: compaction writes big sequential files in the background, so the app's own writes stay fast. When writes outrun compaction, runs pile up, reads slow down, and eventually the store throttles writes until it catches up.

## Which one to choose
<!-- bite: 5b9056ab-c31c-4a86-a7ff-610a26fe8745 -->

1. **B-tree** (PostgreSQL, MySQL, SQLite): reads are predictable, two or three pages. Range queries walk the sorted leaves. Random writes are the expensive part. This fits most application data: orders, users, menus, payments, anything read in many different ways.
2. **LSM tree** (Cassandra, ScyllaDB, RocksDB): writes are cheap and sequential, whatever the key. Reads may check several files, deletes leave tombstones, and compaction uses disk and CPU in the background. This fits write-heavy data that is mostly read by key or recent time: event logs, GPS points, metrics, messages.

For Mama Put: orders, payments and the menu stay in PostgreSQL. If riders start sending their location every 5 seconds, that stream is the one to consider for an LSM store, or a PostgreSQL table built for appending (a `bigint` or UUIDv7 key, and no random indexes), which part 1 showed is cheap too.

## Step 4: your turn
<!-- bite: 2d26054c-5a7e-4f18-9cc0-daa76e0bff6e -->

On your own, change `LsmStore.get` to skip a run when the key is outside that run's range: below its first key or above its last. Runs are sorted, so those are `run[0][0]` and `run[run.length - 1][0]`.

Predict before you test, on the busy day: how many runs does `get("order:99999")` open now? And `get("order:05000a")`, a key that sorts just after `order:05000`? Then play the same day with 10,000 random keys from `crypto.randomUUID()` instead of `order:00001` to `order:10000`, and ask for a random UUID that was never written.

<details><summary>What you should see</summary>

On the busy day, both open 0 runs. Each round of writes went in key order, so each run holds a block of 1,000 neighbouring orders (`order:04001` to `order:05000`, and so on), and `order:05000a` falls between two blocks. With random keys, every run holds keys from all over the range, so every run's range covers almost everything: the missing UUID opens all 40.

A range check works only when keys arrive roughly in order, the same lesson as part 1. Real stores keep it, and add a Bloom filter, which answers for any key.

</details>

**Done when** your range check passes the old tests, opens no runs for `order:99999`, and you've seen it open all 40 with random keys.

## Check your understanding
<!-- bite: ad7f5a0a-da25-4512-8585-812a8ea5437d -->

Try each one before you open the answer.

1. <!-- q: mcq id="5c8e2f19" -->
   An LSM store has room for 500 entries in its memtable. 12,000 writes arrive, each to a different key, and there's no compaction. How many runs are on disk?

   - [ ] 1
   - [ ] 12
   - [x] 24
   - [ ] 500

   <details><summary>Answer</summary>

   24: each full memtable of 500 entries is flushed as one run, and 12,000 / 500 = 24.

   </details>

2. <!-- q: mcq id="a03d6b77" -->
   An LSM store has 30 runs and no filters. A request asks for a key that was never written. How many runs does it check?

   - [ ] 1
   - [ ] about 5, by binary search over the runs
   - [x] 30
   - [ ] 0, because the memtable says it's missing

   <details><summary>Answer</summary>

   All 30. The key could be in any run, and only checking each one rules it out. Per-run filters (Bloom filters) are how real stores avoid this.

   </details>

3. <!-- q: mcq id="e4b17a52" -->
   A key has 3 old copies in 3 runs. The app deletes it. What is on disk straight after the delete, once the memtable is flushed?

   - [ ] nothing for that key
   - [ ] only the newest copy
   - [x] the 3 old copies and a tombstone
   - [ ] the 3 old copies, marked deleted in place

   <details><summary>Answer</summary>

   The 3 old copies and a tombstone. Runs are never changed, so the delete is a new entry. The copies go only when compaction merges them away.

   </details>

4. <!-- q: exact id="3f6a90c2" answer="5" -->
   6,000 orders are each written 5 times (5 stages) into an LSM store, which is then fully compacted. How many times as many entries were on disk before compaction as after?

   <details><summary>Answer</summary>

   5 times: 30,000 entries before (every write), 6,000 after (one per order).

   </details>

5. <!-- q: open id="8d21c4e6" -->
   Mama Put's riders will send their location every 5 seconds, and the app shows each rider's last position and a 10-minute trail. Orders and payments are read in many ways for reports. Which data would you consider for an LSM store, and which would you keep in PostgreSQL's B-trees? Give a reason for each.

   <details><summary>Answer</summary>

   Rider locations suit an LSM store: a constant stream of small writes, read by rider and recent time, and rarely updated or read any other way. Orders and payments stay in PostgreSQL: they're updated, read in many ways (by customer, status, date, in reports), need transactions, and benefit from predictable two-or-three-page reads. An append-only PostgreSQL table with a growing key would also handle the locations at Mama Put's size.

   </details>

## Before moving on
<!-- bite: 05175c4b-34c9-4253-91d3-dfa5bba601da -->

Both designs answer the same question, "where does this row live?", and both have been used in this section through `EXPLAIN`'s eyes, one step at a time. Real queries join tables, filter, sort and group, and the database chooses between many ways of doing that. Next, Query Plans 1 reads a whole plan: what each step means, and the guesses the planner made to choose it.

## Related
<!-- bite: 12d718ca-f88a-4ca9-a8fd-ec7ff04d6700 -->

- [[databases/15-lsm-trees-1|LSM trees]]: levelled and size-tiered compaction, Bloom filters and the read, write and space trade-off in depth.
- [[databases/12-b-trees-and-indexes-1/index|B-trees and indexes]]: the other side, built by hand.
- [[backend/03-api-engineering/09-idempotency-and-retries-2/index|Idempotency and Retries 2]]: the "have I seen this key?" lookup that is a missing key most of the time.

## About this lesson
<!-- bite: 2938ec47-5a92-4ac3-9bb8-8b2a061de97d -->

- **Level:** intermediate. Part 2 of 2 on B-trees and LSM trees, in backend section 05.
- **Checked:** the lab plays the 40,000-write day into `LsmStore(1000)` and asserts 40 runs, `order:10000` found in 1 run and `order:00001` in 10, 40 runs checked for a missing key, a tombstone hiding order 42 while its old copies stay in the runs, and after a delete, flush and compaction 1 run of 9,999 entries with `written` = 40,001 flushed and 9,999 compacted. `scripts/diagrams/backend_db.py` works out the same run numbers for the pictures. The store is a model: real LSM stores keep runs as files, compact a few runs at a time, and use Bloom filters. The "10 to 30 times" figure for levelled compaction is the commonly quoted range for RocksDB, not measured here. Step 4's answers are in the lab too: 0 runs opened for `order:99999` and `order:05000a` on the busy day, all 40 for a missing UUID with random keys.
