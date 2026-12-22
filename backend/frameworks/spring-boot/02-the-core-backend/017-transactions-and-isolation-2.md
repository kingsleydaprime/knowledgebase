---
id: ef369475-1fd6-4f88-a4c0-d91a2b5fe000
---

# Transactions and Isolation 2: Write Skew, Serializable and Deadlocks

**Write skew is when two transactions read the same rows, each decides from what it read that its own change is allowed, and each writes something different.**

## Before you start
<!-- bite: cd2563bd-ebda-4598-82a8-b3c5ec68eb05 -->

You should have the `@Transactional` service boundary, `SELECT ... FOR UPDATE`, and the Repeatable Read summary from [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1]].

After this lesson you will be able to:

1. Recognise write skew: two transactions that each check a rule, both pass, and together break it.
2. Run a transaction at Serializable, retrying the whole transaction when Postgres refuses it — and say why the annotation from part 1 cannot do the retrying alone.
3. Explain a deadlock, and avoid it by always locking rows in the same order.

## What write skew is
<!-- bite: a4e550a6-eb04-4c9e-975e-29ea28bfbd49 -->

Mama's kitchen can only have 30 plates waiting at once. Checking "is there room?" means adding up many orders — and the order that would break the rule does not exist yet. So what do you lock, when there is nothing to lock? Neither overwrites the other, so no row lock notices — but together they break a rule that each one checked. It is the race Read Committed and even Repeatable Read let through, and the reason the third isolation level exists.

This is part 2 of 2. We add Mama's kitchen limit, watch it break, fix it with Serializable and a retry, and then meet the other way two transactions trip over each other: a deadlock.

## Where we stopped
<!-- bite: cff5458b-d892-4660-a83b-52c09c991bb7 -->

Part 1 fixed lost updates by writing changes instead of totals, and by locking a row with `FOR UPDATE` before deciding. Both worked because there was one row everyone touched: the dish, or the order. The kitchen limit has no such row. It is a sum over orders that are still pending — including, fatally, the one Ada is about to insert.

## Think of it like this
<!-- bite: d9e91849-da9f-4b13-bbc8-53730428b0ab -->

Mama's rule: no more than 30 plates on the pass at once, or food goes cold before anyone collects it. Two waiters each glance at the pass. Each counts 28 plates. Each thinks "2 more is fine" and puts down 2. Now there are 32.

Neither waiter moved the other's plates. Neither did anything wrong by their own count. The rule broke in the gap between counting and putting down, because they counted the same thing and added different things.

**Where the picture stops working.** In a kitchen, the second waiter would see the first one's plates land. Two transactions at Repeatable Read each see their own snapshot, taken before the other's plates landed, until both commit. Only Serializable notices that their two counts cannot both have been true.

## Terms used in this lesson
<!-- bite: 99310062-b58a-4406-8291-895c37581964 -->

1. **Write skew**: This is two transactions reading overlapping data, writing different rows, and together breaking a rule each one checked.
2. **Serializable**: This is the isolation level where Postgres guarantees the result is the same as if the transactions had run one after another, in some order. When it cannot arrange that, it refuses one of them.
3. **Serialization failure**: This is the error Postgres gives the transaction it refuses, with code `40001`. It means "nothing was saved; run me again".
4. **Deadlock**: This is two transactions each holding a lock the other is waiting for. Neither can go on, so Postgres stops one with code `40P01`.

## Step 1: the kitchen limit, and how it breaks
<!-- bite: d097bd4c-ce02-4151-bd73-353d276d3c78 -->

The rule goes into `placeTakingPortions` from part 3, before the guarded update, inside the same template transaction. The constant lives with the job it guards, and the refusal is a named exception — the repository throwing a business refusal is already this codebase's pattern (`DishHasOrdersException` in part 2):

```java
// orders/KitchenFullException.java (kind RULE_BROKEN, code kitchen-full)
public class KitchenFullException extends ApiException {

    public KitchenFullException() {
        super(ErrorKind.RULE_BROKEN, "kitchen-full",
                "The kitchen is full right now. Try again in a few minutes.");
    }
}
```

```java
    private static final int KITCHEN_LIMIT = 30;
    // inside placeTakingPortions, first statement of the lambda:
        long waiting = jdbc.queryForObject(
                "SELECT coalesce(sum(quantity), 0) FROM orders WHERE status = 'pending'",
                Map.of(), Long.class);
        if (waiting + quantity > KITCHEN_LIMIT) {
            throw new KitchenFullException();
        }
        // ... the guarded UPDATE and the INSERT, exactly as in Data with PostgreSQL 3
```

