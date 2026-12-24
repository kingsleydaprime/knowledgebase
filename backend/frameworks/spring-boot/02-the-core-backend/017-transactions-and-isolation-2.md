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

The rule goes into `placeTakingPortions` from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]], before the guarded update. First, the refusal:

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class KitchenFullException extends ApiException {

    public KitchenFullException() {
        super(ErrorKind.RULE_BROKEN, "kitchen-full", "The kitchen is full right now. Try again in a few minutes.");
    }
}
```

Two places will need the limit and the number of plates waiting, so both go in the `OrdersRepository` interface:

```java
    /** The most plates that may wait at once. */
    int KITCHEN_LIMIT = 30;

    /** How many plates are waiting, over all pending orders. */
    long pendingPlates();
```

In `PgOrdersRepository`, count the plates with one query, and check the limit as the first thing inside the transaction:

```java
    @Override
    public long pendingPlates() {
        return jdbc.queryForObject(
                "SELECT coalesce(sum(quantity), 0) FROM orders WHERE status = 'pending'",
                Map.of(), Long.class);
    }
```

```java
    // first lines inside placeTakingPortions's transaction
    if (pendingPlates() + quantity > KITCHEN_LIMIT) {
        throw new KitchenFullException();
    }
    // ... then the guarded UPDATE and the INSERT, as before
```

The exception is a runtime `ApiException`, so the transaction rolls back and the client gets 422 `kitchen-full`. `InMemoryOrdersRepository` makes the same check just before it takes the portions, with its own count:

```java
    @Override
    public synchronized long pendingPlates() {
        return orders.stream()
                .filter(order -> order.status().equals("pending"))
                .mapToLong(Order::quantity)
                .sum();
    }
```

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

So Serializable always comes with a retry, and a retry is where the annotation from part 1 reaches its limit. `@Transactional(isolation = Isolation.SERIALIZABLE)` begins one transaction and never tries again: on `40001` the proxy rolls back, and the client gets the error. A retry has to start a *new* transaction and run the whole method again. If the method called itself to do that, the call would skip the proxy (part 1's pitfall 6). So we use the `TransactionTemplate` from Data with PostgreSQL 3, inside a small helper, `shared/Transactions.java`:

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

The retry follows five rules:

1. **The whole transaction runs again, from the start.** The loop runs `work` again in a new transaction, so the plates are counted again. Without that, the retry would decide from the old 28.
2. **Only `40001` and `40P01` retry.** A `KitchenFullException` has no database code, so it goes straight to the client. Asking a full kitchen three times doesn't help. Any other database error goes straight out too.
3. **Nothing outside the database happens inside `work`.** No email, no payment call, no queue message. A retried transaction would do it twice. Do those things after the commit.
4. **Few tries, growing random wait.** Two busy transactions retrying at the same instant clash again; the base wait doubles (40 ms, then 80 ms) and the random 0–19 ms keeps them apart.
5. **Every transaction that can break the rule must be Serializable.** Postgres only checks Serializable transactions against each other.

So both methods that can add plates now use the helper. In `PgOrdersRepository`, the constructor takes `Transactions` instead of `TransactionTemplate`, and the whole method becomes:

```java
    @Override
    public Optional<Order> placeTakingPortions(long dishId, int quantity) {
        try {
            return transactions.inSerializable(() -> {
                if (pendingPlates() + quantity > KITCHEN_LIMIT) {
                    throw new KitchenFullException();
                }
                List<Integer> taken = jdbc.query(
                        "UPDATE dishes SET portions_left = portions_left - :quantity "
                                + "WHERE id = :dishId AND available AND portions_left >= :quantity "
                                + "RETURNING price_naira",
                        Map.of("dishId", dishId, "quantity", quantity),
                        (rs, rowNum) -> rs.getInt("price_naira"));
                if (taken.isEmpty()) {
                    return Optional.<Order>empty();
                }
                int priceNaira = taken.get(0);
                return Optional.of(jdbc.queryForObject(
                        "INSERT INTO orders (dish_id, quantity, total_naira) "
                                + "VALUES (:dishId, :quantity, :totalNaira) RETURNING " + COLUMNS,
                        Map.of("dishId", dishId, "quantity", quantity,
                                "totalNaira", priceNaira * quantity),
                        (rs, rowNum) -> toOrder(rs)));
            });
        } catch (RuntimeException ex) {
            if ("40001".equals(Transactions.sqlStateOf(ex))) {
                throw new BusyTryAgainException();
            }
            throw ex;
        }
    }
