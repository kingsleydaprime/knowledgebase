---
id: 86327ec7-407a-4639-bb3d-3e6fb265fdb2
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into structs in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: b04d4979-5366-4ea2-85ca-0a9da64396d9 -->

You should have finished [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] and [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: tables, a pgx pool, hand-written stores, a transaction and the last-plate race all working. [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Lesson 013]] ended with a short "Do you need an ORM?" section — this lesson is that section, grown up.

The main track continues at Transactions and Isolation 1 (015) with the pgx stores you already have. The optional lessons after this one (GORM 014a–014b, sqlc 014c–014d) build the alternatives. Take them in any order or skip them; each starts from where [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]] left you.

After this lesson you will be able to:

1. Place pgx, `database/sql`, sqlc, Bun, GORM and Ent on the spectrum from "you write every query" to "the library writes the SQL".
2. Name the signals that say a team should switch, and the signals that say it should stay.
3. Describe the hybrid pattern production teams actually use: generated or ORM queries for the plain work, raw SQL for the queries that matter.
4. Say exactly what does not change when you switch: the `Store` interfaces, the services, the tests, and one line in `run()`.

## What an ORM is
<!-- bite: 10ef422a-d138-4296-9285-1689251297d0 -->

[[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Lesson 013]]'s stores write SQL by hand with pgx. Why not let a library write it for you? Meet the ORM — and Go's middle path. Instead of `SELECT ... WHERE id = $1` and a `Scan` line per column, you ask for a `Dish` and the library builds the query, runs it and fills the struct.

Think of it like washing plates. Right now Mama Put washes every plate by hand: that is pgx, and you have seen every corner of every plate. A SQL-first builder hands you a better sponge but you still wash. An ORM is a dishwasher: load it, press start, clean plates come out — but you do not see inside while it runs, and anything awkward may need hand-washing anyway. sqlc is the odd one out in the shop: a printed washing manual, generated from *your own* washing instructions, so the plates are still washed exactly your way — the manual just saves you writing the same steps forever. Where the pictures stop working: a dishwasher that quietly sends 501 trips to the database still returns clean-looking plates. You have to watch it work — with its query log on — at least while you learn.

## Where we stopped
<!-- bite: b111b639-a9af-408c-9d02-b96d62fadd06 -->

[[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Lesson 013]] left Mama Put on Postgres through pgx: a pool, two hand-written stores behind the `menu.Store` and `orders.Store` interfaces, a transaction (`pgx.BeginFunc`) that takes portions and writes the order, and the last plate going to exactly one customer. Everything above the stores — services, handlers, tests with fake stores — never learned that Postgres exists. Hold on to that. It is the whole reason an ORM detour is cheap from here.

## Terms used in this lesson
<!-- bite: 8d1356bd-05c0-4403-bfe5-020f2468ab90 -->

1. **ORM**: This is a library that writes SQL for you from your types and maps rows to structs and back. GORM and Ent are ORMs, in different ways. The next two optional lessons build GORM; sqlc follows.
2. **SQL code generation**: This is a tool that reads SQL *you wrote* and generates type-safe Go for it — functions, structs and parameter types, checked against your real schema. sqlc is the Go instance. It is not an ORM: no query is ever invented for you.
3. **Model**: This is the ORM's struct shaped like a table — fields per column, tags for names. In GORM the model often doubles as the domain object, which is convenient and is also a leak waiting to happen ([[backend/frameworks/net-http/02-the-core-backend/014a-gorm-1-the-menu-store|lesson 014a]] separates them).
4. **Escape hatch**: This is the raw-SQL door every serious ORM keeps: run your own parameterised SQL where the ORM's way is awkward or wrong. GORM has `Raw`, Ent has its raw query path. Production code uses it regularly, not reluctantly.

## Seeing the spectrum
<!-- bite: d9aed389-b3be-44b4-96f4-5e031b6d0652 -->

Six ways to reach the same Postgres, from writing everything yourself to letting a schema generate graph-shaped queries for you.

![Six ways to reach Postgres from Go, from writing every query and Scan yourself with pgx, through the standard library database/sql interface and sqlc, where you still write the SQL and code is generated, to Bun, GORM and Ent, where more of the SQL is written for you and less of it you can see](../../../images/nh-orm-spectrum.svg)

