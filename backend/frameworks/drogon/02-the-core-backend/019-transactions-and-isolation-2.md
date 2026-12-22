---
id: 580cab21-49a5-4702-9cbf-99e58e3b4804
---

# Transactions and Isolation 2: Write Skew, Serializable and Deadlocks

**Write skew is when two transactions each check the same rule, both pass, and then write different rows that break the rule together.**

## Before you start
<!-- bite: 0a447caa-3638-4bfb-8e84-fb7371e76606 -->

You should have the restock route, `changeQuantity` and the `SET TRANSACTION` line from [[backend/frameworks/drogon/02-the-core-backend/018-transactions-and-isolation-1|018 — Transactions and Isolation 1]].

After this lesson you will be able to:

1. Recognise write skew, and say why a row lock can't stop it.
2. Run a transaction at Serializable, and run it again when Postgres refuses it.
3. Explain a deadlock, and avoid one by locking rows in a fixed order.

## What write skew is
<!-- bite: 9f5b6167-1a86-4770-922f-495061294eba -->

Mama's kitchen can hold $30$ waiting plates. More than that and the food goes cold. So before taking an order, the app must add up the pending plates and ask, "is there room?"

There's no row that holds the answer. It comes from adding up many orders, and the order that would break the rule **doesn't exist yet**. In the last lesson we locked the row we cared about. What do you lock when it isn't there?

You ask Postgres for its strictest level, **Serializable**, and you agree to try again when it says no. After that we'll meet the other way two transactions trip each other: a deadlock.

## Think of it like this
<!-- bite: c13176f5-d4da-4752-8c18-6837004e6ef9 -->

The counter holds $30$ plates. Two waiters look at the same time and count $28$. Each one thinks, "two more will fit", and each puts down two. Now there are $32$, and something falls.

Neither waiter touched the other's plates. Neither counted wrongly. The rule broke because both counted **before** either one put anything down.

**Where the picture stops working:** a waiter would see the other's plates landing. A transaction can't see another's rows until they're committed, and by then it has already decided.

## Terms used in this lesson
<!-- bite: 549dd365-e80b-48e1-ad39-84ab0950498e -->

1. **Serializable**: This is the isolation level where the result must be the same as if the transactions had run one after the other.
2. **Serialization failure**: This is Postgres refusing a transaction to keep that promise. Its code is `40001`. Nothing was saved, so you can run it again.
3. **Retry**: This is running the whole transaction again from the start.
4. **Deadlock**: This is two transactions each waiting for a row the other one holds. Postgres ends one of them with code `40P01`.

## Step 1: the kitchen's limit
<!-- bite: acc0962a-cd5e-4055-8445-e322d4f67a71 -->

The check goes at the top of `placeTakingPortions`, before the plate is taken:

```cpp
constexpr int64_t kKitchenLimit = 30;  // at the top of PostgresOrdersStore.cpp

const auto load = co_await tx->execSqlCoro(
    "SELECT coalesce(sum(quantity), 0) AS plates FROM orders WHERE status = 'pending'");
if (load[0]["plates"].as<int64_t>() + quantity > kKitchenLimit)
    throw shared::ruleBroken("kitchen-full",
                             "The kitchen is full right now. Try again in a few minutes.");
```

Test it alone and it's perfect. With $28$ waiting, an order for $2$ passes and an order for $3$ gets a 422.

Now let Ada order $2$ jollof and Bayo order $2$ beans at the same moment. Both transactions add up $28$, because neither can see the other's order. They take plates from **different** dishes and insert **different** orders. No row is shared, so nobody waits, and $32$ plates are in the queue.

## Seeing write skew
<!-- bite: 8ea6b66f-18f3-44bd-9811-65899e5c4a1e -->

![Both orders count 28 plates: at Read Committed both commit and 32 are waiting, and at Serializable the second is refused, runs again, counts 30 and is told the kitchen is full](../../../images/drogon4-write-skew.svg)

Repeatable Read doesn't help. Both snapshots say $28$. `FOR UPDATE` doesn't help either: it locks the orders that exist, and the danger is one that doesn't.

## Step 2: what Serializable does
<!-- bite: c54ddf3c-b789-4536-b1bb-3e3c39344c58 -->

At Serializable, Postgres remembers what each transaction read and wrote. Bayo's read the sum, and Ada's added an order that changes it. Both can't be right, so Postgres refuses one with `40001`. That means "nothing was saved, run it again". On the second try Bayo counts $30$, and gets an honest `kitchen-full`.

