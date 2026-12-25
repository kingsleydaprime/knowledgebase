---
id: bdea3d22-460f-408d-a049-eeb6395a6f38
---

# Transactions and Isolation 1: Lost Updates and Consistent Reads

**Isolation is how much one transaction can see of the others that are running at the same time.**

## Before you start
<!-- bite: 16f73c24-eaec-473d-bbab-6b0b46f225dd -->

You should have the orders feature, the guarded `UPDATE` and the way a Drogon transaction ends from [[backend/frameworks/drogon/02-the-core-backend/015-data-with-postgres-3|015 — Data with PostgreSQL 3]].

After this lesson you will be able to:

1. Spot a lost update, and fix it by sending the change instead of the total.
2. Lock a row with `SELECT ... FOR UPDATE` when your code must read before it decides.
3. Read several numbers that agree with each other, using Repeatable Read.
4. Protect one route with a filter named on that route.

## What isolation is
<!-- bite: 9e51ca2b-97f0-4b19-8efb-cff427035cfa -->

The last plate now goes to exactly one customer. That was one race, on one row, and one careful `UPDATE` fixed it.

But Mama has more jobs that read and then write. Two staff refill the same pot. A customer changes an order while the kitchen is finishing it. A screen reads three numbers while orders keep coming in.

In all of these, another transaction can commit between your first statement and your second. How much of that you see is your **isolation level**, and Postgres lets you choose it for each transaction.

We'll fix two races at the normal level, then use a higher one to get numbers that agree. The next lesson meets a rule that needs the highest.

## Think of it like this
<!-- bite: 17ffdd0f-3b36-42ba-9f1a-3c512ffcdbc0 -->

Mama writes on a small board how many plates are left. It says $3$. Tunde cooks $10$ more, sees "3", and goes to wash his hands. Kemi cooks $5$ more, sees "3", and writes $8$. Tunde comes back and writes $13$.

The pot holds $18$ plates. The board says $13$. Kemi's five plates have disappeared, and nobody ate them.

They should have written the **change**: "add 10", "add 5". Then it doesn't matter who writes last.

**Where the picture stops working:** Kemi could see Tunde standing near the board. A transaction can't see another one's unfinished work at all.

## Terms used in this lesson
<!-- bite: 9c456c63-e523-4ca2-8a12-f1bd1dbf1d74 -->

1. **Isolation level**: This is the setting that says what a transaction sees of other people's committed changes.
2. **Read Committed**: This is the normal level in Postgres. Each statement sees everything committed before that statement began.
3. **Snapshot**: This is a picture of the whole database at one moment.
4. **Repeatable Read**: This is the level where every statement in the transaction reads from one snapshot.
5. **Lost update**: This is when two people read the same value, both work out a new one, and the second write wipes out the first.
6. **`FOR UPDATE`**: This is an ending for `SELECT` that locks the rows it reads until the transaction ends.

## Step 1: let the kitchen see the count
<!-- bite: 45d8acac-c983-44e7-9d15-a8d8d314b37c -->

So far only `psql` can see `portions_left`. Staff can't refill a pot they can't see, so from this lesson the API shows it:

1. `Dish` gains `int portionsLeft = 0;` as its last field.
2. `kColumns` gains `portions_left`, and `dishFrom` reads it with `as<int>()`.
3. `dishJson` writes `json["portionsLeft"] = dish.portionsLeft;`.

The API shows it, but `PATCH /menu/{dishId}` doesn't accept it. If a client sends a total, we're back at Mama's board: two tablets read $3$, one sends $13$, the other sends $8$, and one refill is lost. No setting on the server can fix that, because the sum was done outside it.

**If you did 015's first practice**, take `portionsLeft` out of `DishChanges`, its parser and the `COALESCE` update. A better route is coming.

## Step 1: send the change
<!-- bite: 0bc64f7e-f35b-4b63-885e-247dacc42bbf -->

The new route sends "add this many", and Postgres does the sum:

```cpp
// src/menu/PostgresMenuStore.cpp
drogon::Task<std::optional<Dish>> PostgresMenuStore::restock(int64_t id, int add)
{
    try
    {
        const auto rows = co_await shared::db()->execSqlCoro(
            "UPDATE dishes SET portions_left = portions_left + $2 "
            "WHERE id = $1 RETURNING " + kColumns, id, add);
        if (rows.empty())
            co_return std::nullopt;
        co_return dishFrom(rows[0]);
    }
    catch (const drogon::orm::CheckViolation &)
    {
        throw shared::ruleBroken("not-enough-portions", "That would leave fewer than 0 portions.");
    }
}
```

The row lock makes the second refill wait its turn. A negative `add` corrects a miscount, and if it takes the pot below $0$, migration 003's `CHECK` refuses.

## Step 1: a filter for the kitchen's routes
<!-- bite: 72780269-fef0-4411-95df-afb36f61e41b -->

A Drogon route can name its own filter. Add this one to `RequestFilters.h`:

```cpp
class KitchenOnly : public drogon::HttpFilter<KitchenOnly>
{
public:
    void doFilter(const drogon::HttpRequestPtr &req, drogon::FilterCallback &&fcb,
                  drogon::FilterChainCallback &&fccb) override
    {
        if (req->getHeader("X-Staff-Key") == "demo-staff-key") return fccb();  // carry on
        fcb(shared::answerFor(shared::AppError(shared::ErrorKind::Unauthenticated,
                                  "staff-key-required", "Kitchen staff only."), requestIdOf(req)));
    }
};
```

```cpp
ADD_METHOD_TO(MenuController::restockDish, "/menu/{dishId}/restock", drogon::Post, "KitchenOnly");
```

Add it to `PATCH /orders/{orderId}/status` too, and take `/orders/` out of `StaffGuardFilter`: customers get a `PATCH` next.

## Step 1: the input
<!-- bite: 602b8a2d-19ab-479f-9d88-4338f716d23e -->

`restockDish` parses `{"add": 10}`, calls `menuService().restock(dishId, add)`, and answers 200 with the dish. The parser goes in `MenuSchemas.cpp`:

```cpp
shared::Parsed<int> parseRestock(const Json::Value &body)
{
    shared::Parsed<int> result;
    if (!body.isObject() || !body["add"].isInt())
        result.issues.push_back({"body", "add", "add must be a whole number"});
    else if (const int add = body["add"].asInt(); add == 0 || add < -200 || add > 200)
        result.issues.push_back({"body", "add", "add must be from -200 to 200, and not 0"});
    else
        result.value = add;
    return result;
}
```

The service turns an empty result into `shared::notFound("Dish", id)`, as `get` does.

**Done when** `POST /menu/1/restock` with `{"add":10}` returns a `portionsLeft` that is $10$ higher, and gives a 401 without the key.

## Step 2: when the code must read first
<!-- bite: c0d7c104-3394-46e7-bcb4-eedb567c5319 -->

A customer ordered $2$ plates and now wants $5$. We need the old quantity to know how many more to take, and the status, because a ready order can't change. We have to read, decide, then write.

So the gap is back. If the customer taps twice, both requests read $2$. `FOR UPDATE` closes it: the order is locked as it's read, so the second request waits, then reads $5$.

![Two requests change an order from 2 plates to 5: without a lock both take 3 more plates, 6 in all, and with FOR UPDATE the second one reads 5 and takes none](../../../images/drogon4-order-lock.svg)

The lock lasts until the transaction ends, so the read and the writes must share one `tx`.

## Step 2: read and lock
<!-- bite: 06a2290f-a2c7-4c54-a1a4-fd6bdb797d13 -->

