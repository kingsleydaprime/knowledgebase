---
id: 5cb4cf5c-ad55-4394-abab-8c5b7fb20ea2
---

# Modelling the Data

**Modelling data in MySQL is declaring, for each table, which columns exist, what type each one holds, which storage engine stores the rows, and which rules the server itself will refuse to break.**

## Before you start
<!-- bite: 0c647576-3d4d-4c6c-bdaa-3b2dfb0a462e -->

You need:

- the running container and connection from [[databases/engines/mysql/01-installing-mysql-and-connecting|01 — Installing MySQL and Connecting]];
- the theory counterpart: [[databases/06-the-relational-model-1|06 — The Relational Model 1: Codd's Idea and Tables as Relations]] explains why data sits in tables with keys instead of copied around. This lesson teaches MySQL's own types and constraints, and links back instead of repeating the theory.

**After this lesson you will be able to:**
1. create the four Mama Put tables with InnoDB types, `AUTO_INCREMENT` keys and `CHECK` rules;
2. store tags and nutrition as JSON documents, and query inside them with MySQL operators;
3. say honestly what `DATETIME` gives up compared with a timezone-aware timestamp type, and why the lesson chooses it anyway;
4. predict the modelled refusals for a bad price, a delivery order with no address, and an order pointing at a dish that does not exist.

**How to study it:** type the schema yourself, run each statement before reading its answer, and predict the row count first. Nothing in this subject has been run against a real MySQL server yet — the counts below are asserted models, and your live server is the check.

## What modelling data in MySQL is
<!-- bite: 6ebb46b1-eadd-49cb-9eeb-9ee36ddfb0fe -->

MySQL stores a dish's tags as JSON because it has no array type, so which parts of Mama Put's menu belong in ordinary columns, which in JSON, and what does InnoDB enforce that the application cannot forget? The declaration is the schema, and InnoDB enforces much of it on every write: a `CHECK` refuses a negative price, a foreign key refuses an order for a missing dish, and a `NOT NULL` refuses a nameless customer. Your application code still validates for friendly messages; the schema is the guard that holds when a bug, a script or a tired human bypasses the app.

This is the Mama Put data layer taking its first real shape: `customers`, `dishes`, `orders` and `payments`, the same four tables every engine subject in this vault builds. Where MySQL's types differ from the PostgreSQL subject's — identity columns there, `AUTO_INCREMENT` here; timezone-aware timestamps there, plain wall-clock `DATETIME` here; a native array there, a JSON array here — the lesson says so in place.

## Think of it like this
<!-- bite: cd235909-fa20-45c3-957c-195828f49de5 -->

Think of the schema as the printed form at Mama Put's counter. The form has boxes: name (required, short), price (required, positive), portions left (never below zero). The cashier does not argue about a price of minus five naira; the form simply has no box where that fits.

**Where the picture stops working.** A paper form is checked once, by a person. MySQL checks every write, from every program, at the moment it lands, including your own experiments at midnight. That is why the refusals in this lesson arrive with the server's own rules, and why choosing an engine that enforces nothing quietly removes the form altogether.

## Where we stopped
<!-- bite: f02de105-8a2a-4026-8ada-d3b07964cb86 -->

[[databases/engines/mysql/01-installing-mysql-and-connecting|Lesson 01]] ended with an empty `mama_put` database and a proven connection. Nothing is stored yet: `SHOW TABLES` shows no tables. This lesson creates all four tables and seeds them with five customers, six dishes, eight orders and seven payments, the dataset every later lesson in this subject uses until it deliberately grows a bigger copy for index work.

## Terms used in this lesson
<!-- bite: fa3ae51f-e041-4d12-9c9c-adc68fee5255 -->

1. **Schema**: This is the declared structure of a database: its tables, columns, types and constraints. In MySQL the word `DATABASE` names the container a schema lives in, and this subject's database is called `mama_put`. This lesson means the structure.
2. **Storage engine**: This is the per-table module that decides how rows are stored, locked and recovered. This subject uses InnoDB for every application table, stated on every `CREATE TABLE`.
3. **AUTO_INCREMENT**: This is MySQL's counter column. The server fills the column with the next number in the table's sequence, so two app copies can never mint the same id on one server.
4. **Constraint**: This is a rule declared on a table that the server enforces on every write. `CHECK (price_naira > 0)` is one; a foreign key is another.
5. **JSON column**: This is MySQL's validated JSON type. It stores a structured document such as a tags array or a nutrition object, parses it on the way in, and lets you ask questions inside it. JSON stands for JavaScript Object Notation.
6. **Collation**: This is the comparison rule for text: which characters count as equal, and whether case matters. The lesson's tables use a case-insensitive utf8mb4 collation, stated on every statement.

## 1. Customers and dishes
<!-- bite: 671119ec-e4eb-4d31-9abc-7fd5098b2d81 -->

Create the tables in dependency order: customers and dishes first, because orders point at both, and payments last, because a payment points at an order.

```sql
CREATE TABLE customers (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  name VARCHAR(80) NOT NULL,
  phone VARCHAR(20) NOT NULL,
  city VARCHAR(80) NULL,
  preferences JSON NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (id),
  UNIQUE KEY uq_customers_phone (phone),
  CONSTRAINT chk_customers_name CHECK (CHAR_LENGTH(name) BETWEEN 1 AND 80)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE dishes (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  name VARCHAR(80) NOT NULL,
  price_naira INT NOT NULL,
  available TINYINT(1) NOT NULL DEFAULT 1,
  portions_left INT NOT NULL DEFAULT 0,
  tags JSON NOT NULL,
  nutrition JSON NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (id),
  CONSTRAINT chk_dishes_name CHECK (CHAR_LENGTH(name) BETWEEN 1 AND 80),
  CONSTRAINT chk_dishes_price CHECK (price_naira > 0),
  CONSTRAINT chk_dishes_portions CHECK (portions_left >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

Four declarations deserve a slow look. Money is whole naira in an `INT`: exact total arithmetic, never a floating type that stores decimals slightly inaccurately — if a future menu prices in kobo fractions, the reference's answer is `DECIMAL(10,2)`, exact decimal arithmetic, still never `FLOAT` or `DOUBLE` for money. The boolean is `TINYINT(1)`, because MySQL has no distinct boolean type: `TRUE` and `FALSE` are its spellings for 1 and 0. `ENGINE=InnoDB` is stated on every table, because the engine is what makes transactions, foreign keys and row locking true; a table created under a legacy engine silently gets none of them. And the charset is `utf8mb4`, the full four-byte UTF-8 encoding: MySQL's older `utf8` name covers only three-byte characters and quietly cannot store emoji, which is why the reference forbids it outright.

## 2. Orders and payments, with rules between tables
<!-- bite: a8d872b5-7c74-41e3-ba79-bf2fd25facab -->

```sql
CREATE TABLE orders (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  customer_id BIGINT UNSIGNED NOT NULL,
  dish_id BIGINT UNSIGNED NOT NULL,
  quantity INT NOT NULL,
  total_naira INT NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'pending',
  fulfilment VARCHAR(20) NOT NULL DEFAULT 'pickup',
  delivery_address VARCHAR(255) NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (id),
  KEY idx_orders_customer_id (customer_id),
  KEY idx_orders_dish_id (dish_id),
  CONSTRAINT chk_orders_quantity CHECK (quantity BETWEEN 1 AND 20),
  CONSTRAINT chk_orders_total CHECK (total_naira > 0),
  CONSTRAINT chk_orders_status
    CHECK (status IN ('pending', 'ready', 'collected', 'cancelled')),
  CONSTRAINT chk_orders_fulfilment
    CHECK (fulfilment IN ('pickup', 'delivery')),
  CONSTRAINT delivery_needs_address
    CHECK (fulfilment = 'pickup' OR delivery_address IS NOT NULL),
  CONSTRAINT fk_orders_customer
    FOREIGN KEY (customer_id) REFERENCES customers (id),
  CONSTRAINT fk_orders_dish
    FOREIGN KEY (dish_id) REFERENCES dishes (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE payments (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  order_id BIGINT UNSIGNED NOT NULL,
  amount_naira INT NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'pending',
  provider_ref VARCHAR(80) NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (id),
  UNIQUE KEY uq_payments_order (order_id),
  UNIQUE KEY uq_payments_provider_ref (provider_ref),
  CONSTRAINT chk_payments_amount CHECK (amount_naira > 0),
  CONSTRAINT chk_payments_status
    CHECK (status IN ('pending', 'paid', 'failed', 'refunded')),
  CONSTRAINT fk_payments_order
    FOREIGN KEY (order_id) REFERENCES orders (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

`REFERENCES` makes a foreign key: an order's `dish_id` must name a dish that exists, and a dish with orders cannot be deleted from under them. The named constraint `delivery_needs_address` is the counter-form rule from the picture: delivery orders must carry an address. `UNIQUE` on `payments.order_id` says one payment row per order in this teaching schema; real payment providers have attempts and retries, which [[databases/engines/mysql/10-from-a-backend-1|lesson 10]] returns to when the backend arrives.

Two MySQL honesty notes belong here. First, the foreign-key columns are the same `BIGINT UNSIGNED` type as the keys they point at, because InnoDB wants matching types on both sides of a constraint. Second, `CHECK` enforcement is a version fact: MySQL 8.0.16 and later enforce these constraints, while earlier versions parsed and ignored them. This subject pins the 8 line, so enforcement is the modelled expectation, queued for the live run to confirm on your server.

Seed the data now, with the same rows used all subject. Customers Ada Okafor (Lagos), Tunde Bakare (Ibadan), Chioma Eze (Lagos), Musa Bello (Kano) and Ngozi Obi (Enugu); dishes Jollof rice at 1500, Beans and plantain at 1200, Pounded yam and egusi at 2500 but unavailable with zero portions, Suya platter at 2000 with 12 portions left, Fried rice at 1800 and Moi moi at 900; eight orders across the teaching dates, one of them cancelled; seven payments. Each dish also carries `tags` as a JSON array and `nutrition` as a JSON object, for example Jollof rice with tags `["rice","party"]` and nutrition `{"kcal":640,"protein_g":18}`, and two customers carry a hot-spice preference document. The counts are asserted in the diagram script; [[databases/engines/mysql/03-querying|lesson 03]] queries this dataset directly.

## 3. The type choices MySQL forces on you
<!-- bite: 0dd98645-4b18-43c9-82f3-b9fad994b465 -->

Integer widths are a MySQL dial the PostgreSQL subject never offered: `TINYINT` is one byte, `SMALLINT` two, `MEDIUMINT` three, `INT` four and `BIGINT` eight, each signed or `UNSIGNED`. The lesson uses `BIGINT UNSIGNED` for keys, because an id counter that can never go negative doubles its headroom for free, and plain `INT` for money and quantities, whose values stay human-sized. The number in parentheses on an integer type, as in the old `INT(11)`, is a deprecated display-width hint and changes nothing about storage; do not carry it into new schemas.

Strings split three ways that matter. `VARCHAR(n)` is the everyday variable-length type for names and phones. `TEXT` holds long prose, but a `TEXT` column cannot be indexed in full — only a prefix of it can — which [[databases/engines/mysql/04-indexes|lesson 04]] returns to. And the row as a whole has a byte budget of roughly sixty-five thousand bytes shared across all its columns in the limit, which is why a `VARCHAR(255)` says characters while the storage arithmetic is in bytes under utf8mb4.

Dates split two ways that matter more. `DATETIME` stores a wall-clock value with no timezone: what you write is what you read back, across a range from the year 1000 to 9999. `TIMESTAMP` stores a UTC moment and converts it into the session's timezone on the way out, which is genuinely useful — and it stops at the start of 2038, the overflow the reference names with its year-2038 warning. The lesson's `created_at` columns are therefore `DATETIME(6)` by deliberate choice, with the convention stated aloud: this subject writes Lagos wall-clock times and reads them back as written. There is no timezone-aware type hiding in MySQL doing the conversion for you the way the PostgreSQL subject's `timestamptz` did; the discipline lives in the application agreement, and [[databases/engines/mysql/03-querying|lesson 03]] shows the reporting consequence.

Two smaller types earn a paragraph each. `ENUM` stores one value from a fixed list and `SET` stores several as a bitmask; both are compact, and both charge you an `ALTER TABLE` when the list needs a new member. The canonical schema instead keeps status as checked `VARCHAR`, matching the PostgreSQL subject's values, so a new status is an application and migration decision in [[databases/engines/mysql/10-from-a-backend-1|lesson 10]] rather than a type surgery today. And a generated column can store a computed value — a full name from first and last name, a JSON field extracted for indexing — either computed on read or stored and indexable; the view differs, the declaration is one line.

## 4. Asking inside JSON
<!-- bite: 4e78f135-597e-4552-af3c-052b46f3e371 -->

MySQL answers questions inside JSON without leaving SQL, but with its own verbs, not the PostgreSQL subject's array operators. Predict each count before running:

```sql
SELECT name FROM dishes WHERE JSON_CONTAINS(tags, '"rice"');
SELECT name FROM dishes
WHERE JSON_CONTAINS(tags, '"rice"') AND JSON_CONTAINS(tags, '"party"');
SELECT name, CAST(nutrition->>'$.kcal' AS UNSIGNED) AS kcal
FROM dishes
WHERE CAST(nutrition->>'$.kcal' AS UNSIGNED) > 600;
SELECT name FROM customers WHERE JSON_CONTAINS(preferences, '{"spice":"hot"}');
```

The arrow extractors differ by what they hand back: `->` returns a JSON value and `->>` returns the bare scalar, as text for a number, so the kcal comparison casts before it compares. Comparing the extracted text directly would sort numbers as strings, the same trap as lesson 02 of the PostgreSQL subject, wearing MySQL spelling. And there is no native array column behind these questions: containment asks the JSON document whether it contains the asked value, which is a document question, not a relational join.

## Worked example 1: which dishes carry the rice tag?
<!-- bite: 401325a4-1a0f-46da-b93a-1ba53a194dfa -->

**Formula.** JSON containment keeps a row when the stored tags document contains the asked value: keep rows where the tags JSON contains `"rice"`.

**Knowns:** six dishes. Their tags are Jollof rice with rice and party, Beans and plantain with vegan and protein, Pounded yam and egusi with swallow, Suya platter with grill and spicy, Fried rice with rice, and Moi moi with vegan and steam.

**Want:** the names kept by the containment filter $= ?$

## Worked example 1 continued: which dishes carry the rice tag?
<!-- bite: 848a9eb2-2d49-4378-ad7c-96e56774daf8 -->

**Put in the values:** test the six tag documents one at a time.

- Jollof rice: contains rice, so kept.
- Beans and plantain: no rice, so removed.
- Pounded yam and egusi: no rice, so removed.
- Suya platter: no rice, so removed.
- Fried rice: contains rice, so kept.
- Moi moi: no rice, so removed.

Kept: $2$ of $6$, Jollof rice and Fried rice. Requiring rice and party together keeps $1$ dish, Jollof rice alone, because containment of both values means both documents checks pass on the same row. In the model the counter is Python list membership over the same tag sets; your live server answers the same SQL with `JSON_CONTAINS`, queued for the first run to confirm the wording and the count together.

![Dishes whose JSON tags contain rice: Jollof rice and Fried rice, two of the six on the menu.](images/my-02-rice-dishes.svg)

## Worked example 2: what UNSIGNED buys on an INT
<!-- bite: e9914eef-f966-402f-a04a-7aa7b5c1eed5 -->

**Formula.** A signed 32-bit integer tops out at $2^{31} - 1$; the same four bytes `UNSIGNED` run from zero, topping out at $2^{32} - 1$. The gain is the whole negative half handed to the positive side.

**Knowns:** `INT` is four bytes. The lesson's keys are `BIGINT UNSIGNED`, but the arithmetic is clearest at four bytes.

**Want:** both maxima, and the difference $= ?$

## Worked example 2 continued: what UNSIGNED buys on an INT
<!-- bite: 2e650b27-d07f-468d-aa33-226cd5bdd1a6 -->

**Put in the values:**

- Signed `INT` maximum: $2^{31} - 1 = \mathbf{2147483647}$.
- `INT UNSIGNED` maximum: $2^{32} - 1 = \mathbf{4294967295}$.
- Difference: $4294967295 - 2147483647 = \mathbf{2147483648}$.

The unsigned top is exactly the signed top plus one whole half-range, which is why an id column that will never legitimately hold a negative value takes the free doubling. The diagram script asserts both constants from the powers of two; no server was needed, and none is claimed.

![The signed INT maximum against the UNSIGNED maximum: the unsigned top is one half-range higher.](images/my-02-int-ranges.svg)

## Worked example 3: the year 2040 question
<!-- bite: 62cee868-aa13-4f37-8c19-b1fbf0be2986 -->

**Formula.** A value fits a date type when it falls inside the type's stated range: `DATETIME` spans the years 1000 to 9999, `TIMESTAMP` spans 1970 to early 2038.

**Knowns:** a far-future delivery slot is modelled in the year 2040. The lesson columns are `DATETIME(6)`.

**Want:** whether 2040 fits each type $= ?$

## Worked example 3 continued: the year 2040 question
<!-- bite: ceb53f99-bd37-49c1-beab-a25d6aa59f0f -->

**Put in the values:** test the year against both windows.

- `DATETIME`: 2040 lies between 1000 and 9999, so it $\mathbf{fits}$.
- `TIMESTAMP`: 2040 lies beyond the early-2038 ceiling, so it $\mathbf{does\ not\ fit}$.

That ceiling is the year-2038 overflow the reference warns about: a `TIMESTAMP` column storing a 2040 date is not a plan, it is a future refusal. The modelled check in the script is the year comparison itself, and the lesson's defence is boring and deliberate — wall-clock `DATETIME` values, one stated timezone convention, no silent conversion.

![Modelled date windows: the year 2040 fits inside DATETIME and misses TIMESTAMP.](images/my-02-datetime-window.svg)

## Worked example 4: seed counts, the next id, and the price refusal
<!-- bite: 1a20bb3f-a94a-4dda-b8b1-8f27ad65d0f1 -->

**Formula.** Seed counts sum over the four tables. The next `AUTO_INCREMENT` id in the model is the largest seeded id plus one. A `CHECK` refuses a row when its condition is false: insert a price of $-5$ against the rule that the price exceeds $0$.

**Knowns:** five customers, six dishes, eight orders and seven payments, with ids assigned in insertion order from 1 in each table. The attempted dish row is name Bad, price $-5$, portions $1$.

**Want:** the total seeded rows, the next customer id, and the price outcome $= ?$

## Worked example 4 continued: seed counts, the next id, and the price refusal
<!-- bite: d9ff4d53-3be2-495b-91e6-30c81312fedb -->

**Put in the values:**

- Seeded rows: $5 + 6 + 8 + 7 = \mathbf{26}$ across $\mathbf{4}$ tables.
- Largest seeded customer id is $5$, so the next id in the model is $5 + 1 = \mathbf{6}$.
- The attempted price is $-5$, and $-5 > 0$ is false, so the `CHECK` refuses the row before it exists.

The refusal is modelled, not observed: no server printed it for this subject. What your live run should confirm is the named constraint `chk_dishes_price` doing the refusing, and the behaviour of the counter afterwards — `AUTO_INCREMENT` values, like the PostgreSQL subject's identity values, are not a gapless counting promise, and [[databases/engines/mysql/05-transactions-and-concurrency|lesson 05]] shows why concurrent inserts make gaps normal. Also check with `SHOW CREATE TABLE` that the definition the server stored matches the one you typed, engine and charset included.

![Modelled seed counts per table and the next AUTO_INCREMENT id after each seeded range.](images/my-02-next-ids.svg)

## Common pitfalls
<!-- bite: f6e691f1-e7d5-4c04-a485-e27aa1d35ddf -->

1. **Using the charset named utf8.** In MySQL that name covers a three-byte encoding that cannot store four-byte characters such as emoji. Always create tables as utf8mb4, and convert an existing table with `ALTER TABLE ... CONVERT TO CHARACTER SET utf8mb4`.
2. **Storing money in a floating type.** `FLOAT` and `DOUBLE` drift. Whole naira in an `INT` adds exactly; fractional money belongs in `DECIMAL(p,s)`.
3. **Losing the engine.** A table created without InnoDB on a server whose default drifted to a legacy engine gets no transactions and silently unenforced foreign keys. State `ENGINE=InnoDB` on every table and verify with `SHOW TABLE STATUS`.
4. **Expecting TIMESTAMP to behave like a timezone-aware moment type at all dates.** It converts through the session timezone and stops in early 2038. The lesson's wall-clock `DATETIME` choice trades that conversion for range and honesty.
5. **Comparing JSON extracts as numbers without casting.** The `->>` extractor hands back text for a scalar. Cast before comparing, or large numbers sort as strings.
6. **Treating AUTO_INCREMENT ids as a gapless sequence or a count.** Rolled-back and refused inserts can consume values, and deletes leave holes. The counter is a uniqueness mechanism, never a row count; use `COUNT(*)` for counts.

## Limits: where this modelling bends
<!-- bite: 8ebc3633-d05d-42df-b553-57343ee15677 -->

- **JSON documents answer containment, not relational joins.** Deep, frequently joined facts belong in columns and tables; JSON suits varying extras such as tags, nutrition facts and preferences. Tags you must join against belong in their own table, the same limit the PostgreSQL subject stated for arrays.
- **Wall-clock DATETIME is a convention, not a conversion.** Nothing in the schema stops one writer storing Lagos time and another storing UTC time in the same column. The agreement lives in the application, deliberately.
- **Status as checked text is a teaching schema.** It refuses invented statuses, but renaming a status later is a migration, which [[databases/engines/mysql/10-from-a-backend-1|lesson 10]] teaches. An `ENUM` column would make that rename an `ALTER TABLE` instead.
- **One payment row per order is simplified.** Real payment attempts repeat; the `UNIQUE` here exists to keep the teaching dataset countable.

## Check your understanding
<!-- bite: 2a283dcb-c7d0-4a1a-ba68-6eb6cf7759d2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8bf8fb11" -->
   Which query keeps dishes tagged with both rice and party in MySQL?

   - [ ] `SELECT name FROM dishes WHERE tags @> ARRAY['rice','party'];`
   - [x] `SELECT name FROM dishes WHERE JSON_CONTAINS(tags, '"rice"') AND JSON_CONTAINS(tags, '"party"');`
   - [ ] `SELECT name FROM dishes WHERE tags = 'rice';`
   - [ ] `SELECT name FROM dishes WHERE tags LIKE '%rice%';`

   <details><summary>Answer</summary>

   The two containment checks. MySQL has no array containment operator here; each `JSON_CONTAINS` asks the document for one value, and both must pass on the same row. The first option is PostgreSQL spelling.
   </details>

2. <!-- q: open id="6075dea9" -->
   Why is `price_naira` an `INT` and never a floating type?

   <details><summary>Answer</summary>

   Model answer: money totals must be exact. Floating types store many decimals slightly inaccurately, so adding thousands of orders can drift by small amounts. Whole naira in an integer adds exactly; fractional money would use an exact decimal type.
   </details>

3. <!-- q: exact id="27d93018" answer="3" -->
   How many of the six seeded dishes have nutrition kcal strictly greater than 600?

   <details><summary>Answer</summary>

   3: Jollof rice at 640, Pounded yam and egusi at 780 and Suya platter at 610, each found by casting the extracted value before comparing.
   </details>

4. <!-- q: mcq id="d13a34a2" -->
   An order is inserted with fulfilment delivery and no address. What refuses it in the model?

   - [ ] Nothing; fulfilment defaults to pickup
   - [x] The named constraint `delivery_needs_address`
   - [ ] The foreign key to dishes
   - [ ] The quantity check

   <details><summary>Answer</summary>

   The named table constraint. Delivery needs the pickup side of its rule or a non-null address; with fulfilment set to delivery and the address empty, both sides fail. The exact refusal wording is queued for the live run.
   </details>

5. <!-- q: mcq id="f781711c" -->
   A colleague creates the orders table without naming an engine, on a server left at a legacy default. What silently breaks first?

   - [ ] The `AUTO_INCREMENT` ids
   - [x] Transactions and foreign-key enforcement, which are InnoDB behaviours
   - [ ] The utf8mb4 charset statement
   - [ ] The `CHECK` constraint names

   <details><summary>Answer</summary>

   The engine. Without InnoDB there are no transactions to roll back and foreign keys are declared but not enforced, so the schema looks identical while its rules evaporate.
   </details>

## Check your understanding: worked problems
<!-- bite: 3176c6e1-7f8a-4417-b930-616cbb779f73 -->

Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="17ded43a" answer="3" -->
   A menu adds a seventh dish tagged with rice, and no other dish changes. How many dishes now carry the rice tag in the model?

   <details><summary>Answer</summary>

   3. The lesson count is 2 of 6; adding one rice-tagged dish raises it by one, by the membership method from worked example 1.
   </details>

2. <!-- q: exact id="31eda69c" answer="4294967295" -->
   What is the largest value an `INT UNSIGNED` column can hold, from two to the power 32 minus one?

   <details><summary>Answer</summary>

   4294967295, the worked example 2 constant, against 2147483647 for the signed type.
   </details>

3. <!-- q: open id="b8b75648" -->
   A delivery date in the year 2050 must be stored. Which lesson type holds it, and which refuses it?

   <details><summary>Answer</summary>

   Model answer: `DATETIME` holds it, inside its year 1000 to 9999 range; `TIMESTAMP` refuses it, past its early 2038 ceiling, by the test in worked example 3.
   </details>

4. <!-- q: open id="5838ce71" -->
   After seeding, what is the next payments id in the model, and why is it not a promise on a busy server?

   <details><summary>Answer</summary>

   Model answer: 8, one past the 7 seeded payments, worked example 4 arithmetic. On a busy server refused and rolled-back inserts can consume counter values, so the next id is a modelling convenience, not a guarantee.
   </details>

## Practice: build the four tables
<!-- bite: e541b160-2103-4518-a19e-172b220cda8e -->

1. Create the four tables in sections 1 and 2, in order, and seed the rows described.
2. Run `SHOW CREATE TABLE dishes` and confirm the definition names InnoDB, utf8mb4 and your three check constraints.
3. Run the four JSON questions from section 4 and record each count against the modelled answers: rice tags 2, rice-and-party 1, kcal over 600 keeps 3, hot-spice customers 2.
4. Attempt the price of minus five naira, the delivery order with no address, and the order for dish 999. Record which named rule refuses each.

**Done when** your four tables hold 5, 6, 8 and 7 rows, your JSON answers match the modelled counts, and each bad write is refused by the constraint you named before you sent it.

## Before moving on
<!-- bite: 486ed46a-f182-44fe-b6d6-597eaa5ebae4 -->

You are ready for the next note when you can, without looking:

- state the four tables with their MySQL types and the engine on every one;
- say what utf8mb4, `AUTO_INCREMENT` and wall-clock `DATETIME` each buy and cost;
- name the rule that refuses each of the three bad writes.

**Recap:** modelling in MySQL is the same Mama Put schema wearing InnoDB clothes: `BIGINT UNSIGNED` auto-increment keys, whole-naira `INT` money, `TINYINT(1)` booleans, JSON for tags and nutrition, checked text statuses, and `DATETIME` wall-clock times by stated convention. The refusals are modelled here and queued for your live server to confirm by name.

**Previous:** [[databases/engines/mysql/01-installing-mysql-and-connecting|01 — Installing MySQL and Connecting]].

**Next:** [[databases/engines/mysql/03-querying|03 — Querying]]. The seeded tables answer the evening report, in MySQL's dialect.

## Related
<!-- bite: 3b9013d7-280b-4d80-903e-9f35e67c0151 -->

- Theory counterpart: [[databases/06-the-relational-model-1|06 — The Relational Model 1: Codd's Idea and Tables as Relations]].
- The PostgreSQL counterpart [[databases/engines/postgresql/02-modelling-the-data|02 — Modelling the Data]] builds the same four tables with identity columns, a native array and timezone-aware timestamps; compare the type choices side by side.
- Subject home: [[databases/engines/mysql/index|MySQL]].

## About this lesson
<!-- bite: 7d896102-5380-4549-88c9-23359528c700 -->

**Level:** Beginner. Part of the MySQL subject. Covers the four Mama Put tables in InnoDB form: `BIGINT UNSIGNED AUTO_INCREMENT` keys against identity columns, whole-naira `INT` money against decimals for fractional money, `TINYINT(1)` booleans, JSON tags and nutrition with MySQL containment and cast-before-compare extraction, checked-text statuses against `ENUM`, wall-clock `DATETIME(6)` against both the PostgreSQL subject's timezone-aware type and MySQL's own 2038-capped `TIMESTAMP`, utf8mb4 against the three-byte `utf8` trap, and named foreign-key and check constraints. Written-not-run: no MySQL image was available locally, so seed counts, JSON answers, integer maxima and date windows are asserted models from `scripts/diagrams/db_engines_mysql.py`, and constraint enforcement wording on the pinned `mysql:8` line is queued for the first live run. Folds sections 4, 5 and 10 of the former MySQL reference page, its SQL mode note from section 16.2, and the utf8, timestamp, engine and enum pitfalls from its section 20.
