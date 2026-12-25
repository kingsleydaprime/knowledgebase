---
id: 39a57ff2-16e3-483b-afed-cca8e6909263
---

# Optional 015d: jOOQ 2: Orders, Joins and Raw SQL

**The jOOQ orders repository is the orders repository rewritten in jOOQ's DSL, keeping the guarded update and its price guarantee.**

## Before you start
<!-- bite: a0ae8b0b-3300-428c-af7b-36385a756cfe -->

You should have finished [[backend/frameworks/spring-boot/02-the-core-backend/015c-jooq-1-the-menu-repository|Optional 015c: jOOQ 1]]: the generated classes are in your project, the menu runs on jOOQ, and orders still run on JDBC.

After this lesson you will be able to:

1. Sell the last plate safely in jOOQ: take the portions and get the price in one statement.
2. Write the kitchen list as one join, and compare it with JPA's 51 statements.
3. Run plain SQL through jOOQ without opening the door to SQL injection.

## What the jOOQ orders repository is
<!-- bite: 34c00ca9-be5a-4419-8a4e-c3dc3650ef04 -->

Ada and Bayo want the last plate again. In JPA (015b) we had to leave the library's normal style and write SQL to get this right. In jOOQ we don't have to leave anything, because its normal style *is* SQL. The careful `UPDATE` from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|lesson 014]] can be written almost word for word.

## Where we stopped
<!-- bite: 15995847-eea0-4d37-9911-638830950661 -->

Under the `jooq` profile, `JooqMenuRepository` serves the menu and `PgOrdersRepository` serves orders. This lesson replaces the second one, so put its profile back to `@Profile("postgres")`.

## Step 1: the orders repository
<!-- bite: 8c40553e-f080-481a-a038-59f869168bb3 -->

`orders/JooqOrdersRepository.java`:

```java
package com.mamaput.mamaput.orders;

import static com.mamaput.mamaput.generated.Tables.DISHES;
import static com.mamaput.mamaput.generated.Tables.ORDERS;

import java.util.List;
import java.util.Optional;
import org.jooq.DSLContext;
import org.jooq.Field;
import org.jooq.Record;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.support.TransactionTemplate;

@Repository
@Profile("jooq")
public class JooqOrdersRepository implements OrdersRepository {

    private static final List<Field<?>> COLUMNS = List.of(ORDERS.ID, ORDERS.DISH_ID,
            ORDERS.QUANTITY, ORDERS.TOTAL_NAIRA, ORDERS.STATUS, ORDERS.CREATED_AT);

    private final DSLContext dsl;
    private final TransactionTemplate transactions;

    public JooqOrdersRepository(DSLContext dsl, TransactionTemplate transactions) {
        this.dsl = dsl;
        this.transactions = transactions;
    }

    static Order toOrder(Record row) {
        return new Order(
                row.get(ORDERS.ID),
                row.get(ORDERS.DISH_ID),
                row.get(ORDERS.QUANTITY),
                row.get(ORDERS.TOTAL_NAIRA),
                row.get(ORDERS.STATUS),
                row.get(ORDERS.CREATED_AT));
    }

    @Override
    public Optional<Order> placeTakingPortions(long dishId, int quantity) {
        return transactions.execute(status -> {
            Integer priceNaira = dsl.update(DISHES)
                    .set(DISHES.PORTIONS_LEFT, DISHES.PORTIONS_LEFT.minus(quantity))
                    .where(DISHES.ID.eq(dishId)
                            .and(DISHES.AVAILABLE)
                            .and(DISHES.PORTIONS_LEFT.ge(quantity)))
                    .returning(DISHES.PRICE_NAIRA)
                    .fetchOne(DISHES.PRICE_NAIRA);
            if (priceNaira == null) {
                return Optional.<Order>empty();
            }
            return dsl.insertInto(ORDERS)
                    .set(ORDERS.DISH_ID, dishId)
                    .set(ORDERS.QUANTITY, quantity)
                    .set(ORDERS.TOTAL_NAIRA, priceNaira * quantity)
                    .returning(COLUMNS)
                    .fetchOptional(row -> toOrder(row));
        });
    }

    @Override
    public Optional<Order> findById(long orderId) {
        return dsl.select(COLUMNS)
                .from(ORDERS)
                .where(ORDERS.ID.eq(orderId))
                .fetchOptional(row -> toOrder(row));
    }

    @Override
    public Optional<Order> updateStatus(long orderId, String status) {
        return dsl.update(ORDERS)
                .set(ORDERS.STATUS, status)
                .where(ORDERS.ID.eq(orderId))
                .returning(COLUMNS)
                .fetchOptional(row -> toOrder(row));
    }
}
```