```cpp
// src/orders/PostgresOrdersStore.cpp
drogon::Task<Order> PostgresOrdersStore::changeQuantity(int64_t id, int quantity)
{
    auto tx = co_await shared::db()->newTransactionCoro();
    const auto found = co_await tx->execSqlCoro(
        "SELECT " + kColumns + " FROM orders WHERE id = $1 FOR UPDATE", id);
    if (found.empty())
    {
        tx->rollback();
        throw shared::notFound("Order", id);
    }
    const Order order = orderFrom(found[0]);
    if (order.status != "pending")
    {
        tx->rollback();
        throw shared::conflict("order-not-pending", "That order is already ready.");
    }
```

The status is checked **after** the lock. If the kitchen marks the order ready at the same moment, one of the two waits, so the customer can never change food that's already on a plate.

## Step 2: take the difference
<!-- bite: 1d653d8c-1bef-4d94-87ad-0f22d87d9e89 -->

```cpp
    const int extra = quantity - order.quantity;  // 2 to 5 is 3; 5 to 2 is -3
    const auto taken = co_await tx->execSqlCoro(
        "UPDATE dishes SET portions_left = portions_left - $1 WHERE id = $2 "
        "AND portions_left >= $1 AND (available OR $1 <= 0) RETURNING price_naira",
        extra, order.dishId);
    if (taken.empty())
    {
        tx->rollback();
        throw shared::ruleBroken("not-enough-portions", "There isn't enough of that dish left.");
    }
    const auto rows = co_await tx->execSqlCoro(
        "UPDATE orders SET quantity = $2, total_naira = $3 WHERE id = $1 RETURNING " + kColumns,
        id, quantity, taken[0]["price_naira"].as<int>() * quantity);
    if (!co_await shared::CommitAwaiter{std::move(tx)})
        throw std::runtime_error("the change was not committed");
    co_return orderFrom(rows[0]);
}
```

A negative `extra` gives plates back, even when the dish is finished. The route is `PATCH /orders/{orderId}`, with a `quantity` from $1$ to $20$.

## Step 3: three numbers that agree
<!-- bite: ec801ad3-0ea5-467c-9f04-b3d63e104345 -->

At the start of each shift the kitchen wants one screen: how many orders are waiting, how many plates that is, today's money, and what's left in each pot. That's three queries.

At Read Committed, each query sees the database as it is when that query starts. If an order arrives after the first one, the screen can say "12 orders waiting" beside money that already includes the 13th. Each number was true at some moment. Together they never were.

At **Repeatable Read**, all three read from the snapshot taken by the first query. New orders still arrive, and they show up on the next refresh.

Drogon has no function for the isolation level. `newTransactionCoro` takes a `TransactionType`, but that's only for SQLite. For Postgres you say it in SQL, as the first statement after `BEGIN`:

```sql
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY
```

`READ ONLY` makes Postgres refuse any write, so a mistake here can't change data.

## Step 3: the summary
<!-- bite: 2c570483-9a31-479e-85a8-caf34bdfefb3 -->

```cpp
drogon::Task<Summary> PostgresOrdersStore::summary()
{
    auto tx = co_await shared::db()->newTransactionCoro();
    co_await tx->execSqlCoro("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY");
    const auto waiting = co_await tx->execSqlCoro(
        "SELECT count(*) AS orders, coalesce(sum(quantity), 0) AS plates "
        "FROM orders WHERE status = 'pending'");
    const auto today = co_await tx->execSqlCoro(
        "SELECT coalesce(sum(total_naira), 0) AS naira FROM orders "
        "WHERE created_at >= date_trunc('day', now(), 'Africa/Lagos')");
    const auto pots = co_await tx->execSqlCoro(
        "SELECT name, portions_left FROM dishes WHERE available ORDER BY name");
    Summary sum{waiting[0]["orders"].as<int64_t>(), waiting[0]["plates"].as<int64_t>(),
                today[0]["naira"].as<int64_t>(), {}};
    for (const auto &row : pots)
        sum.pots.push_back({row["name"].as<std::string>(), row["portions_left"].as<int>()});
    co_return sum;
}
```

Counts and sums are `bigint` in Postgres, so they're `int64_t` here.

## Step 3: the route
<!-- bite: 4b524a1e-f62b-4bac-9cc4-a066f0535a9c -->

