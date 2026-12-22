---
id: 39a57ff2-16e3-483b-afed-cca8e6909263
---

# Optional 015d: jOOQ 2: Orders, Joins and Raw SQL

**The jOOQ orders repository is the orders repository rewritten in jOOQ's DSL, keeping the guarded update and its price guarantee.**

## Before you start
<!-- bite: a0ae8b0b-3300-428c-af7b-36385a756cfe -->

You should have [[backend/frameworks/spring-boot/02-the-core-backend/015c-jooq-1-the-menu-repository|Optional 015c: jOOQ 1]] done: classes generated from the Flyway-migrated schema, `DSLContext` injected, menu on jOOQ, orders still on Spring JDBC.

After this lesson you will be able to:

1. Place an order in a Spring transaction whose guarded jOOQ update takes the portions and hands back the price in one statement.
2. Write the kitchen list as one explicit typed join, and count the single statement it sends.
3. Compare both detour pairs' counted shapes in one table — and say why jOOQ has no lazy row in it at all.
4. Reach for parameterised raw SQL when the DSL stops, without reopening SQL injection.

## What the jOOQ orders repository is
<!-- bite: 34c00ca9-be5a-4419-8a4e-c3dc3650ef04 -->

The menu is jOOQ's; orders still run on Data with PostgreSQL 3's transaction. Can the DSL carry the last plate? jOOQ's DSL can say Data with PostgreSQL 3's guarded update almost word for word, price guarantee included, because the DSL's surface *is* SQL. Then the two things every detour must answer: what a real join looks like (the kitchen screen, one typed statement), and where the raw door is, for everything the DSL cannot say.

## Where we stopped
<!-- bite: 15995847-eea0-4d37-9911-638830950661 -->

Mixed kitchen again, other library: `JooqMenuRepository` for the menu, `PgOrdersRepository` for orders — the JDBC original still answering, untouched, on the same pool. The orders swap is the only one left in this branch, and it changes nothing above the repository interface.

## Step 1: the orders repository
<!-- bite: 8c40553e-f080-481a-a038-59f869168bb3 -->

`orders/JooqOrdersRepository.java`. The transaction is the same `TransactionTemplate` boundary as part 3 — jOOQ joins Spring's transaction because its connection provider is the one Boot wired over the shared `DataSource`, so both statements below pin the same single connection the template began with (verify that participation in your logs on the live run; it is the one Boot-mechanics claim here, and LIVE 151 queues it):

