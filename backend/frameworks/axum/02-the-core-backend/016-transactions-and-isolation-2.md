---
id: 8251a8de-4d74-441a-8c7b-233762234dd2
---

# Transactions and Isolation 2: A Summary Whose Numbers Agree

**A snapshot is the database as it was at one moment.**

## Before you start
<!-- bite: b63c1549-14e3-439c-be0c-cbd4b2ae4c80 -->

You should have the relative `UPDATE` restock and `SELECT ... FOR UPDATE` from [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]], at Read Committed.

After this lesson you will be able to:

1. Read several numbers from one consistent snapshot, in a read-only Repeatable Read transaction.
2. Choose an isolation level in code — an enum turned into fixed SQL by a `match` — never from a request's text.

## What a snapshot is
<!-- bite: 6dfb5a7a-54f9-424c-8963-29a5e8c64be7 -->

The kitchen summary counts waiting orders, takings and portions left in three queries, and all three should describe the same moment. At Read Committed each statement sees a different one — so each number can be true, and the three together nonsense. How do they all see the same instant? **For a transaction at Repeatable Read, that moment is when its first statement ran: everything it reads after comes from that one frozen picture, whatever commits around it meanwhile.**

This is part 2 of 4 on transactions and isolation. Here the kitchen summary gets its agreeing numbers. [[backend/frameworks/axum/02-the-core-backend/017-transactions-and-isolation-3|Transactions and Isolation 3]] then meets a rule no snapshot can protect.

## Where we stopped
<!-- bite: 0dcfe8e8-738d-4333-8257-7e1964a241cd -->

