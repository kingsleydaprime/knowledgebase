---
id: a3595206-cab8-4f38-b93c-240acfe24324
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 38bb489f-14d7-4a39-b743-37d90ce355dc -->

You should know what an asio `io_context` does and why a handler must not block it. [[backend/frameworks/boost-beast/02-the-core-backend/003-async-models-and-asio|Async Models and asio]] explains both. You should also be able to read an SQL `UPDATE`.

After this lesson you will be able to:

1. Ask the question that comes before "which ORM?" in an asio program.
2. Take the last plate with libpqxx without stopping the event loop.
3. Work out how long the last customer waits when a query blocks the loop.
4. Say what sqlpp23 and ODB add, and what they don't fix.
5. Choose a database library for a Beast server.

## What an ORM is
<!-- bite: bb8af485-60ca-4e4e-bbec-09f1c9da5089 -->

Beast gives you HTTP messages and nothing else, so you pick everything around it. For the database, people usually ask how much SQL the library should write for them.

An **ORM** such as **ODB** writes it all: you work with C++ objects. **sqlpp23** lets you write queries as checked C++ expressions. **libpqxx** sends the SQL you typed.

But a Beast server has an earlier question. Will this library let my event loop keep running while Postgres thinks?

## Think of it like this
<!-- bite: 08f65b9c-eceb-4bc3-bdc7-20d05855fecf -->

You run a shop alone and need change from the bank. You can go and stand in the queue yourself, with the shop locked behind you. Or you can send a boy with the money and keep selling until he's back.

A blocking library locks your shop. It doesn't matter whether you filled in the bank slip by hand or a clerk did it for you. That's the ORM question, and it's the smaller one.

**Where the picture stops working:** in a real shop you'd notice the crowd outside. A blocked event loop shows no error at all. Everything is just late.

## Terms used in this lesson
<!-- bite: 65fbd2f1-1d5c-4fb6-b525-e7d1f45f54c9 -->

1. **Event loop**: This is one thread that runs many small handlers in turn. In asio it's the thread inside `io_context::run()`.
2. **Blocking call**: This is a call that doesn't return until the answer arrives. Its thread does nothing else meanwhile.
3. **Thread pool**: This is a group of threads you hand slow work to. `net::thread_pool` is asio's.
4. **Executor**: This is asio's word for "the place where a handler runs".
5. **Guarded update**: This is an `UPDATE` with the rule in its `WHERE`, so it changes nothing when the rule fails.

## The last plate, as a plain function
<!-- bite: 35e8a862-5ee9-4683-bd35-54a08ce2afd5 -->

Write the query first, with no async in sight:

```cpp
std::optional<int> take_portions(pqxx::connection& conn,
                                 std::int64_t dish_id, int quantity) {
    pqxx::work tx{conn};
    auto taken = tx.query01<int>(
        "UPDATE dishes SET portions_left = portions_left - $2 "
        " WHERE id = $1 AND available AND portions_left >= $2 "
        "RETURNING price_naira",
        pqxx::params{dish_id, quantity});
    if (!taken) return std::nullopt;
    tx.commit();
    return std::get<0>(*taken);
}
```

It checks, takes and reads the price in one statement, so the last plate goes to one customer. An empty answer means not enough was left.

It's correct, and it blocks. Call it from a Beast handler as it is and your server stops for every query.

## The last plate, off the event loop
<!-- bite: f964d6f9-5d2d-4f50-aa44-f560f9193cef -->

Give the blocking work its own threads, and `co_await` the result:

```cpp
net::awaitable<std::optional<int>> take_portions_async(
        net::thread_pool& db_threads, ConnectionPool& pool,
        std::int64_t dish_id, int quantity) {
    co_return co_await net::co_spawn(
        db_threads,
        [&pool, dish_id, quantity]() -> net::awaitable<std::optional<int>> {
            auto conn = pool.borrow();
            co_return take_portions(*conn, dish_id, quantity);
        },
        net::use_awaitable);
}
```

The inner function runs on `db_threads`. Your handler sleeps without holding its thread, and wakes on its own executor. `ConnectionPool` is a small class of yours, because a `pqxx::connection` belongs to one thread at a time. Give the thread pool as many threads as you have connections.

