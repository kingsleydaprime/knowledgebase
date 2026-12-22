---
id: bb6232ac-342d-49f5-8e79-62beea609da4
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 0f155ecb-abae-4995-9ad4-942a85f1992c -->

You should be able to register a civetweb handler, and to read an SQL `UPDATE`. You should also know what a thread is, because civetweb runs your handlers on several at once.

After this lesson you will be able to:

1. Say what a C program uses in place of an ORM.
2. Write the last-plate query with libpq and with ecpg, and compare them.
3. Give each civetweb worker its own database connection.
4. Work out how many copies of your server Postgres can hold.
5. Decide when a device should talk to Postgres at all.

## What an ORM is
<!-- bite: ab47809a-780a-41a4-8f9e-fad7d9dc021b -->

civetweb adds a small web server to a C program. If that program needs a database, what writes the SQL?

You do. C has no mainstream ORM. A compiled C program doesn't know its own field names, so a library can't match them to columns. What you can choose is how the SQL sits in your code: as a string handed to **libpq**, or as SQL written directly in the C file with **ecpg**. Both come with PostgreSQL.

## Think of it like this
<!-- bite: 05fab758-42a4-4a2d-9390-4e60f52be8dd -->

You need a letter from the bank. With libpq you write the whole letter yourself, put it in an envelope, and open the reply yourself. With ecpg you fill in the blanks on the bank's own form: name here, amount here. The answer comes back in the box where you expect it.

An ORM would be a clerk who writes the letter for you. This bank has no clerk.

**Where the picture stops working:** a form is checked by a person at the counter. ecpg checks that the SQL reads properly, but not that your table has that column. You learn that when it runs.

## Terms used in this lesson
<!-- bite: a0fc1d33-b843-4d7c-8083-903946fbf324 -->

1. **libpq**: This is PostgreSQL's C library. You pass it SQL as text.
2. **ecpg**: This is PostgreSQL's preprocessor for C. It turns `EXEC SQL` lines into ordinary C.
3. **Host variable**: This is a C variable used inside `EXEC SQL`, with a colon in front, such as `:price`.
4. **Worker thread**: This is one of the threads civetweb uses to run your handlers. `num_threads` sets how many.
5. **`sqlca`**: This is the struct where ecpg leaves the outcome of the last statement.

## The last plate with libpq
<!-- bite: 06ce25b7-56fa-45b5-b33f-e731e36ee069 -->

```c
char id[24], qty[12];
snprintf(id, sizeof id, "%lld", dish_id);
snprintf(qty, sizeof qty, "%d", quantity);
const char *params[] = { qty, id };

PGresult *res = PQexecParams(db,
    "UPDATE dishes SET portions_left = portions_left - $1::int "
    " WHERE id = $2::bigint AND available AND portions_left >= $1::int "
    "RETURNING price_naira",
    2, NULL, params, NULL, NULL, 0);

int found = PQresultStatus(res) == PGRES_TUPLES_OK && PQntuples(res) == 1;
int price = found ? atoi(PQgetvalue(res, 0, 0)) : 0;
int failed = PQresultStatus(res) != PGRES_TUPLES_OK;
PQclear(res);
```

One statement checks and takes, so two worker threads can't sell the same plate. `failed` is a broken query. Not failed and not found means not enough was left.

## The last plate with ecpg
<!-- bite: 5cc222ac-4cc3-46f2-8d38-da9721588a29 -->

The same query, in a file called `dishes.pgc`:

```c
EXEC SQL BEGIN DECLARE SECTION;
long long dish_id;
int quantity;
int price;
EXEC SQL END DECLARE SECTION;

EXEC SQL UPDATE dishes SET portions_left = portions_left - :quantity
          WHERE id = :dish_id AND available AND portions_left >= :quantity
         RETURNING price_naira INTO :price;

if (sqlca.sqlcode == ECPG_NOT_FOUND) {
    /* not enough left */
} else if (sqlca.sqlcode < 0) {
    /* the query failed */
} else {
    EXEC SQL COMMIT;
}
```

## Reading the ecpg version
<!-- bite: 0bc411cd-a61b-4cd7-8453-0e13e6396888 -->

The ecpg query has no `snprintf` calls, no array of strings and no `atoi`. The number lands in `price`.

