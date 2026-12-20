---
id: 051c6436-e9ca-435c-92b3-a516737cec10
---

# Normalisation 1: One Fact, One Place

**Normalisation is arranging your tables so each fact is stored in exactly one place, so changing it means changing one row.**

## What normalisation is
<!-- bite: 4fd7ea11-c0f9-4655-a942-1bfba2a40278 -->

Mama Put's first orders table was one wide table. Every order row carried the customer's phone, name and address, and the dish with its price. It's the obvious design: one row has everything the kitchen screen needs.

The trouble is that "where Ada lives" is now written in every order Ada ever placed. A fact that's written five times can end up saying five different things. **Normalisation** is the cure: give each fact one home (customers in one table, dishes in another), and have orders point at them. This lesson breaks the wide table three ways on a real PostgreSQL, then splits it and measures what changed.

## Before you start
<!-- bite: c4dda8a8-ffca-4b34-a720-2af6785826bb -->

You should have finished [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]]: `store/` has a PostgreSQL with Mama Put's orders, and you can read a query's plan.

After this lesson you will be able to:

1. Spot a fact that's copied into many rows, and say what can go wrong with it.
2. Name the three anomalies (update, insert and delete) and show each one in SQL.
3. Split a wide table into tables that each hold one kind of thing, joined by keys.
4. Say what the split costs: reads now need a join.

## Where we stopped
<!-- bite: 7ebcbf60-d29d-4c90-9577-8a0380a51784 -->

Section 05 was about what the database does with a table: how it finds rows, plans queries and keeps requests apart. This section is about the shape of the tables themselves. We start with a small, deliberately badly shaped copy of Mama Put's orders in `store/model/`, fix its shape over two lessons, then make it fast again (Denormalisation), and finally split it across files and machines (Partitioning, Read Replicas, Sharding).

## Think of it like this
<!-- bite: 3ca5af50-d2d7-495d-b6e1-40e5349fbec6 -->

Mama Put writes every order in one big notebook. Each line has the customer's name, their address and what they ate. Ada orders five times, so her address is written five times.

Ada moves house. She tells the boy at the counter, and he crosses out the address on her last order only. Now the notebook says two different things about where Ada lives, and the delivery rider picks the wrong one.

So Mama Put starts a second, small notebook: one page per customer, with the address written once. The orders notebook just says "Ada, 2 plates of jollof". When Ada moves, there's one address to change.

**Where the picture stops working.** In the notebook, flipping to Ada's page to find her address is quick. A database has to look the address up for every order it shows, a **join**. That cost is real, and it's what [[backend/06-data-modelling/03-denormalisation-1/index|Denormalisation 1]] is about.

## Terms used in normalisation
<!-- bite: 1901b2bf-4fa0-4408-966a-9de8885af81e -->

1. **Fact**: This is one thing that's true, such as "customer 08000000042 lives at 42 Herbert Macaulay Way".
2. **Redundancy**: This is the same fact stored in more than one row. It isn't wrong by itself, but every copy has to be kept the same.
3. **Anomaly**: This is a way the data goes wrong because a fact is copied, or because two unrelated facts share a row. There are three: update, insert and delete.
4. **Normalisation**: This is splitting tables so each fact lives in one place, with keys to link them.
5. **Foreign key**: This is a column that holds another table's key, such as `orders.phone` holding a `customers.phone`. The database refuses a value that isn't there.
6. **Join**: This is a query that puts rows from two tables back together by matching a key, such as each order with its customer.

## Step 1: a wide orders table
<!-- bite: 2671325e-a8a0-4942-b852-51a54eba3bef -->

In `store/model/`, create `wide.sql`. It makes 10,000 orders from 2,000 customers, 5 orders each, one order an hour from 1 January 2025:

