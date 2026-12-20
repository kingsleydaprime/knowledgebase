---
id: a7f8d41d-d53c-4c02-a234-0c37e292a896
---

# Indexes 1: Finding One Order Without Reading Them All

**An index is a second, sorted copy of one column that tells the database exactly where the matching rows are, so it reads a handful of pages instead of the whole table.**

## What an index is
<!-- bite: 77756861-fa5c-4363-9b14-bfd87033d8d3 -->

A customer rings Mama Put: "Where's my order? My number is 08000000042." The orders API runs `SELECT * FROM orders WHERE phone = '08000000042'`. With ten orders in the table that's instant, whatever the database does. With 100,000 orders, how it finds those rows starts to matter.

Without help, the database has one way to answer: read every order and keep the ones with that phone number. An **index** is the help. It's a separate structure, kept sorted by phone, that says "08000000042 is on these pages". This lesson measures the difference on a real PostgreSQL, and looks inside the structure, a **B-tree**, to see why it's so fast.

## Before you start
<!-- bite: 131d8182-bd49-4fcd-bd62-b26f1fc07725 -->

You should have finished [[backend/03-api-engineering/09-idempotency-and-retries-2/index|Idempotency and Retries 2]]: `api/` is a Mama Put orders API.

You also need PostgreSQL 16 or later. Install it from your package manager (`sudo dnf install postgresql-server`, `brew install postgresql@18`), or run it in a container: `docker run -d --name mama-db -e POSTGRES_PASSWORD=dev -p 5432:5432 postgres:18`. `psql` must connect: `psql -h localhost -U postgres -c 'select version()'`.

After this lesson you will be able to:

1. Say what a full table scan is and why it gets slower as the table grows.
2. Create an index and show, with `EXPLAIN`, that the database uses it.
3. Explain how a B-tree finds one value in two or three page reads.
4. Count the pages a query reads, so "is it faster?" has a number for an answer.

## Where we stopped
<!-- bite: 42d6d233-37fb-475c-8a8d-8e4ac7b151d7 -->

So far `api/` kept its orders in memory, so every restart lost them. From this section on, orders live in PostgreSQL, and we grow a new folder, `store/`, beside `api/`: the database setup and the small tools for looking at what the database does. Today it gets a table of 100,000 orders and a helper that tells us how many pages each query reads.

## Think of it like this
<!-- bite: b5c2b36b-579a-4ae7-ae7e-b4bf1a3bbf35 -->

Mama Put keeps every receipt in a big box, in the order they were written. A customer asks for their receipts. You tip the box out and look at every single one, because a receipt for 08000000042 could be anywhere. That's slow, and it gets slower every day the box fills up.

So you make a little notebook. Each page lists phone numbers in order, and next to each number, which bundles in the box hold that customer's receipts. Now you flip to the right page of the notebook, read off "bundles 0, 230, 459, 689, 919", and pull out just those five.

**Where the picture stops working.** You write the notebook once. A database has to update its index on every new order, which costs something on every write. That cost is half of [[backend/05-database-internals/02-indexes-2/index|Indexes 2]].

## Terms used in indexing
<!-- bite: 0df99fd7-6fc7-44b7-bb7c-1880b68132aa -->

1. **Page**: This is the block a database reads and writes, 8 KB in PostgreSQL. A table is a long row of pages, about 87 orders to a page here.
2. **Sequential scan** (or **full table scan**): This is reading every page of the table and checking every row.
3. **Index**: This is a separate structure, sorted by one or more columns, that points at the rows holding each value.
4. **B-tree**: This is the shape almost every database index has: a tree of pages, a root at the top, leaves at the bottom holding the sorted values.
5. **Leaf**: This is a bottom page of a B-tree. It lists values in order, each with the addresses of its rows.
6. **Row address**: This is where a row lives: its page number and its slot on that page. PostgreSQL calls it the `ctid`.
7. **Query plan**: This is the database's chosen way of running a query, such as "sequential scan" or "use this index". `EXPLAIN` shows it.

## Step 1: a table with 100,000 orders
<!-- bite: 9418300b-3e8b-437d-90a5-69f0ab73ee88 -->

