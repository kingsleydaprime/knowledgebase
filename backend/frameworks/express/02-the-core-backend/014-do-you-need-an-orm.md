---
id: 2d7aa2c0-c996-4d40-8410-738398195b12
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 2de9286e-2127-4dc0-9cc3-6fa568bbcedb -->

You should have finished [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] and [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: tables, a pool, hand-written repositories, a transaction and the last-plate race all working.

The main track continues at Transactions and Isolation 1 (015) with the `pg` repositories you already have. The optional lessons after this one (014a–014d) build the alternatives. Take them in any order or skip them; each one starts from where [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]] left you.

After this lesson you will be able to:

1. Place `pg`, Kysely, Drizzle and Prisma on the spectrum from "you write every query" to "the client writes the SQL".
2. Name the signals that say a team should switch, and the signals that say it should stay.
3. Describe the hybrid pattern production teams actually use: ORM for the plain work, raw SQL for the queries that matter.
4. Say exactly what does not change when you switch: the repository types, the services, the tests, and one line in `server.ts`.

## What an ORM is
<!-- bite: 19b7451f-8338-48b0-8d09-2ed0ce2c1179 -->

You now have repositories that write their own SQL by hand. But why not let a library write it for you? Meet the ORM — and choosing one on purpose. Instead of `SELECT * FROM dishes WHERE id = $1` and mapping `price_naira` to `priceNaira` yourself, you ask for a dish object and the ORM builds the query, runs it and hands you the object.

Think of it like washing plates. Right now Mama Put washes every plate by hand: that is `pg`, and you have seen every corner of every plate. A query builder hands you a better sponge but you still wash. An ORM is a dishwasher: you load it, press start, and clean plates come out — but you do not see inside while it runs, and anything awkward (a huge pan, a delicate glass) may need hand-washing anyway. Where the picture stops working: a dishwasher either cleans a plate or it doesn't, but an ORM sending the *wrong* queries still returns correct-looking results while quietly doing 501 trips to the database. You have to watch it work — with its query log on — at least while you learn.

## Where we stopped
<!-- bite: 5ddbe59d-f1bc-4c3f-aba3-4615349802de -->

[[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Lesson 013]] left Mama Put API on Postgres: a `pg.Pool`, two hand-written repositories behind the `MenuRepository` and `OrdersRepository` types, a transaction that takes portions and writes the order, and the last plate going to exactly one customer. Everything above the repositories — services, routes, handlers, tests with the in-memory fakes — never learned that Postgres exists. Hold on to that. It is the whole reason an ORM detour is cheap from here.

## Terms used in this lesson
<!-- bite: ac02fe84-0637-4647-8524-36bf13082c41 -->

1. **ORM**: This is a library that writes SQL for you from your types and maps rows to objects and back. Prisma and Drizzle are ORMs, in different ways. The optional lessons after this one build each one.
2. **Query builder**: This is a library that helps you build SQL in code — typed, composable, parameterised — but you still decide every query. Kysely is a query builder, not an ORM. There are no models, no relations magic and no generated client; the SQL is still yours.
3. **Generated client**: This is code a tool writes for you from your schema — a typed client whose methods match your tables. Prisma generates one; you never edit it, you regenerate it.
4. **Escape hatch**: This is the raw-SQL door every serious ORM keeps: a way to run your own parameterised SQL where the ORM's way is awkward or wrong. Prisma has `$queryRaw`, Drizzle has the `sql` template. Production code uses it regularly, not reluctantly.

## Seeing the spectrum
<!-- bite: 4fc66805-bf2e-4aa2-9715-2f5e65cdce9f -->

Four ways to reach the same Postgres, from writing everything yourself to letting a generated client write the SQL.

![Four ways to reach Postgres from Express: pg, where you write every query and map every row; Kysely, a typed query builder where you still write the queries; Drizzle, a schema in TypeScript with an SQL-shaped builder; and Prisma, where a generated client writes the SQL from your schema](../../../images/ex-orm-spectrum.svg)

