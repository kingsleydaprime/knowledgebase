---
id: cc6d05cf-3bcf-4971-9f0e-90456d96e304
---

# Data with PostgreSQL 3: The Last Plate

Mama has one plate of jollof left, and Ada and Bayo press "order" at the same moment. Each request looks, sees one plate, and takes it. So how do we make sure exactly one of them gets the plate, even when two copies of the app are running?

## Before you start
<!-- bite: e5a9c82e-4242-4a37-b0b2-926a473363af -->

You should have the pool, the context on every query and the menu's `PostgresStore` from [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]].

After this lesson you will be able to:

1. Explain why "look, then take" in Go is a race, and why a mutex can't fix it once there's a database.
2. Look and take in one guarded `UPDATE`.
3. Use a transaction so taking the plate and writing the order happen together or not at all.
4. Swap the in-memory stores for Postgres in the composition root, without touching a rule.

## What a transaction is
<!-- bite: e3f40706-901a-4c62-aec2-1fc51b72cb2b -->

**A transaction is a group of SQL statements that the database treats as one: either all of them happen, or none of them do.** It starts with `BEGIN` and ends with `COMMIT` (keep everything) or `ROLLBACK` (undo everything).

This is part 3 of 3 on data. We use one guarded `UPDATE` and one transaction to give the last plate to exactly one customer, then switch the app over to Postgres.

## Where we stopped
<!-- bite: 8c406140-74f8-455e-adbb-47e5faea093a -->

The menu lives in Postgres, but orders are still in memory, and dishes now have a `portions_left` count that nothing takes from yet.

## Step 7: the last plate, with a transaction
<!-- bite: 33f49f8d-b79b-43ae-aba3-0d2d8c0f63b3 -->

Now the hard problem. Mama has 1 plate of jollof left. Ada and Bayo order at the same moment.

The obvious code looks like this:

```go
dish, _ := menu.Get(ctx, id)            // Ada sees 1 left. Bayo sees 1 left.
if dish.PortionsLeft < quantity { ... } // both pass
menu.Change(ctx, id, DishChanges{PortionsLeft: ptr(dish.PortionsLeft - quantity)}) // both set 0
orders.Add(ctx, ...)                     // two orders, one plate
```

Between "look" and "take", the other request slipped in. This is a **race condition**, and it's the kind of bug that never shows up when you test alone, then shows up every Friday at lunch. The mutex from [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]] can't help now: two copies of the app have two mutexes, and the plates are in the database.

## The fix, in two parts
<!-- bite: a73a2da4-91e4-4de7-b491-4d07dedca763 -->

**Part 1: look and take in one statement.**

```sql
UPDATE dishes
   SET portions_left = portions_left - $2
 WHERE id = $1 AND available AND portions_left >= $2
RETURNING price_naira
```

Postgres locks the row while it updates it. If Ada's update goes first, Bayo's **waits**; then Postgres checks `portions_left >= 1` again, finds 0, and updates **nothing**. No row comes back, so we know he was too late. The check and the change are one step that nobody can get between.

**Part 2: take the plate and write the order together.** If we take the portion and then the order insert fails (a bug, the server crashes in between), Mama's pot shows one plate fewer and nobody has an order. A transaction makes both happen, or neither.

pgx has a helper that does the whole dance: `pgx.BeginFunc` starts a transaction, runs your function, **commits** if it returns `nil`, and **rolls back** if it returns an error or panics. You can't forget the rollback, and the connection always goes back to the pool.

## The orders store
<!-- bite: 7bd59041-a11b-4009-b610-a3247f1037c7 -->

First the orders types, in `internal/orders/orders.go`. `Order` gets `ID int64` with `json:"id,string"`, `DishID int64` with `json:"dishId,string"`, and `CreatedAt time.Time`. `NewOrder.DishID` becomes `int64` with `` `json:"dishId,string" validate:"required,gt=0"` ``, so clients still send `"dishId": "1"`. And a new error:

```go
ErrNotEnoughPortions = apperr.New(apperr.RuleBroken, "not-enough-portions", "There isn't enough of that dish left for your order.")
```