In `store/`, create `seed.sql`. It makes the `orders` table and fills it with a year of orders, one every 5 minutes, from 20,000 customers with 5 orders each:

```sql
CREATE TABLE orders (
  id         bigint PRIMARY KEY,
  phone      text NOT NULL,
  email      text NOT NULL,
  dish       text NOT NULL,
  status     text NOT NULL,
  created_at timestamptz NOT NULL
);
INSERT INTO orders
SELECT i,
       '080' || lpad((i % 20000)::text, 8, '0'),
       'Customer' || (i % 20000) || '@Mail.ng',
       (ARRAY['jollof', 'egusi', 'suya', 'moi moi', 'fried rice'])[1 + i % 5],
       CASE WHEN i > 99800 THEN 'pending' ELSE 'paid' END,
       timestamptz '2026-01-01 00:00Z' + i * interval '5 minutes'
FROM generate_series(1, 100000) AS i;
VACUUM ANALYZE orders;
```

Run it with `psql -h localhost -U postgres -f seed.sql`. `generate_series` makes the numbers 1 to 100,000, and each becomes one order. Customer 42 placed orders 42, 20042, 40042, 60042 and 80042. `VACUUM ANALYZE` tidies the table and counts what's in it, so the database's guesses later are good ones.

## Step 2: a helper that counts pages
<!-- bite: 717e2db3-5802-4892-ba77-2376fafd7ddd -->

Timings jump around with whatever else your laptop is doing. Pages read don't. In `store/`, run `npm init -y && npm install pg`, then create `explain.ts`:

```ts
import pg from "pg";

export type Plan = { node: string; index?: string; rows: number; pages: number };

// Runs the query for real under EXPLAIN ANALYZE and keeps the three numbers that matter here:
// how the database found the rows, how many it returned, and how many 8 KB pages it touched.
export async function explain(db: pg.Client, sql: string, params: unknown[] = []): Promise<Plan> {
  const { rows } = await db.query(`EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) ${sql}`, params);
  const top = rows[0]["QUERY PLAN"][0].Plan;
  return {
    node: top["Node Type"],
    index: top["Index Name"],
    rows: top["Actual Rows"],
    pages: top["Shared Hit Blocks"] + top["Shared Read Blocks"],
  };
}
```

## Step 2: what each piece does
<!-- bite: e55d9d0d-043d-437a-8f5c-43cf888bbb9e -->

1. **`EXPLAIN ANALYZE`** runs the query for real and reports how it was run, instead of the results. `BUFFERS` adds the pages touched; `FORMAT JSON` makes it easy to read from code.
2. **`Node Type`** is the step the plan starts with: `Seq Scan`, `Index Scan` and so on.
3. **`Shared Hit Blocks` + `Shared Read Blocks`** is pages found in memory plus pages read from disk. Together they're every page the query touched.
4. **`new pg.Client()`** with no settings reads `PGHOST`, `PGPORT`, `PGUSER` and `PGPASSWORD` from the environment, the same as `psql`.

Query Plans 1, later in this section, reads whole plans. Today we only need these three numbers.

## Step 3: predict, then look without an index
<!-- bite: e26c9651-96be-4b58-8dbd-441a5d0a211c -->

Write `look.ts` that connects, prints `await explain(db, "SELECT * FROM orders WHERE phone = $1", ["08000000042"])`, and ends the connection. Run it with `node look.ts`.

Before you run it, write down how many pages you expect it to read. Then ask the database how big the table is: `SELECT pg_relation_size('orders') / 8192;`

<details><summary>What you should see</summary>

`{ node: 'Seq Scan', rows: 5, pages: 1149 }`, and the table is 1,149 pages. To find 5 orders the database read every page, all 100,000 rows. Double the orders and it reads double the pages.

</details>

**Done when** you have the plan printed and can say why the page count equals the table's size.

## Step 4: add the index
<!-- bite: 4f65652a-f6ee-43fa-b96b-c6dbf9c4a41a -->

```sql
CREATE INDEX orders_phone_idx ON orders (phone);
```

Run `look.ts` again. Predict first: more pages, fewer, or the same?

