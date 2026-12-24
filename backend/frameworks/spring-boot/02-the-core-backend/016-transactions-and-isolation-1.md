---
id: 5fb194d1-bcf0-4930-80a1-52307e1b955c
---

# Transactions and Isolation 1: Lost Updates and Consistent Reads

**Isolation is how much one transaction may see of the others running at the same time.**

## Before you start
<!-- bite: 8c01111d-ffa3-4767-b128-af51c5c6500d -->

You should have the guarded last-plate update and the transaction template from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]], with both repositories on Postgres under the `postgres` profile.

After this lesson you will be able to:

1. Spot a lost update, and fix it with an update that works from the current value.
2. Lock a row with `SELECT ... FOR UPDATE` when the code must read it before deciding, inside a transaction the service declares.
3. Read several numbers from one consistent snapshot, and say what Spring's transaction annotations will and will not roll back.

## What isolation is
<!-- bite: 9c334db3-a0dd-4a04-87aa-6a2a537a2d9b -->

The last plate now goes to exactly one customer. But that was one race, on one row, fixed with one `UPDATE`. What happens when two staff restock the same pot, or the kitchen reads two numbers that should agree? Postgres lets you choose a level per transaction: Read Committed (the default), Repeatable Read, or Serializable — and Spring takes the choice as an attribute on the boundary you already learned to draw. A transaction makes its own changes all-or-nothing. Isolation governs everyone else's changes arriving in the middle of yours.

This is part 1 of 2. Here we fix two races Read Committed allows — a lost restock and a double-edited order — and give the kitchen a summary whose numbers agree. Part 2 meets a rule no single row can protect.

## Where we stopped
<!-- bite: 301919e2-618c-4d54-b4b7-1eb53c46fc59 -->

Data with PostgreSQL 1–3 made Mama Put's data last, and the last-plate `UPDATE` made "look and take" one step, all at Postgres's default level, **Read Committed** — enough for one statement. But Mama Put now has three more jobs that read and then write: staff restocking the pot, customers changing a pending order's quantity, and the kitchen reading its numbers for the day. Each one reads a value, and each read can go stale in a different way.

## Think of it like this
<!-- bite: 064bb258-b715-4d9a-bf5b-22ca1f7ffa5a -->

Mama has one notebook where she writes how many plates are left. Tunde cooks 10 more plates of jollof. He looks: "3 left". He goes to wash his hands. Meanwhile Kemi cooks 5 more, looks ("3 left"), and writes "8". Tunde comes back and writes "13". The pot holds 18 plates; the notebook says 13. Five plates vanished from the books, though nobody ate them.

The fix is to stop writing the answer and start writing the change: "add 10", "add 5". Whoever writes second adds to what's there *now*.

**Where the picture stops working.** In Mama's notebook Kemi can see Tunde's pen hovering. A database transaction cannot see another's uncommitted work, and at Read Committed each statement sees the latest committed value — not the value your earlier statement saw. That gap between two statements is where every race in this lesson lives.

## Terms used in this lesson
<!-- bite: 4b3b14b0-6afa-49cd-96cf-f8cd6e21fd30 -->

1. **Isolation level**: This is the setting that decides what a transaction sees of other transactions' committed changes while it runs.
2. **Read Committed**: This is Postgres's default level. Each statement sees everything committed before that statement started, so two statements in one transaction can see different data.
3. **Repeatable Read**: This is the level where the whole transaction sees one **snapshot**: the database as it was when the transaction's first statement ran.
4. **Lost update**: This is when two transactions read the same value, each computes a new one, and the second write silently replaces the first.
5. **Row lock**: This is a mark Postgres puts on a row being changed, or read with `FOR UPDATE`. Another transaction that wants to change or lock the same row waits until the first commits or rolls back.

## Step 1: the lost restock
<!-- bite: 05076006-02e1-46fd-86a2-d5bd8a387be9 -->