[[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] fixed two races at Read Committed: restocks send changes instead of totals, and edits lock the row they read. Both still run one statement (or one locked read) at a time. The kitchen summary is different: three queries that must agree with each other, not just with the database.

## Terms used in this lesson
<!-- bite: 25ccb6ec-6b58-42f3-8f2d-a0d8f36d3a03 -->

1. **Repeatable Read**: This is the level where the whole transaction sees one **snapshot**: the database as it was when the transaction's first statement ran.
2. **Snapshot**: This is that frozen picture. Statements in the transaction read from it, so two of them cannot disagree about a row committed between them.
3. **Read-only transaction**: This is a transaction opened `READ ONLY`, which cannot write. For a summary it is also a promise Postgres can use: a read-only transaction can never be refused for conflicting with a writer.
4. **Fixed isolation levels**: These are our three spellings — Read Committed, Repeatable Read, Serializable — chosen by an enum `match` in `db.rs`. Request text never reaches the `BEGIN` statement.

## Step 3: a summary whose numbers agree
<!-- bite: edea249d-b281-46cb-baf7-79802ef2d4e5 -->

The kitchen wants one screen at the start of each shift: how many orders are waiting, how many plates that is, and today's takings. `GET /orders/summary`, behind the staff key, needs three queries:

```sql
SELECT count(*)::int AS orders, coalesce(sum(quantity), 0)::int AS plates
  FROM orders WHERE status = 'pending';

SELECT coalesce(sum(total_naira), 0)::int AS takings
  FROM orders WHERE created_at >= date_trunc('day', now() AT TIME ZONE 'Africa/Lagos') AT TIME ZONE 'Africa/Lagos';

SELECT name, portions_left FROM dishes WHERE available ORDER BY name;
```

At Read Committed each statement gets its own fresh view. If an order is placed between the first and the second query, the screen shows "12 orders waiting" next to takings that already include a 13th, and a pot that's already one plate lower. Each number was true; together they never were.

At **Repeatable Read**, all three see the snapshot taken at the first query. In Rust the level is chosen when the transaction begins, so `src/db.rs` grows one small helper beside `connect`:

```rust
/// The isolation levels this codebase chooses between. Nothing else is ever
/// put into a BEGIN statement, and no request gets to choose.
#[derive(Clone, Copy)]
pub enum Isolation {
    ReadCommitted,
    RepeatableRead,
    Serializable,
}

/// Begins a transaction at one of our levels, optionally read-only.
pub async fn begin_at(
    pool: &PgPool,
    isolation: Isolation,
    read_only: bool,
) -> Result<sqlx::Transaction<'_, sqlx::Postgres>, StoreError> {
    let level = match isolation {
        Isolation::ReadCommitted => "READ COMMITTED",
        Isolation::RepeatableRead => "REPEATABLE READ",
        Isolation::Serializable => "SERIALIZABLE",
    };
    let begin = format!(
        "BEGIN ISOLATION LEVEL {level}{}",
        if read_only { " READ ONLY" } else { "" }
    );
    Ok(pool.begin_with(&begin).await?)
}
```

`pool.begin_with(...)` begins with our statement instead of a plain `BEGIN`. The level text only ever comes from that `match` — three fixed spellings written in our code, the same reason `DishField::column()` is safe in Listing 1. Never let a request choose it.

The store method, in `PgOrderStore`, with its answer type in `src/orders/model.rs`:

```rust
/// The kitchen's start-of-shift numbers, from one snapshot.
#[derive(Clone, Debug, PartialEq)]
pub struct KitchenSummary {
    pub waiting_orders: i64,
    pub waiting_plates: i64,
    pub takings_today_naira: i64,
    pub dishes: Vec<DishSummary>,
}

#[derive(Clone, Debug, PartialEq, sqlx::FromRow)]
pub struct DishSummary {
    pub name: String,
    pub portions_left: i32,
}
```

```rust
    async fn summary(&self) -> Result<KitchenSummary, StoreError> {
        let mut tx = db::begin_at(&self.pool, db::Isolation::RepeatableRead, true).await?;

        #[derive(sqlx::FromRow)]
        struct Waiting { orders: i64, plates: i64 }
        let waiting = sqlx::query_as!(
            Waiting,
            "SELECT count(*)::bigint AS orders,
                    coalesce(sum(quantity), 0)::bigint AS plates
               FROM orders WHERE status = 'pending'"
        )
        .fetch_one(&mut *tx)
        .await?;

        #[derive(sqlx::FromRow)]
        struct Takings { takings: i64 }
        let takings = sqlx::query_as!(
            Takings,
            "SELECT coalesce(sum(total_naira), 0)::bigint AS takings
               FROM orders
              WHERE created_at >= date_trunc('day', now() AT TIME ZONE 'Africa/Lagos') AT TIME ZONE 'Africa/Lagos'"
        )
        .fetch_one(&mut *tx)
        .await?;

        let dishes = sqlx::query_as!(
            DishSummary,
            "SELECT name, portions_left FROM dishes WHERE available ORDER BY name"
        )
        .fetch_all(&mut *tx)
        .await?;

        tx.commit().await?;
        Ok(KitchenSummary {
            waiting_orders: waiting.orders,
            waiting_plates: waiting.plates,
            takings_today_naira: takings.takings,
            dishes,
        })
    }
```

`READ ONLY` makes Postgres refuse any write in the transaction, which documents the intent and catches a mistake. And a read-only Repeatable Read transaction is never refused: only transactions that *write* can hit the "could not serialize" error that part 2 deals with.

The route joins the kitchen router. One naming moment first: `GET /orders/summary` sits beside `GET /orders/{id}`, and the exact path wins over the capture — the same precedence as `/menu/specials` in Routing and Extractors — so "summary" is never read as an order id.

## Seeing one snapshot
<!-- bite: 4bf0310e-4b60-415d-bf68-3d6b84d75c76 -->

The same three queries, with order 13 committed after the first one.

![The summary's three queries with order 13 committed after the first one: at Read Committed the first says 12 orders waiting, the second's takings include order 13, and the third shows the pot one plate lower, so the numbers disagree; at Repeatable Read all three see the snapshot from the first query, and order 13 appears in the next summary](../../../images/ax-snapshot.svg)

## The Rust in this lesson
<!-- bite: 73ed51e3-f4a3-416a-958c-e0cc869d0c80 -->

1. **`match` into a fixed `&str`, then `begin_with(&begin)`**: an enum becomes SQL text only through spellings written in our code — the `DishField::column()` pattern, for transaction levels.
2. **`#[derive(sqlx::FromRow)]` for one-query structs**: `Waiting`, `Takings` — named answers instead of tuples, checked by `query_as!` like everything else.

## Your project so far
<!-- bite: 8e6cf6b3-b361-4b36-9761-b99804cc9b76 -->

```text
mama-put/
└── src/
    ├── db.rs               ← + Isolation, begin_at (level from a match, optional READ ONLY)
    └── orders/
        ├── model.rs        ← + KitchenSummary, DishSummary
        ├── store.rs        ← + summary at Repeatable Read, read-only
        ├── service.rs      ← + summary
        └── handlers.rs     ← GET /orders/summary (kitchen)
```

Only the changed files are shown.

## Common mistakes
<!-- bite: 9dc8c4f8-6672-4c71-a2a0-ee063b703a93 -->

1. **Reading related numbers in separate statements at Read Committed.** Each is true; together they may not be. Use one Repeatable Read, read-only transaction.
2. **Putting a request's text into `BEGIN ISOLATION LEVEL ...`.** Only ever one of our three fixed levels, chosen by code through the `match`.

## Check your understanding
<!-- bite: 123ffe4a-80a8-4d76-8156-5d54bb6004cc -->

Try each one before you open the answer. (The lost-update and lock questions are [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]]'s quiz now.)

1. <!-- q: gap id="3861f548" answers="Repeatable Read|repeatable read|REPEATABLE READ" -->
   For the kitchen summary, all three queries should see one snapshot of the database. The isolation level that gives that is ___.

   <details><summary>Answer</summary>

   Repeatable Read. Every statement in the transaction sees the database as it was at the transaction's first query.

   </details>

2. <!-- q: open id="bd004edd" -->
   The summary runs at Repeatable Read and `READ ONLY`. Can Postgres refuse it with a "could not serialize" error? Why or why not?

   <details><summary>Answer</summary>

   No. That error is for transactions that write something conflicting with another transaction's writes. A read-only transaction only reads its snapshot, so there's nothing to conflict, and it always succeeds.

   </details>

3. <!-- q: mcq id="3ba44517" -->
   A Repeatable Read transaction begins, then waits a second before its first query. Which moment's picture does it see?

   - [ ] The moment `BEGIN` ran
   - [x] The moment its first statement ran
   - [ ] The latest committed data at every statement
   - [ ] The moment the transaction commits

   <details><summary>Answer</summary>

   Its first statement. The snapshot is taken then, not at `BEGIN` — which is why the summary's three queries, run back to back inside the transaction, all read the one picture.

   </details>

4. <!-- q: open id="cac5bab9" -->
   Order 13 commits after the summary's first query has run (12 waiting). At Read Committed the takings then include order 13 and the portions show one plate lower. What does the Repeatable Read summary show, and when does order 13 appear?

   <details><summary>Answer</summary>

   It shows 12 waiting and the old takings and portions — all three from the snapshot at its first query. Order 13 appears in the *next* summary, whose snapshot is taken after it committed.

   </details>

5. <!-- q: mcq id="373e007d" -->
   Why does `begin_at` choose the level from an enum `match`, never from the request?

   - [x] The level becomes fixed SQL text from our code; request text in a `BEGIN` statement is one spelling mistake (or worse) away from nonsense
   - [ ] Postgres refuses isolation levels sent by clients
   - [ ] Enums are faster to parse than strings
   - [ ] `BEGIN` cannot take parameters, and enums can

   <details><summary>Answer</summary>

   The first. A `match` over our own enum can only ever produce the three spellings we wrote, exactly as `DishField::column()` can only produce our column names. A request's text would be writing SQL for us.

   </details>

## Practice
<!-- bite: 29df7b6c-b0c3-4bf2-8463-b094eaa083a2 -->

1. Add the summary route at Repeatable Read, read-only, beside the kitchen list.
2. Run the summary's three queries by hand in a transaction at Read Committed, committing a new order between the first and second: watch the numbers disagree. Then the same at Repeatable Read: watch them agree.

**Done when** a summary concurrent with a committing order still shows three numbers from one moment, order 13 appears in the next summary, and the level in the SQL always comes from the `match` in `db.rs`.

## Before moving on
<!-- bite: 31aa132d-5145-40ff-9e59-68d10288a0dc -->

The kitchen's summary numbers were all true at the same moment now — one snapshot, read-only, with the level chosen in code.

Every fix so far locked a row that already existed, or froze a picture to read. But Mama has a new rule: the kitchen can only have 30 plates waiting at once. "Is there room?" is a question about many orders, including ones that don't exist yet. There's no single row to lock.

**Next:** [[backend/frameworks/axum/02-the-core-backend/017-transactions-and-isolation-3|Transactions and Isolation 3: Write Skew and Trying Again]]. A rule across many rows, Serializable with a retry.

## Related
<!-- bite: a554b4f6-c809-4e31-875d-5e1fb9be423a -->

- [[backend/05-database-internals/09-isolation-levels-1/index|Isolation Levels 1]]: Read Committed and Repeatable Read, stepped through on two connections
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: atomic updates and `FOR UPDATE`, in any framework
- [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Previous: Transactions and Isolation 1]]

## About this lesson
<!-- bite: c214e43d-6e0a-45ed-a737-23c6496dcc87 -->

- **Not run yet:** written on 2026-12-12 without executing code. Listed with the live checks for the transactions batch; follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line.
- **Level:** Intermediate. Lesson 16, part 2 of 4 on transactions and isolation, in [[backend/frameworks/axum/index|Axum]]. Covers a read-only Repeatable Read snapshot for a summary whose three numbers agree — `begin_at` choosing the level from an enum in `db.rs`, never from a request — and why a read-only transaction is never refused. Lost updates and row locks are in [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]]. Written against sqlx 0.9 and PostgreSQL 18.
- **Written:** split from the old Transactions and Isolation 1 on 2026-12-12 (his call, over the ~3,300-word rule): its step 3 became this lesson, as part 2 of 4.