Look at the `COMMIT`. ecpg opens a transaction for you and leaves it open, so without that line the plate goes back in the pot when the connection closes.

## Building with ecpg
<!-- bite: 0069f88b-a031-4f21-b741-cdf58a4088b7 -->

The extra step is small:

```bash
ecpg -o dishes.c dishes.pgc
cc -o server main.c dishes.c civetweb.c \
   -I"$(pg_config --includedir)" -L"$(pg_config --libdir)" \
   -lecpg -lpq -lpthread -ldl
```

`dishes.c` is generated, so keep it out of git. Your editor may underline `EXEC SQL` in red, because to a C editor it isn't C.

## Seeing the choices
<!-- bite: ab29dba1-8ff0-4901-8b9d-2ea81a949d30 -->

![Two ways to reach Postgres from civetweb, both with SQL you write: libpq, where values go in and out as text, and ecpg, where a preprocessor links SQL to C variables, with a dashed box for an ORM, which C has no mainstream one of](../../../images/orm-civetweb-choices.svg)

## One connection for each worker
<!-- bite: 42d9552f-c830-44e4-a96b-7877d9a2f71b -->

A `PGconn` may be used by one thread at a time, and civetweb runs handlers on many. civetweb has a neat place to solve this: `init_thread` runs when each thread starts, and whatever it returns stays with that thread.

```c
static void *open_db(const struct mg_context *ctx, int thread_type) {
    (void)ctx;
    if (thread_type != 1) return NULL;          /* 1 = worker thread */
    return PQconnectdb(getenv("DATABASE_URL"));
}

static void close_db(const struct mg_context *ctx, int type, void *db) {
    (void)ctx; (void)type;
    if (db) PQfinish(db);
}

struct mg_callbacks callbacks = {0};
callbacks.init_thread = open_db;
callbacks.exit_thread = close_db;
```

In a handler, `PGconn *db = mg_get_thread_pointer(conn);` gives you this thread's own connection. No lock is needed. Check `PQstatus(db) == CONNECTION_OK` before you use it, and call `PQreset(db)` if it has dropped.

## Worked example: how many copies fit?
<!-- bite: c2a40f09-06c1-4827-b802-71f9a378a1dc -->

**What we know.** `num_threads` is $10$, so each server opens $10$ connections. Postgres allows $100$ by default and keeps $3$ for administrators.

**Unknown.** How many copies of the server can run?

$$
\begin{aligned}
\text{available} &= 100 - 3 = 97 \\
97 \div 10 &= 9.7
\end{aligned}
$$

**In words.** $9$ copies fit. The tenth would get $7$ of its connections, and its last $3$ workers would fail on every query.

No ORM would have changed this number. It comes from threads and copies. If you need more copies, put a pooler such as PgBouncer in front of Postgres, or let fewer threads share a pool.

## Seeing the connections
<!-- bite: 818fd01f-855c-4b06-8a8f-df0e9d726f3b -->

![Each civetweb server opens 10 connections, one per worker thread, so 9 servers use 90 of the 97 connections Postgres has available, and a tenth would need 100](../../../images/orm-civetweb-connections.svg)

## Should the device talk to Postgres?
<!-- bite: 5a7a6c0e-813f-4416-80e9-02515d2f7f73 -->

civetweb often runs on a device: a till, a router, a sensor box. Think before giving a device a database password. Anyone who opens the box has it.

For data that belongs to the device, **SQLite** fits better. It's one C file, like civetweb itself, and there's no server and no password. Even the guarded `UPDATE … RETURNING` works there. For shared data, let the device call an API over HTTPS, and let the API talk to Postgres.

Use libpq or ecpg here when your civetweb program is the server.

## When to choose which
<!-- bite: 26572bcf-b229-4d89-b8ab-5a79c9fdeaed -->

**Choose libpq when** queries are few or built at run time, or when you want nothing extra in the build.

**Choose ecpg when** you have many fixed queries and the text conversions are wearing you out.

**Choose another language when** the program is mostly tables. No C tool removes that work, it only tidies it.

Mama Put uses libpq. It has a handful of queries, and the build stays at one command.

## Common mistakes
<!-- bite: 69322d5b-9a74-455c-9482-0fc519fdad40 -->