Today staff restock with the menu `PATCH`, sending the new total: `{"portionsLeft": 13}`. The kitchen tablet works out the total itself: it reads the dish, adds what was cooked, and sends the result. That is the notebook story again: two tablets, two reads of `3`, two writes, one lost. Each request is fine on its own. **The client did arithmetic on a value that was already stale when it arrived**, and no isolation level on the server can fix that, because the read and the write are two separate requests.

The fix is a route that sends the *change*, and SQL that adds it to whatever is there at the moment of writing:

```sql
UPDATE dishes
   SET portions_left = portions_left + :add
 WHERE id = :dishId
RETURNING id, name, price_naira, available, portions_left;
```

`portions_left + :add` is worked out by Postgres while it holds the row lock. If Tunde's update runs first, Kemi's waits for it, then adds 5 to 13. Nothing is lost. No `@Transactional` is needed either, because one statement is already atomic: it happens completely or not at all.

Now the pieces, in order. First the input record, `menu/Restock.java`. Bean Validation has no ready-made "not zero" rule, so the service will check that:

```java
package com.mamaput.mamaput.menu;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;

public record Restock(@Min(-200) @Max(200) int add) {
}
```

Up to 200 plates at a time, and a negative number is allowed, so staff can correct a miscount. The repository grows one method in `menu/MenuRepository.java`:

```java
    Optional<Dish> restock(long dishId, int add);
```

`PgMenuRepository` gets the update above. A correction that would take the pot below zero breaks the `CHECK` on `portions_left`, and Postgres answers with the code `23514`. That's a rule being kept (422), not a bug (500), so we translate it. The class already has `sqlStateOf` from [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2]]:

```java
    @Override
    public Optional<Dish> restock(long dishId, int add) {
        try {
            List<Dish> rows = jdbc.query(
                    "UPDATE dishes SET portions_left = portions_left + :add WHERE id = :dishId "
                            + "RETURNING " + COLUMNS,
                    Map.of("dishId", dishId, "add", add),
                    (rs, rowNum) -> toDish(rs));
            return rows.stream().findFirst();
        } catch (DataIntegrityViolationException ex) {
            if ("23514".equals(sqlStateOf(ex))) {
                throw new RestockBelowZeroException();
            }
            throw ex;
        }
    }
```

`menu/RestockBelowZeroException.java` uses the code `not-enough-portions`, the same one orders use, because to the client it's the same refusal:

```java
package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class RestockBelowZeroException extends ApiException {

    public RestockBelowZeroException() {
        super(ErrorKind.RULE_BROKEN, "not-enough-portions",
                "That correction would take the pot below zero portions.");
    }
}
```

`InMemoryMenuRepository` needs the method too, or the project won't compile:

<details><summary>The in-memory restock</summary>

```java
    public synchronized Optional<Dish> restock(long dishId, int add) {
        Optional<Dish> found = findById(dishId);
        if (found.isEmpty()) {
            return Optional.empty();
        }
        Dish dish = found.get();
        if (dish.portionsLeft() + add < 0) {
            throw new RestockBelowZeroException();
        }
        Dish updated = new Dish(dish.id(), dish.name(), dish.priceNaira(),
                dish.available(), dish.portionsLeft() + add);
        replace(updated);
        return Optional.of(updated);
    }
```

</details>

The service adds its one rule, in `menu/MenuService.java`:

```java
    public Dish restock(long dishId, int add) {
        if (add == 0) {
            throw new BadRestockException();
        }
        return menuRepository.restock(dishId, add)
                .orElseThrow(() -> new DishNotFoundException(dishId));
    }
```

<details><summary>menu/BadRestockException.java</summary>

```java
package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadRestockException extends ApiException {

    public BadRestockException() {
        super(ErrorKind.INVALID, "invalid-request", "A restock must add or take away at least one plate.");
    }
}
```

</details>

Last, the route in `MenuController`. The interceptor guards every write under `/menu/**`, so this one needs the staff key:

```java
    @PostMapping("/{dishId}/restock")
    public Envelope<Dish> restock(@PathVariable long dishId, @Valid @RequestBody Restock input) {
        return new Envelope<>(menuService.restock(dishId, input.add()), null);
    }
```

**Update the test too.** The fake menu store in `OrdersServiceTest` also implements `MenuRepository`, so it needs the new method. No test there restocks, so it can refuse:

```java
        @Override
        public Optional<Dish> restock(long dishId, int add) {
            throw new UnsupportedOperationException();
        }
```

## Seeing the lost restock
<!-- bite: 65570040-4dbf-4a1f-aa68-25326378ce5f -->

Tunde's and Kemi's restocks, sent as totals and sent as changes.

![Two staff restock jollof, which has 3 portions: sent as totals, both read 3, Tunde writes 13 and Kemi writes 8, so the pot shows 8 instead of 18; sent as changes, the second update waits for the row lock, then adds 5 to 13, giving 18.](../../../images/sb3-lost-restock.svg)

## Step 2: when the code has to read first
<!-- bite: 3e60c50f-f82c-4ae4-8354-48ac5a9e98e1 -->

Some changes cannot be written as one `UPDATE`, because the code needs to look before it decides. Customers can now change a pending order: `PATCH /orders/{orderId}` with a new quantity. The steps are: read the order (its dish, its quantity, whether it is still pending); work out the difference (2 plates to 3 takes one more portion, 3 to 1 gives two back); take or return that many portions; save the new quantity at today's price.

Two edits at once — a phone that sent twice, two family members on one account — both read "2 plates", both work out their difference from 2, and the pot ends up wrong by exactly the second edit's difference. A lost update again, this time inside our own code, where a transaction *can* help: lock the order row when we read it, and the second edit's read waits until the first commits and reads the new quantity.

This job changes the order row and the dish row, and makes decisions in Java in between. So **the service method carries the transaction**. `Transactional` comes from `org.springframework.transaction.annotation`:

```java
    @Transactional
    public Order changeQuantity(long orderId, int quantity) {
        if (quantity < 1 || quantity > 20) {
            throw new BadQuantityException();
        }
        Order order = ordersRepository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        if (!"pending".equals(order.status())) {
            throw new OrderNotPendingException();
        }
        int delta = quantity - order.quantity();
        if (delta == 0) {
            return order;
        }
        int priceNaira = ordersRepository.adjustPortions(order.dishId(), delta)
                .orElseThrow(() -> new NotEnoughPortionsException(
                        menuService.getOrThrow(order.dishId()).name(), quantity));
        ordersRepository.setQuantity(orderId, quantity, priceNaira * quantity);
        return new Order(orderId, order.dishId(), quantity, priceNaira * quantity,
                order.status(), order.createdAt());
    }
```

Three facts about Spring make that method work.

**First, the annotation is a proxy, and the proxy is the boundary.** A **proxy** is a stand-in object that Spring puts in front of your class. Callers get the proxy. It begins a transaction, calls your method, then commits or rolls back. So the annotation only works when the call comes from *another* class. If a method calls another method of its own class, the call never passes the proxy, and there is no transaction at all. Part 2 meets the place where this matters.

**Second, the repository's methods join the transaction that is already open.** `findByIdForUpdate`, `adjustPortions` and `setQuantity` are ordinary `jdbc` calls in `PgOrdersRepository`. Inside this method they all use the one connection the proxy is holding. Add their first lines to the `OrdersRepository` interface as well:

```java
    @Override
    public Optional<Order> findByIdForUpdate(long orderId) {
        List<Order> rows = jdbc.query(
                "SELECT " + COLUMNS + " FROM orders WHERE id = :id FOR UPDATE",
                Map.of("id", orderId),
                (rs, rowNum) -> toOrder(rs));
        return rows.stream().findFirst();
    }

    @Override
    public OptionalInt adjustPortions(long dishId, int delta) {
        List<Integer> prices = jdbc.query(
                "UPDATE dishes SET portions_left = portions_left - :delta WHERE id = :dishId "
                        + "AND portions_left >= :delta AND (available OR :delta <= 0) "
                        + "RETURNING price_naira",
                Map.of("dishId", dishId, "delta", delta),
                (rs, rowNum) -> rs.getInt("price_naira"));
        return prices.isEmpty() ? OptionalInt.empty() : OptionalInt.of(prices.get(0));
    }

    @Override
    public boolean setQuantity(long orderId, int quantity, int totalNaira) {
        int changed = jdbc.update(
                "UPDATE orders SET quantity = :quantity, total_naira = :totalNaira WHERE id = :id",
                Map.of("id", orderId, "quantity", quantity, "totalNaira", totalNaira));
        return changed == 1;
    }
```

