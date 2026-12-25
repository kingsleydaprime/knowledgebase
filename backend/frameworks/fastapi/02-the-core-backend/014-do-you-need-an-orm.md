---
id: 20bd0ca4-aef0-4262-b727-bd5cc520c145
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 3393992c-d52e-4b75-affe-767cc97f9cc3 -->

You should have finished [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], [[backend/frameworks/fastapi/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] and [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: tables, a pool, hand-written repositories behind their protocols, a transaction and the last-plate race all working.

The main track continues at Transactions and Isolation 1 (015) with the asyncpg repositories you already have. The optional lessons after this one (014a–014d) build the alternatives. Take them in any order or skip them; each one starts from where [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|lesson 013]] left you.

After this lesson you will be able to:

1. Place asyncpg raw SQL, SQLAlchemy Core and the ORM layers (SQLAlchemy ORM, Tortoise) on the spectrum from "you write every query" to "the library writes the SQL".
2. Name the async twists that make ORMs in FastAPI different from ORMs elsewhere: lazy loading, the greenlet bridge, the session.
3. Name the signals that say a team should switch, and the signals that say it should stay.
4. Describe the hybrid pattern production teams actually use: ORM for the plain work, raw SQL for the queries that matter.
5. Say exactly what does not change when you switch: the repository protocols, the services, the tests, and the construction lines in the lifespan.

## What an ORM is
<!-- bite: d376a139-b7e8-4eb3-84e4-d6974f4c08ad -->

You now have repositories that write their own SQL by hand, behind protocols. But why not let a library write it for you? Meet the ORM — and choosing one on purpose. Instead of `SELECT id, name, price_naira, ... FROM dishes WHERE id = $1` and mapping the row yourself, you ask for a dish model and the ORM builds the query, runs it and hands you the model.

Think of it like washing plates. Right now Mama Put washes every plate by hand: that is asyncpg, and you have seen every corner of every plate. A query builder hands you a better sponge, but you still wash; it is SQLAlchemy Core. An ORM is a dishwasher: you load it, press start, and clean plates come out — but you do not see inside while it runs, and anything awkward (a huge pan, a delicate glass) may need hand-washing anyway. **Where the picture stops working:** a dishwasher either cleans a plate or it doesn't, but an ORM sending the *wrong* queries still returns correct-looking results while quietly doing 51 trips to the database. In async Python there is a sharper version of that failure, coming up under "The async twists".

## Where we stopped
<!-- bite: ae67aac7-cd6a-4bc3-8025-42d1539c4219 -->

[[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Lesson 013]] left the Mama Put API on Postgres: an asyncpg pool built in the lifespan, two hand-written repositories behind the `MenuRepository` and `OrdersRepository` protocols, a transaction that takes portions and writes the order, and the last plate going to exactly one customer. Everything above the repositories — services, routes, handlers responding in the problem shape — never learned that Postgres exists. Hold on to that. It is the whole reason an ORM detour is cheap from here. [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] already ended with this question in one paragraph; this lesson answers it, and the four optional ones after it build the answer.

## Terms used in this lesson
<!-- bite: cf72a214-499d-4527-9453-acd13e5e3d10 -->

1. **ORM**: This is a library that writes SQL for you from your models and maps rows to objects and back. SQLAlchemy's ORM layer and Tortoise are ORMs this way. This arc builds both, detour by detour.
2. **Query builder**: This is also called **Core**, in SQLAlchemy's name for its lower layer. It helps you build SQL in code — typed, composable, parameterised — but you still decide every query and say what comes back. There are no models saving themselves. This arc builds SQLAlchemy Core in 014a–014b.
3. **Model**: This is also called an **entity**. It is the ORM's description of one table: fields, types, and (for the ORM layers) relationships other models point at. You write models by hand in this arc, mirroring the migration files.
4. **Session**: This is SQLAlchemy ORM's unit-of-work object: it tracks loaded models, flushes changes as `UPDATE`s, and owns the transaction. A session is per-request equipment in a FastAPI app, never a global.
5. **Lazy loading**: This is fetching related rows only when you first touch them, one query at a time, instead of asking for them up front. In sync code it is merely slow (the N+1 problem). In async SQLAlchemy it is *illegal* — see the async twists.
6. **Escape hatch**: This is the raw-SQL door every serious ORM or builder keeps: a way to run your own parameterised SQL where the library's way is awkward or wrong. SQLAlchemy has `text()` with named binds; Tortoise has its connection's raw query methods. Production code uses them regularly, not reluctantly.

## Seeing the spectrum
<!-- bite: 8bd0a038-de0c-4557-a5ef-50185f3f13f2 -->

Three ways to reach the same Postgres, from writing everything yourself to letting a model layer write the SQL.

![Three ways to reach the same Postgres from FastAPI: asyncpg raw SQL where you write every query with $1 placeholders, SQLAlchemy Core typed expressions where you still write every query, and ORM layers (SQLAlchemy ORM, Tortoise) where models and sessions or querysets write the SQL](../../../images/fa-orm-spectrum.svg)

## What an ORM buys you
<!-- bite: 5dc1fbab-50c0-4e39-a600-7eacc871f36b -->

Be honest about the wins, because they are real:

1. **No row mapping, no hand-built SQL strings.** The dynamic patch query and the row mapping from [[backend/frameworks/fastapi/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] — the fiddliest code in the project — are exactly what an ORM does for you.
2. **Queries checked against your types.** Rename a column in a model or a Core table and your editor and type checker find every query that talked about it. With hand-written SQL there is no such check at all in Python: a misspelled column is a runtime database error. That gap is real, and an ORM closes it — but note *what* it checks against: your model definitions, not the live database. Keeping models and migrations agreeing is your job in these detours, and 014a shows the check.
3. **Relations in one call.** "Orders with their dishes" is a join you must write and assemble by hand today; `selectinload` (SQLAlchemy) and `prefetch_related` (Tortoise) ask for it directly — and batch it, if you ask properly. The N+1 lesson ([[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]) is what happens when you don't.
4. **One place describes the database.** Change the model, and the queries follow. (Whether that place also owns your migrations is a decision, below — it does not come free.)
5. **A consistent shape for a team.** Twenty repositories written by twenty people all look alike, which matters more as the team grows.

## What it costs you
<!-- bite: 52676749-5e4f-4f21-a115-26303bef1537 -->

1. **SQL you didn't write and can't easily see.** The queries that matter most here — the guarded `UPDATE` from [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|lesson 013]], a careful join, anything that must use an index — are exactly where generated SQL gets in the way. The fix is its query log (good) and its escape hatch (also good, but now you maintain two styles).
2. **N+1 with a smile.** `order.dish` in a loop reads beautifully in sync code and sends a query per order. ORMs make the expensive thing the easy thing; production teams turn the query log on in development and count.
3. **Magic that fights back.** Updates that silently ignore unset fields, defaults applied somewhere you didn't expect, errors translated into exception types you must learn (SQLAlchemy wraps the asyncpg error; Tortoise wraps it again — [[backend/frameworks/fastapi/02-the-core-backend/014a-sqlalchemy-1-the-menu-store|lesson 014a]] and [[backend/frameworks/fastapi/02-the-core-backend/014c-tortoise-1-the-menu-store|lesson 014c]] each build the one conversion back to our domain errors). Every ORM has a list of these; the skill is knowing yours.
4. **Lock-in.** Your schema now lives in model classes, your queries in their builders. Leaving means rewriting every repository — the same repositories you were trying to save work in.
5. **A second pool, potentially.** SQLAlchemy runs its own async engine and connection pool, separate from the asyncpg pool the main track built. Mixing styles during a migration means two pools against one database; the connection budget has to count both. (Tortoise, built on asyncpg, likewise owns its connections.)
6. **A second migration history.** Mama Put already migrated with the runner from [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|lesson 011]]. Adopting an ORM's migrations without a plan gives you two histories describing one database. Pick one owner deliberately — **these detours keep the lesson-011 runner as the owner in both pairs**, and say so out loud in 014b and 014d.

## The async twists
<!-- bite: 94b9fe7d-a2ca-4e91-ab61-f8fa7d6e0acc -->

In sync Python, an ORM's traps are mostly about speed. In async FastAPI, two of them become errors, and a third becomes a habit:

1. **Lazy loading raises.** SQLAlchemy's async session cannot do implicit I/O: touching an unloaded relationship (`order.dish`) would need a synchronous database call inside your coroutine, so it raises `MissingGreenlet` instead. The fix is to say what you need up front — `selectinload`, `joinedload` — which is good discipline anyway.
2. **The greenlet bridge.** SQLAlchemy's async API is built by running its sync core inside **greenlets** (tiny cooperative threads from the `greenlet` package, which `sqlalchemy[asyncio]` installs). That is an implementation detail you mostly never touch — until a lazy load or a sync-style call crosses the bridge and fails. Knowing the word explains the error messages.
3. **The session is per-request.** An async session wraps a transaction and a connection; it is created, used for one request's work, committed or rolled back, and closed. Models loaded in it **expire** on commit by default (attributes reload on next access — which, in async, is another lazy load waiting to bite). `expire_on_commit=False` in the session factory is the standard FastAPI setting, and 014a uses it.

Tortoise sidesteps the first two twists by being async all the way down (querysets you await; relationships fetched by awaiting `fetch_related`), but the habit is the same: ask for related rows explicitly, count the queries.

## The three choices, in plain words
<!-- bite: c5e958ca-f624-473c-a667-92e196366040 -->

**Staying on asyncpg raw SQL** is not a failure mode. It is what [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|lesson 011]]–[[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|lesson 013]] built, it is common in production FastAPI, and for an API with a handful of repositories it is usually the right amount of machinery. You keep full sight of every query — and in Python, unlike Axum's sqlx, nothing checks your hand-written SQL against the schema at all. That is the honest price list, in both directions.