The service does not change: the exception is a runtime `ApiException`, so the template rolls the (so-far empty) transaction back as it escapes, and the advice answers 422 `kitchen-full`. The in-memory implementation checks the same sum over its own list before taking portions, inside its synchronized job.

Now the lunch rush. 28 plates are waiting. Ada orders 2 jollof and Bayo orders 2 rice, at the same moment, in two transactions:

1. Ada's transaction sums the pending plates: 28. 28 + 2 is fine.
2. Bayo's transaction sums the pending plates: 28. Ada has not committed, so he cannot see her order. Fine.
3. Ada's takes 2 jollof and inserts her order. Commits.
4. Bayo's takes 2 rice and inserts his order. Commits.

**32 plates are waiting.** The two transactions touched *different* dish rows and inserted *different* order rows, so no row lock ever made one wait for the other. Can part 1's tools fix it? Not well. `FOR UPDATE` can lock the pending orders that exist, but the danger is the order that does not exist yet — Ada's new row (and Postgres refuses `FOR UPDATE` alongside an aggregate sum anyway). Repeatable Read gives each transaction a steadier snapshot, but both snapshots still say 28.

## Seeing write skew
<!-- bite: 545964d5-d2d8-4727-8cab-38a6b50559fb -->

Ada's and Bayo's orders against the 30-plate limit, first as they break it, then as Serializable prevents it.

