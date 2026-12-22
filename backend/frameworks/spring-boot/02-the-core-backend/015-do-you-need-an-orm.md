---
id: 034cc94e-00c5-4029-ba8d-47dfac523d68
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns database rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 510c685c-ea37-4c06-a8c0-c1134bf4f8ed -->

You should have finished [[backend/frameworks/spring-boot/02-the-core-backend/012-data-with-postgres-1|Data with PostgreSQL 1]], [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2]] and [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]]: tables by Flyway migrations, a pool, a hand-written menu repository, and the orders repository with its transaction and the last plate.

The main track continues at Transactions and Isolation 1 with the Spring JDBC repositories you already have. The optional lessons after this one (015a–015d) build the alternatives. Take them in any order or skip them; each pair starts from where Data with PostgreSQL 3 left you.

After this lesson you will be able to:

1. Place Spring JDBC, Spring Data JPA, jOOQ and MyBatis on the spectrum from "you write every query" to "the library writes the SQL".
2. Name the Spring twists: lazy loading that is legal inside a transaction and an exception outside one, the identity map, and the open-session-in-view setting that can hide both.
3. Name the signals that say a team should switch, and the signals that say it should stay.
4. Describe the hybrid pattern production teams actually use: ORM for the plain work, raw SQL for the queries that matter.
5. Say exactly what does not change when you switch: the repository interfaces, the services, the tests — and the migration owner.

## What an ORM is
<!-- bite: 912caedb-f92a-4d85-ae9b-ef12682d4d36 -->

You now have repositories that write their own SQL by hand, behind interfaces. But why not let a library write it for you? Instead of `SELECT id, name, price_naira, ... FROM dishes WHERE id = :id` and mapping the row yourself, you ask for a dish object and the library builds the query, runs it and hands you the object. In Boot the two serious shapes are **Spring Data JPA** (Jakarta Persistence API, implemented by Hibernate: entities, derived queries, a persistence context) and **jOOQ**, which is not quite an ORM at all — a typed SQL builder generated from your schema, where you still write every query. That difference is the detour.

Think of it like washing plates. Right now Mama Put washes every plate by hand: that is Spring JDBC, and you have seen every corner of every plate. A query builder hands you a better sponge but you still wash. An ORM is a dishwasher: you load it, press start, and clean plates come out — but you do not see inside while it runs, and anything awkward (the guarded update, a careful join) may need hand-washing anyway. **Where the picture stops working:** a dishwasher either cleans a plate or it does not, but an ORM sending the *wrong* queries still returns correct-looking results while quietly doing 51 trips to the database. In sync Spring that failure is sometimes an exception and sometimes merely slow — which is exactly why it needs counting, below.

## Where we stopped
<!-- bite: e0cfcb42-e8d5-41bb-861e-95ab33754c61 -->

Data with PostgreSQL 3 left the Mama Put API on Postgres: Boot's auto-configured Hikari pool, two hand-written repositories behind the `MenuRepository` and `OrdersRepository` interfaces, a transaction that takes portions and writes the order, and the last plate going to exactly one customer. Everything above the repositories — services, controllers, the advice answering in the problem shape — never learned that Postgres exists. Hold on to that. It is the whole reason an ORM detour is cheap from here: every pair that follows swaps *inside* those two interfaces and nowhere else.

## Terms used in this lesson
<!-- bite: fd24a798-d5ee-4941-8992-4618200cce9f -->

1. **ORM**: This is a library that writes SQL for you from your types and maps rows to objects and back. Spring Data JPA with Hibernate is the ORM in this detour. jOOQ sits beside it on the spectrum but is deliberately not one: no lazy loading, no unit of work, SQL still yours.
2. **Entity**: This is JPA's word for a class mapped to one table — fields become columns, the class becomes rows. You write entity classes by hand in 015a, mirroring the Flyway migrations.
3. **Persistence context**: This is JPA's per-transaction workspace, also called a session: it tracks managed entities, remembers which ones it has already loaded (the **identity map** — one object per row per context), and writes changes back at flush time. Its lifetime is the transaction's lifetime. That sentence is half of this lesson.
4. **Lazy loading**: This is fetching related rows only when you first touch them, instead of asking up front. For a JPA `@OneToMany` collection the default is lazy: inside a transaction the touch runs one query; outside one, with the open-session-in-view setting turned off, it throws `LazyInitializationException`.
5. **Escape hatch**: This is the raw-SQL door every serious library here keeps: a native SQL query through JPA's `EntityManager`, or jOOQ's own SQL text with bound parameters. Production code uses it regularly, not reluctantly — the guarded update is its natural home.

