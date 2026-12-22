---
id: a9318524-e7b0-4897-a5e9-e09ca6dd8ac7
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into structs in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 08934c1c-39c0-4b9b-9ac6-f9a589dea356 -->

You should be able to write an async Actix Web handler that takes `web::Data` and `web::Path`, and to read an SQL `UPDATE`. For sqlx with a full store, see [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] in Axum: the store code is the same, and only the handlers differ.

After this lesson you will be able to:

1. Compare sqlx, Diesel and SeaORM by who writes the SQL and what the compiler checks.
2. Take the last plate with each of them.
3. Say why Diesel needs `web::block` in Actix Web, and what happens without it.
4. Work out how many requests a blocked worker can serve.
5. Choose one for a small service.

## What an ORM is
<!-- bite: 7b1b4abf-fd76-42df-8d8d-8cd3333f8228 -->

Rust's compiler checks almost everything you write. But SQL is only text to it, so how far can that checking reach into your database? Rust's three main libraries answer differently.

**sqlx** lets you write SQL and checks it against a real database while you build. **Diesel** lets you write queries as Rust code, checked against a description of your tables. **SeaORM** is the full **ORM**: you describe a table once as an entity, call methods on it, and it writes the SQL.

## Think of it like this
<!-- bite: d00c15d3-f8ae-4d46-994a-c563e571e1b5 -->

You want a new agbada. You can sew it yourself while a master tailor looks over your shoulder and stops every wrong cut: that's sqlx. You can work from pattern pieces that only fit together the right way: that's Diesel. Or you can give a tailor your measurements and collect it on Friday: that's SeaORM.

**Where the picture stops working:** you can hold a finished agbada up and inspect it. The SQL that SeaORM sewed is out of sight until you turn its log on.

## Terms used in this lesson
<!-- bite: 69579391-dc28-45bd-bdb1-cf360630a45c -->

1. **Macro**: This is Rust code that runs while your program compiles. `sqlx::query_scalar!` is one, and the `!` is how you can tell.
2. **Entity**: This is SeaORM's description of one table.
3. **Worker**: This is one of the threads Actix Web uses to serve requests. By default there's one per CPU core.
4. **Blocking call**: This is a call that holds its thread until it finishes. While it waits, that thread can do nothing else.
5. **Blocking pool**: This is a separate set of threads kept for blocking calls. `web::block` sends work there.

## The last plate with sqlx
<!-- bite: 9472fa2b-5c48-42a3-81ae-2b99ae64b134 -->

This is the query to judge the three by. It takes the portions only if enough are left, and returns the price from the same moment:

```rust
let price: Option<i32> = sqlx::query_scalar!(
    "UPDATE dishes SET portions_left = portions_left - $1
      WHERE id = $2 AND available AND portions_left >= $1
     RETURNING price_naira",
    quantity,
    dish_id
)
.fetch_optional(pool.get_ref())
.await?;
```

`None` means no row matched, so not enough was left. Your handler turns that into a 422. Because the check and the change are one statement, two customers can't both get the last plate.

The macro asks a real database about this query during the build. Misspell `price_naira` and `cargo build` fails.

## Seeing the three choices
<!-- bite: 57b64a7f-092a-4f70-8243-f0ae3a648222 -->

![Three ways to reach Postgres from Actix Web: sqlx, where you write the SQL and a real database checks it at build time; Diesel, where you write Rust checked against schema.rs; and SeaORM, where you call methods on an entity and it writes the SQL](../../../images/orm-actix-choices.svg)

Notice that the checking doesn't grow as you go down. sqlx checks against the real database, while the other two check against a Rust description that you have to keep up to date.

## The last plate with Diesel
<!-- bite: f46b72e7-475e-41cd-8b0b-e1cc5d00e0ad -->

Diesel spells the same statement in Rust:

```rust
use crate::schema::dishes::dsl::*;

let price: Option<i32> = diesel::update(
        dishes
            .filter(id.eq(dish_id))
            .filter(available.eq(true))
            .filter(portions_left.ge(quantity)),
    )
    .set(portions_left.eq(portions_left - quantity))
    .returning(price_naira)
    .get_result(&mut conn)
    .optional()?;
```

You can see every part of the SQL: the filters, the subtraction, the `RETURNING`. Compare `portions_left` to a string and it won't compile.

But look for the `.await`. There isn't one. Diesel is blocking.

## The last plate with SeaORM
<!-- bite: 845c7cd7-4f45-419f-8cd3-65794195c7d9 -->

