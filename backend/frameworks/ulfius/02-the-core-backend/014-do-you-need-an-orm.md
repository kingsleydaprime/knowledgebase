---
id: 9addccd5-3c9a-4d2c-a50b-fefe229493c2
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 8ead386c-da4e-4721-baef-ee67f00746d9 -->

You should be able to write an Ulfius callback that answers with Jansson JSON, and to read an SQL `UPDATE`. You'll see `json_pack` a lot here, because the main choice in this lesson is built on it.

After this lesson you will be able to:

1. Say how close C gets to an ORM, and where it stops.
2. Read and write rows with Hoel, using JSON in place of SQL.
3. Explain why a successful `h_update` doesn't prove the plate was taken.
4. Take the last plate correctly, with Hoel and with libpq.
5. Decide which queries belong to which.

## What an ORM is
<!-- bite: 4a9078c2-ac87-4238-bdfa-765897fe4cb8 -->

C has no mainstream ORM. A compiled C program doesn't remember its structs' field names, so no library can match them to columns.

But Ulfius already moved you away from structs. Your data is Jansson JSON, and JSON objects *do* know their own keys. So could a library turn a JSON object into SQL?

One does. **Hoel** is written by the author of Ulfius. You describe a simple query as JSON, it writes the SQL, and the rows come back as JSON. It isn't a full ORM, because there are no models and no relations. It's the nearest thing C has in this corner, and it pairs naturally with Ulfius. **libpq**, PostgreSQL's own C library, is the plain alternative.

## Think of it like this
<!-- bite: b591215b-e701-4432-94d2-0a5672653d3a -->

Some canteens give you a printed slip: tick the rice, tick the stew, write how many. It's quick, and the kitchen never misreads your handwriting. But you want the stew only if it was made today, and there's no box for that. You turn the slip over and write a note.

Hoel is the slip. SQL is the note on the back.

**Where the picture stops working:** a kitchen that can't serve your slip sends someone to tell you. Hoel says "done" when the slip was *read*, even if nothing was served.

## Terms used in this lesson
<!-- bite: 3aacda35-175c-419e-94da-29e7dad22df2 -->

1. **Hoel**: This is a C library that writes simple SQL from JSON, for SQLite, MariaDB and PostgreSQL.
2. **Jansson**: This is the C library for JSON that Ulfius uses. `json_pack` builds a value and `json_decref` releases it.
3. **`H_OK`**: This is what Hoel returns when the database accepted the statement.
4. **Guard**: This is the condition in a `WHERE` that stops an update when your rule is broken.
5. **Raw clause**: This is a piece of SQL you give Hoel to use exactly as you wrote it.

## Listing dishes with Hoel
<!-- bite: a0916633-18ec-4fc0-b3d6-1d2b0c919d2b -->

```c
json_t *query = json_pack("{s:s, s:[s,s,s], s:{s:{s:s,s:s}}, s:s}",
    "table", "dishes",
    "columns", "id", "name", "price_naira",
    "where", "available", "operator", "raw", "value", "= true",
    "order_by", "id");

json_t *rows = NULL;
int res = h_select(db, query, &rows, NULL);
json_decref(query);

if (res == H_OK) {
    ulfius_set_json_body_response(resp, 200, rows);
    json_decref(rows);
} else {
    ulfius_set_empty_body_response(resp, 500);
}
return U_CALLBACK_CONTINUE;
```

There are no column conversions at all. The rows arrive as a JSON array, and that's exactly what the response wants. For lists and simple reads, this is less code than libpq by a long way.

## Seeing the choices
<!-- bite: 5b9f7da4-2a8d-496f-9131-a79fc22fa206 -->