```

`OrdersService` also takes `Transactions` as a third constructor argument, saved in a field like the other two. `changeQuantity` can add plates as well, so it loses its `@Transactional` and uses the helper:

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
                if (delta == 0) {
                    return order;
                }
                if (delta > 0 && ordersRepository.pendingPlates() + delta > OrdersRepository.KITCHEN_LIMIT) {
                    throw new KitchenFullException();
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

The limit is only checked when plates are *added* (`delta > 0`). A customer who asks for fewer plates must always be let through, even when the kitchen is over its limit. Marking an order ready also only lowers the number, so `updateStatus` stays at Read Committed.

If all three tries are refused, the last `40001` leaves the helper, and both methods turn it into a 409 that the client can simply send again:

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BusyTryAgainException extends ApiException {

    public BusyTryAgainException() {
        super(ErrorKind.CONFLICT, "busy-try-again", "Lots of orders right now. Please try again.");
    }
}
```

**Update the test too.** `OrdersService` has a new constructor argument, so `OrdersServiceTest` must pass one. Its tests never start a transaction, so `null` is enough:

```java
    // null: these tests never start a transaction.
    private final OrdersService orders = new OrdersService(
            new InMemoryOrdersRepository(new FakeMenuRepository()),
            new MenuService(new FakeMenuRepository()), null);
```

There is a second way to protect this rule: keep one row that holds the number of plates waiting, and change it with a guarded update (`UPDATE kitchen SET pending = pending + :n WHERE pending + :n <= 30`). Then the rule lives on one row, and ordinary row locks are enough. It's faster when very many orders arrive at once. But every piece of code that changes the number of plates must remember to update that row, forever. Serializable needs no extra row, so it's the simpler choice for Mama Put.

## Step 3: two transactions waiting for each other
<!-- bite: 802a4fdd-f957-4627-a92e-860ade22b3dd -->

The kitchen tablet now restocks several dishes at once at the start of a shift: `POST /menu/restock` with a list of changes, in one transaction, one relative update per dish. Tunde's tablet sends jollof then rice. Kemi's sends rice then jollof. At the same moment: Tunde locks jollof (id 1) and holds it; Kemi locks rice (id 2) and holds it; Tunde now wants rice and waits; Kemi now wants jollof and waits. Each waits for the other, forever — a **deadlock**. Postgres checks for one after a second of waiting (its `deadlock_timeout`), finds the circle, and stops one transaction with `40P01`. The other carries on.

The retry helper would try again after a `40P01`, but it's better never to deadlock. A deadlock needs two transactions taking the same locks **in different orders**. So always take them in the same order: sort the batch by dish id first.

The input is two records:

```java
package com.mamaput.mamaput.menu;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;

public record RestockItem(long dishId, @Min(-200) @Max(200) int add) {
}
```

```java
package com.mamaput.mamaput.menu;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import java.util.List;

public record RestockBatch(@NotNull @Size(min = 1, max = 50) List<@Valid RestockItem> items) {
}
```

`MenuRepository` gains `List<Dish> restockMany(List<RestockItem> items);`. In `PgMenuRepository`, add a `Transactions` argument to the constructor and save it in a field. You can also delete the class's own `sqlStateOf` and call `Transactions.sqlStateOf` instead. Then:

```java
    @Override
    public List<Dish> restockMany(List<RestockItem> items) {
        List<RestockItem> sorted = items.stream()
                .sorted(Comparator.comparingLong(RestockItem::dishId))
                .toList();
        return transactions.inTransaction(() -> {
            List<Dish> updated = new ArrayList<>();
            for (RestockItem item : sorted) {
                updated.add(restock(item.dishId(), item.add())
                        .orElseThrow(() -> new DishNotFoundException(item.dishId())));
            }
            return updated;
        });
    }
```

Each item goes through part 1's `restock`, so a pot that would drop below zero is still a clear 422. Now both tablets lock jollof first. Kemi's transaction waits *at jollof, before it holds rice*, so Tunde can finish. Waiting isn't deadlocking.

If one dish is missing, `DishNotFoundException` leaves the helper and every restock in the batch is undone: all or nothing. The in-memory version does the same by putting the old list back:

<details><summary>The in-memory restockMany</summary>

