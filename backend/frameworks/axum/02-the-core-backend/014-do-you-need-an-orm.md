---
id: 6f435f17-b0e3-4d19-91a2-d23c58af2807
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 1f0b1d00-fdc4-49fe-8e77-ef7e88ad33e1 -->

You should have finished [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] and [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: tables, a pool, hand-written stores, a transaction and the last-plate race all working.

The main track continues at Transactions and Isolation 1 (015) with the sqlx stores you already have. The optional lessons after this one (014a–014d) build the alternatives. Take them in any order or skip them; each one starts from where [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]] left you.

After this lesson you will be able to:

1. Place sqlx, Diesel and SeaORM on the spectrum from "you write every query" to "the library writes the SQL".
2. Name the signals that say a team should switch, and the signals that say it should stay.
3. Describe the hybrid pattern production teams actually use: ORM for the plain work, raw SQL for the queries that matter.
4. Say exactly what does not change when you switch: the store traits, the services, the tests, and one line in `main`.

## What an ORM is
<!-- bite: 5dbb4ffb-3e54-4682-9096-66eaeca4922c -->

You now have stores that write their own SQL by hand, checked by the compiler. But why not let a library write it for you? Meet the ORM — and choosing one on purpose. Instead of `SELECT id, name, price_naira, ... FROM dishes WHERE id = $1` and mapping `price_naira` to `priceNaira` yourself, you ask for a dish model and the ORM builds the query, runs it and hands you the model.

Think of it like washing plates. Right now Mama Put washes every plate by hand: that is sqlx, and you have seen every corner of every plate. A typed query builder hands you a better sponge but you still wash. An ORM is a dishwasher: you load it, press start, and clean plates come out — but you do not see inside while it runs, and anything awkward (a huge pan, a delicate glass) may need hand-washing anyway. Where the picture stops working: a dishwasher either cleans a plate or it doesn't, but an ORM sending the *wrong* queries still returns correct-looking results while quietly doing 501 trips to the database. You have to watch it work — with its query log on — at least while you learn.

## Where we stopped
<!-- bite: 0427c149-c05f-4abb-8225-805804bed897 -->

[[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Lesson 013]] left the Mama Put API on Postgres: a `PgPool`, two hand-written stores behind the `MenuStore` and `OrderStore` traits, a transaction that takes portions and writes the order, and the last plate going to exactly one customer. Everything above the stores — services, handlers, tests with real databases — never learned that Postgres exists. Hold on to that. It is the whole reason an ORM detour is cheap from here. [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] already ended with this question in one paragraph; this lesson answers it, and the four optional ones after it build the answer.

## Terms used in this lesson
<!-- bite: 411a8b53-9716-477b-b2c7-b462a6f35162 -->

1. **ORM**: This is a library that writes SQL for you from your types and maps rows to objects and back. SeaORM is an ORM this way. This arc builds it in 014a–014b.
2. **Query builder**: This is a library that helps you build SQL in code — typed, composable, parameterised — but you still decide every query. Diesel is a query builder with a schema. There are no models to save themselves and no generated client; the SQL is still yours, spelled in Rust. This arc builds it in 014c–014d.
3. **Entity**: This is SeaORM's description of one table: a `Model` struct (one row), a `Column` enum (every column you can filter or update by) and an `ActiveModel` (one row you are about to insert or change, where each field is `Set` or `NotSet`). SeaORM can generate entities from a live database with `sea-orm-cli`, or you write them by hand, as 014a does.
4. **Escape hatch**: This is the raw-SQL door every serious ORM or builder keeps: a way to run your own parameterised SQL where the library's way is awkward or wrong. SeaORM has `raw_sql!` and `Statement`; Diesel has `diesel::sql_query` with `.bind()`. Production code uses it regularly, not reluctantly.

## Seeing the spectrum
<!-- bite: 184d4992-522a-440d-9a0b-af8048977ff2 -->

Three ways to reach the same Postgres, from writing everything yourself to letting an entity layer write the SQL.

![Three ways to reach Postgres from Axum: sqlx, where you write every query and the compiler checks it; Diesel, typed queries in Rust over schema.rs, run async with diesel-async; and SeaORM, entities and ActiveModels over its own sqlx pool where the library writes the SQL](../../../images/ax-orm-spectrum.svg)

## What an ORM buys you
<!-- bite: 47f3c554-bc6e-4386-9520-e2073e99e72d -->