`FOR UPDATE` locks only for this transaction — the lock releases at commit or rollback, which is why the read and the writes must share one boundary. The status check sits inside the lock: if the kitchen marks the order ready while the customer edits, one waits for the other, and the edit either sees `pending` and finishes or sees `ready` and throws. Giving portions back uses the same statement: a negative `delta` makes `portions_left - (-2)` add 2, the `>= :delta` test is trivially true, and `(available OR :delta <= 0)` lets a finished dish still take portions back while refusing to give more out. One statement, both directions.

`InMemoryOrdersRepository` gets the same three methods. They keep the app compiling, but there is no row lock in memory, so only the Postgres version is safe when two edits arrive together:

<details><summary>The three in-memory methods</summary>

```java
    @Override
    public synchronized Optional<Order> findByIdForUpdate(long orderId) {
        return findById(orderId);
    }

    @Override
    public synchronized OptionalInt adjustPortions(long dishId, int delta) {
        Optional<Dish> found = menuRepository.findById(dishId);
        if (found.isEmpty()) {
            return OptionalInt.empty();
        }
        Dish dish = found.get();
        if (dish.portionsLeft() < delta || (!dish.available() && delta > 0)) {
            return OptionalInt.empty();
        }
        menuRepository.replace(new Dish(dish.id(), dish.name(), dish.priceNaira(),
                dish.available(), dish.portionsLeft() - delta));
        return OptionalInt.of(dish.priceNaira());
    }

    @Override
    public synchronized boolean setQuantity(long orderId, int quantity, int totalNaira) {
        for (int i = 0; i < orders.size(); i++) {
            Order current = orders.get(i);
            if (current.id() == orderId) {
                orders.set(i, new Order(current.id(), current.dishId(), quantity,
                        totalNaira, current.status(), current.createdAt()));
                return true;
            }
        }
        return false;
    }
```

</details>

The route needs an exception, an input record and a controller method:

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class OrderNotPendingException extends ApiException {

    public OrderNotPendingException() {
        super(ErrorKind.CONFLICT, "order-not-pending", "Only a pending order can be changed.");
    }
}
```

```java
package com.mamaput.mamaput.orders;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.Positive;

@JsonIgnoreProperties(ignoreUnknown = true)
public record ChangeQuantity(@Positive int quantity) {
}
```

```java
    @PatchMapping("/{orderId}")
    public Envelope<Order> changeQuantity(@PathVariable long orderId,
                                          @Valid @RequestBody ChangeQuantity input) {
        return new Envelope<>(ordersService.changeQuantity(orderId, input.quantity()), null);
    }
```

**Third, rollback has rules, and one of them is a trap.** Spring rolls back when a *runtime* exception escapes a transactional method. Our `ApiException` extends `RuntimeException`, so every refusal above (`bad-quantity`, `order-not-pending`, `not-enough-portions`, `order-not-found`) rolls the transaction back. A **checked** exception, the kind Java makes you declare with `throws`, does the opposite: Spring commits. Never write this:

```java
    // NEVER — a checked exception escaping a @Transactional method COMMITS the work done so far
    @Transactional
    public Dish restockWithReport(long dishId, int add) throws IOException {
        Dish updated = menuService.restock(dishId, add);   // written inside this transaction
        auditLog.write(updated);                          // throws IOException (checked)
        return updated;                                   // never reached — and the restock committed anyway
    }