**SQLAlchemy** is the ecosystem's centre of gravity: Core (typed SQL expressions you still write) under an ORM (sessions, models, relationships). Its async support is real but bridged (above), its tooling is the deepest in Python, and its escape hatch, `text()` with named binds, is respectable SQL. **014a–014b** build it, Core first, ORM where it earns its keep.

**Tortoise ORM** is the async-native alternative: ActiveRecord-style models whose querysets you await, built on asyncpg itself, and the ORM most FastAPI tutorials reach for. It teaches the opposite lesson from SQLAlchemy — models that save themselves, no session, no unit of work — and its migration story (the separate `aerich` tool) is exactly the ownership tension this arc resolves by keeping the lesson-011 runner. **014c–014d** build it.

You will also meet **Peewee** (sync-first, with an async facade) and **Piccolo** (asyncpg-based, schema-first) in the wild. Recognise them; this subject's detours build the two above because they pull in opposite directions.

## When teams switch, and when they stay
<!-- bite: efe3760e-038b-4f2c-9f90-c62dc40c2da8 -->

Switch when the signals pile up: repositories are mostly the same mapping-and-CRUD dance repeated; hand-built SQL keeps breaking (a forgotten placeholder, a leaked column name); schema changes are frequent and you want them checked in one place; new joiners need one consistent way to ask for data.

