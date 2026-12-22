---
id: 18329fc8-dfb3-451f-bbf8-0bc81b21fc06
---

# Optional 015c: jOOQ 1: The Menu Repository

**A menu repository on jOOQ is the menu repository rewritten with jOOQ, a typed SQL builder whose tables and columns are classes generated from the live schema.**

## Before you start
<!-- bite: 68577a26-172e-4417-af20-82003a6bd1de -->

You should have [[backend/frameworks/spring-boot/02-the-core-backend/015-do-you-need-an-orm|Do You Need an ORM?]] and the finished project from Data with PostgreSQL 3 (lesson 014 in this subject, whatever the detour's numbering suggests): Flyway migrations `V001`/`V002` applied, both JDBC repositories working behind their interfaces. This pair is an independent branch from that same state — put the JPA branch aside; nothing here assumes it.

After this lesson you will be able to:

1. Generate typed table classes from the Flyway-migrated database, and say why generation reads the schema instead of writing it.
2. Implement the same `MenuRepository` interface with the jOOQ DSL — every query still yours, every column checked by the compiler.
3. Swap with a third profile name, `jooq`, keeping exactly one candidate per run.

## What a menu repository on jOOQ is
<!-- bite: e0201811-33e7-4336-92d8-fc49d59ba364 -->

Lesson 015 chose the second pair: jOOQ, SQL you write yourself, checked by the compiler against classes generated from the schema Flyway already owns. What does that look like inside Mama Put? With jOOQ you write queries in a fluent DSL that looks like SQL (`select(...).from(DISHES).where(...)`), and the library renders and runs them through JDBC. The classes you query against — `DISHES`, `ORDERS`, their column constants — are **generated from the live schema** by jOOQ's code generator. So the checking lesson 015 promised has a precise meaning here: rename `price_naira` in the schema, regenerate, and every query naming the old column fails to compile, listing its own locations. Nothing about the queries becomes automatic — no lazy loading exists, no unit of work tracks your entities, because there are no entities. There are records only where you fetch into them.

## Where we stopped
<!-- bite: 5e23d7e7-34cb-41f5-86c8-60ee2a594cd0 -->

The main-track app runs on Spring JDBC: `PgMenuRepository` under `@Profile("postgres")`, the in-memory pair under `@Profile("!postgres")`, one Hikari pool of 10 per process. The jOOQ branch keeps all of it and adds a third implementation per interface, selected by a third profile name. Orders stay on JDBC until 015d; the menu swaps first, as in every detour in this vault.

## Choosing jOOQ as the second pair, out loud
<!-- bite: 6afcd99b-306d-41f1-9ca1-f9a7408418d8 -->

Lesson 015 argued this choice in full; the short version, restated where the code begins so the decision travels with it. Against MyBatis — the other credible sync option — jOOQ wins this subject's two teaching axes: its SQL is **checked at compile time** against generated classes (MyBatis mapper XML is checked at runtime, keeping Spring JDBC's exact weakness), and it is **sync-native over the same pool**, a `DSLContext` bean injected exactly like the `NamedParameterJdbcTemplate` of Data with PostgreSQL 2, blocking JDBC underneath, thread-per-request above. The genuinely different shape it teaches, against JPA's entities: *you* still write every query — the guarded update, the joins, the aggregates — and the compiler verifies the column names. For a project whose hardest queries are SQL-shaped, that is not a smaller dose of the ORM lesson; it is the opposite lesson, learned properly.

## Terms used in this lesson
<!-- bite: c24672c9-76bd-4556-bb17-ec573560080d -->

1. **DSL**: This is a domain-specific language — a small language built for one job. jOOQ's DSL is Java code that reads like SQL: method calls for clauses, column constants for names.
2. **`DSLContext`**: This is jOOQ's entry point, the object you call queries on. Boot auto-configures a bean when jOOQ is on the classpath, over the same `DataSource` as everything else in this app — inject it like the JDBC template was injected, and the pool arithmetic from part 2 does not change.
3. **Generated classes**: This is the code the generator writes from your schema — table classes (`DISHES`, `ORDERS`) with typed column fields. Generated code is build output: never edited, regenerated whenever the schema changes.
4. **Code generation**: This is running the generator against a database (or schema description) to produce those classes. It *reads* structure; it never writes to the database. Flyway remains the only schema writer in this branch too.

## Step 1: install, and generate from the migrated schema
<!-- bite: 938f23b0-3874-4a79-9abd-90b268ad9ba8 -->