`Summary` and `Pot` are plain structs in `Order.h`, and `summaryJson` in `Responses.h` writes them out. Nothing was written to the database, so there's no commit to wait for.

```cpp
ADD_METHOD_TO(OrdersController::summary, "/orders/summary", drogon::Get, "KitchenOnly");
```

Doesn't that clash with `/orders/{orderId}`? No. Drogon looks for an exact path before it tries a pattern, so "summary" is never read as an id.

That's three new routes, and $11 + 3 = 14$ operations.

**Done when** the screen shows the right number of waiting plates, and gives a 401 without the staff key.

## Worked example 1: the lost refill
<!-- bite: 7ecc67eb-d24f-4d5d-8d76-e08f1fd37a2a -->

**What we know.** Beans has $6$ plates left. Tunde cooks $12$ more and Kemi cooks $4$ more. Both tablets read $6$ first. Kemi's request is saved last.

**Unknown.** What the database says with totals, and with changes $= ?$

$$
\begin{aligned}
\text{totals} &= 6 + 4 = \mathbf{10} \\
\text{changes} &= 6 + 12 + 4 = \mathbf{22}
\end{aligned}
$$

![Beans starts at 6: sent as totals the last write leaves 10, and sent as changes the two refills add up to 22](../../../images/drogon4-lost-refill.svg)

**In words.** With totals, the last one to write wins, and Tunde's $12$ plates are gone from the books. With changes, the order doesn't matter.

## Worked example 2: an order that shrinks
<!-- bite: 23e1b22e-7cf7-4c0f-8844-18f5d3639f7c -->

**What we know.** An order holds $5$ plates of jollof, and the pot has $1$ left. Jollof costs ₦$1500$. The customer changes to $2$.

**Unknown.** The pot and the new total $= ?$

$$
\begin{aligned}
\text{extra} &= 2 - 5 = -3 \\
\text{pot} &= 1 - (-3) = 1 + 3 = \mathbf{4} \\
\text{total} &= 2 \times 1500 = \mathbf{3000}
\end{aligned}
$$

![An order shrinks from 5 plates to 2: extra is minus 3, the pot goes from 1 to 4, and the total is 3000 naira](../../../images/drogon4-shrink.svg)

**In words.** The check is $1 \ge -3$, which is always true when plates come back. So the same statement works in both directions.

## Worked example 3: a screen that disagrees
<!-- bite: 47a2ac55-197e-4ca3-83e0-39dde1c5680d -->

**What we know.** There are $12$ pending orders and today's money is ₦$40000$. After the first query, a new order for ₦$3000$ commits.

**Unknown.** What the screen shows at each level $= ?$

| Level | Orders waiting | Today's money |
|---|---|---|
| Read Committed | $12$ | $40000 + 3000 = 43000$ |
| Repeatable Read | $12$ | $40000$ |

![An order commits between two queries: Read Committed shows 12 orders with 43000 naira, and Repeatable Read shows 12 orders with 40000 naira](../../../images/drogon4-snapshot.svg)

**In words.** At Read Committed the money belongs to $13$ orders, but the count says $12$.

## Common mistakes
<!-- bite: 6f13d72f-3536-444a-855a-e1ace0e7f3f2 -->

1. **Accepting a total for something people add to.** Accept the change, and add it in SQL.
2. **Reading, deciding, then writing with no lock.** If the code must read first, end the `SELECT` with `FOR UPDATE`.
3. **Locking through `shared::db()`.** That statement is its own transaction, so the lock is gone before the next line. Use `tx`.
4. **Setting the isolation level late.** Postgres refuses once a query has run. It must come first.
5. **Expecting a higher level to fix the board.** If the client did the sum, the server receives a wrong number and saves it perfectly.
6. **Forgetting `tx->rollback()` before a throw.** Drogon commits, as in [[backend/frameworks/drogon/02-the-core-backend/015-data-with-postgres-3|015 — Data with PostgreSQL 3]].