```rust
let rows = dish::Entity::update_many()
    .col_expr(
        dish::Column::PortionsLeft,
        Expr::col(dish::Column::PortionsLeft).sub(quantity),
    )
    .filter(dish::Column::Id.eq(dish_id))
    .filter(dish::Column::Available.eq(true))
    .filter(dish::Column::PortionsLeft.gte(quantity))
    .exec_with_returning(&db)
    .await?;

let price = rows.first().map(|d| d.price_naira);
```

An empty list means not enough was left. It's still one safe statement, and it's async. The version to avoid is the shorter one: find the dish, subtract in Rust, then `.update(&db)`. Between the find and the update, somebody else can buy the plate.

## Why a blocking call hurts in Actix Web
<!-- bite: fc462e55-6385-4e81-b576-45371bfebd84 -->

An Actix worker is one thread looking after many requests. When a request says `.await`, the worker leaves it and serves another. A blocking call never says `.await`, so the worker stands still, and every other request on that worker waits with it.

So Diesel goes through `web::block`, which moves the call to the blocking pool:

```rust
let pool = pool.clone();
let price = web::block(move || {
    let mut conn = pool.get()?;
    take_portions(&mut conn, dish_id, quantity)
})
.await??;
```

Two `?`, because two things can fail: the blocking pool itself, and your query. Getting the connection belongs inside too, since `pool.get()` can also wait. The `diesel-async` crate is the other way out: the same query language, with `.await`.

## Worked example: two blocked workers
<!-- bite: 5784d416-e4d8-4ad4-84c8-0c6d047485ea -->

**What we know.** The server has $2$ workers. One order query takes $40$ ms. The database pool has $10$ connections.

**Unknown.** How many orders per second can it serve at most, blocking and not blocking?

**Blocking on the workers.** Each worker finishes one query before the next:

$$
\begin{aligned}
\text{per worker} &= 1000 \div 40 = 25 \text{ per second} \\
\text{server} &= 2 \times 25 = 50 \text{ per second}
\end{aligned}
$$

**With `web::block`, or an async library.** The workers are free, so the limit is now the $10$ connections:

$$
\text{server} = 10 \times 25 = 250 \text{ per second}
$$

**In words.** The query didn't get faster. The waiting moved to a place where it blocks nobody, and the server can do five times the work.

## Seeing where the waiting happens
<!-- bite: 39d28763-ed96-450c-8e6d-91b4cbc4fd35 -->

![Two Actix workers and a 40 millisecond query: blocking on the workers allows at most 50 orders a second, while moving the wait to web::block or an async library allows 250, limited by 10 database connections](../../../images/orm-actix-block.svg)

## What an ORM buys, and what it costs
<!-- bite: 7ed7b734-4990-459e-bfc0-63d4b79c870c -->

**SeaORM buys** you the plain work without SQL, related rows through `find_with_related`, and tools that generate entities from a live database.

**It costs** you a second description of your tables to keep in step, another vocabulary (`ActiveModel`, `Set`, `NotSet`), and SQL you read in a log. In Rust there's one more price: you give up sqlx's check against the real database.

That last one is why the case for an ORM is weaker here than in most languages. "The compiler checks my queries" is usually the ORM's best argument, and in Rust plain SQL already has it.

## When teams switch, and when they stay
<!-- bite: a34cc0ca-c50a-41dc-8a59-2d91cf819a9b -->

**Pick SeaORM when** most requests are plain reads and writes over many tables, or when filters are chosen at run time. sqlx's macros need the SQL text fixed at build time.

**Pick Diesel when** you want the compiler to understand the parts of a query, and you accept `web::block` or `diesel-async`.

**Stay on sqlx when** you have few queries and you like seeing them.

Mama Put stays on sqlx. Two tables, a handful of queries, and the build already checks each one.

## Common mistakes
<!-- bite: f07c7d24-d415-4b1d-af5a-f7b9db3d3658 -->

1. **Calling Diesel straight from an async handler.** It works on your laptop and stalls under load.
2. **Find, subtract, update.** The last plate goes twice. Keep the guard in the statement.
3. **Creating the pool inside `HttpServer::new(|| …)`.** That closure runs once per worker, so $8$ workers make $8$ pools. Build it before, then clone `web::Data` into the closure.
4. **No database in CI.** sqlx's macros need one to build, or the saved `.sqlx` folder from `cargo sqlx prepare`.