Read `placeTakingPortions` beside the SQL from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|lesson 014]]:

| SQL | jOOQ |
|---|---|
| `SET portions_left = portions_left - :quantity` | `.set(DISHES.PORTIONS_LEFT, DISHES.PORTIONS_LEFT.minus(quantity))` |
| `WHERE id = :dishId` | `.where(DISHES.ID.eq(dishId)` |
| `AND available` | `.and(DISHES.AVAILABLE)` |
| `AND portions_left >= :quantity` | `.and(DISHES.PORTIONS_LEFT.ge(quantity)))` |
| `RETURNING price_naira` | `.returning(DISHES.PRICE_NAIRA)` |

`ge` is short for "greater than or equal to". If no row matches, `fetchOne` gives `null`, and that means "too late".

The `TransactionTemplate` is the one from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|lesson 014]]. jOOQ joins Spring's transaction by itself, so both statements succeed or fail together. We checked: we made the insert fail on purpose, and the portions went back.

Run with the `jooq` profile and race the orders as in [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|lesson 014]]. We got one 201 and one 422 for one plate, all five times, and five 201s and fifteen 422s for five plates, all three times.

Then we took out the `ge(quantity)` line. The table's own rule still stopped the overselling, but the customer who came second got a 500 instead of a clear 422. The check in the `UPDATE` is there to give a good answer; the rule in the table is the safety net.

## Seeing it
<!-- bite: 8163f2c4-4e72-4ab9-86e4-d0ed242c8910 -->

The update takes the plates and gives back the price. Then the order is saved at that price. If no row comes back, it's too late.

![Placing an order with jOOQ: inside the same Spring transaction as the JDBC track, one guarded UPDATE decrements portions_left only where enough remain and returns price_naira, then the order is inserted at that price; no row back means too late, and the kitchen list is one explicit join in one statement.](../../../images/sb3-jooq-orders.svg)

## Step 2: the kitchen list, as one honest join — and the pairs compared
<!-- bite: d7adfa60-2941-4bbd-804c-814867e0329b -->

The kitchen wants each order with its dish's name. In jOOQ you write the join:

```java
        List<String> kitchenLines = dsl
                .select(ORDERS.ID, DISHES.NAME, ORDERS.QUANTITY, ORDERS.STATUS)
                .from(ORDERS)
                .join(DISHES).on(ORDERS.DISH_ID.eq(DISHES.ID))
                .orderBy(ORDERS.ID)
                .limit(50)
                .fetch(row -> row.get(ORDERS.ID) + " " + row.get(DISHES.NAME)
                        + " x" + row.get(ORDERS.QUANTITY) + " " + row.get(ORDERS.STATUS));
```

Each line looks like `1 Jollof rice x2 pending`. It's one statement however many orders there are, because you wrote one statement. jOOQ has no lazy loading, so nothing more can be sent later.

Here are the ways to load 50 orders for 50 different dishes, side by side. The JPA numbers were counted in 015b. The jOOQ and JDBC numbers are simply how many queries you write:

| Way | Statements | Where you can see it |
|---|---|---|
| JPA, lazy in a loop | 51 | hidden: you must count |
| JPA, two steps | 2 | in your code |
| JPA, `join fetch` | 1 | in the `@Query` |
| jOOQ or JDBC, join | 1 | in your code |

When is a join the wrong choice? When you want each dish with *all* its orders. A join repeats the dish's name and price on every order's row. Two queries, one for the dishes and one for their orders, send less.

## Step 3: plain SQL, and where the DSL stops
<!-- bite: 5916e53a-f078-4419-87a2-67d35df063a0 -->

Sometimes the DSL can't say what you want, or plain SQL is easier to read. jOOQ runs that too:

```java
        List<Long> recentIds = dsl.fetch(
                        "SELECT id FROM orders WHERE dish_id = ? ORDER BY id DESC LIMIT 3", dishId)
                .map(row -> row.get(ORDERS.ID));
```

The `?` is a place for a value, and `dishId` is sent separately. Never build the text with `+` and a value from a request. That is SQL injection again, and jOOQ can't protect you from it. You also lose the compiler's help here: the SQL is only text.

This test runs both queries. Save it as `JooqOrdersTest.java` in the `orders` test folder. `@Transactional` makes Spring undo everything after each test, so your own data is safe:

<details><summary>JooqOrdersTest.java</summary>

```java
package com.mamaput.mamaput.orders;

import static com.mamaput.mamaput.generated.Tables.DISHES;
import static com.mamaput.mamaput.generated.Tables.ORDERS;
import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.jooq.DSLContext;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.transaction.annotation.Transactional;

@SpringBootTest
@ActiveProfiles("jooq")
@Transactional
class JooqOrdersTest {

    @Autowired
    private DSLContext dsl;
    @Autowired
    private OrdersRepository orders;

    private long dishId;

    @BeforeEach
    void oneDishWithFivePortions() {
        dsl.deleteFrom(ORDERS).execute();
        dsl.deleteFrom(DISHES).execute();
        dishId = dsl.insertInto(DISHES)
                .set(DISHES.NAME, "Jollof rice")
                .set(DISHES.PRICE_NAIRA, 1500)
                .set(DISHES.PORTIONS_LEFT, 5)
                .returning(DISHES.ID)
                .fetchOne(DISHES.ID);
    }

    @Test
    void theKitchenList() {
        long orderId = orders.placeTakingPortions(dishId, 2).orElseThrow().id();

        List<String> kitchenLines = dsl
                .select(ORDERS.ID, DISHES.NAME, ORDERS.QUANTITY, ORDERS.STATUS)
                .from(ORDERS)
                .join(DISHES).on(ORDERS.DISH_ID.eq(DISHES.ID))
                .orderBy(ORDERS.ID)
                .limit(50)
                .fetch(row -> row.get(ORDERS.ID) + " " + row.get(DISHES.NAME)
                        + " x" + row.get(ORDERS.QUANTITY) + " " + row.get(ORDERS.STATUS));

        assertEquals(List.of(orderId + " Jollof rice x2 pending"), kitchenLines);
    }

    @Test
    void plainSqlWithBoundValues() {
        long first = orders.placeTakingPortions(dishId, 1).orElseThrow().id();
        long second = orders.placeTakingPortions(dishId, 1).orElseThrow().id();

        List<Long> recentIds = dsl.fetch(
                        "SELECT id FROM orders WHERE dish_id = ? ORDER BY id DESC LIMIT 3", dishId)
                .map(row -> row.get(ORDERS.ID));

        assertEquals(List.of(second, first), recentIds);
    }
}
```

</details>

Flyway still owns the tables, as in every lesson. After each new migration, generate the classes again and commit them with it.

## The Java in this lesson
<!-- bite: b03d4068-d902-4a46-b4ee-f67ff0618dbe -->

1. **`DISHES.PORTIONS_LEFT.minus(quantity)`**: This doesn't calculate anything in Java. It builds a piece of SQL, and Postgres does the sum when it holds the row.
2. **`Integer priceNaira`, not `int`**: An `int` can't be `null`, and here `null` means "no row matched".
3. **`Optional.<Order>empty()`**: The `<Order>` tells the compiler which kind of empty `Optional` you mean, because inside this lambda it can't work it out.
4. **`.fetchOne(DISHES.PRICE_NAIRA)`**: Passing one column gives you that column's value instead of the whole row.

## Your project so far
<!-- bite: a9035892-35d4-49a4-97b1-d92c77d0782a -->

```text
mama-put/
└── src/
    ├── main/java/com/mamaput/mamaput/
    │   ├── generated/                        (from 015c, never edited)
    │   └── orders/
    │       ├── JooqOrdersRepository.java     ← NEW: our OrdersRepository, on jOOQ
    │       └── PgOrdersRepository.java       ← back to @Profile("postgres")
    └── test/java/com/mamaput/mamaput/orders/
        └── JooqOrdersTest.java               ← NEW: the join and the plain SQL
```

## Common pitfalls
<!-- bite: 6032d9bc-f39e-4e72-908c-2877489214b8 -->

1. **Leaving out the `ge(quantity)` check.** The table's rule still refuses, but as a 500.
2. **Reading the price in a separate query first.** It can change before you take the plate. Get it from `returning`.
3. **Pasting values into plain SQL.** Use `?`, always.
4. **Forgetting to run the query.** A jOOQ query does nothing until you call `execute()` or one of the `fetch` methods.
5. **Joining dishes to all their orders.** The dish repeats on every row. Use two queries.

