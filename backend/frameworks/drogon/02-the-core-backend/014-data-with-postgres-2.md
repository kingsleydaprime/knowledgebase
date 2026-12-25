---
id: 7f839438-59ce-4cd3-a8ad-ecc5b497416e
---

# Data with PostgreSQL 2: The Pool and a Real Repository

**A connection pool is a set of database connections that stay open, so each query borrows one and gives it back.**

## Before you start
<!-- bite: 14600142-fcd8-4a5e-a37d-950dd04d8ceb -->

You should have the `dishes` and `orders` tables from [[backend/frameworks/drogon/02-the-core-backend/013-data-with-postgres-1|013 — Data with PostgreSQL 1]], with the container running and three dishes in the menu. You should also know the store interface from [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|007 — Wiring Dependencies]] and the catch filter from [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|011 — Errors 2]].

After this lesson you will be able to:

1. Give Drogon a pool of connections, and say how many it really opens.
2. Write a menu store that reads and writes Postgres without blocking a thread.
3. Turn a row into a `Dish`, with C++ types that match the columns.
4. Send errors from a waiting handler to the same answer as every other error.
5. Explain why placeholders stop SQL injection.

## What a connection pool is
<!-- bite: a440225e-4505-4533-bc43-49fdc916334a -->

Mama Put's tables are ready, but the app still answers from a list in memory. Restart it and every new dish is gone. So now the app has to talk to Postgres.

To run a query you need a connection. Opening one takes several trips: reach the server, log in, start a session. If every request did that, customers would spend more time waiting for the login than for the menu.

So the app opens a few connections once, at the start, and keeps them. A query takes a free one, uses it and returns it. If they're all busy, the query waits its turn.

In Drogon, the object that holds the pool is `DbClient`. You describe it once and ask for it whenever you have SQL to run.

## Think of it like this
<!-- bite: 325d6c7e-a376-482a-a35f-9e4d19d6bad3 -->

Mama has three phones for calling her suppliers. When a cook needs tomatoes, they pick up a free phone, make the call and put it back. Nobody buys a new phone for each call. If all three are in use, the cook waits a moment.

The phones are the connections, the calls are the queries, and the shelf they sit on is the pool.

**Where the picture stops working:** a cook waiting on a call just stands there. In Drogon, the thread doesn't stand there. It goes and serves another customer, and comes back when the answer arrives.

## Terms used in this lesson
<!-- bite: 099aec4b-3f85-4db1-b20c-b958b8f7858c -->

1. **Pool**: This is the set of open connections that queries share.
2. **Coroutine**: This is a function that can pause at `co_await` and continue later. The thread is free while it's paused.
3. **`drogon::Task<T>`**: This is what a coroutine returns. It means "a `T`, once you've waited for it".
4. **Repository**: This is also called a store here. It's the one class that knows the SQL for a feature.
5. **Placeholder**: This is a mark such as `$1` in the SQL. The value travels separately.
6. **Row mapping**: This is turning a database row into a C++ object.
7. **SQL injection**: This is an attack where text from a user becomes part of your SQL.

## Step 1: describe the pool
<!-- bite: f062d865-a8ce-46c8-abad-683b4dfeb1b8 -->

Put the settings in a new file, `src/shared/Database.h`, inside `namespace shared`. The password comes from the environment, never from the code:

```cpp
inline std::string requiredEnv(const char *name)
{
    if (const char *value = std::getenv(name))
        return value;
    throw std::runtime_error(std::string(name) + " is not set");
}

inline drogon::orm::PostgresConfig databaseConfig()
{
    return {.host = "127.0.0.1", .port = 5432,
            .databaseName = requiredEnv("POSTGRES_DB"),
            .username = requiredEnv("POSTGRES_USER"),
            .password = requiredEnv("POSTGRES_PASSWORD"),
            .connectionNumber = 10, .name = "default",
            .isFast = false, .timeout = 5.0};  // seconds
}
```

