---
id: 4e65787d-2357-4b74-88d2-9760c00d5a73
---

# Normalisation 2: Splitting Tables by What Depends on What

**A column depends on another when knowing one tells you the other, and the normal forms use that to say which table each column belongs in.**

## What "depends on" means
<!-- bite: 0f0c1387-9faa-47e2-be19-506c0d789a5f -->

In [[backend/06-data-modelling/01-normalisation-1/index|Normalisation 1]] we split one wide table into customers, dishes and orders, and the three anomalies went away. But how did we know where to cut? And Step 7 found a cut that went too far: moving the price into `dishes` made last December's orders read this January's price.

The question to ask of every column is: **what decides its value?** An order's area decides its delivery fee: every Yaba delivery costs the same. So the fee depends on the area, and it belongs in a table about areas, stored once. This lesson turns that question into one SQL query you can run on any table. Then it works through the first three normal forms, and finds that "the price of jollof" is really two different facts.

## Before you start
<!-- bite: 86ee1780-4b22-4656-b2b9-0e961c86377d -->

You should have finished [[backend/06-data-modelling/01-normalisation-1/index|Normalisation 1]]: `store/model/` has a PostgreSQL connection and `facts.ts`.

After this lesson you will be able to:

1. Say what a functional dependency is, and test one against real data with SQL.
2. Fix a table that breaks first normal form (a list in one column).
3. Fix a table that breaks second or third normal form, by moving a column to where it depends.
4. Tell a copied fact from a different fact that happens to look the same, such as the menu price and the price paid.

## Where we stopped
<!-- bite: 8e664989-a187-42e9-93b7-7a35a1aa1dec -->

`store/model/` has the split design from Normalisation 1: customers, dishes and orders, each order holding one dish. Real orders hold several dishes, and real deliveries have fees. Today we add both, three times over: first written badly, then checked, then fixed.

## Think of it like this
<!-- bite: b78a1be3-26e0-4009-af55-4e3c60c1118c -->

Ask "if I know this, do I know that?". If you know a child's class, do you know their class teacher? Yes: everyone in Primary 4B has Mrs Okafor. So "teacher" depends on "class", and the school should write "4B: Mrs Okafor" once, in the list of classes. It shouldn't write it on every child's report card.

If you know a child's class, do you know their best friend? No. That belongs to the child, not to the class.

**Where the picture stops working.** In the school, a teacher can change halfway through the year. Then last term's report cards should still say who taught that term. Sometimes a value looks like a copy of something but is really a record of what was true then. Step 6 is that case.

## Terms used in normal forms
<!-- bite: b1001113-4e2a-460e-8009-4a6a2d1feaa7 -->

1. **Functional dependency**: This is "A decides B": every row with the same A has the same B. The area decides the delivery fee. People write it `area → fee`.
2. **Key**: This is the column, or set of columns, that picks out one row. Every other column in the row should depend on it.
3. **Composite key**: This is a key made of more than one column, such as `(order_id, dish)` in a table of order lines.
4. **First normal form (1NF)**: This is the rule that each cell holds one value, never a list.
5. **Second normal form (2NF)**: This is the rule that every non-key column depends on the whole key, not just part of it.
6. **Third normal form (3NF)**: This is the rule that a non-key column doesn't depend on another non-key column. It depends on the key and nothing else.

## Step 1: a list in a column
<!-- bite: 5b90d79c-7662-46c7-ac56-ad7792c8b539 -->

The first version of multi-dish orders writes them out as text. Create `flat.sql`:

```sql
CREATE TABLE orders (
  id    bigint PRIMARY KEY,
  items text NOT NULL            -- what was ordered, written out: 'fried rice x2, suya x1'
);
INSERT INTO orders
SELECT i, (ARRAY['jollof', 'fried rice', 'rice and beans', 'egusi'])[1 + i % 4] || ' x' || (1 + i % 3)
          || CASE WHEN i % 2 = 0 THEN ', suya x1' ELSE '' END
FROM generate_series(1, 1000) AS i;
```

## Step 1: counting fried rice
<!-- bite: a50a09f0-7790-479c-bb96-882905f986ea -->

Order 2 reads `rice and beans x3, suya x1`. The kitchen asks a simple question: how many orders had fried rice? Predict, then run `SELECT count(*) FROM orders WHERE items LIKE '%rice%';`.

<details><summary>What you should see</summary>