```java
package com.mamaput.mamaput.orders;

import static com.mamaput.mamaput.generated.Tables.DISHES;
import static com.mamaput.mamaput.generated.Tables.ORDERS;

import java.time.OffsetDateTime;
import java.util.List;
import java.util.Optional;
import org.jooq.DSLContext;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.support.TransactionTemplate;

@Repository
@Profile("jooq")
public class JooqOrdersRepository implements OrdersRepository {

    private final DSLContext dsl;
    private final TransactionTemplate transactions;

    public JooqOrdersRepository(DSLContext dsl, TransactionTemplate transactions) {
        this.dsl = dsl;
        this.transactions = transactions;
    }

    @Override
    public Optional<Order> placeTakingPortions(long dishId, int quantity) {
        return transactions.execute(status -> {
            Integer priceNaira = dsl.update(DISHES)
                    .set(DISHES.PORTIONS_LEFT, DISHES.PORTIONS_LEFT.minus(quantity))
                    .where(DISHES.ID.eq(dishId)
                            .and(DISHES.AVAILABLE)
                            .and(DISHES.PORTIONS_LEFT.ge(quantity)))
                    .returning(DISHES.PRICE_NAIRTA)
                    .fetchOne(record -> record.get(DISHES.PRICE_NAIRTA));
            if (priceNaira == null) {
                return Optional.<Order>empty();
            }
            return Optional.of(dsl.insertInto(ORDERS)
                    .set(ORDERS.DISH_ID, dishId)
                    .set(ORDERS.QUANTITY, quantity)
                    .set(ORDERS.TOTAL_NAIRTA, priceNaira * quantity)
                    .returning(ORDERS.ID, ORDERS.DISH_ID, ORDERS.QUANTITY,
                            ORDERS.TOTAL_NAIRTA, ORDERS.STATUS, ORDERS.CREATED_AT)
                    .fetchOne(record -> new Order(
                            record.get(ORDERS.ID),
                            record.get(ORDERS.DISH_ID),
                            record.get(ORDERS.QUANTITY),
                            record.get(ORDERS.TOTAL_NAIRTA),
                            record.get(ORDERS.STATUS),
                            record.get(ORDERS.CREATED_AT))));
        });
    }

    @Override
    public Optional<Order> findById(long orderId) {
        return Optional.ofNullable(dsl.select(ORDERS.ID, ORDERS.DISH_ID, ORDERS.QUANTITY,
                        ORDERS.TOTAL_NAIRTA, ORDERS.STATUS, ORDERS.CREATED_AT)
                .from(ORDERS)
                .where(ORDERS.ID.eq(orderId))
                .fetchOne(record -> new Order(
                        record.get(ORDERS.ID),
                        record.get(ORDERS.DISH_ID),
                        record.get(ORDERS.QUANTITY),
                        record.get(ORDERS.TOTAL_NAIRTA),
                        record.get(ORDERS.STATUS),
                        record.get(ORDERS.CREATED_AT))));
    }

    @Override
    public Optional<Order> updateStatus(long orderId, String status) {
        return Optional.ofNullable(dsl.update(ORDERS)
                .set(ORDERS.STATUS, status)
                .where(ORDERS.ID.eq(orderId))
                .returning(ORDERS.ID, ORDERS.DISH_ID, ORDERS.QUANTITY,
                        ORDERS.TOTAL_NAIRTA, ORDERS.STATUS, ORDERS.CREATED_AT)
                .fetchOne(record -> new Order(
                        record.get(ORDERS.ID),
                        record.get(ORDERS.DISH_ID),
                        record.get(ORDERS.QUANTITY),
                        record.get(ORDERS.TOTAL_NAIRTA),
                        record.get(ORDERS.STATUS),
                        record.get(ORDERS.CREATED_AT))));
    }
}
```

Read the transaction once more, because it is part 3 translated almost word for word. The `where(...)` chain is `WHERE id = ? AND available AND portions_left >= ?`. `.returning(DISHES.PRICE_NAIRTA)` is `RETURNING price_naira` — the price comes back from the guarded statement itself, so there is no read-then-charge window, and no escape hatch was needed to keep the guarantee (contrast 015b, where reaching the same statement required leaving the entity API). The only non-obvious spelling is `PORTIONS_LEFT.minus(quantity)`: a field expression rendered as column arithmetic, with `quantity` bound as a parameter exactly like a placeholder. And if the insert throws, the template rolls the decrement back with it, as before.

Notice what the guard is also protecting you from *here*: drop the `ge(quantity)` condition and the decrement does not fail politely — it drives `portions_left` negative, the `CHECK` from `V001` refuses, and your customer gets a 500 instead of a clean "too late". The guard turns a database refusal into your own empty result, and the empty into the service's 422. That ordering — your condition first, the constraint as backstop — is the same one part 3 taught, in every machinery since.

Generated names deserve one sentence: `TOTAL_NAIRTA`, `CREATED_AT`, `DISH_ID` above are exactly the constants `V002` generates (upper-snake from the column names). If your generation spells one differently, your generated sources are the truth and this code follows them — the compiler will tell you in seconds, which is the pair's whole point.

Swap the orders profile selection (`jooq` now selects this adapter) and race two orders for one plate — then twenty for five. Same finish line as parts 3 and 015b: exactly five 201s.

## Seeing it
<!-- bite: 8163f2c4-4e72-4ab9-86e4-d0ed242c8910 -->

One transaction: the guarded update returns the price, the insert charges it, and no row back means the transaction gives up cleanly.

![Placing an order with jOOQ: inside the same Spring transaction as the JDBC track, one guarded UPDATE decrements portions_left only where enough remain and returns price_naira, then the order is inserted at that price; no row back means too late, and the kitchen list is one explicit join in one statement.](../../../images/sb3-jooq-orders.svg)

## Step 2: the kitchen list, as one honest join — and the pairs compared
<!-- bite: d7adfa60-2941-4bbd-804c-814867e0329b -->

The kitchen screen wants order ids with dish names. In jOOQ it is one typed join, written out, every column named by you:

```java
List<String> kitchenLines = dsl.select(ORDERS.ID, DISHES.NAME, ORDERS.QUANTITY, ORDERS.STATUS)
        .from(ORDERS)
        .join(DISHES).on(ORDERS.DISH_ID.eq(DISHES.ID))
        .orderBy(ORDERS.ID.asc())
        .limit(50)
        .fetch(record -> record.get(ORDERS.ID) + " " + record.get(DISHES.NAME)
                + " x" + record.get(ORDERS.QUANTITY) + " " + record.get(ORDERS.STATUS));
```

One statement in the datasource log, fifty orders, whatever the page size — the count you can verify by eye, because the query is yours. There is no lazy variant to fall into: nothing loads unless a fetch asks for it, and nothing throws when a boundary closes, because no boundary was ever holding your objects. That absence is jOOQ's honesty and also its workload: the join you did not write is the dish name you do not have, discovered at compile time (the field is not in the selected record) rather than at the third screen of the kitchen UI.

Now put both pairs' counted shapes in one table — the detour's whole argument in five rows. Counts are the **modelled** shapes from 015b (50 orders, 50 distinct dishes), with the join/two-step shapes counting by construction (one statement you wrote, or two statements you wrote); your statistics and logs on the live run are the confirmation:

| Kitchen list shape | Statements (modelled) | Where the count lives |
|---|---|---|
| JDBC (main track) | 1 — the join you wrote in part 3's style | the SQL text |
| JPA lazy in a loop | 51 (50 distinct dishes; 2 if one dish) | the identity map + touch order |
| JPA two-step (`IN` batch) | 2 | your code, visible |
| JPA `join fetch` | 1 | the `@Query` you declared |
| jOOQ join | 1 | the DSL you wrote |
| jOOQ two-step | 2 | your code, visible |

Read the table by where each number is *decided*. In the jOOQ and JDBC rows, the count is in the query text — reviewable in code review. In the JPA rows, the count is in the mapping (fetch types, loading triggers, context state) — reviewable too, but only by a reader who knows to look at annotations and touch points. Neither is "wrong"; they spend the same review effort in different places. What neither table row permits is *not counting*: the 51 was invisible until somebody counted, in every framework in this vault.

When the "one" side becomes "many" (dishes with all their orders), the join repeats the parent on every child row and you assemble in code — the trade the N+1 lesson walks through, and the case where its batched two-query fix beats one repeat-everything join. jOOQ does not remove that choice; it makes both spellings explicit, which is the most it ever promises.

## Step 3: plain SQL, and where the DSL stops
<!-- bite: 5916e53a-f078-4419-87a2-67d35df063a0 -->

Everything the DSL cannot say — a window function for "each dish's latest order", an `INSERT ... ON CONFLICT` upsert, a Postgres feature the builder has not grown — goes through jOOQ's plain-SQL execution, with binds:

```java
// escape hatch: your SQL text, values bound — never formatted in
List<Long> recentIds = dsl.fetch(
                "SELECT id FROM orders WHERE dish_id = ? ORDER BY id DESC LIMIT 3",
                dishId)
        .map(record -> record.get(ORDERS.ID));
```

