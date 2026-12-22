---
id: 3be632ed-b3bc-48ff-9b72-d6e3bef62d80
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 66d6dadf-b0e5-428f-a9cc-970e0201bfb4 -->

You should be able to answer a request from a libmicrohttpd handler, and be comfortable with pointers and `free`. You should be able to read an SQL `UPDATE` with a `WHERE`.

After this lesson you will be able to:

1. Say what fills the place of an ORM in a C program.
2. Explain, with an example, why SQL is never built with `snprintf`.
3. Take the last plate through a small helper of your own.
4. Work out when a helper has paid for itself.
5. Know where to stop, before you've written an ORM by accident.

## What an ORM is
<!-- bite: 70d85055-f13c-4ec7-963a-1e4a756c4b40 -->

libmicrohttpd hands you a URL and a method, and leaves the rest to you. The database is the same. C has no mainstream ORM: nothing will take a struct and work out the SQL.

What you have is **libpq**, PostgreSQL's C library. It sends the SQL you write and gives back text. It's complete, and it's wordy. Every query repeats the same checks, so after three or four of them you'll want something shorter.

That's where most C programs settle: libpq, plus a few small functions of their own.

## Think of it like this
<!-- bite: 6ec1b7e2-3407-4556-96ee-4f71d9fe4889 -->

A bukateria measures rice with a tin cup. Nobody bought a rice-measuring machine. Somebody cut an old milk tin to the right size once, and now every plate is quick and every plate is equal.

An ORM is the machine. libpq is the sack of rice. The helper you'll write is the tin cup: small, made here, and right for your plates.

**Where the picture stops working:** one tin measures only one size, and that's fine for rice. Queries come in several shapes, and the temptation is to keep cutting cleverer tins. Stop at three.

## Terms used in this lesson
<!-- bite: 71ea5105-82a7-4540-bf3f-512c34326bb2 -->

1. **libpq**: This is the C library that comes with PostgreSQL.
2. **Placeholder**: This is `$1`, `$2` and so on in the SQL, standing for a value sent separately.
3. **SQL injection**: This is what happens when a customer's text becomes part of your SQL and changes what it does.
4. **Helper**: This is a small function of your own that hides repeated steps.
5. **Guard**: This is the condition in a `WHERE` that makes an update do nothing when your rule is broken.

## Why never snprintf
<!-- bite: 1af8107a-4487-44c3-b605-c1c29cfa4f3e -->

libmicrohttpd gives you a query value as a plain string, exactly as the customer typed it. This looks harmless:

```c
const char *id = MHD_lookup_connection_value(conn, MHD_GET_ARGUMENT_KIND, "id");
snprintf(sql, sizeof sql, "DELETE FROM dishes WHERE id = %s", id);   /* never */
```

Send `?id=4` and it deletes dish $4$. Now send `?id=4 OR true`:

```sql
DELETE FROM dishes WHERE id = 4 OR true
```

Every dish is gone. With a placeholder, that same text arrives as a *value*. Postgres tries to read `4 OR true` as a number, can't, and returns an error. Nothing is deleted.

So the first job of any helper is to make the safe way the short way.

## The last plate, written in full
<!-- bite: 3e06607a-38b3-4bfa-ac59-02e5d97dc07d -->

Here's the query that matters most, straight through libpq:

```c
const char *vals[] = { qty_text, id_text };
PGresult *res = PQexecParams(db,
    "UPDATE dishes SET portions_left = portions_left - $1::int "
    " WHERE id = $2::bigint AND available AND portions_left >= $1::int "
    "RETURNING price_naira",
    2, NULL, vals, NULL, NULL, 0);
if (PQresultStatus(res) != PGRES_TUPLES_OK) {
    fprintf(stderr, "db: %s", PQerrorMessage(db));
    PQclear(res);
    return DB_ERROR;
}
if (PQntuples(res) == 0) {
    PQclear(res);
    return DB_NONE;
}
price = atoi(PQgetvalue(res, 0, 0));
PQclear(res);
```

The guard and the change are one statement, so one plate can't be sold twice. But look at how little of this is about plates. The rest will be in every query you ever write.

## The helper
<!-- bite: 960b92ac-6b20-4593-adb3-482ebbc42353 -->

Many queries want one number back. Write that once:

```c
enum db_status { DB_OK, DB_NONE, DB_ERROR };

enum db_status db_one_int(PGconn *db, int *out, const char *sql,
                          int n, const char *const *vals) {
    PGresult *res = PQexecParams(db, sql, n, NULL, vals, NULL, NULL, 0);
    enum db_status st;
    if (PQresultStatus(res) != PGRES_TUPLES_OK) {
        fprintf(stderr, "db: %s", PQerrorMessage(db));
        st = DB_ERROR;
    } else if (PQntuples(res) == 0) {
        st = DB_NONE;
    } else {
        *out = atoi(PQgetvalue(res, 0, 0));
        st = DB_OK;
    }
    PQclear(res);
    return st;
}
```

There's one `PQclear`, and every path reaches it. Nobody can forget it again.

## The last plate, through the helper
<!-- bite: f627e92d-b052-4a4a-8fe9-b4026b769002 -->

```c
int price;
const char *vals[] = { qty_text, id_text };
switch (db_one_int(db, &price, TAKE_PORTIONS, 2, vals)) {
case DB_OK:    return answer_order(conn, price, quantity);
case DB_NONE:  return answer_text(conn, 422, "not enough left\n");
case DB_ERROR: break;
}
return answer_text(conn, 500, "something went wrong\n");
```

Here `TAKE_PORTIONS` is the same SQL, in a constant. `answer_text` is another helper, wrapping the three `MHD_…response` calls you'd otherwise repeat.

What's left is the business: yes, no, or broken.

## Seeing where the helper sits
<!-- bite: 85a23410-e318-4fe5-999c-922395ffa8c7 -->

![A libmicrohttpd handler calls your own db_one_int helper, which calls libpq, which reaches Postgres, with your SQL passed through unchanged, and no ORM anywhere in the path](../../../images/orm-lmhd-helper.svg)

The SQL goes through untouched. The helper never writes any, and that's the line between a helper and an ORM.

## Worked example: when does the helper pay?
<!-- bite: 079771c4-af86-48c5-9a8a-8eb61afb1066 -->

**What we know.** Without the helper, each query needs about $12$ lines of checking. The helper itself is $20$ lines, and each query that uses it needs $2$. Mama Put has $7$ such queries.

**Unknown.** How many lines are saved, and from which query is it worth it?

$$
\begin{aligned}
\text{without} &= 7 \times 12 = 84 \\
\text{with} &= 20 + 7 \times 2 = 34 \\
\text{saved} &= 84 - 34 = 50
\end{aligned}
$$

It breaks even where the two are equal:

$$
\begin{aligned}
12n &= 20 + 2n \\
10n &= 20 \\
n &= 2
\end{aligned}
$$

**In words.** At $2$ queries it's a draw, and from the third it pays. The lines are the smaller win. The bigger one is that the error check and the `PQclear` exist in one place, correct once.

## Seeing the saving
<!-- bite: d666c4c4-b90c-4339-be1f-12ccb38559a2 -->

![Lines of checking code for 7 queries: 84 when each query repeats 12 lines, and 34 with a 20-line helper and 2 lines per query, a saving of 50](../../../images/orm-lmhd-lines.svg)

## Know when to stop
<!-- bite: a907e006-c753-4f03-8a26-27d67fa47f61 -->

Three helpers cover most programs: one number, one row, many rows with a callback. Then come the tempting ideas:

1. A function that builds the `WHERE` from a list of conditions.
2. A table of structs, columns and offsets, so one function can fill any struct.
3. A cache of objects you've already loaded.

Each is a step towards an ORM that only your team knows, with no documentation, written in a language that doesn't help. If you need the second idea, look at **ecpg** first. It comes with PostgreSQL and links SQL to C variables for you.

## Threads and connections
<!-- bite: 236fff41-f031-404f-8ad5-8d4fdd31efdf -->

Your handler may run on several threads. With `MHD_OPTION_THREAD_POOL_SIZE`, give each thread its own `PGconn`, for example in a `_Thread_local` variable, because one connection can't serve two threads at once.

If you run libmicrohttpd inside your own event loop instead, a helper that waits for Postgres stops the whole loop. Then you need libpq's non-blocking calls, together with `MHD_suspend_connection` to park the customer while you wait.

## When to choose what
<!-- bite: 838409f8-5f9b-4719-b634-c74961e778dd -->

**Plain libpq** for one or two queries.

**libpq with helpers** from the third query on. Mama Put is here.

**ecpg** when there are many fixed queries with many columns.

**A different language** when tables are most of the job. libmicrohttpd is at its best adding a small HTTP door to a C program that already has another purpose.

## Common mistakes
<!-- bite: 88e6d9a2-7798-4a6f-aa65-230d5ff23197 -->

