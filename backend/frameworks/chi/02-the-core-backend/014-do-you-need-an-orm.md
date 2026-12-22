---
id: f3c97703-199c-4e8d-b94c-e223fb7a5508
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into structs in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 5e8f6b76-e97f-46b4-b99c-0dd7c1d67d91 -->

You should be able to write a Chi route that reads `chi.URLParam`, and to read an SQL `JOIN`. [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] in net/http shows a pgx store in full, and it fits Chi unchanged because Chi's handlers are plain `http.HandlerFunc`s.

After this lesson you will be able to:

1. Place pgx, sqlc and GORM by who writes the SQL and who fills the struct.
2. Count the queries a page sends before you run it.
3. Fix a query in a loop with a join or a preload.
4. Take the last plate safely with each tool.
5. Decide for a small service, and say why.

## What an ORM is
<!-- bite: fbfb56a7-045e-4a56-9bd4-2fcba589d731 -->

Chi is a thin layer over `net/http`: it adds route groups and stops. Should the database side be thin too?

At the thin end is **pgx**, a driver. You write the SQL and read each column yourself. At the thick end is an **ORM** such as **GORM**: you work with structs, and it writes the SQL. **sqlc** sits in the middle, where you write the SQL and it writes the Go.

## Think of it like this
<!-- bite: 5aea7564-a985-490b-b1c2-e9e5294d936b -->

You're in Balogun market and you don't speak the seller's language. You can learn it and bargain yourself. You can write your sentence down and have someone check the grammar first. Or you can hire an interpreter, speak English, and let them do the talking.

pgx is speaking it yourself, sqlc is the checked sentence, and GORM is the interpreter.

**Where the picture stops working:** a tired interpreter complains when you send them back to the stall $24$ times. An ORM goes $24$ times without a word, so you have to do the counting.

## Terms used in this lesson
<!-- bite: 3616ace4-e5bf-409d-9a1c-bd7f9c862b82 -->

1. **Round trip**: This is one message to the database and its answer back. Even a tiny query pays for one.
2. **N+1**: This is one query for a list, then one more for each of the $N$ items in it.
3. **Join**: This is a query that reads matching rows from two tables at once.
4. **Preload**: This is GORM's word for fetching related rows in one extra query instead of one per item.
5. **Query log**: This is a printout of every SQL statement the app sends.

## One page, three ways: pgx
<!-- bite: d0a0393c-24d7-4351-8b5e-7d54b7c6052d -->

The kitchen page lists orders with their dish names. With pgx you write the join, and `CollectRows` fills the structs by matching column names:

```go
rows, err := pool.Query(r.Context(), `
    SELECT o.id, o.quantity, d.name AS dish_name
      FROM orders o JOIN dishes d ON d.id = o.dish_id
     ORDER BY o.id`)
if err != nil {
    return nil, err
}
return pgx.CollectRows(rows, pgx.RowToStructByName[KitchenOrder])
```

You can see it's one query, because you typed one query.

## One page, three ways: sqlc and GORM
<!-- bite: 9f26848e-a45d-4442-8d4a-f3e6c6efaf7c -->

**sqlc** keeps that same SQL in a file, headed `-- name: ListKitchenOrders :many`, and generates `q.ListKitchenOrders(ctx)`. It checks the column names against your table files when you generate.

**GORM** needs no SQL at all:

```go
var orders []Order
err := db.WithContext(r.Context()).Preload("Dish").Order("id").Find(&orders).Error
```

Now take out `Preload("Dish")` and fetch each dish in the loop that builds the page. The page still shows the right names. What changed is how many times you went to the market.

## Seeing the three choices
<!-- bite: d5cecf44-aa4f-4718-aba0-7a7000c75360 -->

![Three ways to reach Postgres from Chi: pgx, where you write the SQL and choose how rows become structs; sqlc, where your SQL file becomes checked Go functions; and GORM, where struct calls become SQL you read in a log](../../../images/orm-chi-choices.svg)

Read it by asking one question of each box: if this page is slow, where do I look? For the first two, you open your own SQL. For GORM, you open its log.

## Worked example: count the queries
<!-- bite: 22b9b6cd-0bf5-47b6-b0b3-1ee3b2fcbdea -->

**What we know.** The page shows $24$ orders. One round trip takes about $3$ ms.

**Unknown.** How long does the page spend waiting, for each way of writing it?