```

The fix, when a checked exception truly must roll back, is to name it: `@Transactional(rollbackFor = IOException.class)`. In Mama Put we keep it simpler: our refusals are all runtime exceptions, and checked exceptions stay out of transactional methods.

## Seeing the order edit with a lock
<!-- bite: 42a0e218-3f7d-4d1c-8067-6938a1f93781 -->

Two edits of one order, at the same moment, without and with the lock.

![An order for 2 plates is edited to 3 and to 4 at the same moment: without a lock both read 2, take 1 and 2 portions, 3 in all, while the order ends at 4 plates, which needed only 2 more; with FOR UPDATE the second edit waits, reads 3, takes 1 more, so 2 portions are taken in all and the books match.](../../../images/sb3-order-edit-lock.svg)

## Step 3: a summary whose numbers agree
<!-- bite: 1947f752-87b1-45cb-b345-c0217e29047d -->

The kitchen wants one screen at the start of each shift: how many orders are waiting, how many plates that is, today's takings, and what is left in each available pot. That is three repository questions — two aggregates over `orders`, one list over `dishes` — and at Read Committed each statement gets its own fresh view. Place an order between the first and second query and the screen shows "12 orders waiting" beside takings that already include order 13 and a pot already one plate lower. Each number was true. Together they never were.

To get one snapshot, put the level on the annotation, on the service method:

```java
    @Transactional(isolation = Isolation.REPEATABLE_READ, readOnly = true)
    public KitchenSummary summary() {
        return ordersRepository.summary();
    }
```

`Isolation` is in the same package as `Transactional`. `readOnly = true` tells Postgres that this transaction writes nothing, so a write inside it by mistake is refused. The answer needs two small records in `orders/`:

```java
package com.mamaput.mamaput.orders;

public record DishStock(String name, int portionsLeft) {
}
```

```java
package com.mamaput.mamaput.orders;

import java.util.List;

public record KitchenSummary(long pendingOrders, long pendingPlates, long takingsNaira,
                             List<DishStock> dishes) {
}
```

In `orders/PgOrdersRepository.java` the three queries run inside that one transaction (add `KitchenSummary summary();` to the interface):

```java
    @Override
    public KitchenSummary summary() {
        long[] pending = jdbc.queryForObject(
                "SELECT count(*) AS orders, coalesce(sum(quantity), 0) AS plates "
                        + "FROM orders WHERE status = 'pending'",
                Map.of(),
                (rs, rowNum) -> new long[]{rs.getLong("orders"), rs.getLong("plates")});
        long takings = jdbc.queryForObject(
                "SELECT coalesce(sum(total_naira), 0) FROM orders "
                        + "WHERE created_at >= date_trunc('day', now() AT TIME ZONE 'Africa/Lagos') "
                        + "AT TIME ZONE 'Africa/Lagos'",
                Map.of(),
                Long.class);
        List<DishStock> dishes = jdbc.query(
                "SELECT name, portions_left FROM dishes WHERE available ORDER BY name",
                Map.of(),
                (rs, rowNum) -> new DishStock(rs.getString("name"), rs.getInt("portions_left")));
        return new KitchenSummary(pending[0], pending[1], takings, dishes);
    }
```

The second query finds when today began *in Lagos*: it takes the time now in Lagos, cuts it back to midnight, and turns that into an exact moment again. Without this, "today" would start at midnight wherever the server is.

<details><summary>The in-memory summary</summary>

```java
    @Override
    public synchronized KitchenSummary summary() {
        ZoneId lagos = ZoneId.of("Africa/Lagos");
        LocalDate today = LocalDate.now(lagos);
        long pendingOrders = 0;
        long pendingPlates = 0;
        long takingsNaira = 0;
        for (Order order : orders) {
            if (order.status().equals("pending")) {
                pendingOrders++;
                pendingPlates += order.quantity();
            }
            if (order.createdAt().atZoneSameInstant(lagos).toLocalDate().equals(today)) {
                takingsNaira += order.totalNaira();
            }
        }
        List<DishStock> dishes = menuRepository.list().stream()
                .filter(Dish::available)
                .sorted(Comparator.comparing(Dish::name))
                .map(dish -> new DishStock(dish.name(), dish.portionsLeft()))
                .toList();
        return new KitchenSummary(pendingOrders, pendingPlates, takingsNaira, dishes);
    }
```

</details>


The route goes in `OrdersController`:

```java
    @GetMapping("/summary")
    public Envelope<KitchenSummary> summary() {
        return new Envelope<>(ordersService.summary(), null);
    }
