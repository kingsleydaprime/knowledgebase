---
id: cc240aae-b3df-46fe-b9d0-d56029f1e558
---

# B-Trees and LSM Trees 1: How a B-Tree Takes Writes

**A B-tree database changes data in place, page by page, so how fast it writes depends on how many different pages your writes touch, and the kind of id you choose decides that.**

## What writing to a B-tree is
<!-- bite: c18cde08-3287-4145-a6b4-a6ae1c141fd7 -->

The two index lessons were about reading: one B-tree page lookup instead of 1,149 table pages. But Mama Put also writes all day. Every order is inserted, then updated as it goes from pending to paid. Where do those writes go, and what do they cost?

There are two main ways a database can store data on disk. **B-trees** change pages in place: PostgreSQL, MySQL, SQLite and SQL Server work this way. **LSM trees** never change anything in place; they write new data to the end and tidy up later: Cassandra, RocksDB and ScyllaDB work this way. This lesson is the B-tree's side, measured on PostgreSQL. [[backend/05-database-internals/04-btrees-and-lsm-trees-2/index|B-Trees and LSM Trees 2]] builds a small LSM tree and compares them.

## Before you start
<!-- bite: 3d30399b-1101-4a54-9d9a-8a2d2f4668ca -->

You should have finished [[backend/05-database-internals/02-indexes-2/index|Indexes 2]]: `store/` has the orders table and `explain.ts`.

After this lesson you will be able to:

1. Say the four steps of a write in a B-tree database.
2. Explain what a page split is and when it happens.
3. Show, with numbers, why random ids (UUIDv4) make writes and indexes worse than ever-growing ids.
4. Choose an id type for a new table.

## Where we stopped
<!-- bite: 52ace25e-02a0-42eb-9adf-b5e8df208d3d -->

`store/` has 100,000 orders with a `bigint` id. Mama Put wants to start making order ids on phones, before the order reaches the server, so the app can retry safely (the idempotency idea from [[backend/03-api-engineering/09-idempotency-and-retries-2/index|section 03]]). A phone can't ask the database for the next number, so the ids would be UUIDs. Today we measure what that choice costs, before making it.

## Think of it like this
<!-- bite: 10e6f7b5-0406-48a9-bac5-716916c94d2f -->

Mama Put's receipt notebook from Indexes 1 is sorted by receipt number. New receipts get the next number, so they always go on the last page. You write at the back, page after page, and never touch the old pages.

Now imagine the receipts get random numbers instead. Each new one belongs somewhere in the middle. You flip to that page, squeeze it in, and when a page is full you tear it in two and copy half onto a new page. Every receipt means finding a different page, and the notebook fills with half-empty pages.

**Where the picture stops working.** A database page lives on disk, and copying it into memory and back is the slow part. Flipping pages in a notebook is quick. The database's real cost is how many different pages it must read and write back.

## Terms used in this lesson
<!-- bite: d21e089c-8f0b-4f84-9889-35baac5c3279 -->

1. **In place**: This means changing data where it already sits on disk, instead of writing a new copy somewhere else.
2. **Dirty page**: This is a page that has been changed in memory and not yet written back to disk.
3. **Checkpoint**: This is when PostgreSQL writes all dirty pages back to disk, every few minutes, so the log before that point can be thrown away.
4. **Page split**: This is what happens when a new key belongs in a full B-tree page: the page becomes two pages, each about half full, and the parent page gets a new pointer.
5. **Fill** (or **leaf density**): This is how full the leaf pages of an index are, as a percentage.
6. **UUID**: This is a 128-bit id that any computer can make without asking anyone, written like `0193e4b2-...`. **UUIDv4** is random; **UUIDv7** starts with the time it was made, so newer ones sort after older ones.

## A write, in four steps
<!-- bite: a68dc147-a70c-4afa-90dd-ab69a2c3e1ba -->

`UPDATE orders SET status = 'paid' WHERE id = 42` doesn't append anything. PostgreSQL:

1. Writes a short record of the change to the **WAL**, the write-ahead log, at its end. This is what makes the change safe if the power goes.
2. Walks the B-tree on `id` to the page holding order 42.
3. Changes the row inside that 8 KB page, in memory. The page is now **dirty**.
4. Later, at a checkpoint, writes the whole 8 KB page back to its own place on disk.

## The cost is pages
<!-- bite: 2e64d89b-c4b8-4efe-b36f-263bf5be39f6 -->

![A B-tree database changes data in place: log the change, find the page, change it in memory, and write the whole page back to its own spot later](../../images/bd-in-place-update.svg)

So a small change costs a whole page write, eventually. If a thousand changes hit the same page before the checkpoint, it's still one page write. If they hit a thousand different pages, it's a thousand. **The number of different pages your writes touch is the cost.**