In `main.cpp`, before `run()`, add `drogon::app().addDbClient(shared::databaseConfig());`. A missing setting then stops the app at the start, where you'll notice.

## Ten in total, or ten per thread?
<!-- bite: ab11f6ae-f0d5-490c-9716-7eb2a67f11bd -->

Drogon runs one event loop per CPU core. Say that's $8$. Does `connectionNumber = 10` mean $10$ connections or $80$? It depends on `isFast`:

- **`false`**: one pool for the whole app. $10$ is the **total**.
- **`true`**: each event-loop thread gets its own connections. $10$ is **per thread**, so $8 \times 10 = 80$.

![A normal client opens 10 connections in total for 8 threads, and a fast client opens 10 for each thread, 80 in all](../../../images/drogon3-pool.svg)

A fast client skips some locking, but you must ask for it with `getFastDbClient()` and it can't run blocking queries. Start with the normal one. It's easier to count, and $10$ connections go a long way when each query takes a few milliseconds.

## Step 2: a store you can wait for
<!-- bite: 9f35f336-63cf-406b-8934-3c0ad82633bb -->

Postgres takes a few milliseconds to answer, so every method in `src/menu/MenuStore.h` now returns a `Task`:

```cpp
class IMenuStore
{
public:
    virtual ~IMenuStore() = default;
    virtual drogon::Task<std::vector<Dish>> list() = 0;
    virtual drogon::Task<std::optional<Dish>> get(int64_t id) = 0;
    virtual drogon::Task<Dish> add(NewDish input) = 0;
    virtual drogon::Task<std::optional<Dish>> change(int64_t id, DishChanges input) = 0;
    virtual drogon::Task<bool> remove(int64_t id) = 0;
};
```

1. **Inputs are passed by value.** A paused coroutine can outlive the caller's variable, and a reference would then point at nothing.
2. **`replace` became `change`.** Saving a whole dish would undo what someone else just edited. `change` sends only the fields that changed.

Delete `MenuStore.cpp` and its in-memory list. Postgres does that job now.

## Step 3: from a row to a dish
<!-- bite: 8f3e54c4-728b-4e1f-bf3a-95d51881e62f -->

`run()` is what builds the pool, so a store can't keep a client from its constructor. Add a helper to `Database.h` that asks for it each time:

```cpp
inline drogon::orm::DbClientPtr db() { return drogon::app().getDbClient(); }
```

Then `src/menu/PostgresMenuStore.cpp` opens with the mapping:

```cpp
const std::string kColumns = "id, name, price_naira, available";

Dish dishFrom(const drogon::orm::Row &row)
{
    return Dish{row["id"].as<int64_t>(), row["name"].as<std::string>(),
                row["price_naira"].as<int>(), row["available"].as<bool>()};
}
```

This is the only place where `price_naira` becomes `priceNaira`. We name the columns instead of writing `SELECT *`, so a new column can't surprise this code.

## Step 3: reading and writing dishes
<!-- bite: 8e145540-967e-45c5-8433-52c12bdb3816 -->

```cpp
drogon::Task<std::optional<Dish>> PostgresMenuStore::get(int64_t id)
{
    const auto rows = co_await shared::db()->execSqlCoro(
        "SELECT " + kColumns + " FROM dishes WHERE id = $1", id);
    if (rows.empty())
        co_return std::nullopt;
    co_return dishFrom(rows[0]);
}

drogon::Task<Dish> PostgresMenuStore::add(NewDish input)
{
    const auto rows = co_await shared::db()->execSqlCoro(
        "INSERT INTO dishes (name, price_naira) VALUES ($1, $2) RETURNING " + kColumns,
        input.name, input.priceNaira);
    co_return dishFrom(rows[0]);
}
```

At `co_await` the function pauses, and continues when the rows arrive. `RETURNING` hands back the new row with its id.

The other two have the same shape. `list` runs the `SELECT` with `ORDER BY id` and maps each row. `remove` runs `DELETE FROM dishes WHERE id = $1` and returns `result.affectedRows() == 1`.

