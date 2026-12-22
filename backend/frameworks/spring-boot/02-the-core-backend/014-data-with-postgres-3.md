---
id: 96630553-bbaf-4daf-927e-a4b6d7cdb8a1
---

# Data with PostgreSQL 3: The Last Plate

**A transaction is a group of statements that succeed or fail together: started, run, then committed to keep everything or rolled back to undo everything.**

## Before you start
<!-- bite: d8e7ab4a-46cb-4e9d-ad71-915028255a24 -->

You should have the pool and the Postgres menu repository from [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2]], serving the menu from Postgres behind the same `MenuRepository` interface, with orders still on their in-memory list.

After this lesson you will be able to:

1. Spot a check-then-act race, and fix it with a conditional `UPDATE`.
2. Use Spring's transaction machinery so "take the portions and create the order" either fully happens or does not happen at all.
3. Switch orders to Postgres with the same profile move the menu made — and say exactly how many lines that move really is.

## What a transaction is
<!-- bite: 42752e91-d766-4a31-829d-55b1f491dd2e -->

The menu lives in Postgres now. But Mama has one plate of jollof left, and Ada and Bayo order it at the same moment. So who gets it — and how do we make sure it is never both? Spring's spelling of the boundary is the machinery this lesson uses: you hand a piece of work to the framework, and it begins, commits or rolls back, and pins one pooled connection for the duration. Nothing inside the boundary is ever seen half-done from outside.

This is part 3 of 3. Part 1 built the tables, part 2 sized the pool and swapped the menu. Here we write the orders repository, fix the last-plate race inside one guarded statement, and complete the profile swap the index promised.

## Where we stopped
<!-- bite: 8b97220d-eaaf-4727-99d0-2ffeccc3d627 -->

Part 2 left a deliberate hybrid: menu on Postgres under the `postgres` profile, orders on their synchronized list, and one honest sentence in its `Before moving on` — orders follow in part 3, because their transaction is the hard half. The service still computes the total in Java and calls `ordersRepository.create(...)`, which is fine for a list guarded by one lock and wrong for a database shared across processes: the check "are there enough portions?" and the taking of those portions are two separate moments, and another request can live in between them.

## Terms used in this lesson
<!-- bite: 9b07a208-0d25-4144-aed5-5683dc7b28e3 -->

1. **Transaction**: This is a group of statements that succeed or fail together. Spring starts it, and commits it when your work returns normally or rolls it back when a runtime exception escapes.
2. **Conditional update**: This is an `UPDATE` whose `WHERE` clause carries the condition that must still be true when the row is locked — here `available AND portions_left >= :quantity`. Postgres evaluates it while holding the row lock, so the check and the change are one step.
3. **Row lock**: This is the mark Postgres puts on a row being updated. Another transaction updating the same row waits, then re-checks its condition against the new value.
4. **TransactionTemplate**: This is Spring's small class for running a piece of work inside a transaction from ordinary code: `transactions.execute(status -> ...)`. No annotation, no proxy — the boundary is visible in the method body.

## Choosing where the transaction lives, out loud
<!-- bite: d7a223c7-cf84-4549-8d64-bc6d78a89367 -->

Three Spring spellings can draw this boundary, and the choice is worth making in print because the next two lessons build on it:

1. **A `@Transactional` annotation on the service method.** The textbook Spring boundary, and the one Transactions and Isolation 1 uses for a use case that spans repositories. Here the atomic unit is narrower — one repository job that crosses two tables and branches on nothing in Java — so an annotation on `OrdersService.place` would also wrap the friendly dish read before it, pinning a pooled connection earlier than needed for no benefit.
2. **Hand-rolled connection handling.** Borrow a `Connection` from the `DataSource`, set auto-commit off, commit or roll back yourself. This rebuilds what the template exists to do, and every early return becomes a chance to leak the connection back to the pool uncommitted.
3. **`TransactionTemplate` inside the repository job, chosen here.** The boundary is exactly the job's body, written where a reader of `PgOrdersRepository` is already looking, and the in-memory implementation can offer the same job behind a `synchronized` method with no machinery at all. The rule for this subject, stated once: the transaction sits on the smallest method that must be atomic — a template for one job, a service annotation for a multi-repository use case, and the template again when a retry must start a fresh transaction per attempt (Isolation 2).

