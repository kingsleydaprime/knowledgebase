---
id: 6263af40-116c-458a-b9b6-b633f0056c17
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns database rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 4c2a627d-caf9-4018-aaa4-fe86ca53f334 -->

You should have finished [[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1|Data with PostgreSQL 1]], [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2]] and [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]]: tables, a pool provider, hand-written repositories, a transaction and the last plate all working.

The main track continues at Database Design Patterns (016) with the `pg` repositories you already have. The optional lessons after this one (015a–015d) build the alternatives. Take them in any order or skip them; each one starts from where [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]] left you.

After this lesson you will be able to:

1. Place `pg`, Kysely, Drizzle and Prisma on the spectrum from "you write every query" to "the client writes the SQL".
2. Name the signals that say a team should switch, and the signals that say it should stay.
3. Describe the hybrid pattern production teams actually use: ORM for the plain work, raw SQL for the queries that matter.
4. Say exactly what does not change when you switch in Nest: the repository tokens, the services, the controllers, the tests — and the one provider line per feature module that binds the token.

## What an ORM is
<!-- bite: 088a0650-8d2b-4b8e-bf1f-2e39b8039263 -->

You now have repositories that write their own SQL by hand. But why not let a library write it for you? Instead of `SELECT * FROM dishes WHERE id = $1` and mapping `price_naira` to `priceNaira` yourself, you ask for a dish object and the ORM builds the query, runs it and hands you the object.

Think of it like washing plates. Right now Mama Put washes every plate by hand: that is `pg`, and you have seen every corner of every plate. A query builder hands you a better sponge but you still wash. An ORM is a dishwasher: you load it, press start, and clean plates come out — but you do not see inside while it runs, and anything awkward (a huge pan, a delicate glass) may need hand-washing anyway. Where the picture stops working: a dishwasher either cleans a plate or it doesn't, but an ORM sending the *wrong* queries still returns correct-looking results while quietly doing 501 trips to the database. You have to watch it work — with its query log on — at least while you learn.

## Where we stopped
<!-- bite: 5ead45d6-e341-4d97-87b1-876d25567c0f -->

[[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|Lesson 014]] left Mama Put API on Postgres: a `PG_POOL` provider in a global `DatabaseModule`, two hand-written repositories bound to the `MENU_REPOSITORY` and `ORDERS_REPOSITORY` tokens in their feature modules, a transaction that takes portions and writes the order, and the last plate going to exactly one customer. Everything above the repositories — services, controllers, DTOs, the exception filter — never learned that Postgres exists. Hold on to that. It is the whole reason an ORM detour is cheap from here: in Nest, the swap is a provider binding, the thing the container was built to make boring.

## Terms used in this lesson
<!-- bite: d92e964f-afcc-4526-9f0e-90625ebc654b -->

1. **ORM**: This is a library that writes SQL for you from your types and maps rows to objects and back. Prisma and Drizzle are ORMs, in different ways. The optional lessons after this one build each one.
2. **Query builder**: This is a library that helps you build SQL in code — typed, composable, parameterised — but you still decide every query. Kysely is a query builder, not an ORM. There are no models, no relations magic and no generated client; the SQL is still yours.
3. **Generated client**: This is code a tool writes for you from your schema — a typed client whose methods match your tables. Prisma generates one; you never edit it, you regenerate it.
4. **Escape hatch**: This is the raw-SQL door every serious ORM keeps: a way to run your own parameterised SQL where the ORM's way is awkward or wrong. Prisma has `$queryRaw`, Drizzle has the `sql` template. Production code uses it regularly, not reluctantly.

## Seeing the spectrum
<!-- bite: 77f48828-4047-4be3-9153-45006c645f98 -->

Four ways to reach the same Postgres, from writing everything yourself to letting a generated client write the SQL.

![Four ways to reach Postgres from NestJS: pg, where you write every query and map every row; Kysely, a typed query builder where you still write the queries; Drizzle, a schema in TypeScript with an SQL-shaped builder; and Prisma, where a generated client writes the SQL from your schema](../../../images/ns-orm-spectrum.svg)