1. **One global `PGconn`.** It works with one tester and breaks with two customers.
2. **Forgetting `EXEC SQL COMMIT`.** The plates look taken inside the program and nowhere else.
3. **Treating "not found" as an error.** In ecpg it's `ECPG_NOT_FOUND`, a positive $100$. Errors are negative.
4. **Raising `num_threads` to go faster.** Every thread is also a connection. Do the sum first.

## Check your understanding
<!-- bite: 51bf5cb3-ea4c-476b-b484-8a7008d974e6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0de55d21" -->
   What does ecpg remove from your code?

   - [ ] The SQL
   - [x] The conversions between text and C variables
   - [ ] The need for a database
   - [ ] The transaction

   <details><summary>Answer</summary>

   You still write every query. ecpg writes the code that carries values between the query and your variables.

   </details>

2. <!-- q: exact id="ec0fbfe2" answer="4" -->
   A server runs with `num_threads` set to $20$ and one connection per worker. Postgres has $97$ connections available. How many full copies fit?

   <details><summary>Answer</summary>

   $97 \div 20 = 4.85$, so $\mathbf{4}$ copies fit, using $80$.

   </details>

3. <!-- q: mcq id="08cac0a7" -->
   After an ecpg update with a guard, `sqlca.sqlcode` is $100$. What happened?

   - [ ] $100$ rows changed
   - [ ] The connection dropped
   - [x] No row matched the guard
   - [ ] The transaction was committed

   <details><summary>Answer</summary>

   $100$ is `ECPG_NOT_FOUND`. The statement was fine and matched nothing, so there isn't enough left.

   </details>

4. <!-- q: gap id="2befda71" answers="thread" -->
   A `PGconn` can be used by only one ___ at a time, so each civetweb worker gets its own.

   <details><summary>Answer</summary>

   Thread. `init_thread` opens the connection and `mg_get_thread_pointer` hands it to your handler.

   </details>

5. <!-- q: open id="693c1919" -->
   A company sells $500$ smart tills that run civetweb. Someone suggests each till should connect straight to the company's Postgres. What do you say?

   <details><summary>Answer</summary>

   No. Every till would hold a database password that anyone with the till can read, and $500$ tills with several workers each would need far more connections than Postgres allows. Let each till keep its own data in SQLite and send sales to an API over HTTPS. The API checks who is calling and shares a few connections.

   </details>

## Practice
<!-- bite: 7634ad57-e5a0-4d0c-80af-2ac8d88c44c0 -->

1. Write `init_thread`, `exit_thread` and a handler that takes one plate, using libpq.
2. Rewrite the query in ecpg, and count the lines that disappeared.
3. Choose `num_threads` so that $6$ copies fit in $97$ connections.

**Done when** no two threads can share a connection, your ecpg version commits, and you chose $16$ or fewer.

## Before moving on
<!-- bite: 6b4b3d58-fa10-4219-bd57-b22fda69acdc -->

You can write the query two ways and give every worker its own connection. You've also seen ecpg open a transaction on its own. It's time to use transactions on purpose.

**Next:** [[backend/frameworks/civetweb/02-the-core-backend/015-transactions-and-isolation-1|015 — Transactions and Isolation 1]].

## Related
<!-- bite: 4fe50fb8-183f-420b-88b7-352ad3fe84e9 -->

- [[backend/frameworks/c-sockets/02-the-core-backend/017-do-you-need-an-orm|The same question with raw sockets]] — why a C library can't see inside your struct
- [[backend/frameworks/libmicrohttpd/02-the-core-backend/014-do-you-need-an-orm|The same question in libmicrohttpd]] — writing your own small query helper
- [[databases/index|Databases]] — SQL from the beginning
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]

## About this lesson
<!-- bite: 8a3333ca-d426-46fe-985f-1b261a6d0ace -->

- **Not run yet:** written on 2026-12-22 from `civetweb.h` and the PostgreSQL 19 libpq and ecpg docs. Check that `RETURNING … INTO` compiles under ecpg, and that `sqlcode` is $100$ when sold out. The connection sum is asserted in `scripts/diagrams/backend_orm.py`.
- **Level:** Intermediate. Lesson 014 of [[backend/frameworks/civetweb/index|civetweb]]. Covers libpq and ecpg, one connection per worker, connection limits, and SQLite on devices.