Be honest about the wins, because they are real:

1. **No row mapping, no hand-built SQL strings.** The `COALESCE` patch query and the row mapping from [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] — the fiddliest code in the project — are exactly what an ORM does for you.
2. **Queries checked against your types.** Rename a column in an entity or in `schema.rs` and the compiler finds every query that talked about it. With hand-written SQL, sqlx already checks the other direction: it asks the real database at compile time whether `price_naira` exists. That is sqlx's bargain, and an ORM has to beat it, not just match it.
3. **Relations in one call.** "Orders with their dishes" is a join you must write (and assemble) by hand today; SeaORM's `find_with_related` and Diesel's join DSL ask for it directly — and batch it, if you ask properly. The N+1 lesson ([[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]) is what happens when you don't.
4. **One place describes the database.** Change the entity or `schema.rs`, and the queries follow. (Whether that place also owns your migrations is a decision, below — it does not come free.)
5. **A consistent shape for a team.** Twenty stores written by twenty people all look alike, which matters more as the team grows.

## What it costs you
<!-- bite: b7688b92-e8d6-482c-b456-a9fe4fcc971b -->

1. **SQL you didn't write and can't easily see.** The queries that matter most here — the guarded `UPDATE` from [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]], a careful join, anything that must use an index — are exactly where generated SQL gets in the way. The fix is its query log (good) and its escape hatch (also good, but now you maintain two styles).
2. **N+1 with a smile.** `order.dish().await` in a loop reads beautifully and sends a query per order. ORMs make the expensive thing the easy thing; production teams turn the query log on in development and count.
3. **Magic that fights back.** Updates that silently ignore unset fields, defaults applied somewhere you didn't expect, errors translated into codes you must learn (a SeaORM `DbErr`, a Diesel error wrapping the Postgres code `23503`…). Every ORM has a list of these; the skill is knowing yours.
4. **Lock-in, Rust-flavoured.** Your schema now lives in entity structs or in `schema.rs`, your queries in their builders. Leaving means rewriting every store — the same stores you were trying to save work in. Diesel adds one more twist: its heart is synchronous, so in a Tokio app you either take the `diesel-async` companion crate (014c does) or run blocking calls on a blocking thread. sqlx and SeaORM are async all the way down; SeaORM even runs on its own sqlx pool under its `DatabaseConnection`.
5. **A second migration history.** Mama Put already migrated with sqlx's runner ([[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|lesson 011]]) and embeds those files with `sqlx::migrate!()`. Adopting an ORM's migrations without a plan gives you two histories describing one database. Pick one owner deliberately — these detours keep sqlx's migrations and say so out loud.

## The three choices, in plain words
<!-- bite: 347ecb80-a19b-4a6f-81c9-d073d9907467 -->

**Staying on sqlx** is not a failure mode. It is what [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|lesson 011]]–[[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]] built, it is still common in production Rust, and for an API with a handful of stores it is usually the right amount of machinery. You keep full sight of every query, and the compiler checks each one against the real schema — a safety many ORMs in other languages cannot offer at all.

**Diesel**, with its `diesel-async` companion for Tokio apps, keeps your SQL but types it in Rust. Tables are `table!` declarations in `schema.rs`; queries look like the relational algebra (`dishes.filter(...).select(...)`), and the compiler checks column names and types against that declaration — but nothing checks them against the live database the way `query_as!` does, so `schema.rs` and your migrations must be kept agreeing by you. No relations magic, no generated client, no migration ownership unless you take `diesel_migrations` too. `014c–014d` build it.

**SeaORM** is the fuller ORM: you describe each table as an entity, and call methods like `dish::Entity::find_by_id(id).one(db).await?` or insert an `ActiveModel`. It has the most tooling around it (entity generation from a live database, migrations, a query log), runs async on a sqlx pool it owns, and has the most magic. `014a–014b` build it.

You will also meet **rusqlite** and hand-rolled `tokio-postgres` code in older Rust services — the first is SQLite-only and synchronous, the second is sqlx without the compile-time checks. Recognise them; this subject's main track stays on sqlx.

## When teams switch, and when they stay
<!-- bite: f213324a-fda0-49cf-a50d-4030a93e8992 -->

Switch when the signals pile up: stores are mostly the same mapping-and-CRUD dance repeated; hand-built SQL keeps breaking (a forgotten placeholder, a leaked column name); schema changes are frequent and you want them checked in one place; new joiners need one consistent way to ask for data.

