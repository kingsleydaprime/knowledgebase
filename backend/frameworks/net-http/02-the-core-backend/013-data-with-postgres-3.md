---
id: cc6d05cf-3bcf-4971-9f0e-90456d96e304
---

# Data with PostgreSQL 3: The Last Plate

**This lesson carries on from [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2: The Pool and a Real Repository]].**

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

Between "look" and "take", the other request slipped in. This is a **race condition**, and it's the kind of bug that never shows up when you test alone, then shows up every Friday at lunch. The mutex from lesson 2 can't help now: two copies of the app have two mutexes, and the plates are in the database.

The fix has two parts.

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

Inside `BeginFunc`, every query uses `tx`, **not** `s.pool`. That's the trap. A transaction lives on **one** connection. `s.pool.QueryRow` would borrow a different connection from the pool, outside the transaction, and the rollback wouldn't undo it.

The total is worked out from `price_naira` as the database returned it, inside the transaction, so even if the kitchen changes the price at that exact moment, the order is charged the price the plate was taken at.

You may notice the orders store writes to the `dishes` table, which "belongs" to the menu. That's a deliberate trade-off: one transaction can only span one database, and taking the plate and writing the order must be one transaction. Inside one service sharing one database, that's fine. Lesson 25, where the app becomes two services, is where table ownership gets strict.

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

`defer pool.Close()` only works because `run` **returns** instead of calling `os.Exit` (lesson 5). When the server stops, `run` returns, the deferred close runs, and every connection is closed politely.

And the promise from lesson 5 came true: `menu.Service` and `orders.Service` didn't need to know a database arrived. Their interfaces changed (context and errors, which every real store needs), but no rule moved.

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

Then stop the server, start it again, and `curl localhost:8080/orders/1`. The order is still there. Okay!!!!! Mama's notebook works.

## Do you need an ORM?
<!-- bite: eedf0150-bdff-4966-84a9-8a379cc7681e -->

In many languages, the next step would be an **ORM**, a library that writes SQL for you from your types. Go has them (GORM is the best known), and most experienced Go teams avoid them. The SQL an ORM writes is SQL you didn't write and can't easily see, and the moments it matters most (the guarded `UPDATE` above, a careful `JOIN`, a query that must use an index) are exactly where it gets in the way.

What Go teams reach for instead, once there are many queries, is **sqlc**: you write the SQL in `.sql` files, and sqlc **generates** the Go functions and structs for each query, checked against your migrations. You keep plain SQL and lose the hand-written `Scan` lines. It's a good next step for Mama Put API, and nothing in this lesson's design would change: sqlc's code would sit inside `PostgresStore`, behind the same `Store` interfaces.

You'll also see `database/sql` in older code and tutorials. It's the standard library's interface for every SQL database, and pgx can be used through it. We use pgx directly because Mama Put API only ever talks to Postgres, and pgx's own API is faster and gives us things `database/sql` can't, like `BeginFunc` and Postgres's own types.

## The Go in this lesson
<!-- bite: 27d985db-949f-4fe5-a755-eedc63f8f6d7 -->

