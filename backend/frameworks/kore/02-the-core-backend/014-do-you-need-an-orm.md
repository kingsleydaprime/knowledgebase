---
id: 80c743bd-a9f9-48c4-bba1-909ff8231fa7
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 2ce6aedc-3ef3-4060-b3ae-136897555ece -->

You should be able to write a Kore handler and add a route for it in `conf/app.conf`, and to read an SQL `UPDATE`. You should know that Kore runs several worker processes, each serving many requests in turn.

After this lesson you will be able to:

1. Say what Kore gives you for Postgres, and what it leaves out.
2. Take the last plate with `kore_pgsql`.
3. Trace a query through its answers when the guard passes and when it doesn't.
4. Choose between a synchronous and an asynchronous query.
5. Explain why Kore has no ORM, and whether you miss it.

## What an ORM is
<!-- bite: 6425f14f-2a63-4d99-aa51-99f71eb78af7 -->

Kore is the full framework among the C ones: routing, TLS, WebSockets and background tasks. It has PostgreSQL support too. So does it have an ORM?

No. Its **pgsql API** looks after connections, and lets a query run without stopping the worker. The SQL is yours, and every value comes back as text. C has no mainstream ORM to add on top either, because a compiled C program doesn't keep the names of a struct's fields, and an ORM needs them.

## Think of it like this
<!-- bite: 807e0447-2e72-4eca-9f02-cc8555a3efb9 -->

You rent a house that's already wired. The cables are in the walls, the sockets work, and there's a fuse box. You didn't have to do the dangerous part. But no fridge comes with it, and nobody will cook for you.

Kore's pgsql API is the wiring. The SQL is the cooking.

**Where the picture stops working:** in a house you switch a thing off and forget it. In Kore you must give the connection back yourself, on every path, with `kore_pgsql_cleanup`. Forget it a few times and the whole house goes dark.

## Terms used in this lesson
<!-- bite: d96245c6-5896-4466-aed3-bd232e0a10fe -->

1. **Worker**: This is one of Kore's processes. It serves many requests, one step at a time.
2. **`struct kore_pgsql`**: This holds one query's connection, state and result.
3. **Synchronous**: This means the worker waits for Postgres and does nothing else.
4. **Asynchronous**: This means the worker sends the query, serves other people, and comes back when the answer arrives.
5. **State**: This is a number in `sql.state` that says how far an asynchronous query has got.

## Turning Postgres on
<!-- bite: 61f479fb-e900-4de8-8ff3-2c8cac13cb2e -->

Kore builds the support only if you ask, with `make PGSQL=1` for Kore itself. Then register the database once, when your module loads:

```c
#include <kore/kore.h>
#include <kore/http.h>
#include <kore/pgsql.h>

int init(int state) {
    if (state == KORE_MODULE_LOAD)
        kore_pgsql_register("mamaput", getenv("DATABASE_URL"));
    return KORE_RESULT_OK;
}
```

`"mamaput"` is now the name you'll ask for. Kore opens connections as they're needed and reuses them, up to `pgsql_conn_max` in each worker.

## The last plate with kore_pgsql
<!-- bite: c9d04748-f217-4469-be2a-2664ce93e422 -->

```c
struct kore_pgsql sql;
int status = 500;

kore_pgsql_init(&sql);
if (!kore_pgsql_setup(&sql, "mamaput", KORE_PGSQL_SYNC) ||
    !kore_pgsql_query_params(&sql,
        "UPDATE dishes SET portions_left = portions_left - $1::int "
        " WHERE id = $2::bigint AND available AND portions_left >= $1::int "
        "RETURNING price_naira",
        0, 2,
        KORE_PGSQL_PARAM_TEXT(qty), KORE_PGSQL_PARAM_TEXT(dish_id))) {
    kore_pgsql_logerror(&sql);
} else if (kore_pgsql_ntuples(&sql) == 0) {
    status = 422;
} else {
    price = kore_strtonum(kore_pgsql_getvalue(&sql, 0, 0), 10, 1, INT_MAX, &err);
    status = 201;
}
kore_pgsql_cleanup(&sql);
http_response(req, status, NULL, 0);
```

The `0` asks for text answers and the `2` counts the parameters. The check and the change are one statement, so no other worker can slip in between. `kore_pgsql_cleanup` runs whatever happened.

## Seeing what Kore gives you
<!-- bite: 3f7b8435-f841-460d-9973-abdf22f22102 -->