So Serializable always comes with a retry. Drogon doesn't have one, so we'll write it. First, which errors are worth another try? This goes in a new file, `src/shared/Transactions.h`:

```cpp
using TxPtr = std::shared_ptr<drogon::orm::Transaction>;

inline bool worthRetrying(const drogon::orm::SqlError &err)
{
    return err.sqlState() == "40001" || err.sqlState() == "40P01";
}
```

Drogon has a class called `SerializationFailure`, but its Postgres code never throws it. It throws a plain `SqlError`, so check `sqlState()`.

## Step 2: how long to wait
<!-- bite: 9bffc5e5-7aa7-4917-8d87-e6df4c222440 -->

If two refused transactions try again at the same instant, they can collide again. So each waits for a random time, and waits longer after the second refusal:

```cpp
inline double pauseSeconds(int attempt)
{
    static thread_local std::mt19937 rng{std::random_device{}()};
    const double middle = 0.02 * (1 << attempt);  // 0.04, then 0.08
    return std::uniform_real_distribution<>(middle * 0.5, middle * 1.5)(rng);
}
```

`1 << attempt` doubles each time: $2$, then $4$. So the first pause is around $40$ ms and the second is around $80$ ms.

The pause itself will be `co_await drogon::sleepCoro(loop, seconds)`. The coroutine sleeps, and the thread goes on serving other customers. It has to sit outside the `catch`, because C++ doesn't allow `co_await` inside one.

## Step 2: the helper
<!-- bite: d092b113-0d8a-4a61-9033-495b89c0fab9 -->

```cpp
template <typename T>
drogon::Task<T> inSerializableTx(std::function<drogon::Task<T>(TxPtr)> work)
{
    for (int attempt = 1;; ++attempt)
    {
        auto tx = co_await db()->newTransactionCoro();
        try {
            co_await tx->execSqlCoro("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE");
            T result = co_await work(tx);
            co_await tx->execSqlCoro("COMMIT");
            co_return result;
        }
        catch (const drogon::orm::SqlError &err) {  // Drogon has rolled back already
            if (!worthRetrying(err)) throw;
            if (attempt == 3) throw conflict("busy-try-again", "Please try again.");
        }
        catch (...) { tx->rollback(); throw; }      // our own error, such as kitchen-full
        tx.reset();  // give the connection back before sleeping
        co_await drogon::sleepCoro(trantor::EventLoop::getEventLoopOfCurrentThread(),
                                   pauseSeconds(attempt));
    }
}
```

## Step 2: why it sends COMMIT itself
<!-- bite: b28eae37-cfd1-4675-b984-bb09a21da4af -->

In [[backend/frameworks/drogon/02-the-core-backend/015-data-with-postgres-3|015 — Data with PostgreSQL 3]] we let the destructor commit, and `CommitAwaiter` told us `true` or `false`. That isn't enough here.

Postgres can refuse a Serializable transaction at any statement, **including the commit**. `CommitAwaiter` would only say `false`. It can't tell you whether that was a `40001`, which you should retry, or a dead connection, which you shouldn't.

So the helper sends `COMMIT` as an ordinary statement. If Postgres refuses, you get a `SqlError` with its code.

When `tx` goes away, Drogon doesn't know we've committed, and sends its own `commit`. Postgres answers with a warning that no transaction is open, and nothing changes. You'll see that warning in the database log.

## Step 2: use it for orders
<!-- bite: fbdb2d68-ee84-4109-8010-d9797b5af177 -->

```cpp
drogon::Task<Order> PostgresOrdersStore::placeTakingPortions(int64_t dishId, int quantity)
{
    co_return co_await shared::inSerializableTx<Order>(
        [=](shared::TxPtr tx) -> drogon::Task<Order> {
            // 1. add up the pending plates, and throw kitchen-full (step 1)
            // 2. the guarded UPDATE, and throw not-enough-portions if no row came back
            // 3. INSERT the order
            co_return orderFrom(rows[0]);
        });
}
```

Parts 2 and 3 are the lines you already have, with two things removed. The `tx->rollback()` calls go, because the helper does that. `CommitAwaiter` goes too.

`changeQuantity` can also add plates, so it needs the same change: the limit check with `extra` in place of `quantity`, inside the helper. `markReady` only makes the number smaller, so it can stay as it is.

## Step 2: the rules of a retry
<!-- bite: d37b4763-5ee1-442a-80b7-6524e522d6e3 -->

