---
id: b2ead9c3-7ff3-4c87-a1b7-869b3f37c388
---

# Optional 014d: sqlc 2 — Orders and the Last Plate

**The sqlc orders store is the orders store moved into `.sql` files and generated code, in place of [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s hand-written pgx transaction.**

## Before you start
<!-- bite: 92085172-2d9e-4583-baab-aa0d62831235 -->

You should have [[backend/frameworks/net-http/02-the-core-backend/014c-sqlc-1-dish-queries|Optional 014c: sqlc 1]] done: `sqlc.yaml` with the menu entry, `queries/dishes.sql`, generated `internal/menu/db/`, menu store rebuilt on generated code with `run()` untouched.

After this lesson you will be able to:

1. Write `TakePortions` as a `:one` query and run it inside a transaction with `WithTx` — generated queries on one connection, all or nothing.
2. Map `pgx.ErrNoRows` back to `ErrNotEnoughPortions`, exactly as the hand-written store did.
3. Say where sqlc stops — dynamically built listing queries — and run both sqlc and pgx in one store without shame.
4. Keep generated code honest in CI: regenerate, then fail on any diff.

## What the sqlc orders store is
<!-- bite: a898a8d2-945f-4fd3-941f-9f62984e0f94 -->

The menu runs on generated code; orders still run on [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s transaction. This lesson moves orders into `.sql` files. The menu store already runs on generated code (014c). The orders queries become `TakePortions` as a generated `:one`, the transaction through `WithTx` — with [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s statement intact and no escape hatch needed, because sqlc never invented a query. Then the honest seams: dynamically built listing queries sqlc cannot express, and the two-line CI check that keeps generated code matching committed SQL.

## Where we stopped
<!-- bite: 802a4ffc-c184-4d6c-bb1c-4a1e22488901 -->

The menu runs on generated calls; orders still run on [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s hand-written pgx transaction (`pgx.BeginFunc`, the guarded `UPDATE ... RETURNING price_naira`, `scanOrder`). This lesson moves the orders queries into `.sql` files and rebuilds the store the same way — constructor signature unchanged a second time.

## Step 1: give orders its own sqlc entry and queries
<!-- bite: f7e33aaf-6b42-4fff-92dc-efe4f8b58ee1 -->

Second entry in `sqlc.yaml`, same shape as the menu's:

```yaml
  - engine: "postgresql"
    schema: "migrations"
    queries: "internal/orders/queries/orders.sql"
    gen:
      go:
        package: "db"
        sql_package: "pgx/v5"
        out: "internal/orders/db"
        emit_interface: true
```

`internal/orders/queries/orders.sql` — [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s statements, annotated:

```sql
-- name: TakePortions :one
UPDATE dishes
   SET portions_left = portions_left - sqlc.arg('quantity')
 WHERE id = sqlc.arg('dish_id') AND available AND portions_left >= sqlc.arg('quantity')
RETURNING price_naira;

-- name: CreateOrder :one
INSERT INTO orders (dish_id, quantity, total_naira)
VALUES ($1, $2, $3)
RETURNING id, dish_id, quantity, total_naira, status, created_at;

-- name: GetOrder :one
SELECT id, dish_id, quantity, total_naira, status, created_at
FROM orders
WHERE id = $1;

-- name: SetOrderStatus :one
UPDATE orders
   SET status = sqlc.arg('status')
 WHERE id = sqlc.arg('id')
RETURNING id, dish_id, quantity, total_naira, status, created_at;
```

Three details worth slowing down for. First, `quantity` is a *named* arg used twice — sqlc deduplicates it into one params field, so `TakePortionsParams` has `DishID` and `Quantity`, not a mystery `$1/$2/$3` mapping. Second, `TakePortions` returns a single column, so sqlc generates a scalar return — `(int32, error)`, the price itself, no struct to unpack. Third, `status` in the schema is `text` with a `CHECK`, so the generated param is a plain `string`; your `Status` type enters in the store's conversion, as before.

```bash
sqlc generate
```

Both packages regenerate. Read `internal/orders/db/orders.sql.go`'s `TakePortions`: the constant at the top is [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s statement with `$1`, `$2` in the right places, and the method around it is `scanDish`'s disciplined cousin. If sqlc had invented a single character of that SQL, this lesson would be shorter and sadder.

## Step 2: the orders store on generated code
<!-- bite: 3dc5c6aa-cc0d-4da8-964f-e2e20b4359ac -->

Rebuild `internal/orders/postgres.go`. The store keeps the pool this time — for exactly one reason, step 3's transaction:

```go
package orders

import (
	"context"
	"errors"
	"fmt"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"

	dbgen "mama-put/internal/orders/db"
)

type PostgresStore struct {
	pool *pgxpool.Pool
	q    *dbgen.Queries
}

func NewPostgresStore(pool *pgxpool.Pool) *PostgresStore {
	return &PostgresStore{pool: pool, q: dbgen.New(pool)}
}

func toOrder(row dbgen.Order) Order {
	return Order{
		ID: row.ID, DishID: row.DishID, Quantity: int(row.Quantity),
		TotalNaira: int(row.TotalNaira), Status: Status(row.Status), CreatedAt: row.CreatedAt,
	}
}

func (s *PostgresStore) PlaceTakingPortions(ctx context.Context, dishID int64, quantity int) (Order, error) {
	tx, err := s.pool.Begin(ctx)
	if err != nil {
		return Order{}, fmt.Errorf("begin transaction: %w", err)
	}
	defer tx.Rollback(ctx) // no-op after a successful Commit

	q := s.q.WithTx(tx)
	price, err := q.TakePortions(ctx, dbgen.TakePortionsParams{
		DishID: dishID, Quantity: int32(quantity),
	})
	if errors.Is(err, pgx.ErrNoRows) {
		return Order{}, ErrNotEnoughPortions
	}
	if err != nil {
		return Order{}, fmt.Errorf("take portions: %w", err)
	}

	row, err := q.CreateOrder(ctx, dbgen.CreateOrderParams{
		DishID: dishID, Quantity: int32(quantity), TotalNaira: price * int32(quantity),
	})
	if err != nil {
		return Order{}, fmt.Errorf("create order: %w", err)
	}
	if err := tx.Commit(ctx); err != nil {
		return Order{}, fmt.Errorf("commit order: %w", err)
	}
	return toOrder(row), nil
}

func (s *PostgresStore) Find(ctx context.Context, id int64) (Order, error) {
	row, err := s.q.GetOrder(ctx, id)
	if errors.Is(err, pgx.ErrNoRows) {
		return Order{}, ErrOrderNotFound
	}
	if err != nil {
		return Order{}, fmt.Errorf("find order: %w", err)
	}
	return toOrder(row), nil
}

func (s *PostgresStore) SetStatus(ctx context.Context, id int64, to Status) (Order, error) {
	row, err := s.q.SetOrderStatus(ctx, dbgen.SetOrderStatusParams{Status: string(to), ID: id})
	if errors.Is(err, pgx.ErrNoRows) {
		return Order{}, ErrOrderNotFound
	}
	if err != nil {
		return Order{}, fmt.Errorf("set order status: %w", err)
	}
	return toOrder(row), nil
}
```

Read `PlaceTakingPortions` against [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s `BeginFunc` version. Same statement, same `ErrNoRows` → `ErrNotEnoughPortions` translation, same price handling — `price` now arrives as the generated scalar instead of a `Scan` target. The one mechanical difference: `pgx.BeginFunc` owned the begin/commit/rollback ceremony, while generated code needs a transaction *handle* to bind with `WithTx`, so the ceremony is explicit here — `Begin`, `defer tx.Rollback(ctx)` (harmless after `Commit`), `Commit` at the end. If the process dies between `TakePortions` and `Commit`, the deferred rollback — or the connection closing — discards both statements together, exactly as before.

## Seeing it
<!-- bite: 9ea961dc-746b-4032-9d87-7b201814082c -->

One transaction handle, generated queries bound to it, the guarded statement returning the price.

![Placing an order with sqlc: the generated queries run on one transaction through WithTx, TakePortions is the guarded UPDATE ... RETURNING from the hand-written version, CreateOrder inserts at the returned price, and no row back is pgx.ErrNoRows, which becomes ErrNotEnoughPortions](../../../images/nh-sqlc-orders.svg)

## Step 3: the one rule the transaction cannot forgive
<!-- bite: dcc7a886-7b8b-41fd-955d-0d83d6d8e69b -->

Everything in the transaction goes through `q` — the `WithTx(tx)` copy — never `s.q`, which runs on the pool. This is [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s pool-inside-a-transaction trap wearing generated clothes: `s.q.TakePortions` would borrow a *different* connection, outside the transaction, and the rollback would not undo the decrement. The type system will not save you, because both handles have the same methods. The discipline is the same one sentence, third time lucky: inside the transaction, only the transaction's handle.

`run()` again does not change — `orders.NewPostgresStore(pool)` kept its signature. Race it:

```bash
# jollof at exactly 1 portion, then:
curl -s -X POST localhost:8080/orders -H "Content-Type: application/json" \
  -d '{"dishId":"1","quantity":1}' &
curl -s -X POST localhost:8080/orders -H "Content-Type: application/json" \
  -d '{"dishId":"1","quantity":1}'
wait

# and the twenty-for-five version: exactly five 201s, every run
```

One `201`, one `422` — and, for the skeptic keeping score across detours, this is now the third implementation of the last plate (pgx, GORM-raw, sqlc) with the statement intact in all three.

## Step 4: where sqlc stops — dynamic queries
<!-- bite: 613b0a35-da37-4ee1-a881-7e794a58330e -->

sqlc generates fixed statements. The listing lessons ahead (017–019) build queries whose *shape* depends on the request: an allow-listed sort column, optional filters assembling different `WHERE` clauses, `IN` lists of chosen size. A `.sql` file cannot be generated from runtime choices, and sqlc offers no dynamic builder — by design; it trades that flexibility for the schema check.

The honest adoption pattern is therefore hybrid *within* the store: sqlc for every fixed query (which is most of a CRUD API, and all of today's stores), hand-written pgx for the genuinely dynamic ones — a store can hold both a pool and a `Queries`, and [[backend/frameworks/net-http/03-designing-the-api-properly/017-listing-1|lesson 017]]'s listing code will say why, in detail, when it builds its first dynamic `WHERE` from an allow-list. Notice this is the same hybrid lesson as GORM's `Raw` and Prisma's `$queryRaw`, arrived at from the other direction: every approach ends up keeping raw SQL *somewhere*, and the skill is choosing where, deliberately, instead of pretending otherwise.

Two smaller seams, for completeness. sqlc will not write your migrations — your runner from [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|lesson 011]] still owns history (generation only *reads* it). And generated code is committed source: teams that skip regeneration drift into "the `.sql` says one thing, the Go runs another" — prevented by the CI check in step 5, not by hope.

## Step 5: keep generated code fresh — the CI check
<!-- bite: d2eb7fb6-fef5-407f-bb07-abad411d8f03 -->

Generated code rots the moment someone edits a `.sql` file and forgets step 4's regenerate. One line in CI closes the loop:

```bash
sqlc generate
git diff --exit-code -- internal/
```

Run it locally after every query change: a clean diff means committed generated code matches committed queries. In CI the same two lines fail the build on any drift ("regenerate and commit") — the generated-code equivalent of [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s query counting: a mechanical check replacing a memory-based one. (If your CI has no checkout diff to lean on, `sqlc vet` plus this generate-and-diff is the standard pairing; check your version's docs.)

Ent and Bun, named back in 014, get their one-paragraph revisit here: **Ent** earns its codegen when your domain is a graph with edge-level authorization rules its privacy layer can enforce — Mama Put's menu/orders are trees of depth one, so it would be ceremony without payoff. **Bun** earns its keep when you want structs-and-builder in Go code *without* a codegen step, accepting ORM behaviour (and its log-counting duties) in exchange. Neither is wrong; both are answers to questions this project hasn't asked yet. sqlc's pitch remains: boring, plain, generated Go around SQL you can read in the repository.

## The Go in this lesson
<!-- bite: e1dd0a83-6ad7-41b9-92f8-e8dd61f212a4 -->

1. **`WithTx(tx)`**: generated `Queries.WithTx` returns a copy bound to one `pgx.Tx`. Since a `pgx.Tx` satisfies the same exec/query interfaces as the pool, *every* generated method can run transactionally with no new API to learn.
2. **Explicit `Begin`/`Commit`/`Rollback`**: `BeginFunc` hid the ceremony because hand-written code only needed the callback. Generated code needs the handle, so the store spells out what [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s helper did for it — and `defer tx.Rollback(ctx)` after `Commit` returns `ErrTxClosed`, ignored by design.
3. **Scalar `:one`**: a query returning one column generates `(T, error)`, not a struct — `price` arrives ready to multiply. Multi-column `:one` generates the struct, as `CreateOrder` shows.
4. **Named-arg dedup**: `sqlc.arg('quantity')` used twice is one params field. The generated SQL still binds it at both `$` positions; sqlc numbers them for you.

## Your project so far
<!-- bite: 7ab4211a-17d3-42ce-8eb7-86ee6f796fa5 -->

```text
mama-put/
├── sqlc.yaml                          ← now two entries: menu (014c) + orders
├── internal/
│   ├── menu/{queries/dishes.sql, db/, postgres.go}   (from 014c, unchanged)
│   └── orders/
│       ├── queries/orders.sql         ← NEW: TakePortions, CreateOrder, GetOrder, SetOrderStatus
│       ├── db/                        ← NEW (generated, committed): orders.sql.go, models.go, db.go
│       └── postgres.go                ← REBUILT: pool kept for Begin; WithTx transaction;
│                                        scanOrder and the hand-written transaction gone
└── cmd/api/main.go                    ← still unchanged: both constructors kept their signatures
```

## Common mistakes
<!-- bite: e9fe6fe9-c03f-4576-a4db-757ac4043521 -->

1. **Calling `s.q` inside the transaction.** Pool queries run outside the tx on a different connection; the rollback won't cover them. Only the `WithTx` handle inside, ever — [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s trap, third costume.
2. **Forgetting the deferred rollback's twin: the commit.** `defer tx.Rollback(ctx)` without reaching `Commit` discards everything — including on the success path, if the early returns skip it. Structure the method so the happy path is the only way to commit.
3. **Editing generated files to "just add a method".** Methods in your own files are fine; edits inside `db/` are overwritten by the next generation. Change the `.sql`.
4. **Skipping the CI freshness check.** Drift between `.sql` and generated Go is silent, compiles, and ships. Generate-and-diff in CI is two lines; add them before you need them.
5. **Forcing dynamic queries into sqlc.** Listing endpoints need runtime-built SQL; shoehorning them into fixed statements (an `IN` list as thirty `narg`s) trades a codegen step for worse code. pgx for the dynamic few, sqlc for the fixed many.

## Check your understanding
<!-- bite: 3983c9cf-0795-4bea-8337-9e8674eeccdf -->

Try each one before you open the answer.

1. <!-- q: mcq id="3ade1c1d" -->
   Inside `PlaceTakingPortions`, someone calls `s.q.TakePortions(...)` instead of `q.TakePortions(...)` (the `WithTx` copy), then `q.CreateOrder(...)`, and the create fails. What is left in the database?

   - [ ] Nothing — both ran in the transaction, both rolled back
   - [x] A taken portion and no order: the update ran on a pool connection outside the transaction, and the rollback undoes only the insert
   - [ ] An order with no portions taken
   - [ ] A deadlock error, automatically retried

   <details><summary>Answer</summary>

   `s.q` is bound to the pool, so its statement runs outside the transaction (possibly on another connection) and commits immediately. The rollback covers only what `q` (the `WithTx` handle) did. This is [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s pool-in-transaction trap verbatim — the generated handle doesn't exempt you.

   </details>

2. <!-- q: gap id="7c3a8e39" answers="ErrNoRows" -->
   `TakePortions` matches no row (too late), so the generated `:one` call returns `pgx.___`, which the store maps to `ErrNotEnoughPortions` — the same translation [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]] made in `scanDish`.

   <details><summary>Answer</summary>

   `pgx.ErrNoRows`, matched with `errors.Is`. A `:one` query is a `QueryRow` under the generated hood; no row, that sentinel, every time.

   </details>

3. <!-- q: mcq id="f8f451e5" -->
   `TakePortions` returns `(int32, error)` directly, while `CreateOrder` returns a struct. Why the difference?

   - [ ] CreateOrder's author annotated it `:many` by mistake
   - [x] TakePortions selects one column (`RETURNING price_naira`), so sqlc generates a scalar; CreateOrder returns a whole row, so it generates the struct
   - [ ] sqlc returns scalars for UPDATEs and structs for INSERTs
   - [ ] The orders package was generated with different settings

   <details><summary>Answer</summary>

   sqlc shapes the return by the columns selected: one column → scalar, a row's columns → the model struct. Same annotation (`:one`), different projection — readable straight off the generated signature.

   </details>

4. <!-- q: open id="f65311ec" -->
   [[backend/frameworks/net-http/03-designing-the-api-properly/017-listing-1|Lesson 017]] will need a listing endpoint whose sort column and filters are chosen from an allow-list at request time. Why can't that query live in `orders.sql`, and what does the store do instead?

   <details><summary>Answer</summary>

   sqlc generates fixed statements; a `.sql` file can't be parameterised over *which* columns are sorted or which clauses exist. The store keeps both tools: sqlc for fixed queries, hand-written pgx for the dynamic listing (built from the allow-list, [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s rules). That hybrid is the adoption pattern, not a failure — the same place GORM kept `Raw` and Prisma kept `$queryRaw`, reached from the other side.

   </details>

5. <!-- q: open id="eaf4bfc2" -->
   A teammate edits `orders.sql`, runs the app (it compiles), and merges. Two weeks later the behaviour surprises everyone. Which two-line check would have caught it at merge time, and how?

   <details><summary>Answer</summary>

   `sqlc generate` followed by `git diff --exit-code -- internal/`, in CI. The teammate's committed generated code no longer matches their committed `.sql`, so generation rewrites it and the diff fails the build — with a "regenerate and commit" message instead of a wrong-behaviour bug report a fortnight later.

   </details>

## Practice
<!-- bite: d6e8d351-ea94-4256-8122-29f5d647d83c -->

1. Add a status-guard query the way [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s practice asked — only allow the next step. In sqlc: `-- name: SetOrderStatusFrom :one` with `UPDATE orders SET status = sqlc.arg('status') WHERE id = sqlc.arg('id') AND status = sqlc.arg('expected') RETURNING ...`. Use it in `SetStatus`, mapping `ErrNoRows` by first checking existence (`Find`): missing order → `ErrOrderNotFound`; existing but wrong step → a `bad-status-change` rule error (define it like 014a's `ErrDishHasOrders`). Regenerate, then double-tap two status changes at once.
2. Run the drift drill: edit a comment inside `orders.sql`'s SQL in a way that changes a generated string (add a harmless clause or change spacing in a literal the generator copies). Run `sqlc generate` and `git diff -- internal/orders/db/` — read the diff it wants. Revert or regenerate-and-commit, and confirm a clean tree passes the CI check.

**Done when** the race gives exactly five `201`s in twenty through generated code, a double-tap cannot skip a status step, the drift drill shows a non-empty diff *before* regeneration-commit and a clean tree after, and `sqlc generate` runs clean from a fresh checkout.

## Before moving on
<!-- bite: c98a620e-3fea-41c7-953c-7944102a96b2 -->

That completes the second detour: the same three stores — hand-written pgx, GORM, sqlc-generated — behind the same two interfaces, with the same SQL statement carrying the last plate in all three. You have also seen the honest seams on every side: GORM's traps and escape hatch, sqlc's fixed statements and freshness check. 014's spectrum was the map; you have now walked its two main roads in each language.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1: Lost Updates and Consistent Reads]] — restocks sent as changes, `SELECT ... FOR UPDATE` before deciding, and a summary whose numbers agree, all on the pgx stores. The detours do not block it; return to 014a–014d whenever a real project makes the choice urgent.

## Related
<!-- bite: 900dbd06-862c-43d9-b293-60186353b36f -->

- [[backend/frameworks/net-http/02-the-core-backend/014c-sqlc-1-dish-queries|Optional 014c]]: the menu half — annotations, generation, and the unchanged constructor
- [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: the hand-written transaction this replaces, statement for statement
- [[backend/frameworks/express/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM? (Express)]]: the same choice from the TypeScript side — Prisma and Drizzle, for contrast with GORM and sqlc

## About this lesson
<!-- bite: f2c39dca-8dc9-4366-bbf0-4fc8814f684a -->

- **Not run yet:** written on 2026-12-12 without executing the code (the WithTx race, the status guard query and the generate-diff CI check are unverified). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate, optional. Optional lesson 014d in [[backend/frameworks/net-http/index|net/http]], part 2 of 2 on sqlc, completing the optional ORM track (014a–014d). Written against Go 1.24, pgx v5, sqlc v2 config and PostgreSQL 17. Generated signatures (`WithTx`, scalar `:one`, params structs) follow your sqlc version's output; if yours differs, the generated file in your tree is the documentation to trust, with the workflow unchanged.
