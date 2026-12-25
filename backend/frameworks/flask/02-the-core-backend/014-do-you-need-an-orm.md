---
id: e56eacdd-a829-4026-bb47-3081caa5c680
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 88d29ae7-1601-4b8f-94f4-5d6d5b7b34ed -->

You should have finished [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] and [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: tables, a pool, hand-written repositories behind their protocols, a transaction and the last plate all working.

The main track continues at Transactions and Isolation 1 (015) with the psycopg repositories you already have. The optional lessons after this one (014a–014d) build the alternatives. Take them in any order or skip them; each one starts from where [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|lesson 013]] left you.

After this lesson you will be able to:

1. Place psycopg raw SQL, SQLAlchemy Core, Flask-SQLAlchemy and Peewee on the spectrum from "you write every query" to "the library writes the SQL".
2. Name the sync-Flask twists: the app-context-scoped session, teardown, lazy loading that is *allowed* but counted, and the identity map.
3. Name the signals that say a team should switch, and the signals that say it should stay.
4. Describe the hybrid pattern production teams actually use: ORM for the plain work, raw SQL for the queries that matter.
5. Say exactly what does not change when you switch: the repository protocols, the services, the tests, and the migration runner.

## What an ORM is
<!-- bite: 18334fb9-0dbf-414a-a020-b2054002fee1 -->

You now have repositories that write their own SQL by hand, behind protocols. But why not let a library write it for you? Meet the ORM — and choosing one on purpose, in sync Flask. Instead of `SELECT id, name, price_naira, ... FROM dishes WHERE id = %s` and mapping the row yourself, you ask for a dish model and the ORM builds the query, runs it and hands you the model.

Think of it like washing plates. Right now Mama Put washes every plate by hand: that is psycopg, and you have seen every corner of every plate. A query builder hands you a better sponge, but you still wash; it is SQLAlchemy Core. An ORM is a dishwasher: you load it, press start, and clean plates come out — but you do not see inside while it runs, and anything awkward (a huge pan, a delicate glass) may need hand-washing anyway. **Where the picture stops working:** a dishwasher either cleans a plate or it doesn't, but an ORM sending the *wrong* queries still returns correct-looking results while quietly doing 51 trips to the database. In sync Flask that failure is never an error — which is exactly why it needs counting, below.

## Where we stopped
<!-- bite: 10e898d2-6bee-4384-bc6e-3753b533f57e -->

[[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|Lesson 013]] left the Mama Put API on Postgres: a psycopg pool built in `create_app()`, two hand-written repositories behind the `MenuRepository` and `OrdersRepository` protocols, a transaction that takes portions and writes the order, and the last plate going to exactly one customer. Everything above the repositories — services, routes, handlers responding in the problem shape — never learned that Postgres exists. Hold on to that. It is the whole reason an ORM detour is cheap from here. [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] already ended with this question in one paragraph; this lesson answers it, and the four optional ones after it build the answer.

## Terms used in this lesson
<!-- bite: fc1e9196-52c5-4416-95e4-0eeb4a9b91e4 -->

1. **ORM**: This is a library that writes SQL for you from your models and maps rows to objects and back. Flask-SQLAlchemy's ORM layer and Peewee are ORMs this way. This arc builds both, detour by detour.
2. **Query builder**: This is also called **Core**, in SQLAlchemy's name for its lower layer. It helps you build SQL in code — typed, composable, parameterised — but you still decide every query and say what comes back. There are no models saving themselves. 014a names plainly why this subject's SQLAlchemy pair leads with Flask-SQLAlchemy instead.
3. **Model**: This is also called an **entity**. It is the ORM's description of one table: fields, types, and relationships other models point at. You write models by hand in this arc, mirroring the migration files.
4. **Session**: This is SQLAlchemy ORM's unit-of-work object: it tracks loaded models, flushes changes as `UPDATE`s, and owns the transaction. In Flask-SQLAlchemy the session you touch as `db.session` is **scoped to the app context**: one per request, removed automatically when the context pops.
5. **Lazy loading**: This is fetching related rows only when you first touch them, one query at a time, instead of asking for them up front. In sync Flask it is *legal* — unlike async SQLAlchemy in the FastAPI subject, where it raises — but it is merely slow, one journey per row: the N+1 problem. Legal and counted, both.
6. **Escape hatch**: This is the raw-SQL door every serious ORM or builder keeps: a way to run your own parameterised SQL where the library's way is awkward or wrong. SQLAlchemy has `text()` with named binds; Peewee has `db.execute_sql`. Production code uses them regularly, not reluctantly.