## Check your understanding
<!-- bite: a82c2fa4-7557-4273-8d70-d9a051b1981a -->

Try each one before you open the answer.

1. <!-- q: mcq id="c3a81f06" -->
   Two librarians each receive new copies of the same book. Which request can they send at the same moment without losing any copies?

   - [ ] `{"copies": 14}`
   - [x] `{"add": 5}`, added in SQL
   - [ ] `{"copies": 14}` in a Repeatable Read transaction
   - [ ] Read the number first, then send it plus $5$

   <details><summary>Answer</summary>

   Only the change is still correct if someone else writes first. The others all send a number worked out from an old value.

   </details>

2. <!-- q: mcq id="7be20d94" -->
   A Drogon handler runs `SELECT ... FOR UPDATE` through `app().getDbClient()`, then changes the row in a second call. Why is the row not protected?

   - [ ] `FOR UPDATE` works only on empty tables
   - [x] Each call is its own transaction, so the lock ends with the first one
   - [ ] Drogon removes `FOR UPDATE` from the SQL
   - [ ] The lock stops reads but not writes

   <details><summary>Answer</summary>

   A row lock lasts until its transaction ends. Outside `newTransactionCoro`, that's the end of the single statement.

   </details>

3. <!-- q: mcq id="e06f5b1a" -->
   How do you choose Repeatable Read for a Postgres transaction in Drogon 1.9?

   - [ ] `newTransactionCoro(TransactionType::Exclusive)`
   - [ ] `tx->setIsolation(...)`
   - [x] Run `SET TRANSACTION ISOLATION LEVEL REPEATABLE READ` as its first statement
   - [ ] Set `isFast` to `true`

   <details><summary>Answer</summary>

   Drogon has no function for it. `TransactionType` only changes how SQLite begins, so for Postgres you send the SQL yourself.

   </details>

4. <!-- q: gap id="24d9c7f8" answers="snapshot" -->
   At Repeatable Read, every statement in the transaction reads from the same ___, taken when the first query runs.

   <details><summary>Answer</summary>

   Snapshot. Changes that others commit later are not in it.

   </details>

5. <!-- q: open id="91fb3ce5" -->
   A hotel lets guests change the number of nights in a booking. The code reads the booking with `FOR UPDATE`, then checks that its status is still "open". Why must the check come after the lock?

   <details><summary>Answer</summary>

   Before the lock, the status can change right after you read it: the desk could close the booking while you're deciding. With the lock held, nobody else can change the row until you finish, so the status you checked is still true when you write.

   </details>

## Check your understanding: worked problems
<!-- bite: d23f4b67-5afd-4bd3-a420-e5eb560f70f0 -->

1. <!-- q: exact id="5a7d10be" answer="31" -->
   A shelf has $20$ tins. Three workers send `{"add": 8}`, `{"add": -3}` and `{"add": 6}`, and the SQL adds each change. How many tins does the database show at the end?

   <details><summary>Answer</summary>

   $20 + 8 = 28$, then $28 - 3 = 25$, then $25 + 6 = \mathbf{31}$. Any order gives the same answer.

   </details>

2. <!-- q: exact id="d84c26f3" answer="15" -->
   A shelf has $9$ tins. Two workers read $9$. One saves the total $9 + 11$, and then the other saves the total $9 + 6$. What number is left in the database?

   <details><summary>Answer</summary>

   The last write wins: $9 + 6 = \mathbf{15}$. The $11$ tins are on the shelf but not in the books.

   </details>

3. <!-- q: exact id="6f13ea78" answer="11" -->
   A pot has $7$ plates left. An order for $6$ is changed to $2$ through a statement that does `portions_left - (new - old)`. How many plates are left?

   <details><summary>Answer</summary>

   $2 - 6 = -4$, and $7 - (-4) = 7 + 4 = \mathbf{11}$.

   </details>