## Seeing the choices
<!-- bite: a6217929-ee7f-4e89-af2c-c1da728288f5 -->

![Database choices for Boost.Beast in two groups: libpqxx, sqlpp23 and ODB block the calling thread and need a thread pool, while libpq's asynchronous calls can wait on the event loop itself](../../../images/orm-beast-choices.svg)

Up and down, the amount of SQL you write changes. Left and right is the split that decides how your server is built.

## Worked example: how long does the last customer wait?
<!-- bite: 38c39ad2-91ff-4ec7-9ad0-79a2efb87ff6 -->

**What we know.** The server has one event-loop thread. $25$ orders arrive together. Each query takes $40$ ms.

**Unknown.** When does the last customer get an answer?

**Blocking the loop.** The queries run one after another:

$$
25 \times 40 = 1000 \text{ ms}
$$

**With $5$ database threads and $5$ connections.** The queries run in rounds of $5$:

$$
\begin{aligned}
\text{rounds} &= 25 \div 5 = 5 \\
\text{last answer} &= 5 \times 40 = 200 \text{ ms}
\end{aligned}
$$

**In words.** The last customer waits a fifth as long. And the bigger win isn't in the numbers: during those $200$ ms the loop is free, so `/health` still answers and new connections are still accepted. In the blocking version, for a whole second, nobody gets anything.

## Seeing the two servers
<!-- bite: 70652aaf-7f6d-43d4-a5af-89728a204f53 -->

![25 orders with 40 millisecond queries: blocking the one event-loop thread makes the last customer wait 1000 milliseconds, while 5 database threads bring it down to 200 and leave the loop free](../../../images/orm-beast-wait.svg)

## What sqlpp23 and ODB add
<!-- bite: 38eb72f0-e048-4aef-b421-cc3b26cf5144 -->

**sqlpp23** writes that same statement as C++:

```cpp
db(sqlpp::postgresql::update(dishes)
       .set(dishes.portionsLeft = dishes.portionsLeft - quantity)
       .where(dishes.id == dish_id and dishes.available
              and dishes.portionsLeft >= quantity)
       .returning(dishes.priceNaira));
```

A wrong column stops the build. **ODB** goes further and saves whole objects, so plain work needs no SQL.

Both are real improvements to how you *write* a query. Neither changes how you *wait* for one. Both block, so both still go through `db_threads`. An ORM solves the typing problem. It doesn't solve the event-loop problem.

## Waiting on the loop itself
<!-- bite: bd39479d-1deb-4891-af25-5a446d65b8b9 -->

Under every PostgreSQL library here is libpq, and libpq can work without blocking. You send with `PQsendQueryParams`, let asio watch the socket, call `PQconsumeInput` when data arrives, and collect the answer when `PQisBusy` says it's ready.

No extra threads are needed. You also write the whole state machine yourself, error paths included. Few teams should. It's worth knowing for one reason: it's what Drogon's built-in database client does for you. If you find yourself writing it, you may have wanted a framework.

## When teams switch, and when they stay
<!-- bite: a8303034-10a0-40cc-a3ca-20e7eb439e74 -->

**Take sqlpp23 when** you have many queries, a C++23 compiler, and columns that change.

**Take ODB when** you already have a large C++ object model to store. Check its licence first (GPL or commercial).

**Stay on libpqxx when** the queries are few and you want to read them.

Mama Put on Beast uses libpqxx behind a thread pool. That's one well-known library, one small async wrapper, and SQL you can paste into `psql`.

## Common mistakes
<!-- bite: 3063392f-df51-44ba-b779-9a3435805d0e -->

1. **One query inside a handler, "because it's fast".** It's fast until a lock makes it wait. The last plate is exactly where locks happen.
2. **More database threads than connections.** The extra threads only queue inside `borrow()`.
3. **Capturing `dish_id` by reference in the lambda.** The coroutine may outlive the variable. Capture values, as above.
4. **Touching the Beast stream from a database thread.** Return the result, and write the response after the `co_await`, back on the stream's own executor.

## Check your understanding
<!-- bite: f2c970f1-cf4a-4890-abf2-ac19d470965e -->

Try each one before you open the answer.

1. <!-- q: exact id="01a55524" answer="900" -->
   A server with one event-loop thread runs a blocking $30$ ms query for each of $30$ requests that arrive together. After how many milliseconds is the last one answered?

   <details><summary>Answer</summary>

   They run one after another: $30 \times 30 = \mathbf{900}$ ms.

   </details>

2. <!-- q: exact id="9207246f" answer="150" -->
   The same $30$ requests, with a $30$ ms query each, now use $6$ database threads with $6$ connections. After how many milliseconds is the last one answered?

   <details><summary>Answer</summary>

   $30 \div 6 = 5$ rounds, and $5 \times 30 = \mathbf{150}$ ms.

   </details>

3. <!-- q: mcq id="88fe010c" -->
   A team moves its Beast server from libpqxx to sqlpp23 because requests pile up during slow queries. They still call the database from the handler. What happens?

   - [ ] The pile-up goes away
   - [x] Nothing changes, because sqlpp23 also blocks the thread
   - [ ] Queries run in parallel automatically
   - [ ] The server refuses to compile

   <details><summary>Answer</summary>

   sqlpp23 checks queries at build time. It still waits on the calling thread, so the loop stops exactly as before.

   </details>

4. <!-- q: mcq id="fa3ce9c8" -->
   Where should a Beast handler write its HTTP response after a query on a database thread?

   - [ ] On the database thread, as soon as the row arrives
   - [x] After the `co_await`, back on the stream's own executor
   - [ ] On any thread, since streams are thread-safe
   - [ ] Inside the transaction

   <details><summary>Answer</summary>

   A Beast stream isn't safe to use from two threads at once. `co_await` brings you back to the handler's executor, so write there.

   </details>

5. <!-- q: open id="63195a9c" -->
   Explain to a teammate why "which ORM?" is the second question in an asio program.

   <details><summary>Answer</summary>

   One event-loop thread serves every connection. A library that blocks holds that thread, so all of them wait, however neat the query code is. First decide how waiting happens: a thread pool, or an asynchronous client. After that, how much SQL the library writes is a question of taste and size.

   </details>

## Practice
<!-- bite: 355bd690-12cb-4025-a0b0-6723bbbeb633 -->

1. Take $40$ requests and a $25$ ms query. Work out the last answer when the loop is blocked, and again with $8$ database threads and connections.
2. Draw the path of one order: which lines run on the loop, and which on a database thread?
3. Add a request to `/health` that arrives in the middle. Say when it's answered in each version.

**Done when** you have $1000$ ms and $125$ ms, and your `/health` answer explains why the second server feels healthy.

## Before moving on
<!-- bite: b4c7ddaa-a84a-4b71-baed-444c0fddfea1 -->

You know to ask how a library waits before asking how it writes SQL. Your wrapper runs one transaction with one statement in it. An order needs two.

**Next:** [[backend/frameworks/boost-beast/02-the-core-backend/016-transactions-and-isolation-1|016 — Transactions and Isolation 1]].

## Related
<!-- bite: 96cc3f26-68f4-4a10-a076-e5b869fcfe69 -->

- [[backend/frameworks/drogon/02-the-core-backend/016-do-you-need-an-orm|The same question in Drogon]] — an async client and an ORM, already built in
- [[backend/frameworks/crow/02-the-core-backend/014-do-you-need-an-orm|The same question in Crow]] — sqlpp23 and ODB in more detail
- [[backend/frameworks/c-sockets/02-the-core-backend/002-the-accept-loop-and-event-loops|The Accept Loop and Event Loops]] — why one blocked handler stops them all
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]

## About this lesson
<!-- bite: 3471484f-c551-46e7-92e4-e884180aace6 -->

- **Not run yet:** written on 2026-12-22 from the docs for libpqxx 8, sqlpp23 0.70, ODB 2.6 and libpq. Check that the coroutine wrapper compiles and resumes on the stream's executor, and that `/health` answers during a slow query. The waits are asserted in `scripts/diagrams/backend_orm.py`.
- **Level:** Intermediate → Advanced. Lesson 015 of [[backend/frameworks/boost-beast/index|Boost.Beast]]. Covers blocking libraries on an event loop, a thread-pool wrapper, sqlpp23, ODB and asynchronous libpq.