Stay when the schema is small, the queries are few and special, your hot paths are exactly the ones an ORM makes awkward, or the team reads SQL better than it reads the ORM. "We haven't felt the pain yet" is a complete reason. That is why the main track of this subject stays on sqlx: you are meant to feel both sides.

## What production actually looks like
<!-- bite: 9aefad5a-5998-4a04-9d81-544c289869d3 -->

Almost never ORM *or* raw SQL. It is ORM for the plain work — create, read by id, list, simple update — and the escape hatch for the rest: the guarded update, the report aggregation, the query that must be one specific join. The store trait is what makes this livable: the service calls `place_taking_portions`, and inside that one method the team can drop to raw SQL without touching anything above.

Two habits separate teams who get value from an ORM from teams who get bitten: the query log **on** in development (a page printing hundreds of lines is the N+1 warning), and migrations treated as code — reviewed SQL, applied by one tool, never "sync the schema at startup" against a production database.

## Choosing, on one page
<!-- bite: 9875ff54-092b-4cf2-b38b-92206264c71a -->

| | sqlx (now) | Diesel + diesel-async | SeaORM |
|---|---|---|---|
| You write | every query, checked against the live database | typed queries over `schema.rs` | method calls on entities |
| Schema lives in | SQL migrations; structs must match | `table!` declarations you maintain | entity `Model` structs (hand-written or generated) |
| Migrations | sqlx's runner ([[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1\|lesson 011]]) | yours, unless you adopt `diesel_migrations` | yours, unless you adopt `sea-orm-migration` |
| Relations | joins you write | joins you write in the DSL | `find_with_related`, `load_many` |
| Escape hatch | it is all escape hatch | `sql_query(...).bind(...)` | `raw_sql!`, `Statement::from_sql_and_values` |
| Async, in Tokio | yes, native | via the diesel-async companion | yes, on its own sqlx pool |

## Common mistakes
<!-- bite: 040e5b03-bb2a-470f-aa9b-414982f94f7a -->

