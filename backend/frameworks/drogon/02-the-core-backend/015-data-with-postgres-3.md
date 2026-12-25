---
id: 31c20043-2b03-4d68-95ec-5ededd209e07
---

# Data with PostgreSQL 3: The Last Plate

**A transaction is a group of SQL statements that the database treats as one: either all of them happen, or none of them do.**

## Before you start
<!-- bite: 61e64cd4-d75d-4a50-ba4e-b1db957e2a27 -->

You should have the pool, `shared::db()` and the menu's Postgres store from [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|014 — Data with PostgreSQL 2]], and the migration runner from [[backend/frameworks/drogon/02-the-core-backend/013-data-with-postgres-1|013 — Data with PostgreSQL 1]].

After this lesson you will be able to:

1. Explain why "look, then take" sells one plate twice.
2. Check and take in one guarded `UPDATE`.
3. Write the plate and the order in one Drogon transaction.
4. Say when that transaction commits, and when you must call `rollback()` yourself.
5. Add orders to the API without changing a rule in the menu.

## What a transaction is
<!-- bite: 8db85641-eead-42aa-b2ce-2b53874316ef -->

Mama has one plate of jollof left. Ada and Bayo press "order" at the same moment. Each request must do two things: take a plate from the pot, and write an order in the book.

If the first happens and the second fails, a plate has vanished and nobody has an order. If both customers take the same plate, one of them will arrive hungry and leave angry.

A transaction solves the first problem. It starts with `BEGIN`. Then `COMMIT` keeps everything, or `ROLLBACK` undoes everything. The second problem needs one carefully written `UPDATE`. We'll use both, in one method.

## Think of it like this
<!-- bite: 2322c603-cd0a-4b44-bfc5-b59ead74f0f2 -->

You're buying a phone from someone you've just met. You hold out the money, they hold out the phone, and you both let go together. If either of you pulls back, both keep what they had. Nobody ends up with the money and the phone.

That handover is a transaction.

**Where the picture stops working:** you can see the other person's hands. Ada and Bayo can't see each other at all, so the database has to make one of them wait.

## Terms used in this lesson
<!-- bite: 9b63b568-c3d2-4ad4-8423-389b5ae8a9c2 -->

1. **Race condition**: This is a bug where the result depends on which of two requests gets there first.
2. **Guarded update**: This is also known as a conditional update. It's an `UPDATE` whose `WHERE` holds the rule that must still be true.
3. **Row lock**: This is Postgres letting only one transaction change a row at a time. Others wait.
4. **Commit**: This is keeping every change in the transaction.
5. **Rollback**: This is undoing every change in the transaction.
6. **Destructor**: This is the C++ code that runs when an object goes away. Drogon's transaction commits in its destructor.

## Step 1: a column that counts plates
<!-- bite: c85a5dd3-d330-447b-8e30-7bddf7b4a3b5 -->

Nothing in the tables says how many plates are left. An applied migration is never edited, so this is a new file, `db/migrations/003_add_portions_left.sql`:

```sql
ALTER TABLE dishes
    ADD COLUMN portions_left integer NOT NULL DEFAULT 0
    CHECK (portions_left >= 0);
```

The `CHECK` means the pot can never go below $0$, whatever the app does. Dishes that already exist get $0$, so nothing sells until the kitchen says how much it cooked.

Apply it, then fill the pots by hand:

```bash
bash db/migrate.sh      # applied 003_add_portions_left.sql
docker exec -i mama-put-db psql -U postgres -d mama_put -c \
  "UPDATE dishes SET portions_left = 20 WHERE available;"
```

**Done when** a second `bash db/migrate.sh` applies nothing, and setting `portions_left` to $-1$ is refused.

## Step 2: the version that sells it twice
<!-- bite: 2deaec39-1921-4949-93da-985d089e7b00 -->

Here is the code most people write first:

```cpp
const auto rows = co_await shared::db()->execSqlCoro(
    "SELECT portions_left FROM dishes WHERE id = $1", dishId);
const int left = rows[0]["portions_left"].as<int>();  // Ada sees 1. Bayo sees 1.
if (left < quantity)                                  // both pass
    throw shared::ruleBroken("not-enough-portions", "...");
co_await shared::db()->execSqlCoro(
    "UPDATE dishes SET portions_left = $2 WHERE id = $1", dishId, left - quantity);
// both save 0, and both go on to write an order
```

Every line is correct. The bug is in the gap between looking and taking, where the other request slipped in. By the time you save, the number you checked is old.

Test it alone and it always works, because nobody is there to slip in. Then Friday lunch comes.