## Step 3: changing only what was sent
<!-- bite: 1a74d82d-5926-4028-a9fd-8659027317cd -->

A `PATCH` may send one field or all three. `COALESCE` picks the first value that isn't null, so a null means "keep what's there":

```cpp
drogon::Task<std::optional<Dish>> PostgresMenuStore::change(int64_t id, DishChanges input)
{
    std::optional<std::string> name;
    std::optional<int> price;
    std::optional<bool> available;
    if (input.hasName) name = input.name;
    if (input.hasPrice) price = input.priceNaira;
    if (input.hasAvailable) available = input.available;

    const auto rows = co_await shared::db()->execSqlCoro(
        "UPDATE dishes SET name = COALESCE($2, name), "
        "price_naira = COALESCE($3, price_naira), available = COALESCE($4, available) "
        "WHERE id = $1 RETURNING " + kColumns, id, name, price, available);
    if (rows.empty()) co_return std::nullopt;
    co_return dishFrom(rows[0]);
}
```

Drogon sends an empty `std::optional` as a null. No row back means there's no such dish.

## Match the C++ type to the column
<!-- bite: 78fc5f62-8b4a-4a63-9c0a-b89d6b0ca0a6 -->

Drogon sends whole numbers as raw bytes. An `int` is $4$ bytes and an `int64_t` is $8$. Postgres knows how many bytes each column needs, and it refuses the wrong number.

| Column | Postgres type | C++ type | Bytes |
|---|---|---|---|
| `id`, `dish_id` | `bigint` | `int64_t` | $8$ |
| `price_naira`, `quantity` | `integer` | `int` | $4$ |
| `available` | `boolean` | `bool` | $1$ |
| `name` | `text` | `std::string` | any |

So this compiles, then fails when it runs:

```cpp
int id = 2;  // the column is bigint
co_await shared::db()->execSqlCoro("SELECT name FROM dishes WHERE id = $1", id);
// incorrect binary data format in bind parameter 1
```

The compiler can't help you, because it doesn't read SQL. A plain `2` is also an `int`, so write `int64_t{2}`.

## Step 4: the service and the handlers wait too
<!-- bite: 4858fdf5-c3c6-4fd6-a4aa-31cd7935baad -->

Whoever calls a coroutine has to wait for it, so `co_await` travels up from store to service to handler:

```cpp
drogon::Task<Dish> MenuService::get(int64_t id)
{
    auto dish = co_await store_.get(id);
    if (!dish.has_value())
        throw shared::notFound("Dish", id);
    co_return *dish;
}
```

1. **The other service methods** change the same way. `change` now makes one call to `store_.change`. The rules don't move.
2. **Each handler** gains one word: `Dish dish = co_await menuService().get(dishId);`.
3. **The test's fake store** returns the same `Task` types with `co_return`. A plain `main()` can't use `co_await`, so it says `drogon::sync_wait(svc.specials())`.

Never use `sync_wait` in a handler. It blocks the thread you were trying to free.

## Step 5: a second door for errors
<!-- bite: e498498a-6e92-4981-ad88-1cb6b7f39f2f -->

In [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]], `ErrorCatchFilter` wrapped the rest of the chain in a `try`. But a handler that pauses hands control back, so that `try` ends before the database answers. What the handler throws later goes to the app's **exception handler** instead.

Move the filter's two `catch` bodies into one function in `Responses.h`, so both places can use it:

```cpp
inline drogon::HttpResponsePtr answerFor(const std::exception &err,
                                         const std::string &requestId)
{
    if (const auto *known = dynamic_cast<const AppError *>(&err))
        return problemResponse(*known, requestId);
    LOG_ERROR << "requestId=" << requestId << " bug: " << err.what();
    return problemResponse(AppError(ErrorKind::RuleBroken, "internal-error",
                                    "Something went wrong on our side."),
                           requestId, 500);
}
```

The filter keeps one `catch (const std::exception &err)`, which calls `fcb(shared::answerFor(err, requestId))`.