```java
    public synchronized List<Dish> restockMany(List<RestockItem> items) {
        List<Dish> before = List.copyOf(dishes);
        try {
            List<Dish> updated = new ArrayList<>();
            for (RestockItem item : items) {
                updated.add(restock(item.dishId(), item.add())
                        .orElseThrow(() -> new DishNotFoundException(item.dishId())));
            }
            return updated;
        } catch (RuntimeException ex) {
            dishes.clear();
            dishes.addAll(before);
            throw ex;
        }
    }
```

</details>

The service refuses a change of zero, and the controller adds the route:

```java
    public List<Dish> restockMany(List<RestockItem> items) {
        if (items.stream().anyMatch(item -> item.add() == 0)) {
            throw new BadRestockException();
        }
        return menuRepository.restockMany(items);
    }
```

```java
    @PostMapping("/restock")
    public Envelope<List<Dish>> restockMany(@Valid @RequestBody RestockBatch input) {
        List<Dish> dishes = menuService.restockMany(input.items());
        return new Envelope<>(dishes, Map.of("count", dishes.size()));
    }
```

**The test's fake store needs this method as well:** in `OrdersServiceTest`, add `restockMany` to `FakeMenuRepository`, throwing `UnsupportedOperationException` like the others, and import `RestockItem`.

## Seeing the deadlock
<!-- bite: 0c4971ca-da71-4fb5-b9ad-aec8d221d062 -->

Two batch restocks, in opposite orders and in the same order.

![Tunde's batch locks jollof then wants rice while Kemi's locks rice then wants jollof: each waits for the other in a circle until Postgres stops one with 40P01 after a second; sorted by dish id, both lock jollof first, so Kemi waits before holding anything and Tunde finishes.](../../../images/sb3-deadlock.svg)

## Step 4: testing a race
<!-- bite: bb537f85-faa7-4b7b-98b2-3f37857b2126 -->

A race needs two connections and a pause in the middle, or the test passes by luck. This test uses two connections in one thread, so the test itself decides the order of every statement. Put it in `src/test/java/`, in `orders/KitchenLimitRaceTest.java`:

```java
package com.mamaput.mamaput.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.sql.Connection;
import java.sql.SQLException;
import java.sql.Statement;
import javax.sql.DataSource;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;

@SpringBootTest
class KitchenLimitRaceTest {

    @Autowired
    DataSource dataSource;

    @Autowired
    JdbcTemplate jdbc;

    long dishId;

    @BeforeEach
    void addADish() {
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Race test rice', 1000, 10) RETURNING id", Long.class);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
    }

    @Test
    void serializableRefusesTheSecondOrder() throws Exception {
        try (Connection ada = dataSource.getConnection();
             Connection bayo = dataSource.getConnection()) {
            ada.setAutoCommit(false);
            bayo.setAutoCommit(false);
            ada.setTransactionIsolation(Connection.TRANSACTION_SERIALIZABLE);
            bayo.setTransactionIsolation(Connection.TRANSACTION_SERIALIZABLE);
            try (Statement s1 = ada.createStatement(); Statement s2 = bayo.createStatement()) {
                assertEquals(platesWaiting(s1), platesWaiting(s2));   // both have now counted
                s1.executeUpdate(insertOrder());
                ada.commit();
                // Bayo's insert or his commit is refused: Postgres may notice at either one.
                SQLException refused = assertThrows(SQLException.class, () -> {
                    s2.executeUpdate(insertOrder());
                    bayo.commit();
                });
                assertEquals("40001", refused.getSQLState());
            }
            bayo.rollback();
        }
    }

    private String insertOrder() {
        return "INSERT INTO orders (dish_id, quantity, total_naira) VALUES (" + dishId + ", 2, 2000)";
    }

    private int platesWaiting(Statement statement) throws SQLException {
        var rs = statement.executeQuery(
                "SELECT coalesce(sum(quantity), 0) FROM orders WHERE status = 'pending'");
        rs.next();
        return rs.getInt(1);
    }
}
```

Both transactions count the plates before either one inserts. That's exactly the moment the race needs. The test adds its own dish and removes it afterwards, so it works on any database, and it doesn't need 28 plates waiting: Postgres refuses the second order because its count is out of date, whatever the count was.

Now change both `setTransactionIsolation` calls to `TRANSACTION_READ_COMMITTED` and run it again. It fails, because nothing stops Bayo:

```text
Expected java.sql.SQLException to be thrown, but nothing was thrown.
```

Seeing it fail once proves the test can notice the problem. Put Serializable back.

## The Java in this lesson
<!-- bite: 81b68025-771c-48c1-86c5-c30dc57966aa -->