![Kore's pgsql layer sits between your handler and libpq: Kore looks after connections, waiting and errors, while you write the SQL and convert each value, and no ORM sits on top](../../../images/orm-kore-layers.svg)

Compared with plain libpq, the connection pool and the waiting are done for you. Those are the parts that are hardest to get right. An ORM would have taken over the other two.

## Worked example: trace two orders
<!-- bite: a8c7e62e-f330-4c57-98b4-547ce20e3a4f -->

**What we know.** $4$ portions of ewa agoyin are left, at ₦$700$. Chidi orders $3$. Then Halima orders $2$.

**Unknown.** What does each query return, and what does each customer pay?

**Chidi.** The guard asks $4 \ge 3$, which is true:

$$
\begin{aligned}
\text{left} &= 4 - 3 = 1 \\
\text{rows} &= 1 \\
\text{total} &= 3 \times 700 = 2100
\end{aligned}
$$

**Halima.** The guard asks $1 \ge 2$, which is false. `kore_pgsql_query_params` still succeeds, `kore_pgsql_ntuples` gives $0$, and $1$ portion stays in the pot.

**In words.** Chidi pays ₦$2{,}100$. Halima gets a 422, and can still order the last $1$. Neither query *failed*. The number of rows carries the answer, not the return value.

## Seeing the trace
<!-- bite: c6ccb95a-d26e-4055-885a-3dc16d6d3776 -->

![Two orders against 4 portions: Chidi's 3 passes the guard, returns 1 row and leaves 1 portion, and Halima's 2 fails the guard, returns 0 rows and still leaves 1](../../../images/orm-kore-trace.svg)

## When the worker shouldn't wait
<!-- bite: 9e56b301-8a6d-4088-95f9-870543b0d704 -->

`KORE_PGSQL_SYNC` stops the worker until Postgres answers. Everyone else on that worker waits too. For a short query on a quiet site that's acceptable, and much simpler.

The asynchronous way ties the query to the request:

```c
kore_pgsql_init(&sql);
kore_pgsql_bind_request(&sql, req);
kore_pgsql_setup(&sql, "mamaput", KORE_PGSQL_ASYNC);
```

You keep `sql` in the request's own state, send the query, and return `HTTP_STATE_RETRY`. Kore serves other people and calls you back when something has arrived.

## The states of an asynchronous query
<!-- bite: 0ee249f9-00cf-481c-9ae9-9f5782725f4f -->

Each time Kore calls you back, look at `sql.state`:

1. **`KORE_PGSQL_STATE_WAIT`**: nothing yet. Return `HTTP_STATE_RETRY`.
2. **`KORE_PGSQL_STATE_RESULT`**: rows are here. Read them, then call `kore_pgsql_continue`.
3. **`KORE_PGSQL_STATE_COMPLETE`**: the query is finished. Answer the customer.
4. **`KORE_PGSQL_STATE_ERROR`**: log it, and answer 500.
5. **Anything else**: call `kore_pgsql_continue`, or the query never moves on.

Notice the order. The rows come *before* "complete", so copy the price when you see `RESULT`. An ORM in another language hides all this behind the word `await`. In Kore you write it once as a small state machine, and reuse it.

## What you gain and what you miss
<!-- bite: d9ce64cb-4a17-4db3-92ca-51c76555c6ff -->

**You gain** control. Every query is in your source, the pool is taken care of, and Kore's workers run with few privileges.

**You miss:**

1. Reading rows into structs. You convert each column by hand.
2. Any check on your SQL before it runs. A misspelt column shows up in the log, so test every query once.
3. Relations. Orders with dish names is a join you write yourself.

If those three fill most of your week, the honest move is a different language for that service.

## When to choose what
<!-- bite: e1166f6d-f077-4d1b-9409-5dd51fbb2d4d -->

**Synchronous `kore_pgsql`** for admin pages and first versions. Mama Put starts here.

**Asynchronous `kore_pgsql`** for the routes that customers use at lunchtime.

**Plain libpq** only for something Kore doesn't cover. You'd lose the pool, and a waiting call would stop the worker.

## Common mistakes
<!-- bite: 53bdd475-8068-4a13-8aac-7fdc85c9b6f7 -->

1. **An early `return` that skips `kore_pgsql_cleanup`.** The connection never goes back. After `pgsql_conn_max` of those, that worker can't query at all.
2. **Taking `KORE_RESULT_OK` to mean "the plate is yours".** It means the query ran. Count the rows.
3. **Formatting values into the SQL.** Use `$1` with `KORE_PGSQL_PARAM_TEXT`.
4. **Forgetting to copy.** `kore_pgsql_getvalue` points into the result, and the cleanup frees it.

## Check your understanding
<!-- bite: 526b7738-498e-4637-95b8-9302d5f10c51 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8e24b78e" -->
   Which job does Kore's pgsql API do for you?

   - [ ] Writing the SQL
   - [ ] Filling your structs
   - [x] Keeping and reusing connections
   - [ ] Checking column names while you build

   <details><summary>Answer</summary>

   It manages connections and waiting. The SQL and the conversions are yours, so it's a client and not an ORM.

   </details>

2. <!-- q: exact id="5cd12856" answer="2" -->
   $9$ bottles of zobo are left. Orders for $5$, $6$ and $2$ arrive in that order, each through a guarded update. How many bottles are left at the end?

   <details><summary>Answer</summary>

   $9 \ge 5$: $9 - 5 = 4$ left. $4 \ge 6$ is false: still $4$. $4 \ge 2$: $4 - 2 = \mathbf{2}$ left.

   </details>

3. <!-- q: mcq id="4ae37f77" -->
   A guarded update runs through `kore_pgsql_query_params`. It returns `KORE_RESULT_OK`, and `kore_pgsql_ntuples` gives $0$. What do you answer?

   - [ ] 201
   - [x] 422
   - [ ] 500
   - [ ] 404 for the whole site

   <details><summary>Answer</summary>

   The query ran and the guard refused it. That's a normal "not enough left".

   </details>

4. <!-- q: gap id="be0e17fd" answers="kore_pgsql_cleanup" -->
   Whatever happens to the query, ___ must run, or the connection is never given back.

   <details><summary>Answer</summary>

   `kore_pgsql_cleanup`. One exit point at the end of the handler is the easiest way to be sure of it.

   </details>

5. <!-- q: open id="978680e3" -->
   Why must you read the price at `KORE_PGSQL_STATE_RESULT` and not wait for `KORE_PGSQL_STATE_COMPLETE`?

   <details><summary>Answer</summary>

   The rows are available in the result state. Once you call `kore_pgsql_continue`, Kore moves on and that result is no longer yours to read. "Complete" only tells you that nothing more is coming, so by then the price must already be copied into your own state.

   </details>

## Practice
<!-- bite: 800bd5cf-b48f-43da-ae71-557ff4aa91c6 -->

1. Write the synchronous handler with a single exit that always cleans up.
2. Trace these on paper: $7$ portions left, then orders for $4$, $4$ and $3$.
3. Draw the five states as boxes, and mark the one where you copy the price.

**Done when** your handler has one `kore_pgsql_cleanup` that every path reaches, and your trace ends with $0$ portions and one refused customer.

## Before moving on
<!-- bite: d5dfe4af-1048-4307-95db-5b9a86fd47ba -->

You know what Kore does for you and what it leaves in your hands, and you read a guard's answer by counting rows. An order still needs a second statement, tied to the first.

**Next:** [[backend/frameworks/kore/02-the-core-backend/015-transactions-and-isolation-1|015 — Transactions and Isolation 1]].

## Related
<!-- bite: 0f471c43-e87c-403d-8cd7-9d9da24c6d25 -->

- [[backend/frameworks/c-sockets/02-the-core-backend/017-do-you-need-an-orm|The same question with raw sockets]] — libpq with nothing on top
- [[backend/frameworks/ulfius/02-the-core-backend/014-do-you-need-an-orm|The same question in Ulfius]] — a C library that writes simple SQL
- [[backend/frameworks/c-sockets/02-the-core-backend/006-parsing-http-safely|Parsing HTTP Safely]] — why Kore's workers have so few privileges
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]

## About this lesson
<!-- bite: 01bfe2f6-f490-4bbc-bc42-957a98e7cca9 -->

- **Not run yet:** written on 2026-12-22 from Kore's `pgsql.h`, `pgsql.c` and its two pgsql examples. Build Kore with `PGSQL=1`, and check the sync handler for both orders, the state order, and what happens when `kore_pgsql_cleanup` is skipped. The trace is asserted in `scripts/diagrams/backend_orm.py`.
- **Level:** Intermediate. Lesson 014 of [[backend/frameworks/kore/index|Kore]]. Covers the pgsql API, guards read by row count, synchronous and asynchronous queries, and the query states.