$$
\begin{aligned}
\text{loop} &= 1 + 24 = 25 \text{ queries} \\
\text{wait} &= 25 \times 3 = 75 \text{ ms}
\end{aligned}
$$

With `Preload`, GORM sends one query for the orders and one for all their dishes:

$$
\text{wait} = 2 \times 3 = 6 \text{ ms}
$$

With the join it's $1$ query, so $1 \times 3 = 3$ ms.

**In words.** The loop waits $25$ times as long as the join, and it gets worse with every order. Preload stays at $2$ queries whether there are $24$ orders or $240$.

## Seeing the counts
<!-- bite: c538a1d3-8a2d-437e-9b5d-6864ec269cda -->

![Queries sent to list 24 orders with their dish names: 25 when each dish is fetched in a loop, waiting 75 milliseconds, 2 with Preload, waiting 6, and 1 with a join, waiting 3](../../../images/orm-chi-counts.svg)

## The last plate, in each tool
<!-- bite: 48610293-27d6-4f86-882d-3115c9a2ad78 -->

Listing is about speed. Selling the last plate is about being right, and here all three need the same idea: check and change in **one** statement.

```sql
UPDATE dishes SET portions_left = portions_left - $2
 WHERE id = $1 AND available AND portions_left >= $2
RETURNING price_naira
```

- **pgx:** `QueryRow(...).Scan(&price)`. `pgx.ErrNoRows` means not enough was left.
- **sqlc:** the same text marked `:one`, and the same `pgx.ErrNoRows`.
- **GORM:** `Clauses(clause.Returning{})` with the guard in `Where` and `gorm.Expr("portions_left - ?", qty)` as the new value. `RowsAffected == 0` means not enough was left.

## The last plate behind a Chi route
<!-- bite: 8cd3e63e-94fd-4c92-9f04-b0af74b87f82 -->

The handler doesn't need to know which tool was used. It needs an answer and a reason:

```go
r.Post("/dishes/{id}/orders", func(w http.ResponseWriter, r *http.Request) {
    id, err := strconv.ParseInt(chi.URLParam(r, "id"), 10, 64)
    if err != nil {
        http.Error(w, "bad dish id", http.StatusBadRequest)
        return
    }
    price, err := store.TakePortions(r.Context(), id, 1)
    switch {
    case errors.Is(err, ErrNotEnough):
        http.Error(w, "not enough left", http.StatusUnprocessableEntity)
    case err != nil:
        http.Error(w, "something went wrong", http.StatusInternalServerError)
    default:
        fmt.Fprintf(w, "%d\n", price)
    }
})
```

The store turns `pgx.ErrNoRows` or `RowsAffected == 0` into `ErrNotEnough`. Chi let you swap the router without touching handlers. This does the same for the database tool.

## What an ORM buys, and what it costs
<!-- bite: 39069998-ea39-4fdf-a4ff-b20fe633c3ca -->

**Buys:** no `INSERT` lists to keep in order, related rows in one call, and one shape for every table.

**Costs:**

1. Queries you didn't write, which you now read in a log.
2. N+1 written in innocent-looking Go.
3. A bigger dependency than your router. People often pick Chi to keep dependencies few, and GORM pulls the other way.
4. `AutoMigrate`, which edits tables at startup if you let it.

sqlc has its own price: a generate step, and trouble with queries whose shape changes at run time, such as optional filters.

## When teams switch, and when they stay
<!-- bite: 0cad4127-d88a-4478-8a1c-3f1afea22530 -->

**Go to sqlc when** handwritten scanning is your main source of bugs and your SQL is fine.

**Go to GORM when** you have many similar tables and most requests are plain reads and writes.

**Stay on pgx when** the queries are few. `CollectRows` already removes most of the scanning.

Mama Put stays on pgx. If it grew to twenty tables, sqlc would be the natural next step, because every query in the app would carry over as it is.

## Common mistakes
<!-- bite: fbb4aa43-da5c-45f9-a34c-0e470cd22507 -->

1. **A query inside a `for` loop.** Whatever the tool, ask whether a join or `= ANY($1)` could do it once.
2. **Judging by the answer alone.** N+1 returns correct data. Turn the log on and count.
3. **Forgetting `rows.Err()` in a handwritten loop.** A connection can fail halfway, and you'd serve half a list. `CollectRows` checks for you.
4. **Starting a query with `context.Background()`.** Use `r.Context()`, or Chi's `Timeout` middleware can't stop the query.