Every `?` is a bound parameter, the Data with PostgreSQL 2 rule in jOOQ dress; the SQL text around it is yours and chose nothing from the request. The danger door beside it is the one that renders a string you built — treat any API that takes a finished SQL string assembled from values the way you treated string pasting in part 2: as injection with better branding. Column and table *names* chosen from a request belong in an allow-list lookup (Listing 1's `SORT_COLUMNS`), whatever library wraps the query.

On migrations, the same one-owner rule as 015b: this detour leaves history with Flyway (`V001`, `V002`, and every file after) and uses the generator as a reader of that history. Adopting jOOQ for real means the generated classes become part of the build — regenerated in CI from a migrated database, so drift between code and schema fails the build — while the files that *built* the schema remain Flyway's, reviewed ones. Notice the pattern by now: every detour lesson ends at the same decision, because it is the decision that matters.

## The Java in this lesson
<!-- bite: b03d4068-d902-4a46-b4ee-f67ff0618dbe -->

1. **`DISHES.PORTIONS_LEFT.minus(quantity)`**: A field expression, not a value: the DSL renders column arithmetic with the quantity bound separately. Raw fragments are parameterised by construction; raw *strings* are where injection lives.
2. **`.returning(DISHES.PRICE_NAIRTA).fetchOne(record -> ...)`**: The guarded statement returns the price row, mapped through the same typed record the `SELECT`s use. `priceNaira == null` is the "too late" signal — `fetchOne` on an empty returning result answers null here, which the adapter reads as its empty.
3. **The same `TransactionTemplate` as part 3**: One boundary mechanism across machineries is a deliberate choice in this branch: the transaction story did not change when the query story did, because the connection is Spring's either way. (That jOOQ participates in the ambient transaction as printed is the live-check claim of this lesson.)
4. **The typed join's selected shape**: Declaring which fields come back *is* the mapping — there is no later `toOrder` for a join row, because the row was never an order or a dish, only the kitchen's line. Shape follows screen, stated in the `select`.

## Your project so far
<!-- bite: a9035892-35d4-49a4-97b1-d92c77d0782a -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── generated/                        (from 015c — generated, never edited)
    └── orders/
        ├── PgOrdersRepository.java       (kept for comparison on the main branch)
        └── JooqOrdersRepository.java     ← NEW: @Profile("jooq"), guarded take + insert in one tx
```

Both repositories now answer through jOOQ on this branch, behind the same two interfaces, on the same pool, migrated by the same Flyway files.

## Common pitfalls
<!-- bite: 6032d9bc-f39e-4e72-908c-2877489214b8 -->

1. **Dropping the guard and leaning on the `CHECK`.** Without the `ge(quantity)` condition, too-late becomes a constraint violation and a 500. The guard exists to turn refusal into your own clean empty.
2. **Formatting values into the plain-SQL door.** `?` binds parameterise; string building does not. Anything from the request in a finished SQL string is part 2's injection, verbatim.
3. **Assuming the typed join is free because it is typed.** Types check names, not statement counts. One `select` with a join is one statement by construction — verify in the log anyway, because "by construction" is a claim about your query, and logs are evidence.
4. **Joining when the shape wants a batch.** Dishes-with-orders via one join repeats each dish per order row. Route shape decides: join for "one" relations (order → dish), batch or group-in-code for "many".
5. **Editing generated tables to fix a typo.** Regeneration overwrites it. Fix the column in a Flyway file, regenerate, and let the compiler relocate every use.

## Check your understanding
<!-- bite: caf7b0e4-4416-423f-bd29-c3c71d50d2e0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="74269313" -->
   In the jOOQ transaction, the price is charged at the value from `.returning(DISHES.PRICE_NAIRTA)`. Where did that number come from, and why does it matter?

   - [ ] From a dish read before the transaction, fastest available
   - [x] From the guarded update itself — the same statement that took the portions, inside the transaction
   - [ ] From the client's request body, checked against the menu
   - [ ] From a second `SELECT` after the insert

   <details><summary>Answer</summary>

   The guarded `UPDATE ... RETURNING` hands the price back in the statement that took the portions — Data with PostgreSQL 3's guarantee, kept without leaving the DSL. A separate read would reopen the stale-price window from 015b's naive version.

   </details>

2. <!-- q: open id="823b0e5b" -->
   Remove the `ge(quantity)` condition, keeping everything else. Ada and Bayo order the last plate at once. What does Bayo get now, and from what?

   <details><summary>Answer</summary>

   Not a clean "too late". Bayo's decrement drives `portions_left` to −1, `V001`'s `CHECK (portions_left >= 0)` refuses, and the exception escapes the template — a 500 where part 3 answered 422 `not-enough-portions`. The guard in the `where` turns the refusal into zero rows, which the adapter reads as empty and the service as 422.

   </details>

3. <!-- q: gap id="e6f0fcf8" answers="parameter" | "parameterised" | "parameterized" -->
   In `DISHES.PORTIONS_LEFT.minus(quantity)`, `quantity` is sent as a bound ___ , never pasted into the SQL text — the same protection as Data with PostgreSQL 2's placeholders.

   <details><summary>Answer</summary>

   A parameter (parameterised value). The DSL binds every value it renders; string-built SQL is the door that does not, which is why nothing from the request may be formatted into it.

   </details>

4. <!-- q: mcq id="9021bc7f" -->
   The kitchen list (50 orders with dish names) as the typed jOOQ join sends how many statements?

   - [ ] 51 — one lazy load per order, like JPA's loop
   - [ ] 2 — orders, then dishes
   - [x] 1 — a single join statement, because the query you wrote is the query that runs
   - [ ] 0 — the DSL batches joins automatically

   <details><summary>Answer</summary>

   One. jOOQ has no lazy loading to fall into: the statement count is the query you wrote, visible in the log. The 51 row exists only in the JPA shape, where the count lives in the mapping instead.

   </details>

5. <!-- q: open id="66f6ba73" -->
   When is the batched two-query shape better than the one-query join — in jOOQ or anywhere?

   <details><summary>Answer</summary>

   When the joined side is "many" — dishes with all their orders. A join repeats the parent's columns on every child row (hundreds of rows for tens of dishes), which you then group back in code. Two queries (parents, then children `WHERE dish_id IN (...)`) send less repeated data and assemble simpler. Joins suit "one" relations like order → dish.

   </details>

## Practice
<!-- bite: 90ebf9e1-9d3b-423d-b7e6-d15b2a60a267 -->

1. Build the kitchen list (50 orders with dish names) as the typed join with datasource logging on. Count the statements: it must be 1. Then fetch the same shape the two-step way (orders, then dishes by `IN`) and count again — both numbers should match Step 2's table by construction; write them down with the log lines as evidence.
2. Write the "dish's last 3 orders" query from Step 3's escape hatch as plain SQL with a `?` bind, run it from a scratch endpoint or test, and confirm no value in it is pasted as text.

**Done when** the race gives exactly five 201s in twenty through jOOQ, the join logs exactly one statement, the two-step count beside it matches the table, and the last-three query runs as a single parameterised statement.

## Before moving on
<!-- bite: 9e64562a-300f-47f2-a474-137379b907a3 -->

That completes both ORM detours. You have now run the same repositories three ways — hand-written Spring JDBC, Spring Data JPA, jOOQ — behind one pair of interfaces, and watched the hardest query in the project survive translation twice, with its guarantee intact both times: once by leaving the entity API for one native statement, once without leaving the DSL at all. That was the point of lesson 015's spectrum: the choice is now yours to make with evidence, per project, and to revisit when the signals change. The main track, meanwhile, never moved: it returns to the JDBC repositories and the transaction rules they make visible.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1: Lost Updates and Consistent Reads]] — restocks sent as changes, `SELECT ... FOR UPDATE`, and a summary whose numbers agree, all on the Spring JDBC repositories. The detours do not block it; come back to 015a–015d whenever a real project makes the choice urgent. (And if you have not yet read Data with PostgreSQL 3, lesson 014, it is the main track's own next step back: [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]].)

## Related
<!-- bite: 25bd959b-e239-4024-951f-00f22e863979 -->

- [[backend/frameworks/spring-boot/02-the-core-backend/015c-jooq-1-the-menu-repository|Optional 015c]]: the generated schema and menu repository this builds on
- [[backend/frameworks/spring-boot/02-the-core-backend/015b-spring-data-jpa-2-orders-relations-and-raw-sql|Optional 015b]]: the same last plate through JPA — compare where each library wanted raw SQL
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: join versus batch, and counting the queries

## About this lesson
<!-- bite: ad04d242-f6a3-4f20-886b-1ff23f96915e -->

- **Not run yet:** written without running against a real Spring Boot application (no Maven and no Spring jars locally, and no network installs were made). Every class printed here was compiled while writing against hand-written stubs for the jOOQ API (including the generated constants), and the guarded statement's SQL shape was exercised on the labelled scratch `postgres:16-alpine` — stubs prove syntax and types, NOT the DSL's rendering, transaction participation through Boot's connection provider, or generated names on the pinned line. The statement-count table in Step 2 is modelled arithmetic labelled as such, with the join-counts-by-construction claims and the transaction-participation claim queued in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`, entry 151: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate, optional. Optional lesson 015d in [[backend/frameworks/spring-boot/index|Spring Boot]], part 2 of 2 on jOOQ, completing the optional ORM track (015a–015d) after Data with PostgreSQL 3 (lesson 014). Written against the Boot 3.5.x line's managed jOOQ version over the same pool and Flyway history as the main track, PostgreSQL 17. If your jOOQ version spells a generated constant or a DSL method differently, its generated sources and docs for your version win; the guarded update, the typed join and the transaction boundary are the load-bearing parts.
