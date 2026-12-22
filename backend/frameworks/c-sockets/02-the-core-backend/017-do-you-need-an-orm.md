---
id: b09c89f7-c4a0-4d90-a30e-eb01e1d0617b
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: a791b3b6-cab4-44b9-ae21-3c17cb8b46c1 -->

You should be able to handle strings, structs and `malloc` in C, and to read an SQL `UPDATE`. [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] in Express explains the last-plate race in detail. The language is different, but the SQL is the same.

After this lesson you will be able to:

1. Explain why C has no ORM that people commonly use.
2. Send a query with parameters through libpq, and read the answer safely.
3. Take the last plate from C.
4. Count the conversion code you're signing up for.
5. Use a field list to stop two copies of a struct from drifting apart.

## What an ORM is
<!-- bite: 363b0162-c0e1-4e42-8201-66ce15cbca53 -->

Other languages ask "which ORM?". In C the answer is short: there isn't a mainstream one. You use **libpq**, PostgreSQL's own C library. You write the SQL, and you turn every value from text into a C type yourself.

Why did nobody build a popular one? An ORM must know what's in your struct. In C, that knowledge is gone once the program is compiled. The compiler turns `dish.price_naira` into "$4$ bytes, at this distance from the start", and the name disappears. A library can't loop over fields that no longer have names.

## Think of it like this
<!-- bite: 40da3af5-29f8-4d06-9071-f8e0f8a30c3f -->

You want a wardrobe. In most towns you can buy one ready-made. In this town there's no furniture shop, only a very good timber yard. You measure, cut and join it yourself, or you don't have a wardrobe.

libpq is the timber yard. The wood is excellent, and it's the same wood that many of the ready-made wardrobes elsewhere are built from.

**Where the picture stops working:** a badly made wardrobe wobbles where you can see it. A wrong conversion in C can give a quiet wrong number, or read memory that isn't yours.

## Terms used in this lesson
<!-- bite: d0aa7771-32fb-4718-9580-3cde2821212e -->

1. **libpq**: This is the C library that comes with PostgreSQL. Many PostgreSQL libraries in other languages are built on it.
2. **`PGconn`**: This is one open connection to the database.
3. **`PGresult`**: This is the answer to one query. You must free it with `PQclear`.
4. **Parameter**: This is a value sent beside the SQL, marked `$1`, `$2` and so on. Postgres never reads it as SQL.
5. **X-macro**: This is a list written once as a macro, then expanded in several ways to write repeated code.

## The last plate with libpq
<!-- bite: 8266bd2a-80c6-40d6-bfc1-3b5c570a43f6 -->

Two customers, one plate. The query must check and take in one step:

```c
static const char *TAKE_PORTIONS =
    "UPDATE dishes SET portions_left = portions_left - $2::int "
    " WHERE id = $1::bigint AND available AND portions_left >= $2::int "
    "RETURNING price_naira";

char id_text[24], qty_text[12];
snprintf(id_text, sizeof id_text, "%lld", (long long)dish_id);
snprintf(qty_text, sizeof qty_text, "%d", quantity);
const char *values[] = { id_text, qty_text };

PGresult *res = PQexecParams(conn, TAKE_PORTIONS, 2,
                             NULL, values, NULL, NULL, 0);
```

`PQexecParams` sends the SQL and the values separately. That's why there's no quoting anywhere, and no injection. The `0` at the end asks for answers as text.

## Reading the answer
<!-- bite: d7cc6fec-3ba9-4e53-909d-d8c42c3e38c9 -->

There are three endings, and C won't remind you of any of them:

```c
int price = -1;
enum take_result out;

if (PQresultStatus(res) != PGRES_TUPLES_OK) {
    fprintf(stderr, "take portions: %s", PQerrorMessage(conn));
    out = TAKE_FAILED;
} else if (PQntuples(res) == 0) {
    out = TAKE_SOLD_OUT;
} else {
    price = (int)strtol(PQgetvalue(res, 0, 0), NULL, 10);
    out = TAKE_OK;
}
PQclear(res);
```

1. **It failed.** The database refused or went away. That's a 500.
2. **It worked and matched nothing.** The guard said no. That's a 422.
3. **It worked.** One row, holding the price from the moment the plate was taken.

`PQclear` runs on every path. After it, any pointer you got from `PQgetvalue` is dead, so convert or copy first.

## Seeing the journey of one value
<!-- bite: c6d1a4fc-db96-42bd-872f-56c92f2f7a75 -->