## Seeing the spectrum
<!-- bite: 24a72a6d-59ea-4f1f-900e-3e6dd8e02fa0 -->

Four ways to reach the same Postgres, from writing everything yourself to letting model classes write the SQL.

![The spectrum from writing every query yourself to letting models write the SQL: psycopg raw SQL with %s placeholders, SQLAlchemy Core typed expressions where you still write every query, Flask-SQLAlchemy models with an app-context scoped session, and Peewee models that save themselves; both detour pairs keep the lesson 011 migration runner as schema owner](../../../images/fl-orm-spectrum.svg)

## What an ORM buys you
<!-- bite: d1992d9d-9e94-420f-81ef-a810813b9279 -->

Be honest about the wins, because they are real:

1. **No row mapping, no hand-built SQL strings.** The dynamic patch query and the row mapping from [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] — the fiddliest code in the project — are exactly what an ORM does for you.
2. **Queries checked against your models.** Rename a field in a model and your editor and type checker find every query that talked about it. With hand-written SQL there is no such check at all in Python: a misspelled column is a runtime database error. That gap is real, and an ORM closes it — but note *what* it checks against: your model definitions, not the live database. Keeping models and migrations agreeing is your job in these detours, and 014a shows the check (create the models on a throwaway database and compare them, column by column, with the migrated one).
3. **Relations in one call.** "Orders with their dishes" is a join you must write and assemble by hand today; `selectinload`/`joinedload` (SQLAlchemy) and `prefetch` (Peewee) ask for it directly — and batch it, if you ask properly. The N+1 lesson ([[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]) is what happens when you don't.
4. **One place describes the database.** Change the model, and the queries follow. (Whether that place also owns your migrations is a decision, below — it does not come free.)
5. **A consistent shape for a team.** Twenty repositories written by twenty people all look alike, which matters more as the team grows.

## What it costs you
<!-- bite: 5e34997d-fe47-458d-8278-d53f6983ac4e -->

1. **SQL you didn't write and can't easily see.** The queries that matter most here — the guarded `UPDATE` from [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|lesson 013]], a careful join, anything that must use an index — are exactly where generated SQL gets in the way. The fix is its query log (good) and its escape hatch (also good, but now you maintain two styles).
2. **N+1 with a smile.** `order.dish` in a loop reads beautifully in sync code and sends a query per order. ORMs make the expensive thing the easy thing; production teams turn the query counter on in development and count. (014b and 014d count, with numbers.)
3. **Magic that fights back.** Unit-of-work deletes that try to nullify children instead of failing on the foreign key, defaults applied somewhere you didn't expect, expired attributes quietly re-querying after a commit — and errors translated into exception types you must learn (SQLAlchemy wraps psycopg's error; Peewee wraps it in its own `IntegrityError`). Every ORM has a list of these; the skill is knowing yours. The detour lessons each build the one conversion back to our domain errors.
4. **Lock-in.** Your schema now lives in model classes, your queries in their builders. Leaving means rewriting every repository — the same repositories you were trying to save work in.
5. **A second pool, potentially.** SQLAlchemy runs its own engine and connection pool, separate from the psycopg pool the main track built. Adopting it *instead* avoids doubling; mixing styles during a migration means two pools against one database, and the connection budget has to count both. (Peewee likewise owns its thread-local connections.)
6. **A second migration history.** Mama Put already migrated with the runner from [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|lesson 011]]. Adopting an ORM's migrations without a plan gives you two histories describing one database. Pick one owner deliberately — **these detours keep the lesson-011 runner as the owner in both pairs**, and say so out loud in 014b and 014d.

## The sync twists
<!-- bite: c8427d32-a6cb-4f44-ae11-86740196017b -->

In async FastAPI, an ORM's traps become errors. In sync Flask, those same traps become *countable behaviour* plus one hard boundary — the app context:

1. **The session lives in the app context.** Flask-SQLAlchemy's `db.session` is a scoped session keyed to the current app context: pushed automatically for every request, removed (and its transaction rolled back if still open) when the context pops. Touch it outside a context — a bare script, a background thread with no context pushed — and you get your first Flask lesson back: `RuntimeError: Working outside of application context`. The fix is the one from Your First Flask Server: push a context (`with app.app_context():`) or pass values in.
2. **Lazy loading is allowed — and that's the trap.** No `MissingGreenlet`, no greenlet bridge: touching `order.dish` in a loop simply runs one `SELECT` per order. It will never throw at you in staging. It will just be 51 queries where 2 would do. The discipline is the same as the async subject's (ask up front: `selectinload`, `joinedload`, `prefetch`), but the enforcement is a counter you run, not an exception you hit.
3. **The identity map hides loads.** Within one session, loading dish 7 twice costs one query: the second touch finds the object already tracked. Our counted demo in 014b therefore uses 50 *different* dishes — with one dish repeated 50 times, lazy loading honestly costs 2 statements, not 51, and the picture would lie. Know which case you're in before quoting a count.
4. **Expiry after commit re-queries.** By default a commit expires loaded attributes; reading them again afterwards refreshes with a `SELECT`. Legal here, invisible unless counted. Mapping to plain dicts *inside* the session's work (as our `to_dish` does) keeps the boundary clean.