## Seeing the two doors
<!-- bite: 8d70fa89-75d4-414f-87ee-8b31b580bbed -->

The second door is set in `main.cpp`, before `run()`:

```cpp
drogon::app().setExceptionHandler(
    [](const std::exception &err, const drogon::HttpRequestPtr &req,
       std::function<void(const drogon::HttpResponsePtr &)> &&callback) {
        callback(shared::answerFor(err, requestIdOf(req)));
    });
```

![Two doors lead to one problem answer: a filter throw is caught by ErrorCatchFilter, and a handler throw goes to the exception handler](../../../images/drogon3-exception-doors.svg)

Database errors carry table names, so they go to the log. The customer sees only the general message.

## Step 6: swap the store and run it
<!-- bite: 04efb7d4-c160-4551-bfbc-28c3c89011ae -->

In `src/shared/AppServices.h`, include `menu/PostgresMenuStore.h` and change one line:

```cpp
PostgresMenuStore store;  // was: MenuStore store;
```

In `CMakeLists.txt`, replace `src/menu/MenuStore.cpp` with `src/menu/PostgresMenuStore.cpp` in the app, and remove it from the test target. Then load `.env` into the shell and start:

```bash
cmake --build build
set -a; source .env; set +a      # export every setting in the file
./build/mama-put-api
```

In a second terminal, add a dish. Then stop the app, start it again, and read the menu:

```bash
curl -s -X POST localhost:8080/menu -H "X-Staff-Key: demo-staff-key" \
  -H "Content-Type: application/json" -d '{"name":"Ofada rice","priceNaira":2000}'
# stop the app with Ctrl+C, start it again, then:
curl -s localhost:8080/menu
```

**Done when** Ofada rice is still there after the restart. The API has the same $8$ operations and the same answers as before. Only the place the dishes live has changed.

## Why placeholders stop SQL injection
<!-- bite: fe1d2d44-3965-4534-bf2c-63864587a5c4 -->

Say you add a search by name and join the text yourself: `"... WHERE name = '" + text + "'"`.

A customer types `x' OR true --`. Their quote closes yours, `OR true` matches every row, and `--` turns the rest into a comment. Their text has become your SQL.

![One name search, two ways: pasted into the SQL it returns all 3 dishes, and sent as a parameter it returns 0](../../../images/drogon3-injection.svg)

With `WHERE name = $1`, Postgres gets the value separately, as data, so it can't add an `OR`. Joining `kColumns` is safe because we wrote it. The rule is about text from outside.

## Worked example: how many copies can you run?
<!-- bite: 16ab5f3c-f804-4173-aa3f-435cf6806836 -->

**What we know.** Postgres allows $100$ connections and keeps $3$ for administrators. Each copy of Mama Put has a normal client with $10$.

**Unknown.** The most copies you can run $= ?$

$$
\begin{aligned}
\text{free} &= 100 - 3 = 97 \\
\text{copies} &= 97 \div 10 = 9.7 \to \mathbf{9}
\end{aligned}
$$

![Nine copies of the app fit in 97 free connections because 9 times 10 is 90, and a tenth copy would need 100](../../../images/drogon3-copies.svg)

**In words.** Round down, because the tenth copy would be refused. With a fast client on $8$ threads, each copy opens $80$, and only $1$ fits.

## Common mistakes
<!-- bite: dc29a277-291e-41b4-bf2a-fe7dbe5959eb -->

1. **Using `execSqlSync` in a handler.** It holds the event-loop thread until Postgres answers, so every other customer on that thread waits. Use `co_await` with `execSqlCoro`.
2. **Sending an `int` for a `bigint`.** It compiles and fails at run time.
3. **Reading a null as a number.** `as<int>()` gives $0$ for a null, with no error. Call `isNull()` first if the column can be null.
4. **Calling `getDbClient()` before `run()`.** The pool doesn't exist yet.
5. **Trusting the thread after `co_await`.** You may continue on a different one, so don't keep request data in a `thread_local`.
6. **Raising `connectionNumber` to fix slowness.** Past a point, more connections make Postgres slower. Look at the slow query first.