## What an ORM buys you
<!-- bite: b462d99c-912d-4519-bea4-76132d497548 -->

Be honest about the wins, because they are real:

1. **No row mapping, no hand-built SQL strings.** `toDish` and the dynamic `UPDATE` builder from [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]] — the fiddliest code in the project — are exactly what an ORM does for you.
2. **Queries checked against your schema.** Rename a column and the compiler finds every query that talked about it. With hand-written SQL, TypeScript cannot check that `price_naira` is really returned; [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]] called that "a promise you make".
3. **Relations in one call.** "Orders with their dishes" is a join you must write (and assemble) by hand today; Prisma's `include` and Drizzle's relational queries ask for it directly — and batch it, if you ask properly. The N+1 lesson ([[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]) is what happens when you don't.
4. **Migrations from one schema.** Change the schema file, generate the migration, review the SQL it proposes. One place describes the database.
5. **A consistent shape for a team.** Twenty repositories written by twenty people all look alike, which matters more as the team grows — and in Nest, alike also means the same `@Injectable()` class, the same token, the same module shape.

## What it costs you
<!-- bite: 57709525-086a-43c8-9498-a9925ce9bd9e -->

1. **SQL you didn't write and can't easily see.** The queries that matter most — the guarded `UPDATE` from [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]], a careful join, anything that must use an index — are exactly where generated SQL gets in the way. The fix is its query log (good) and its escape hatch (also good, but now you maintain two styles).
2. **N+1 with a smile.** `order.dish.name` in a loop reads beautifully and sends a query per order. ORMs make the expensive thing the easy thing; production teams turn the query log on in development and count.
3. **Magic that fights back.** Updates that silently ignore zero values, defaults applied somewhere you didn't expect, errors translated into codes you must learn (`P2003`, `23503`, `cause.code`…). Every ORM has a list of these; the skill is knowing yours.
4. **Lock-in.** Your schema now lives in Prisma's language or Drizzle's tables, your queries in their builders. Leaving means rewriting every repository — the same repositories you were trying to save work in.
5. **A second migration history.** Mama Put already migrated with the runner from [[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1|lesson 012]]. Adopting an ORM's migrations without a plan gives you two histories describing one database. Pick one owner deliberately.

## The four choices, in plain words
<!-- bite: f7cafe7e-288e-4c85-8f3f-e122c6118ae4 -->

**Staying on `pg`** is not a failure mode. It is what [[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1|lesson 012]]–[[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]] built, it is still common in production, and for an API with a handful of repositories it is usually the right amount of machinery. You keep full sight of every query.

**Kysely** keeps your SQL but types it. You still write the queries — `selectFrom`, `where`, `updateTable` — but the compiler checks column names against your schema type, and dynamic queries like [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]]'s `UPDATE` builder become safe and composable without string-building rules of your own. No relations, no migrations, no generated client. Many teams stop here.

**Drizzle** is a schema in TypeScript plus an SQL-shaped query builder: tables are `pgTable` calls, queries look like SQL (`select().from(dishes).where(eq(...))`), and `drizzle-kit` generates migrations you can read before they run. Optional relational queries (`findMany` with `with`) sit on top. It is the lighter, more explicit of the two full options, and `015c–015d` build it.

**Prisma** is schema-first and generated: you describe models in `schema.prisma`, it generates a typed client, and you call methods like `prisma.dish.findMany({ include: { orders: true } })`. It has the most tooling around it (migrations, Studio, a huge ecosystem) and the most magic. A Nest service class extending the client — `PrismaService` in a `@Global()` `PrismaModule` — is the conventional way to hold it, and `015a–015b` build it that way, setup notes included.

You will also meet **TypeORM** and **Sequelize** in older NestJS codebases — TypeORM was the Nest documentation's default for years. They work, they are in production everywhere, and a new project rarely starts with them today. Recognise them, don't reach for them first.

## When teams switch, and when they stay
<!-- bite: 45edae13-02e8-4b3e-867d-acae50aea61b -->

Switch when the signals pile up: repositories are mostly the same mapping-and-CRUD dance repeated; the team keeps breaking hand-built SQL (a forgotten placeholder, a leaked column name); schema changes are frequent and you want them generated and reviewed; new joiners need one consistent way to ask for data.