## Page splits
<!-- bite: e3e6f5ee-091a-408b-b89e-75efde850773 -->

Every index on the table works the same way: an insert puts the new key into its sorted place in a leaf. When that leaf is full, it **splits**:

![A page split: a new key arrives at a full leaf, so the leaf becomes two leaves, each half full](../../images/bd-page-split.svg)

Both halves now have room, and they'll fill up over time if new keys land in them. But if new keys never come back to that part of the index, the pages stay half empty forever.

PostgreSQL has one shortcut. When the new key is bigger than every key already there, it goes in the last leaf. When that leaf fills, PostgreSQL doesn't split it in half: it leaves it full (about 90%) and starts a fresh page. Keys that only ever grow, such as a counting `bigint` id or a timestamp, fill the index tightly, one page after another.

## Where new keys land
<!-- bite: 60ed9474-0635-4c0e-ad18-4ed98b5af913 -->

So it matters a lot whether your keys grow or jump about:

![Where new keys land: ever-growing keys always go to the last leaf; random keys land on any leaf](../../images/bd-key-order.svg)

1. **A `bigint` id from a sequence, or a UUIDv7**: every new id is bigger than the last. All inserts go to the same last leaf, which is already in memory. It fills, and a new one starts.
2. **A UUIDv4**: every new id is random. Each insert lands on a random leaf, so a thousand inserts touch hundreds of different pages, and every full leaf they hit splits in half.

Let's measure both.

## Step 1: the tools
<!-- bite: 3635c30d-0bfd-439b-a365-325af61a7ad5 -->

In `store/`, create `keys.ts`. It needs the `pgstattuple` extension (`CREATE EXTENSION pgstattuple;` once, as a superuser), which can look inside an index:

```ts
import pg from "pg";

export type Shape = { pages: number; leafPages: number; fullness: number; levels: number };

// How big an index is and how full its leaves are, from the pgstattuple extension.
export async function shape(db: pg.Client, index: string): Promise<Shape> {
  const { rows } = await db.query(
    "SELECT index_size / 8192 AS pages, leaf_pages, avg_leaf_density, tree_level FROM pgstatindex($1)", [index]);
  const r = rows[0];
  return { pages: Number(r.pages), leafPages: Number(r.leaf_pages),
           fullness: Number(r.avg_leaf_density), levels: Number(r.tree_level) + 1 };
}

// Inserts n orders whose id comes from `newId` (an SQL expression) and returns how many pages the insert
// changed ("dirtied"): every one of them has to be written back to disk later.
export async function pagesDirtied(db: pg.Client, table: string, newId: string, n: number): Promise<number> {
  await db.query("CHECKPOINT"); // start clean: every page is already on disk
  const { rows } = await db.query(
    `EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON)
     INSERT INTO ${table} SELECT ${newId}, 'suya' FROM generate_series(1, ${n})`);
  return rows[0]["QUERY PLAN"][0].Plan["Shared Dirtied Blocks"];
}
```

## Step 1: what each piece does
<!-- bite: 7af6824a-2b61-4eeb-a8e1-387fe4174425 -->

1. **`pgstatindex`** reads every page of an index and reports its size, its leaf pages, how full the leaves are on average, and its `tree_level` (0 means the root is a leaf, so levels is `tree_level + 1`).
2. **`CHECKPOINT`** writes every dirty page to disk first, so the count afterwards is only this insert's pages.
3. **`Shared Dirtied Blocks`** is how many pages this statement changed that weren't already changed. Each is a page write waiting for the next checkpoint.
4. **`newId`** is pasted into the SQL, so only ever pass it your own expressions, never user input.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py btrees-and-lsm-trees-1/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

## Step 2: three tables, three kinds of id
<!-- bite: 802b614c-d8ed-446a-96f5-98dad5f7d7bc -->

Make three tables of 100,000 orders that differ only in their id: `bigint` from a sequence, `uuidv7()` and `gen_random_uuid()` (a UUIDv4). Both UUID functions are built into PostgreSQL 18.

```sql
CREATE SEQUENCE order_no;
CREATE TABLE by_number (id bigint PRIMARY KEY, dish text NOT NULL);
CREATE TABLE by_uuid7  (id uuid   PRIMARY KEY, dish text NOT NULL);
CREATE TABLE by_uuid4  (id uuid   PRIMARY KEY, dish text NOT NULL);
INSERT INTO by_number SELECT nextval('order_no'), 'jollof' FROM generate_series(1, 100000);
INSERT INTO by_uuid7  SELECT uuidv7(),            'jollof' FROM generate_series(1, 100000);
INSERT INTO by_uuid4  SELECT gen_random_uuid(),   'jollof' FROM generate_series(1, 100000);
```