## Seeing the spectrum
<!-- bite: 1746e27e-d374-47b6-99e7-ce3636140883 -->

Four ways to reach the same Postgres, from writing everything yourself to letting entities write the SQL — with the pair this subject builds, and the credible pair it declines to.

![Four ways to reach Postgres from Spring Boot: Spring JDBC, where you write every query and map every row; Spring Data JPA with Hibernate, where entities write most of the SQL; jOOQ, typed SQL from classes generated from the schema, where you still write every query; and MyBatis, SQL kept in mapper files and checked only at runtime, named here as the pair not chosen.](../../../images/sb3-orm-spectrum.svg)

## What an ORM buys you
<!-- bite: 93b52c75-b265-43f5-878b-cb31047b7938 -->

Be honest about the wins, because they are real:

1. **No row mapping, no hand-built SQL strings.** `toDish`, the column lists and the dynamic `WHERE` builder from Listing 1 — the fiddliest code in the project — are exactly what an ORM does for you.
2. **Queries checked against your models.** Rename a column in an entity and the compiler finds every query that talked about it. With hand-written SQL, Java checks nothing about `price_naira` at all; a misspelling is a runtime database error. jOOQ closes the same gap from the other side: its generated table classes are checked by the compiler, against code generated from the migrated schema itself.
3. **Relations in one call.** "Orders with their dishes" is a join you assemble by hand today; JPA asks with a fetch join, jOOQ with a typed join — and both batch it, if you ask properly. The N+1 lesson ([[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]) is what happens when you do not.
4. **One place describes the database.** Change the entity (or regenerate the classes), and the queries follow. Whether that place also owns your migrations is a decision, below — in this detour it does not: Flyway stays the owner in both pairs.
5. **A consistent shape for a team.** Twenty repositories written by twenty people all look alike, which matters more as the team grows.

## What it costs you
<!-- bite: 11b3d741-8d17-4ac0-987e-6290d03e1b1b -->

1. **SQL you did not write and cannot easily see.** The queries that matter most here — the guarded `UPDATE` from part 3, a careful join, anything that must use an index — are exactly where generated SQL gets in the way. The fixes are the query log or statistics (good) and the escape hatch (also good, but now you maintain two styles).
2. **N+1 with a smile.** `order.getDish().getName()` in a loop reads beautifully and sends a query per order. ORMs make the expensive thing the easy thing; production teams count the statements in development.
3. **Magic that fights back.** Dirty checking writes changes you made to a managed entity even when you never called save; flush happens at commit, so an exception can surface far from the line that caused it; deletes cascade or refuse depending on annotations you wrote months ago. Every ORM has a list of these; the skill is knowing yours. The detour lessons each build the one conversion back to our domain errors.
4. **Lock-in.** Your schema now lives in entity classes (or generated ones), your queries in their idioms. Leaving means rewriting every repository — the same repositories you were trying to save work in.
5. **A second vocabulary for the same database.** Spring's exception translation helps — a foreign-key refusal is a `DataIntegrityViolationException` from JDBC, JPA and jOOQ alike — but each library wraps on its own terms, and reading the cause chain is a skill per library.

## The Spring twists
<!-- bite: b5c74ffe-b554-46af-876d-0c3c7c7a8fc0 -->

In the async sibling subject (FastAPI), an ORM's lazy-loading trap becomes an error you cannot miss. In sync Spring Boot the same trap wears two faces — an exception, and a slow success — and this section is the detour's whole enforcement story:

![The Spring twists on lazy loading in this subject: one thread per request borrows from the same pool; inside a transaction a lazy touch runs and is counted; outside the boundary, with open-session-in-view off, the first touch throws LazyInitializationException; and within one persistence context the same dish loads once.](../../../images/sb3-sync-twists.svg)

1. **The persistence context lives in the transaction.** JPA entities are managed only while a transaction (or an open session) holds them. Touch a lazy collection or relation *inside* `@Transactional` and Hibernate runs the query — legal, counted, yours to watch. Touch one *after* the boundary closes, with `spring.jpa.open-in-view=false` (the setting this detour uses), and you get `LazyInitializationException`. That exception is the sync mirror of FastAPI's missing-greenlet trap: the framework refusing to conjure a connection out of nothing. It is a gift. The discipline it enforces — map entities to our records *inside* the boundary, let nothing entity-shaped cross it — is the same discipline the JDBC repositories enforce by construction.
2. **Open-session-in-view hides the boundary.** Boot's web default (`spring.jpa.open-in-view=true`) extends the persistence context across the whole request, so lazy touches in a controller or a JSON serializer *work* — while pinning a pooled connection and an open context from the first lazy touch to the last flushed byte. Turning it off is not pedantry; it is what makes the boundary in (1) real, and it is one line in the properties file (015a).
3. **The identity map hides loads.** Within one context, loading dish 7 twice costs one query: the second touch finds the object already tracked. Our counted demo in 015b therefore uses 50 *different* dishes — with one dish repeated 50 times, lazy loading honestly costs 2 statements, not 51, and the picture would lie. Know which case you are in before quoting a count.
4. **Dirty checking writes at flush.** Mutating a managed entity is enough — commit writes it. Convenient for the plain work; alarming the first time a read-only-looking helper changes a row because something, somewhere, called a setter. The detour's repositories map out to records immediately, which keeps the blast radius visible.
5. **Thread-per-request, blocking underneath.** Tomcat's thread-per-request model (Web Frameworks) is what both detour pairs run on, unchanged: JPA borrows the same Hikari pool through Boot's auto-configured `DataSource` — no second pool to budget, a genuine Boot difference from the Flask sibling — and jOOQ executes through that same pool as plain blocking JDBC. Neither pair asks the event loop for anything, because there is no event loop to ask.

jOOQ sidesteps the session entirely — no persistence context, no lazy anything, every fetch an explicit statement you wrote — but the habit is identical: ask for related rows explicitly, count the queries.

## The choices, in plain words
<!-- bite: ce906454-9e89-4d4d-9536-05c72864a44c -->

**Staying on Spring JDBC** is not a failure mode. It is what parts 1–3 built, it is common in production Spring, and for an API with a handful of repositories it is usually the right amount of machinery. You keep full sight of every query — and in Java, unlike Axum's sqlx, nothing checks your hand-written SQL against the schema at all. That is the honest price list, in both directions.

**Spring Data JPA** is Boot's centre of gravity: `spring-boot-starter-data-jpa`, Hibernate underneath (the JPA implementation), Spring Data repositories above. Entities you write by hand, a `JpaRepository` interface Spring Data implements at startup, derived queries from method names, the persistence context doing the rest. Its tooling is the deepest in Java, and every Spring shop you will ever join expects you to know it. **015a–015b** build it.

**jOOQ** is the SQL-first alternative, and this subject's second pair — chosen aloud, against MyBatis, for three reasons. It is **sync-native in the same shape as the main track**: a `DSLContext` over the same pooled `DataSource`, blocking JDBC underneath, thread-per-request above, no session lifecycle to learn before the queries start. It **teaches a genuinely different shape** from JPA rather than a smaller dose of it: you still write every query, but against table classes a code generator built from the Flyway-migrated schema, so the compiler checks column names the way JPA checks entity fields — SQL you can read, checked like code. And it **fits the queries this project actually struggles with**: the guarded update with `RETURNING`, typed joins, Postgres features the builder has not met — jOOQ's surface *is* SQL, so the escape hatch and the front door are the same door. **015c–015d** build it.

**MyBatis** is the credible loser, named plainly so the choice means something. It is sync, Spring-integrated, battle-tested in large enterprises, and its mapper XML (or annotations) keeps SQL where SQL readers live. It loses here on the two axes this detour exists to teach: the compiler checks nothing in an XML statement — a misspelled column is a runtime error, Spring JDBC's exact weakness, kept — and the SQL leaves the Java file, splitting a query across two artifacts a reader must hold at once. A team that already lives in mapper XML should keep living there happily; a learning arc that wants the spectrum's checked end teaches jOOQ. (MyBatis-Plus and the older QueryDSL answer the same questions differently again; recognise them, do not reach for them first.)

## When teams switch, and when they stay
<!-- bite: 0fd88a53-8942-43aa-9431-903a6bee38d0 -->

Switch when the signals pile up: repositories are mostly the same mapping-and-CRUD dance repeated; hand-built SQL keeps breaking (a forgotten bind, a leaked column name); schema changes are frequent and you want them checked in one place; new joiners need one consistent way to ask for data.

Stay when the schema is small, the queries are few and special, your hot paths are exactly the ones an ORM makes awkward, or the team reads SQL better than it reads the ORM. "We haven't felt the pain yet" is a complete reason. That is why the main track of this subject stays on Spring JDBC: you are meant to feel both sides.

## What production actually looks like
<!-- bite: 468a8648-7143-4bcc-9273-bea51211d4f7 -->

Almost never ORM *or* raw SQL. It is the library for the plain work — create, read by id, list, simple update — and the escape hatch for the rest: the guarded update, the report aggregation, the query that must be one specific join. The repository interface is what makes this livable: the service calls `placeTakingPortions`, and inside that one method the team can drop to a native statement without touching anything above.

Two habits separate teams who get value from an ORM from teams who get bitten: the statement count **on** in development (a page printing hundreds of lines is the N+1 warning), and migrations treated as code — reviewed SQL, applied by one tool, never "sync the schema at startup" against a production database. In this detour the one tool is Flyway, for the reason 015b and 015d each state: two histories describing one database is not a plan.

## Choosing, on one page
<!-- bite: 76f71177-2e38-41b3-bf26-60f7b205caba -->

| | Spring JDBC (now) | Spring Data JPA | jOOQ | MyBatis (not chosen) |
|---|---|---|---|---|
| You write | every query + mapping | entity calls, derived queries | typed SQL against generated classes | SQL in mapper XML |
| Schema lives in | SQL migrations | entity classes you maintain | the migrated DB, generated into classes | SQL migrations |
| Migrations | Flyway (ours) | Flyway (ours, `validate`) | Flyway (ours) | Flyway (ours) |
| Relations | joins you write | fetch joins, entity graphs | joins you write, typed | joins/results in XML |
| Escape hatch | it is all escape hatch | native queries via `EntityManager` | it is all escape hatch, typed | it is all escape hatch, unchecked |
| Lazy trap | none (explicit SQL) | `LazyInitializationException` outside a transaction | none (no lazy loading exists) | none (explicit statements) |

## Common pitfalls
<!-- bite: 6a02576c-480a-46a8-95bf-a4496189e426 -->

1. **Adopting an ORM before feeling any pain.** You cannot judge generated SQL you have never had to write. Finish Data with PostgreSQL 3 first — which you have.
2. **Letting entities leak past the repository.** If a controller can touch a lazy collection, the boundary stopped protecting you — and with open-session-in-view on, it will *work* while holding a connection. Map at the boundary, as `toDish` did for rows.
3. **Building raw SQL by string pasting inside the escape hatch.** A native query with bound parameters parameterises for you; pasting values in rebuilds the SQL injection from Data with PostgreSQL 2 inside your shiny new ORM.
4. **Two migration histories.** Decide who owns the schema from now on and say so in the project. These detours keep Flyway as owner in both pairs, and say so in 015b and 015d.
5. **Believing the ORM prevents N+1.** It prevents *writing* the join by hand. Counting the queries is still your job ([[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]).
6. **Quoting counts without the shape.** "Lazy is 51" is true for 50 orders over 50 dishes inside one context, and false (it is 2) for 50 orders over one dish. Count *your* shape.

## Check your understanding
<!-- bite: 898bc97b-7e48-4580-971e-978282d22734 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a8d8aa85" -->
   Put these in order, from "you write every SQL statement" to "entities write the SQL": Spring JDBC, jOOQ, Spring Data JPA.

   - [x] Spring JDBC, jOOQ, Spring Data JPA
   - [ ] Spring Data JPA, jOOQ, Spring JDBC
   - [ ] jOOQ, Spring JDBC, Spring Data JPA
   - [ ] Spring JDBC, Spring Data JPA, jOOQ

   <details><summary>Answer</summary>

   Spring JDBC — you write every query and map every row. jOOQ — you still write every query, but the compiler checks it against generated table classes. Spring Data JPA — you call methods on entities and repositories, and Hibernate writes most of the SQL.

   </details>

2. <!-- q: mcq id="3719a78d" -->
   A JPA service returns entities to the controller, which touches a lazy `@OneToMany` collection while serialising. `spring.jpa.open-in-view=false`. What happens, and what is the correct reading of it?

   - [x] `LazyInitializationException` — the persistence context closed at the transaction boundary; the fix is mapping to records inside the boundary, not turning the setting back on
   - [ ] Nothing; lazy collections load eagerly in controllers
   - [ ] A 500 with the full stack trace sent to the client
   - [ ] The collection loads in a new transaction the framework opens silently

   <details><summary>Answer</summary>

   With open-session-in-view off, the context's lifetime is the transaction's, and touching the collection after it closes throws. The exception is the boundary doing its job: entities belong inside repositories, records outside.

   </details>

3. <!-- q: open id="a576f224" -->
   A teammate says: "We only have two repositories. Let's adopt Spring Data JPA now so we never have to think about SQL." Give the honest two-sided answer.

   <details><summary>Answer</summary>

   JPA would delete your row mapping and dynamic `WHERE` builders and check queries against entities — real wins. But with two repositories you can see every query today, the guarded update and any report query will fight the ORM anyway, and you take on entity lifecycle, flush timing and a boundary discipline before the repetition exists to pay for them. "We haven't felt the pain yet" is a complete reason to stay.

   </details>

4. <!-- q: gap id="e32c0281" answers="count" -->
   The habit that catches an ORM's N+1 in development is keeping a statement ___ on, so a page that prints hundreds of query lines warns you before production does.

   <details><summary>Answer</summary>

   A count (Hibernate statistics, a query log, a counting decorator). Count the statements a page sends; a fetch join or a two-step batch turns 51 into 1 or 2 — for the shape you actually run.

   </details>

5. <!-- q: mcq id="a2a1e7bf" -->
   Why is jOOQ this subject's second pair, over MyBatis?

   - [x] It is sync JDBC underneath with no session to learn, the compiler checks its SQL against classes generated from the migrated schema, and its surface is SQL itself — so the guarded update needs no second style
   - [ ] MyBatis does not support Postgres
   - [ ] jOOQ has no escape hatch, which keeps the code honest
   - [ ] MyBatis requires an event loop

   <details><summary>Answer</summary>

   All three reasons are the spectrum working as designed: a genuinely different shape from JPA (you write the queries), checked by the compiler, on the same blocking pool. MyBatis loses not on competence but on checks: XML statements are verified at runtime only.

   </details>

6. <!-- q: open id="179deb6b" -->
   After switching a repository to JPA, which parts of Mama Put must not change, and why?

   <details><summary>Answer</summary>

   The `MenuRepository` and `OrdersRepository` interfaces, the services and controllers above them, and the tests using the in-memory fakes. The swap happens inside the repository implementation and one profile name — that is the interface from Structuring a Spring Boot App paying off, and it only holds if entities are mapped to records at the boundary, inside the transaction.

   </details>

## Practice
<!-- bite: 0348bc07-f5f0-4241-a177-e14f183e33fa -->

Audit your own Spring JDBC repositories before choosing anything:

1. List every method in `PgMenuRepository` and `PgOrdersRepository`. Mark each one: plain CRUD, or special (the guarded update, the dynamic `WHERE` from Listing 1, the snapshot aggregates).
2. For the plain ones, write down what hand-work a library would delete — the mapping, the string-building, the placeholder discipline.
3. Decide, per method, where your hybrid line would sit: library here, raw SQL there. One line each, with a reason.

**Done when** the list exists, every method has a mark and a reason, and you can point at the methods you would never hand to generated SQL unguarded.

## Before moving on
<!-- bite: 09aa8a5a-0f03-4efa-9d29-ec2be07e1a74 -->

You have a spectrum, switch/stay signals, the Spring twists, and the hybrid picture. The four optional lessons after this one prove the "what does not change" claim twice, first with Spring Data JPA (015a–015b), then with jOOQ (015c–015d) — each behind the same repository interfaces, each forced to face the last plate, and each keeping Flyway as the schema's owner.

If you have not yet read Data with PostgreSQL 3, do that first: [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]] is this detour's starting state, whatever the lesson numbers suggest.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1]]. **Optional detour, anytime:** [[backend/frameworks/spring-boot/02-the-core-backend/015a-spring-data-jpa-1-the-menu-repository|Optional 015a: Spring Data JPA 1]].

## Related
<!-- bite: 84d743dd-0b70-47ad-b9cd-9fb1e70fb84e -->

- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: the count that decides whether the easy ORM code is fast enough
- [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2]]: the hand-written repositories the optional lessons swap behind their interfaces
- [[backend/frameworks/express/02-the-core-backend/014-do-you-need-an-orm|The same lesson in Express]]: Prisma and Drizzle behind `pg` repositories

## About this lesson
<!-- bite: 3a379e00-193d-4961-981e-d51a17d8424e -->

- **Not run yet:** written without executing code in the learner project (this lesson changes no code; the Practice audit is the learner's to run). The detour lessons that follow were compiled in scratch against hand-written stubs for the Spring Data JPA and jOOQ APIs while writing, with every framework behaviour on this batch's live-check list in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`, entry 151: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and that row.

**Level:** Intermediate. Lesson 15 in [[backend/frameworks/spring-boot/index|Spring Boot]], taken after Data with PostgreSQL 3 (014, despite the detour's numbering — see Before you start); the optional lessons 015a–015d fork after it, and the main track continues at 016 with the Spring JDBC repositories. Written against the Spring Boot 3.5.x line and PostgreSQL 17 setup of lessons 012–014. Library versions for the following lessons — the Boot-managed Hibernate and jOOQ versions on that line — are pinned in their own "About this lesson" sections; check your installed versions against their docs if a name has moved.