The orders `Store` interface in `service.go` becomes:

```go
type Store interface {
	PlaceTakingPortions(ctx context.Context, dishID int64, quantity int) (Order, error)
	Find(ctx context.Context, id int64) (Order, error)
	SetStatus(ctx context.Context, id int64, to Status) (Order, error)
}
```

`internal/orders/postgres.go`:

```go
package orders

import (
	"context"
	"errors"
	"fmt"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"
)

type PostgresStore struct {
	pool *pgxpool.Pool
}

func NewPostgresStore(pool *pgxpool.Pool) *PostgresStore {
	return &PostgresStore{pool: pool}
}

const orderColumns = "id, dish_id, quantity, total_naira, status, created_at"

func scanOrder(row pgx.Row) (Order, error) {
	var o Order
	err := row.Scan(&o.ID, &o.DishID, &o.Quantity, &o.TotalNaira, (*string)(&o.Status), &o.CreatedAt)
	if errors.Is(err, pgx.ErrNoRows) {
		return Order{}, ErrOrderNotFound
	}
	return o, err
}

func (s *PostgresStore) PlaceTakingPortions(ctx context.Context, dishID int64, quantity int) (Order, error) {
	var order Order
	err := pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		var price int
		err := tx.QueryRow(ctx, `
			UPDATE dishes SET portions_left = portions_left - $2
			 WHERE id = $1 AND available AND portions_left >= $2
			RETURNING price_naira`,
			dishID, quantity).Scan(&price)
		if errors.Is(err, pgx.ErrNoRows) {
			return ErrNotEnoughPortions
		}
		if err != nil {
			return fmt.Errorf("take portions: %w", err)
		}

		order, err = scanOrder(tx.QueryRow(ctx, `
			INSERT INTO orders (dish_id, quantity, total_naira)
			VALUES ($1, $2, $3)
			RETURNING `+orderColumns,
			dishID, quantity, price*quantity))
		return err
	})
	if err != nil {
		return Order{}, err
	}
	return order, nil
}

func (s *PostgresStore) Find(ctx context.Context, id int64) (Order, error) {
	return scanOrder(s.pool.QueryRow(ctx, "SELECT "+orderColumns+" FROM orders WHERE id = $1", id))
}

func (s *PostgresStore) SetStatus(ctx context.Context, id int64, to Status) (Order, error) {
	return scanOrder(s.pool.QueryRow(ctx,
		"UPDATE orders SET status = $2 WHERE id = $1 RETURNING "+orderColumns, id, to))
}
```

## Inside the transaction, only `tx`
<!-- bite: 75e7edb5-5cdb-4101-a9f8-9eccdc89d26a -->

Inside `BeginFunc`, every query uses `tx`, **not** `s.pool`. That's the trap. A transaction lives on **one** connection. `s.pool.QueryRow` would borrow a different connection from the pool, outside the transaction, and the rollback wouldn't undo it.

The total is worked out from `price_naira` as the database returned it, inside the transaction, so even if the kitchen changes the price at that exact moment, the order is charged the price the plate was taken at.

You may notice the orders store writes to the `dishes` table, which "belongs" to the menu. That's a deliberate trade-off: one transaction can only span one database, and taking the plate and writing the order must be one transaction. Inside one service sharing one database, that's fine. [[backend/frameworks/net-http/07-more-than-one-service/061-splitting-out-a-microservice-1|Splitting Out a Microservice 1]], where the app becomes two services, is where table ownership gets strict.

## `Place` keeps its friendly checks
<!-- bite: e6636e33-9b60-4816-bfcf-6f2cde33f926 -->

The orders service's `Place` keeps its friendly checks (shop hours, quantity, "that dish doesn't exist", "that dish is finished"), then lets the store do the atomic part:

```go
func (s *Service) Place(ctx context.Context, in NewOrder) (Order, error) {
	hour := s.now().In(s.lagos).Hour()
	if hour < 7 || hour >= 21 {
		return Order{}, ErrShopClosed
	}
	if in.Quantity < 1 || in.Quantity > 20 {
		return Order{}, ErrBadQuantity
	}
	dish, err := s.dishes.Get(ctx, in.DishID)
	if err != nil {
		return Order{}, err
	}
	if !dish.Available {
		return Order{}, ErrDishUnavailable
	}
	return s.store.PlaceTakingPortions(ctx, in.DishID, in.Quantity)
}
```

The `dish.Available` check here gives a clearer message in the usual case. It isn't what keeps us safe: the dish could become unavailable a millisecond after this check. The `WHERE ... AND available` in the `UPDATE` is what's actually safe. When the two disagree, the database wins, and the customer gets `not-enough-portions`.

## Step 8: one change in the composition root
<!-- bite: ea35b035-888c-4c1a-87bc-9f17d665a103 -->

`run` in `cmd/api/main.go` builds the pool and the Postgres stores. Here's the middle of it:

```go
dbURL := getenv("DATABASE_URL")
if dbURL == "" {
	return errors.New("DATABASE_URL is not set")
}
pool, err := db.Open(context.Background(), dbURL)
if err != nil {
	return err
}
defer pool.Close()

menuService := menu.NewService(menu.NewPostgresStore(pool))
orderService, err := orders.NewService(orders.NewPostgresStore(pool), menuService, time.Now)
if err != nil {
	return err
}
```

Remove `startingMenu`: the seed does that job now. Add `"context"` and `"mamaput/internal/db"` to the imports.

`defer pool.Close()` only works because `run` **returns** instead of calling `os.Exit` ([[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]]). When the server stops, `run` returns, the deferred close runs, and every connection is closed politely.

And the promise from [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] came true: `menu.Service` and `orders.Service` didn't need to know a database arrived. Their interfaces changed (context and errors, which every real store needs), but no rule moved.

## Trying the last plate
<!-- bite: 688f44f9-2fbc-43ea-bc64-b0364f383b2b -->

```bash
make run
```

In another terminal, set jollof to exactly 1 portion, then send two orders at the same moment. The `&` runs the first in the background:

```bash
curl -s -X PATCH localhost:8080/menu/1 -H "X-Staff-Key: mama-secret" \
  -H "Content-Type: application/json" -d '{"portionsLeft":1}'

curl -s -X POST localhost:8080/orders -H "Content-Type: application/json" \
  -d '{"dishId":"1","quantity":1}' &
curl -s -X POST localhost:8080/orders -H "Content-Type: application/json" \
  -d '{"dishId":"1","quantity":1}'
wait
```

Predict before you run it: how many get a `201`, and what does the other one get? Exactly one gets the order. The other gets a 422 problem with `code: "not-enough-portions"`. Run it ten times; it's never two.

![One plate of jollof, Ada and Bayo order at the same moment. Look then take, in Go: both Get 1 left, both set 0 and insert an order, so 2 orders for 1 plate. Guarded UPDATE in a transaction: Ada's UPDATE matches, 1 becomes 0, her order is inserted and committed, she gets 201; Bayo's UPDATE waited for the row lock, re-checks 0 >= 1, which is false, gets no row back, and he gets 422 not-enough-portions](../../../images/nh-last-plate.svg)

Then stop the server, start it again, and `curl localhost:8080/orders/1`. The order is still there. Okay!!!!! Mama's notebook works.

## Do you need an ORM?
<!-- bite: eedf0150-bdff-4966-84a9-8a379cc7681e -->

In many languages, the next step would be an **ORM**, a library that writes SQL for you from your types. Go has them (GORM is the best known), and many experienced Go teams avoid them *for their core queries* — the SQL an ORM writes is SQL you didn't write and can't easily see, and the moments it matters most (the guarded `UPDATE` above, a careful `JOIN`, a query that must use an index) are exactly where it gets in the way.