![The price travels from a Postgres integer to text in a PGresult, through PQgetvalue to a char pointer, through strtol to an int, and into a struct field, and in C you write every step after the first](../../../images/orm-csockets-value.svg)

In a language with an ORM, everything after the first box is done for you.

## Worked example: how much conversion code?
<!-- bite: f31e0fef-b3dc-438f-9e53-563e950385a1 -->

**What we know.** Mama Put has $3$ tables: `dishes` with $5$ columns, `orders` with $6$ and `customers` with $4$. Each column is converted once when you read it, and once when you write it.

**Unknown.** How many conversions do you write by hand?

$$
\begin{aligned}
\text{columns} &= 5 + 6 + 4 = 15 \\
\text{conversions} &= 15 \times 2 = 30
\end{aligned}
$$

**In words.** Thirty small pieces of code, each a chance to read column $3$ into the field meant for column $4$. The compiler won't notice, because to C they're all `char *`.

It's a real cost, and it has an end. For $3$ tables it's one boring afternoon. For $60$ tables it's a reason not to use C.

## One list instead of many
<!-- bite: 7e60ece4-9e78-4eb1-97d7-2231d161fc2d -->

C can't look inside a struct, but the preprocessor can write code from a list. Put the columns in one place:

```c
#define DISH_FIELDS(X)              \
    X(0, long long, id,            strtoll(v, NULL, 10))   \
    X(1, int,       price_naira,   (int)strtol(v, NULL, 10)) \
    X(2, int,       portions_left, (int)strtol(v, NULL, 10))

struct dish {
#define X(col, type, name, conv) type name;
    DISH_FIELDS(X)
#undef X
};

static void read_dish(const PGresult *res, int row, struct dish *d) {
    const char *v;
#define X(col, type, name, conv) v = PQgetvalue(res, row, col); d->name = conv;
    DISH_FIELDS(X)
#undef X
}
```

## What the list gives you
<!-- bite: 761bf6e4-5a43-4708-9c53-746ad9adc4e3 -->

The struct and the reader now come from one list, `DISH_FIELDS`, so they can't disagree. Add a line and both change. `SELECT` the columns in that same order.

This is the most useful piece of an ORM, in about fifteen lines. It's also hard to read the first time, and a debugger can't step through it nicely, so wait until the copying hurts.

## The one tool in the middle
<!-- bite: 77cdb7c1-c2fd-43a7-bd14-03a534e2b0b5 -->

PostgreSQL ships with **ecpg**, which lets you write SQL straight inside C:

```c
EXEC SQL UPDATE dishes SET portions_left = portions_left - :quantity
          WHERE id = :dish_id AND available AND portions_left >= :quantity
         RETURNING price_naira INTO :price;
```

A tool turns that into ordinary C before you compile. The value goes straight into your variable, with no `strtol`. You still write all the SQL, so it's not an ORM. [[backend/frameworks/civetweb/02-the-core-backend/014-do-you-need-an-orm|The civetweb lesson]] puts it to work.

## What you gain by having no ORM
<!-- bite: 3568ae15-debe-41ac-8042-e4a77702f5fe -->

It isn't all loss:

1. **You always know what was sent.** Every query is in your source.
2. **N+1 can't hide.** A query in a loop looks like a query in a loop.
3. **Nothing sits between you and a new Postgres feature.** If SQL can say it, libpq can send it.

And one honest warning. In your own event loop, `PQexecParams` blocks: every other connection waits until Postgres answers. libpq has a non-blocking set of calls, starting with `PQsendQueryParams`, that hands you a socket for `epoll`. Until you've written that, keep queries off the event-loop thread.

## When to stay, and when to leave C
<!-- bite: cabafe05-72db-49a3-a52b-f122dae8575c -->

**Stay with libpq when** the program is already C and needs a handful of queries.

**Add an X-macro or ecpg when** the same conversions keep repeating.

**Leave when** the work is mostly tables and forms. If you catch yourself designing an ORM in C, the project is telling you something. [[backend/frameworks/c-sockets/02-the-core-backend/004-when-not-to-use-c|When Not to Use C]] makes that case.

Mama Put on raw sockets uses libpq, because you're here to see how everything works.

## Common mistakes
<!-- bite: ba7c9ddc-0d3e-429d-9063-b786c86c51f8 -->