The mutex from [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]] can't save you here. It only guards one copy of the app, and a second copy has its own.

## Step 3: look and take in one statement
<!-- bite: bacaf1a2-685c-4941-9ed0-b02e2aeca516 -->

Put the check inside the change:

```sql
UPDATE dishes
   SET portions_left = portions_left - $1
 WHERE id = $2 AND available AND portions_left >= $1
RETURNING price_naira
```

Read it as one sentence: take this many, only if the dish is on sale and that many are left, and tell me the price.

Postgres locks the row while Ada's update runs, so Bayo's update waits. When Ada commits, Postgres checks Bayo's `WHERE` again with the new number. $0 \ge 1$ is false, so nothing changes and no row comes back. No row means "too late".

The lock and the check are in the database, which every copy of the app shares. And the price comes from the same moment as the plate, so a price change one second later can't touch this order.

## Seeing the last plate
<!-- bite: 1e9ec21b-1501-43ca-98a1-e24d3f895857 -->

![One plate, two customers: look then take sells it twice, and the guarded UPDATE sells it once](../../../images/drogon3-last-plate.svg)

## Step 4: how a Drogon transaction ends
<!-- bite: 1144b4f5-b5d5-4755-88ea-3cb2253fff0d -->

`co_await shared::db()->newTransactionCoro()` borrows one connection, sends `BEGIN`, and gives you a `tx`. There's no `tx->commit()`. **When the last owner of `tx` lets go, its destructor sends `COMMIT`.**

![Three ways a Drogon transaction ends: destroyed after success it commits, a failed statement rolls it back, and your own throw commits unless you call rollback first](../../../images/drogon3-tx-end.svg)

If a statement fails, Drogon rolls back for you, then throws. But if your own code throws, Drogon doesn't know anything is wrong, so it **commits**.

That catches people, because in libpqxx and in Rust's sqlx, letting go means rollback. In Drogon, call `tx->rollback()` before you throw.

## Step 5: the order's shapes
<!-- bite: 4649e31b-fb94-4ecf-b3ba-04f3470eb439 -->

`src/orders/Order.h` holds plain data, and `src/orders/OrdersStore.h` says what a store can do:

```cpp
struct Order
{
    int64_t id;
    int64_t dishId;
    int quantity;
    int totalNaira;
    std::string status;
};

class IOrdersStore
{
public:
    virtual ~IOrdersStore() = default;
    virtual drogon::Task<Order> placeTakingPortions(int64_t dishId, int quantity) = 0;
    virtual drogon::Task<std::optional<Order>> get(int64_t id) = 0;
    virtual drogon::Task<std::optional<Order>> markReady(int64_t id) = 0;
};
```

`Order.h` also has `NewOrder`, with just a `dishId` and a `quantity`. The long name `placeTakingPortions` is on purpose: it says both things happen together.

## Step 6: take the plate and write the order
<!-- bite: a5e81987-3e23-41bc-bf1b-1c650400f71e -->

```cpp
drogon::Task<Order> PostgresOrdersStore::placeTakingPortions(int64_t dishId, int quantity)
{
    auto tx = co_await shared::db()->newTransactionCoro();
    const auto taken = co_await tx->execSqlCoro(
        "UPDATE dishes SET portions_left = portions_left - $1 "
        "WHERE id = $2 AND available AND portions_left >= $1 RETURNING price_naira",
        quantity, dishId);
    if (taken.empty())
    {
        tx->rollback();
        throw shared::ruleBroken("not-enough-portions", "There isn't enough of that dish left.");
    }
    const int total = taken[0]["price_naira"].as<int>() * quantity;
    const auto rows = co_await tx->execSqlCoro(
        "INSERT INTO orders (dish_id, quantity, total_naira) VALUES ($1, $2, $3) RETURNING "
        + kColumns, dishId, quantity, total);
    if (!co_await shared::CommitAwaiter{std::move(tx)})
        throw std::runtime_error("the order was not committed");
    co_return orderFrom(rows[0]);
}
```

Both statements use `tx`, because a rollback can't reach `shared::db()`'s other connections. `kColumns` and `orderFrom` map the five order columns, as in the menu's store.

## Step 6: wait for the commit
<!-- bite: a5856d73-0d97-49ea-9691-5b4c74c5a670 -->

A destructor can't wait for a reply, so you could answer "order placed" before Postgres agreed. This class, in `src/shared/Commit.h`, lets you `co_await` the result:

```cpp
struct CommitAwaiter : public drogon::CallbackAwaiter<bool>
{
    explicit CommitAwaiter(std::shared_ptr<drogon::orm::Transaction> tx) : tx_(std::move(tx)) {}

    void await_suspend(std::coroutine_handle<> handle)
    {
        auto last = std::move(tx_);
        last->setCommitCallback([this, handle](bool committed) {
            setValue(committed);
            handle.resume();
        });
    }  // last goes away here, so Drogon sends COMMIT

    std::shared_ptr<drogon::orm::Transaction> tx_;
};
```

Hand over `tx` with `std::move`: if your method kept a copy, the commit would never be sent. And never use this after a rollback, because the callback wouldn't come and the request would hang.

## Step 7: find an order, mark it ready
<!-- bite: f5ca989d-639f-4f22-870c-afd542f9e2ea -->

These are single statements, so they need no transaction:

```cpp
// src/orders/PostgresOrdersStore.cpp (continued)
drogon::Task<std::optional<Order>> PostgresOrdersStore::get(int64_t id)
{
    const auto rows = co_await shared::db()->execSqlCoro(
        "SELECT " + kColumns + " FROM orders WHERE id = $1", id);
    if (rows.empty())
        co_return std::nullopt;
    co_return orderFrom(rows[0]);
}

drogon::Task<std::optional<Order>> PostgresOrdersStore::markReady(int64_t id)
{
    const auto rows = co_await shared::db()->execSqlCoro(
        "UPDATE orders SET status = 'ready' "
        " WHERE id = $1 AND status = 'pending' RETURNING " + kColumns, id);
    if (rows.empty())
        co_return std::nullopt;
    co_return orderFrom(rows[0]);
}
```

`markReady` is guarded too. If two cooks tap the same order, the first changes it and the second gets no row.

## Step 8: the rules, in the service
<!-- bite: 6c913b33-c771-4840-bb95-cabcca3d665e -->

```cpp
drogon::Task<Order> OrdersService::place(NewOrder input)
{
    const Dish dish = co_await menu_.get(input.dishId);  // throws dish-not-found
    if (!dish.available)
        throw shared::ruleBroken("dish-unavailable", "That dish is finished for today.");
    co_return co_await store_.placeTakingPortions(input.dishId, input.quantity);
}

drogon::Task<Order> OrdersService::markReady(int64_t id)
{
    auto order = co_await store_.markReady(id);
    if (order.has_value())
        co_return *order;
    co_await get(id);  // throws order-not-found if there's no such order
    throw shared::conflict("order-not-pending", "That order is already ready.");
}
```

`get` is the menu's `get` with "Order" in place of "Dish".

The checks in `place` only give a clearer message. The dish could finish a millisecond later, so the `WHERE` in the `UPDATE` is what keeps you safe.

## Step 9: the routes, and who may call them
<!-- bite: 979425b7-27f2-4660-8e2b-a364edf409a3 -->

`OrdersController` follows the menu's controller: parse, call the service, answer.

```cpp
ADD_METHOD_TO(OrdersController::placeOrder, "/orders", drogon::Post);
ADD_METHOD_TO(OrdersController::getOrder, "/orders/{orderId}", drogon::Get);
ADD_METHOD_TO(OrdersController::changeStatus, "/orders/{orderId}/status", drogon::Patch);
```

- `placeOrder` wants a whole `dishId` of at least $1$ and a `quantity` from $1$ to $20$, or it's a 400. It answers 201 with a `Location`.
- `changeStatus` accepts only `{"status":"ready"}`.
- `orderJson` in `Responses.h` writes the five fields.

Customers place their own orders, so `POST /orders` stays open. Marking one ready is kitchen work, so widen the test in `StaffGuardFilter`:

```cpp
const bool kitchenOnly = path == "/menu" || path.starts_with("/menu/") ||
                         path.starts_with("/orders/");
```

The API goes from $8$ operations to $8 + 3 = 11$.

## Step 10: wire it in and race it
<!-- bite: ea443765-ae39-4936-8b79-8a14b2c3a077 -->

`AppServices` gains two members, after the menu's, and one longer constructor line:

```cpp
PostgresOrdersStore ordersStore;
OrdersService orders;

AppServices() : service(store), orders(ordersStore, service) {}
```

Add the three new `.cpp` files to `CMakeLists.txt`, build and run. Then leave one plate of jollof and send two orders together. The `&` runs the first in the background:

```bash
docker exec -i mama-put-db psql -U postgres -d mama_put -c \
  "UPDATE dishes SET portions_left = 1 WHERE id = 1;"

order() { curl -s -X POST localhost:8080/orders \
  -H "Content-Type: application/json" -d '{"dishId":1,"quantity":1}'; echo; }
order & order; wait
```

Before you run it, guess what each one gets.