What Go teams reach for instead, once there are many queries, is **sqlc**: you write the SQL in `.sql` files, and sqlc **generates** the Go functions and structs for each query, checked against your migrations. You keep plain SQL and lose the hand-written `Scan` lines. It's a good next step for Mama Put API, and nothing in this lesson's design would change: sqlc's code would sit inside `PostgresStore`, behind the same `Store` interfaces. There are **optional lessons right after this one** that build both roads — GORM (013b–013c) and sqlc (013d–013e) — behind these same `Store` interfaces, traps, `Raw` escapes and all. [[backend/frameworks/net-http/02-the-core-backend/013a-do-you-need-an-orm|Optional 013a: Do You Need an ORM?]] is the choosing lesson; the main track continues at 014 with pgx whenever you're ready (or never, if a detour convinces you).

You'll also see `database/sql` in older code and tutorials. It's the standard library's interface for every SQL database, and pgx can be used through it. We use pgx directly because Mama Put API only ever talks to Postgres, and pgx's own API is faster and gives us things `database/sql` can't, like `BeginFunc` and Postgres's own types.

## The Go in this lesson
<!-- bite: 27d985db-949f-4fe5-a755-eedc63f8f6d7 -->

1. **`(*string)(&o.Status)`**: A **conversion** between pointer types. `Status` is built on `string`, so a `*Status` can be converted to a `*string`, and `Scan` fills the status through it.
2. **`pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error { ... })`**: Passes a function that does the work. The outer `order` variable is set inside it (a closure, as in [[backend/frameworks/net-http/02-the-core-backend/005-structuring-a-go-service|Structuring a Go Service]]), and used after.
3. **`errors.Is(err, pgx.ErrNoRows)`**: pgx's sentinel for "the query matched no row". Here it means the guarded `UPDATE` found too few plates, so we return our own `ErrNotEnoughPortions` instead.
4. **`curl ... &` then `wait`**: Shell, not Go. `&` runs a command in the background so the next one starts at once; `wait` waits for every background command to finish.

## Your project so far
<!-- bite: 8f44157e-b5f4-442b-b1c7-80feeed411e3 -->

```text
mama-put/
├── .env                         ← NEW: DATABASE_URL, STAFF_KEY (never committed)
├── .env.example                 ← NEW: the same names with fake values (committed)
├── .gitignore                   ← /api, /migrate, .env
├── Makefile                     ← NEW: run, migrate, seed, test, with .env loaded
├── go.mod                       ← now requires github.com/jackc/pgx/v5
├── go.sum
├── migrations/
│   ├── migrations.go            ← NEW: //go:embed *.sql into FS
│   ├── 001_create_dishes.sql    ← NEW: dishes, with portions_left and CHECKs
│   └── 002_create_orders.sql    ← NEW: orders, with a foreign key to dishes
├── cmd/
│   ├── api/
│   │   └── main.go              ← run opens the pool and builds the Postgres stores
│   └── migrate/
│       └── main.go              ← NEW: runs the migrations; -seed adds the starting menu
└── internal/
    ├── apperr/
    │   └── apperr.go
    ├── app/
    │   └── app.go
    ├── db/
    │   ├── db.go                ← NEW: Open (pool settings and a ping)
    │   └── migrate.go           ← NEW: Migrate (advisory lock, one transaction per file), Seed
    ├── httpx/
    │   ├── errors.go
    │   ├── json.go              ← PathID returns an int64
    │   ├── middleware.go
    │   └── requestid.go
    ├── menu/
    │   ├── menu.go              ← Dish has int64 ID, PortionsLeft, CreatedAt
    │   ├── store.go             ← MemoryStore, updated to the new Store (for tests)
    │   ├── postgres.go          ← NEW: PostgresStore, with COALESCE for PATCH
    │   ├── service.go           ← ListFilter; Store takes ctx and returns errors
    │   ├── service_test.go
    │   └── handlers.go          ← passes r.Context() to the service
    └── orders/
        ├── orders.go            ← int64 IDs, CreatedAt, ErrNotEnoughPortions
        ├── postgres.go          ← NEW: PostgresStore; the last-plate transaction
        ├── service.go           ← Store interface: PlaceTakingPortions, Find, SetStatus
        ├── service_test.go      ← a fakeStore replaces the old memory store
        └── handlers.go
```

