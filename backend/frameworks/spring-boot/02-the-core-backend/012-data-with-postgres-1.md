---
id: 40aa4849-dcc9-45e9-bbc0-31075b69f9cd
---

# Data with PostgreSQL 1: Tables and Migrations

**A database is a program that stores your app's data safely on disk, so it survives restarts, and lets many requests read and change it at once without stepping on each other.**

## Before you start
<!-- bite: dac9873d-827c-47f9-88bd-0be9ce8aa700 -->

You should have the app from [[backend/frameworks/spring-boot/02-the-core-backend/011-errors-2|Errors and Structured Responses 2]]: one response shape, kinds in business words, and a problem for every failure. You should have Docker and the `postgres:17` image ready from [[backend/frameworks/spring-boot/01-getting-set-up/001-installing-and-setting-up-spring-boot|Installing and Setting Up Spring Boot]].

You should be able to read a simple SQL statement like `SELECT * FROM dishes WHERE id = 1`. If SQL is new, read the first lessons of [[databases/index|Databases]] alongside this one.

After this lesson you will be able to:

1. Start Postgres in a container and keep its password out of the code, through Boot's own settings mechanism.
2. Write tables as numbered Flyway migrations, with constraints the database itself enforces.
3. Run the migrations at app startup, prove they ran exactly once, and seed a development menu by hand.

## What a database is
<!-- bite: a94efb29-2576-41ae-abcc-746cfdbb524b -->

Mama Put API answers properly now, but everything lives in lists that vanish on every restart. So where should the menu and orders really live, and how do we build their tables the same way on every computer? PostgreSQL is one of the most trusted databases there is. Banks, governments and most of the startups you have heard of run on it.

This is part 1 of 3 on moving Mama Put into Postgres. Here we start the database and build its tables. Part 2 connects the app and writes a real repository; part 3 solves the last-plate race with a transaction.

## Where we stopped
<!-- bite: 7ca4bb0c-7030-4be6-96ef-e596328b8286 -->

Errors 2 ended with three problems:

1. **Everything vanishes on restart.** The lists live in memory. Mama's new ofada rice, every customer's order: gone.
2. **Only one copy of the app can run.** Two copies would each hold their own lists and disagree.
3. **The last plate problem.** Mama only cooks so much. Two customers order the last plate at the same moment; both checks see "yes"; both orders go through. One customer pays for food that does not exist.

A database solves all three. And because Structuring and Wiring put repositories behind interfaces, with profiles already chosen as the swap mechanism, the rest of the app barely notices the change.

## Think of it like this
<!-- bite: 3a2100bd-6a62-4833-8695-166bae575ccf -->

Up to now, Mama has been keeping her orders in her head. It works until she sleeps (restart), or until her sister helps at a second stand (two copies) and neither knows what the other sold.

So Mama gets a big notebook that stays at the shop: the database. Everyone writes in it, everyone reads from it. And she adds a rule for the last plate: you do not just *look* in the pot and then serve. You take the plate out of the pot and write the order down **in one movement**, and nobody else can touch that pot while you are doing it.

**Where the picture stops working.** A notebook can only be used by one person at a time. Postgres lets thousands of requests read and write at once, and only makes them wait when they touch the *same* row at the same moment.

## Terms used in this lesson
<!-- bite: b456e3a5-5e60-4a7f-b9c2-7d63d16fc2a2 -->

1. **Table**: This is a set of rows that all have the same columns, like a spreadsheet tab. We will have a `dishes` table and an `orders` table.
2. **Migration**: This is a file that changes the database's structure: create a table, add a column. Migrations are numbered and run in order, each exactly once on each database. They are how your laptop, a test database and production all end up with the same tables.
3. **Constraint**: This is a rule the database itself enforces, like "price must be positive" or "an order's dish must exist". It is the last line of defence if a bug gets past your code.
4. **Foreign key**: This is a column whose value must match a row in another table. `orders.dish_id` referencing `dishes.id` means an order cannot point at a dish that does not exist, and a dish with orders cannot be deleted out from under them.
5. **Connection string**: This is the address-like text that says where the database is and how to log in — host, port, database name, user, password. It carries a secret, so it never lives in committed code (Step 2).

