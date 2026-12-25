---
id: ba89d8a1-4393-4417-8167-bce9ae3557ea
---

# Modelling the Data

**Modelling data in PostgreSQL is declaring, for each table, which columns exist, what type each one holds, and which rules the server itself will refuse to break.**

## Before you start
<!-- bite: 253e9cc3-f1c5-4aaf-ae79-6e6d963a304e -->

You need:

- the running container and connection from [[databases/engines/postgresql/01-installing-postgresql-and-connecting|01 — Installing PostgreSQL and Connecting]];
- the theory counterpart: [[databases/06-the-relational-model-1|06 — The Relational Model 1: Codd's Idea and Tables as Relations]] explains why data sits in tables with keys instead of copied around. This lesson teaches PostgreSQL's own types and constraints, and links back instead of repeating the theory.

**After this lesson you will be able to:**
1. create the four Mama Put tables with PostgreSQL types, identity keys and `CHECK` rules;
2. store tags as a `text[]` array and nutrition facts as `jsonb`, and query both;
3. predict the exact constraint errors for a bad price, a delivery order with no address, and an order pointing at a dish that does not exist;
4. read a table's own description with `\d` and confirm what was actually created.

**How to study it:** type the schema yourself, run each query before reading its answer, and predict the row count first.

## What modelling data in PostgreSQL is
<!-- bite: 8d7dc971-233d-4cde-91c8-27202831cd64 -->

PostgreSQL lets you type a column as an array or as structured JSON, so which parts of Mama Put's menu belong in ordinary columns, which in an array, and which in `jsonb`? The declaration is the schema, and PostgreSQL enforces much of it on every write: a `CHECK` refuses a negative price, a foreign key refuses an order for a missing dish, and a `NOT NULL` refuses a nameless customer. Your application code still validates for friendly messages; the schema is the guard that holds when a bug, a script or a tired human bypasses the app.

This is the Mama Put data layer taking its first real shape: `customers`, `dishes`, `orders` and `payments`, the same four tables every engine subject in this vault builds.

## Think of it like this
<!-- bite: b7937489-a2ba-49ba-8ef8-9d60fcebf818 -->

Think of the schema as the printed form at Mama Put's counter. The form has boxes: name (required, short), price (required, positive), portions left (never below zero). The cashier does not argue about a price of minus five naira; the form simply has no box where that fits.

**Where the picture stops working.** A paper form is checked once, by a person. PostgreSQL checks every write, from every program, at the moment it lands, including your own experiments at midnight. That is why the refusals in this lesson arrive with the server's own words.

## Where we stopped
<!-- bite: 2ac4e304-cae7-4b85-b13e-387a159e1878 -->

[[databases/engines/postgresql/01-installing-postgresql-and-connecting|Lesson 01]] ended with an empty `mama_put` database and a proven connection. Nothing is stored yet: `\dt` shows no tables. This lesson creates all four tables and seeds them with five customers, six dishes, eight orders and seven payments, the dataset every later lesson in this subject uses until it deliberately grows a bigger copy for index work.

## Terms used in this lesson
<!-- bite: d778f614-3f17-46d9-86f8-d7680e623f23 -->

1. **Schema**: This is the declared structure of a database: its tables, columns, types and constraints. In PostgreSQL the word also names a namespace inside a database, and the default one is called `public`. This lesson means the structure.
2. **Type**: This is what kind of value a column holds, such as `integer` for whole numbers, `text` for strings, `boolean` for true or false, and `timestamptz` for a moment in time with its offset.
3. **Identity column**: This is a column PostgreSQL fills itself with the next number in a sequence. `GENERATED ALWAYS AS IDENTITY` makes the server own the numbering, so two app copies can never mint the same id.
4. **Constraint**: This is a rule declared on a table that the server enforces on every write. `CHECK (price_naira > 0)` is one; a foreign key is another.
5. **Array**: This is a column type holding a list of values of one type, written `text[]` here. The tags on a dish are an array: `{rice,party}`.
6. **JSONB**: This is PostgreSQL's binary JSON type. It stores a structured document such as `{"kcal":640,"protein_g":18}`, parses it once on the way in, and lets you ask questions inside it. JSON stands for JavaScript Object Notation.

## 1. The four tables
<!-- bite: 0629196c-b95e-45b2-bc02-2b25e3924d54 -->

Create the tables in dependency order: customers and dishes first, because orders point at both, and payments last, because a payment points at an order.

```sql
CREATE TABLE customers (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name        text NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
  phone       text NOT NULL UNIQUE,
  city        text,
  preferences jsonb NOT NULL DEFAULT '{}'::jsonb,
  created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE dishes (
  id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name          text NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
  price_naira   integer NOT NULL CHECK (price_naira > 0),
  available     boolean NOT NULL DEFAULT true,
  portions_left integer NOT NULL DEFAULT 0 CHECK (portions_left >= 0),
  tags          text[] NOT NULL DEFAULT '{}',
  nutrition     jsonb NOT NULL DEFAULT '{}'::jsonb,
  created_at    timestamptz NOT NULL DEFAULT now()
);
```

Three choices deserve a slow look. Money is `integer` naira here, whole units only, never a floating type that stores decimals slightly inaccurately. The `UNIQUE` on `phone` says one customer, one phone number row. And `timestamptz` stores the actual moment, offset included, so `created_at` survives being read in another timezone; [[databases/engines/postgresql/03-querying|lesson 03]] uses that.

## 2. Orders and payments, with rules between tables
<!-- bite: a6969b79-a5c0-46ad-8b40-c79a41a3d40f -->

```sql
CREATE TABLE orders (
  id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  customer_id     bigint NOT NULL REFERENCES customers (id),
  dish_id         bigint NOT NULL REFERENCES dishes (id),
  quantity        integer NOT NULL CHECK (quantity BETWEEN 1 AND 20),
  total_naira     integer NOT NULL CHECK (total_naira > 0),
  status          text NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending', 'ready', 'collected', 'cancelled')),
  fulfilment      text NOT NULL DEFAULT 'pickup'
                  CHECK (fulfilment IN ('pickup', 'delivery')),
  delivery_address text,
  created_at      timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT delivery_needs_address
    CHECK (fulfilment = 'pickup' OR delivery_address IS NOT NULL)
);

CREATE TABLE payments (
  id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id     bigint NOT NULL UNIQUE REFERENCES orders (id),
  amount_naira integer NOT NULL CHECK (amount_naira > 0),
  status       text NOT NULL DEFAULT 'pending'
               CHECK (status IN ('pending', 'paid', 'failed', 'refunded')),
  provider_ref text NOT NULL UNIQUE,
  created_at   timestamptz NOT NULL DEFAULT now()
);
```

`REFERENCES` makes a foreign key: an order's `dish_id` must name a dish that exists, and a dish with orders cannot be deleted from under them. The named constraint `delivery_needs_address` is the counter-form rule from the picture: delivery orders must carry an address. `UNIQUE` on `payments.order_id` says one payment row per order in this teaching schema; real payment providers have attempts and retries, which [[databases/engines/postgresql/10-from-a-backend|lesson 10]] returns to when the backend arrives.

Seed the data now, with the same rows used all subject. Customers Ada Okafor (Lagos), Tunde Bakare (Ibadan), Chioma Eze (Lagos), Musa Bello (Kano) and Ngozi Obi (Enugu); dishes Jollof rice at 1500, Beans and plantain at 1200, Pounded yam and egusi at 2500 but unavailable with zero portions, Suya platter at 2000, Fried rice at 1800 and Moi moi at 900; eight orders across 2026-12-10, one of them cancelled; seven payments. The full seed script is the one the diagram script for this subject mirrors, and [[databases/engines/postgresql/03-querying|lesson 03]] queries it directly. Each dish also carries `tags` and `nutrition`, for example Jollof rice with tags `{rice,party}` and nutrition `{"kcal":640,"protein_g":18}`.

## 3. Asking inside an array and inside JSONB
<!-- bite: 0f3769cf-af90-4cc2-9efb-865bf490c63a -->

PostgreSQL answers questions inside both types without leaving SQL. Predict each count before running:

```sql
SELECT name FROM dishes WHERE tags @> ARRAY['rice'];
SELECT name FROM dishes WHERE tags && ARRAY['vegan','rice'];
SELECT name FROM dishes WHERE nutrition @> '{"kcal":640}'::jsonb;
SELECT name, nutrition->>'protein_g' AS protein_g
FROM dishes
WHERE (nutrition->>'kcal')::integer > 600;
SELECT name FROM customers WHERE preferences @> '{"spice":"hot"}'::jsonb;
```

The operators differ and the difference matters. `@>` means "contains": tags containing rice, or a document containing that exact key and value. `&&` means "overlaps": sharing at least one element. The arrow `->>` extracts a JSON value as text, which you cast with `::integer` before comparing numbers; comparing the text directly would sort `780` and `610` as strings, not as quantities.

## Worked example 1: which dishes carry the rice tag?
<!-- bite: 09d55988-3d52-455a-85dc-1a6fa1fac19a -->

**Formula.** Array containment keeps a row when the stored array contains every element of the asked array: keep rows where $\text{tags} @> \text{ARRAY['rice']}$.

**Knowns:** six dishes. Their tags are Jollof rice `{rice,party}`, Beans and plantain `{vegan,protein}`, Pounded yam and egusi `{swallow}`, Suya platter `{grill,spicy}`, Fried rice `{rice}`, Moi moi `{vegan,steam}`.

**Want:** the names kept by the containment filter $= ?$

## Worked example 1 continued: which dishes carry the rice tag?
<!-- bite: a0285632-23c9-416b-b1d3-6f6072033494 -->

**Put in the values:** scan the six tag sets one at a time.

- Jollof rice: contains rice, so kept.
- Beans and plantain: no rice, so removed.
- Pounded yam and egusi: no rice, so removed.
- Suya platter: no rice, so removed.
- Fried rice: contains rice, so kept.
- Moi moi: no rice, so removed.

Kept: $2$ of $6$. The scratch run answered `Jollof rice` and `Fried rice`, and the overlap query with `&& ARRAY['vegan','rice']` kept 4 dishes, because overlap needs only one shared element instead of containment of the asked set.

![Dishes whose tags contain rice: Jollof rice and Fried rice, two of the six on the menu.](images/pg-02-rice-dishes.svg)

## Worked example 2: calories above 600, from inside JSONB
<!-- bite: 3cbce000-6248-4d3d-bcb0-6d7a525ef881 -->

**Formula.** Extract, cast, compare: keep rows where $(\text{nutrition} \rightarrow 'kcal')$ cast to integer exceeds $600$, then read the same way for protein.

**Knowns:** the six nutrition documents carry kcal values 640, 520, 780, 610, 590 and 340, with protein values 18, 16, 22, 31, 14 and 11 in menu order.

**Want:** names and protein for kcal over $600$ $= ?$

## Worked example 2 continued: calories above 600, from inside JSONB
<!-- bite: 9f74199a-6715-4d2b-b03e-61aa10ccfe88 -->

**Put in the values:** test each kcal against 600.

- 640 exceeds 600, so Jollof rice stays.
- 520 does not, so Beans and plantain goes.
- 780 exceeds 600, so Pounded yam and egusi stays.
- 610 exceeds 600, so Suya platter stays.
- 590 does not, so Fried rice goes.
- 340 does not, so Moi moi goes.

Kept: $3$ rows, with protein 18, 22 and 31 respectively. The containment form agrees from the other direction: `nutrition @> '{"kcal":640}'` kept exactly 1 dish, Jollof rice, on scratch. And the customers' `preferences` document answering the hot-spice containment were Ada Okafor and Ngozi Obi, 2 of 5.

![Calories per dish in the nutrition documents: three dishes sit above 600 kilocalories.](images/pg-02-kcal-filter.svg)

## Worked example 3: the price check says no
<!-- bite: 6b6721ba-aae8-4a93-bb9b-c951c515359f -->

**Formula.** A `CHECK` refuses a row when its condition evaluates false: insert a price of $-5$ against the rule $\text{price\_naira} > 0$.

**Knowns:** the rule on `dishes.price_naira`. The attempted row is name `Bad`, price $-5$, portions $1$.

**Want:** the outcome $= ?$

## Worked example 3 continued: the price check says no
<!-- bite: 6e67a3e9-d714-4034-a1c2-dbc037affa09 -->

**Put in the values:**

- The attempted price is $-5$.
- The rule needs a value greater than $0$.
- $-5 > 0$ is false, so the row is refused before it exists.

The scratch server answered with the constraint's generated name:

```text
ERROR:  new row for relation "dishes" violates check constraint "dishes_price_naira_check"
```

Notice the failed insert still consumed identity value 7 on scratch. Identity sequences are not rolled back with failed writes; gaps in ids are normal and carry no meaning. The lesson's fresh database starts clean, so your first refused insert shows your own next number.

![The three type answers side by side: integer money, a text array for tags, and jsonb for nutrition.](images/pg-02-type-answers.svg)

## Worked example 4: two refusals between tables
<!-- bite: 825862e1-2c37-4975-8051-81a07c99eeff -->

**Formula.** A named table constraint refuses delivery without an address; a foreign key refuses an order whose dish does not exist.

**Knowns:** order attempts: first, customer 1, dish 1, quantity 1, total 1500, fulfilment `delivery`, address left empty. Second, customer 1, dish 999, quantity 1, total 1500.

**Want:** both outcomes $= ?$

## Worked example 4 continued: two refusals between tables
<!-- bite: 00227022-7002-4138-8398-1cf8fdcf812e -->

**Put in the values:** first attempt: fulfilment is `delivery`, so the left side of the rule $\text{fulfilment} = 'pickup'$ is false; the address is empty, so the right side is false; false or false refuses the row. The scratch answer named the constraint you declared: `delivery_needs_address`.

Second attempt: dish 999, and the dishes table holds ids 1 to 6 only, so the foreign key refuses it. The scratch answer:

```text
ERROR:  insert or update on table "orders" violates foreign key constraint "orders_dish_id_fkey"
DETAIL:  Key (dish_id)=(999) is not present in table "dishes".
```

Both attempts change nothing, which is the point: the schema held the line before any application code got a chance to be wrong.

![Three bad writes and three named refusals: the price check, the delivery rule, and the foreign key.](images/pg-02-refusals.svg)

## Common pitfalls
<!-- bite: ad9c6baf-7d61-45ac-8c75-c9161da2b945 -->

1. **Storing money as a floating type.** Decimals drift. Whole naira in an `integer` (or kobo in an integer, in the backend canon) keeps totals exact.
2. **Comparing JSON text as numbers.** `->>` hands you text. Cast with `::integer` before comparing, or `780` sorts below `610` as strings.
3. **Confusing contains with overlaps.** `@>` wants every asked element present; `&&` wants any one shared. They gave 2 and 4 rows on the same menu.
4. **Copying the customer's address onto every order row as the only copy.** The lesson schema snapshots the delivery address on the order because the rider needs the address as it was that day; the customer's own details still live once, in `customers`.
5. **Expecting rolled-back inserts to leave no id gaps.** Identity values are consumed even by refused writes. Gaps are normal.
6. **Declaring rules only in application code.** A script, a console session or another service bypasses the app. Constraints in the schema hold for every writer.

## Limits: where this modelling bends
<!-- bite: 1d6612cc-3316-40ba-a161-7655a1962770 -->

- **`jsonb` documents answer containment, not relational joins.** Deep, frequently joined facts belong in columns and tables; `jsonb` suits varying extras such as nutrition facts and preferences.
- **Arrays are one value, not a table.** There is no foreign key from an array element to a dish. Tags you must join against belong in their own table.
- **Status as checked text is a teaching schema.** It refuses invented statuses, but renaming a status later is a migration, which [[databases/engines/postgresql/10-from-a-backend|lesson 10]] teaches.
- **One payment row per order is simplified.** Real payment attempts repeat; the `UNIQUE` here exists to keep the teaching dataset countable.

## Check your understanding
<!-- bite: 2a04ab50-13b2-4245-8fd8-78401fcaeb37 -->

Try each one before you open the answer.

1. <!-- q: mcq id="00c574e3" -->
   Which query keeps dishes tagged with both rice and party?

   - [ ] `SELECT name FROM dishes WHERE tags @> ARRAY['rice'];`
   - [x] `SELECT name FROM dishes WHERE tags @> ARRAY['rice','party'];`
   - [ ] `SELECT name FROM dishes WHERE tags = 'rice';`
   - [ ] `SELECT name FROM dishes WHERE tags LIKE '%rice%';`

   <details><summary>Answer</summary>

   Containment with both elements. The first form keeps any dish with rice, party or not; equality and pattern matching treat the array as the wrong shape entirely.
   </details>

2. <!-- q: open id="f5aa0049" -->
   Why is `price_naira` an `integer` and never a decimal-looking float?

   <details><summary>Answer</summary>

   Model answer: money totals must be exact. Floating types store many decimals slightly inaccurately, so adding thousands of orders can drift by small amounts. Whole naira (or kobo) in an integer adds exactly.
   </details>

3. <!-- q: exact id="d2380222" answer="3" -->
   How many of the six seeded dishes have nutrition kcal strictly greater than 600?

   <details><summary>Answer</summary>

   3: Jollof rice (640), Pounded yam and egusi (780) and Suya platter (610), worked element by element in example 2.
   </details>

4. <!-- q: mcq id="f420f661" -->
   An order is inserted with fulfilment `delivery` and no address. What refuses it?

   - [ ] Nothing; fulfilment defaults to pickup
   - [x] The named constraint `delivery_needs_address`
   - [ ] The foreign key to dishes
   - [ ] The quantity check

   <details><summary>Answer</summary>

   The named table constraint. Delivery needs the right side of its OR to be true, and an empty address makes it false.
   </details>

5. <!-- q: gap id="eb85b42d" answers="text" -->
   The arrow operator that extracts a JSON value as text is written `->>`, and the extraction you must cast before a numeric comparison starts as that text. In `(nutrition->>'kcal')::integer`, the cast turns the ___ value numeric.

   <details><summary>Answer</summary>

   text. `->>` always returns text; the cast is what makes the comparison arithmetic instead of alphabetical.
   </details>

## Check your understanding: worked problems
<!-- bite: 53169db5-16dc-4b1a-a295-2a578e24996c -->

Fresh menus, same methods.

1. <!-- q: exact id="adc0634c" answer="1" -->
   A menu has dishes with tags `{rice}`, `{vegan}`, `{rice,party}`, `{grill}` and `{steam}`. How many does `tags @> ARRAY['rice','party']` keep?

   <details><summary>Answer</summary>

   1. Containment needs every asked element present, and only `{rice,party}` has both rice and party. The dish tagged only `{rice}` fails, which is the contains-versus-overlap distinction from worked example 1.
   </details>

2. <!-- q: open id="f895e9f0" -->
   Write the query that lists customers whose preferences document contains the exact pair spice hot.

   <details><summary>Answer</summary>

   Model answer: `SELECT name FROM customers WHERE preferences @> '{"spice":"hot"}'::jsonb;`. On the seeded data it keeps Ada Okafor and Ngozi Obi.
   </details>

3. <!-- q: exact id="722580fd" answer="0" -->
   You insert a dish with price 0. How many rows land in `dishes` from that statement?

   <details><summary>Answer</summary>

   0. The check `price_naira > 0` is false at 0, so the statement fails and inserts nothing, as example 3 showed at $-5$.
   </details>

4. <!-- q: open id="2042975e" -->
   A dish is tagged `{vegan,steam}`. A query asks `tags && ARRAY['rice','vegan']`. Does the dish match, and which operator family decided it?

   <details><summary>Answer</summary>

   Model answer: yes. Overlap `&&` needs one shared element, and `vegan` is shared, even though the dish has no rice.
   </details>

## Practice: build the four tables
<!-- bite: 6307dbed-862c-49be-bc3f-70d802a18357 -->

1. Create all four tables exactly as in sections 1 and 2, in a fresh `mama_put`.
2. Seed the five customers and six dishes with their tags and nutrition values.
3. Run the three refusal attempts from worked examples 3 and 4, predicting each error name first.
4. Run `\d orders` and find: the two foreign keys, the status check, and `delivery_needs_address`.

**Done when** `\d dishes` shows `tags` as `text[]` and `nutrition` as `jsonb`, the rice containment returns exactly Jollof rice and Fried rice, and all three bad writes are refused with the constraint names from the worked examples.

## Before moving on
<!-- bite: 9095ada8-e78e-4b36-8649-a5b4cc554a99 -->

You are ready for the next note when you can, without looking:

- explain integer money, identity keys and the four constraint kinds used here;
- write containment and overlap queries over arrays and `jsonb`;
- predict the three refusal messages before running them.

**Recap:** PostgreSQL types carry rules with them. Arrays answer contains and overlap, `jsonb` answers containment and key extraction with a cast, and constraints refuse bad writes in the server's own words, whatever program sent them.

**Previous:** [[databases/engines/postgresql/01-installing-postgresql-and-connecting|01 — Installing PostgreSQL and Connecting]].

**Next:** [[databases/engines/postgresql/03-querying|03 — Querying]]. The seeded tables get questions worth asking: evening takings, per-customer totals, and windows over the day.

## Related
<!-- bite: a3843df7-0e8b-4b85-995b-fc1c80c8a27b -->

- Theory counterpart: [[databases/06-the-relational-model-1|06 — The Relational Model 1: Codd's Idea and Tables as Relations]].
- Canonical tables in [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]]: the dishes and orders declarations this lesson extends with customers, payments, tags and JSONB.
- Lookup: [[databases/sql-reference|SQL reference]] for type and operator details.

## About this lesson
<!-- bite: 1da3d9da-fb27-4c19-88fe-192934a28dfa -->

**Level:** Beginner. Part of the PostgreSQL subject. Covers identity keys, integer money, `timestamptz`, text arrays with the contains and overlap operators, `jsonb` containment and extraction, and `CHECK`, `UNIQUE` and foreign key constraints on the four Mama Put tables. Every query, count and error text here was reproduced on scratch PostgreSQL 16.14 against the seeded dataset (2 rice dishes, 4 overlap matches, 3 dishes over 600 kcal, the three named refusals); lesson commands pin `postgres:17`, and identity values consumed by your own refused inserts will differ from the scratch session's.