## Check your understanding
<!-- bite: 8a3f2bca-8e15-487a-9921-a078eabef54a -->

Try each one before you open the answer.

1. <!-- q: mcq id="b41c7e02" -->
   A library app's pool has $5$ connections and all of them are busy. What happens to the sixth query?

   - [ ] It opens a sixth connection
   - [x] It waits until a connection is free
   - [ ] It is dropped and the customer gets a 404
   - [ ] It shares a connection with a running query

   <details><summary>Answer</summary>

   It waits its turn. If the wait goes past the client's timeout, it throws instead.

   </details>

2. <!-- q: exact id="5d90ae13" answer="72" -->
   A Drogon app has $12$ event-loop threads. Its client has `isFast = true` and `connectionNumber = 6`. How many connections does one copy open?

   <details><summary>Answer</summary>

   A fast client's number is per thread: $12 \times 6 = \mathbf{72}$. With `isFast = false` it would be $6$.

   </details>

3. <!-- q: mcq id="e8f2063b" -->
   The column `book_id` is a `bigint`. Which variable can you send as `$1` in `WHERE book_id = $1`?

   - [ ] `int id = 7;`
   - [x] `int64_t id = 7;`
   - [ ] `short id = 7;`
   - [ ] `bool id = true;`

   <details><summary>Answer</summary>

   A `bigint` needs $8$ bytes, and only `int64_t` has them. The others compile, and Postgres refuses them when the query runs.

   </details>

4. <!-- q: mcq id="2a7bd945" -->
   A Drogon coroutine handler waits for a query, then throws. Which code turns that into the customer's answer?

   - [ ] A `try` in a filter that ran before the handler
   - [x] The function given to `setExceptionHandler`
   - [ ] The database client's destructor
   - [ ] Nothing: the program always stops

   <details><summary>Answer</summary>

   The filter's `try` ended when the handler first paused. Drogon catches the exception and passes it to the exception handler.

   </details>

5. <!-- q: gap id="c6139f58" answers="COALESCE" -->
   In `SET title = ___($2, title)`, the missing SQL function returns the first value that isn't null, so sending a null keeps the old title.

   <details><summary>Answer</summary>

   `COALESCE`. With a null in `$2`, the first value that isn't null is the title already in the row.

   </details>

6. <!-- q: open id="90e4d7ac" -->
   Why must the store's methods return a `Task` instead of a plain value?

   <details><summary>Answer</summary>

   The answer isn't ready when the method is called. To return a plain value, the method would have to hold the thread until Postgres replied, and every other request on that thread would wait. A `Task` lets the function pause and give the thread back.

   </details>

## Check your understanding: worked problems
<!-- bite: b0aa14c4-a541-4e38-a6a0-ff2a31db5844 -->

1. <!-- q: exact id="17c5fa86" answer="60" -->
   You run $4$ copies of an app. Each has a normal Drogon client (`isFast = false`) with `connectionNumber = 15`, on a machine with $16$ cores. How many connections do they open together?

   <details><summary>Answer</summary>

   For a normal client the number is the total, so the cores don't matter: $4 \times 15 = \mathbf{60}$.

   </details>

2. <!-- q: exact id="f30b68d1" answer="16" -->
   A Postgres server allows $200$ connections and keeps $3$ for administrators. Each copy of your app opens $12$. What is the most copies you can run?

   <details><summary>Answer</summary>

   $200 - 3 = 197$ are free, and $197 \div 12 = 16.4$. Round down to $\mathbf{16}$, which use $192$.

   </details>

3. <!-- q: exact id="8be71c4f" answer="4000" -->
   A pool has $20$ connections and each query takes $5$ ms. At most how many queries can it finish in one second?

   <details><summary>Answer</summary>

   One connection finishes $1000 \div 5 = 200$ a second, so $20 \times 200 = \mathbf{4000}$.

   </details>