Generation has to read a database that already has the tables, so the order of operations is the lesson in miniature: Flyway first (the app's normal startup, or the `V001`/`V002` files applied to your development container), generator second, code third.

The dependency is one line if the Boot parent manages it — check your resolved version against Step 1's live note in About, because jOOQ's packaging under the Boot parent is exactly the sort of thing a live run settles:

```xml
<dependency>
    <groupId>org.jooq</groupId>
    <artifactId>jooq</artifactId>
</dependency>
```

And the generator, as a Maven plugin execution that reads the local container and writes Java sources under `src/main/java` (the shape below is this subject's chosen configuration; exact plugin coordinates and property names on the pinned line are LIVE 151's to confirm):

```xml
<plugin>
    <groupId>org.jooq</groupId>
    <artifactId>jooq-codegen-maven</artifactId>
    <executions>
        <execution>
            <phase>generate-sources</phase>
            <goals><goal>generate</goal></goals>
        </execution>
    </executions>
    <configuration>
        <jdbc>
            <url>jdbc:postgresql://localhost:5432/mama_put</url>
            <user>postgres</user>
            <password>${env.POSTGRES_PASSWORD:mamaput}</password>
        </jdbc>
        <generator>
            <target>
                <packageName>com.mamaput.mamaput.generated</packageName>
                <directory>src/main/java</directory>
            </target>
        </generator>
    </configuration>
</plugin>
```

Run the generate phase and read what arrived before writing a line of your own: `generated/Tables.java`, `generated/tables/Dishes.java`, `generated/tables/Orders.java`, and their record classes. In `Dishes` you will find the column constants this lesson uses — `ID`, `NAME`, `PRICE_NAIRTA` (`price_naira`, upper-snake like its column), `AVAILABLE`, `PORTIONS_LEFT` — each typed (`TableField<DishesRecord, Integer>` and so on), which is the whole checking story in one sentence: a query naming a column that is not there does not compile.

Two disciplines from the sibling subjects, transplanted unchanged. Generated sources are **never edited** — fix the schema (a Flyway file), regenerate. And generation is **read-only against the database**: run it against the development container freely; it cannot create, alter or drop anything, which is why Flyway's ownership survives into this branch untouched.

## Seeing the shape of it
<!-- bite: b8ef3b05-90ce-49f6-994c-484facd72c31 -->

Flyway migrates, the generator reads, the generated classes become the vocabulary, and our adapter speaks the same interface as always.

![jOOQ in Mama Put: Flyway migrates the schema first, the code generator reads that database and writes typed table classes for dishes and orders, and JooqMenuRepository uses the generated DSL against the same MenuRepository interface, so queries are checked by the compiler against the generated classes while you still write every query yourself.](../../../images/sb3-jooq-map.svg)

## Step 2: make room in the profiles
<!-- bite: 3fb7974e-3004-4e32-b58a-844c21634662 -->

The in-memory classes' expression grows its third clause on this branch, exactly as the JPA branch grew its second:

```java
@Profile("!postgres & !jpa & !jooq")
```

One profile per run, one candidate per interface: `postgres` (JDBC), `jpa` (015a–015b's branch), `jooq` (this branch), or none (the lists). The three database branches never run together; they are three answers to one question, kept in one project so the comparison stays honest.

## Step 3: the menu repository, made by the DSL
<!-- bite: fb466732-fad6-4bae-847f-788ff7388758 -->

`menu/JooqMenuRepository.java`. Note first what is *not* here: no session, no entity, no flush — and no lazy anything, because every statement below says explicitly what it fetches. The constructor asks for the context Boot auto-configures, the same shape as `PgMenuRepository`'s template from part 2:

```java
package com.mamaput.mamaput.menu;

import static com.mamaput.mamaput.generated.Tables.DISHES;

import java.util.List;
import java.util.Optional;
import org.jooq.DSLContext;
import org.jooq.exception.DataAccessException;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("jooq")
public class JooqMenuRepository implements MenuRepository {

    private final DSLContext dsl;

    public JooqMenuRepository(DSLContext dsl) {
        this.dsl = dsl;
    }

    @Override
    public List<Dish> list() {
        return dsl.select(DISHES.ID, DISHES.NAME, DISHES.PRICE_NAIRTA,
                        DISHES.AVAILABLE, DISHES.PORTIONS_LEFT)
                .from(DISHES)
                .orderBy(DISHES.ID)
                .fetch(record -> new Dish(
                        record.get(DISHES.ID),
                        record.get(DISHES.NAME),
                        record.get(DISHES.PRICE_NAIRTA),
                        record.get(DISHES.AVAILABLE),
                        record.get(DISHES.PORTIONS_LEFT)));
    }

    @Override
    public Optional<Dish> findById(long dishId) {
        return Optional.ofNullable(dsl.select(DISHES.ID, DISHES.NAME, DISHES.PRICE_NAIRTA,
                        DISHES.AVAILABLE, DISHES.PORTIONS_LEFT)
                .from(DISHES)
                .where(DISHES.ID.eq(dishId))
                .fetchOne(record -> new Dish(
                        record.get(DISHES.ID),
                        record.get(DISHES.NAME),
                        record.get(DISHES.PRICE_NAIRTA),
                        record.get(DISHES.AVAILABLE),
                        record.get(DISHES.PORTIONS_LEFT))));
    }

    @Override
    public Dish create(String name, int priceNaira, int portionsLeft) {
        return dsl.insertInto(DISHES)
                .set(DISHES.NAME, name)
                .set(DISHES.PRICE_NAIRTA, priceNaira)
                .set(DISHES.AVAILABLE, true)
                .set(DISHES.PORTIONS_LEFT, portionsLeft)
                .returning(DISHES.ID, DISHES.NAME, DISHES.PRICE_NAIRTA,
                        DISHES.AVAILABLE, DISHES.PORTIONS_LEFT)
                .fetchOne(record -> new Dish(
                        record.get(DISHES.ID),
                        record.get(DISHES.NAME),
                        record.get(DISHES.PRICE_NAIRTA),
                        record.get(DISHES.AVAILABLE),
                        record.get(DISHES.PORTIONS_LEFT)));
    }

    @Override
    public boolean replace(Dish dish) {
        int changed = dsl.update(DISHES)
                .set(DISHES.NAME, dish.name())
                .set(DISHES.PRICE_NAIRTA, dish.priceNaira())
                .set(DISHES.AVAILABLE, dish.available())
                .set(DISHES.PORTIONS_LEFT, dish.portionsLeft())
                .where(DISHES.ID.eq(dish.id()))
                .execute();
        return changed == 1;
    }

    @Override
    public boolean remove(long dishId) {
        try {
            int changed = dsl.deleteFrom(DISHES)
                    .where(DISHES.ID.eq(dishId))
                    .execute();
            return changed == 1;
        } catch (DataAccessException ex) {
            if ("23503".equals(ex.sqlState())) {
                throw new DishHasOrdersException();
            }
            throw ex;
        }
    }
}
```

Compare with part 2's JDBC original, function by function. The statements are the same SQL — same columns, same `ORDER BY id`, same `RETURNING`-shaped write in `create` — now written as a DSL the compiler reads. Three differences carry the lesson:

1. **The mapping lambda reads typed fields.** `record.get(DISHES.PRICE_NAIRTA)` returns `Integer` because the generated field says so; the JDBC version's `rs.getInt("price_naira")` trusted a string. That is the checked end of the spectrum, in one method signature.
2. **Values are still binds.** `DISHES.ID.eq(dishId)`, `.set(DISHES.NAME, name)` — jOOQ renders SQL with placeholders and sends values separately, the Data with PostgreSQL 2 rule preserved by construction. (The DSL also offers a raw-string execution door; 015d shows its parameterised form and its never-use.)
3. **The refusal translation changed accent again.** A dish with orders refuses with state `23503`; jOOQ surfaces it as `DataAccessException` carrying that state, and the adapter converts it to the same `DishHasOrdersException` — third machinery, same 409. (The exact accessor name for the SQLSTATE on your pinned version is a live-check item; the state code itself is Postgres's, unchanged since part 2.)

Boot's one dependency note, mirroring part 2's: the constructor asks for `DSLContext`, and Boot supplies it over the same auto-configured `DataSource` — no `@Bean` method written here. How Boot registers that bean on the pinned line is, again, LIVE 151's to confirm in the logs.

## Step 4: swap, then rename something on purpose
<!-- bite: 4cf11ffd-4f43-4b62-a780-7e898e902bf0 -->

```bash
export SPRING_PROFILES_ACTIVE=jooq
./mvnw spring-boot:run
```

Walk the menu routes exactly as in 015a Step 5, including the 409 on deleting an ordered dish. Then the drill that justifies the pair: rename nothing in Java — instead, in your development database only, rename the column (`ALTER TABLE dishes RENAME COLUMN price_naira TO price_ngn;` in psql), regenerate, and compile. Every `PRICE_NAIRTA` reference fails with the compiler naming the file and line — the JDBC repository, by contrast, would have compiled happily and failed at runtime on the first request. Restore the column name, regenerate, and the build is green. That compile error list is the entire argument for generated classes, experienced once.

## The Java in this lesson
<!-- bite: bc695be6-bc06-47fe-af51-1b99d3b55a48 -->

1. **`DSLContext` injection**: The context is the query entry point, injected like the template in Data with PostgreSQL 2 — one bean, shared, over the pool everything else uses. No session state rides on it from call to call; the queries are the state.
2. **Static import of `DISHES`**: The generated table class is a constant, imported once, so queries read `DISHES.ID` the way SQL reads column names — and a renamed column breaks the import's *usages*, each located by the compiler.
3. **`.fetch(record -> ...)` / `.fetchOne(record -> ...)`**: The DSL's row-mapping form: each result row (typed, by the fields you selected) becomes our `Dish` in the lambda. No `ResultSet` ever leaves the repository — part 2's boundary, kept.
4. **`.returning(...)` on insert**: The same `RETURNING` idea as the JDBC `create`, spelled in DSL: the written row comes home with its generated id, no second query.
5. **`ex.sqlState()`**: jOOQ's exception carries the database's state code as a first-class accessor — the walk `PgMenuRepository` hand-rolled over cause chains in part 2, here a method call. (Verify the accessor name on your version; see About.)

## Your project so far
<!-- bite: 6e1331c9-4646-4e89-825a-b0142be7aa82 -->

```text
mama-put/
├── pom.xml                                  ← + jooq (managed); codegen plugin reads the migrated DB
├── src/main/java/com/mamaput/mamaput/
│   ├── generated/                           ← BUILD OUTPUT: Tables, DISHES, ORDERS — never edit
│   └── menu/
│       ├── JooqMenuRepository.java          ← NEW: @Profile("jooq"), the DSL adapter
│       ├── InMemoryMenuRepository.java      ← @Profile("!postgres & !jpa & !jooq") on this branch
│       └── (PgMenuRepository, services, controllers unchanged)
```

## Common pitfalls
<!-- bite: eaf8d4e7-4d27-447f-99cb-bdb8cc83e818 -->

1. **Editing generated sources.** The next regeneration overwrites your fix and keeps the bug. Schema changes are Flyway files; classes follow.
2. **Generating from an unmigrated database.** An empty container generates empty classes and compiles beautifully against nothing. Flyway first, generator second — Step 1's order is the pitfall's fix.
3. **Expecting lazy magic.** There is none: a fetch returns what you selected, and touching nothing later costs nothing — and gives you nothing. If a screen needs dish names, the query must say so (015d's join).
4. **Reaching for string-built SQL with values pasted in.** The DSL binds values for you; the raw-string door exists for SQL text you wrote, with binds — never formatted around request values.
5. **Running two data profiles at once.** `jooq,postgres` is ambiguous startup, exactly as `postgres,jpa` was. One answer per run.

## Check your understanding
<!-- bite: b4b001f0-313e-414f-96b8-ea2f15bf99c5 -->

Try each one before you open the answer.

1. <!-- q: gap id="6b32243e" answers="string|text" -->
   `DISHES.PRICE_NAIRTA` makes the compiler check the column name, because the generated field is a typed constant — unlike a mapper XML statement or a hand-written SQL ___, which are checked only when the database parses them.

   <details><summary>Answer</summary>

   A string. Rename the column, regenerate, and every `PRICE_NAIRTA` reference is a compile error with a location; the JDBC and XML spellings fail at runtime instead. That difference is the checked end of lesson 015's spectrum.

   </details>

2. <!-- q: open id="daf493cd" -->
   You run the generator against a fresh, empty development container (Flyway has never run there). What do you get, and what is the fix?

   <details><summary>Answer</summary>

   Classes for an empty schema — it compiles, and every query fails at runtime against missing tables. Generation reads structure, so the fix is ordering: apply the Flyway migrations to that database first (start the app once, or apply the files), then generate.

   </details>

3. <!-- q: mcq id="76cc31c5" -->
   Deleting a dish with orders through jOOQ: walk the error path from database to client.

   - [x] Postgres refuses with state `23503`; the adapter reads it from jOOQ's `DataAccessException` and throws `DishHasOrdersException` — the same 409 as both earlier machineries
   - [ ] Hibernate flushes a cascade and deletes the orders
   - [ ] The delete returns 0 rows and the service invents a 409
   - [ ] The client receives jOOQ's exception message verbatim

   <details><summary>Answer</summary>

   The foreign key refuses in the database, as it has in every machinery; only the accent changed (JDBC's cause-chain walk, JPA's flush translation, here a dedicated accessor). The adapter's conversion to our conflict exception is unchanged.

   </details>

4. <!-- q: mcq id="facdcc30" -->
   Why does this detour keep Flyway as schema owner even though a generator exists?

   - [x] Generation only reads structure into classes; the reviewed, versioned SQL files remain the single history that builds identical tables everywhere
   - [ ] Generators cannot read Postgres schemas
   - [ ] Flyway is faster than generation
   - [ ] jOOQ classes cannot be regenerated after a change

   <details><summary>Answer</summary>

   The generator is a reader, not a writer: it has no migration history, no ordering, no record of what ran where. Flyway's files stay the reviewed source of truth; the classes are their compiled shadow.

   </details>

5. <!-- q: open id="2d234931" -->
   A `SELECT` in the DSL fetches only `DISHES.ID` and `DISHES.NAME`. Later code wants `portionsLeft` from the results. What does the type system say, and what is the honest fix?

   <details><summary>Answer</summary>

   The result records simply have no `PORTIONS_LEFT` field to `get` — the compiler refuses, which is the point. The fix is selecting the column in the query (paying for the data you use), not reaching around the fetch for a second query the type system cannot see.

   </details>

## Practice
<!-- bite: 3b7960fa-1312-45bc-b274-b9715381a0ab -->

1. Rename drill, in your development database only: rename `price_naira` to `price_ngn`, regenerate, compile, and save the compiler's error list. Restore the name, regenerate, confirm green. Write down how many files the compiler named — that list is the checked-schema argument in executable form.
2. With `jooq` active, patch a dish's price, then only its `portionsLeft` to `0`. Switch the datasource log on (your driver's or Boot's SQL logging for this run) and confirm each `UPDATE` sets exactly the columns the DSL call named.

**Done when** the rename drill's error list exists and is understood, the menu behaves identically through jOOQ (including the 409), and a zero-portions patch through the DSL sticks.

## Before moving on
<!-- bite: f6cbfd7d-08f4-4426-b1d8-b38556fe9aa3 -->

The menu is jOOQ's; the SQL in the log is SQL you recognise — because you wrote it, in a checked dialect — and generated classes have been read without being obeyed as editors. Now the hard one: orders, the transaction, the last plate through the DSL, and the counted join for the kitchen screen.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/015d-jooq-2-orders-joins-and-raw-sql|Optional 015d: jOOQ 2]]. **Next (main track, anytime):** [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: 59525c0e-1284-47f7-b9df-13a161e829dd -->

- [[backend/frameworks/spring-boot/02-the-core-backend/015-do-you-need-an-orm|Do You Need an ORM?]]: where jOOQ sits on the spectrum, and why MyBatis lost
- [[backend/frameworks/spring-boot/02-the-core-backend/015a-spring-data-jpa-1-the-menu-repository|Optional 015a]]: the same repository behind JPA, for contrast (entities, flush, lazy loading)
- [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2]]: the hand-written original

## About this lesson
<!-- bite: 6f23310b-9134-475a-a446-3882fa13a930 -->

- **Not run yet:** written without running against a real Spring Boot application (no Maven and no Spring jars locally, and no network installs were made). Every class printed here was compiled while writing against hand-written stubs for the jOOQ API — including a stub for the generated `Tables.DISHES` constants — with the local Java 21; stubs prove syntax, types and the adapter's logic, NOT the DSL's rendering, the generator's output, or Boot's `DSLContext` registration. The pom and plugin configuration shapes, generated class and field names, the `sqlState()` accessor, and every HTTP answer are on this batch's live-check list in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`, entry 151: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate, optional. Optional lesson 015c in [[backend/frameworks/spring-boot/index|Spring Boot]], part 1 of 2 on jOOQ, taken after lesson 015 (and Data with PostgreSQL 3) as an independent branch from the JPA pair. Written against the Boot 3.5.x line's managed jOOQ version over the same auto-configured `DataSource` and pool from Data with PostgreSQL 2, PostgreSQL 17, Flyway remaining the schema owner the generator reads.