## What an ORM — or a generator — buys you
<!-- bite: c723623c-4416-4e03-8ee9-936969cd1192 -->

Be honest about the wins, because they are real:

1. **No `Scan` lines, no hand-built SQL strings.** `scanDish`, the `COALESCE` patch trick and the filter `WHERE` from [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]] are exactly the repetitive, error-prone parts an ORM or sqlc deletes.
2. **Queries checked against your real schema.** Rename a column in a migration and the compiler — later, sqlc's `generate` — finds every query that talked about it. With hand-written SQL, Go cannot check that `price_naira` is really a column; [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]] called that trust "a promise pgx makes you keep".
3. **Relations in one call.** "Orders with their dishes" is a join you assemble by hand today; `Preload` in GORM or a join query you wrote once in sqlc asks for it directly, batched. The N+1 lesson ([[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]) is what happens when you don't count.
4. **A consistent shape for a team.** Twenty stores written by twenty people all look alike, which matters more as the team grows.

## What it costs you
<!-- bite: 67689485-7c39-451a-9321-ee0945ba202a -->

1. **SQL you didn't write and can't easily see** (ORMs only — sqlc keeps your SQL). The queries that matter most — the guarded `UPDATE` from [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]], a careful join, anything that must use an index — are exactly where generated SQL gets in the way. The fix is the query log (good) and the escape hatch (also good, but now you maintain two styles).
2. **N+1 with a smile.** `order.Dish` in a loop reads beautifully and sends a query per order (or, in GORM, tempts you to write the loop yourself). The easy path and the expensive path having the same handwriting is the trap; production teams turn the SQL log on in development and count.
3. **Zero-value magic.** Struct updates that silently skip `false` and `0`, defaults applied or not applied depending on a tag, hooks running rules you didn't know you had. Every ORM has a list of these; the skill is knowing yours. GORM's is in 014a, with the trap demonstrated.
4. **Lock-in.** GORM models and tags, Ent schemas, generated code under `internal/.../db` — leaving means rewriting every store. sqlc locks you least, because your SQL files are yours whatever consumes them next.
5. **A second migration history.** Mama Put already migrated with the runner from [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|lesson 011]]. Tools like GORM's `AutoMigrate` would happily rewrite history for you at startup; that way lies a schema nobody can reconstruct. Pick one owner deliberately.

## The choices, in plain words
<!-- bite: 845d5e46-04a4-4c20-bda1-572edd0b48d2 -->

**Staying on pgx** is not a failure mode. It is what [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|lesson 011]]–[[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]] built, it is what a lot of serious Go production code runs on, and `database/sql` sits beside it as the standard library's driver interface — pgx can plug into it as `stdlib`, but you gain little when you only talk to Postgres, as [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]] noted. You keep full sight of every query and the fastest path.

**sqlc** keeps your SQL and generates the Go. You write `.sql` files and annotations (`:one`, `:many`, `:execrows`, `sqlc.narg`), run `sqlc generate`, and get methods checked against your migrations — `Scan` lines gone, SQL still yours, the guarded update still one readable statement. No relations magic, no dynamic queries (a limit we meet in 014d). For many experienced Go teams this is the default "next step", and 014c–014d build it.

**Bun** is a SQL-first ORM and query builder in one: Go structs describe tables, and you build queries in code that read close to SQL, with hooks and relations when you want them. It is newer and faster-growing than the names below, and less commonly seen than GORM; it sits between sqlc and GORM on the spectrum.

**GORM** is the best-known Go ORM: models with tags, chained calls (`Where`, `Preload`, `Updates`), associations, hooks, and `AutoMigrate`. It drives countless tutorials and plenty of production CRUD — and its struct-update zero-value trap, its chatty generated SQL and its `AutoMigrate` defaults are exactly what 014a teaches you to handle with eyes open.

**Ent** (from Meta) is schema-codegen at the far end: you declare entities and edges, it generates a fully typed graph query API with privacy checks. Powerful for graph-shaped domains with real authorization rules; heavy ceremony for a menu API. Named here so you recognise it in the wild; this subject does not build it.

## When teams switch, and when they stay
<!-- bite: 81c6165c-2541-4aec-a16e-2f400af77a0e -->