![28 plates waiting and a limit of 30: at Read Committed, Ada and Bayo each count 28, each add 2 to different rows, both commit, and 32 plates are waiting; at Serializable, Ada commits, Bayo's commit is refused with 40001, his retry counts 30, and he is told the kitchen is full.](../../../images/sb3-write-skew.svg)

## Step 2: Serializable, and trying again
<!-- bite: 6561965d-db7f-4c9d-b999-0ee8a3afd43c -->

At **Serializable**, Postgres watches what each transaction read and what each one wrote. If Ada's writes change what Bayo read (his sum), and the two cannot be put in an order that gives the same result, it refuses one of them with state `40001`. Nothing of that transaction is saved. That refusal is not a bug; it is Postgres saying "run me again" — and when Bayo's transaction *does* run again, Ada's order has committed, the sum says 30, and he gets `kitchen-full`. Correct.

So Serializable always comes with a retry, and a retry is where the annotation from part 1 reaches its limit. `@Transactional(isolation = SERIALIZABLE)` on a service method would faithfully begin, and faithfully start over never: when `40001` escapes, the proxy rolls back and the exception goes to the client. Retrying means *starting a fresh transaction and running the whole body again*, which from inside the proxy is a self-call — and self-calls bypass proxies entirely (part 1's pitfall 6, now with consequences). The explicit form is the template from part 3, in a small shared helper. `shared/Transactions.java`:

```java
package com.mamaput.mamaput.shared;

import java.sql.SQLException;
import java.util.Set;
import java.util.concurrent.ThreadLocalRandom;
import java.util.function.Supplier;
import org.springframework.stereotype.Component;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.TransactionDefinition;
import org.springframework.transaction.support.DefaultTransactionDefinition;
import org.springframework.transaction.support.TransactionTemplate;

@Component
public class Transactions {

    private static final Set<String> RETRYABLE = Set.of("40001", "40P01");

    private final PlatformTransactionManager transactionManager;
    private final TransactionTemplate plain;

    public Transactions(PlatformTransactionManager transactionManager) {
        this.transactionManager = transactionManager;
        this.plain = new TransactionTemplate(transactionManager);
    }

    /** One Read Committed transaction around the work. */
    public <T> T inTransaction(Supplier<T> work) {
        return plain.execute(status -> work.get());
    }

    /** Serializable, retried whole up to 3 attempts on 40001 / 40P01 only. */
    public <T> T inSerializable(Supplier<T> work) {
        var definition = new DefaultTransactionDefinition();
        definition.setIsolationLevel(TransactionDefinition.ISOLATION_SERIALIZABLE);
        var template = new TransactionTemplate(transactionManager, definition);
        for (int attempt = 1; attempt <= 3; attempt++) {
            try {
                return template.execute(status -> work.get());
            } catch (RuntimeException ex) {
                String state = sqlStateOf(ex);
                if (state == null || !RETRYABLE.contains(state) || attempt == 3) {
                    throw ex;
                }
                sleepBackoff(attempt);
            }
        }
        throw new IllegalStateException("unreachable: the loop above always returns or throws");
    }

    private static void sleepBackoff(int attempt) {
        long base = 20L * (1L << attempt);              // 40 ms after attempt 1, 80 ms after attempt 2
        long wait = base + ThreadLocalRandom.current().nextLong(20L);
        try {
            Thread.sleep(wait);
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("interrupted while retrying a transaction", interrupted);
        }
    }

    public static String sqlStateOf(Throwable thrown) {
        for (Throwable cause = thrown; cause != null; cause = cause.getCause()) {
            if (cause instanceof SQLException sql && sql.getSQLState() != null) {
                return sql.getSQLState();
            }
        }
        return null;
    }
}
```

Read the retry with the rules in mind, because each line is one:

1. **The whole transaction runs again, from the start.** The loop re-executes `work` against a fresh transaction — the sum is read again, or the retry would decide from the old 28 and break the rule it exists to save.
2. **Only `40001` and `40P01` retry.** A `KitchenFullException` carries no SQLSTATE, so it fails the `RETRYABLE` test and propagates on the first attempt — correctly: retrying a full kitchen just fills it three times. Any other database failure propagates too.
3. **Nothing outside the database happens inside `work`.** No email, no payment call, no queue message. A retried transaction would do it twice. Side effects happen after the commit returns (the jobs and events arcs show the safe shapes).
4. **Few tries, growing random wait.** Two busy transactions retrying at the same instant clash again; the base wait doubles (40 ms, then 80 ms) and the random 0–19 ms keeps them apart.
5. **Every transaction that can break the rule must be Serializable.** Postgres only checks Serializable transactions against each other. `placeTakingPortions` switches its template for this helper — one constructor change in `PgOrdersRepository`, from `TransactionTemplate` to `Transactions`, and the lambda calls `transactions.inSerializable(...)` instead of `transactions.execute(...)`. And `changeQuantity`, which can also add plates, leaves its `@Transactional` behind for the same helper:

```java
    public Order changeQuantity(long orderId, int quantity) {
        if (quantity < 1 || quantity > 20) {
            throw new BadQuantityException();
        }
        try {
            return transactions.inSerializable(() -> {
                Order order = ordersRepository.findByIdForUpdate(orderId)
                        .orElseThrow(() -> new OrderNotFoundException(orderId));
                if (!"pending".equals(order.status())) {
                    throw new OrderNotPendingException();
                }
                int delta = quantity - order.quantity();
                if (delta != 0 && ordersRepository.pendingPlates() + delta > KITCHEN_LIMIT) {
                    throw new KitchenFullException();
                }
                if (delta == 0) {
                    return order;
                }
                int priceNaira = ordersRepository.adjustPortions(order.dishId(), delta)
                        .orElseThrow(() -> new NotEnoughPortionsException(
                                menuService.getOrThrow(order.dishId()).name(), quantity));
                ordersRepository.setQuantity(orderId, quantity, priceNaira * quantity);
                return new Order(orderId, order.dishId(), quantity, priceNaira * quantity,
                        order.status(), order.createdAt());
            });
        } catch (RuntimeException ex) {
            if ("40001".equals(Transactions.sqlStateOf(ex))) {
                throw new BusyTryAgainException();
            }
            throw ex;
        }
    }
```

`pendingPlates()` is one more primitive on `OrdersRepository` (the sum query above; a list sum in memory). The kitchen marking an order ready only *lowers* the load, so `updateStatus` stays at Read Committed — Serializable is spent only where a rule can break.

If all three attempts are refused, the last `40001` escapes the helper. Both call sites above translate it — the pattern is shown on `changeQuantity`; `placeTakingPortions` in `PgOrdersRepository` does the same around its helper call — into `BusyTryAgainException` (kind `CONFLICT`, code `busy-try-again`: "Lots of orders right now. Please try again."), a 409 the client can simply retry. Refusals at Serializable are normal traffic, not errors to hide in a 500.

There is a second way to protect this rule, named here so the choice is conscious: keep one row holding the number of pending plates, and change it with part 3's trick (`UPDATE kitchen SET pending = pending + :n WHERE pending + :n <= 30`). Then the rule lives on one row and plain row locks suffice, faster under heavy load — but every path that changes pending plates must remember to update that row, forever. Serializable needs no extra bookkeeping. For Mama Put's traffic, Serializable is the simpler choice; the counter row is the documented alternative when the refusals come often enough to measure.

## Step 3: two transactions waiting for each other
<!-- bite: 802a4fdd-f957-4627-a92e-860ade22b3dd -->

The kitchen tablet now restocks several dishes at once at the start of a shift: `POST /menu/restock` with a list of changes, in one transaction, one relative update per dish. Tunde's tablet sends jollof then rice. Kemi's sends rice then jollof. At the same moment: Tunde locks jollof (id 1) and holds it; Kemi locks rice (id 2) and holds it; Tunde now wants rice and waits; Kemi now wants jollof and waits. Each waits for the other, forever — a **deadlock**. Postgres checks for one after a second of waiting (its `deadlock_timeout`), finds the circle, and stops one transaction with `40P01`. The other carries on.

The retry helper would cope — `40P01` is in `RETRYABLE` — but better is never to deadlock. A deadlock needs two transactions taking the same locks **in different orders**, so the fix is to always take them in the same order. Sorting the batch by dish id before touching any row:

```java
    @Override
    public List<Dish> restockMany(List<RestockItem> items) {
        List<RestockItem> sorted = items.stream()
                .sorted(Comparator.comparingLong(RestockItem::dishId))
                .toList();
        return transactions.inTransaction(() -> {
            List<Dish> updated = new ArrayList<>();
            for (RestockItem item : sorted) {
                List<Dish> rows = jdbc.query(
                        "UPDATE dishes SET portions_left = portions_left + :add WHERE id = :dishId "
                                + "RETURNING " + COLUMNS,
                        Map.of("dishId", item.dishId(), "add", item.add()),
                        (rs, rowNum) -> toDish(rs));
                if (rows.isEmpty()) {
                    throw new DishNotFoundException(item.dishId());
                }
                updated.add(rows.get(0));
            }
            return updated;
        });
    }
```

This is `PgMenuRepository`'s new method (the constructor gains the `Transactions` helper beside its template — injecting the helper, not a second template, keeps one place that knows how boundaries are drawn). Now both tablets lock jollof first. Kemi's transaction waits *at jollof, before it holds rice*, so Tunde can finish. Waiting is not deadlocking. The records are two lines in `menu/` (`RestockItem(long dishId, int add)`, `RestockBatch(List<RestockItem> items)`), the service validates each `add` is nonzero with part 1's `BadRestockException`, and a missing dish aborts the batch — the thrown `DishNotFoundException` is runtime, so the helper's transaction rolls every earlier update in the batch back with it. All-or-nothing, in the direction a kitchen tablet sending a shift's restock would want. (The sibling Express lesson, by contrast, silently skips a missing dish and answers 200 with the rest; stated here so the divergence is a choice you can disagree with knowingly.) The in-memory implementation sorts and applies under its one synchronized lock, validating the whole batch before changing any row.

## Seeing the deadlock
<!-- bite: 0c4971ca-da71-4fb5-b9ad-aec8d221d062 -->

Two batch restocks, in opposite orders and in the same order.

![Tunde's batch locks jollof then wants rice while Kemi's locks rice then wants jollof: each waits for the other in a circle until Postgres stops one with 40P01 after a second; sorted by dish id, both lock jollof first, so Kemi waits before holding anything and Tunde finishes.](../../../images/sb3-deadlock.svg)

## Step 4: testing a race
<!-- bite: bb537f85-faa7-4b7b-98b2-3f37857b2126 -->

A race needs two connections and a pause in the middle, or it passes by luck. Testing 2 sets up database tests properly; for now, one test that interleaves two connections on a single thread — deterministic, because the test itself decides the order of statements — in `orders/KitchenLimitRaceTest.java`:

```java
package com.mamaput.mamaput.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.sql.Connection;
import java.sql.SQLException;
import java.sql.Statement;
import javax.sql.DataSource;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

@SpringBootTest
class KitchenLimitRaceTest {

    @Autowired
    DataSource dataSource;

    private static final String SUM =
            "SELECT coalesce(sum(quantity), 0) FROM orders WHERE status = 'pending'";

    @Test
    void serializableRefusesTheSecondOrderThatBreaksTheLimit() throws Exception {
        try (Connection ada = dataSource.getConnection();
             Connection bayo = dataSource.getConnection()) {
            ada.setAutoCommit(false);
            bayo.setAutoCommit(false);
            ada.setTransactionIsolation(Connection.TRANSACTION_SERIALIZABLE);
            bayo.setTransactionIsolation(Connection.TRANSACTION_SERIALIZABLE);
            try (var s1 = ada.createStatement(); var s2 = bayo.createStatement()) {
                assertEquals(28, sumOn(s1));
                assertEquals(28, sumOn(s2));                 // both have now read the load
                s1.executeUpdate("INSERT INTO orders (dish_id, quantity, total_naira) "
                        + "VALUES (1, 2, 3000)");
                ada.commit();
                // Bayo's insert or his commit is refused: Postgres may notice at either one.
                SQLException refused = assertThrows(SQLException.class, () -> {
                    s2.executeUpdate("INSERT INTO orders (dish_id, quantity, total_naira) "
                            + "VALUES (2, 2, 2400)");
                    bayo.commit();
                });
                assertEquals("40001", refused.getSQLState());
            }
            bayo.rollback();
        }
    }

    private int sumOn(Statement statement) throws Exception {
        var rs = statement.executeQuery(SUM);
        rs.next();
        return rs.getInt(1);
    }
}
```

The two begins and the two sums happen before either insert, exactly the moment the race needs; whichever of Bayo's two statements Postgres refuses, the assertion passes. Run the beginnings at Read Committed (change both `setTransactionIsolation` calls) and the assertion fails: both commit, and 32 plates wait. That failing version is worth seeing once. (The test assumes 28 plates pending and a dish 2 to order against, and leaves Ada's order behind — Testing 2 gives each test a clean database. The `sumOn` helper is written out rather than clever, because in a race test the boring code is the readable code.)

## The Java in this lesson
<!-- bite: 81b68025-771c-48c1-86c5-c30dc57966aa -->

1. **`Supplier<T> work` and `template.execute(status -> work.get())`**: The helper takes the caller's body as a supplier and hands it to a fresh template per attempt. `Supplier` cannot throw checked exceptions — which fits, because business refusals here are runtime exceptions, and a checked one inside a retry loop would be a design smell worth a compile error.
2. **`new TransactionTemplate(transactionManager, definition)` per relationship**: `DefaultTransactionDefinition` carries the isolation choice; building the template inside `inSerializable` (rather than mutating a shared one) is what keeps concurrent retries from sharing definitions. The injected `PlatformTransactionManager` is Boot's auto-configured one — the same bean behind the `@Transactional` proxies of part 1.
3. **`sqlStateOf` walking `getCause()`**: Spring translates the driver's `40001` into its own exception family on the way up; the state code survives in the cause chain. The retry decision reads the *database's* verdict, not the translation's name — the same walk part 2 built for `23503`, now shared.
4. **`ThreadLocalRandom` jitter and interrupt restore**: Randomising the wait keeps two refused transactions from colliding on every retry; restoring the interrupt flag before rethrowing is the etiquette a sleeping library owes its caller.
5. **The interleaved test**: Two connections, one thread, statements in an order the test chooses. Races become deterministic the moment the interleaving is written down — which is also why production races, whose interleavings nobody wrote down, are the hard ones.

## Your project so far
<!-- bite: fca2d1f6-e7d1-4a8a-b548-4bc024c9d6ad -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── shared/
    │   └── Transactions.java              ← NEW: inTransaction + inSerializable retry (40001/40P01)
    ├── menu/
    │   ├── RestockItem.java, RestockBatch.java  ← NEW: the batch records
    │   ├── MenuRepository.java            ← + restockMany(items)
    │   ├── PgMenuRepository.java          ← sorted batch, one transaction, all-or-nothing
    │   └── MenuController.java            ← POST /restock (staff-guarded write)
    └── orders/
        ├── KitchenFullException.java      ← NEW: RULE_BROKEN kitchen-full
        ├── BusyTryAgainException.java     ← NEW: CONFLICT busy-try-again (retries exhausted)
        ├── OrdersRepository.java          ← + pendingPlates()
        ├── PgOrdersRepository.java        ← limit check inside inSerializable; 40001 -> busy
        ├── InMemoryOrdersRepository.java  ← same limit; synchronized
        ├── OrdersService.java             ← changeQuantity via inSerializable (no annotation)
        └── KitchenLimitRaceTest.java      ← NEW: two connections, one refused 40001
```

Only the changed and new files are shown. Mama Put now keeps rules that span many rows — and the orders keep coming.

## Common pitfalls
<!-- bite: bcf52604-f039-435c-b6f2-54fd6ced775f -->

1. **Serializable without a retry.** Refusals are normal at this level. Without the loop, `40001` reaches customers as a 500 instead of a correct second attempt.
2. **Retrying only the last statement.** The decision was made from an earlier read. Run the whole transaction again from `BEGIN`, or the retry decides from the old 28.
3. **Side effects inside a retried transaction.** The email goes out twice, the payment call happens twice. Outside the database, only after commit.
4. **Making only some of the rule's transactions Serializable.** Postgres checks Serializable transactions against each other only. Every path that can add plates — placing, and editing quantity upward — must check the limit at Serializable. Marking ready only lowers the load and stays Read Committed.
5. **Locking the same rows in opposite orders.** That is how deadlocks are manufactured. Sort first; wait, don't circle.
6. **Retrying business refusals.** `kitchen-full` is a correct answer, not a collision. Only `40001` and `40P01` mean "again", and the helper's SQLSTATE test is what keeps the two apart.

## Check your understanding
<!-- bite: 0e48101d-16ae-4213-ac2b-d9a81eaadc28 -->

Try each one before you open the answer.

1. <!-- q: exact id="4d24e277" answer="32" -->
   28 plates are waiting, and the limit is 30. Ada orders 2 jollof and Bayo orders 2 rice at the same moment, at Read Committed. How many plates are waiting when both commit?

   <details><summary>Answer</summary>

   `32`. Each counted 28 before the other committed, each added 2 to a different dish row, and no row lock ever made either wait — write skew, the rule broken by two correct-looking decisions.

   </details>

2. <!-- q: gap id="be600df2" answers="40001" -->
   The Postgres error code for a serialization failure, which means "nothing was saved; run me again", is ___.

   <details><summary>Answer</summary>

   `40001`. A deadlock is `40P01`. The retry helper retries both — and nothing else.

   </details>

3. <!-- q: mcq id="1387cb5a" -->
   At Serializable, Bayo's transaction is refused with `40001`. What should the code do?

   - [x] Run the whole transaction again from the beginning, a few times at most, with a growing random wait
   - [ ] Run only the failed `INSERT` again
   - [ ] Tell Bayo his order was placed
   - [ ] Switch to Read Committed and try again

   <details><summary>Answer</summary>

   Run the whole transaction again. Nothing was saved, and the retry must re-read the sum: it will now see Ada's order, count 30, and answer `kitchen-full` — the correct refusal, reached the honest way.

   </details>

4. <!-- q: exact id="d9467040" answer="40" accept="40ms" -->
   `Transactions.inSerializable` backs off with base `20 × 2^attempt` milliseconds after a failed attempt. What is the base wait after the first failed attempt, in milliseconds?

   <details><summary>Answer</summary>

   `40`: attempt 1 fails, base = 20 × 2 = 40 ms (plus 0–19 ms jitter). After attempt 2 the base is 80 ms. Three attempts therefore wait at most about 120 ms of base time before the third try — then `busy-try-again`, not a fourth attempt.

   </details>

5. <!-- q: open id="c7c951e7" -->
   Why must no email be sent inside the function passed to `inSerializable`?

   <details><summary>Answer</summary>

   Because that function can run more than once. If the first attempt sends the email and is then refused with `40001`, the retry sends it again, though only one order was ever saved. Anything outside the database happens after the commit returns.

   </details>

6. <!-- q: mcq id="67ab11ed" -->
   Tunde's batch locks jollof then rice. Kemi's locks rice then jollof. What stops them deadlocking?

   - [x] Sorting each batch by dish id, so both lock jollof first and Kemi waits holding nothing
   - [ ] Running both at Serializable
   - [ ] A longer `deadlock_timeout`
   - [ ] Locking both dishes with `FOR UPDATE` first

   <details><summary>Answer</summary>

   A deadlock needs the same locks taken in opposite orders. Sorted, Kemi waits at jollof before holding rice, so Tunde finishes and releases both. Serializable changes what Postgres checks, not the order locks are taken in.

   </details>

7. <!-- q: open id="fdb5db9a" -->
   Part 1's `changeQuantity` can raise an order from 2 plates to 6. Does it need to be Serializable too? Why?

   <details><summary>Answer</summary>

   Yes. It adds plates to the kitchen, so it can break the 30-plate limit together with a newly placed order. Postgres only checks Serializable transactions against each other, so every path that can add plates must check the limit and run at Serializable. Marking orders ready only lowers the load, so it may stay at Read Committed.

   </details>

8. <!-- q: mcq id="9f3825d8" -->
   `changeQuantity` kept its logic but lost its `@Transactional` annotation in this lesson. Why was the annotation not enough, however correct it was in part 1?

   - [x] A retry must start a fresh transaction and rerun the whole body; a self-call from inside the proxied method bypasses the proxy, so the annotation cannot restart itself
   - [ ] Annotations cannot set isolation levels
   - [ ] `@Transactional` only works on controllers
   - [ ] Serializable requires the template API, by the specification

   <details><summary>Answer</summary>

   The annotation begins one transaction and rolls it back on `40001` — faithfully, and once. Retrying is a new beginning, which only code outside the proxied call (the helper's loop) can perform. That is the granularity the template exists for.

   </details>

## Practice
<!-- bite: a1f3cc5c-711a-41b5-9e65-e7d145e0d59a -->

1. Add the kitchen limit to `placeTakingPortions` and `changeQuantity`, both through `inSerializable`, with the `busy-try-again` translation on exhausted retries.
2. Add `POST /menu/restock` for a batch, sorted by id, all-or-nothing.
3. Write the race test, run it green at Serializable, then change both isolations to Read Committed and watch it fail. Put Serializable back.
4. With 28 plates waiting, send 10 orders of 2 plates at once with parallel curls.

**Done when** the race test passes at Serializable and fails at Read Committed; the 10 parallel orders leave exactly 30 plates waiting, with placements answered `kitchen-full` or `busy-try-again`, never a 500 and never 32; and two opposite batch restocks run together ten times without a `40P01` surfacing to a client.

## Before moving on
<!-- bite: 07666a8f-8c67-440b-b8d9-b2c1a84b0dac -->

Mama Put now keeps rules that span many rows: the kitchen never has more than 30 plates waiting even at the lunch rush, batch restocks never deadlock, and refusals at Serializable become correct answers on retry instead of errors.

Meanwhile the orders keep coming. Soon there are thousands, and the kitchen screen still asks for every order at once.

**Next:** [[backend/frameworks/spring-boot/03-designing-the-api-properly/018-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]]. Filters, search, sort, field selection and page numbers, built safely on top of the repositories you have.

## Related
<!-- bite: c7f6b9ec-5658-4d57-b8c7-c10dce4d5a06 -->

- [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Previous: Transactions and Isolation 1]]
- [[backend/05-database-internals/10-isolation-levels-2/index|Isolation Levels 2]]: write skew and the retry, stepped through on two connections
- [[databases/index|Databases]]: how Postgres's Serializable works inside

## About this lesson
<!-- bite: 26d7364b-314b-46f3-845e-c4e23d373123 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2]] in Spring idiom (a `TransactionTemplate`-based retry helper where Express loops its `inTransaction`, because a `@Transactional` proxy cannot restart itself, the kitchen limit thrown as a business exception from inside the repository job following part 2's `DishHasOrdersException` precedent), against the part-1 state Transactions and Isolation 1 created, and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21 as the full tree of this lesson's end state (including the race test against stub JUnit), and the SQL behaviours were exercised on the labelled scratch `postgres:16-alpine` (Read Committed write skew lands on 32, Serializable refuses the second committer with state `40001` leaving 30, opposite-order restocks deadlock with `40P01`, and sorted-order restocks both complete) — proxy and template behaviour, backoff timing under real contention, and every HTTP answer are not observed and are on this batch's live-check list. Lessons pin `postgres:17`.
- **Level:** Intermediate to Advanced. Lesson 17, part 2 of 2 on transactions and isolation, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers write skew on a rule across many rows (the 30-plate kitchen limit), Serializable with a whole-transaction retry and its rules, why the retry forces the template boundary, the single-counter-row alternative, deadlocks and locking in a fixed order, and testing a race with two connections.