1. **`Supplier<T> work` and `template.execute(status -> work.get())`**: A `Supplier` is a piece of code you can pass around and run later. The helper can run it more than once, which is all a retry is. A `Supplier` can't throw checked exceptions, and ours are all runtime ones.
2. **`new TransactionTemplate(transactionManager, definition)`**: `DefaultTransactionDefinition` holds the isolation level. The `PlatformTransactionManager` is the object that really begins and commits. Spring Boot makes it for you, and `@Transactional` uses the same one.
3. **`sqlStateOf` walking `getCause()`**: Spring wraps the database's error in its own exception. Following `getCause()` finds the original, with the code Postgres gave.
4. **`ThreadLocalRandom`**: Gives each wait a random extra, so two refused transactions don't clash again at the same instant. If the thread is told to stop while it sleeps, `interrupt()` passes that message on.
5. **`@BeforeEach` and `@AfterEach`**: JUnit runs the first before every test and the second after it, even when the test fails. Here they add a dish and clean up.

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
    │   ├── InMemoryMenuRepository.java    ← the same, puts the old list back on a refusal
    │   ├── MenuService.java               ← restockMany: no zero changes
    │   ├── PgMenuRepository.java          ← sorted batch, one transaction, all-or-nothing
    │   └── MenuController.java            ← POST /restock (staff-guarded write)
    └── orders/
        ├── KitchenFullException.java      ← NEW: RULE_BROKEN kitchen-full
        ├── BusyTryAgainException.java     ← NEW: CONFLICT busy-try-again (retries exhausted)
        ├── OrdersRepository.java          ← + KITCHEN_LIMIT, pendingPlates()
        ├── PgOrdersRepository.java        ← limit check inside inSerializable; 40001 -> busy
        ├── InMemoryOrdersRepository.java  ← same limit; synchronized
        └── OrdersService.java             ← changeQuantity via inSerializable (no annotation)

mama-put/
└── src/test/java/com/mamaput/mamaput/
    └── orders/
        ├── KitchenLimitRaceTest.java      ← NEW: two connections, one refused 40001
        └── OrdersServiceTest.java         ← new constructor argument, restockMany in the fake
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

   Run the whole transaction again. Nothing was saved, and the retry must re-read the sum: it will now see Ada's order, count 30, and answer `kitchen-full` . That is the right answer.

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

   - [x] A retry must start a fresh transaction and rerun the whole body; a call from inside the same class skips the proxy, so the annotation cannot restart itself
   - [ ] Annotations cannot set isolation levels
   - [ ] `@Transactional` only works on controllers
   - [ ] Serializable requires the template API, by the specification

   <details><summary>Answer</summary>

   The annotation begins one transaction, and on `40001` it rolls back once. A retry is a new beginning, so the loop has to sit outside the transaction. That's what the helper does.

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

Mama Put now keeps rules that span many rows: the kitchen never has more than 30 plates waiting even at the lunch rush, batch restocks never deadlock, and an order Postgres refuses is tried again instead of failing.

Meanwhile the orders keep coming. Soon there are thousands, and the kitchen screen still asks for every order at once.

**Next:** [[backend/frameworks/spring-boot/03-designing-the-api-properly/018-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]]. Filters, search, sort, field selection and page numbers, built safely on top of the repositories you have.

## Related
<!-- bite: c7f6b9ec-5658-4d57-b8c7-c10dce4d5a06 -->

- [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Previous: Transactions and Isolation 1]]
- [[backend/05-database-internals/10-isolation-levels-2/index|Isolation Levels 2]]: write skew and the retry, stepped through on two connections
- [[databases/index|Databases]]: how Postgres's Serializable works inside

## About this lesson
<!-- bite: 26d7364b-314b-46f3-845e-c4e23d373123 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. With 28 plates waiting, ten orders of 2 sent together let in exactly one, in all 8 tries; the rest got 409 or 422, and 30 plates were waiting. Two opposite batches sent together both got 200 in all 10 tries. The race test passes. Then the fixes were taken out on purpose. At Read Committed, the same ten orders let in as many as five, and 38 plates were waiting. Without the sort (and with a short pause between the updates), one of the two batches got a 500 every time. The in-memory versions were only compiled.
- **Level:** Intermediate to Advanced. Lesson 17, part 2 of 2 on transactions and isolation, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers write skew on a rule across many rows (the 30-plate kitchen limit), Serializable with a whole-transaction retry and its rules, why the retry forces the template boundary, the single-counter-row alternative, deadlocks and locking in a fixed order, and testing a race with two connections.