Stay when the schema is small, the queries are few and special, your hot paths are exactly the ones an ORM makes awkward, or the team reads SQL better than it reads the ORM. "We haven't felt the pain yet" is a complete reason. That is why the main track of this subject stays on `pg`: you are meant to feel both sides.

## What production actually looks like
<!-- bite: 3e689113-72e1-46ba-afef-b26f89a60fdf -->

Almost never ORM *or* raw SQL. It is ORM for the plain work — create, read by id, list, simple update — and the escape hatch for the rest: the guarded update, the report aggregation, the query that must be one specific join. The repository token is what makes this livable: the service calls `placeTakingPortions`, and inside that one method the team can drop to raw SQL without touching anything above — or anything in Nest's container.

Two habits separate teams who get value from an ORM from teams who get bitten: the query log **on** in development (a page printing hundreds of lines is the N+1 warning), and migrations treated as code — reviewed SQL, applied by one tool, never "sync the schema at startup" against a production database.

## Choosing, on one page
<!-- bite: 89565684-40de-4f7b-bc03-03aebea8249a -->

| | `pg` (now) | Kysely | Drizzle | Prisma |
|---|---|---|---|---|
| You write | every query + mapping | every query, typed | SQL-shaped queries | method calls on a client |
| Schema lives in | SQL migrations | a TS type you maintain | the `pgTable` calls | `schema.prisma` |
| Migrations | your runner ([[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1\|lesson 012]]) | your runner | drizzle-kit generates SQL | Prisma Migrate |
| Relations | joins you write | joins you write | joins, or `with` | `include` |
| Escape hatch | it is all escape hatch | it is all escape hatch | `sql` template | `$queryRaw` |
| In Nest, the swap is | the `pg` repositories | repository internals | provider line + a db service | provider line + `PrismaService` |

## Common mistakes
<!-- bite: 919afb9e-acc8-46da-9124-abf528a57a24 -->

1. **Adopting an ORM before feeling any pain.** You cannot judge generated SQL you have never had to write. Finish [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]] first — which you have.
2. **Letting ORM types leak past the repository.** If a controller can see `price_naira` or a Prisma `BigInt`, the token stopped protecting you. Map at the boundary, as `toDish` did.
3. **Building raw SQL by string pasting inside the escape hatch.** `$queryRaw` with a tagged template parameterises for you; pasting values in rebuilds the SQL injection from [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]] inside your shiny new ORM.
4. **Two migration histories.** Decide who owns the schema from now on — your 012 runner or the ORM's tool — and say so in the project. The next lessons show both, on tables that already exist.
5. **Believing the ORM prevents N+1.** It prevents *writing* the join by hand. Counting the queries is still your job ([[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]).

## Check your understanding
<!-- bite: 5457197a-8ff9-4342-bc8c-18d75c14df97 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b469c427" -->
   Put these in order, from "you write every SQL statement" to "a generated client writes the SQL": `pg`, Kysely, Drizzle, Prisma.

   - [x] pg, Kysely, Drizzle, Prisma
   - [ ] Prisma, Drizzle, Kysely, pg
   - [ ] Kysely, pg, Prisma, Drizzle
   - [ ] pg, Prisma, Kysely, Drizzle

   <details><summary>Answer</summary>

   `pg` — you write every query and map every row. Kysely — you still write every query, but typed. Drizzle — SQL-shaped builder over a TS schema. Prisma — a generated client writes the SQL from `schema.prisma`.

   </details>

2. <!-- q: mcq id="1ef2ef93" -->
   Which is the production pattern for a guarded `UPDATE` like the last-plate one, in a Prisma codebase?

   - [ ] Rewrite it as read-check-write in application code, it's clearer
   - [x] Use the ORM where it can express it, and drop to `$queryRaw` with the exact statement where it can't
   - [ ] Concatenate the values into the SQL so Prisma can't parameterise it wrongly
   - [ ] Give up the guard and lock the whole table in a transaction instead

   <details><summary>Answer</summary>

   The hybrid: ORM for plain work, the escape hatch for the queries that matter. And `$queryRaw` as a tagged template still parameterises — pasting values in is the injection from [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]].

   </details>