Peewee sidesteps the session entirely — models are ActiveRecord objects over thread-local connections, no unit of work, no identity map surprises of the SQLAlchemy kind — but the habit is identical: ask for related rows explicitly, count the queries.

## The choices, in plain words
<!-- bite: 24b36d88-3cc6-4d04-83d2-732f79bab363 -->

**Staying on psycopg raw SQL** is not a failure mode. It is what [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|lesson 011]]–[[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|lesson 013]] built, it is common in production Flask, and for an API with a handful of repositories it is usually the right amount of machinery. You keep full sight of every query — and in Python, unlike Axum's sqlx, nothing checks your hand-written SQL against the schema at all. That is the honest price list, in both directions.

**Flask-SQLAlchemy** is the Flask-ecosystem centre of gravity: SQLAlchemy underneath (Core expressions below, the ORM above), `db.init_app(app)` in the factory, `db.session` scoped to the app context. Its tooling is the deepest in Python, and its escape hatch, `text()` with named binds, is respectable SQL. **014a–014b** build it — leading with Flask-SQLAlchemy's model base, and saying plainly what bare Core would have kept instead.

**Peewee** is the sync-native lightweight: models that save themselves, no session, built for exactly the threaded, one-request-at-a-time Flask shape this subject already runs. It is the ORM most Flask microservices actually carry, and it teaches the opposite lesson from SQLAlchemy — no unit of work at all. (Tortoise, the FastAPI subject's second pair, is async-only: in threaded Flask it would need an event loop per request to satisfy, which is glue with failure modes and no upside. That is why it is *not* this subject's second pair.) **014c–014d** build Peewee.

## When teams switch, and when they stay
<!-- bite: 2524ff3b-0bc9-4c1f-b2c7-28ccb80690d1 -->

Switch when the signals pile up: repositories are mostly the same mapping-and-CRUD dance repeated; hand-built SQL keeps breaking (a forgotten placeholder, a leaked column name); schema changes are frequent and you want them checked in one place; new joiners need one consistent way to ask for data.

Stay when the schema is small, the queries are few and special, your hot paths are exactly the ones an ORM makes awkward, or the team reads SQL better than it reads the ORM. "We haven't felt the pain yet" is a complete reason. That is why the main track of this subject stays on psycopg: you are meant to feel both sides.

## What production actually looks like
<!-- bite: 06a66997-bac8-4ad0-aa9b-8bc1d8ac3e15 -->

Almost never ORM *or* raw SQL. It is ORM for the plain work — create, read by id, list, simple update — and the escape hatch for the rest: the guarded update, the report aggregation, the query that must be one specific join. The repository protocol is what makes this livable: the service calls `place_taking_portions`, and inside that one method the team can drop to raw SQL without touching anything above.

Two habits separate teams who get value from an ORM from teams who get bitten: the query counter **on** in development (a page printing hundreds of statements is the N+1 warning), and migrations treated as code — reviewed SQL, applied by one tool, never "sync the schema at startup" against a production database.

## Choosing, on one page
<!-- bite: 7a4a18f5-f3a5-4f2b-a94b-bd55e5389cff -->

| | psycopg (now) | Flask-SQLAlchemy | Peewee |
|---|---|---|---|
| You write | every query, `%s` placeholders | model queries (`db.select(Dish)`, `db.session.get(...)`) | method calls on models (`Dish.select()`, `dish.save()`) |
| Schema lives in | SQL migrations; models must match by hand | mapped classes you maintain | `Model` classes you maintain |
| Migrations | [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1\|lesson 011]]'s runner | yours, unless you adopt Alembic | yours, unless you use its migration helper |
| Relations | joins you write | `selectinload`, `joinedload` | `prefetch`, explicit joins |
| Escape hatch | it is all escape hatch | `text()` with named binds | `db.execute_sql(...)` with `%s` binds |
| Concurrency here | threads, blocking (native) | threads, blocking via scoped session | threads, thread-local connections (native) |