1. **Adopting an ORM before feeling any pain.** You cannot judge generated SQL you have never had to write. Finish [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]] first — which you have.
2. **Letting ORM types leak past the store.** If a service can see an entity `Model` or a `DishRow`, the trait stopped protecting you. Map at the boundary, as `to_dish` does in 014a.
3. **Building raw SQL by string pasting inside the escape hatch.** SeaORM's `raw_sql!` and Diesel's `.bind()` still parameterise for you; `format!`-ing a customer's text into the statement rebuilds the SQL injection from [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|lesson 012]] inside your shiny new ORM.
4. **Two migration histories.** Decide who owns the schema from now on — sqlx's runner or the ORM's tool — and say so in the project. The next four lessons show both, on tables that already exist, and keep sqlx's.
5. **Believing the ORM prevents N+1.** It prevents *writing* the join by hand. Counting the queries is still your job ([[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]).

## Check your understanding
<!-- bite: d590f95b-df23-4d42-a2f5-86c623ffb205 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4eca17e1" -->
   Put these in order, from "you write every SQL statement" to "the library writes the SQL": sqlx, Diesel, SeaORM.

   - [x] sqlx, Diesel, SeaORM
   - [ ] SeaORM, Diesel, sqlx
   - [ ] Diesel, sqlx, SeaORM
   - [ ] sqlx, SeaORM, Diesel

   <details><summary>Answer</summary>

   sqlx — you write every query, and the compiler checks it against the live database. Diesel — you still build every query, but typed in Rust over `schema.rs`. SeaORM — you call methods on entities and it writes the SQL.

   </details>

2. <!-- q: mcq id="2df39654" -->
   Which is the production pattern for a guarded `UPDATE` like the last-plate one, in a SeaORM codebase?

   - [ ] Rewrite it as read-check-write in application code, it's clearer
   - [x] Use the ORM where it can express it, and drop to raw SQL with the exact statement where it can't
   - [ ] Format the values into the SQL string so the ORM can't parameterise it wrongly
   - [ ] Give up the guard and lock the whole table in a transaction instead

   <details><summary>Answer</summary>

   The hybrid: ORM for plain work, the escape hatch for the queries that matter. And the escape hatches here (`raw_sql!`, Diesel's `.bind()`) still parameterise — pasting values in is the injection from [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|lesson 012]].

   </details>

3. <!-- q: open id="9b9eefe5" -->
   A teammate says: "We only have two stores. Let's adopt SeaORM now so we never have to think about SQL." Give the honest two-sided answer.

   <details><summary>Answer</summary>

   The ORM would delete your row mapping and hand-built patch queries and check queries against your entities — real wins. But with two stores you can see every query today, the guarded update and any report query will fight the ORM anyway, and you take on a second pool, a second migration question and lock-in before the repetition exists to pay for them. "We haven't felt the pain yet" is a complete reason to stay.

   </details>

4. <!-- q: gap id="00e4a804" answers="query log" -->
   The habit that catches an ORM's N+1 in development is keeping its ___ on, so a page that prints hundreds of query lines warns you before production does.

   <details><summary>Answer</summary>

   The query log (SeaORM's `debug-print`, or sqlx's own logging under it). Count the queries a page sends; `find_with_related`/`load_many` batching turns 501 into 1 or 2.

   </details>

5. <!-- q: open id="7044e665" -->
   After switching a store to SeaORM, which parts of Mama Put must not change, and why?

   <details><summary>Answer</summary>

   The `MenuStore` and `OrderStore` traits, the services and handlers above them, and the tests using real databases. The swap happens inside the store implementation and a few lines in `main` — that is the interface from Structuring an Axum Service paying off, and it only holds if entity types are mapped at the boundary, as `to_dish` does.

   </details>

## Practice
<!-- bite: 24b679a2-001c-4642-aa56-f4a6dbc12980 -->

Audit your own sqlx stores before choosing anything:

1. List every store method in `src/menu/store.rs` and `src/orders/store.rs`. Mark each one: plain CRUD, or special (the guarded update, the `COALESCE` patch, the status change in SQL).
2. For the plain ones, write down what hand-work an ORM would delete — the mapping, the string-building, the placeholder counting.
3. Decide, per method, where your hybrid line would sit: ORM here, raw SQL there. One line each, with a reason.

**Done when** the list exists, every method has a mark and a reason, and you can point at the methods you would never hand to an ORM unguarded.

## Before moving on
<!-- bite: ef2e4ddd-fb35-48eb-9d37-fa3c8a88d053 -->

You have a spectrum, switch/stay signals, and the hybrid picture. The four optional lessons after this one prove the "what does not change" claim twice, first with SeaORM (014a–014b), then with Diesel (014c–014d) — each behind the same store traits, each forced to face the last plate.

**Next:** [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]]. **Optional detour, anytime:** [[backend/frameworks/axum/02-the-core-backend/014a-seaorm-1-the-menu-store|Optional 014a: SeaORM 1]].

## Related
<!-- bite: f79503bc-0ce1-428d-b3ae-7da64bda776f -->

- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: the count that decides whether the easy ORM code is fast enough
- [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: the hand-written stores the optional lessons swap behind their traits
- [[backend/frameworks/express/02-the-core-backend/014-do-you-need-an-orm|The same lesson in Express]]: Prisma and Drizzle behind `pg` repositories
- [[backend/frameworks/net-http/02-the-core-backend/014-do-you-need-an-orm|The same lesson in net/http]]: GORM and sqlc behind pgx stores

## About this lesson
<!-- bite: 4dde1ae1-2777-4b31-a69b-7b86ffda1029 -->

- **Not run yet:** written on 2026-12-12 without executing code (this lesson changes no code; the Practice audit is the learner's to run). Follow the optional arc in your Mama Put project, fix whatever the run shows in the lessons, then delete this line.
- **Level:** Intermediate. Part of [[backend/frameworks/axum/index|Axum]], taken after Data with PostgreSQL 3 (013); the optional [[backend/frameworks/axum/02-the-core-backend/014a-seaorm-1-the-menu-store|lesson 014a]]–[[backend/frameworks/axum/02-the-core-backend/014d-diesel-2-orders-joins-and-raw-sql|lesson 014d]] fork after it, and the main track continues at 015 with the sqlx stores. Written against the sqlx 0.9 and PostgreSQL 18 setup of [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|lesson 011]]–[[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]. Library versions for the following lessons — SeaORM 2.0, Diesel 2.4 with diesel-async 0.10 — are pinned in their own "About this lesson" sections; check your installed versions against their docs if a name has moved.