Before you look: which primary-key index will be biggest, and how full will its leaves be? Then print `shape()` of `by_number_pkey`, `by_uuid7_pkey` and `by_uuid4_pkey`.

<details><summary>What you should see</summary>

`by_number_pkey`: 276 pages, leaves 89.8% full, 2 levels. `by_uuid7_pkey`: 388 pages, 89.8% full, 3 levels. `by_uuid4_pkey`: about 520 to 550 pages, leaves only about 65% full, 3 levels. Your UUIDv4 numbers will differ a little, because the ids are random.

</details>

**Done when** you have the three shapes and can say which numbers come from the key's size and which from its order.

## Reading the shapes
<!-- bite: 4ae33085-e9c4-4d0b-9774-3fb867e9bad4 -->

![How full the leaves end up after 100,000 inserts: about 90% for bigint and UUIDv7, about 65% for UUIDv4](../../images/bd-leaf-fullness.svg)

Two separate things are going on.

1. **Size.** A UUID is 16 bytes, a `bigint` 8, so fewer UUIDs fit on a page: 388 pages against 276, though both are 90% full. That's the price of any UUID.
2. **Order.** UUIDv7 and UUIDv4 are the same size, but random inserts split leaves all over the index and leave them about two-thirds full. That's about 35% to 40% more pages for the same 100,000 ids, and more pages to keep in memory and to read on every lookup.

## Step 3: what the next 1,000 orders cost
<!-- bite: c48fd309-4cc1-4c58-bf28-132cda4c7222 -->

Now use `pagesDirtied` to add 1,000 more orders to each table, with the same kind of id it already has. Predict the three numbers first.

<details><summary>What you should see</summary>

About 11 pages for `bigint`, 13 for UUIDv7, and about 460 for UUIDv4.

</details>

**Done when** you have the three counts and can say why UUIDv4 is about 35 times the others.

## 13 pages against 460
<!-- bite: 739de66f-fe8a-4464-a2a3-ae6e62f92c29 -->

![Pages changed by 1,000 more inserts: about 11 with bigint ids, 13 with UUIDv7, about 460 with UUIDv4](../../images/bd-pages-dirtied.svg)

With growing ids, 1,000 inserts filled a few table pages and a few leaves at the end. With random ids, almost every insert landed on a different leaf: about 460 pages, about 3.8 MB to write back at the next checkpoint, for 1,000 small rows. Here every page was already in memory. In production, when the index is bigger than memory, each of those random leaves must first be read from disk too.

## Choosing an id
<!-- bite: 5ef9f3e5-b4c6-43b0-a5d2-3032f1a2d8af -->

1. **A `bigint` from the database** (`GENERATED ALWAYS AS IDENTITY`) is the smallest and fastest. Use it when the database makes every id.
2. **A UUIDv7** when ids must be made elsewhere: on a phone, in another service, before the row exists. It keeps the B-tree happy because it grows with time. Note that it reveals roughly when the row was made.
3. **A UUIDv4** only when the id must give nothing away, not even its time, and the table is small or rarely written. Many older systems use it everywhere; on a busy table it's the costliest of the three.

For Mama Put's phone-made order ids: UUIDv7.

## Step 4: your turn
<!-- bite: 79659b6c-02ae-4ba7-a4ff-57f7381a8353 -->

The kitchen logs an event every time an order changes stage: `order_events (id, order_id, stage, at)`. It gets about 50 inserts a second and is never updated.

On your own: pick the id type for `order_events`, and say what happens to the index on `order_id` (which is not ever-growing: events for old orders keep arriving). Then check one claim with the lab tools: make a table with an index on a random `order_id` between 1 and 100,000, insert 100,000 rows, and look at that index's `shape()`.

<details><summary>What you should see</summary>

`bigint` identity (the database makes every event id) or UUIDv7: both grow, so inserts stay at the end of the primary key, and the lab's identity key is about 90% full. The `order_id` index is a different story: each event's `order_id` lands somewhere in the middle, so its leaves split like a random key's. The lab measured it at about 78% to 82% full. That's better than the UUIDv4's 65%, partly because an `int` is small and PostgreSQL stores a repeated `order_id` only once per leaf, but still well below 90%. Any index on a column whose new values don't grow pays some of this cost, whatever the primary key is.

</details>

**Done when** you've chosen the id type with a reason, and measured the `order_id` index's fullness.

## Check your understanding
<!-- bite: 0f12c438-0413-4ddc-89be-fcfc98164700 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4e1b9c07" -->
   In PostgreSQL, a request runs `UPDATE accounts SET balance = 900 WHERE id = 7`. What eventually gets written to the table's file on disk?

   - [ ] only the changed `balance` value, a few bytes
   - [ ] a new copy of the whole table
   - [x] the whole 8 KB page that holds account 7
   - [ ] nothing: only the WAL is ever written

   <details><summary>Answer</summary>

   The whole 8 KB page. The change goes into the WAL first, then the page is changed in memory and written back to its own place on disk at a checkpoint. A page is the smallest thing the database writes.

   </details>