One consequence to hold from part 2's arithmetic: a transaction pins **one** of the pool's 10 connections for its whole lifetime. The guarded statement below is short, so the pin is brief — but it is a pin, and Isolation 1 counts what happens when ten transactions hold all ten.

## Step 1: orders gain their timestamp
<!-- bite: 8c656a64-a4dd-4a4f-8fda-ae4f241de1a2 -->

`orders.id` is generated by the database, `total_naira` is computed inside the repository from the price at taking time (Step 3), and `created_at` has sat in the `orders` table since `V002` with no Java field reading it. That ends now, for the reason Listing 2 will need: sorting orders by when they arrived. The `Order` record grows its timestamp last, in `orders/Order.java`:

```java
package com.mamaput.mamaput.orders;

import java.time.OffsetDateTime;

public record Order(long id, long dishId, int quantity, int totalNaira, String status,
                    OffsetDateTime createdAt) {
}
```

Say the visible cost out loud: every order answer gains a `createdAt` field. That is a contract change clients can see, made deliberately and in one place — the column already exists in every database this code has ever run against, so no migration carries it. The in-memory repository stamps `OffsetDateTime.now()` on creation, in Step 4.

## Step 2: the orders repository, redesigned around the job
<!-- bite: 4501fe6a-c9d8-4eaf-afe2-a613896a4bbf -->

The sibling subjects redesigned their orders repository at exactly this point, and for the same reason: "create with a total computed in the service" cannot express "take the portions and write the order atomically". The interface in `orders/OrdersRepository.java` becomes three methods, and the old `create` / `replace` / `listAll` trio goes — the service was their only caller, and both call sites are rewritten in Steps 5 and 6:

```java
package com.mamaput.mamaput.orders;

import java.util.Optional;

public interface OrdersRepository {

    /** Empty means the guarded take refused: dish gone, finished, or too few portions. */
    Optional<Order> placeTakingPortions(long dishId, int quantity);

    Optional<Order> findById(long orderId);

    Optional<Order> updateStatus(long orderId, String status);
}
```

`Optional.empty()` is doing a precise job here. It is the repository's way of saying "the condition in SQL matched nothing" — a normal outcome of a lost race, not an absence the service should probe for beforehand. The service gives that empty its business meaning with one new exception, in `orders/NotEnoughPortionsException.java`:

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class NotEnoughPortionsException extends ApiException {

    public NotEnoughPortionsException(String dishName, int quantity) {
        super(ErrorKind.RULE_BROKEN, "not-enough-portions",
                "There isn't enough " + dishName + " left for " + quantity + ".");
    }
}
```

Rule broken, status 422 by Errors and Structured Responses 1's table — the same answer the in-memory service gave for a finished dish, now with the race-shaped reason attached.

## Step 3: the last plate, with a transaction
<!-- bite: 68050e07-5694-4a1a-a48f-6207b985d9e2 -->

Now the hard problem, in Spring JDBC shape. Mama has 1 plate of jollof left. Ada and Bayo order at the same moment. The obvious code — read the dish, compare `portionsLeft` in Java, write the new number back, insert the order — lets both pass the comparison before either writes. The fix is the siblings' fix, stated as two rules:

1. **Look and take in one statement.** The conditional `UPDATE` decrements only where `available AND portions_left >= :quantity`, and `RETURNING price_naira` hands back the price from the very statement that took the portions. No row back means too late, and the loser has changed nothing.
2. **Take and write together.** Both statements run inside one transaction on one pinned connection. If the insert fails, the decrement rolls back with it — Mama's pot never shows a plate taken for an order that does not exist.

`orders/PgOrdersRepository.java`, in full:

```java
package com.mamaput.mamaput.orders;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.support.TransactionTemplate;

@Repository
@Profile("postgres")
public class PgOrdersRepository implements OrdersRepository {

    private static final String COLUMNS =
            "id, dish_id, quantity, total_naira, status, created_at";

    private final NamedParameterJdbcTemplate jdbc;
    private final TransactionTemplate transactions;