4. <!-- q: exact id="64d2e09a" answer="6" -->
   A table holds $6$ books. A search pastes the user's text between quotes in `WHERE title = '…'`, and the user types `x' OR true --`. How many books come back?

   <details><summary>Answer</summary>

   The condition becomes `title = 'x' OR true`, which is true for every row, so all $\mathbf{6}$ come back.

   </details>

## Practice
<!-- bite: b0409a60-d2c6-41d6-a438-dff38ea1117c -->

1. Send an `int` for a dish id on purpose. Find the message in your log, and check the customer sees only `internal-error`.
2. Stop the database with `docker stop mama-put-db` and ask for the menu. Time the answer, then start the container and ask again.
3. Add `GET /menu?name=...` with a `$1` placeholder. Try `x' OR true --` on it (use `curl -G --data-urlencode`).

**Done when** the wrong type gives a 500 with a request ID, the app recovers after the database returns without a restart, and the injection text finds no dishes.

## Your project so far
<!-- bite: a24429c1-b7a0-4f4b-aaa0-19ef99e75735 -->

```text
mama-put-api/
├── CMakeLists.txt                  ← PostgresMenuStore.cpp in, MenuStore.cpp out
├── .env, .env.example, .gitignore
├── db/                             ← migrations 001–002 and migrate.sh
├── src/
│   ├── main.cpp                    ← adds the client and the exception handler
│   ├── filters/RequestFilters.h    ← the catch filter calls answerFor
│   ├── shared/
│   │   ├── AppServices.h           ← holds a PostgresMenuStore
│   │   ├── Database.h              ← NEW: settings and db()
│   │   ├── Responses.h             ← gains answerFor
│   │   └── Errors.h, Validation.h
│   └── menu/
│       ├── MenuStore.h             ← only the interface, returning Tasks
│       ├── PostgresMenuStore.h     ← NEW
│       ├── PostgresMenuStore.cpp   ← NEW: all the menu's SQL
│       ├── MenuService.h, .cpp     ← co_await, same rules
│       └── Dish.h, MenuSchemas.h, .cpp, MenuController.h, .cpp
└── tests/MenuServiceTest.cpp       ← the fake returns Tasks
```

The service still doesn't know which database it's using. It only knows it has to wait.

## Before moving on
<!-- bite: 732b3752-a2b6-4860-8f9d-791d8b460c24 -->

The menu now survives a restart, and two copies of the app read the same one. But the orders table is still empty, and a hard question comes with it. When one plate is left and two customers order at the same moment, who gets it?

**Next:** [[backend/frameworks/drogon/02-the-core-backend/015-data-with-postgres-3|015 — Data with PostgreSQL 3: The Last Plate]].

## Related
<!-- bite: 13a54c28-07f4-41f5-8468-f6b5f7606e8d -->

- [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|The same step in Go]] — pgx, where every query takes a context
- [[backend/frameworks/aspnet-core/02-the-core-backend/013-data-with-postgres-2|The same step in ASP.NET Core]] — Npgsql, where the pool lives inside the driver
- [[backend/frameworks/drogon/02-the-core-backend/017-database-and-production|017 — Database and Production]] — the same pool in front of real users

## About this lesson
<!-- bite: d73ebe8d-f8aa-4ca0-b8db-19a05d0de647 -->

- **Not run yet:** written on 2026-12-22 from the Drogon 1.9.14 source (`DbConfig.h`, `DbClientManager.cc`, `SqlBinder.h`, `HttpBinder.h`), where a normal client's number is the total and a fast client's is per IO thread. Still to check: the code compiles, a wrong-size integer is refused with the message shown, and errors thrown after `co_await` reach the exception handler with their request ID. The numbers are asserted in `scripts/diagrams/drogon_batch3.py`.
- **Level:** Intermediate. Part of [[backend/frameworks/drogon/index|Drogon]]. Covers the connection pool, the menu repository on Postgres, row mapping, errors from coroutines, and placeholders.