3. <!-- q: open id="08880f91" -->
   A teammate says: "We only have four repositories. Let's adopt Prisma now so we never have to think about SQL." Give the honest two-sided answer.

   <details><summary>Answer</summary>

   The ORM would delete your row mapping and dynamic UPDATE builders and check queries against the schema — real wins. But with four repositories you can see every query today, the guarded update and any report query will fight the ORM anyway, and you take on generated code, a second migration history and lock-in before the repetition exists to pay for them. "We haven't felt the pain yet" is a complete reason to stay.

   </details>

4. <!-- q: gap id="544cf777" answers="query log" -->
   The habit that catches an ORM's N+1 in development is keeping its ___ on, so a page that prints hundreds of query lines warns you before production does.

   <details><summary>Answer</summary>

   The query log. Count the queries a page sends; `include`/`with` batching turns 501 into 1 or 2.

   </details>

5. <!-- q: open id="18f4e7af" -->
   After switching a repository to Prisma in Nest, which parts of Mama Put API must not change, and why?

   <details><summary>Answer</summary>

   The `MENU_REPOSITORY`/`ORDERS_REPOSITORY` tokens, the services and controllers above them, and the tests. The swap happens inside the repository class and one provider line in each feature module — that is the token from [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]] paying off, and it only holds if ORM types (BigInt ids, snake_case) are mapped at the boundary.

   </details>

## Practice
<!-- bite: 135779d4-41fa-4bca-82b0-74a76c41eb6e -->

Audit your own `pg` repositories before choosing anything:

1. List every repository method in `pg-menu.repository.ts` and `pg-orders.repository.ts`. Mark each one: plain CRUD, or special (the guarded update, dynamic `UPDATE`).
2. For the plain ones, write down what hand-work an ORM would delete — the mapping, the string-building, the placeholder counting.
3. Decide, per method, where your hybrid line would sit: ORM here, raw SQL there. One line each, with a reason.

**Done when** the list exists, every method has a mark and a reason, and you can point at the methods you would never hand to an ORM unguarded.

## Before moving on
<!-- bite: 52ebd255-184b-44f2-a1d3-6d33a094855c -->

You have a spectrum, switch/stay signals, and the hybrid picture. The four optional lessons after this one prove the "what does not change" claim twice, first with Prisma (015a–015b), then with Drizzle (015c–015d) — each behind the same repository tokens, each forced to face the last plate.

**Next:** [[backend/frameworks/nestjs/02-the-core-backend/016-database-design-patterns|Database Design Patterns]]. **Optional detour, anytime:** [[backend/frameworks/nestjs/02-the-core-backend/015a-prisma-1-the-menu-repository|Optional 015a: Prisma 1]].

## Related
<!-- bite: eb80acbc-9276-4fce-b46a-17f0b6a7e546 -->

- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: the count that decides whether the easy ORM code is fast enough
- [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]]: the hand-written repositories the optional lessons swap behind their tokens
- [[backend/frameworks/express/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM? in Express]]: the same spectrum, without Nest's modules

## About this lesson
<!-- bite: fb415283-72e2-4dea-9128-41fa7a370c01 -->

- **Not run yet:** written on 2026-12-12 without executing code (illustrative snippets only; the Practice audit is the learner's to run). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate. Part of [[backend/frameworks/nestjs/index|NestJS]], taken after Data with PostgreSQL 3 (014); the optional [[backend/frameworks/nestjs/02-the-core-backend/015a-prisma-1-the-menu-repository|lesson 015a]]–[[backend/frameworks/nestjs/02-the-core-backend/015d-drizzle-2-orders-joins-and-raw-sql|lesson 015d]] fork after it, and the main track continues at 016 with the `pg` repositories. Written against the `pg` 8 and PostgreSQL 17 setup of [[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1|lesson 012]]–[[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]]. Library versions for the following lessons — Prisma 7, Drizzle ORM and Kysely current releases — are pinned in their own "About this lesson" sections; check your installed versions against their docs if a name has moved.