    public PgOrdersRepository(NamedParameterJdbcTemplate jdbc, TransactionTemplate transactions) {
        this.jdbc = jdbc;
        this.transactions = transactions;
    }

    static Order toOrder(ResultSet rs) throws SQLException {
        return new Order(
                rs.getLong("id"),
                rs.getLong("dish_id"),
                rs.getInt("quantity"),
                rs.getInt("total_naira"),
                rs.getString("status"),
                rs.getObject("created_at", OffsetDateTime.class));
    }

    @Override
    public Optional<Order> placeTakingPortions(long dishId, int quantity) {
        return transactions.execute(status -> {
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
    }

    @Override
    public Optional<Order> findById(long orderId) {
        List<Order> rows = jdbc.query(
                "SELECT " + COLUMNS + " FROM orders WHERE id = :id",
                Map.of("id", orderId),
                (rs, rowNum) -> toOrder(rs));
        return rows.stream().findFirst();
    }

    @Override
    public Optional<Order> updateStatus(long orderId, String status) {
        List<Order> rows = jdbc.query(
                "UPDATE orders SET status = :status WHERE id = :id RETURNING " + COLUMNS,
                Map.of("id", orderId, "status", status),
                (rs, rowNum) -> toOrder(rs));
        return rows.stream().findFirst();
    }
}
```

Read the transaction once, slowly. The template borrows one pooled connection, runs both statements on it through the template — the named template joins the ambient transaction instead of borrowing a second connection per call — and commits when the lambda returns, whatever it returned. Returning `Optional.empty()` for "too late" still commits, correctly: nothing was written, so there is nothing to undo. If the insert throws instead — a foreign-key refusal because the dish was deleted between the service's read and this statement — the runtime exception escapes the lambda, the template rolls the decrement back with it, and the receipt the client gets is the catch-all 500 door, logged in full. That last case is a genuine race window this lesson leaves visible rather than papering over; the dish delete that opens it needs the staff key, and the log line will say exactly what happened.

Two details carry the lesson's weight. First, **the price comes from the guarded statement itself**: charged at the moment the plate was taken, inside the transaction, so a price change landing a millisecond later cannot reach into this order. Second, **`:quantity` appears twice and binds once**: the named parameter map carries one entry, and both occurrences in the SQL text take the same bound value — the named spelling from part 2 paying rent over anonymous positions you would have to count.

## Seeing the last plate
<!-- bite: f3ee51ff-ba91-4350-941d-c375d6dbdf76 -->

Both ways side by side: looking then taking on one side, one conditional update on the other.

![The last plate: when Ada and Bayo both look then take, both see 1 left and two orders are made for one plate; with one conditional update, Ada takes it and gets 201, Bayo waits on the row lock, finds 0 left, updates nothing and gets 422 not-enough-portions.](../../../images/sb3-last-plate.svg)

## Step 4: the in-memory repository grows the same job
<!-- bite: 6f215754-6c8b-472b-9afb-a8d6ce4be4ea -->

The fake must honour the same contract or the lesson's tests lie. `InMemoryOrdersRepository` now collaborates with the menu repository — the one constructor change with a reason: taking portions is a cross-table job, and in memory the other table is the menu list. Its `synchronized` method is the whole transaction, because one lock held across check-and-take leaves no gap for another thread to live in:

```java
@Repository
@Profile("!postgres")
public class InMemoryOrdersRepository implements OrdersRepository {

    private final List<Order> orders = new ArrayList<>();
    private final MenuRepository menuRepository;
    private long nextId = 1;

    public InMemoryOrdersRepository(MenuRepository menuRepository) {
        this.menuRepository = menuRepository;
    }

    @Override
    public synchronized Optional<Order> placeTakingPortions(long dishId, int quantity) {
        Optional<Dish> found = menuRepository.findById(dishId);
        if (found.isEmpty()) {
            return Optional.empty();
        }
        Dish dish = found.get();
        if (!dish.available() || dish.portionsLeft() < quantity) {
            return Optional.empty();
        }
        menuRepository.replace(new Dish(dish.id(), dish.name(), dish.priceNaira(),
                dish.available(), dish.portionsLeft() - quantity));
        Order order = new Order(nextId++, dishId, quantity,
                dish.priceNaira() * quantity, "pending", OffsetDateTime.now());
        orders.add(order);
        return Optional.of(order);
    }
    // findById and updateStatus: synchronized list scans, as before, mapping to Optional
}
```

Imports to add: `java.time.OffsetDateTime`, `java.util.Optional`, `com.mamaput.mamaput.menu.Dish`, `com.mamaput.mamaput.menu.MenuRepository`. Notice the symmetry the interface bought: two implementations of one atomic job, one guarded by a database condition under a row lock, one guarded by a Java monitor — and no service code that knows which it called. The sibling Express subject makes the same point about its in-memory fake taking the menu repository; here the container wires it, because both repositories are beans either way.

## Step 5: the service gives the empty its meaning
<!-- bite: 08abb7a6-c238-448a-adb1-afc597c87e97 -->

`OrdersService` shrinks to its rules and loses its arithmetic. `place` keeps the two friendly pre-checks — the 20-plate business limit and the dish lookup, whose answered price the service no longer uses for the total — and deliberately does **not** compare portions itself:

```java
    public Order place(PlaceOrder input) {
        if (input.quantity() < 1 || input.quantity() > 20) {
            throw new BadQuantityException();
        }
        Dish dish = menuService.getOrThrow(input.dishId());
        if (!dish.available()) {
            throw new DishUnavailableException();
        }
        return ordersRepository.placeTakingPortions(input.dishId(), input.quantity())
                .orElseThrow(() -> new NotEnoughPortionsException(dish.name(), input.quantity()));
    }

    public Order changeStatus(long orderId, String status) {
        return ordersRepository.updateStatus(orderId, status)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
    }
```

Why keep the availability pre-check at all, if the SQL guard re-checks it? Because they answer different questions in different vocabularies. The pre-check speaks first and usually: a finished dish is a 422 `dish-unavailable` with the dish's name in it, decided in business words. The guard in SQL speaks last and authoritatively: whatever the pre-check saw, the taking either matched a live pot or it did not. A pre-check without a guard is a race (the bug this lesson fixes); a guard without the pre-check would collapse "finished" and "too few left" into one message. Both layers, each with its own job — the same two-locks honesty as validation plus placeholders in part 2.

## Step 6: the swap, counted honestly
<!-- bite: 09ae0858-575b-4726-bd8c-b0bf1b344c9a -->

The index blurb for this lesson promises "one line in the composition root". Here is the honest count, because the promise deserves better than silent drift. The swap is: **one profile name in the environment** (`SPRING_PROFILES_ACTIVE=postgres`), plus the negated annotation that keeps exactly one candidate per run. The menu's half of that annotation landed in part 2. Orders' half lands now — one line in `InMemoryOrdersRepository`, its `@Profile("!postgres")` shown in Step 4. No constructor of any service or controller changed for the swap itself; the only new constructor argument anywhere is the transaction template part 2's starter already supplies, and the menu collaborator Step 4 needed for the redesigned interface.

`InMemoryOrdersRepository` gains the negated profile; `PgOrdersRepository` already carries `@Profile("postgres")` in Step 3. Restart with the profile and order a plate: the order row is in Postgres, the pot's count dropped with it, and a restart of the app loses neither. Unset the profile and both lists are back, seeded as always.

Is it a bit odd that the *orders* repository updates the *dishes* table? A little, and it is a real trade-off, stated in the sibling subjects too. The alternative — the service opening the transaction and passing it across repositories — is Isolation 1's boundary, earned when a use case genuinely orchestrates several jobs. For one atomic job, keeping it inside the repository method that owns the job is simpler, and it is why the fake on the other profile can be a single synchronized method.

## Trying the last plate
<!-- bite: 0e73108e-c9af-46f1-acf7-ca647d99c040 -->

With the `postgres` profile active, set jollof to exactly one portion, then race two orders — and twenty, for five portions:

```bash
curl -s -X PATCH http://localhost:8080/menu/1 -H "Content-Type: application/json" \
  -H "X-Staff-Key: jollof123" -d '{"portionsLeft":1}'
curl -s -o /dev/null -w "%{http_code}\n" -X POST http://localhost:8080/orders \
  -H "Content-Type: application/json" -d '{"dishId":1,"quantity":1}' &
curl -s -o /dev/null -w "%{http_code}\n" -X POST http://localhost:8080/orders \
  -H "Content-Type: application/json" -d '{"dishId":1,"quantity":1}'
# one 201, one 422 — run it repeatedly, it is never two 201s

curl -s -X PATCH http://localhost:8080/menu/1 -H "Content-Type: application/json" \
  -H "X-Staff-Key: jollof123" -d '{"portionsLeft":5}'
{ for i in $(seq 20); do
  curl -s -o /dev/null -w "%{http_code}\n" -X POST http://localhost:8080/orders \
    -H "Content-Type: application/json" -d '{"dishId":1,"quantity":1}' &
done; wait; } | sort | uniq -c
# five 201s, fifteen 422 not-enough-portions
```

Then stop the app, start it again under the profile, and `GET /orders/1`: the order survived, because the notebook stays at the shop.

## Do you need an ORM?
<!-- bite: 00067b25-9909-45f9-87f0-b711541ed9a6 -->

Boot's most famous answer to "your repositories write SQL by hand" is sitting one starter away: **Spring Data JPA** (Jakarta Persistence API), with Hibernate writing most of the SQL from entity classes. This subject's main track stays on Spring JDBC — deliberately, the same driver-first rule as the sibling subjects — because the operators you just used (the guarded update, the transaction boundary, the named binds) are the things every higher layer eventually has to confess to. But the next lesson argues the question properly, and the optional lessons after it, 015a to 015d, build both other roads behind these same repository interfaces: Spring Data JPA first, then jOOQ, a typed SQL builder generated from this schema. [[backend/frameworks/spring-boot/02-the-core-backend/015-do-you-need-an-orm|Do You Need an ORM?]] makes the choice; after it, the main track continues at Transactions and Isolation 1, on the JDBC repositories you have now.

## The Java in this lesson
<!-- bite: cfc18f38-bfd3-44c9-8680-724ccf94bd11 -->

1. **`transactions.execute(status -> ...)`**: The template's callback. `status` is the transaction's handle (unused here); returning normally commits, throwing a runtime exception rolls back. `Optional.empty()` is a normal return, so "too late" commits an empty transaction — harmless, and correct.
2. **`jdbc.query(...)` returning `List<Integer>` for the guarded update**: An `UPDATE ... RETURNING` is a query with rows, so the query shape (not `update`) is the honest call, and an empty list is the refusal. `queryForObject` on the insert, by contrast, may throw if no row came back — a created order that cannot be read back is worth shouting about, as part 2 put it.
3. **`rs.getObject("created_at", OffsetDateTime.class)`**: JDBC's typed getter for the `timestamptz` column from `V002`. The record component and the column type now agree, which is why the timestamp could join `Order` without a migration.
4. **`orElseThrow(() -> new NotEnoughPortionsException(...))`**: The lazy supplier runs only on the empty path — the exception, with its dish name, is built exactly when the race was lost.
5. **`synchronized` as the in-memory transaction**: One lock across check-and-take replicates, for a list, what the row lock plus condition replicates for a table. Same contract, different mechanism — which is the point of Step 4.

## Common pitfalls
<!-- bite: f2e04632-0e79-4883-be3f-c7875fc76066 -->

1. **Checking portions in the service and trusting it.** Any read-then-decide-then-write across statements is a race window, however short. The condition belongs in the `UPDATE`'s `WHERE`.
2. **Running the two statements outside the template.** Each `jdbc` call outside a transaction borrows its own connection — the decrement could commit on one and the failed insert roll back on another. One job, one boundary, one connection.
3. **Reading the price before the guarded update.** A separate read reopens the stale-price window and can charge yesterday's price for today's plate. `RETURNING price_naira` closes it in the same statement.
4. **Forgetting `available` in the guard.** Without it, a finished dish with portions left in the pot (a real state: `PATCH` can set both independently) would sell plates Mama marked done. The SQL guard carries the whole condition, not half of it.
5. **Gating only one side of a profile swap.** Adding `PgOrdersRepository` under `postgres` without `!postgres` on the in-memory class makes the container ambiguous in the default run — part 2's pitfall, now on the second feature.

## Check your understanding
<!-- bite: e023097e-eed9-44d7-9acf-6001aab8becf -->

Try each one before you open the answer.

1. <!-- q: exact id="bfddc8a4" answer="5" accept="five" -->
   A dish has 5 portions left. Twenty customers each order 1 plate at the same moment, against the conditional `UPDATE` in Step 3. How many orders succeed?

   <details><summary>Answer</summary>

   `5`. Each successful take waits its turn on the row lock and re-checks `portions_left >= 1`; after five, the condition is false, fifteen updates match nothing, and those customers get 422 `not-enough-portions`.

   </details>

2. <!-- q: mcq id="d724b34c" -->
   The obvious service code reads the dish, compares `portionsLeft` in Java, then writes the new number back. Why is putting the condition in the `UPDATE`'s `WHERE` a fix rather than a style preference?

   - [x] Postgres evaluates the condition while holding the row lock, so a second request re-checks after the first commits and sees the new count
   - [ ] SQL comparisons always run faster than Java comparisons
   - [ ] The `WHERE` clause locks the whole table for the request
   - [ ] The service is forbidden from reading dishes by the interface

   <details><summary>Answer</summary>

   Between a Java read and a Java write, another thread reads the same old number. In one statement, the lock and the condition are inside Postgres: the waiter wakes to the committed value and its condition is re-evaluated against it.

   </details>

3. <!-- q: open id="cbd05832" -->
   `placeTakingPortions` runs its two `jdbc` calls outside any transaction — the guarded update commits, then the insert fails on a foreign key. Walk the state of the pot and the orders table afterwards.

   <details><summary>Answer</summary>

   A portion is gone and no order exists. Without one boundary, "take and write" is two independent commits, and the failure of the second cannot undo the first. The transaction template exists to make that state unrepresentable.

   </details>

4. <!-- q: gap id="e6ed4417" answers="price" -->
   The guarded update ends with `RETURNING price_naira`, so the inserted order is charged the ___ from the same statement that took the portions.

   <details><summary>Answer</summary>

   The price (at taking time, read inside the transaction). A separate dish read would reopen the window where Mama's price change lands between reading and charging.

   </details>

5. <!-- q: mcq id="d2a7c7af" -->
   `OrdersService.place` still checks `dish.available()` before delegating, even though the SQL guard checks it too. Why keep both?

   - [x] They answer in different vocabularies: the pre-check gives the friendly `dish-unavailable` refusal Mama words first; the guard is the authority that holds under a race
   - [ ] The guard cannot express availability in SQL
   - [ ] Two checks are always better than one, as a rule
   - [ ] The service check is what actually prevents overselling

   <details><summary>Answer</summary>

   The pre-check is the message, the guard is the lock. Drop the pre-check and "finished" collapses into "not enough left"; drop the guard and the pre-check becomes a race again.

   </details>

6. <!-- q: exact id="e965d9c6" answer="5" accept="five" -->
   The pool caps at 10 connections per process. Fifteen requests each open a transaction (pinning one connection each) at the same moment. How many wait for a returned connection?

   <details><summary>Answer</summary>

   `5`. Ten transactions pin ten connections; the other five requests wait for a transaction to commit or roll back and release its pin — part 2's arithmetic, now with transactions holding the pins.

   </details>

7. <!-- q: open id="78831adf" -->
   Ada's guarded update succeeds inside the template, then the insert throws a runtime exception. What does the database show for the pot, and what does Ada's client see?

   <details><summary>Answer</summary>

   The pot still shows its original count: the exception escapes the lambda, the template rolls back, and the decrement is undone with everything else in the transaction. Ada gets the catch-all 500 problem (logged in full under her request ID) — an honest failure, not a silent half-order.

   </details>

8. <!-- q: mcq id="e94d3471" -->
   With `SPRING_PROFILES_ACTIVE` unset, which `OrdersRepository` bean does the container inject after this lesson?

   - [x] `InMemoryOrdersRepository`, through its `@Profile("!postgres")` — the PostgreSQL one is not registered in that run
   - [ ] `PgOrdersRepository`, because it was added last
   - [ ] Both, alternating per call
   - [ ] Neither; startup fails, since orders now need the database

   <details><summary>Answer</summary>

   Profiles decide existence per run, one candidate each way — the same one-line-per-run rule the menu has lived under since part 2. The database-backed run is opt-in by environment, never by editing code.

   </details>

## Practice
<!-- bite: 3ad12ecc-6571-4d97-b478-f8d72e7c5b5a -->

1. Forward-only status, in SQL: change `PgOrdersRepository.updateStatus` so the `UPDATE` only matches allowed moves (`pending` to `ready`, `ready` to `collected`) — the condition goes in the `WHERE`, beside the id. When it matches nothing, the service must tell "no such order" (existing 404) from "that move is not allowed": look the order up first, and throw a new `BadStatusChangeException` (kind `CONFLICT`, code `bad-status-change`, following `NotEnoughPortionsException`'s shape) when it exists but the update matched nothing. Two kitchen staff double-clicking one transition should produce one success and one 409, never a backwards move.
2. Run the twenty-for-five race from Trying the last plate three times. Count the `201`s each time.

**Done when** the double-click drill gives exactly one success, backwards status moves are refused 409 even in parallel, and the twenty-for-five race produces five `201`s every run.

## Your project so far
<!-- bite: 5c27ec93-ac4b-45d8-947f-ba1c9de4c4b0 -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── menu/                           ← unchanged since part 2
    ├── orders/
    │   ├── Order.java                  ← + createdAt (OffsetDateTime, from V002's column)
    │   ├── NotEnoughPortionsException.java  ← NEW: RULE_BROKEN not-enough-portions
    │   ├── OrdersRepository.java       ← placeTakingPortions / findById / updateStatus
    │   ├── PgOrdersRepository.java     ← NEW: @Profile("postgres"), template tx, guarded UPDATE
    │   ├── InMemoryOrdersRepository.java  ← @Profile("!postgres"), synchronized job, takes MenuRepository
    │   └── OrdersService.java          ← place delegates the take; changeStatus delegates the update
    └── shared/                         ← unchanged
```

The whole app now runs on Postgres under one environment variable, portions are taken in the same statement that checks for them, and the pot cannot be oversold by any number of app copies sharing the database. What remains is the family of races one statement cannot fix.

## Before moving on
<!-- bite: 98430b91-81cd-4760-9d13-21e6419f33a9 -->

Mama Put's data now survives restarts, two copies of the app agree, and the last plate goes to exactly one customer. But the last plate was one race on one row, fixed by one `UPDATE`. Staff restocking the same pot by sending totals, customers editing an order quantity from a stale read, and the kitchen reading several numbers at once are races too — and they need transactions drawn around *decisions*, not single statements.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/015-do-you-need-an-orm|Do You Need an ORM?]]. The choice between SQL you write and SQL a library writes, the signals for switching, and the hybrid most production teams run.

## Related
<!-- bite: e96e5871-70a2-49da-b3f2-82817ac9ac6c -->

- [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|Previous: Data with PostgreSQL 2]]
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: the last plate sold twice, stepped through on two connections
- [[backend/05-database-internals/index|Database Internals]] — the ideas in any framework: indexes, plans, transactions, isolation, N+1, pools and migrations

## About this lesson
<!-- bite: 4451d20d-a707-4a2b-af56-93f1683447d3 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] in Spring idiom (a `TransactionTemplate` boundary inside the orders repository job where Express wraps `inTransaction`, the `@Profile("postgres")` swap counted honestly against the index blurb's "one line", `createdAt` joining `Order` from the existing `V002` column), against the part-2 state Data with PostgreSQL 2 created, and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21 as the full tree of this lesson's end state, and the guarded-take arithmetic was exercised on the labelled scratch `postgres:16-alpine` (the conditional update returns the price once and nothing the second time, a rolled-back insert restores the pot, a bad dish id is refused `23503`) — template participation of the named template, profile activation from the environment, and every HTTP answer are not observed and are on this batch's live-check list. Lessons pin `postgres:17`.
- **Level:** Intermediate. Lesson 14, part 3 of 3 on PostgreSQL, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers the check-then-act race, the conditional `UPDATE ... RETURNING` fix inside a transaction, the orders repository redesign around `placeTakingPortions`, the in-memory job behind the same interface, and the completed profile swap.