**Done when** one gets a 201 and the other a 422 with `not-enough-portions`. Set the plate back to $1$ and try it ten times. It's never two.

## Worked example: five plates, four orders
<!-- bite: 8de00276-da9c-4670-bafa-8c5b49171e22 -->

**What we know.** There are $5$ plates at ₦$1500$ each. Four orders arrive together, and Postgres takes them in this order: $2$, $2$, $2$, $1$.

**Unknown.** The money that comes in $= ?$

![Five plates and orders for 2, 2, 2 and 1: the third is refused with 1 left, and the fourth takes the last plate](../../../images/drogon3-five-plates.svg)

$$
\begin{aligned}
\text{plates sold} &= 2 + 2 + 1 = 5 \\
\text{money} &= 5 \times 1500 = \mathbf{7500}
\end{aligned}
$$

**In words.** Three orders succeed. The refused one used up no plate, so the smaller order behind it could still win.

## Common mistakes
<!-- bite: 03f3c2e0-1834-462a-b525-d5210d001d07 -->

1. **Throwing after a change without `tx->rollback()`.** Drogon commits when `tx` goes away, so the half-finished work is kept.
2. **Using `shared::db()` inside a transaction.** That statement runs on another connection and commits on its own.
3. **Keeping a copy of `tx`.** The commit waits for the last owner, and the row stays locked until then.
4. **Doing slow work while holding `tx`.** Calling a payment service in the middle keeps the row locked, and everybody ordering that dish waits.
5. **Treating "no row" as a crash.** It's a normal answer: somebody else was faster. It should be a 422, not a 500.
6. **Reading the price before the update.** It may have changed. Use the one from `RETURNING`.

## Check your understanding
<!-- bite: 1dbea808-5f5e-4d3c-9673-4e7dd49a949f -->

Try each one before you open the answer.

1. <!-- q: mcq id="7a05c3e9" -->
   In a Drogon transaction, a bank app takes money from one account. Then its own code finds a problem and throws, without calling `rollback()`. What happens to the money that was taken?

   - [ ] It's put back, because the exception destroys the transaction
   - [x] It stays taken, because destroying the transaction commits it
   - [ ] It stays locked until the app restarts
   - [ ] Postgres asks the app what to do

   <details><summary>Answer</summary>

   Drogon's destructor sends `COMMIT` unless the transaction was rolled back. Call `tx->rollback()` before throwing.

   </details>

2. <!-- q: exact id="d1f84b27" answer="3" -->
   A concert has $8$ tickets left. Four orders go through a guarded `UPDATE` in this order: $3$, $4$, $2$, $1$. How many orders succeed?

   <details><summary>Answer</summary>

   $8 - 3 = 5$, then $5 - 4 = 1$. Then $1 \ge 2$ is false, and $1 \ge 1$ is true. So $\mathbf{3}$ succeed.

   </details>

3. <!-- q: mcq id="39c6e0b4" -->
   In a Drogon transaction, an `UPDATE` works and then the `INSERT` fails because it breaks a `CHECK`. What is kept?

   - [ ] Only the `UPDATE`
   - [ ] Only the `INSERT`
   - [x] Neither
   - [ ] Both

   <details><summary>Answer</summary>

   A failed statement makes Drogon roll back the whole transaction, so the `UPDATE` is undone too.

   </details>

4. <!-- q: gap id="a82d517f" answers="RETURNING" -->
   To get columns back from an `UPDATE` without a second query, end it with `___ price`.

   <details><summary>Answer</summary>

   `RETURNING`. The values come from the same statement that made the change.

   </details>

5. <!-- q: open id="4eb9076c" -->
   A hotel app runs in three copies. Why can't a C++ mutex stop two guests from booking the last room?

   <details><summary>Answer</summary>

   A mutex lives in the memory of one process, so each copy has its own and none of them sees the others. The copies share only the database. The check must be there: a guarded `UPDATE`, where Postgres locks the row and checks the condition again for whoever waited.

   </details>

## Check your understanding: worked problems
<!-- bite: e4561978-8330-48e7-8ca0-1615a5225776 -->

1. <!-- q: exact id="c07fa31d" answer="3" -->
   A shop has $10$ loaves. Orders for $4$, $7$ and $3$ go through a guarded `UPDATE`, in that order. How many loaves are left?

   <details><summary>Answer</summary>

   $10 - 4 = 6$. Then $6 \ge 7$ is false, so nothing changes. Then $6 - 3 = \mathbf{3}$.

   </details>

2. <!-- q: exact id="6b1e94d8" answer="5" -->
   One seat is left on a bus. Five passengers' requests all read "1 left" before any of them writes, and the code then checks that number in C++. How many tickets are sold?

   <details><summary>Answer</summary>

   All five compare against the same old number, $1 \ge 1$, so all $\mathbf{5}$ pass. That's five tickets for one seat.

   </details>