## Choosing how the app talks to Postgres, out loud
<!-- bite: 2fbcb2d8-5027-4895-94c1-09071197051a -->

Java has more than one way to talk to Postgres, and Boot's shape picks for us just as surely as Flask's picked sync psycopg there. This subject's main track is **Spring JDBC**: the `spring-boot-starter-jdbc` starter, which brings a connection pool (HikariCP, auto-configured), a small template class for running SQL, and exception translation — plus the PostgreSQL driver itself, added separately because no starter bundles it. Argue it against the alternatives:

1. **Against raw JDBC.** Writing `DriverManager.getConnection(...)` by hand, closing every statement and result set yourself, is the layer Spring JDBC wraps. You would learn resource cleanup the hard way and still owe yourself pooling, parameter binding and exception translation — the three things the starter exists to provide. Raw JDBC remains underneath, and knowing its shape helps you read the template's errors; writing it directly at the door of a web app is buying pain for no lesson.
2. **Against JPA and an ORM now.** The Java persistence API (JPA) with Hibernate is Boot's other famous answer, and it gets its own lessons after the raw-SQL track (lesson 015 weighs the choice, and the optional lessons 015a to 015d build the alternatives). Using it *first* would hide exactly what this arc teaches: the SQL, the placeholders, the transaction boundaries. This subject is driver-first, the same rule the Express and Flask subjects follow: raw SQL on the main track, an ORM as a later detour swapped in behind the same repository interfaces.
3. **Within Spring JDBC, named parameters.** The template comes in two spellings: `JdbcTemplate` with `?` placeholders, and `NamedParameterJdbcTemplate` with `:name` binds. This subject uses the **named** spelling, because `WHERE id = :id` with a parameter map carrying `id` reads like the sentence it means, and a swapped pair of `?`s cannot silently exchange two amounts. The safety property is identical — values travel separately from SQL text either way (part 2 proves why that matters) — so the choice is about readability, stated so nobody wonders why the other spelling appears in code online.

## Choosing the migration runner, out loud
<!-- bite: 03db77c3-6641-4110-84e0-d325e6b1d186 -->

The sibling subjects hand-write a thirty-line runner: list the files, skip the recorded ones, apply each new file in a transaction. In Boot that runner would fight the framework — Boot already auto-configures **Flyway**, the migration tool, when it is on the classpath: it runs the numbered files at startup, records each in its own history table, and verifies order before applying anything. Hand-writing the runner here would mean disabling Boot's machinery to rebuild it worse. So this subject uses Flyway, and the vault's numbered-file discipline carries over unchanged: `V001__...`, `V002__...`, each file applied exactly once per database, never edited after it has run anywhere.

One numbering fact, stated because the sequence is this subject's own: lessons 001 to 006 started **no** migration numbering (there was no database to number against), so the sequence begins here, at the first two files below. Later lessons continue it; nothing earlier needs renumbering.

## Step 1: start Postgres
<!-- bite: 9ccfac18-ee33-4545-8a15-9b65ef6cb6b4 -->

```bash
docker run --name mama-put-db -d \
  -e POSTGRES_PASSWORD=mamaput -e POSTGRES_DB=mama_put \
  -p 5432:5432 postgres:17
```

(With Podman, write `podman` instead of `docker`; everything else is the same.) That starts Postgres in the background, with a database called `mama_put`, listening on port 5432. The image is the one Setting Up pulled and checked; pin `postgres:17` here exactly as there. In Production Config and Docker 3 the whole system starts with one compose command. For now, one container is enough.