1. **`sprintf` to build SQL.** Injection and a possible buffer overflow in a single line. Use `PQexecParams`.
2. **Checking only the status.** `PGRES_TUPLES_OK` with no rows means sold out, not success.
3. **Using a value after `PQclear`.** The memory is gone, though it may look fine in testing.
4. **Forgetting NULL.** `PQgetvalue` gives an empty string for NULL, and `strtol` turns that into $0$. Ask `PQgetisnull` first.

## Check your understanding
<!-- bite: 5ae6d48a-4dc8-4b0b-a898-58ac51e2b1f3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="12669372" -->
   Why can't a C library loop over the fields of your struct while the program runs?

   - [ ] C structs can't hold more than one type
   - [x] Field names aren't kept in the compiled program
   - [ ] libpq forbids it
   - [ ] Structs are always on the stack

   <details><summary>Answer</summary>

   The compiler turns each name into a distance from the start of the struct. An ORM needs the names to match them with columns, and they're gone.

   </details>

2. <!-- q: exact id="f0c19c96" answer="36" -->
   A library app in C has $2$ tables, one with $7$ columns and one with $11$. Each column is converted once for reading and once for writing. How many conversions is that?

   <details><summary>Answer</summary>

   $7 + 11 = 18$ columns, and $18 \times 2 = \mathbf{36}$.

   </details>

3. <!-- q: mcq id="7e8bc6f4" -->
   A guarded `UPDATE … RETURNING` comes back with status `PGRES_TUPLES_OK`, and `PQntuples` gives $0$. What should the customer hear?

   - [ ] A 500, because the query failed
   - [x] A 422, because there isn't enough left
   - [ ] A 201, because the status is OK
   - [ ] Nothing, try the query again

   <details><summary>Answer</summary>

   The statement ran properly and matched no row. The guard did its job.

   </details>

4. <!-- q: gap id="923bd6b6" answers="PQclear" -->
   Every `PGresult` must be freed with ___, after you've copied out what you need.

   <details><summary>Answer</summary>

   `PQclear`. Pointers from `PQgetvalue` point inside the result, so they die with it.

   </details>

5. <!-- q: open id="d1dfb0fe" -->
   What does an X-macro give you that you'd otherwise want from an ORM, and what does it not give you?

   <details><summary>Answer</summary>

   It gives one list of columns that writes both the struct and the code that fills it, so the two can't drift apart. It doesn't write any SQL, doesn't know whether the columns exist in the database, and doesn't follow relations between tables.

   </details>

## Practice
<!-- bite: 3e21a415-85a6-45c2-844c-b758b27abeff -->

1. Write the last-plate function with three possible results, and check that each path reaches `PQclear`.
2. Add `available` to `DISH_FIELDS`. Postgres sends a boolean as the text `t` or `f`, so work out the conversion.
3. Count the conversions in your own tables.

**Done when** your function has one `PQclear` that every path reaches, and adding `available` changed exactly one list.

## Before moving on
<!-- bite: 3c299266-33da-4d80-a3c6-9ca3edb8275a -->

You can take the last plate in C, and you know the size of the job an ORM would have done. `PQexecParams` ran one statement on its own. An order needs two that stand or fall together.

**Next:** [[backend/frameworks/c-sockets/02-the-core-backend/018-transactions-and-isolation-1|018 — Transactions and Isolation 1]].

## Related
<!-- bite: 09f9ebd7-703d-4f0f-a261-df2ca1478972 -->

- [[languages/04-c/04-the-preprocessor|C: The Preprocessor]] — how a macro can write code
- [[backend/frameworks/c-sockets/02-the-core-backend/003-choosing-a-c-framework|003 — Choosing a C Framework]] — what else C leaves for you to build
- [[backend/frameworks/ulfius/02-the-core-backend/014-do-you-need-an-orm|The same question in Ulfius]] — Hoel, a small C library that writes simple SQL
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]

## About this lesson
<!-- bite: 0cb11aa8-18f1-4a01-9977-aa2064fc062f -->

- **Not run yet:** written on 2026-12-22 from the PostgreSQL 19 libpq and ecpg docs. Compile the snippets with `-Wall -Wextra`, run them under AddressSanitizer, and check all three results. The conversion count is asserted in `scripts/diagrams/backend_orm.py`.
- **Level:** Intermediate. Lesson 017 of [[backend/frameworks/c-sockets/index|C Sockets]]. Covers libpq, why C has no mainstream ORM, conversion code, X-macros and ecpg.