3. <!-- q: exact id="f52a68c0" answer="5400" -->
   A guarded `UPDATE` takes $3$ plates and returns a price of ₦$1800$. Just after it commits, the kitchen changes the price to ₦$2000$. What total does the order hold, in naira?

   <details><summary>Answer</summary>

   The price came back with the plates, so $3 \times 1800 = \mathbf{5400}$. The later change doesn't touch this order.

   </details>

## Practice
<!-- bite: 6eb20ac3-66db-4b4d-98f7-5e0bdede5a46 -->

1. **Let the kitchen set portions.** Add `portionsLeft` to `Dish`, `kColumns`, `dishFrom`, `dishJson`, `DishChanges`, its parser and the `COALESCE` update. Then `PATCH /menu/1` with `{"portionsLeft":20}` replaces the `psql` command.
2. **See the wrong commit.** On a scratch database, throw right after the `UPDATE` without calling `rollback()`, and look at `portions_left`. Then add the `rollback()` and look again.
3. **Delete a dish that has orders.** The foreign key refuses, and today that's a 500. Catch `drogon::orm::SqlError` in the store's `remove`, check that `sqlState()` is `23503`, and throw `shared::conflict("dish-has-orders", ...)`.
4. **Race it properly.** Set $5$ portions and send $20$ orders for $1$ plate at once. Count the 201s.

**Done when** portions change through the API, the plate comes back only with `rollback()`, deleting an ordered dish gives a 409, and exactly $5$ of the $20$ orders succeed.

## Your project so far
<!-- bite: 98eeff05-88d1-4217-8a37-5936571303c7 -->

```text
mama-put-api/
├── CMakeLists.txt                    ← three new .cpp files
├── db/migrations/
│   ├── 001_create_dishes.sql, 002_create_orders.sql
│   └── 003_add_portions_left.sql     ← NEW
├── src/
│   ├── filters/RequestFilters.h      ← the guard covers /orders/...
│   ├── shared/
│   │   ├── AppServices.h             ← holds the orders store and service
│   │   ├── Commit.h                  ← NEW: wait for COMMIT
│   │   └── Responses.h               ← gains orderJson
│   ├── menu/                         ← unchanged
│   └── orders/                       ← NEW
│       ├── Order.h, OrdersStore.h    ← the shapes and the interface
│       ├── PostgresOrdersStore.h, .cpp
│       ├── OrdersService.h, .cpp
│       └── OrdersController.h, .cpp  ← parses the body, calls the service
└── tests/MenuServiceTest.cpp
```

The orders store writes to `dishes`, which belongs to the menu. That's a choice: the plate and the order must share one transaction.

## Before moving on
<!-- bite: c88cc4d5-a7ef-4dd3-b3ea-e70bf15314f6 -->

Mama Put can now take real orders, and the last plate goes to exactly one customer. You wrote every line of SQL to get here, and you copied each column by hand. There are tools that offer to do that for you. Should you let them?

**Next:** [[backend/frameworks/drogon/02-the-core-backend/016-do-you-need-an-orm|016 — Do You Need an ORM?]].

## Related
<!-- bite: bfd7e076-4223-496c-ad7e-5a5bb703be80 -->

- [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|The last plate in Go]] — a helper that rolls back on any error
- [[backend/frameworks/aspnet-core/02-the-core-backend/014-data-with-postgres-3|The last plate in ASP.NET Core]] — the same `UPDATE`, with `BEGIN` and `COMMIT` written out
- [[backend/frameworks/drogon/02-the-core-backend/018-transactions-and-isolation-1|018 — Transactions and Isolation 1]] — what one guarded statement can't protect

## About this lesson
<!-- bite: d61cf107-3059-4de8-9060-ca18dd2acb42 -->

- **Not run yet:** written on 2026-12-22 from the Drogon 1.9.14 source (`TransactionImpl.cc`, `DbClient.h`, `coroutine.h`), where the destructor sends `commit` unless the transaction was rolled back, and a failed statement calls `rollback()`. Still to check: the code compiles, `CommitAwaiter` resumes with `true`, a throw without `rollback()` really keeps the change, and two orders for one plate give one 201 and one 422. The numbers are asserted in `scripts/diagrams/drogon_batch3.py`.
- **Level:** Intermediate. Part of [[backend/frameworks/drogon/index|Drogon]]. Covers the race for the last plate, migration 003, a guarded `UPDATE`, a transaction and how it ends, and the orders feature.