The orders `MemoryStore` is gone. A store that takes portions from a menu it can't see wasn't worth keeping; the service tests use a small fake store in the test file instead (see the practice), and [[backend/frameworks/net-http/04-who-can-do-what/034-testing-1|Testing 1]] tests the real transaction against a real Postgres.

## Common mistakes
<!-- bite: 27e76dc5-5805-4add-9c9c-ea8a575c95a1 -->

1. **Pasting values into SQL.** `fmt.Sprintf("... WHERE id = %s", id)` is SQL injection waiting to happen. Always `$1` and an argument.
2. **Using the pool inside a transaction.** `s.pool.QueryRow` inside `BeginFunc` runs outside the transaction. Use `tx` for everything in it.
3. **Forgetting `rows.Close()`.** The connection never goes back, and after ten requests the pool is empty and every request hangs.
4. **Not checking `rows.Err()`.** A failure partway through reading looks like a short list.
5. **Check-then-act.** Reading a value, deciding in Go, then writing it back is a race. Put the condition in the `UPDATE`'s `WHERE`.
6. **`context.Background()` in handlers.** Pass `r.Context()`, so a client who leaves stops the query.
7. **Editing a migration that's already run.** It won't run again, so the change never happens anywhere that already ran it. Write a new one.
8. **Committing `.env`.** A password in git stays in its history forever. If it happens, change the password.
9. **A huge `MaxConns`.** More connections don't make Postgres faster; past a point they make it slower, and three copies of the app can use up its limit.

## Check your understanding
<!-- bite: e9cacd7f-757e-4fb4-81d5-ee6f87611a11 -->

Try each one before you open the answer.

1. <!-- q: open id="ee2455e2" -->
   Inside `PlaceTakingPortions`, someone runs the `UPDATE` with `s.pool.QueryRow` and the `INSERT` with `tx.QueryRow`. The `INSERT` then fails. What is left in the database?

   <details><summary>Answer</summary>

   The `UPDATE` ran on another connection, outside the transaction, and was kept at once. The rollback undoes only the insert, so a portion is gone and there's no order for it.

   </details>

2. <!-- q: mcq id="6a592767" -->
   Mama runs two copies of the app behind a load balancer. Ada's order reaches copy A and Bayo's reaches copy B, for the last plate. Does the guarded `UPDATE` still give the plate to only one of them?

   - [x] Yes: both `UPDATE`s go to the same Postgres, which locks the row and re-checks `portions_left >= $2` for the second one
   - [ ] No: each copy has its own mutex, so both win
   - [ ] Only if both copies share one pool
   - [ ] Only if the load balancer sends both orders to the same copy

   <details><summary>Answer</summary>

   The protection is in the database (the row lock and the `WHERE`), not in the app. However many copies there are, the database handles the two updates one after the other.

   </details>

3. <!-- q: exact id="e0f7fca8" answer="5" -->
   Jollof has `portionsLeft` 5. Twenty customers each order 1 plate at the same moment, through the guarded `UPDATE`. How many get a 201?

   <details><summary>Answer</summary>

   5. Postgres runs the updates one at a time; the first five find `portions_left >= 1` and take a plate, and the other fifteen match no row and get 422 `not-enough-portions`.

   </details>

4. <!-- q: mcq id="6c67085f" -->
   `Place` checks `dish.Available` before calling the store, and the `UPDATE` also has `WHERE ... AND available`. The kitchen marks jollof finished a millisecond after `Place`'s check passed. What does the customer get?

   - [x] 422 `not-enough-portions`, because the `UPDATE`'s `WHERE` is the check that actually holds
   - [ ] 201, because `Place` already checked
   - [ ] 422 `dish-unavailable`
   - [ ] 500, because the two checks disagree

   <details><summary>Answer</summary>

   The check in Go only gives a clearer message in the usual case. Between it and the `UPDATE`, anything can change. When they disagree, the database wins.

   </details>