2. <!-- q: mcq id="b62d0f38" -->
   A full B-tree leaf holds keys 100, 200, 300, 400. Key 250 is inserted. What happens?

   - [ ] 250 is added to the end of the leaf, out of order
   - [x] the leaf splits into two leaves, each about half full, and the parent gets a new pointer
   - [ ] the oldest key, 100, is removed to make room
   - [ ] a new level is added on top of the tree

   <details><summary>Answer</summary>

   A page split. 250 belongs in the middle of a full leaf, so the leaf becomes two (here 100, 200 and 250, 300, 400), and the parent page gets a pointer to the new one. A new level is added only when the root itself splits.

   </details>

3. <!-- q: exact id="72c4ae19" answer="8" -->
   A UUID is 16 bytes and a `bigint` is 8. How many more bytes does each UUID key take than a `bigint` key?

   <details><summary>Answer</summary>

   8 bytes more per key, which is why the UUIDv7 index needed 388 pages against 276 for the `bigint` one, though both were about 90% full.

   </details>

4. <!-- q: mcq id="e9a35d62" -->
   Two tables each get 1,000 new rows. Table A's id is a UUIDv7, table B's is a UUIDv4, and both indexes have about 400 leaves. Which is true?

   - [ ] both touch about the same number of pages, since the ids are the same size
   - [x] A's inserts go to the last leaf or two; B's land on hundreds of different leaves
   - [ ] B touches fewer pages, because random ids spread the work out
   - [ ] A splits more pages, because it always writes to the same leaf

   <details><summary>Answer</summary>

   A's ids grow with time, so they all go to the end of the index. B's are random, so each lands on a random leaf: the lab measured about 460 pages changed against 13.

   </details>

5. <!-- q: open id="0d7f8b24" -->
   A teammate says, "UUIDs are bad for databases, always use integers." Is that right? Give the case for and against, and what you'd pick for ids made on a phone.

   <details><summary>Answer</summary>

   Half right. Every UUID is twice the size of a `bigint`, so its indexes are bigger. But the big cost is randomness, not UUIDs themselves: a UUIDv4 makes inserts land all over the index (about 65% full leaves, hundreds of pages per thousand inserts), while a UUIDv7 grows with time and behaves almost like an integer. For ids made on a phone, where the database can't hand out the next number, use UUIDv7.

   </details>

## Before moving on
<!-- bite: 480b96c4-14f9-4a68-b275-276e0b976533 -->

Every cost in this lesson comes from one decision: change pages in place. It's why reads are so quick, one known page, and why random writes are so expensive. What if the database never changed a page at all? It would collect writes in memory, write them out in one sorted batch, and sort out the old copies later. That's the LSM tree, and in [[backend/05-database-internals/04-btrees-and-lsm-trees-2/index|B-Trees and LSM Trees 2]] you build one.

## Related
<!-- bite: 119630ef-5416-4df1-937f-da4478ada532 -->

- [[databases/12-b-trees-and-indexes-1/index|B-trees and indexes]]: how a B-tree grows and splits, built by hand.
- [[databases/29-durability-and-recovery-1|Durability and recovery]]: the WAL and checkpoints in depth.
- [[backend/03-api-engineering/09-idempotency-and-retries-2/index|Idempotency and Retries 2]]: why a client might make its own ids.

## About this lesson
<!-- bite: 9041f719-11b6-4d98-8315-8e162101d4a4 -->

- **Level:** intermediate. Part 1 of 2 on B-trees and LSM trees, in backend section 05.
- **Checked:** the lab builds the three tables in a throwaway PostgreSQL 18.6 and asserts 276 and 388 pages for the `bigint` and UUIDv7 primary keys, both about 90% full, UUIDv4 leaves between 58% and 72% full with more than 1.3 times the UUIDv7 pages, 2, 3 and 3 levels, fewer than 30 pages dirtied by 1,000 more inserts for the growing ids and more than 300 for UUIDv4. Four runs gave UUIDv4 indexes of 515 to 550 pages, 63% to 68% full, and 458 to 464 pages dirtied; the lesson quotes rounded values from those runs. The lab runs with `fsync` and full-page writes off, which changes how much is written to the WAL but not which pages are dirtied. "Each random leaf must first be read from disk" is how PostgreSQL behaves when the index doesn't fit in memory; the lab's indexes fit, so it isn't measured here. Step 4 is in the lab too: the identity primary key ends up about 90% full and the index on a random `order_id` between 70% and 86% (78% to 82% in four runs).