1. **Run everything again.** The decision came from the sum, so the sum must be read again. That's why the helper takes the whole function.
2. **Touch nothing outside the database.** If `work` sends an SMS and is then refused, the customer gets two. Send it after the commit.
3. **Stop after a few tries.** Three refusals means it's really busy, and a 409 is a fair answer.
4. **Everyone who can break the rule must join.** Postgres compares Serializable transactions only with each other. One route left at Read Committed can still put plate $31$ on the counter.

## Step 3: two transactions waiting for each other
<!-- bite: dae9aa39-2833-42ac-952c-9cf2909908d8 -->

The kitchen now refills several dishes in one transaction, with `POST /menu/restock`. Tunde sends jollof, then beans. Kemi sends beans, then jollof. Each holds the row the other needs next, so neither can finish. After a second, Postgres notices the circle and ends one of them with `40P01`.

![In opposite orders each transaction holds the row the other needs, and in id order the second waits at the first row and both finish](../../../images/drogon4-deadlock.svg)

You could retry, but it's better never to get stuck. If everyone takes rows in the **same order**, there can't be a circle.

## Step 3: lock in id order
<!-- bite: 151474ce-0328-4f12-a0c3-fb48d51d2eb3 -->

```cpp
drogon::Task<std::vector<Dish>> PostgresMenuStore::restockMany(std::vector<Refill> items)
{
    std::sort(items.begin(), items.end(),
              [](const Refill &a, const Refill &b) { return a.dishId < b.dishId; });
    auto tx = co_await shared::db()->newTransactionCoro();
    std::vector<Dish> dishes;
    for (const auto &item : items)
    {
        const auto rows = co_await tx->execSqlCoro(
            "UPDATE dishes SET portions_left = portions_left + $2 "
            "WHERE id = $1 RETURNING " + kColumns, item.dishId, item.add);
        if (rows.empty()) { tx->rollback(); throw shared::notFound("Dish", item.dishId); }
        dishes.push_back(dishFrom(rows[0]));
    }
    if (!co_await shared::CommitAwaiter{std::move(tx)})
        throw std::runtime_error("the refills were not committed");
    co_return dishes;
}
```

`Refill` is a `dishId` and an `add`. The body is `{"items":[{"dishId":2,"add":5}]}`, with $1$ to $50$ items, and each `add` follows `parseRestock`'s rule. The route has `"KitchenOnly"`, and takes the API to $14 + 1 = 15$ operations.

## Worked example 1: two orders and one limit
<!-- bite: cbe5f689-f632-446d-9e81-b262a1d4e6dc -->

**What we know.** $26$ plates are waiting and the limit is $30$. Orders for $3$ and $4$ arrive together, for different dishes.

**Unknown.** Plates waiting at each level $= ?$

$$
\begin{aligned}
\text{Read Committed} &= 26 + 3 + 4 = \mathbf{33} \\
\text{Serializable} &= 26 + 3 = \mathbf{29}
\end{aligned}
$$

![Starting at 26 with a limit of 30: Read Committed accepts both orders and ends at 33, and Serializable ends at 29](../../../images/drogon4-limit.svg)

**In words.** Each order fits alone, but not both. If the $3$ commits first, the retry finds $29 + 4 > 30$.

## Worked example 2: the longest wait
<!-- bite: a3ef9d96-809e-4199-91dd-37b663ac1ff0 -->

**What we know.** Each try takes $10$ ms. The pauses are $20$ to $60$ ms, then $40$ to $120$ ms. There are at most $3$ tries.

**Unknown.** The longest time before the customer gets a 409 $= ?$

$$
\begin{aligned}
\text{tries} &= 3 \times 10 = 30 \\
\text{pauses} &= 60 + 120 = 180 \\
\text{longest} &= 30 + 180 = \mathbf{210}\ \text{ms}
\end{aligned}
$$

![Three tries of 10 ms with pauses of up to 60 and 120 ms between them add up to at most 210 ms](../../../images/drogon4-retry-time.svg)

**In words.** There are three tries but only two pauses, because after the third refusal we stop. A fifth of a second is short enough that nobody notices.

## Worked example 3: which batches can get stuck?
<!-- bite: 746d9e5d-53d2-45b0-9ee7-fc52f2f38962 -->

**What we know.** Nobody sorts. A updates dishes $4, 2, 7$. B updates $2, 9$. C updates $7, 4$. **Unknown.** Which pairs can deadlock $= ?$