5. <!-- q: mcq id="d899c389" -->
   Mama Put API now has many queries, and the team is tired of writing `Scan` lines by hand. What does the lesson suggest?

   - [x] sqlc: write the SQL in `.sql` files and let it generate the Go functions, behind the same `Store` interfaces
   - [ ] GORM, so nobody writes SQL again
   - [ ] Switch to `database/sql`
   - [ ] Build SQL with `fmt.Sprintf` to save typing

   <details><summary>Answer</summary>

   sqlc keeps plain SQL, which matters for queries like the guarded `UPDATE`, and drops the hand-written `Scan` lines. An ORM writes SQL you can't easily see, and `fmt.Sprintf` is SQL injection.

   </details>

## Practice
<!-- bite: 37690a14-d5be-4b5b-ba88-abd339f2cb1e -->

1. Update `menu.MemoryStore` to the new `menu.Store` interface (context first, errors returned, `int64` IDs, `ListFilter`), and make the menu service tests from [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] pass again.
2. Write a `fakeStore` in `internal/orders/service_test.go` that satisfies `orders.Store`: `PlaceTakingPortions` looks the dish up in `testMenu`, works out the total and returns an order. Update the tests from [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] to pass `context.Background()` and `int64` IDs. Add a test case where the fake store returns `ErrNotEnoughPortions`, and check `Place` passes it up.
3. Make status changes safe in SQL. Change `SetStatus` so the `UPDATE` only matches allowed moves: `WHERE id = $1 AND status = $3`, where the service passes the status that must come before (`pending` before `ready`, `ready` before `collected`). If no row comes back, the service must tell "no such order" (a `Find` that fails) from "wrong status" (`ErrBadStatusChange`). Then two kitchen staff tapping at once can't skip a step.
4. Write `migrations/003_add_dish_description.sql`, adding an optional `description text` column, at most 300 characters. Run `make migrate`. Then carry it through: the types, `dishColumns`, `scanDish`, the insert and the update.
5. Try the race with 20 orders for 5 portions: set `portionsLeft` to 5, then `for i in $(seq 20); do curl -s -o /dev/null -w "%{http_code}\n" -X POST ... & done; wait`. Count the 201s.

**Done when** `make test` passes, `make migrate` applies only `003`, a dish with a description survives a restart, the status can't go backwards even with two requests at once, and the 20-for-5 test gives exactly five 201s.

## Before moving on
<!-- bite: 1f94ed8f-d69f-4bac-b687-2bc2d62d3be0 -->

Mama Put API now keeps everything in Postgres. Data survives restarts, two copies of the app agree, every query stops when its client leaves, and the last plate goes to exactly one customer.

The last plate needed one guarded statement. Not every race is that tidy. Two kitchen staff editing the same dish can still overwrite each other, and a long report can see the menu change halfway through.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/014-transactions-and-isolation-1|Transactions and Isolation 1: Lost Updates and Consistent Reads]]. What other requests see while a transaction is open, and how to stop one update quietly wiping out another.

## Related
<!-- bite: e58f0fdd-1b2c-4ac6-98d9-38e9b4bfa94e -->

- [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Previous: Data with PostgreSQL 2]]
- [[backend/05-database-internals/index|Database Internals]] — the ideas in any framework: indexes, plans, transactions, isolation, N+1, pools and migrations
- [[databases/index|Databases]] — how Postgres works inside: indexes, transactions and locks
- [[languages/02-go/08-context|Context]] — cancellation and deadlines in the Go course
- [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|The same lesson in Express]]

## About this lesson
<!-- bite: a15caaf6-d8e6-4d62-a138-3dd720fc5f5a -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, quiz) without running the code again.
- **Level:** Intermediate. Lesson 13, part 3 of 3 on data with PostgreSQL, in [[backend/frameworks/net-http/index|net/http]]. Covers the last-plate race, a guarded `UPDATE`, `pgx.BeginFunc` transactions, the orders `PostgresStore`, the composition root on Postgres, and ORMs versus sqlc. Written for Go 1.24 or later, pgx v5 and PostgreSQL 17.
- **History:** rewritten in November 2026 from an older reference note, "Database Access"; split from the single "Data with PostgreSQL" lesson on 2026-12-10.