<details><summary>What you should see</summary>

`{ node: 'Bitmap Heap Scan', rows: 5, pages: 7 }`. Same 5 orders, 7 pages instead of 1,149.

</details>

**Done when** your index exists and the same lookup reads 7 pages.

## 1,149 pages against 7
<!-- bite: b30d8b93-0ecd-4ec6-8a9e-3b33ea1a5523 -->

![Pages read to find one customer's 5 orders among 100,000: 1,149 with no index, 7 with an index on phone](../../images/bd-pages-read.svg)

The same question, the same 5 orders, 164 times fewer pages. Where do the 7 come from?

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py indexes-1/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

## Where the 7 pages come from
<!-- bite: 4fe53e7d-8c8c-4f10-8836-7b770068cc4c -->

The index on phone is a **B-tree**. Its pages hold phone numbers in sorted order. The top page, the **root**, holds 164 pointers, one per leaf, each with the first phone on that leaf. To find 08000000042, the database reads the root, sees it belongs to leaf 1, and reads leaf 1. That's 2 pages.

Leaf 1 lists 08000000042 with 5 row addresses, on table pages 0, 230, 459, 689 and 919. The orders were placed months apart, so each sits on a different page. 5 more pages: 7 in all.

## The lookup, drawn
<!-- bite: e2d7a488-2b0d-4904-ae4a-2ed15f06aeba -->

![Looking up phone 08000000042: the root page says which leaf, the leaf lists 5 row addresses, and the database reads only those 5 table pages: 7 pages in all](../../images/bd-btree-lookup.svg)

The plan said `Bitmap Heap Scan` because, with 5 rows on 5 pages, PostgreSQL first collects all the addresses from the index, sorts them by page, then reads the table pages in order. With one row it would do a plain `Index Scan`.

## Why it stays fast as the table grows
<!-- bite: ccf7647c-b633-483b-8c93-3e688a4e28a1 -->

One leaf page holds about 600 phone numbers. One root page can point at about 600 leaves. So two levels reach 600 × 600 = 360,000 rows, and each extra level multiplies by about 600 again:

![Each extra level multiplies the rows a B-tree can reach by about 600: 1 level 600 rows, 2 levels 360,000, 3 levels 216 million, 4 levels 129.6 billion](../../images/bd-btree-levels.svg)

A table of 200 million orders needs only one more level: 3 index pages instead of 2. The sequential scan of that table reads about 2.3 million pages. That's why the index is the difference between a query that's fast forever and one that gets slower every day.

The [[databases/12-b-trees-and-indexes-1/index|B-trees and indexes]] lesson in the Databases subject builds a B-tree by hand and shows how pages split as it grows.

## The primary key is already an index
<!-- bite: 32a52a10-c9f1-4502-a419-a0bee81317fd -->

`PRIMARY KEY` on `id` made an index called `orders_pkey` without being asked. So `GET /orders/424` (`WHERE id = 424`) was fast from the start: root, leaf, then the one table page.

That's the rule for the API: **every column you look rows up by needs an index**, and the primary key is the one you get for free. Phone, email and status are not indexed until you say so.

## Step 5: your turn
<!-- bite: c69b9559-1a2a-4adb-a417-99d63fd23088 -->

On your own, without the lab: use `explain` on `SELECT * FROM orders WHERE id = 424`, then on `SELECT * FROM orders WHERE email = 'Customer42@Mail.ng'`. Predict the node type and pages for each before running.

<details><summary>What you should see</summary>

The `id` lookup is an `Index Scan` on `orders_pkey`, 3 pages (root, leaf, one table page). The email lookup is a `Seq Scan`, 1,149 pages: nobody made an index on email.

</details>

**Done when** you have both plans and can say why one reads 3 pages and the other 1,149.

## Check your understanding
<!-- bite: 722826b3-62c4-464e-849b-7e519bf04169 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7d2e41a0" -->
   A `users` table has 50,000 rows on 700 pages, and no index on `email`. How many pages does `SELECT * FROM users WHERE email = 'ada@mail.ng'` read?

   - [ ] 1
   - [ ] about 3
   - [x] 700
   - [ ] 50,000

   <details><summary>Answer</summary>

   700. With no index the database does a sequential scan: it reads every page of the table, whatever it's looking for. It counts pages, not rows: 50,000 rows sit on 700 pages.

   </details>

2. <!-- q: exact id="c4a19f62" answer="3" -->
   A B-tree index has a root page and one level of leaves. Looking up one id finds one row. How many pages are read in all, counting the table page?

   <details><summary>Answer</summary>

   3: the root, one leaf, then the one table page the leaf points at.

   </details>

3. <!-- q: mcq id="e80b3d17" -->
   A B-tree page holds about 600 entries. A table grows from 300,000 rows to 100 million. What happens to the number of index pages one lookup reads?

   - [ ] it grows about 330 times, like the table
   - [x] it goes up by one, from 2 to 3
   - [ ] it stays exactly the same
   - [ ] it doubles

   <details><summary>Answer</summary>

   One more page. Two levels reach 600 × 600 = 360,000 rows, so 300,000 fits in 2. Three levels reach 216 million, so 100 million fits in 3. Each extra level multiplies the reach by about 600.

   </details>

4. <!-- q: mcq id="1f9a6c58" -->
   A customer has 4 orders placed weeks apart. With an index on `phone` (a root and leaves), how many pages does finding all 4 read?

   - [ ] 2
   - [ ] 3
   - [ ] 4
   - [x] 6

   <details><summary>Answer</summary>

   6: 2 index pages (the root and one leaf), then 4 table pages, because orders placed weeks apart sit on different pages of the table.

   </details>

5. <!-- q: open id="5b02e7d9" -->
   The `GET /orders?phone=...` endpoint took 2 ms in testing and 900 ms a year after launch, with no code change. Explain the most likely cause and how you'd check it.

   <details><summary>Answer</summary>

   There's probably no index on `phone`, so every request is a sequential scan, and its cost grows with the table: a year of orders means many more pages to read. Check with `EXPLAIN (ANALYZE, BUFFERS)` on the query: a `Seq Scan` reading as many pages as the table has confirms it. `CREATE INDEX ... ON orders (phone)` fixes it, and the time stays flat as the table keeps growing.

   </details>

## Before moving on
<!-- bite: 3469c9f7-512e-4934-80c9-af9cbe140ea4 -->

One index on one column turned 1,149 pages into 7. But real queries are rarely "one column equals one value". The kitchen screen wants pending orders, newest first, 20 at a time: a filter, a sort and a limit. An index on `status` alone helps less than you'd think. In [[backend/05-database-internals/02-indexes-2/index|Indexes 2]] we build an index that answers that whole question, see when an index can't be used at all, and measure what every index costs each insert.

## Related
<!-- bite: 7121a985-1c4c-43fb-a83c-aaa9a83b776e -->

- [[databases/12-b-trees-and-indexes-1/index|B-trees and indexes]]: building a B-tree, page splits, clustered and secondary indexes, in depth.
- [[databases/09-storage-and-page-layout-1|Storage and page layout]]: what's inside one 8 KB page.
- [[backend/03-api-engineering/05-pagination-2/index|Pagination 2]]: the cursor query and the index it needs.

## About this lesson
<!-- bite: 3aa2ace4-a0b9-482c-9dea-40c5eb500954 -->

- **Level:** intermediate. Part 1 of 2 on indexes, the first lesson of backend section 05.
- **Checked:** the lab seeds the same 100,000 orders into a throwaway PostgreSQL 18.6 and asserts a `Seq Scan` reading all 1,149 pages, a `Bitmap Heap Scan` reading 7 (2 from a `Bitmap Index Scan` on the new index), a level-1 B-tree (a root above the leaves), and a 3-page `Index Scan` on `orders_pkey`. The leaf count (164), the 5 table pages and the leaf boundaries in the picture were read from the same database with `pageinspect`; `scripts/diagrams/backend_db.py` holds them and checks they agree. "About 600 entries a page" is 100,000 entries over 166 index pages, rounded; the levels picture is that estimate, not a measurement of a 200-million-row table.