## The Python in this lesson
<!-- bite: 96c7e915-8681-4071-9a3d-ce3fd3d7e772 -->

1. **`db.session` (Flask-SQLAlchemy)**: Not a session you create — a *scoped* proxy. Each app context gets its own real session; attribute access forwards to it. That is why the same `db.session` line works in every view with no passing around, and why touching it context-less raises instead of sharing one global session across threads.
2. **`order.dish`**: A relationship attribute. First touch in a session emits the `SELECT` for that dish (lazy loading); later touches on the same object are free. In a loop over orders, that first touch is where the counted queries in 014b come from.
3. **Identity map**: One session, one in-memory object per row. Two loads of dish 7 in the same session return the *same object* — the second load costs no query. Peewee has no identity map: two loads are two objects and (usually) two queries.
4. **`db.execute_sql(...)` (Peewee)**: The model's database object's raw door: your SQL string plus a parameter list, results as cursor rows. Same placeholder discipline as psycopg — values bound, never pasted.

## Common mistakes
<!-- bite: 22c9b1ee-8aef-4e2e-af64-0281180462b8 -->

1. **Adopting an ORM before feeling any pain.** You cannot judge generated SQL you have never had to write. Finish [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|lesson 013]] first — which you have.
2. **Letting ORM types leak past the repository.** If a service can see a SQLAlchemy model instance or a Peewee model, the protocol stopped protecting you. Map at the boundary, as `to_dish` does in 014a and 014c.
3. **Lazy-loading a relationship in a loop and never counting.** Sync Flask won't stop you. The counter (014b) is the enforcement.
4. **Building raw SQL by string pasting inside the escape hatch.** `text()` named binds and Peewee's `execute_sql` still parameterise for you; f-stringing a customer's text into the statement rebuilds the SQL injection from [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|lesson 012]] inside your shiny new ORM.
5. **Two migration histories.** Decide who owns the schema from now on — [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner or the ORM's tool — and say so in the project. The next four lessons show both, on tables that already exist, and keep the runner's.
6. **Believing the ORM prevents N+1.** It prevents *writing* the join by hand. Counting the queries is still your job ([[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]).

## Check your understanding
<!-- bite: 8265e1bc-d368-4216-b838-7ab79f0ac224 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c6ca0ced" -->
   Put these in order, from "you write every SQL statement" to "the models write the SQL": psycopg raw, SQLAlchemy Core, Flask-SQLAlchemy/Peewee models.

   - [x] psycopg raw, SQLAlchemy Core, Flask-SQLAlchemy/Peewee models
   - [ ] Flask-SQLAlchemy/Peewee models, SQLAlchemy Core, psycopg raw
   - [ ] SQLAlchemy Core, psycopg raw, Flask-SQLAlchemy/Peewee models
   - [ ] psycopg raw, Flask-SQLAlchemy/Peewee models, SQLAlchemy Core

   <details><summary>Answer</summary>

   psycopg — you write every query. Core — you still build every query, but as typed expressions. The ORM layers — you call methods on models and they write the SQL. Where they differ in Flask is the machinery around that: a scoped session (SQLAlchemy) versus ActiveRecord models (Peewee).

   </details>

2. <!-- q: mcq id="e8b41345" -->
   Which is the production pattern for a guarded `UPDATE` like the last-plate one, in an ORM codebase?

   - [ ] Rewrite it as read-check-write in application code, it's clearer
   - [x] Use the ORM where it can express it, and drop to the raw escape hatch (`text()` binds, `execute_sql`) with the exact statement where it can't
   - [ ] Format the values into the SQL string so the ORM can't parameterise it wrongly
   - [ ] Give up the guard and lock the whole table in a transaction instead

   <details><summary>Answer</summary>

   The hybrid: ORM for plain work, the escape hatch for the queries that matter. And the escape hatches here still parameterise — pasting values in is the injection from [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|lesson 012]].

   </details>

3. <!-- q: open id="935f9397" -->
   A teammate says: "We only have two repositories. Let's adopt Flask-SQLAlchemy now so we never have to think about SQL." Give the honest two-sided answer.

   <details><summary>Answer</summary>

   The ORM would delete your row mapping and hand-built patch queries and check queries against your models — real wins. But with two repositories you can see every query today, the guarded update and any report query will fight the ORM anyway, and you take on a session lifecycle, a second pool to budget, and a migration-ownership question before the repetition exists to pay for them. "We haven't felt the pain yet" is a complete reason to stay.

   </details>

4. <!-- q: gap id="dbb4dbf1" answers="count" -->
   The habit that catches an ORM's N+1 in development is keeping a statement ___ on, so a page that prints hundreds of query lines warns you before production does.

   <details><summary>Answer</summary>

   A count (SQLAlchemy's `before_cursor_execute` listener, Peewee's query logging). Count the statements a page sends; `selectinload`/`prefetch` batching turns 51 into 2.

   </details>

5. <!-- q: mcq id="9425c8ea" -->
   Why do these detours keep [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s migration runner as schema owner, instead of adopting each ORM's migration tool?

   - [x] One database, one history: two tools describing one schema drift apart silently, and the runner's SQL files are already reviewed, applied everywhere, and understood
   - [ ] ORMs cannot run migrations
   - [ ] Alembic and Peewee migrations don't support Postgres
   - [ ] The runner is faster in production

   <details><summary>Answer</summary>

   Migrations are code reviewed once and applied the same way on every database. Keeping one owner means the schema's story lives in exactly one place; the ORM models are then *checked against* it (014a), not a second source of truth.

   </details>

6. <!-- q: open id="7a2d553b" -->
   After switching a repository to Flask-SQLAlchemy, which parts of Mama Put must not change, and why?

   <details><summary>Answer</summary>

   The `MenuRepository` and `OrdersRepository` protocols, the services and routes above them, and the tests using real databases. The swap happens inside the repository implementation and the construction lines in `create_app()` — that is the interface from Structuring a Flask App paying off, and it only holds if ORM objects are mapped to dicts at the boundary, as `to_dish` does.

   </details>

## Practice
<!-- bite: baddcd8a-0402-4442-b9ba-f37563c8e163 -->

Audit your own psycopg repositories before choosing anything:

1. List every method in `app/menu/pg_repository.py` and `app/orders/pg_repository.py`. Mark each one: plain CRUD, or special (the guarded update, the dynamic patch `SET`, the status change in SQL).
2. For the plain ones, write down what hand-work an ORM would delete — the mapping, the string-building, the placeholder counting.
3. Decide, per method, where your hybrid line would sit: ORM here, raw SQL there. One line each, with a reason.

**Done when** the list exists, every method has a mark and a reason, and you can point at the methods you would never hand to an ORM unguarded.

## Before moving on
<!-- bite: adeac0d7-f650-40cc-8df5-298a605bf573 -->

You have a spectrum, switch/stay signals, the sync twists, and the hybrid picture. The four optional lessons after this one prove the "what does not change" claim twice, first with Flask-SQLAlchemy (014a–014b), then with Peewee (014c–014d) — each behind the same repository protocols, each forced to face the last plate, and each keeping [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s migration runner as the schema's owner.

**Next:** [[backend/frameworks/flask/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]]. **Optional detour, anytime:** [[backend/frameworks/flask/02-the-core-backend/014a-sqlalchemy-1-the-menu-store|Optional 014a: SQLAlchemy 1]].

## Related
<!-- bite: 8600b41f-c1f0-4264-ba86-e58c16b437b3 -->

- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] — the count that decides whether the easy ORM code is fast enough
- [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] — the hand-written repositories the optional lessons swap behind their protocols
- [[backend/frameworks/fastapi/02-the-core-backend/014-do-you-need-an-orm|The same lesson in FastAPI]] — SQLAlchemy (async) and Tortoise behind asyncpg repositories
- [[backend/frameworks/express/02-the-core-backend/014-do-you-need-an-orm|The same lesson in Express]] — Prisma and Drizzle behind `pg` repositories

## About this lesson
<!-- bite: f99ab2a3-1c6c-47bb-ac51-b41678bed642 -->

- **Not run yet:** written on 2026-12-13 without executing code in the learner project (this lesson changes no code; the Practice audit is the learner's to run). The detour lessons that follow were verified in scratch against Flask-SQLAlchemy 3.1.1/SQLAlchemy 2.1.10 and Peewee 4.5.3 on a scratch Postgres while writing; official checks are on this batch's live-check list.
- **Level:** Intermediate. Part of [[backend/frameworks/flask/index|Flask]], taken after Data with PostgreSQL 3 (013); the optional [[backend/frameworks/flask/02-the-core-backend/014a-sqlalchemy-1-the-menu-store|lesson 014a]]–[[backend/frameworks/flask/02-the-core-backend/014d-peewee-2-orders-relations-and-raw-sql|lesson 014d]] fork after it, and the main track continues at 015 with the psycopg repositories. Written against the psycopg and PostgreSQL 17 setup of [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|lesson 011]]–[[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|lesson 013]].