Stay when the schema is small, the queries are few and special, your hot paths are exactly the ones an ORM makes awkward, or the team reads SQL better than it reads the ORM. "We haven't felt the pain yet" is a complete reason. That is why the main track of this subject stays on asyncpg: you are meant to feel both sides.

## What production actually looks like
<!-- bite: fc2ff4bb-5522-4746-9320-77cf2588a45a -->

Almost never ORM *or* raw SQL. It is ORM for the plain work — create, read by id, list, simple update — and the escape hatch for the rest: the guarded update, the report aggregation, the query that must be one specific join. The repository protocol is what makes this livable: the service calls `place_taking_portions`, and inside that one method the team can drop to raw SQL without touching anything above.

Two habits separate teams who get value from an ORM from teams who get bitten: the query log **on** in development (a page printing hundreds of lines is the N+1 warning), and migrations treated as code — reviewed SQL, applied by one tool, never "sync the schema at startup" against a production database.

## Choosing, on one page
<!-- bite: 5a8f976a-496c-420f-ad4e-4a5682595b6f -->

| | asyncpg (now) | SQLAlchemy Core + ORM | Tortoise |
|---|---|---|---|
| You write | every query, `$1` placeholders | Core expressions, or ORM model calls | method calls on models (`Dish.all()`, `.filter(...)`) |
| Schema lives in | SQL migrations; models must match by hand | `Table` objects / mapped classes you maintain | `Model` classes you maintain |
| Migrations | [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1\|lesson 011]]'s runner | yours, unless you adopt Alembic | yours, unless you adopt aerich |
| Relations | joins you write | `selectinload`, `joinedload` | `prefetch_related`, `fetch_related` |
| Escape hatch | it is all escape hatch | `text()` with named binds | the connection's raw query methods |
| Async, in FastAPI | yes, native | yes, via the greenlet bridge | yes, native (built on asyncpg) |