```sql
CREATE TABLE orders (
  id         bigint PRIMARY KEY,
  phone      text NOT NULL,
  name       text NOT NULL,
  address    text NOT NULL,
  dish       text NOT NULL,
  price_kobo int  NOT NULL,
  plates     int  NOT NULL,
  created_at timestamptz NOT NULL
);
INSERT INTO orders
SELECT i,
       '080' || lpad(((i - 1) / 5)::text, 8, '0'),
       'Customer ' || (i - 1) / 5,
       ((i - 1) / 5) || ' Herbert Macaulay Way, Yaba, Lagos',
       d.dish, d.price_kobo,
       1 + i % 3,
       timestamptz '2025-01-01 00:00Z' + i * interval '1 hour'
FROM generate_series(1, 10000) AS i
JOIN (VALUES (0, 'jollof', 250000), (1, 'egusi', 300000), (2, 'suya', 200000),
             (3, 'moi moi', 80000), (4, 'fried rice', 270000)) AS d (n, dish, price_kobo) ON d.n = i % 5;
VACUUM ANALYZE orders;
```

Run it with `psql -f wide.sql`.

## Step 1: who's in it
<!-- bite: 2a8c9c2a-0636-4c55-8b26-0bb397239255 -->

`(i - 1) / 5` is whole-number division, so orders 1 to 5 belong to customer 0, 6 to 10 to customer 1, and so on. Ada is customer 42, phone 08000000042. `SELECT id, phone, name, address, dish FROM orders WHERE phone = '08000000042';` shows her:

