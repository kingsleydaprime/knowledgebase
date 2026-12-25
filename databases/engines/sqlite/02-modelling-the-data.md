---
id: 2e1b22ce-19d8-427a-826f-9b5fcec950d7
---

# Modelling the Data

**Modelling data in SQLite is declaring tables whose column types mostly guide conversion rather than forbid it, unless you declare the table `STRICT`, in which case the engine refuses values that do not fit.**

## Before you start
<!-- bite: 6cca4a78-b46c-48fa-9e97-fee651c1ad7d -->

You need:

- the file connection from [[databases/engines/sqlite/01-installing-sqlite-and-connecting|01 — Installing SQLite and Connecting]];
- the theory counterpart: [[databases/06-the-relational-model-1|06 — The Relational Model 1: Codd's Idea and Tables as Relations]] explains why data sits in tables with keys instead of copied around. This lesson teaches SQLite's own type affinities and `STRICT` tables, and links back instead of repeating the theory.

**After this lesson you will be able to:**
1. recite the five affinities and predict stored types with `typeof`;
2. create the four Mama Put tables plus `dish_tags` as `STRICT` tables with UTC text times and JSON text;
3. predict the refusals for a real price, an address-less delivery, and a missing dish;
4. use generated columns and a `WITHOUT ROWID` table, and say when foreign keys actually police writes.

**How to study it:** run the probe before reading answers, predicting each `typeof`. This schema serves every later lesson.

## What modelling data in SQLite is
<!-- bite: 6318e2ec-b142-4009-a9f9-7e6bf5a2bc7f -->

SQLite lets almost any declared type hold almost any value, so what stops Mama Put's prices from turning into text, and what do `STRICT` tables refuse? SQLite has five storage classes (null, integer, real, text, blob) and type names only assign an affinity, a conversion preference: a `TEXT` column stores numbers you converted, `BOOLEAN` stores plain integers. `STRICT` tables opt into refusals, and `CHECK`, `UNIQUE` and switched-on foreign keys enforce rules either way.

This is the Mama Put data layer taking shape: `customers`, `dishes`, `dish_tags`, `orders` and `payments`, the same names and prices as every other engine subject's version of this project. Where SQLite has no equivalent of a PostgreSQL type, the lesson says so and teaches the replacement.

## Think of it like this
<!-- bite: ece9d4b1-ab7b-4a83-b332-ada822d1cd8b -->

Think of type affinity as the counter form at Mama Put's till having soft pencil boxes instead of printed ones. Write a number in the name box and the till still works; the entry is just stored as text. A `STRICT` table is the same form with the boxes ruled in ink: put a real number where whole naira belong and the form is handed back.

**Where the picture stops working.** Pencil boxes convert by rules based on printed labels, even `BOOLEAN`, which means something else here. Those rules are section 1, and `typeof` interrogates what landed.

## Where we stopped
<!-- bite: aadbf015-4212-4c21-bb97-316470851e3a -->

[[databases/engines/sqlite/01-installing-sqlite-and-connecting|Lesson 01]] ended with an empty file, a proven version (3.51.2 scratch) and foreign keys off. This lesson creates all five tables and seeds 5 customers, 6 dishes, 10 tag rows, 8 orders and 7 payments: the dataset every later lesson uses until [[databases/engines/sqlite/04-indexes|lesson 04]] grows a bigger copy.

## Terms used in this lesson
<!-- bite: 5bec42a3-6e57-4a86-9ee4-c295d07f4f12 -->

1. **Affinity**: This is a column's conversion preference, decided by its declared name: containing `INT` gives `INTEGER`; `CHAR`, `CLOB` or `TEXT` gives `TEXT`; `BLOB` or no type gives `BLOB`; `REAL`, `FLOA` or `DOUB` gives `REAL`; anything else gives `NUMERIC`.
2. **Storage class**: This is a stored value's actual type: `null`, `integer`, `real`, `text` or `blob`, reported by `typeof`: the honest answer to "what really landed?".
3. **STRICT table**: This is a table declared with the `STRICT` keyword, which permits only the type names `INT`, `INTEGER`, `REAL`, `TEXT`, `BLOB` and `ANY`, and refuses values whose storage class does not fit the column.
4. **Rowid**: This is each row's hidden integer address in an ordinary table. An `INTEGER PRIMARY KEY` column is an alias for it. Tables declared `WITHOUT ROWID` have no rowid at all.
5. **Generated column**: This is a column SQLite computes from other columns on every read or write, declared `GENERATED ALWAYS AS (expression)` with `VIRTUAL` or `STORED` storage. You may not write into it yourself.
6. **JSON text**: This is a `TEXT` column holding a JSON document, JSON being JavaScript Object Notation. SQLite reads inside it with functions such as `json_extract`, which [[databases/engines/sqlite/03-querying|lesson 03]] uses; there is no binary JSON type and no array type anywhere in this engine.

## 1. The affinity lab: five preferences, in pencil
<!-- bite: 13252f81-e9c3-4ea8-983e-07e4361eeb88 -->

Create a loose (not `STRICT`) probe table with one column per affinity and write two rows into it:

```sql
CREATE TABLE probe(t TEXT, n NUMERIC, i INTEGER, r REAL, b BLOB, u);
INSERT INTO probe VALUES(42, '042', '42', 42, 42, '42');
INSERT INTO probe VALUES('x', '42.5', '42.5', '42.5', '42.5', 42);
SELECT typeof(t), typeof(n), typeof(i), typeof(r), typeof(b), typeof(u) FROM probe;
```

Scratch answered, row by row:

```text
text     integer  integer  real  integer  text
text     real     real     real  text     integer
```

Read the conversions: `TEXT` renders 42 as text `'42'`; `NUMERIC` turns `'042'` into integer 42 and `'42.5'` into real 42.5; `INTEGER` does the same here, except a real with no exact integer storage stays real; `REAL` forces 42.0; `BLOB` affinity and the untyped column `u` convert nothing.

Two declared names deserve a probe, because neither means what a PostgreSQL habit expects:

```sql
CREATE TABLE probe2(v BOOLEAN, d DATE);
INSERT INTO probe2 VALUES(1, '2026-12-10');
SELECT typeof(v), typeof(d) FROM probe2;
```

Scratch answered `integer` and `text`. `BOOLEAN` contains no affinity keyword, so it falls through to `NUMERIC` and stores 1 as an integer (hence the `INTEGER` flag with a check). `DATE` also lands on `NUMERIC`, but `'2026-12-10'` is not a well-formed number, so it stays text: the accidental foundation of the timestamp convention below.

## 2. The Mama Put tables, declared STRICT
<!-- bite: 43e6d07d-9d3e-4595-9c30-5f89718eb485 -->

Create the tables in dependency order, customers and dishes first, then tags, orders and payments. First, on the connection you will write with:

```sql
PRAGMA foreign_keys = ON;
```

That pragma is per-connection and off by default ([[databases/engines/sqlite/01-installing-sqlite-and-connecting|lesson 01]] read 0); without it the keys below are documentation only (worked example 3). Then:

```sql
CREATE TABLE customers (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
  phone TEXT NOT NULL UNIQUE,
  city TEXT,
  preferences TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
) STRICT;

CREATE TABLE dishes (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
  price_naira INTEGER NOT NULL CHECK (price_naira > 0),
  available INTEGER NOT NULL DEFAULT 1 CHECK (available IN (0, 1)),
  portions_left INTEGER NOT NULL DEFAULT 0 CHECK (portions_left >= 0),
  nutrition TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
) STRICT;

CREATE TABLE dish_tags (
  dish_id INTEGER NOT NULL REFERENCES dishes(id),
  tag TEXT NOT NULL,
  PRIMARY KEY (dish_id, tag)
) WITHOUT ROWID, STRICT;
```

Three PostgreSQL substitutions, stated once because everything later leans on them. No array type: tags live in `dish_tags`, stored `WITHOUT ROWID` because the (dish, tag) key is the storage. No `jsonb`: nutrition and preferences are JSON text read with `json_extract`. No timestamptz: `created_at` is `TEXT` holding a UTC ISO-8601 string ending in `Z`, sorting correctly within one format and converting to Lagos by an explicit one-hour shift ([[databases/engines/sqlite/03-querying|lesson 03]]). Money stays whole naira in `INTEGER`.

```sql
CREATE TABLE orders (
  id INTEGER PRIMARY KEY,
  customer_id INTEGER NOT NULL REFERENCES customers(id),
  dish_id INTEGER NOT NULL REFERENCES dishes(id),
  quantity INTEGER NOT NULL CHECK (quantity BETWEEN 1 AND 20),
  total_naira INTEGER NOT NULL CHECK (total_naira > 0),
  status TEXT NOT NULL DEFAULT 'pending'
    CHECK (status IN ('pending', 'ready', 'collected', 'cancelled')),
  fulfilment TEXT NOT NULL DEFAULT 'pickup'
    CHECK (fulfilment IN ('pickup', 'delivery')),
  delivery_address TEXT,
  created_at TEXT NOT NULL,
  CONSTRAINT delivery_needs_address
    CHECK (fulfilment = 'pickup' OR delivery_address IS NOT NULL)
) STRICT;

CREATE TABLE payments (
  id INTEGER PRIMARY KEY,
  order_id INTEGER NOT NULL UNIQUE REFERENCES orders(id),
  amount_naira INTEGER NOT NULL CHECK (amount_naira > 0),
  status TEXT NOT NULL DEFAULT 'pending'
    CHECK (status IN ('pending', 'paid', 'failed', 'refunded')),
  provider_ref TEXT NOT NULL UNIQUE,
  created_at TEXT NOT NULL
) STRICT;
```

Seed the same rows used all subject. Customers Ada Okafor (Lagos, hot preference), Tunde Bakare (Ibadan), Chioma Eze (Lagos), Musa Bello (Kano), Ngozi Obi (Enugu, hot preference). Dishes: Jollof rice 1500 (20 portions), Beans and plantain 1200 (15), Pounded yam and egusi 2500 unavailable (0), Suya platter 2000 (12), Fried rice 1800 (9), Moi moi 900 (18); nutrition kcal 640, 520, 780, 610, 590, 340 in menu order, Jollof rice as `{"kcal":640,"protein_g":18}`. Tags (10 rows): rice and party; vegan and protein; swallow; grill and spicy; rice; vegan and steam. Eight orders on 2026-12-10 UTC, one cancelled; seven payments, five paid (13400) and two pending (8500).

## 3. Generated columns, rowid choices, and the switch that matters
<!-- bite: 5a8b1bc3-89f7-4cf8-8545-3d47b4244a1c -->

A generated column computes itself:

```sql
ALTER TABLE dishes ADD COLUMN price_label TEXT
  GENERATED ALWAYS AS (name || ' - ' || price_naira || ' naira') VIRTUAL;
SELECT price_label FROM dishes WHERE id = 1;
```

Scratch answered `Jollof rice - 1500 naira`. `VIRTUAL` computes on read and stores nothing; `STORED` computes on write, occupies space, and can be indexed. Supplying your own value is refused with `cannot INSERT into generated column "price_label"`. This lesson drops it again so the canonical schema stays as declared above.

The rowid choice matters at `INTEGER PRIMARY KEY`: ordinarily the column aliases the hidden rowid and the next id is the current maximum plus one. Delete the maximum (id 10 in the scratch probe) and the plain form reissues 1 in an emptied table, recycling quoted ids; `AUTOINCREMENT` forbids reuse (scratch continued at 11, `seq` 11 in `sqlite_sequence`). `dish_tags` sidesteps it: `WITHOUT ROWID` tables are keyed B-trees, and selecting `rowid` answers `no such column: rowid`.

And the switch from section 2 is the engine's most consequential default: fresh connections read `foreign_keys` 0 and accept bad references happily, until `PRAGMA foreign_keys = ON` wakes the policeman, per connection, every time (worked example 3).

## Worked example 1: the affinity probe, read row by row
<!-- bite: 7d14b1bc-429c-4d18-a13a-ebd99f46f2f3 -->

**Formula.** Each column converts the written value by its affinity before storage: $\text{stored} = \text{convert}_{\text{affinity}}(\text{written})$, and `typeof` reports the storage class that landed.

**Knowns:** the probe table from section 1. Row 1 writes $42$, `'042'`, `'42'`, $42$, $42$, `'42'`. Row 2 writes `'x'`, `'42.5'`, `'42.5'`, `'42.5'`, `'42.5'`, $42$.

**Want:** the six `typeof` answers for each row $= ?$

## Worked example 1 continued: the affinity probe, read row by row
<!-- bite: 1b8da4ec-14d4-46cb-b71c-891a18a2c47f -->

**Put in the values:**

- Row 1: `TEXT` renders 42 as text; `NUMERIC` and `INTEGER` convert to integer 42; `REAL` stores 42.0; `BLOB` affinity and the untyped column convert nothing.
- Row 2: `NUMERIC` and `INTEGER` land `'42.5'` as real (no exact integer storage); `REAL` keeps real; `BLOB` leaves text as text; the untyped column stores integer 42 untouched.

The scratch types were `text, integer, integer, real, integer, text` for row 1 and `text, real, real, real, text, integer` for row 2. The `BOOLEAN` and `DATE` probe answered `integer` and `text` by the same fall-through rules: neither name contains an affinity keyword, so both land on `NUMERIC`, and only well-formed numeric text converts.

![A table of the five affinities showing what each stores when given the same written values.](images/sq-02-affinity.svg)

## Worked example 2: STRICT refuses a real price, converts a text one
<!-- bite: 2c58be8b-2eb3-4aa8-a808-5e32cb25ba39 -->

**Formula.** In a `STRICT` table the storage class after affinity conversion must fit the declared type: fits or refused, $\text{outcome} \in \{\text{stored}, \text{refused}\}$.

**Knowns:** `dishes.price_naira` is `INTEGER NOT NULL` in a `STRICT` table. Attempts: $1500.5$ as a real, the text `'1500'`, and $-5$ as an integer.

**Want:** each outcome $= ?$

## Worked example 2 continued: STRICT refuses a real price, converts a text one
<!-- bite: f08fb102-da76-4447-a250-4de80397d4b8 -->

**Put in the values:**

- $1500.5$ converts to a real no exact integer storage fits, so `STRICT` refuses it: `cannot store REAL value in INTEGER column dishes.price_naira` (verbatim).
- Text `'1500'` converts to integer 1500 (`typeof` reads `integer` on scratch) and lands: `STRICT` checks the converted result.
- $-5$ fits the type but breaks its rule: `CHECK constraint failed: price_naira > 0`.

A disallowed declared type is refused at declaration: `CREATE TABLE badst(x VARCHAR(10)) STRICT` answered `unknown datatype for badst.x: "VARCHAR(10)"` on scratch.

![Three price attempts against a STRICT integer column: one stored, one converted and stored, one refused as real.](images/sq-02-strict-outcomes.svg)

## Worked example 3: seed counts, and the foreign-key switch
<!-- bite: cb458fba-dbbf-4a43-84ac-dd90540515f9 -->

**Formula.** Counts are sums over seeded tables and refusals depend on connection state: $\text{total rows} = 5 + 6 + 10 + 8 + 7$, and a bad reference lands only while `foreign_keys` reads 0.

**Knowns:** the seed of section 2, seeded on a connection with `PRAGMA foreign_keys = ON`. Separately, a scratch parent and child pair on a fresh connection, where the pragma reads 0.

**Want:** the five counts, and both outcomes for child pointing at parent 999 $= ?$

## Worked example 3 continued: seed counts, and the foreign-key switch
<!-- bite: eae812d0-f2d3-4e95-945b-697c5c2851f5 -->

**Put in the values:** customers $5$, dishes $6$, dish_tags $10$, orders $8$, payments $7$, totalling $5 + 6 + 10 + 8 + 7 = \mathbf{32}$ rows.

For the switch: child 999 inserted happily with foreign keys off (child table counts 1); after `PRAGMA foreign_keys = ON` the same shape (child 998) was refused with `FOREIGN KEY constraint failed`, code 787. On the seeded connection the policeman was on from the start: dish 999 refused the same way, a delivery order with no address tripped `delivery_needs_address`, and Ada's reused phone tripped the `UNIQUE` rule. Refused writes change nothing: the schema held the line first.

![Seeded row counts per table, from five customers up to ten dish-tag rows.](images/sq-02-seed-counts.svg)

## Worked example 4: a column that writes itself, and a table with no rowid
<!-- bite: 630b8013-521f-4172-bf0d-c00584e8d91e -->

**Formula.** A `VIRTUAL` generated column evaluates its expression per row at read time, and a `WITHOUT ROWID` table stores rows in its primary-key order with no hidden address: $\text{price\_label} = \text{name} \Vert \text{' - '} \Vert \text{price\_naira} \Vert \text{' naira'}$.

**Knowns:** dish 1 is Jollof rice at 1500. `dish_tags` is declared `WITHOUT ROWID` with primary key on dish and tag.

**Want:** dish 1's label, the outcome of writing your own label, and the answer to `SELECT rowid FROM dish_tags` $= ?$

## Worked example 4 continued: a column that writes itself, and a table with no rowid
<!-- bite: 3cb6eb71-3d5f-4539-b9f5-d6d5a50f004c -->

**Put in the values:** the expression concatenates the stored name and price, giving `Jollof rice - 1500 naira`, updated automatically if either input ever changes. Supplying a label in an `INSERT` is refused on scratch with `cannot INSERT into generated column "price_label"`, because the column belongs to the expression, not to you.

Selecting `rowid` from `dish_tags` answers `no such column: rowid`: no hidden address exists, only the composite key. The same session showed reuse: delete maximum id 10 and the plain form reissues 1 in an emptied table, while `AUTOINCREMENT` continues at $\mathbf{11}$ with `seq` 11 in `sqlite_sequence`.

![A generated label computed from name and price, beside the rowid error from a WITHOUT ROWID table.](images/sq-02-generated-rowid.svg)

## Common pitfalls
<!-- bite: f549ec2a-17b8-4b0a-a965-a88e07eac141 -->

1. **Assuming a declared type forbids other storage.** Loose tables convert instead; only `STRICT` tables refuse, and even they accept convertible text.
2. **Declaring `BOOLEAN` or `DATE` expecting those types.** Both fall through to `NUMERIC`. Use `INTEGER` with a check for flags, `TEXT` in an agreed format for times.
3. **Forgetting `PRAGMA foreign_keys`.** It reads 0 per fresh connection. A schema that looks policed can accept anything.
4. **Storing times with no stated convention.** No timezone-aware type exists; mixed text formats sort wrongly.
5. **Writing into generated columns, or reading rowid from `WITHOUT ROWID` tables.** Both are refused with the messages quoted; the shapes are features.
6. **Expecting ids never to repeat.** Plain `INTEGER PRIMARY KEY` recycles the maximum; use `AUTOINCREMENT` where a quoted id must stay unique to its row.

## Limits: where this modelling bends
<!-- bite: 45affa3e-6352-417b-87f4-a86cb2f54595 -->

- **Affinity guides conversion; it is not a type system.** Defence in depth is `STRICT` plus `CHECK`, which is why the canonical schema declares both.
- **JSON text answers extraction, not joins.** Facts you must join against belong in columns and tables, as tags do here.
- **Status as checked text is a teaching schema.** Renaming a status later is a migration ([[databases/engines/sqlite/10-from-a-backend|lesson 10]]).
- **One payment row per order is simplified.** Real providers retry; the `UNIQUE` keeps the dataset countable.

## Check your understanding
<!-- bite: b1898a76-3b4f-4a9e-beb3-ed1e4233495d -->

Try each one before you open the answer.

1. <!-- q: mcq id="618ef8bd" -->
   A loose table declares `x BOOLEAN`. You insert 1. What does `typeof(x)` report?

   - [ ] `text`, because BOOLEAN is a word
   - [x] `integer`, because BOOLEAN falls through to NUMERIC affinity
   - [ ] `real`, because all numbers become real
   - [ ] The insert is refused

   <details><summary>Answer</summary>

   `integer`. `BOOLEAN` contains no affinity keyword, so it takes `NUMERIC` affinity, as the probe in section 1 showed.
   </details>

2. <!-- q: open id="38bbe071" -->
   Why does this subject store `created_at` as UTC ISO-8601 text ending in `Z` instead of a timestamp type?

   <details><summary>Answer</summary>

   Model answer: SQLite has no timezone-aware timestamp type. A `DATE` or `DATETIME` declaration lands on `NUMERIC` affinity and stores text anyway, so the subject chooses the format deliberately: one UTC text format that sorts and compares as text, shifted explicitly for Lagos reporting in [[databases/engines/sqlite/03-querying|lesson 03]].
   </details>

3. <!-- q: exact id="332f2c09" answer="32" -->
   The seed holds 5 customers, 6 dishes, 10 tag rows, 8 orders and 7 payments. How many rows is that in all?

   <details><summary>Answer</summary>

   32, by $5 + 6 + 10 + 8 + 7$, the worked example 3 arithmetic.
   </details>

4. <!-- q: mcq id="ae15f87b" -->
   On a `STRICT` table, which insert into an `INTEGER` price column is refused?

   - [ ] The integer 1500
   - [ ] The text `'1500'`, which converts to integer storage
   - [x] The real 1500.5, which cannot store exactly as an integer
   - [ ] Anything at all, because STRICT bans conversion

   <details><summary>Answer</summary>

   The real 1500.5. Scratch refused it with `cannot store REAL value in INTEGER column`. Convertible text lands as an integer first, and only then is the fit checked.
   </details>

5. <!-- q: gap id="2e1184c6" answers="0" -->
   Foreign keys are a per-connection switch. On a fresh connection, `PRAGMA foreign_keys` answers ___ until you turn enforcement on.

   <details><summary>Answer</summary>

   0 (off). A refused bad reference once it is on carries SQLite error code 787 on scratch, as in worked example 3; the fresh-connection reading itself is 0.
   </details>

## Check your understanding: worked problems
<!-- bite: a2603439-a4c2-4b03-a9c6-f6f99e4d65a7 -->

Fresh probes, same methods.

1. <!-- q: exact id="a1a92f57" answer="1" -->
   A loose `NUMERIC` column receives the text `'042'` and then the text `'42.5'`. After the first insert, `typeof` reads integer; the stored value is which number?

   <details><summary>Answer</summary>

   42, with the leading zero consumed by numeric conversion, as in worked example 1's first row.
   </details>

2. <!-- q: open id="3abd33cb" -->
   Write the pragma you must run on each new connection before expecting foreign keys to police inserts, and say what it reads before you run it.

   <details><summary>Answer</summary>

   Model answer: `PRAGMA foreign_keys = ON;`. Before it, the pragma reads 0 on a fresh connection and bad references insert happily, as worked example 3 showed with child 999.
   </details>

3. <!-- q: exact id="ed5fd4b8" answer="11" -->
   A table uses `INTEGER PRIMARY KEY AUTOINCREMENT`. You insert id 10, delete it, and insert without an id. What id does the new row get on scratch?

   <details><summary>Answer</summary>

   11, the worked example 4 contrast: `AUTOINCREMENT` never reuses, and `sqlite_sequence` records the high-water mark.
   </details>

4. <!-- q: open id="ebce2e33" -->
   A `VIRTUAL` generated column `label` was added to dishes. A later insert supplies its own label value. Predict the outcome and quote its opening words.

   <details><summary>Answer</summary>

   Model answer: refused, opening `cannot INSERT into generated column`. Generated columns belong to their expression; `VIRTUAL` computes at read time and stores nothing.
   </details>

## Practice: build the five tables
<!-- bite: ab4044fc-1bc9-4e09-9de1-e43457daf1a4 -->

1. Fresh file: `PRAGMA foreign_keys = ON;` reads 1. Create all five tables and seed.
2. Run both probes, predicting each `typeof`.
3. Attempt the worked-example refusals; add `price_label`, read dish 1's label, drop it again.

**Done when** counts read 5, 6, 10, 8, 7, the real price and dish 999 are refused as quoted, and `rowid` from `dish_tags` errors.

## Before moving on
<!-- bite: 765dc77c-7554-45aa-89ef-bc9d3969493f -->

You are ready for the next note when you can, without looking:

- recite the five affinities by their declared-name rules and predict `typeof`;
- explain why times are UTC text and tags are a table;
- state the `foreign_keys` default and the `STRICT` refusal for a real price.

**Recap:** loose tables convert by affinity (`BOOLEAN`/`DATE` fall through to `NUMERIC`); `STRICT` tables refuse misfits after conversion; constraints refuse the rest. The schema declares integer money, UTC text times, JSON text, tags in a `WITHOUT ROWID` table, and foreign keys on per connection. Scratch seeded 32 rows and produced every refusal quoted.

**Previous:** [[databases/engines/sqlite/01-installing-sqlite-and-connecting|01 — Installing SQLite and Connecting]].

**Next:** [[databases/engines/sqlite/03-querying|03 — Querying]]. The seeded tables get questions worth asking: evening takings, per-customer totals, and windows over the day, asked through Python and labelled where the shell would differ.

## Related
<!-- bite: 2b7d3627-64e2-4f06-b15f-441f63579c2c -->

- Theory counterpart: [[databases/06-the-relational-model-1|06 — The Relational Model 1: Codd's Idea and Tables as Relations]].
- Lookup: [[databases/sql-reference|SQL reference]] for type and function details.

## About this lesson
<!-- bite: 32770dd5-4148-47e5-954c-2ced0aad1799 -->

**Level:** Beginner. Part of the SQLite subject. Covers the five affinities with `typeof` probes, the `BOOLEAN`/`DATE` fall-through, `STRICT` refusals, the five canonical tables (UTC text times, JSON text, `WITHOUT ROWID` tags), generated columns, `AUTOINCREMENT` versus reuse, and the per-connection `foreign_keys` switch. All run on scratch 3.51.2 via Python: affinity rows, seed counts 5, 6, 10, 8, 7 (32), the real-price and delivery refusals, code-787 foreign-key refusal with the pragma on (happy insert with it off), the generated label, and the missing-rowid error. The shell was absent here, so shell display is labelled, not claimed.