| Pair | Dishes they share | Order | Deadlock? |
|---|---|---|---|
| A and B | $2$ | only one | No |
| A and C | $4$ and $7$ | A: $4$ then $7$. C: $7$ then $4$ | **Yes** |
| B and C | none | | No |

![A and C share dishes 4 and 7 in opposite orders, so they can deadlock, and after sorting both take 4 first](../../../images/drogon4-batches.svg)

**In words.** A circle needs **two** shared rows, in opposite orders. Sorted, A and C both take $4$ first.

## Common mistakes
<!-- bite: 5a6e1927-9b58-495e-9228-aa39538433dd -->

1. **Using Serializable with no retry.** Refusals are normal, and your customers would see them as 500s.
2. **Retrying every error.** `kitchen-full` will be the same next time. Only `40001` and `40P01` deserve another try.
3. **Catching `SerializationFailure`.** It compiles, and it never catches anything from Postgres.
4. **Sleeping while holding `tx`.** Ten sleeping customers would hold all ten connections. Let go first.
5. **Sorting in some places and not others.** One unsorted path is enough for a circle.
6. **Making everything Serializable.** The one-row fixes in the last two lessons are cheaper. Use this for rules that no single row can hold.

## Check your understanding
<!-- bite: d88ec6f2-64d4-49b0-b1c1-7ad9a64a794c -->

Try each one before you open the answer.

1. <!-- q: mcq id="0cf4a7d2" -->
   A clinic needs at least one doctor on duty. Two doctors are on. Each asks to leave at the same moment, and each transaction counts $2$ before updating its own doctor's row. What happens at Read Committed?

   - [ ] The second one waits for the first one's row lock
   - [ ] Postgres refuses one with `40001`
   - [x] Both leave, and nobody is on duty
   - [ ] Both are refused

   <details><summary>Answer</summary>

   They update different rows, so no lock is shared. Both counted $2$, both passed, and together they broke the rule. That's write skew.

   </details>

2. <!-- q: mcq id="a95e3b18" -->
   In Drogon 1.9 with Postgres, how do you recognise a serialization failure?

   - [ ] Catch `SerializationFailure`
   - [x] Catch `SqlError` and check that `sqlState()` is `40001`
   - [ ] Check that the result is empty
   - [ ] Look for the word "serialize" in the HTTP status

   <details><summary>Answer</summary>

   Drogon's Postgres code throws a plain `SqlError` for it. The five-character code tells you what it was.

   </details>

3. <!-- q: mcq id="6d2708ec" -->
   A transaction that may be retried also sends an email from inside the function. What can go wrong?

   - [ ] The email makes Postgres roll back
   - [x] A refused try has already sent it, so the customer gets two
   - [ ] The email is never sent
   - [ ] Nothing, because a rollback also cancels the email

   <details><summary>Answer</summary>

   A rollback undoes only the database's work. Send the email after the commit.

   </details>

4. <!-- q: gap id="f8b16c40" answers="order" -->
   If every transaction locks its rows in the same ___, two of them can't wait for each other in a circle.

   <details><summary>Answer</summary>

   Order. The second transaction waits at the first shared row, before it holds anything the other one needs.

   </details>

5. <!-- q: open id="37ea9d5c" -->
   A bus company limits each trip to $50$ passengers across all bookings. Why can't locking the existing bookings with `FOR UPDATE` protect the limit?

   <details><summary>Answer</summary>

   The booking that breaks the limit is a new row, and you can't lock a row that doesn't exist yet. Two transactions can each check the same total and each insert a different booking. You need Serializable with a retry, or one row that holds the total, changed with a guarded `UPDATE`.

   </details>

## Check your understanding: worked problems
<!-- bite: bdfc00d4-024a-44a3-986c-7459d0b8e3c7 -->

1. <!-- q: exact id="cb0f72a9" answer="54" -->
   A hall holds $50$ people and $44$ are booked. Bookings for $4$ and $6$ both count $44$ at the same moment, at Read Committed. How many people are booked afterwards?

   <details><summary>Answer</summary>

   Each fits alone ($48$ and $50$), so both commit: $44 + 4 + 6 = \mathbf{54}$.

   </details>

2. <!-- q: exact id="1e64d38b" answer="48" -->
   The same hall holds $50$ with $44$ booked. At Serializable with a retry, the booking for $4$ commits first, and the one for $6$ is refused and runs again. How many people are booked at the end?

   <details><summary>Answer</summary>

   The first gives $44 + 4 = 48$. The retry finds $48 + 6 = 54 > 50$ and stops. So $\mathbf{48}$.

   </details>