Switch when the signals pile up: stores are mostly the same mapping-and-CRUD dance repeated; the team keeps breaking hand-written SQL (a forgotten placeholder, a `Scan` in the wrong order — which compiles and corrupts silently); schema changes are frequent and you want them checked; new joiners need one consistent way to ask for data.

Stay when the schema is small, the queries are few and special, your hot paths are exactly the ones an ORM makes awkward, or the team reads SQL better than it reads the ORM. Go teams also stay because explicit SQL compiles to predictable behaviour — a value this culture weighs heavily, and not foolishly. "We haven't felt the pain yet" is a complete reason. That is why the main track of this subject stays on pgx: you are meant to feel both sides.

## What production actually looks like
<!-- bite: daf04603-5aea-490e-aab5-2c9c412ace6c -->

Almost never ORM *or* raw SQL. It is ORM for the plain work — create, read by id, list, simple update — and the escape hatch for the rest: the guarded update, the report aggregation, the query that must be one specific join. The `Store` interfaces are what make this livable: the service calls `PlaceTakingPortions`, and inside that one method the team can drop to raw SQL without touching anything above.

Two habits separate teams who get value from an ORM from teams who get bitten: the SQL log **on** in development (a page printing hundreds of lines is the N+1 warning), and migrations treated as code — reviewed SQL, applied by one tool, never `AutoMigrate` against a production database.

## Choosing, on one page
<!-- bite: e6609980-aca8-474d-a587-5c91adb6a815 -->

| | pgx (now) | sqlc | Bun | GORM | Ent |
|---|---|---|---|---|---|
| You write | every query + `Scan` | every query, in `.sql` | queries in Go code | chained calls on models | graph queries on generated code |
| Schema lives in | SQL migrations | SQL migrations (checked) | Go structs | Go structs + tags | Ent schema code |
| Migrations | your runner ([[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1\|lesson 011]]) | your runner | its own tooling | migrations (not `AutoMigrate`!) | its own migrations |
| Relations | joins you write | joins you write | relations in code | `Preload` | edges, `With...` |
| Escape hatch | it is all escape hatch | it is all your SQL | raw SQL | `Raw` | raw queries |

## Common mistakes
<!-- bite: b0020249-ed92-4db6-8ba2-e92a4f7a0224 -->