## Check your understanding
<!-- bite: a522378e-c458-47a3-b9b5-c139cb088212 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b67b489b" -->
   Which library checks your SQL text against a real database while the program compiles?

   - [x] sqlx, through its `query!` family of macros
   - [ ] Diesel
   - [ ] SeaORM
   - [ ] None of them

   <details><summary>Answer</summary>

   sqlx. Diesel and SeaORM check against Rust descriptions of the tables, which can fall behind the real ones.

   </details>

2. <!-- q: exact id="5ef5781f" answer="80" -->
   A server has $4$ workers and calls a blocking $50$ ms query directly on them. At most how many of those requests can it serve per second?

   <details><summary>Answer</summary>

   Each worker manages $1000 \div 50 = 20$ per second, so $4 \times 20 = \mathbf{80}$.

   </details>

3. <!-- q: exact id="82e02dc6" answer="120" -->
   The same $50$ ms query now runs through `web::block`, and the database pool has $6$ connections. What is the new limit per second?

   <details><summary>Answer</summary>

   The connections are the limit now: $6 \times 20 = \mathbf{120}$.

   </details>

4. <!-- q: gap id="3008aed0" answers="web::block|block" -->
   In Actix Web, a blocking Diesel query is moved off the worker thread with ___.

   <details><summary>Answer</summary>

   `web::block`. It runs the closure on the blocking pool and gives you something to `.await`.

   </details>

5. <!-- q: mcq id="6b7ec74e" -->
   A ticket shop uses SeaORM's `update_many()` with a guard and `exec_with_returning`. It gets back an empty list. What does that mean?

   - [ ] The query failed
   - [x] No row passed the guard, so no ticket was taken
   - [ ] The ticket was taken but has no price
   - [ ] The change still needs `.save()`

   <details><summary>Answer</summary>

   Failures come back as `Err`. An empty list is a successful statement that matched nothing, which is how you learn the tickets are finished.

   </details>

6. <!-- q: open id="40a9e29f" -->
   Why is "an ORM catches wrong column names for me" a weaker reason in Rust than in most languages?

   <details><summary>Answer</summary>

   Because sqlx already checks plain SQL at build time, and it checks against the real database. SeaORM checks against entity structs, which are correct only if you regenerate them after each migration. So in Rust you choose an ORM for less repeated code or for flexible queries, not for the checking.

   </details>

## Practice
<!-- bite: 23582125-d7eb-4c2c-b46a-672f9ada072d -->

Predict before you measure.

1. Your server has $8$ workers and a blocking $20$ ms query. Work out its limit.
2. Work it out again with `web::block` and a pool of $12$ connections.
3. Write the last-plate handler with the library you'd choose, and mark the line where the worker becomes free.

**Done when** you have $400$ and $600$ per second, and you can point at the `.await` that frees the worker.

## Before moving on
<!-- bite: 93b491e8-920f-435d-a1d3-6267a3eb2e0d -->

You know what each library checks, and you know to ask of any library: does it block my worker? The last plate took one statement. A real order takes the plate and writes a row, and both have to succeed.

**Next:** [[backend/frameworks/actix-web/02-the-core-backend/015-transactions-and-isolation-1|015 — Transactions and Isolation 1]].

## Related
<!-- bite: 34bcb7fc-8a43-4687-a090-707a10e0bea1 -->

- [[backend/frameworks/axum/02-the-core-backend/014-do-you-need-an-orm|The same question in Axum]] — with [[backend/frameworks/axum/02-the-core-backend/014a-seaorm-1-the-menu-store|SeaORM]] and [[backend/frameworks/axum/02-the-core-backend/014c-diesel-1-the-menu-store|Diesel]] stores built in full
- [[languages/03-rust/14-async-and-tokio|Rust: Async and Tokio]] — why a thread that waits is a thread wasted
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] — the other way an ORM gets slow

## About this lesson
<!-- bite: 3ec072e7-6f64-4755-896c-089f9add7cb0 -->

- **Not run yet:** written on 2026-12-22 from the docs for actix-web 4, sqlx 0.9, Diesel 2.4 and SeaORM 2.0. Check that all three last-plate snippets compile and return the price, then nothing, and load-test Diesel with and without `web::block`. The limits are asserted in `scripts/diagrams/backend_orm.py`, and real servers reach less.
- **Level:** Intermediate. Lesson 014 of [[backend/frameworks/actix-web/index|Actix Web]]. Covers sqlx, Diesel and SeaORM, the last plate in each, and blocking calls on Actix workers.