## Check your understanding
<!-- bite: caf7b0e4-4416-423f-bd29-c3c71d50d2e0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="74269313" -->
   The order is charged at the value from `.returning(DISHES.PRICE_NAIRA)`. Where did that number come from, and why does it matter?

   - [ ] From a dish read before the transaction, because that's fastest
   - [x] From the update that took the portions, so it's the price at that exact moment
   - [ ] From the client's request body, checked against the menu
   - [ ] From a second `SELECT` after the insert

   <details><summary>Answer</summary>

   One statement takes the plate and gives back the price, so the price can't change in between.

   </details>

2. <!-- q: open id="823b0e5b" -->
   Remove the `ge(quantity)` condition and keep everything else. Ada and Bayo order the last plate at once. What does Bayo get now, and why?

   <details><summary>Answer</summary>

   A 500. His update would make `portions_left` −1, and the table's `CHECK (portions_left >= 0)` refuses it with an error nobody translates. With the condition, his update simply matches no row, and the service answers 422 `not-enough-portions`.

   </details>

3. <!-- q: gap id="e6f0fcf8" answers="parameter" | "parameterised" | "parameterized" -->
   In `DISHES.PORTIONS_LEFT.minus(quantity)`, `quantity` is sent as a bound ___, never pasted into the SQL text.

   <details><summary>Answer</summary>

   A parameter. jOOQ does this for every value you give the DSL. In plain SQL you do it yourself, with `?`.

   </details>

4. <!-- q: mcq id="9021bc7f" -->
   How many statements does the jOOQ kitchen list send for 50 orders?

   - [ ] 51: one lazy load per order, like JPA's loop
   - [ ] 2: orders, then dishes
   - [x] 1: the join you wrote is the only query that runs
   - [ ] 0: jOOQ remembers the dishes

   <details><summary>Answer</summary>

   One. jOOQ has no lazy loading, so it sends exactly what you write.

   </details>

5. <!-- q: open id="66f6ba73" -->
   When are two queries better than one join?

   <details><summary>Answer</summary>

   When one row has *many* related rows, like a dish with all its orders. The join repeats the dish on every order's row. Two queries, the dishes and then `WHERE dish_id IN (...)`, send each dish once. A join is best when each row has only *one* related row, like an order and its dish.

   </details>

## Practice
<!-- bite: 90ebf9e1-9d3b-423d-b7e6-d15b2a60a267 -->

1. Race twenty orders for five plates under the `jooq` profile, with the commands from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|lesson 014]]. Count the 201s.
2. Take out the `ge(quantity)` line and race again. Write down which status codes changed. Put it back.
3. Write the kitchen list in two steps: load the orders, then load their dishes with `.where(DISHES.ID.in(ids))`. Turn on jOOQ's log, as in 015c, and count the statements.

**Done when** you get exactly five 201s with the condition in place, and your two-step list logs two statements where the join logs one.

## Before moving on
<!-- bite: 9e64562a-300f-47f2-a474-137379b907a3 -->

You have now built the same two repositories three times: on JDBC, on JPA and on jOOQ. The services never noticed. And in all three, the last plate was safe for the same reason: one `UPDATE` that checks and takes together.

So which should you choose? JPA saves the most typing on plain work. jOOQ keeps you closest to the SQL and still checks it. JDBC needs no extra library at all. Any of them is fine, as long as you know what it sends to the database.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1: Lost Updates and Consistent Reads]]. The main track continues from your [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|lesson 014]] project, on JDBC.

## Related
<!-- bite: 25bd959b-e239-4024-951f-00f22e863979 -->

- [[backend/frameworks/spring-boot/02-the-core-backend/015c-jooq-1-the-menu-repository|Optional 015c]]: the generated classes and the menu repository this builds on
- [[backend/frameworks/spring-boot/02-the-core-backend/015b-spring-data-jpa-2-orders-relations-and-raw-sql|Optional 015b]]: the same last plate on JPA
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: join or batch, and counting the queries

## About this lesson
<!-- bite: ad04d242-f6a3-4f20-886b-1ff23f96915e -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1 (jOOQ 3.21.10), Java 21.0.13 and PostgreSQL 18.6. The races, the failed insert and the order routes ran as real requests, and `JooqOrdersTest` runs the join and the plain SQL. Taking out the `ge(quantity)` check broke the race checks, as it should. The jOOQ and JDBC rows of the table in Step 2 are not measured: they're the number of queries written. Practice task 3 was not run.
- **Level:** Intermediate, optional. Part 2 of 2 on jOOQ, in [[backend/frameworks/spring-boot/index|Spring Boot]]. It branches off [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|lesson 014]], after 015c.