1. **`//go:embed *.sql`** above **`var FS embed.FS`**: A directive that copies matching files into the program when it's built. The comment must sit right above the variable, with no space after `//`.
2. **`fs.FS`, `fs.ReadDir`, `fs.ReadFile`**: `fs.FS` is the standard interface for "a set of files", whether on disk, embedded, or made up in a test. `ReadDir` lists a folder (sorted by name); `ReadFile` reads one file.
3. **`7_212_026`**: Underscores in a number literal are allowed and ignored, just to make long numbers readable.
4. **`defer conn.Exec(context.Background(), ...)`**: You can defer any call. We use `context.Background()` (a context that's never cancelled) for the unlock, so it still runs even if `ctx` was cancelled.
5. **`flag.Bool("seed", false, "...")`** and **`*seed`**: Declares a command-line option and returns a **pointer** to its value, which is filled in by `flag.Parse()`. You read it with `*seed`.
6. **`cfg.MaxConns = 10`**: Setting a field on the config struct `ParseConfig` returned. `MaxConns` is an `int32`; an untyped constant like `10` fits any number type.
7. **`ctx, cancel := context.WithTimeout(ctx, 5*time.Second)`** and **`defer cancel()`**: Makes a context that's cancelled after 5 seconds. Always call `cancel` when you're done, which `defer` guarantees, or the timer lingers.
8. **`rows.Next()`, `rows.Scan(...)`, `rows.Err()`, `defer rows.Close()`**: The four parts of reading many rows. `Next` moves to the next row and returns false at the end.
9. **`row.Scan(&d.ID, &d.Name, ...)`**: `Scan` takes any number of pointers (a variadic `...any`) and fills each one from a column, in order.
10. **`func scanDish(row pgx.Row)`**: `pgx.Row` is an interface with one method, `Scan`. Both a single row from `QueryRow` and `rows` from `Query` have that method, so one helper reads both.
11. **`` `json:"id,string"` ``**: The `,string` option writes a number as a JSON string, and reads it back from one.
12. **`(*string)(&o.Status)`**: A **conversion** between pointer types. `Status` is built on `string`, so a `*Status` can be converted to a `*string`, and `Scan` fills the status through it.
13. **`pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error { ... })`**: Passes a function that does the work. The outer `order` variable is set inside it (a closure, as in lesson 4), and used after.
14. **`tag.RowsAffected()`**: `Exec` returns a **command tag** describing what happened; `RowsAffected` says how many rows the statement changed.
15. **`"SELECT " + dishColumns + " FROM ..."`** with raw strings: Joining strings to build SQL is only ever done with constants written in the code, never with input.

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

The orders `MemoryStore` is gone. A store that takes portions from a menu it can't see wasn't worth keeping; the service tests use a small fake store in the test file instead (see the practice), and lesson 16 tests the real transaction against a real Postgres.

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

1. What would go wrong if `PlaceTakingPortions` ran the `UPDATE` with `s.pool.QueryRow` and the `INSERT` with `tx.QueryRow`?
2. Mama runs two copies of the app behind a load balancer. Does the last-plate fix still work? Why?
3. A customer's phone loses signal while `GET /menu` is waiting on a slow query. What happens to the query, and why?
4. A client sends `PATCH /menu/1` with `{"name":"x', price_naira = 1 --"}`. What happens?
5. Why does `Migrate` take an advisory lock?

<details>
<summary>Answers, after your attempt</summary>

1. The `UPDATE` would run on another connection, outside the transaction, and be kept at once. If the `INSERT` then failed, the transaction would roll back the insert, but the plate would stay taken: a portion gone and no order.
2. Yes. The protection is in Postgres (the row lock and the `WHERE portions_left >= $2`), not in the app. Both copies send their `UPDATE` to the same database, which handles them one after the other.
3. The server notices the connection closed and cancels `r.Context()`. The handler passed that context to the query, so pgx tells Postgres to cancel it, and the connection goes back to the pool for the next customer.
4. Validation passes (it's a string under 80 characters), and the dish is renamed to exactly that text. The name went in as `$2`, a value, so it was never read as SQL. Mama may not love the dish's new name, but the price is untouched.
5. So that two copies of the app starting at the same time (as happens in a deploy) don't both run the same migration. The second waits until the first has finished, then finds nothing left to do.

</details>

## Practice
<!-- bite: 37690a14-d5be-4b5b-ba88-abd339f2cb1e -->

1. Update `menu.MemoryStore` to the new `menu.Store` interface (context first, errors returned, `int64` IDs, `ListFilter`), and make the menu service tests from lesson 5 pass again.
2. Write a `fakeStore` in `internal/orders/service_test.go` that satisfies `orders.Store`: `PlaceTakingPortions` looks the dish up in `testMenu`, works out the total and returns an order. Update the lesson 5 tests to pass `context.Background()` and `int64` IDs. Add a test case where the fake store returns `ErrNotEnoughPortions`, and check `Place` passes it up.
3. Make status changes safe in SQL. Change `SetStatus` so the `UPDATE` only matches allowed moves: `WHERE id = $1 AND status = $3`, where the service passes the status that must come before (`pending` before `ready`, `ready` before `collected`). If no row comes back, the service must tell "no such order" (a `Find` that fails) from "wrong status" (`ErrBadStatusChange`). Then two kitchen staff tapping at once can't skip a step.
4. Write `migrations/003_add_dish_description.sql`, adding an optional `description text` column, at most 300 characters. Run `make migrate`. Then carry it through: the types, `dishColumns`, `scanDish`, the insert and the update.
5. Try the race with 20 orders for 5 portions: set `portionsLeft` to 5, then `for i in $(seq 20); do curl -s -o /dev/null -w "%{http_code}\n" -X POST ... & done; wait`. Count the 201s.

**Done when** `make test` passes, `make migrate` applies only `003`, a dish with a description survives a restart, the status can't go backwards even with two requests at once, and the 20-for-5 test gives exactly five 201s.

## Before moving on
<!-- bite: 1f94ed8f-d69f-4bac-b687-2bc2d62d3be0 -->

Mama Put API now keeps everything in Postgres. Data survives restarts, two copies of the app agree, every query stops when its client leaves, and the last plate goes to exactly one customer.

But think about six months from now. Thousands of orders. The kitchen screen asks for every order and gets **all of them** in one response: slow for us, slow for the phone, and mostly useless. The kitchen wants "pending orders, newest first, 20 at a time". Customers want "rice dishes under ₦2,000". That's pagination, filtering, searching and sorting, and the next lesson builds them, safely, on top of SQL.

## Related
<!-- bite: e58f0fdd-1b2c-4ac6-98d9-38e9b4bfa94e -->

- [[backend/frameworks/net-http/03-designing-the-api-properly/016-listing-1|Next: Pagination, Filtering, Searching, Sorting and Field Selection]]
- [[backend/05-database-internals/index|Database Internals]] — the ideas in any framework: indexes, plans, transactions, isolation, N+1, pools and migrations
- [[databases/index|Databases]] — how Postgres works inside: indexes, transactions and locks
- [[languages/02-go/08-context|Context]] — cancellation and deadlines in the Go course
- [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|The same lesson in Express]]

## About this lesson
<!-- bite: a15caaf6-d8e6-4d62-a138-3dd720fc5f5a -->

**Level:** Intermediate. Lesson 8 of the [[backend/frameworks/net-http/index|net/http]] subject. Written for Go 1.24 or later, pgx v5 and PostgreSQL 17. Rewritten in November 2026 from an older reference note, "Database Access".

Split from the old lesson *Data with PostgreSQL* on 2026-12-10 into 3 parts, without re-checking the content; this is part 3. Earlier parts: [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1: Tables and Migrations]], [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2: The Pool and a Real Repository]].