```

Two notes. First, the exact path `/orders/summary` wins over `/orders/{orderId}`, as you saw in Routing. Second, `KitchenOnlyInterceptor` only watches `/menu/**` and lets every `GET` pass, so anyone can read this screen. Practice task 3 closes it for now, and the lessons on logging in replace the staff key completely.

A snapshot isn't free. This transaction holds one of the pool's 10 connections until all three queries finish. With ten summaries running at once, the eleventh waits. That's fine for a screen opened once a shift, but not for every list request.

## Seeing one snapshot
<!-- bite: 18c509cc-f571-452d-8f86-8c85e3c5730c -->

The same three queries, with order 13 committed after the first one.

![The summary's three queries with order 13 committed after the first one: at Read Committed the first says 12 orders waiting, the second's takings include order 13, and the third shows the pot one plate lower, so the numbers disagree; at Repeatable Read all three see the snapshot from the first query, and order 13 appears in the next summary.](../../../images/sb3-snapshot.svg)

## The Java in this lesson
<!-- bite: 28e39ab4-7102-4608-8c9d-0d63ece8c333 -->

1. **`@Transactional` on a service method**: Spring's proxy begins the transaction before your code runs, and commits or rolls back after. A runtime exception rolls back. A checked one commits, unless `rollbackFor` names it. The proxy only sees calls from other classes.
2. **`Isolation.REPEATABLE_READ` as an attribute**: The level is an enum (a fixed list of names), so a typing mistake doesn't compile, and nothing a client sends can change it.
3. **`readOnly = true`**: Tells Postgres this transaction only reads. A write inside it fails.
4. **`OptionalInt` from `adjustPortions`**: An `Optional` made for `int`. Empty means the `UPDATE` matched no row. Otherwise it holds the dish's price now, read by the same statement that moved the portions.
5. **`FOR UPDATE` inside the boundary**: The lock lasts as long as the transaction. Outside a transaction, it ends with its own statement and protects nothing.

## Your project so far
<!-- bite: c15b126a-f38d-4427-8ad7-53461aabacff -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── menu/
    │   ├── Restock.java                       ← NEW: @Min(-200) @Max(200) add
    │   ├── BadRestockException.java           ← NEW: INVALID invalid-request (add == 0)
    │   ├── RestockBelowZeroException.java     ← NEW: RULE_BROKEN not-enough-portions (23514)
    │   ├── MenuRepository.java                ← + restock(dishId, add)
    │   ├── PgMenuRepository.java              ← relative UPDATE RETURNING; 23514 translated
    │   ├── InMemoryMenuRepository.java        ← synchronized restock (same refusal)
    │   ├── MenuService.java                   ← restock: zero check, then delegate
    │   └── MenuController.java                ← POST /{dishId}/restock (staff-guarded write)
    └── orders/
        ├── ChangeQuantity.java                ← NEW: @Positive quantity
        ├── OrderNotPendingException.java      ← NEW: CONFLICT order-not-pending
        ├── KitchenSummary.java, DishStock.java ← NEW: the summary records
        ├── OrdersRepository.java              ← + findByIdForUpdate, adjustPortions, setQuantity, summary
        ├── PgOrdersRepository.java            ← FOR UPDATE read; delta guard; snapshot queries
        ├── InMemoryOrdersRepository.java      ← synchronized equivalents
        ├── OrdersService.java                 ← @Transactional changeQuantity; RR read-only summary
        └── OrdersController.java              ← PATCH /{orderId}, GET /summary
```

In `src/test/java/`, the fake store in `OrdersServiceTest` gained `restock`.

Only the changed and new files are shown. Every fix so far locked a row that already existed — the dish, the order. Part 2 is about the row that does not exist yet.

## Common pitfalls
<!-- bite: 6e7e05cf-40fa-4311-8210-787b38e527b3 -->

1. **Sending totals for things changed by adding.** Two clients, one lost. Send the change; add it in SQL under the lock.
2. **Reading, deciding, then writing without a lock.** Another transaction changes the row in between. `SELECT ... FOR UPDATE`, inside one boundary.
3. **Locking outside a transaction.** The lock ends with its statement and protects nothing. The annotation must actually be in effect — public method, called through the proxy.
4. **Related numbers read at Read Committed.** Each is true; together they may not be. One Repeatable Read, read-only boundary for the set.
5. **Assuming checked exceptions roll back.** They commit. Business refusals here are runtime exceptions by design; `rollbackFor` is the named exception to that rule, used deliberately or not at all.
6. **Self-invocation.** Calling your own `@Transactional` method from another method of the same class skips the proxy: no transaction, no lasting lock, no rollback. Part 2 uses a helper class for this reason.

## Check your understanding
<!-- bite: 488987fc-7948-48ad-9604-92c14a2a44ea -->

Try each one before you open the answer.

1. <!-- q: exact id="0324c724" answer="18" -->
   Jollof has 3 portions. Tunde adds 10, Kemi adds 5, at the same moment, each tablet sending the *total* it worked out from 3 (`13` and `8`). How many portions really stand in the pot?

   <details><summary>Answer</summary>

   `18` (3 + 10 + 5) — but the database shows whichever total landed last, `13` or `8`, because each tablet did its sum on a value already out of date and one restock was lost on paper. Sending the change instead makes Postgres add each to the value under the row lock, and the books show the same 18 that is really there.

   </details>

2. <!-- q: mcq id="055f0b53" -->
   Which restock is safe whatever other staff do at the same moment?

   - [x] `UPDATE dishes SET portions_left = portions_left + 5 WHERE id = 1`
   - [ ] `UPDATE dishes SET portions_left = 8 WHERE id = 1`
   - [ ] Read `portions_left` in the service, then update with the read value plus 5
   - [ ] The second option, inside a Repeatable Read transaction

   <details><summary>Answer</summary>

   The first. Postgres adds 5 to the value it finds while holding the row lock, so a second restock waits and adds to the new value. Isolation levels cannot rescue arithmetic done by a client on a stale read — the read and write were separate requests.

   </details>

3. <!-- q: mcq id="9f039637" -->
   Why does `changeQuantity` read the order with `SELECT ... FOR UPDATE`?

   - [x] So a second edit of the same order waits, then reads the new quantity before computing its delta
   - [ ] So the kitchen cannot read the order at all while editing
   - [ ] Because a plain `SELECT` cannot run inside a transaction
   - [ ] So Postgres itself checks the quantity is between 1 and 20

   <details><summary>Answer</summary>

   The delta is computed from the quantity read. With the lock, the second edit waits for the first commit and computes from the new quantity. Ordinary reads are not blocked — only another `FOR UPDATE` (or an update) on that row waits.

   </details>

4. <!-- q: exact id="6f2d4afe" answer="3" accept="three" -->
   An order for 2 plates is edited to 3 and to 4 at the same moment, with no lock. Both edits read 2. How many portions are taken in all?

   <details><summary>Answer</summary>

   `3`: 1 for the edit to 3, 2 for the edit to 4, each computed from the stale 2. The order ends at 4 plates, which needed only 2 more than the original — one portion vanished from the pot. With `FOR UPDATE`, the second edit reads 3 and takes 1, totalling 2.

   </details>

5. <!-- q: gap id="4c1d55fd" answers="Repeatable Read|repeatable read|REPEATABLE READ" -->
   For the kitchen summary, all three queries should see one snapshot of the database. The isolation level that gives that is ___.

   <details><summary>Answer</summary>

   Repeatable Read. Every statement in the transaction sees the database as it was at the transaction's first query — order 13, committed mid-summary, waits for the next summary.

   </details>

6. <!-- q: exact id="73122938" answer="2" accept="two" -->
   The pool caps at 10 connections. Twelve read-only Repeatable Read summaries run at the same moment, each pinning one connection for its three queries. How many summaries wait for a returned connection?

   <details><summary>Answer</summary>

   `2`. Ten pin the pool's ten connections; the other two wait for a summary to finish and release its pin. A snapshot holds its connection open — the cost of numbers that agree.

   </details>

7. <!-- q: open id="ba969503" -->
   A `@Transactional` service method writes a row, then throws a checked `IOException` from a reporting step. What is committed, what does the client see, and what is the one-attribute fix?

   <details><summary>Answer</summary>

   The row is committed — checked exceptions commit by default, so the write survives even though the method failed. The client sees the 500 door's problem (the exception reaches `ApiErrors`). The fix is `@Transactional(rollbackFor = IOException.class)`. Mama Put avoids the problem by using runtime exceptions for every refusal.

   </details>

8. <!-- q: mcq id="d91be7dc" -->
   Why is it safe to write the isolation level as `Isolation.REPEATABLE_READ`?

   - [x] It is one of a fixed list of names that Java checks, and nothing a client sends can change it
   - [ ] Annotations are always safer than strings
   - [ ] Postgres only accepts isolation levels written in Java
   - [ ] The service pastes it into the SQL

   <details><summary>Answer</summary>

   `Isolation` is an enum: a fixed list. A typing mistake doesn't compile, and no text from a request ever reaches it.

   </details>

## Practice
<!-- bite: f4907ea4-014b-4535-87cf-453af3d2469b -->

1. Two staff tablets, sent as changes this time: fire `POST /menu/1/restock` with `add` 10 and 5 in parallel (`&` backgrounding), ten times over. Count the final portions each run — it must always rise by exactly 15.
2. Double-edit one pending order (2 plates, edited to 3 and to 4 in parallel). Confirm the pot moved by exactly 2 portions, and that editing after the kitchen marks it `ready` answers 409 `order-not-pending`.
3. Close the summary guard explicitly: add `"/orders/summary"` to the interceptor's paths in `WebConfig`, and make `KitchenOnlyInterceptor.preHandle` also require the staff key when the request URI is exactly `/orders/summary`, then verify the no-key call answers 401 and the keyed call answers the summary.

**Done when** ten parallel restock pairs always add 15, the parallel edits leave the pot matching the final quantity, the ready order refuses edits 409, and the summary is staff-gated by your interceptor change.

## Before moving on
<!-- bite: 532d048e-0ad6-45c1-b056-6c1fe4e15f8e -->

Mama Put no longer loses restocks or miscounts edited orders, and the kitchen's summary shows numbers that were all true at the same moment.

Every fix so far locked a row that already existed. But Mama has a new rule: the kitchen can only have 30 plates waiting at once. "Is there room?" is a question about many orders, including ones that do not exist yet. There is no single row to lock.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]. A rule across many rows, Serializable with a retry, and two transactions waiting for each other forever.

## Related
<!-- bite: e9ccaa80-7661-4ea3-a499-ca835a74003a -->

- [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Previous: Data with PostgreSQL 3]]
- [[backend/05-database-internals/09-isolation-levels-1/index|Isolation Levels 1]]: Read Committed and Repeatable Read, stepped through on two connections
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: atomic updates and `FOR UPDATE`, in any framework

## About this lesson
<!-- bite: 8710bb00-def8-4b61-a46e-2d71e9a5eeb0 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. Two restocks sent together added 15 in all 10 tries, and two edits sent together left the pot matching the order in all 10 tries. 300 summaries taken while 100 orders arrived all agreed with themselves. Then the fixes were taken out on purpose. Without `FOR UPDATE`, two edits took 3 portions in all 10 tries, whether the order ended at 3 plates or 4. Without `REPEATABLE_READ`, some summaries were one plate out. The rules for checked exceptions, `rollbackFor`, self-calls and `readOnly` were each tested too. Practice task 3 was half tried: the summary without the staff key answers 401, but it wasn't asked for with the key. Not run: the in-memory versions, which were only compiled.
- **Level:** Intermediate. Lesson 16, part 1 of 2 on transactions and isolation, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers isolation levels, lost updates from client-side arithmetic and the relative update that fixes them, `SELECT ... FOR UPDATE` for read-decide-write inside a service transaction, editing a pending order safely, when a transaction rolls back and when it commits, and a read-only Repeatable Read snapshot for the kitchen summary.