3. <!-- q: exact id="82a5fe17" answer="330" -->
   A helper allows $4$ tries of $15$ ms each. Its longest pauses between tries are $30$, $80$ and $160$ ms. What is the longest total time, in ms?

   <details><summary>Answer</summary>

   Tries: $4 \times 15 = 60$. Pauses: $30 + 80 + 160 = 270$. Total: $60 + 270 = \mathbf{330}$.

   </details>

4. <!-- q: exact id="49d7c0e6" answer="1" -->
   Three transactions lock rows without sorting. P locks $1$ then $5$. Q locks $5$ then $1$. R locks $5$ then $8$. How many of the three pairs can deadlock?

   <details><summary>Answer</summary>

   P and Q share $1$ and $5$ in opposite orders, so they can. P and R share only $5$, and so do Q and R. That's $\mathbf{1}$ pair.

   </details>

## Practice
<!-- bite: 886dc0f9-8aa6-4816-9d90-360e935c5983 -->

1. **See the refusal.** In two `psql` windows, run `BEGIN ISOLATION LEVEL SERIALIZABLE;`, then the sum of pending plates in both. Insert an order for dish 1 in the first and dish 2 in the second. Commit both.
2. **Do it again** with `READ COMMITTED`, and compare.
3. **Make a deadlock.** With `BEGIN;` in both windows, update dish 1 then 2 in one, and 2 then 1 in the other. Take turns, one line at a time.
4. **Try it through the API.** Get the pending plates to $28$, then send two orders for $2$ at once, ten times. Count the plates each time.

**Done when** you've seen `could not serialize access` and `deadlock detected` with your own eyes, and the API never goes over $30$.

## Your project so far
<!-- bite: c2604e01-a59c-4481-a7b4-bf60e64a5856 -->

```text
mama-put-api/src/
├── shared/
│   ├── Commit.h                 ← still used by restockMany
│   └── Transactions.h           ← NEW: worthRetrying, pauseSeconds, inSerializableTx
├── menu/
│   ├── Dish.h                   ← Refill
│   ├── MenuStore.h              ← restockMany in the interface
│   ├── PostgresMenuStore.*      ← restockMany, in id order
│   ├── MenuSchemas.*            ← parseRestockMany
│   └── MenuService.*, MenuController.*   ← POST /menu/restock
└── orders/
    └── PostgresOrdersStore.*    ← the 30-plate limit, in placing and changing
```

Only the changed files are shown. There's no new migration.

## Before moving on
<!-- bite: b6130ca8-74e0-4fbd-b99c-fc0a3ada881b -->

Mama Put's data now stays right, even when everyone orders at once. But look at what `GET /menu` sends: every dish, every time. That's fine for three dishes. What about three hundred, on a slow phone?

**Next:** [[backend/frameworks/drogon/03-designing-the-api-properly/020-listing-1|020 — Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]].

## Related
<!-- bite: 9d4cf072-3159-4bc8-86cc-a2f6eda6c813 -->

- [[backend/frameworks/net-http/02-the-core-backend/016-transactions-and-isolation-2|The same step in Go]] — the same helper, and a test that runs the race
- [[backend/frameworks/aspnet-core/02-the-core-backend/018-transactions-and-isolation-2|The same step in ASP.NET Core]] — the same limit with Npgsql
- [[backend/frameworks/drogon/02-the-core-backend/018-transactions-and-isolation-1|018 — Transactions and Isolation 1]] — the races that one row lock can fix

## About this lesson
<!-- bite: b8ba20c0-68de-40dd-88bc-94ba46ac3b88 -->

- **Not run yet:** written on 2026-12-22 from the Drogon 1.9.14 source (`PgConnection.h`, where error 40001 becomes a plain `SqlError`; `TransactionImpl.cc`; `coroutine.h`, which has `sleepCoro`). Still to check: the helper compiles with a lambda that is a coroutine, a refusal at `COMMIT` arrives as a `SqlError`, the second `commit` is only a warning, and the API never passes 30 plates. The numbers are asserted in `scripts/diagrams/drogon_batch4.py`.
- **Level:** Intermediate. Lesson 019 of [[backend/frameworks/drogon/index|Drogon]]. Covers the 30-plate kitchen limit, Serializable with a retry, and locking in a fixed order.