## What an ORM buys you
<!-- bite: de2be4f4-1920-4af9-b456-e6a415d8af6d -->

Be honest about the wins, because they are real:

1. **No row mapping, no hand-built SQL strings.** `toDish` and the dynamic `UPDATE` builder from [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]] — the fiddliest code in the project — are exactly what an ORM does for you.
2. **Queries checked against your schema.** Rename a column and the compiler finds every query that talked about it. With hand-written SQL, TypeScript cannot check that `price_naira` is really returned; [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]] called that "a promise you make".
3. **Relations in one call.** "Orders with their dishes" is a join you must write (and assemble) by hand today; Prisma's `include` and Drizzle's relational queries ask for it directly — and batch it, if you ask properly. The N+1 lesson ([[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]) is what happens when you don't.
4. **Migrations from one schema.** Change the schema file, generate the migration, review the SQL it proposes. One place describes the database.
5. **A consistent shape for a team.** Twenty repositories written by twenty people all look alike, which matters more as the team grows.

## What it costs you
<!-- bite: a806c70a-cd08-4456-87d1-d495b184e044 -->

1. **SQL you didn't write and can't easily see.** The queries that matter most — the guarded `UPDATE` from [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]], a careful join, anything that must use an index — are exactly where generated SQL gets in the way. The fix is its query log (good) and its escape hatch (also good, but now you maintain two styles).
2. **N+1 with a smile.** `order.dish.name` in a loop reads beautifully and sends a query per order. ORMs make the expensive thing the easy thing; production teams turn the query log on in development and count.
3. **Magic that fights back.** Updates that silently ignore zero values, defaults applied somewhere you didn't expect, errors translated into codes you must learn (`P2003`, `23503`, `cause.code`…). Every ORM has a list of these; the skill is knowing yours.
4. **Lock-in.** Your schema now lives in Prisma's language or Drizzle's tables, your queries in their builders. Leaving means rewriting every repository — the same repositories you were trying to save work in.
5. **A second migration history.** Mama Put already migrated with the 30-line runner from [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|lesson 011]]. Adopting an ORM's migrations without a plan gives you two histories describing one database. Pick one owner deliberately.

## The four choices, in plain words
<!-- bite: c2d33a18-1a5c-4e17-98c3-30d2c34d0afc -->

**Staying on `pg`** is not a failure mode. It is what [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|lesson 011]]–[[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]] built, it is still common in production, and for an API with a handful of repositories it is usually the right amount of machinery. You keep full sight of every query.