1. **Adopting an ORM before feeling any pain.** You cannot judge generated SQL you have never had to write. Finish [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]] first — which you have.
2. **Letting models leak past the store.** If a handler can see a GORM model, its tags and fields become your API by accident — including losing the `json:"id,string"` that keeps int64 ids exact for JavaScript clients. Map at the boundary, as `scanDish`'s replacement will.
3. **`AutoMigrate` in production.** It syncs structs to tables at startup, silently. No reviewed SQL, no history, no way back. Migrations stay code you read.
4. **Building raw SQL with `fmt.Sprintf` inside the escape hatch.** `Raw` with `?` placeholders parameterises for you; `fmt.Sprintf` pasting values in rebuilds [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s injection inside your shiny new ORM.
5. **Believing the ORM prevents N+1.** It prevents *writing* the join by hand. Counting the queries is still your job ([[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]).

## Check your understanding
<!-- bite: e58d6776-70ca-4420-ab3b-bac79afe9992 -->

Try each one before you open the answer.

1. <!-- q: mcq id="01dfca83" -->
   Put these in order, from "you write every SQL statement" to "the library writes the SQL": pgx, sqlc, GORM.

   - [x] pgx, sqlc, GORM
   - [ ] GORM, sqlc, pgx
   - [ ] sqlc, pgx, GORM
   - [ ] pgx, GORM, sqlc

   <details><summary>Answer</summary>

   pgx — you write every query and `Scan`. sqlc — you still write every query, but in `.sql` files, and code is generated for it. GORM — models in, generated SQL out; you write calls, not statements.

   </details>

2. <!-- q: mcq id="f1f413fd" -->
   Which is *not* an ORM, and why does that matter for the guarded update?

   - [ ] GORM, because it uses models
   - [x] sqlc, because every query in it is SQL you wrote — the guarded `UPDATE` stays one readable statement
   - [ ] Ent, because it generates code
   - [ ] Bun, because it is SQL-first

   <details><summary>Answer</summary>

   sqlc generates Go *from* your SQL; it never invents a query. The last-plate statement remains exactly the `UPDATE ... RETURNING` from [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]], with generated plumbing around it — no escape hatch needed for the hardest query in the project.

   </details>

3. <!-- q: open id="455744fc" -->
   A teammate says: "We only have two stores. Let's adopt GORM now so we never think about SQL again." Give the honest two-sided answer.

   <details><summary>Answer</summary>

   GORM would delete your `Scan` helpers and filter building, and give the team one consistent shape — real wins. But with two stores you can see every query today, the guarded update will still want raw SQL, and you take on model tags, generated SQL to learn to read, `AutoMigrate` discipline and lock-in before the repetition exists to pay for them. sqlc is also on the table and keeps the SQL. "We haven't felt the pain yet" is a complete reason to stay.

   </details>

4. <!-- q: gap id="66701c69" answers="SQL log" -->
   The habit that catches an ORM's N+1 in development is keeping its ___ on, so a page that prints hundreds of query lines warns you before production does.

   <details><summary>Answer</summary>

   The SQL log. Count the queries a page sends; `Preload` batching turns 51 into 2.

   </details>

5. <!-- q: open id="f072f6fe" -->
   After switching a store to GORM or sqlc, which parts of Mama Put must not change, and why?

   <details><summary>Answer</summary>

   The `menu.Store` and `orders.Store` interfaces, the services and handlers above them, and the tests using fake stores. The swap happens inside the store implementation and (for GORM) one line in `run()` — that is the interface from Structuring a Go Service paying off, and it only holds if ORM models and generated types are mapped back to your domain types at the boundary.

   </details>

## Practice
<!-- bite: f2f60eb1-d9e6-40b8-9daa-eab6ee751242 -->

Audit your own pgx stores before choosing anything:

1. List every method in `internal/menu/postgres.go` and `internal/orders/postgres.go`. Mark each one: plain CRUD, or special (the `COALESCE` patch, the filter `WHERE`, the guarded update).
2. For the plain ones, write down what hand-work each alternative would delete — the `Scan` lines, the column lists, the placeholder counting.
3. Decide, per method, where your hybrid line would sit: ORM or generated code here, hand-written SQL there. One line each, with a reason.

**Done when** the list exists, every method has a mark and a reason, and you can point at the methods you would never hand to an ORM unguarded.

## Before moving on
<!-- bite: be2aacca-4df1-471d-aea7-ba35c878977e -->

You have a spectrum, switch/stay signals, and the hybrid picture. The next lessons prove the "what does not change" claim three ways: GORM first (014a–014b), because it is the ORM Go teams meet most — traps included — then sqlc (014c–014d), the keep-your-SQL alternative. Each detour starts from the project [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]] left, and the main track (015) continues with pgx whenever you finish or skip them.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]]. **Optional detour, anytime:** [[backend/frameworks/net-http/02-the-core-backend/014a-gorm-1-the-menu-store|Optional 014a: GORM 1]].

## Related
<!-- bite: 7991eab9-72dd-4480-b08a-bc08c6a66bbe -->

- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: the count that decides whether the easy ORM code is fast enough
- [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: the pgx stores the optional lessons swap behind their interfaces, and the short ORM-versus-sqlc section this lesson expands
- [[backend/frameworks/express/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM? (Express)]]: the same choice from the TypeScript side — Prisma, Drizzle

## About this lesson
<!-- bite: d8027c66-b964-4c6c-be86-db1b45bb84fa -->

- **Not run yet:** written on 2026-12-12 without executing code (illustrative snippets only; the Practice audit is the learner's to run). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate. Part of [[backend/frameworks/net-http/index|net/http]], taken after Data with PostgreSQL 3 (013); the optional [[backend/frameworks/net-http/02-the-core-backend/014a-gorm-1-the-menu-store|lesson 014a]]–[[backend/frameworks/net-http/02-the-core-backend/014d-sqlc-2-orders-and-the-last-plate|lesson 014d]] fork after it, and the main track continues at 015 with the pgx stores. Written against the Go 1.24, pgx v5 and PostgreSQL 17 setup of [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|lesson 011]]–[[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]. GORM, sqlc, Bun and Ent versions are pinned in their own lessons where they are built (014a, 014c) and named here only for orientation.