## Step 2: keep the password out of the code, the Boot way
<!-- bite: 8496d5e0-2213-4155-a453-32cbc4183f6a -->

The app needs its connection string, and the password half of it must never be committed. Boot's settings mechanism is `application.properties` lines whose values can name environment variables, plus **relaxed binding**: Boot maps an environment variable like `SPRING_DATASOURCE_URL` onto the property `spring.datasource.url` automatically. Append to `src/main/resources/application.properties`:

```properties
spring.datasource.url=${DATABASE_URL:jdbc:postgresql://localhost:5432/mama_put}
spring.datasource.username=${POSTGRES_USER:postgres}
spring.datasource.password=${POSTGRES_PASSWORD:mamaput}
spring.datasource.hikari.maximum-pool-size=10
```

Read it as three settings and one pool size:

1. **The URL is in JDBC dialect.** Ours begins `jdbc:postgresql://` — the exact URL form the PostgreSQL JDBC driver wants. The sibling subjects use a `postgres://` URL because their drivers speak that dialect; copying theirs here would fail at startup. Same database, driver-specific spelling, pinned.
2. **Environment first, local defaults second.** `${DATABASE_URL:...}` means: take the environment variable if set, else the text after the colon. The defaults match the throwaway local container from Step 1 — that is their entire job. A real deployment sets the variables (`DATABASE_URL`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, or Boot's own `SPRING_DATASOURCE_URL` spellings, which relaxed binding maps onto the same properties) and the committed defaults never apply. Committing a *real* password as a default would be the disaster; these match a container on your laptop that holds only lunch orders.
3. **The pool size is stated, not defaulted into.** `maximum-pool-size=10` caps this process at ten connections; part 2 argues the number. Writing it here means the cap is a decision in a file a reader opens, which is the whole spirit of Step 2.

One Boot honesty note, Flask-shaped in reverse: **Boot does not read a `.env` file by itself.** The sibling subjects load one with their runtimes; here, environment means the shell's environment. For local runs, export before starting Maven:

```bash
export POSTGRES_PASSWORD=mamaput
```

Or create `.env.example` at the project root documenting the three variable names with fake values, committed like the siblings', so teammates know what to fill in — Boot will ignore the file, and the example exists for humans. (Production Config 1 replaces this whole story with checked settings and secrets done properly.)

## Step 3: the tables, as migrations
<!-- bite: 8fce7bde-e8ad-4bf1-820e-ad3fbacc0a47 -->

Add the three dependencies to `pom.xml` first — the JDBC starter, the driver it does not bundle, and Flyway:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-jdbc</artifactId>
</dependency>
<dependency>
    <groupId>org.postgresql</groupId>
    <artifactId>postgresql</artifactId>
    <scope>runtime</scope>
</dependency>
<dependency>
    <groupId>org.flywaydb</groupId>
    <artifactId>flyway-core</artifactId>
</dependency>
<dependency>
    <groupId>org.flywaydb</groupId>
    <artifactId>flyway-database-postgresql</artifactId>
</dependency>
```

The driver is `runtime` scope: needed to run, managed in version by the Boot parent like everything else. The two Flyway blocks are Boot's idiomatic pair — the engine plus its PostgreSQL module — and the exact module coordinates on the pinned Boot line are a live check for this batch, because Flyway's packaging changed across major versions; if your resolve disagrees, the live list is where the correction belongs.

Now the files. Flyway reads `src/main/resources/db/migration/` by default, in version order. `V001__create_dishes.sql`:

```sql
CREATE TABLE dishes (
  id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name          text    NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
  price_naira   integer NOT NULL CHECK (price_naira > 0),
  available     boolean NOT NULL DEFAULT true,
  portions_left integer NOT NULL DEFAULT 0 CHECK (portions_left >= 0),
  created_at    timestamptz NOT NULL DEFAULT now()
);
```

`V002__create_orders.sql`:

```sql
CREATE TABLE orders (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  dish_id     bigint  NOT NULL REFERENCES dishes (id),
  quantity    integer NOT NULL CHECK (quantity BETWEEN 1 AND 20),
  total_naira integer NOT NULL CHECK (total_naira > 0),
  status      text    NOT NULL DEFAULT 'pending'
              CHECK (status IN ('pending', 'ready', 'collected')),
  created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX orders_dish_id_idx ON orders (dish_id);
```

Slow down for five things:

1. **`GENERATED ALWAYS AS IDENTITY`**: Postgres picks the next `id` itself — 1, 2, 3. No more `nextId++` in a repository, and no two app copies can ever mint the same id.
2. **`portions_left`** is new. It is the pot: how many plates Mama has left. It can never go below zero, because of the `CHECK`. Part 2 adds it to the `Dish` record; the column arrives first, here.
3. **The `CHECK`s repeat rules from the validation door and the services.** That is on purpose. The door gives the client a nice 400; the database is the guard of last resort — if a bug ever skips the service, the database still refuses a negative price or a 21-plate quantity.
4. **`REFERENCES dishes (id)`** is the foreign key: an order cannot point at a dish that does not exist, and a dish with orders cannot be deleted beneath them. (Part 2 turns that refusal into a polite 409 instead of a raw error.)
5. **Names are `snake_case` in the database** (`price_naira`, `portions_left`) and `camelCase` in Java (`priceNaira`, `portionsLeft`). That is normal on both sides; the repository translates, next lesson. And `created_at` exists from day one — `timestamptz` is Postgres's timestamp-with-zone type, defaulting to insertion time — even though no record carries it yet. Columns can precede their Java fields; deleting one later is the expensive direction.

## Step 4: run it, prove it, seed it
<!-- bite: b2e00d62-3346-48cb-b7e8-69fe47224eae -->

Start the app:

```bash
./mvnw spring-boot:run
```

Flyway runs during startup, before the first request. You should see it validate and apply the two migrations and log success for each — the exact log wording is Flyway's, and yours may differ by line; the shape to look for is "2 migrations applied" (or, on a later start, "0 migrations" / schema up to date). Then prove it from the database side, with the client ritual worth memorising:

```bash
docker exec -it mama-put-db psql -U postgres -d mama_put
```

```text
\d dishes
                                               Table "public.dishes"
      Column      |           Type           | Collation | Nullable | Default
------------------+--------------------------+-----------+----------+---------
 id               | bigint                   | not null   |          | generated always as identity
 name             | text                     | not null   |
 price_naira      | integer                  | not null   |
 available        | boolean                  | not null   | true
 portions_left    | integer                  | not null   | 0
 created_at       | timestamp with time zone | not null   | now()

SELECT version, description, success FROM flyway_schema_history ORDER BY installed_rank;
 version |    description     | success
---------+--------------------+---------
 1       | create dishes      | t
 2       | create orders      | t
```

Stop the app and start it again. Predict before you look: Flyway finds both versions in its history table and applies nothing. That second no-op start is the whole migration contract working — **never edit a migration that has already run anywhere else.** To change a table, write the next numbered file. Editing `V001` would leave your database and a teammate's silently different, with no record of why.

The app still reads its in-memory lists, so the database menu and the served menu are two separate copies until part 2's swap — said plainly, because it surprises for exactly one restart. Seed the database menu for looking at, with a guarded insert at the project root, `seed.sql`:

```sql
INSERT INTO dishes (name, price_naira, available, portions_left)
SELECT * FROM (VALUES
  ('Jollof rice', 1500, true, 40),
  ('Beans and plantain', 1200, true, 25),
  ('Pounded yam and egusi', 2500, false, 0)
) AS v(name, price_naira, available, portions_left)
WHERE NOT EXISTS (SELECT 1 FROM dishes);
```

Run it by hand against the development container:

```bash
docker exec -i mama-put-db psql -U postgres -d mama_put < seed.sql
SELECT id, name, price_naira, portions_left FROM dishes ORDER BY id;
```

Three rows, ids 1 to 3 — the same menu the in-memory list seeds, now with portions. Run the seed twice: the `WHERE NOT EXISTS` guard inserts nothing the second time. This file is a development ritual, **not** a migration: production seeding, if it ever happens, is an operations decision for the production arc, and Flyway files must never carry data that only some environments want.

## Seeing the migration runner
<!-- bite: f5cbaef6-3f7c-4d99-aa08-b3f60c7ab365 -->

Here is what Flyway does on a database that already has versions 1 and 2 recorded, when version 3 arrives.

![Flyway at startup lists the numbered migration files, skips the ones its history table already records, runs each new file in name order and records it, and a later start with nothing new applies nothing at all.](../../../images/sb2-migrations.svg)

## The SQL in this lesson
<!-- bite: 8f9168cb-6ea0-4410-8ecf-2032faf6b73e -->

1. **`bigint GENERATED ALWAYS AS IDENTITY`**: `bigint` is Postgres's 64-bit integer — the column type behind Java `long` ids. `ALWAYS` means even an explicit id in an insert is refused; the sequence owns the values. (The sibling Express subject must hand these ids to JavaScript as text, because its numbers cannot hold every `bigint`; Java `long` holds them natively, which is why our JSON ids are numbers.)
2. **`CHECK (length(name) BETWEEN 1 AND 80)`**: A row-level rule evaluated on every write. Note it is a *database* rule — the door's `@NotBlank @Size(max = 80)` gives the client the friendly version of the same sentence.
3. **`timestamptz NOT NULL DEFAULT now()`**: `now()` is the transaction's start time in Postgres. When part 2 maps rows, this column reads back as a Java `OffsetDateTime` — the type that carries an offset like `+01:00`; no record consumes it yet.
4. **`CREATE INDEX orders_dish_id_idx`**: The foreign key column gets an index, because "which orders point at this dish?" is the question the delete refusal — and later, order listings per dish — will ask. Indexes are taught properly in the Indexes arc; this one is table hygiene from day one.
5. **`installed_rank` in the history table**: Flyway's own bookkeeping column: 1 for `V001`, 2 for `V002`, in application order. Your `SELECT` above is the ritual that proves a database's shape without guessing.

## Common pitfalls
<!-- bite: c315bd39-4a26-48b3-ae4f-acd59baba657 -->

1. **Editing an applied migration.** Write the next numbered file. An edited `V001` is skipped everywhere it already ran, so databases drift with no record of why.
2. **Committing a real password as a default.** The committed defaults match a local throwaway container and nothing else. Real credentials arrive by environment in any deployment, or they end up in git history forever — and deleting the file afterwards does not un-commit it.
3. **Expecting Boot to load `.env`.** It does not. Values come from the real environment (export, container config, compose); `.env.example` documents names for humans and is ignored by the app.
4. **Forgetting the driver.** `spring-boot-starter-jdbc` brings the pool and the templates, not the PostgreSQL driver. Without the runtime driver dependency, startup fails loudly when the pool asks for a driver class that is not there — loud, at least.
5. **Seeding by migration.** Data that only development wants does not belong in `V003`. Migrations build structure identically everywhere; seeds are rituals per environment.
6. **Confusing the two menus during this lesson.** Until part 2's profile swap, the app serves its lists and the database holds its seeded rows, independently. Curl results reflect the lists — predict accordingly.

## Check your understanding
<!-- bite: b49fb723-3672-4f11-a396-b7b6c2796d44 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7c016962" -->
   The history table records `V001` and `V002`. You add `V003__add_dish_description.sql` and restart. What happens?

   - [x] Only `V003` runs, then Flyway records it; a further restart applies nothing
   - [ ] All three run again, in order
   - [ ] Nothing runs, because the schema exists
   - [ ] Flyway rebuilds the tables from all three files

   <details><summary>Answer</summary>

   Flyway applies exactly the unrecorded versions, in order, each recorded as it lands. The second start is a no-op — that idempotence is the migration contract.

   </details>

2. <!-- q: open id="849962d7" -->
   A teammate wants a `description` column and edits `V001__create_dishes.sql` instead of writing the next migration. What goes wrong on every database that already ran `V001`?

   <details><summary>Answer</summary>

   Nothing — and that is the problem. `V001` already ran there, so Flyway skips it: the column never appears, no error is raised, and databases quietly disagree about the schema with no record of why. The fix is a new numbered file.

   </details>

3. <!-- q: mcq id="433d470f" -->
   `price_naira` carries `CHECK (price_naira > 0)`, and the validation door also refuses a price of 0. Why keep both?

   - [x] The door gives the client a clear 400; the CHECK still holds if a bug or script ever skips the service
   - [ ] The CHECK is faster than Bean Validation
   - [ ] Postgres refuses any INSERT into a table without CHECKs
   - [ ] Bean Validation cannot check numbers

   <details><summary>Answer</summary>

   Two layers, two jobs: the door speaks to clients, the database guards the data itself. The last-plate quantity check in `orders` (`BETWEEN 1 AND 20`) is the same belt over the service's suspenders.

   </details>

4. <!-- q: exact id="d58e7080" answer="0" -->
   `orders.dish_id` references `dishes`. Dish 1 has an order row. `DELETE FROM dishes WHERE id = 1` — how many rows does it delete?

   <details><summary>Answer</summary>

   `0`. The statement fails on the foreign key and deletes nothing — the dish-with-orders refusal part 2 turns into a polite 409.

   </details>

5. <!-- q: mcq id="51c4c2bb" -->
   In production you set the environment variable `SPRING_DATASOURCE_URL`. What fills `spring.datasource.url`?

   - [x] That variable's value, by relaxed binding — it overrides the property line
   - [ ] The committed default, because properties always beat environment
   - [ ] Nothing; Boot ignores environment variables for datasource settings
   - [ ] The value of `DATABASE_URL`, which the variable overwrites in the shell

   <details><summary>Answer</summary>

   Relaxed binding maps `SPRING_DATASOURCE_URL` onto `spring.datasource.url` and environment wins over the properties file. The `${DATABASE_URL:...}` placeholder in the file is the other, explicit route to the same property — both are named in Step 2 so either spelling in ops notes is recognised.

   </details>

6. <!-- q: gap id="2f452b14" answers="history" -->
   Flyway records applied migrations in its own table, `flyway_schema___`, which your `SELECT` ritual reads to prove a database's shape.

   <details><summary>Answer</summary>

   `flyway_schema_history`. Version, description, installed rank and success flag — the four columns worth knowing by sight.

   </details>

7. <!-- q: mcq id="0b70b0fa" -->
   You run `seed.sql` twice against the development container. The dishes count afterwards is?

   - [x] 3 — the `WHERE NOT EXISTS` guard inserts nothing the second time
   - [ ] 6 — one menu per run
   - [ ] 0 — the second run clears and reseeds
   - [ ] An error, because the primary keys collide

   <details><summary>Answer</summary>

   The guard makes the seed a ritual you can repeat: first run inserts three rows, second run inserts zero. (On a fresh database the identity column still starts at 1; the guard is about rows, not the sequence.)

   </details>

8. <!-- q: open id="79d8303a" -->
   Why does this subject run migrations with Flyway instead of the hand-written thirty-line runner its siblings use?

   <details><summary>Answer</summary>

   Boot auto-configures Flyway at startup — history table, ordering checks and application included — so a hand-written runner would mean disabling framework machinery to rebuild it worse, in a second place the reader must audit. The discipline the siblings teach (numbered files, apply-once, never edit) is identical; only the executor is the framework's.

   </details>

## Practice
<!-- bite: 07b5dcef-2fb6-491a-8c70-0a8e0eb37237 -->

1. Write `src/main/resources/db/migration/V003__add_dish_description.sql`:

```sql
ALTER TABLE dishes ADD COLUMN description text
  CHECK (length(description) <= 300);
```

Restart the app twice, predicting which run applies `V003` and which applies nothing. Then `SELECT version, description FROM flyway_schema_history ORDER BY installed_rank;` in psql — three rows now.

2. In psql, run `\d dishes` and find: the identity column, the `portions_left` check, and your new `description`. Insert a row violating the price check (`INSERT INTO dishes (name, price_naira) VALUES ('Free suya', 0);`) and read the error Postgres gives you.

**Done when** the first restart applies only `V003`, the second applies nothing, the history shows three successful rows, and the bad insert is refused by the database itself.

## Your project so far
<!-- bite: a1c73511-469a-4cfb-b4d3-65c4799cb809 -->

```text
mama-put/
├── seed.sql                              ← NEW: guarded dev seed (not a migration)
├── pom.xml                               ← + starter-jdbc, postgresql driver, Flyway ×2
└── src/
    ├── main/
    │   ├── java/com/mamaput/mamaput/     ← unchanged: still serving in-memory lists
    │   └── resources/
    │       ├── application.properties   ← + datasource (env-backed) and pool size 10
    │       └── db/migration/
    │           ├── V001__create_dishes.sql    ← NEW
    │           ├── V002__create_orders.sql    ← NEW (V003 is Practice)
    │           └── V003__add_dish_description.sql  ← from Practice
    └── test/                             ← unchanged
```

The tables exist, hold Mama's seeded menu, and rebuild identically on any machine. The app ignores them still. Connecting it — pool, row mapping, one profile swap — is part 2.

## Before moving on
<!-- bite: be5038a1-4025-46c2-af94-a5cf93556c76 -->

Postgres is running in its container, its tables are built by numbered migrations, the password stays out of committed code, and a restart proves the contract by doing nothing. What remains is the seam the whole arc has been preparing: the same repository interfaces, the other implementation.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2: The Pool and a Real Repository]]. Hikari's pool under the templates, the menu repository on Postgres behind the same interface, row mapping, and why placeholders make SQL injection impossible — switched on with one profile.

## Related
<!-- bite: 3f7953dc-84e7-4c9a-8ef4-336bf02661bd -->

- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]] — what changes when the table is big and busy
- [[databases/index|Databases]] — how Postgres works inside
- [[backend/frameworks/spring-boot/02-the-core-backend/011-errors-2|Previous: Errors and Structured Responses 2]]

## About this lesson
<!-- bite: 9c2beb83-8cf9-4e40-beeb-34446ea8302a -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1: Tables and Migrations]] in Spring idiom (Spring JDBC and Flyway chosen aloud over raw JDBC, an ORM-now, and a hand-written runner; env-backed datasource settings with relaxed binding instead of a loaded `.env`), against the problem-shaped state Errors 2 created, and not run as a whole. The SQL printed here was syntax-checked while writing against the locally present `postgres:16-alpine` image as labelled scratch (both migrations apply, the guarded seed inserts 3 then 0, the foreign-key delete is refused with state 23503) — lessons pin `postgres:17`, which was not present and was not pulled; Maven, Flyway's startup behaviour and module coordinates on the pinned Boot line, relaxed-binding overrides, and psql ritual outputs are not observed and are on this batch's live-check list.
- **Level:** Intermediate. Lesson 12, part 1 of 3 on PostgreSQL, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers the Spring JDBC and Flyway decisions argued aloud, Postgres in a container, env-backed datasource configuration, tables with constraints and a foreign key as numbered migrations starting at `V001`, startup application and history-table proof, and a guarded development seed.