## Check your understanding
<!-- bite: d06f2b19-3b8b-46d0-909d-ab21cb3fc2e7 -->

Try each one before you open the answer.

1. <!-- q: exact id="041ff4ff" answer="41" -->
   A page lists $40$ parcels and fetches each parcel's rider in a loop. How many queries does it send?

   <details><summary>Answer</summary>

   $1$ for the list and $40$ in the loop: $1 + 40 = \mathbf{41}$.

   </details>

2. <!-- q: exact id="d973eb57" answer="156" -->
   That page sends $41$ queries, and one round trip takes $4$ ms. Rewritten with a preload, it sends $2$. How many milliseconds of waiting are saved?

   <details><summary>Answer</summary>

   Before: $41 \times 4 = 164$ ms. After: $2 \times 4 = 8$ ms. Saved: $164 - 8 = \mathbf{156}$ ms.

   </details>

3. <!-- q: mcq id="bfb00d88" -->
   Which statement about sqlc is true?

   - [ ] It writes the SQL from your structs
   - [x] It writes Go functions from SQL you wrote
   - [ ] It runs your migrations when the app starts
   - [ ] It replaces PostgreSQL

   <details><summary>Answer</summary>

   You write the query and give it a name. `sqlc generate` checks it against your tables and writes the Go around it.

   </details>

4. <!-- q: mcq id="c83e164b" -->
   A GORM page shows the right data but got slower as orders grew. What do you check first?

   - [ ] The router
   - [x] The number of queries in GORM's log
   - [ ] The JSON encoder
   - [ ] The Go version

   <details><summary>Answer</summary>

   Right data that slows down as rows are added is what N+1 looks like. The log shows one query repeated with a different id each time.

   </details>

5. <!-- q: open id="581ae6bb" -->
   A store function returns `pgx.ErrNoRows` straight to the Chi handler. Why is `ErrNotEnough` better?

   <details><summary>Answer</summary>

   `pgx.ErrNoRows` ties the handler to one tool: move the store to GORM and every handler has to change. It also doesn't say what happened. `ErrNotEnough` is your own word for the business fact, so the handler can answer 422 and stay the same whichever tool is underneath.

   </details>

## Practice
<!-- bite: 797442b7-5b63-4fb8-944c-c9028b339272 -->

Audit a page before you run it. Take the kitchen page and add the customer's name, from a `customers` table, to each of $24$ orders.

1. Count the queries for the loop version, where dish and customer are both fetched per order.
2. Count them with two preloads.
3. Write the one join that does it all.

**Done when** you have $49$, $3$ and $1$, and your join names all three tables.

## Before moving on
<!-- bite: f97c70c8-58b0-42ea-b556-f589296b5560 -->

You can count a page's queries and move between the three tools without touching a handler. One thing none of them does for you is decide which statements belong together.

**Next:** [[backend/frameworks/chi/02-the-core-backend/015-transactions-and-isolation-1|015 — Transactions and Isolation 1]], where taking the plate and writing the order become one step.

## Related
<!-- bite: 6e6f0719-66ff-4efb-b597-c07f0a685433 -->

- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] — the same count in more depth
- [[backend/frameworks/net-http/02-the-core-backend/014-do-you-need-an-orm|The same question in net/http]] — adds Bun and Ent
- [[backend/frameworks/net-http/02-the-core-backend/014c-sqlc-1-dish-queries|sqlc 1]] — a store built with sqlc, step by step
- [[backend/frameworks/gin/02-the-core-backend/014-do-you-need-an-orm|The same question in Gin]] — the last-plate race drawn out

## About this lesson
<!-- bite: c4ab1a5c-a8e9-43a0-b3ed-10dc74df3e14 -->

- **Not run yet:** written on 2026-12-22 from the pgx v5, sqlc 1.31 and GORM 1.31 docs. Check in the logs that the three kitchen pages send $25$, $2$ and $1$ queries. The $3$ ms round trip is an example figure. The counts are asserted in `scripts/diagrams/backend_orm.py`.
- **Level:** Intermediate. Lesson 014 of [[backend/frameworks/chi/index|Chi]]. Covers pgx, sqlc and GORM, counting queries, preload against join, and hiding the tool behind a store.