**Kysely** keeps your SQL but types it. You still write the queries — `selectFrom`, `where`, `updateTable` — but the compiler checks column names against your schema type, and dynamic queries like [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s `UPDATE` builder become safe and composable without string-building rules of your own. No relations, no migrations, no generated client. Many teams stop here.

**Drizzle** is a schema in TypeScript plus an SQL-shaped query builder: tables are `pgTable` calls, queries look like SQL (`select().from(dishes).where(eq(...))`), and `drizzle-kit` generates migrations you can read before they run. Optional relational queries (`findMany` with `with`) sit on top. It is the lighter, more explicit of the two full options, and `014c–014d` build it.

**Prisma** is schema-first and generated: you describe models in `schema.prisma`, it generates a typed client, and you call methods like `prisma.dish.findMany({ include: { orders: true } })`. It has the most tooling around it (migrations, Studio, a huge ecosystem) and the most magic. `014a–014b` build it.

You will also meet **TypeORM** and **Sequelize** in older NestJS and Express codebases. They work, they are in production everywhere, and a new project rarely starts with them today. Recognise them, don't reach for them first.

## When teams switch, and when they stay
<!-- bite: e949f041-c7dc-4692-9259-18c8532f5407 -->

Switch when the signals pile up: repositories are mostly the same mapping-and-CRUD dance repeated; the team keeps breaking hand-built SQL (a forgotten placeholder, a leaked column name); schema changes are frequent and you want them generated and reviewed; new joiners need one consistent way to ask for data.

Stay when the schema is small, the queries are few and special, your hot paths are exactly the ones an ORM makes awkward, or the team reads SQL better than it reads the ORM. "We haven't felt the pain yet" is a complete reason. That is why the main track of this subject stays on `pg`: you are meant to feel both sides.

## What production actually looks like
<!-- bite: dda046e0-bc4b-44d5-be1c-84d5179657ab -->

Almost never ORM *or* raw SQL. It is ORM for the plain work — create, read by id, list, simple update — and the escape hatch for the rest: the guarded update, the report aggregation, the query that must be one specific join. The repository interface is what makes this livable: the service calls `placeTakingPortions`, and inside that one method the team can drop to raw SQL without touching anything above.

Two habits separate teams who get value from an ORM from teams who get bitten: the query log **on** in development (a page printing hundreds of lines is the N+1 warning), and migrations treated as code — reviewed SQL, applied by one tool, never "sync the schema at startup" against a production database.

## Choosing, on one page
<!-- bite: 34594f7c-1c5f-4366-840b-b826728e6b5f -->

| | `pg` (now) | Kysely | Drizzle | Prisma |
|---|---|---|---|---|
| You write | every query + mapping | every query, typed | SQL-shaped queries | method calls on a client |
| Schema lives in | SQL migrations | a TS type you maintain | the `pgTable` calls | `schema.prisma` |
| Migrations | your runner ([[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1\|lesson 011]]) | your runner | drizzle-kit generates SQL | Prisma Migrate |
| Relations | joins you write | joins you write | joins, or `with` | `include` |
| Escape hatch | it is all escape hatch | it is all escape hatch | `sql` template | `$queryRaw` |

## Common mistakes
<!-- bite: 9e80c956-0fa0-4522-84bf-a11c92a7fad3 -->

1. **Adopting an ORM before feeling any pain.** You cannot judge generated SQL you have never had to write. Finish [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]] first — which you have.
2. **Letting ORM types leak past the repository.** If a route can see `price_naira` or a Prisma `BigInt`, the interface stopped protecting you. Map at the boundary, as `toDish` did.
3. **Building raw SQL by string pasting inside the escape hatch.** `$queryRaw` with a tagged template parameterises for you; pasting values in rebuilds the SQL injection from [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]] inside your shiny new ORM.
4. **Two migration histories.** Decide who owns the schema from now on — your 011 runner or the ORM's tool — and say so in the project. The next lessons show both, on tables that already exist.
5. **Believing the ORM prevents N+1.** It prevents *writing* the join by hand. Counting the queries is still your job ([[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]).

## Check your understanding
<!-- bite: c611b4ed-9c81-4cbe-81c8-b47faf596418 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8e92f91f" -->
   Put these in order, from "you write every SQL statement" to "a generated client writes the SQL": `pg`, Kysely, Drizzle, Prisma.

   - [x] pg, Kysely, Drizzle, Prisma
   - [ ] Prisma, Drizzle, Kysely, pg
   - [ ] Kysely, pg, Prisma, Drizzle
   - [ ] pg, Prisma, Kysely, Drizzle

   <details><summary>Answer</summary>

   `pg` — you write every query and map every row. Kysely — you still write every query, but typed. Drizzle — SQL-shaped builder over a TS schema. Prisma — a generated client writes the SQL from `schema.prisma`.

   </details>

2. <!-- q: mcq id="3644e94e" -->
   Which is the production pattern for a guarded `UPDATE` like the last-plate one, in a Prisma codebase?

   - [ ] Rewrite it as read-check-write in application code, it's clearer
   - [x] Use the ORM where it can express it, and drop to `$queryRaw` with the exact statement where it can't
   - [ ] Concatenate the values into the SQL so Prisma can't parameterise it wrongly
   - [ ] Give up the guard and lock the whole table in a transaction instead

   <details><summary>Answer</summary>

   The hybrid: ORM for plain work, the escape hatch for the queries that matter. And `$queryRaw` as a tagged template still parameterises — pasting values in is the injection from [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]].

   </details>