4. <!-- q: exact id="b92e40cd" answer="8" -->
   An order for $4$ plates is changed to $8$, and the customer's phone sends the request twice at the same moment. The code reads the old quantity with no lock. How many extra plates are taken from the pot?

   <details><summary>Answer</summary>

   Both requests read $4$, so both take $8 - 4 = 4$. That's $4 + 4 = \mathbf{8}$, when only $4$ were needed.

   </details>

## Practice
<!-- bite: 709c65b7-1795-4896-b7c6-4148c7dc5cff -->

1. **Watch a lock.** In one `psql` window run `BEGIN;` and `SELECT * FROM orders WHERE id = 1 FOR UPDATE;`. Send a `PATCH` for order 1, and see it wait. Type `COMMIT;` and watch it finish.
2. **Change the level.** In two `psql` windows, repeat worked example 3 at both levels.
3. **Refill at the same time.** Send ten restocks of $1$ at once with `&` and `wait`. Predict `portionsLeft` first.

**Done when** the `PATCH` waits for your `COMMIT`, only Read Committed shows the new order's money, and the ten refills add exactly $10$.

## Your project so far
<!-- bite: 6e3a34b4-106f-454e-9d6b-94849ea81b89 -->

```text
mama-put-api/src/
├── filters/RequestFilters.h     ← NEW KitchenOnly; the old guard is back to /menu only
├── shared/Responses.h           ← portionsLeft in dishJson; gains summaryJson
├── menu/
│   ├── Dish.h                   ← portionsLeft
│   ├── MenuStore.h              ← restock in the interface
│   ├── PostgresMenuStore.*      ← restock adds in SQL
│   ├── MenuSchemas.*            ← parseRestock
│   └── MenuService.*, MenuController.*   ← POST /menu/{dishId}/restock
└── orders/
    ├── Order.h                  ← Summary and Pot
    ├── OrdersStore.h            ← changeQuantity and summary in the interface
    ├── PostgresOrdersStore.*    ← FOR UPDATE; one snapshot
    └── OrdersService.*, OrdersController.*   ← PATCH /orders/{orderId}, GET /orders/summary
```

Only the changed files are shown. There's no new migration.

## Before moving on
<!-- bite: a63d0eae-6bea-43aa-bfb8-c4fadecf76f5 -->

Every fix here had one row to hold on to: the dish, or the order. But Mama has a new rule: never more than $30$ plates waiting at once. No single row holds that number. So what do you lock?

**Next:** [[backend/frameworks/drogon/02-the-core-backend/019-transactions-and-isolation-2|019 — Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]].

## Related
<!-- bite: 01bf84c4-05d7-4e76-8419-e527431650cd -->

- [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|The same step in Go]] — pgx, where the isolation level is an option
- [[backend/frameworks/aspnet-core/02-the-core-backend/017-transactions-and-isolation-1|The same step in ASP.NET Core]] — the level is an argument to `BeginTransactionAsync`
- [[backend/frameworks/drogon/02-the-core-backend/015-data-with-postgres-3|015 — Data with PostgreSQL 3]] — the guarded `UPDATE` this lesson builds on

## About this lesson
<!-- bite: 2f422f91-20ab-4159-907d-6b2145406ff2 -->

- **Not run yet:** written on 2026-12-22 from the Drogon 1.9.14 source (`TransactionImpl.cc`, where `TransactionType` only changes SQLite's `begin`; `PgConnection.h`, which throws `CheckViolation` for error 23514; `HttpFilter.h`). Still to check: the code compiles, the second edit waits and reads the new quantity, `SET TRANSACTION` is accepted as the first statement, and a filter named in `ADD_METHOD_TO` runs. The numbers are asserted in `scripts/diagrams/drogon_batch4.py`.
- **Depends on [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]]–[[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]]:** the request ID and the old menu guard are registered there with `addFilter`, which Drogon 1.9.14 doesn't have. `KitchenOnly` uses the form that exists, so it doesn't need that call.
- **Level:** Intermediate. Part of [[backend/frameworks/drogon/index|Drogon]]. Covers restocks sent as changes, `SELECT ... FOR UPDATE` before deciding, and a summary from one snapshot.