1. **A helper that takes finished SQL.** `db_run(db, sql)` invites `snprintf`. Make the values a separate argument, so that the safe way is the only way.
2. **Merging "none" and "error" into one `-1`.** The customer needs a 422 for one and a 500 for the other.
3. **Returning `PQgetvalue`'s pointer from a helper.** `PQclear` has already freed it. Copy it out with `strdup`.
4. **`atoi` on a column that can be NULL.** It quietly gives $0$. Check `PQgetisnull`.

## Check your understanding
<!-- bite: 05aa6c70-cedb-4a9a-b6c2-88dcb426bc20 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ace18933" -->
   A handler builds `SELECT * FROM users WHERE id = %s` with `snprintf` from the URL. A visitor sends `7 OR true`. What comes back?

   - [ ] User $7$ only
   - [x] Every user
   - [ ] An error, because `true` isn't a number
   - [ ] Nothing

   <details><summary>Answer</summary>

   The text became part of the SQL, and `id = 7 OR true` is true for every row. With `$1` it would have been a bad number, and an error.

   </details>

2. <!-- q: exact id="6ae4c7ef" answer="55" -->
   A helper is $25$ lines long. It replaces $13$ lines of checking per query with $3$. How many lines are saved over $8$ queries?

   <details><summary>Answer</summary>

   Without: $8 \times 13 = 104$. With: $25 + 8 \times 3 = 49$. Saved: $104 - 49 = \mathbf{55}$.

   </details>

3. <!-- q: mcq id="1fb5665b" -->
   What separates a query helper from an ORM?

   - [ ] A helper is shorter
   - [x] A helper sends SQL you wrote, and an ORM writes it
   - [ ] A helper can't use placeholders
   - [ ] An ORM never uses libpq

   <details><summary>Answer</summary>

   Who writes the SQL. When your helper starts building `WHERE` clauses, it has begun to cross that line.

   </details>

4. <!-- q: gap id="55b28dfe" answers="422;500" -->
   When the guard refuses, the customer gets status ___, and when the database fails they get ___.

   <details><summary>Answer</summary>

   422 and 500. That's why the helper keeps `DB_NONE` and `DB_ERROR` apart.

   </details>

5. <!-- q: open id="1ba787d3" -->
   A colleague has started a function that fills any struct from any row, using a table of column names and offsets. What would you ask them?

   <details><summary>Answer</summary>

   How many tables is it for? With three or four, writing the reads by hand is shorter and any C programmer can follow it. With many, does ecpg already do this, and is C the right language for this part at all? The function would need care with NULLs, types and memory, and the team would have to maintain it for ever.

   </details>

## Practice
<!-- bite: 32e0931c-6977-4312-a156-82eab18d8749 -->

1. Write `db_one_int`, then take one plate with it.
2. Write a second helper for statements that return no rows, reporting how many changed. `PQcmdTuples` gives that number as text.
3. Find every `snprintf` in your code that touches SQL.

**Done when** both helpers have exactly one `PQclear`, and the only `snprintf` calls near SQL are turning numbers into parameter text.

## Before moving on
<!-- bite: 1e51154b-f3a8-434e-9954-c09bcebcf2c1 -->

You've built the useful tenth of an ORM and left the rest alone. Each helper call is one statement, though, and an order needs two that can't be separated.

**Next:** [[backend/frameworks/libmicrohttpd/02-the-core-backend/015-transactions-and-isolation-1|015 — Transactions and Isolation 1]].

## Related
<!-- bite: b73141d2-008d-4ba8-a55d-1994f095e344 -->

- [[backend/frameworks/civetweb/02-the-core-backend/014-do-you-need-an-orm|The same question in civetweb]] — ecpg, and one connection per worker
- [[backend/frameworks/c-sockets/02-the-core-backend/017-do-you-need-an-orm|The same question with raw sockets]] — why C can't have a simple ORM
- [[languages/04-c/08-memory-management|C: Memory Management]] — who frees what
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]

## About this lesson
<!-- bite: 98da30d5-b5c0-4a40-a415-16846a98b51e -->

- **Not run yet:** written on 2026-12-22 from the libmicrohttpd manual and the PostgreSQL 19 libpq docs. Run both injection requests against a scratch database, and check the three helper results under AddressSanitizer. The line counts are estimates, and their sums are asserted in `scripts/diagrams/backend_orm.py`.
- **Level:** Intermediate. Lesson 014 of [[backend/frameworks/libmicrohttpd/index|libmicrohttpd]]. Covers libpq, injection, a query helper and when it pays, and where to stop.