3. <!-- q: open id="c2378bd2" -->
   A teammate says: "We only have four repositories. Let's adopt Prisma now so we never have to think about SQL." Give the honest two-sided answer.

   <details><summary>Answer</summary>

   The ORM would delete your row mapping and dynamic UPDATE builders and check queries against the schema — real wins. But with four repositories you can see every query today, the guarded update and any report query will fight the ORM anyway, and you take on generated code, a second migration history and lock-in before the repetition exists to pay for them. "We haven't felt the pain yet" is a complete reason to stay.

   </details>

4. <!-- q: gap id="080fe10d" answers="query log" -->
   The habit that catches an ORM's N+1 in development is keeping its ___ on, so a page that prints hundreds of query lines warns you before production does.

   <details><summary>Answer</summary>

   The query log. Count the queries a page sends; `include`/`with` batching turns 501 into 1 or 2.

   </details>

5. <!-- q: open id="9763b909" -->
   After switching a repository to Prisma, which parts of Mama Put API must not change, and why?

   <details><summary>Answer</summary>

   The `MenuRepository` and `OrdersRepository` types, the services and routes above them, and the tests using the in-memory fakes. The swap happens inside the repository implementation and one line in `server.ts` — that is the interface from Structuring an Express App paying off, and it only holds if ORM types (BigInt ids, snake_case) are mapped at the boundary.

   </details>

## Practice
<!-- bite: fcd6c1a4-34bd-4963-ad8c-b297adc97a39 -->

Audit your own `pg` repositories before choosing anything:

1. List every repository method in `menu.pg-repository.ts` and `orders.pg-repository.ts`. Mark each one: plain CRUD, or special (the guarded update, dynamic `UPDATE`).
2. For the plain ones, write down what hand-work an ORM would delete — the mapping, the string-building, the placeholder counting.
3. Decide, per method, where your hybrid line would sit: ORM here, raw SQL there. One line each, with a reason.

**Done when** the list exists, every method has a mark and a reason, and you can point at the methods you would never hand to an ORM unguarded.

## Before moving on
<!-- bite: f85a5dfa-cda8-4f53-b10a-b4c7e35d8aa1 -->

You have a spectrum, switch/stay signals, and the hybrid picture. The four optional lessons after this one prove the "what does not change" claim twice, first with Prisma (014a–014b), then with Drizzle (014c–014d) — each behind the same repository types, each forced to face the last plate.

**Next:** [[backend/frameworks/express/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]]. **Optional detour, anytime:** [[backend/frameworks/express/02-the-core-backend/014a-prisma-1-the-menu-repository|Optional 014a: Prisma 1]].

## Related
<!-- bite: 2593382b-e1db-4e2b-9577-e15f3acb49eb -->

- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: the count that decides whether the easy ORM code is fast enough
- [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: the hand-written repositories the optional lessons swap behind their interfaces
- [[backend/frameworks/nestjs/02-the-core-backend/015a-prisma-1-the-menu-repository|Prisma 1 in NestJS]]: the same Prisma 7 setup, inside Nest's modules, in that subject's optional track after its Postgres arc

## About this lesson
<!-- bite: 025ab824-4c60-4b4f-a73e-162c8bbfccbe -->

- **Not run yet:** written on 2026-12-12 without executing code (illustrative snippets only; the Practice audit is the learner's to run). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate. Part of [[backend/frameworks/express/index|Express]], taken after Data with PostgreSQL 3 (013); the optional [[backend/frameworks/express/02-the-core-backend/014a-prisma-1-the-menu-repository|lesson 014a]]–[[backend/frameworks/express/02-the-core-backend/014d-drizzle-2-orders-joins-and-raw-sql|lesson 014d]] fork after it, and the main track continues at 015 with the `pg` repositories. Written against the `pg` 8 and PostgreSQL 17 setup of [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|lesson 011]]–[[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]. Library versions for the following lessons — Prisma 7, Drizzle ORM and Kysely current releases — are pinned in their own "About this lesson" sections; check your installed versions against their docs if a name has moved.