![One wide orders table: Ada's name and address are copied into every one of her 5 orders](../../images/bm-wide-table.svg)

The yellow cells are one fact each, written five times. Across the table that's 10,000 copies of 2,000 names, 10,000 copies of 2,000 addresses and 10,000 copies of 5 prices.

**Done when** your table has 10,000 rows and Ada's query returns orders 211 to 215.

## Step 2: a helper that asks "how many answers?"
<!-- bite: 9129e803-22e6-44cf-94d7-849b511985a3 -->

In `store/model/`, run `npm init -y && npm install pg`, then create `facts.ts`:

```ts
import pg from "pg";

type Db = pg.Pool | pg.PoolClient;

// How many different answers the database gives to "where does this customer live?".
// One fact stored once can only have one answer. Copied into many rows, it can have several.
export async function addressesOf(db: Db, phone: string): Promise<string[]> {
  const { rows } = await db.query(
    "SELECT DISTINCT address FROM orders WHERE phone = $1 ORDER BY address", [phone]);
  return rows.map((r) => r.address);
}

// The "change my address" endpoint, written two ways against the wide table.
// rowCount is how many rows the UPDATE changed.
export async function moveCustomer(db: Db, phone: string, address: string): Promise<number> {
  const r = await db.query("UPDATE orders SET address = $2 WHERE phone = $1", [phone, address]);
  return r.rowCount ?? 0;
}

export async function moveCustomerOnLatestOrder(db: Db, phone: string, address: string): Promise<number> {
  const r = await db.query(
    `UPDATE orders SET address = $2
     WHERE id = (SELECT max(id) FROM orders WHERE phone = $1)`, [phone, address]);
  return r.rowCount ?? 0;
}

// 8 KB pages the tables' rows take on disk (not counting their indexes).
export async function pages(db: Db, ...tables: string[]): Promise<number> {
  let total = 0;
  for (const t of tables) {
    const { rows } = await db.query("SELECT pg_relation_size($1) / 8192 AS n", [t]);
    total += Number(rows[0].n);
  }
  return total;
}
```

## Step 2: what each piece does
<!-- bite: 2e19a77e-7085-453c-baa9-1f701bb2236f -->

1. **`addressesOf`** asks the wide table where a customer lives. `DISTINCT` folds identical copies into one, so a healthy customer gets back exactly one address.
2. **`moveCustomer`** changes the address on every one of the customer's orders. That's the right fix for this design.
3. **`moveCustomerOnLatestOrder`** changes it on the newest order only. It's the bug you write when the screen you're building is "edit this order's delivery address".
4. **`pages`** reports a table's size in 8 KB pages, the unit from [[backend/05-database-internals/01-indexes-1/index|Indexes 1]].

## Step 3: the update anomaly
<!-- bite: 8bc67406-5c0f-4d25-8319-bfa68543a212 -->

Write `look.ts` that calls `moveCustomerOnLatestOrder(pool, "08000000042", "7 Allen Avenue, Ikeja")`, prints the count it returns, then prints `addressesOf` for Ada. Predict first: how many addresses come back?

<details><summary>What you should see</summary>

`1` row changed, then two addresses: `42 Herbert Macaulay Way, Yaba, Lagos` and `7 Allen Avenue, Ikeja`. The database now has two answers to one question.

</details>

## The update anomaly, drawn
<!-- bite: ac5372ec-a76d-413f-aa78-38e69c4c17ba -->

![An update anomaly: changing the address on only the latest order leaves two answers to "where does Ada live?"](../../images/bm-update-anomaly.svg)

This is an **update anomaly**: one fact, many copies, and an update that missed some. `moveCustomer` fixes it by changing all 5 rows. It works, but every piece of code that changes an address now has to remember there are 5 copies.

**Done when** you've seen two addresses, then one again after `moveCustomer` (which returns 5).

## Step 4: the insert anomaly
<!-- bite: 3e06be07-15c3-45c7-bfca-818de245afad -->

Mama Put adds abacha to the menu at ₦2,000. Where does that price go? The only place a price lives is on an order row, and nobody has ordered abacha yet. Try it:

```sql
INSERT INTO orders (id, dish, price_kobo) VALUES (10001, 'abacha', 200000);
```

<details><summary>What you should see</summary>

`ERROR: null value in column "phone" of relation "orders" violates not-null constraint` (code `23502`). To store a dish's price you need a customer, an address and an order, none of which exist.

</details>

This is an **insert anomaly**: you can't record one fact without inventing another. The same happens to a customer who signs up but hasn't ordered: there's no row for them to live in.

**Done when** you've seen the `23502` error and can say which missing fact caused it.

## Step 5: the delete anomaly
<!-- bite: ccb491ae-e6ec-4523-9d6d-b4be715c903b -->

Mama Put keeps only the last year of orders, so it deletes 2025's:

```sql
DELETE FROM orders WHERE created_at < '2026-01-01 00:00Z';
SELECT count(DISTINCT phone) FROM orders;
```

Predict first: of 2,000 customers, how many does the database still know?

<details><summary>What you should see</summary>

`DELETE 8759`, then `249`. Every customer whose orders were all in 2025 is gone: 1,751 names and addresses deleted along with their orders. `addressesOf` for Ada returns `[]`.

</details>

## The delete anomaly, drawn
<!-- bite: 1996e44c-58a1-4551-bb03-44ad5b07887e -->

![Customers the database still knows after deleting 2025's 8,759 orders: 249 with one wide table, all 2,000 with a customers table](../../images/bm-delete-anomaly.svg)

This is a **delete anomaly**: deleting one fact (an old order) deleted another (who a customer is), because they shared a row.

**Done when** you've seen 249 and can say why the right answer is 2,000.

## Step 6: one table for each kind of thing
<!-- bite: 5dd3ce69-1784-490c-b57e-404de16bd13f -->

The three anomalies have one cause: customers, dishes and orders are three kinds of thing sharing one row. Create `split.sql`:

```sql
CREATE TABLE customers (
  phone   text PRIMARY KEY,
  name    text NOT NULL,
  address text NOT NULL
);
CREATE TABLE dishes (
  dish       text PRIMARY KEY,
  price_kobo int  NOT NULL
);
CREATE TABLE orders (
  id         bigint PRIMARY KEY,
  phone      text NOT NULL REFERENCES customers,
  dish       text NOT NULL REFERENCES dishes,
  plates     int  NOT NULL,
  created_at timestamptz NOT NULL
);
INSERT INTO customers
SELECT '080' || lpad(c::text, 8, '0'), 'Customer ' || c, c || ' Herbert Macaulay Way, Yaba, Lagos'
FROM generate_series(0, 1999) AS c;
INSERT INTO dishes VALUES ('jollof', 250000), ('egusi', 300000), ('suya', 200000),
                          ('moi moi', 80000), ('fried rice', 270000);
INSERT INTO orders
SELECT i, '080' || lpad(((i - 1) / 5)::text, 8, '0'),
       (ARRAY['jollof', 'egusi', 'suya', 'moi moi', 'fried rice'])[1 + i % 5],
       1 + i % 3,
       timestamptz '2025-01-01 00:00Z' + i * interval '1 hour'
FROM generate_series(1, 10000) AS i;
VACUUM ANALYZE customers, dishes, orders;
```

## Step 6: the same data, three tables
<!-- bite: dd943bae-4836-41c7-b3c5-d0061ab120d2 -->

`REFERENCES customers` makes `orders.phone` a **foreign key**: the database refuses an order for a phone that isn't in `customers`.

![The same data in three tables: each fact stored once, and orders point at the customer and the dish by their key](../../images/bm-split-tables.svg)

## Step 6: the three anomalies again
<!-- bite: 1e98051a-935b-4c46-8905-31bbd3a271be -->

Run the three tests again on the new tables (drop the old `orders` first):

1. **Update**: `UPDATE customers SET address = '7 Allen Avenue, Ikeja' WHERE phone = '08000000042'` changes `1` row, and there's no other copy to miss.
2. **Insert**: `INSERT INTO dishes VALUES ('abacha', 200000)` works. No order needed.
3. **Delete**: `DELETE FROM orders WHERE created_at < '2026-01-01 00:00Z'` still deletes 8,759 orders, and `SELECT count(*) FROM customers` is still 2,000.

**Done when** all three behave as listed.

## It's smaller too
<!-- bite: 859933b7-8b69-471f-ab59-ff0f037fb285 -->

Each name and address is now stored once, not five times. `pages` measures both designs:

![Pages on disk for the same 10,000 orders: 156 for one wide table, 111 for the three tables together](../../images/bm-split-pages.svg)

156 pages against 86 + 24 + 1 = 111, about 29% less. On this table that's a few hundred kilobytes. On Mama Put's real orders, with a long address and a long name on every order for years, it's the difference between a table that fits in memory and one that doesn't.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py normalisation-1/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

## The price: reads need a join
<!-- bite: cb17a7dc-f1e6-4959-96e0-1c8f1f9174bd -->

The kitchen screen used to read one row and have everything. Now the name lives in `customers` and the price in `dishes`, so showing Ada's orders means putting them back together:

```sql
SELECT o.id, c.name, o.dish, o.plates * d.price_kobo AS total_kobo
FROM orders o JOIN customers c USING (phone) JOIN dishes d USING (dish)
WHERE o.phone = '08000000042' ORDER BY o.id;
```

Order 211 comes back as `Customer 42, egusi, 600000`: 2 plates at ₦3,000. A join on a key is cheap: the database looks up each order's customer through the primary-key index, as in [[backend/05-database-internals/05-query-plans-1/index|Query Plans 1]]. It's still more work than reading one row, and on a busy page it adds up. Writing data once and joining to read it is the normalised trade.

## Step 7: your turn
<!-- bite: 80298f94-a897-4902-b49d-296a7ade4a56 -->

On your own, without the lab: in the wide table, Mama Put raises suya from ₦2,000 to ₦2,200 by running `UPDATE orders SET price_kobo = 220000 WHERE dish = 'suya'`. Predict how many rows that changes, then run it. Then answer: is changing the price on last year's orders actually what Mama Put wanted?

<details><summary>What you should see</summary>

2,000 rows: one in five orders is suya. And no, it isn't what she wanted. An order from last March was paid at ₦2,000, and now it says ₦2,200. In the split design `UPDATE dishes` changes 1 row, but it has the same problem, since old orders read today's price through the join. Fixing that is in Normalisation 2.

</details>

**Done when** you've run the update, seen 2,000, and written down why old orders shouldn't change.

## Check your understanding
<!-- bite: 404c90c2-92ca-438c-93db-9c235cfcb400 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3c71a9e2" -->
   A wide `bookings` table stores the hotel's name and phone number on every booking. The hotel changes its phone number and the update changes only bookings from this month. What is this?

   - [x] an update anomaly
   - [ ] an insert anomaly
   - [ ] a delete anomaly
   - [ ] a foreign key violation

   <details><summary>Answer</summary>

   An update anomaly. The phone number is one fact copied into many rows, and the update missed some copies, so older bookings now give a different answer.

   </details>

2. <!-- q: exact id="9a0e5d14" answer="1" -->
   A `customers` table has one row per customer, keyed by phone. A customer with 12 orders changes their address. How many rows does `UPDATE customers SET address = ... WHERE phone = ...` change?

   <details><summary>Answer</summary>

   1. The address is stored once, in the customer's own row, however many orders they have.

   </details>

3. <!-- q: mcq id="f2b84c07" -->
   A school keeps one table of enrolments: student, student's date of birth, course, course teacher. A new course is planned, but no students have enrolled yet. What goes wrong?

   - [ ] nothing: insert the course with a NULL student
   - [x] there's nowhere to record the course and its teacher until someone enrols
   - [ ] the course's teacher is copied into every row
   - [ ] deleting a student deletes the course

   <details><summary>Answer</summary>

   An insert anomaly: the course only exists as part of an enrolment row, so it can't be recorded without inventing a student. A separate `courses` table fixes it.

   </details>

4. <!-- q: exact id="6e1d3b88" answer="500" -->
   A wide table has 1,500 orders from 500 customers, 3 orders each, with the customer's address on every row. In a split design, how many address values are stored instead of 1,500?

   <details><summary>Answer</summary>

   500: one per customer, in the `customers` table.

   </details>

5. <!-- q: open id="b40c6f2a" -->
   A team's wide `orders` table holds the customer's name and address on every order. A privacy rule says orders older than two years must be deleted, but customer accounts must be kept. Explain what will happen when they run the deletion, and what change to the tables fixes it.

   <details><summary>Answer</summary>

   It's a delete anomaly. Customers whose orders are all older than two years lose their only rows, so their names and addresses are deleted too and their accounts are gone. The fix is a separate `customers` table with one row per customer, and orders pointing at it with a foreign key. Then deleting old orders leaves every customer in place.

   </details>

## Before moving on
<!-- bite: f87617e9-9068-44ee-ba59-fc84e9694b30 -->

Splitting the wide table gave each fact one home and stopped the three anomalies. But Step 7 found a crack: moving the price into `dishes` made last year's orders read this year's price. Normalisation isn't "move everything into its own table". It's "store each fact where it depends". In [[backend/06-data-modelling/02-normalisation-2/index|Normalisation 2]] we make "depends" precise, use it to check a table for problems with one query, and work through the first three normal forms. That includes the price, which turns out to be two facts, not one.

## Related
<!-- bite: fa18ee10-d8ae-4ceb-aacd-008c578cd678 -->

- [[databases/06-the-relational-model-1|The relational model]]: tables as relations, keys and integrity, the theory under this lesson.
- [[databases/database-design-reference|Database design reference]]: entities, keys, relationships and normalisation, in depth.
- [[backend/05-database-internals/05-query-plans-1/index|Query Plans 1]]: what a join costs, read from a plan.

## About this lesson
<!-- bite: d173c3a3-f31f-4939-b33b-8a0dff94039e -->

- **Level:** intermediate. Part 1 of 2 on normalisation, the first lesson of backend section 06.
- **Checked:** the lab loads both designs into a throwaway PostgreSQL 18.6 and asserts: Ada's 5 orders are 211 to 215 with one address; `moveCustomerOnLatestOrder` changes 1 row and leaves 2 addresses, and `moveCustomer` changes 5 and leaves 1; inserting abacha fails with `23502` on `phone`; deleting before 2026 removes 8,759 orders and leaves 249 customers in the wide table and all 2,000 in `customers`; the split design changes 1 row and accepts abacha; the wide table is 156 pages and the split tables 86, 24 and 1; the join returns order 211 as `Customer 42, egusi, 600000`. `scripts/diagrams/backend_model.py` holds the same numbers and checks they agree. The address in the pictures is shortened to fit; the lab's ends ", Lagos". Step 7 is the learner's own and isn't in the lab.