![Two ways to reach Postgres from Ulfius: Hoel, where you describe a simple query as JSON and it writes the SQL and returns JSON, and libpq, where you write the SQL and convert each value, with Hoel's raw query call as the bridge](../../../images/orm-ulfius-choices.svg)

## The last plate: the version that says yes to everyone
<!-- bite: 42e3c627-dd0e-40df-a3a0-bbc1048808d9 -->

Now try to sell a plate with `h_update`:

```c
char left_expr[48], guard[24];
snprintf(left_expr, sizeof left_expr, "portions_left - %d", quantity);
snprintf(guard, sizeof guard, ">= %d", quantity);

json_t *query = json_pack("{s:s, s:{s:{s:s}}, s:{s:I, s:{s:s,s:s}}}",
    "table", "dishes",
    "set", "portions_left", "raw", left_expr,
    "where", "id", (json_int_t)dish_id,
             "portions_left", "operator", "raw", "value", guard);
int res = h_update(db, query, NULL);
json_decref(query);
```

The SQL it writes is good. The guard is there, and the count never goes below zero. The trouble is `res`. It says whether the statement *ran*. It doesn't say whether a row *changed*. When nothing is left, you still get `H_OK`.

## Worked example: two customers, the same `H_OK`
<!-- bite: 07a4342a-5457-4bf8-b727-b4337c624b35 -->

**What we know.** $2$ plates of amala are left. Funke orders $2$, then Emeka orders $1$. The callback answers 201 whenever it sees `H_OK`.

**Unknown.** How many plates were promised, and how many exist?

**Funke.** $2 \ge 2$ is true. Left: $2 - 2 = 0$. The answer is `H_OK`, so 201.

**Emeka.** $0 \ge 1$ is false, so no row changes. The answer is `H_OK` again, so 201.

$$
\begin{aligned}
\text{promised} &= 2 + 1 = 3 \\
\text{cooked} &= 2 \\
\text{missing} &= 3 - 2 = 1
\end{aligned}
$$

**In words.** The table is right and the customer is wrong. The database protected the pot, and your code didn't listen, because `h_update` had no way to tell it.

## Seeing the same answer twice
<!-- bite: 44795bad-c8ae-45d9-bfbb-392bf9eb64bf -->

![Funke's order for 2 changes a row and Emeka's order for 1 changes none, but h_update returns H_OK for both, so 3 plates are promised when 2 exist, while a RETURNING query gives 1 row and then 0 rows](../../../images/orm-ulfius-ok.svg)

## The last plate, done properly
<!-- bite: 8253a70f-1aaf-4588-abcc-4498cb7ac84a -->

Ask for something back. `h_execute_query` takes your own SQL and fills in a result:

```c
struct _h_result result;
char sql[256];
snprintf(sql, sizeof sql,
    "UPDATE dishes SET portions_left = portions_left - %d "
    " WHERE id = %lld AND available AND portions_left >= %d "
    "RETURNING price_naira",
    quantity, (long long)dish_id, quantity);

if (h_execute_query(db, sql, &result, H_OPTION_NONE) != H_OK) {
    ulfius_set_empty_body_response(resp, 500);
} else {
    if (result.nb_rows == 0) {
        ulfius_set_string_body_response(resp, 422, "not enough left");
    } else {
        int price = ((struct _h_type_int *)result.data[0][0].t_data)->value;
        json_t *body = json_pack("{s:i}", "totalNaira", price * quantity);
        ulfius_set_json_body_response(resp, 201, body);
        json_decref(body);
    }
    h_clean_result(&result);
}
```

`nb_rows` is the answer you were missing, and the price arrives with it.

## Why snprintf is allowed here, just this once
<!-- bite: d122397c-6487-4974-8f3b-535f5afeb2a3 -->

Building SQL with `snprintf` is normally how injection gets in. Here every value is a C integer printed with `%d` or `%lld`. An integer can only become digits, so a customer can't smuggle SQL inside one.

A **string** is a different matter. Hoel has no `$1` parameters, so text must go through `h_escape_string_with_quotes`. Use the "with quotes" one on PostgreSQL. Hoel's own docs warn that the plain `h_escape_string` isn't right there.

If that makes you uneasy, good. libpq sends values separately, and there's nothing to remember.

## The last plate with libpq
<!-- bite: 5c9b50a6-70cc-4c8b-8bed-b2c9f5a20bd6 -->

```c
const char *vals[] = { qty_text, id_text };
PGresult *res = PQexecParams(pg,
    "UPDATE dishes SET portions_left = portions_left - $1::int "
    " WHERE id = $2::bigint AND available AND portions_left >= $1::int "
    "RETURNING price_naira",
    2, NULL, vals, NULL, NULL, 0);
int ok = PQresultStatus(res) == PGRES_TUPLES_OK;
int taken = ok && PQntuples(res) == 1;
int price = taken ? atoi(PQgetvalue(res, 0, 0)) : 0;
PQclear(res);
```

The values travel beside the SQL, and nothing needs escaping. You pay by turning numbers into text on the way in, and back again on the way out.

## What Hoel buys, and what it costs
<!-- bite: 2b53e3b5-c8cd-4e56-8d83-294ea6ab18e7 -->

**It buys** you JSON in and JSON out, simple reads and inserts without SQL, and the same code on SQLite, MariaDB and PostgreSQL. A developer can run the app on an SQLite file.

**It costs** you:

1. `json_pack` format strings. One wrong letter and the query is `NULL`, with no help from the compiler.
2. No row count from `h_update`, as you've seen.
3. No joins in the JSON form. Those are SQL again.
4. One query at a time per connection. Hoel locks the connection, so with many requests they queue. Open a few connections if that starts to hurt.

## When to choose what
<!-- bite: 3205a2a3-ba73-46f4-b327-6d23c203df48 -->

**Hoel** when the app is mostly simple reads and writes, or must run on more than one database.

**libpq** when strings from customers go into many queries, or when most of your queries are special.

**Both** is fine, and common sense. Mama Put uses Hoel for the menu, and its own SQL with `RETURNING` for the order. Whatever you choose, put it in one file, such as `store.c`, so the Ulfius callbacks don't know.

## Common mistakes
<!-- bite: 37fb1a1c-1b03-4ca8-8903-c4eaa35b8300 -->

1. **Answering 201 because `res == H_OK`.** It means "the statement ran". Count rows.
2. **`h_escape_string` on PostgreSQL.** Use `h_escape_string_with_quotes`, and don't add your own quotes.
3. **Not checking `json_pack`'s result.** A format mistake gives `NULL`, and the query quietly fails.
4. **Skipping `h_clean_result`.** Each request leaks a little. It takes days to notice.

## Check your understanding
<!-- bite: 0f312b45-620d-4583-b42e-c352275acf6d -->

Try each one before you open the answer.

1. <!-- q: mcq id="edb875f9" -->
   A guarded `h_update` finds nothing left to take. What does it return?

   - [x] `H_OK`
   - [ ] `H_ERROR`
   - [ ] $0$, meaning no rows changed
   - [ ] The price

   <details><summary>Answer</summary>

   `H_OK`, because the database accepted the statement. It's `0` as a number too, but that's only the value of `H_OK` and not a row count.

   </details>

2. <!-- q: exact id="f89d6c08" answer="3" -->
   $6$ tickets are left. Orders for $4$, $3$ and $2$ arrive in that order, each through a guarded `h_update`, and the code confirms every `H_OK`. How many confirmed tickets don't exist?

   <details><summary>Answer</summary>

   $6 - 4 = 2$ left. $2 \ge 3$ is false, so nothing changes. $2 \ge 2$ is true, leaving $0$. Confirmed: $4 + 3 + 2 = 9$. Real: $6$. So $9 - 6 = \mathbf{3}$ don't exist.

   </details>

3. <!-- q: mcq id="2b9f9ac0" -->
   Why does Hoel suit Ulfius especially well?

   - [ ] It includes a web server
   - [x] Its queries and rows are Jansson JSON, which Ulfius already uses for bodies
   - [ ] It's the only library that can reach PostgreSQL
   - [ ] It creates your tables

   <details><summary>Answer</summary>

   The rows from `h_select` can go straight into `ulfius_set_json_body_response`. No structs and no conversions in between.

   </details>

4. <!-- q: gap id="bf8cf919" answers="nb_rows" -->
   After `h_execute_query` with a `RETURNING` clause, `result.___` tells you whether the guard passed.

   <details><summary>Answer</summary>

   `nb_rows`. It's $1$ when the plates were taken and $0$ when there weren't enough.

   </details>

5. <!-- q: open id="58668d8f" -->
   Your callback puts a dish name from the request into a Hoel raw query with `snprintf` and `'%s'`. What's wrong, and what are two ways to fix it?

   <details><summary>Answer</summary>

   A name can contain a quote followed by more SQL, and it would run as part of the query. One fix is to pass the name through `h_escape_string_with_quotes` and print the result without adding quotes. The better fix for this query is libpq's `PQexecParams`, where the name travels as `$1` and is never read as SQL.

   </details>

## Practice
<!-- bite: 6c0a5fd2-0799-4ad6-9d08-948b62271adf -->

1. Write the menu list with `h_select`, and print the SQL it made by passing a `char *` address as the last argument. Free it with `h_free()`.
2. Write the order with `h_execute_query`, and answer 201, 422 or 500.
3. Decide for each of your other queries: slip, or note on the back?

**Done when** an order for more than is left gets a 422, and you've read at least one query that Hoel wrote for you.

## Before moving on
<!-- bite: d0ab2495-60b6-47a7-9a14-b809d4eec4a1 -->

You know C's nearest thing to an ORM, and the question its "OK" doesn't answer. Taking the plate is one statement. Writing the order beside it makes two, and they need to be tied together.

**Next:** [[backend/frameworks/ulfius/02-the-core-backend/015-transactions-and-isolation-1|015 — Transactions and Isolation 1]].

## Related
<!-- bite: c83f969d-501b-4511-aaf3-05991512a8ad -->

- [[backend/frameworks/c-sockets/02-the-core-backend/017-do-you-need-an-orm|The same question with raw sockets]] — libpq from the ground up
- [[backend/frameworks/libmicrohttpd/02-the-core-backend/014-do-you-need-an-orm|The same question in libmicrohttpd]] — injection shown, and a helper of your own
- [[backend/frameworks/flask/02-the-core-backend/014-do-you-need-an-orm|The same question in Flask]] — what a full ORM looks like in a small framework
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]

## About this lesson
<!-- bite: 8f6158ee-0d2d-4eda-90f8-a3b57540216f -->

- **Not run yet:** written on 2026-12-22 from the Hoel 1.4 source and README and the PostgreSQL 19 libpq docs. Print the SQL that `h_update` writes, check that it returns `H_OK` with nothing left, and check that `nb_rows` is $1$, then $0$. The promised plates are asserted in `scripts/diagrams/backend_orm.py`.
- **Level:** Intermediate. Lesson 014 of [[backend/frameworks/ulfius/index|Ulfius]]. Covers Hoel and libpq, the last plate through both, and what `H_OK` does and doesn't say.