500. The real answer is 250: `LIKE '%rice%'` also matches every `rice and beans`. `LIKE '%fried rice%'` gives 250, but "how many plates of fried rice?" can't be answered at all without cutting the text apart. And nothing stops someone typing `Fried Rice x2` or `fried rice x two`.

</details>

![Orders with fried rice, counted two ways from 1,000 orders: 500 with LIKE '%rice%', 250 really](../../images/bm-like-rice.svg)

**Done when** you've seen 500 and 250 and can say which orders the extra 250 are.

## Step 2: one row per dish
<!-- bite: 3a866996-ff47-4ac0-bf5a-04a2b7c43816 -->

**First normal form** says each cell holds one value. A list belongs in its own table, one row per item. This query cuts the text apart once, as a migration:

```sql
CREATE TABLE order_items AS
SELECT id AS order_id, split_part(item, ' x', 1) AS dish, split_part(item, ' x', 2)::int AS plates
FROM orders, regexp_split_to_table(items, ', ') AS item;
```

## Step 2: what the split gives
<!-- bite: ca0cf43f-5d97-4839-bdbe-f501bf6ff2d2 -->

`regexp_split_to_table` turns `'rice and beans x3, suya x1'` into two rows, and `split_part` cuts each at ` x`:

![From a list in one column to one row per dish: order 2's text becomes two rows of order_items](../../images/bm-one-row-per-dish.svg)

Now `order_items` has 1,500 rows: every order's main dish, plus suya on the 500 even orders. `SELECT count(DISTINCT order_id) FROM order_items WHERE dish = 'fried rice'` gives 250, and `SELECT sum(plates) ... WHERE dish = 'fried rice'` gives 500 plates. The question became an ordinary query.

**Done when** `order_items` has 1,500 rows and both fried rice queries give 250 and 500.

## Step 3: a query that tests "A decides B"
<!-- bite: b7beef8b-aaf8-49ab-9c1a-3463cff061e3 -->

The next two normal forms are about dependencies. You don't have to guess them: the data can tell you where one is broken. In `store/model/`, create `depends.ts`:

```ts
import pg from "pg";

type Db = pg.Pool | pg.PoolClient;

// "Does `to` depend on `from` alone?" If it does, every value of `from` has exactly one value of `to`.
// This returns the values of `from` that break that rule, with every different `to` they have.
// An empty list means the data agrees (today) that `from` decides `to`.
export async function breaks(db: Db, table: string, from: string, to: string) {
  const t = pg.escapeIdentifier(table), f = pg.escapeIdentifier(from), v = pg.escapeIdentifier(to);
  const { rows } = await db.query(
    `SELECT ${f} AS key, array_agg(DISTINCT ${v} ORDER BY ${v}) AS seen
     FROM ${t} GROUP BY ${f} HAVING count(DISTINCT ${v}) > 1 ORDER BY ${f}`);
  return rows as { key: unknown; seen: unknown[] }[];
}
```

## Step 3: what each piece does
<!-- bite: 9a8a3273-06cb-4576-bc05-80f7ae2b38df -->

1. **`GROUP BY from`** puts all the rows with the same `from` together, such as all the Yaba orders.
2. **`count(DISTINCT to) > 1`** keeps only the groups that disagree: Yaba orders with more than one fee.
3. **`array_agg(DISTINCT to)`** lists the different values each disagreeing group has, so you can see what went wrong.
4. **`pg.escapeIdentifier`** quotes the table and column names. They can't be `$1` parameters, which only stand for values, so this stops a name being read as SQL.

The data can only prove a dependency is broken, never that it holds. An empty list means "nothing disagrees today", which is your cue to ask whether it must always be so.

## Step 4: the price, and second normal form
<!-- bite: d85d167e-3d5f-4446-9d2d-c7be08a44206 -->

`order_items` has a composite key, `(order_id, dish)`. **Second normal form** says every other column must depend on the whole key, not part of it. `plates` passes: it takes both the order and the dish to know how many plates. A column such as "which stove cooks this dish" fails: the dish alone decides it, so it belongs in `dishes`.

## Step 4: a shop with a price rise
<!-- bite: d218cdac-e85f-47fd-a620-c6c4ef8cd526 -->

What about the price? Normalisation 1 said the price depends on the dish alone, and moved it to `dishes`. Create `shop.sql`, with a twist that happens to every restaurant: jollof went up from ₦2,500 to ₦3,000 on 1 January 2026.

```sql
CREATE TABLE dishes (
  dish       text PRIMARY KEY,
  price_kobo int  NOT NULL       -- what the dish costs today
);
CREATE TABLE orders (
  id         bigint PRIMARY KEY,
  created_at timestamptz NOT NULL
);
CREATE TABLE order_items (
  order_id   bigint REFERENCES orders,
  dish       text   REFERENCES dishes,
  plates     int    NOT NULL,
  price_kobo int    NOT NULL,    -- what this order paid for one plate
  PRIMARY KEY (order_id, dish)
);
-- Jollof went up from ₦2,500 to ₦3,000 on 1 January 2026.
INSERT INTO dishes VALUES ('jollof', 300000), ('fried rice', 270000), ('rice and beans', 150000), ('egusi', 300000);
INSERT INTO orders
SELECT i, timestamptz '2025-12-01 00:00Z' + i * interval '1 hour' FROM generate_series(1, 1000) AS i;
INSERT INTO order_items
SELECT o.id, d.dish, 1 + o.id % 3,
       CASE WHEN d.dish = 'jollof' AND o.created_at < '2026-01-01 00:00Z' THEN 250000 ELSE d.price_kobo END
FROM orders o
JOIN (SELECT dish, price_kobo, row_number() OVER (ORDER BY dish) - 1 AS n FROM dishes) d ON d.n = o.id % 4;
```

## Step 5: December's takings, two ways
<!-- bite: 5321e5c7-5aef-4fbf-9489-e9309faccbd0 -->

There are 743 orders in December 2025. Work out December's takings from `dishes.price_kobo`, the way Normalisation 1's design must:

```sql
SELECT sum(i.plates * d.price_kobo) FROM order_items i
JOIN orders o ON o.id = i.order_id JOIN dishes d USING (dish)
WHERE o.created_at < '2026-01-01 00:00Z';
```

Then work it out from `i.price_kobo`, the price each order paid. Predict first: same or different?

<details><summary>What you should see</summary>

From the menu, 379,140,000 kobo (₦3,791,400). From the price paid, 360,540,000 (₦3,605,400). The difference is ₦186,000: December's 372 plates of jollof, each priced ₦500 too dear because the menu has moved on.

</details>

## Step 5: the gap, drawn
<!-- bite: 81730a74-f0f9-4891-b87e-5a99a6aeefa0 -->

![December 2025's takings, worked out two ways: ₦3,605,400 from the price paid, ₦3,791,400 from today's menu](../../images/bm-price-paid.svg)

**Done when** you have both totals and can explain the ₦186,000 in one sentence.

## Two facts that look like one
<!-- bite: 41f446c6-e20a-4462-a20b-2f897c48e3c0 -->

Run `breaks(pool, "order_items", "dish", "price_kobo")`. It returns `[{ key: "jollof", seen: [250000, 300000] }]`: jollof has two prices in `order_items`. Is that a broken dependency?

No, and this is the most useful idea in the lesson. There are two facts here:

1. **What jollof costs today.** The dish decides it, so it lives once in `dishes`. `breaks(pool, "dishes", "dish", "price_kobo")` is empty.
2. **What this order paid for jollof.** It takes the order *and* the dish to know it, so it depends on the whole key of `order_items`, and second normal form is happy to have it there.

They hold the same number until the menu changes, which is why they look like a copy. The test is the question from the top of the lesson: what decides this value? A receipt, an invoice, a shipping address on a sent parcel: each records what was true at that moment, and belongs with the thing that happened.

## Step 6: the fee, and third normal form
<!-- bite: f7836d25-cfcd-4afa-bc2f-25a12a0d1853 -->

**Third normal form** says no column depends on another non-key column. Create `fees.sql`: orders with a delivery area and a fee.

```sql
CREATE TABLE orders (
  id        bigint PRIMARY KEY,
  phone     text NOT NULL,
  area      text NOT NULL,
  fee_kobo  int  NOT NULL        -- the delivery fee: it depends on the area, not on the order
);
INSERT INTO orders
SELECT i, '080' || lpad((i % 200)::text, 8, '0'), a.area, a.fee_kobo
FROM generate_series(1, 1000) AS i
JOIN (VALUES (0, 'Yaba', 100000), (1, 'Ikeja', 150000), (2, 'Lekki', 250000), (3, 'Surulere', 120000))
     AS a (n, area, fee_kobo) ON a.n = i % 4;
```

## Step 6: what decides the fee
<!-- bite: d5f724cf-31de-4112-b601-9c4188a34c7e -->

The order decides its area, and the area decides the fee. So the fee depends on the key only through `area`:

![What decides what: the order decides its area, and the area decides the fee, so the fee belongs with the area](../../images/bm-dependencies.svg)

## Step 6: catching it with breaks
<!-- bite: b8243342-d24d-4151-93d5-832ae0103de2 -->

`breaks(pool, "orders", "area", "fee_kobo")` is empty: every Yaba order says ₦1,000 today. Now Yaba's fee rises, and the update is written for new orders only: `UPDATE orders SET fee_kobo = 130000 WHERE area = 'Yaba' AND id > 900` (25 rows). Run `breaks` again.

<details><summary>What you should see</summary>

`[{ key: "Yaba", seen: [100000, 130000] }]`. Of the 250 Yaba orders, 225 say ₦1,000 and 25 say ₦1,300. The orders page and the delivery report now disagree about what Yaba costs.

</details>

![After a careless update, the 250 Yaba orders disagree about the Yaba fee: 225 say ₦1,000, 25 say ₦1,300](../../images/bm-yaba-fees.svg)

**Done when** `breaks` has found Yaba and you can name the update that caused it.

## Step 7: an areas table
<!-- bite: 2a46fe7d-bcc9-4804-b073-c5c0d94e13b5 -->

The fix is the same move as Normalisation 1: give the fact its own home.

```sql
CREATE TABLE areas AS SELECT DISTINCT area, fee_kobo FROM orders;   -- on a fresh fees.sql
ALTER TABLE areas ADD PRIMARY KEY (area);
ALTER TABLE orders DROP COLUMN fee_kobo, ADD FOREIGN KEY (area) REFERENCES areas;
```

`areas` has 4 rows, and Yaba's fee change is `UPDATE areas SET fee_kobo = 130000 WHERE area = 'Yaba'`: 1 row, nothing left to disagree with.

But ask the Step 5 question first. If a customer was charged ₦1,000 last week, should their receipt now say ₦1,300? If not, the fee charged is a second fact, like the price paid, and a `fee_paid_kobo` on each order is right. The table of areas holds today's fee; the order holds what was charged.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py normalisation-2/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

## The three rules together
<!-- bite: 6800a44e-f1b0-48f7-8892-adbd24581df9 -->

![The first three normal forms, each one a rule on top of the last: one value a cell, every column needs the whole key, nothing depends on another non-key column](../../images/bm-normal-forms.svg)

A short way to remember them: every column depends on **the key** (1NF), **the whole key** (2NF), and **nothing but the key** (3NF). There are stricter forms beyond these (Boyce-Codd, fourth, fifth), and the [[databases/database-design-reference|database design reference]] covers them. In practice, tables in third normal form rarely break the stricter ones, and most schemas stop here.

## Step 8: your turn
<!-- bite: 1ef74acc-b9d9-4010-8bc8-a525ea7812d1 -->

On your own, without the lab: a `deliveries` table has the columns `(order_id, rider_id, rider_name, rider_phone, delivered_at)`, keyed by `order_id`. Write down every functional dependency you can see. Say which normal form it breaks and how you'd split it. Then load 20 made-up rows, where one rider has two different phone numbers, and confirm `breaks` finds it.

<details><summary>What you should see</summary>

`order_id → rider_id, delivered_at`, and `rider_id → rider_name, rider_phone`. Name and phone depend on the key only through `rider_id`, so it breaks third normal form. Split into `riders (rider_id, name, phone)` and `deliveries (order_id, rider_id, delivered_at)`. `breaks(pool, "deliveries", "rider_id", "rider_phone")` returns that rider with both numbers.

</details>

**Done when** you've written the split and `breaks` has found your planted mistake.

## Check your understanding
<!-- bite: cd1d5c52-a4eb-4c3c-8f9e-297414b6557e -->

Try each one before you open the answer.

1. <!-- q: mcq id="2b9e60d4" -->
   A `students` table has a column `subjects` holding `'maths, physics, chemistry'`. Which normal form does it break?

   - [x] first
   - [ ] second
   - [ ] third
   - [ ] none: text is one value

   <details><summary>Answer</summary>

   First normal form: the cell holds a list. Asking "who takes physics?" needs `LIKE`, which can match the wrong thing, and nothing checks the spelling. A `student_subjects` table with one row per subject fixes it.

   </details>

2. <!-- q: mcq id="c58a1f37" -->
   `enrolments` is keyed by `(student_id, course_id)` and has the columns `grade` and `course_title`. Which column breaks second normal form?

   - [ ] `grade`
   - [x] `course_title`
   - [ ] both
   - [ ] neither

   <details><summary>Answer</summary>

   `course_title`. It depends on `course_id` alone, part of the key, so it belongs in `courses`. `grade` needs both the student and the course, the whole key, so it stays.

   </details>

3. <!-- q: exact id="74d02e9b" answer="2" -->
   This table shows orders, each with an area and a delivery fee:

   | id | area | fee_kobo |
   |---|---|---|
   | 1 | Yaba | 100000 |
   | 2 | Ikeja | 150000 |
   | 3 | Yaba | 100000 |
   | 4 | Lekki | 250000 |
   | 5 | Ikeja | 160000 |
   | 6 | Lekki | 250000 |
   | 7 | Yaba | 120000 |

   How many rows does `breaks(db, "orders", "area", "fee_kobo")` return?

   <details><summary>Answer</summary>

   2: Ikeja (150000 and 160000) and Yaba (100000 and 120000). Lekki has one fee, so it isn't returned.

   </details>

4. <!-- q: mcq id="e1f63a05" -->
   An `invoice_lines` table stores `unit_price` copied from `products` when the invoice is made. A reviewer says this breaks second normal form and should be removed. What's the best reply?

   - [ ] agree: the product decides the price, so read it from `products`
   - [x] disagree: it's the price charged on this invoice, which depends on the whole line, and must not change when the product's price does
   - [ ] agree, but keep it as a cache for speed
   - [ ] disagree: second normal form only applies to keys

   <details><summary>Answer</summary>

   The price charged is a different fact from today's product price. It depends on the invoice line, the whole key, so it's allowed. Removing it would make old invoices change total whenever a price changes.

   </details>

5. <!-- q: open id="0d8c4b71" -->
   A table of `bookings (id, guest_phone, guest_name, room_number, room_type, nightly_rate)` is keyed by `id`. A room's type decides its nightly rate. Name each dependency, say which normal form it breaks, and propose the split. Say whether anything should stay on the booking even though it looks like a copy.

   <details><summary>Answer</summary>

   `id → guest_phone, room_number`; `guest_phone → guest_name`; `room_number → room_type`; `room_type → nightly_rate`. Name, room type and rate depend on the key only through another column, which breaks third normal form. Split into `guests (phone, name)`, `rooms (room_number, room_type)`, `room_types (room_type, nightly_rate)` and `bookings (id, guest_phone, room_number)`. The rate charged should stay on the booking, as `rate_charged`: it's what this guest agreed to pay, and it mustn't change when the room type's rate goes up next season.

   </details>

## Before moving on
<!-- bite: c9f5929d-c9eb-4828-a959-16ce122b6c14 -->

The normalised design stores each fact once, and the database can check it with foreign keys and `breaks`. But every page now pays for joins: the kitchen screen joins orders to items to dishes, and Mama Put's "orders this customer has placed" badge counts rows every time someone opens their profile. In [[backend/06-data-modelling/03-denormalisation-1/index|Denormalisation 1]] we measure that cost. Then we copy one fact back on purpose, and make the database keep the copy right.

## Related
<!-- bite: dbcad787-9724-4159-a3a7-114a2a5d3023 -->

- [[databases/database-design-reference|Database design reference]]: the normal forms, BCNF and beyond, with worked examples.
- [[databases/06-the-relational-model-1|The relational model]]: keys and integrity, where dependencies come from.
- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]]: making splits like Step 7 safely on a table that's in use.

## About this lesson
<!-- bite: d7037c56-eee7-457e-bd5b-494be0836b96 -->

- **Level:** intermediate. Part 2 of 2 on normalisation, backend section 06.
- **Checked:** the lab runs every step on a throwaway PostgreSQL 18.6 and asserts: order 2 is `rice and beans x3, suya x1`; `LIKE '%rice%'` counts 500 and `LIKE '%fried rice%'` 250; the split makes 1,500 `order_items` with 250 fried rice orders and 500 plates; `breaks` on area and fee is empty, then after the 25-row update returns Yaba with 100000 and 130000; `areas` has 4 rows and the fee change is 1 row; December has 743 orders and takes 360,540,000 kobo as paid and 379,140,000 at today's menu, a gap of 372 jollof plates × 50,000 kobo; `breaks` finds jollof's two prices in `order_items` and none in `dishes`. `scripts/diagrams/backend_model.py` recomputes the counts and checks the gap. Step 8 is the learner's own and isn't in the lab.