## Common mistakes
<!-- bite: 17a682a2-baa1-4fe1-a619-e099ef54ba6b -->

1. **Adopting an ORM before feeling any pain.** You cannot judge generated SQL you have never had to write. Finish [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|lesson 013]] first — which you have.
2. **Letting ORM types leak past the repository.** If a service can see a SQLAlchemy row mapping or a Tortoise model instance, the protocol stopped protecting you. Map at the boundary, as `to_dish` does in 014a and 014c.
3. **Lazy-loading relationships in async code.** It is not merely slow with SQLAlchemy — it raises. Ask for related rows up front, every time.
4. **Building raw SQL by string pasting inside the escape hatch.** `text()` with named binds and Tortoise's raw methods still parameterise for you; f-stringing a customer's text into the statement rebuilds the SQL injection from [[backend/frameworks/fastapi/02-the-core-backend/012-data-with-postgres-2|lesson 012]] inside your shiny new ORM.
5. **Two migration histories.** Decide who owns the schema from now on — [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner or the ORM's tool — and say so in the project. The next four lessons show both, on tables that already exist, and keep the runner's.
6. **Believing the ORM prevents N+1.** It prevents *writing* the join by hand. Counting the queries is still your job ([[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]).

## Check your understanding
<!-- bite: 15abbc07-eb9e-4ebb-99bf-8c8900721ea5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8bfb0329" -->
   Put these in order, from "you write every SQL statement" to "the library writes the SQL": asyncpg raw, SQLAlchemy Core, SQLAlchemy ORM / Tortoise.

   - [x] asyncpg raw, SQLAlchemy Core, SQLAlchemy ORM / Tortoise
   - [ ] SQLAlchemy ORM / Tortoise, SQLAlchemy Core, asyncpg raw
   - [ ] SQLAlchemy Core, asyncpg raw, SQLAlchemy ORM / Tortoise
   - [ ] asyncpg raw, SQLAlchemy ORM / Tortoise, SQLAlchemy Core

   <details><summary>Answer</summary>

   asyncpg — you write every query. Core — you still build every query, but as typed expressions. The ORM layers — you call methods on models and they write the SQL (and, in async SQLAlchemy, refuse to lazy-load it for you).

   </details>

2. <!-- q: mcq id="b355fb32" -->
   Which is the production pattern for a guarded `UPDATE` like the last-plate one, in a SQLAlchemy codebase?

   - [ ] Rewrite it as read-check-write in application code, it's clearer
   - [x] Use the ORM/Core where it can express it, and drop to `text()` raw SQL with the exact statement where it can't
   - [ ] Format the values into the SQL string so the ORM can't parameterise it wrongly
   - [ ] Give up the guard and lock the whole table in a transaction instead

   <details><summary>Answer</summary>

   The hybrid: ORM for plain work, the escape hatch for the queries that matter. And the escape hatches here (`text()` named binds, Tortoise's raw methods) still parameterise — pasting values in is the injection from [[backend/frameworks/fastapi/02-the-core-backend/012-data-with-postgres-2|lesson 012]].

   </details>

3. <!-- q: open id="0d91c365" -->
   A teammate says: "We only have two repositories. Let's adopt SQLAlchemy now so we never have to think about SQL." Give the honest two-sided answer.

   <details><summary>Answer</summary>

   The ORM would delete your row mapping and hand-built patch queries and check queries against your tables — real wins. But with two repositories you can see every query today, the guarded update and any report query will fight the ORM anyway, and you take on a second engine/pool, a greenlet bridge, a session lifecycle and a migration question before the repetition exists to pay for them. "We haven't felt the pain yet" is a complete reason to stay.

   </details>

4. <!-- q: gap id="55735c3d" answers="query log" -->
   The habit that catches an ORM's N+1 in development is keeping its ___ on, so a page that prints hundreds of query lines warns you before production does.

   <details><summary>Answer</summary>

   The query log (SQLAlchemy's `echo=True`, or Tortoise's connection logging). Count the queries a page sends; `selectinload`/`prefetch_related` batching turns 51 into 2.

   </details>

5. <!-- q: open id="8f17c07e" -->
   After switching a repository to SQLAlchemy, which parts of Mama Put must not change, and why?

   <details><summary>Answer</summary>

   The `MenuRepository` and `OrdersRepository` protocols, the services and routes above them, and the tests using real databases. The swap happens inside the repository implementation and the construction lines in the lifespan — that is the interface from Structuring a FastAPI App paying off, and it only holds if ORM types are mapped at the boundary, as `to_dish` does.

   </details>

## Practice
<!-- bite: 3ff68b2d-8299-45dc-8a1f-49d67be6a869 -->

Audit your own asyncpg repositories before choosing anything:

1. List every method in `app/menu/pg_repository.py` and `app/orders/pg_repository.py`. Mark each one: plain CRUD, or special (the guarded update, the dynamic patch `SET`, the status change in SQL).
2. For the plain ones, write down what hand-work an ORM would delete — the mapping, the string-building, the placeholder counting.
3. Decide, per method, where your hybrid line would sit: ORM here, raw SQL there. One line each, with a reason.

**Done when** the list exists, every method has a mark and a reason, and you can point at the methods you would never hand to an ORM unguarded.

## Before moving on
<!-- bite: be944e55-83ff-4178-ba74-79fc8289c25a -->

You have a spectrum, switch/stay signals, the async twists, and the hybrid picture. The four optional lessons after this one prove the "what does not change" claim twice, first with SQLAlchemy (014a–014b), then with Tortoise (014c–014d) — each behind the same repository protocols, each forced to face the last plate, and each keeping [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s migration runner as the schema's owner.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]]. **Optional detour, anytime:** [[backend/frameworks/fastapi/02-the-core-backend/014a-sqlalchemy-1-the-menu-store|Optional 014a: SQLAlchemy 1]].

## Related
<!-- bite: e3049478-2ab2-4b9d-b199-0eef588f169e -->

- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] — the count that decides whether the easy ORM code is fast enough
- [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] — the hand-written repositories the optional lessons swap behind their protocols
- [[backend/frameworks/express/02-the-core-backend/014-do-you-need-an-orm|The same lesson in Express]] — Prisma and Drizzle behind `pg` repositories
- [[backend/frameworks/axum/02-the-core-backend/014-do-you-need-an-orm|The same lesson in Axum]] — SeaORM and Diesel behind sqlx stores

## About this lesson
<!-- bite: fd5bda94-5dab-4995-b770-d12395761b42 -->

- **Not run yet:** written on 2026-12-13 without executing code (this lesson changes no code; the Practice audit is the learner's to run). Follow the optional arc in your Mama Put project, fix whatever the run shows in the lessons, then delete this line.
- **Level:** Intermediate. Part of [[backend/frameworks/fastapi/index|FastAPI]], taken after Data with PostgreSQL 3 (013); the optional [[backend/frameworks/fastapi/02-the-core-backend/014a-sqlalchemy-1-the-menu-store|lesson 014a]]–[[backend/frameworks/fastapi/02-the-core-backend/014d-tortoise-2-orders-relations-and-raw-sql|lesson 014d]] fork after it, and the main track continues at 015 with the asyncpg repositories. Written against the asyncpg and PostgreSQL 17 setup of [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|lesson 011]]–[[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|lesson 013]]. Library versions for the following lessons (SQLAlchemy with its asyncio extra, Tortoise ORM) are pinned in their own "About this lesson" sections; check your installed versions against their docs if a name has moved.
