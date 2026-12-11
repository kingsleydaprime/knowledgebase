---
id: c480bcb8-cc11-46d4-b361-6f2250d0515a
---

# Data with PostgreSQL 2: The Pool and a Real Repository

In part 1 Postgres got its tables, but the app still can't reach them. Opening a connection to a database is slow, and every customer needs one. So how does a Go server keep a few connections ready, and how does it send queries that no customer's text can turn into an attack?

## Before you start
<!-- bite: 89e1ee05-b18b-41cc-93ca-f56b520e13d4 -->

You should have Postgres running in its container, the `.env` and `Makefile`, and the migrations and runner from [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]].

After this lesson you will be able to:

1. Open a properly sized pool, and check the database answers at start-up.
2. Pass the request's context to every query, and say what that buys you.
3. Write a store with `Query`, `QueryRow`, `Exec` and `RETURNING`.
4. Query with placeholders, and explain exactly why pasting values into SQL is dangerous.

## What a connection pool is
<!-- bite: 74dc0abe-8fab-4563-a6e7-91d96580d1d1 -->

**A connection pool is a small set of open connections to the database that requests borrow for one query and give back, so no request waits for a new connection to be opened.**

This is part 2 of 3 on data. We open the pool, put a context on every query, and write the real menu store in SQL. The last plate, with a transaction, is part 3.

## Where we stopped
<!-- bite: f42e4f56-f497-487c-9317-62a086eee735 -->

`cmd/migrate` calls `db.Open`, which doesn't exist yet, so `make migrate` can't run. And the menu and orders stores are still the in-memory ones, so the tables sit empty.

## Step 4: the pool
<!-- bite: cca446e5-b64d-4a39-83e9-b710c0e9d4a3 -->

Part 1's `cmd/migrate` called `db.Open`. Here it is, `internal/db/db.go`:

```go
// Package db opens the database and runs migrations.
package db

import (
	"context"
	"fmt"
	"time"

	"github.com/jackc/pgx/v5/pgxpool"
)

func Open(ctx context.Context, url string) (*pgxpool.Pool, error) {
	cfg, err := pgxpool.ParseConfig(url)
	if err != nil {
		return nil, fmt.Errorf("read DATABASE_URL: %w", err)
	}
	cfg.MaxConns = 10
	cfg.MinConns = 2
	cfg.MaxConnLifetime = time.Hour
	cfg.MaxConnIdleTime = 15 * time.Minute

	pool, err := pgxpool.NewWithConfig(ctx, cfg)
	if err != nil {
		return nil, fmt.Errorf("create the pool: %w", err)
	}

	pingCtx, cancel := context.WithTimeout(ctx, 5*time.Second)
	defer cancel()
	if err := pool.Ping(pingCtx); err != nil {
		pool.Close()
		return nil, fmt.Errorf("reach the database: %w", err)
	}
	return pool, nil
}
```

## The pool settings, one by one
<!-- bite: 22983926-50f3-42f8-b87b-854e5211001b -->

The pool settings decide whether you survive a busy lunchtime, so each one deserves a sentence:

1. **`MaxConns = 10`**: at most 10 connections open at once. When all 10 are busy, the next query **waits** for one to come free. That's on purpose. Postgres can only handle so many connections (100 by default, shared by everything), and each costs it memory. If you run 3 copies of the app with 10 each, that's 30. Ten busy connections can serve a surprising number of requests, because most queries take a millisecond or two.
2. **`MinConns = 2`**: keep 2 open even when quiet, so the first request after a lull doesn't wait for a new connection.
3. **`MaxConnLifetime = time.Hour`**: replace each connection after an hour. Connections that live forever can collect problems, and when the database moves (a failover), old connections keep pointing at the old place.
4. **`MaxConnIdleTime`**: close connections nobody has used for 15 minutes.

## The ping, and the first migration
<!-- bite: 6be03529-37f7-40f7-831f-f7612a99b4ff -->

The **ping** at the end checks the database actually answers, with a 5-second limit, **at start-up**. Without it, a wrong password would only show up when the first customer opens the menu. Like the staff key in [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]]: fail loudly at start, not quietly later.

Run the migrations and the seed now:

```bash
make migrate
# applied 001_create_dishes.sql
# applied 002_create_orders.sql

make migrate
# (nothing: both have already run)

make seed
```

## Step 5: every query gets a context
<!-- bite: 997bacd7-e26e-444a-be5c-1d814e34e703 -->

Before writing the store, one change to every store method, service method and interface: they all take a `context.Context` first, and they all return an `error`.

Why the context? Look at what happens without it. A customer opens the menu on a bad connection and gives up after 3 seconds. Your handler is still waiting on the database, and will be for as long as the query takes, holding a connection the next customer needs. With the context, the moment the client goes away, `r.Context()` is **cancelled**, pgx notices, tells Postgres to stop the query, and the connection goes back to the pool. [[backend/frameworks/net-http/04-who-can-do-what/031-security-2|Security 2]] adds a deadline to every request, and the same context carries it into every query, with no extra code.

Why the error? Because a database can fail in ways memory couldn't: the network drops, Postgres restarts, a query times out. Every call to it can fail, so every call returns an error.

The rule in Go is simple: **a function that does I/O (network, disk, database) takes a context as its first argument, called `ctx`.** Never store a context in a struct; pass it down.

## The new menu store interface
<!-- bite: 686e83b8-55c1-47b7-866d-6d99f4a5e8c1 -->

Here's the new menu `Store` interface in `internal/menu/service.go`:

```go
type ListFilter struct {
	OnlyAvailable bool
	OnlySpecials  bool
}

type Store interface {
	List(ctx context.Context, f ListFilter) ([]Dish, error)
	Find(ctx context.Context, id int64) (Dish, error)
	Add(ctx context.Context, in NewDish) (Dish, error)
	Update(ctx context.Context, id int64, ch DishChanges) (Dish, error)
	Remove(ctx context.Context, id int64) error
}
```

Three other things changed:

1. **IDs are `int64` now.** That's what `bigint` is. The Postgres store returns real numbers, and `httpx.PathID` returns the parsed `int64` instead of the string (change its return type, and `return n, nil`).
2. **`Find` returns an error, not a bool.** "Not found" is `ErrDishNotFound`; anything else is a real failure. Two outcomes no longer fit in a bool.
3. **`Update` takes the changes, not a function.** In [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]], the store ran your function while holding its lock. A database can't run Go code; the change has to be said in SQL.

## The menu types, with real IDs
<!-- bite: 0a676a7a-5c13-488a-9eae-d3d72c0ecdef -->

And the types in `internal/menu/menu.go`:

```go
type Dish struct {
	ID           int64     `json:"id,string"`
	Name         string    `json:"name"`
	PriceNaira   int       `json:"priceNaira"`
	Available    bool      `json:"available"`
	Special      bool      `json:"special"`
	PortionsLeft int       `json:"portionsLeft"`
	CreatedAt    time.Time `json:"createdAt"`
}

type NewDish struct {
	Name         string `json:"name"         validate:"required,max=80"`
	PriceNaira   int    `json:"priceNaira"   validate:"required,gt=0,lte=1000000"`
	Special      bool   `json:"special"`
	PortionsLeft int    `json:"portionsLeft" validate:"gte=0,lte=1000"`
}

type DishChanges struct {
	Name         *string `json:"name"         validate:"omitempty,min=1,max=80"`
	PriceNaira   *int    `json:"priceNaira"   validate:"omitempty,gt=0,lte=1000000"`
	Available    *bool   `json:"available"`
	Special      *bool   `json:"special"`
	PortionsLeft *int    `json:"portionsLeft" validate:"omitempty,gte=0,lte=1000"`
}
```

Look at `json:"id,string"`. The `,string` option tells `encoding/json` to write this number **as a JSON string**: `"id":"2"`, exactly as before. Clients built against [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]] see no change. It's also kind to JavaScript, which can't hold every `int64` exactly as a number.

## Step 6: the menu store, for real
<!-- bite: 509eef33-0c64-4162-b8e9-71b8f688047f -->

`internal/menu/postgres.go`:

```go
package menu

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

const dishColumns = "id, name, price_naira, available, special, portions_left, created_at"

func scanDish(row pgx.Row) (Dish, error) {
	var d Dish
	err := row.Scan(&d.ID, &d.Name, &d.PriceNaira, &d.Available, &d.Special, &d.PortionsLeft, &d.CreatedAt)
	if errors.Is(err, pgx.ErrNoRows) {
		return Dish{}, ErrDishNotFound
	}
	return d, err
}

func (s *PostgresStore) List(ctx context.Context, f ListFilter) ([]Dish, error) {
	rows, err := s.pool.Query(ctx, `
		SELECT `+dishColumns+` FROM dishes
		 WHERE ($1 = false OR available)
		   AND ($2 = false OR special)
		 ORDER BY id`,
		f.OnlyAvailable, f.OnlySpecials)
	if err != nil {
		return nil, fmt.Errorf("list dishes: %w", err)
	}
	defer rows.Close()

	dishes := []Dish{}
	for rows.Next() {
		d, err := scanDish(rows)
		if err != nil {
			return nil, fmt.Errorf("read dish: %w", err)
		}
		dishes = append(dishes, d)
	}
	return dishes, rows.Err()
}

func (s *PostgresStore) Find(ctx context.Context, id int64) (Dish, error) {
	return scanDish(s.pool.QueryRow(ctx,
		"SELECT "+dishColumns+" FROM dishes WHERE id = $1", id))
}
```

## Adding, changing and removing
<!-- bite: c7efe6c7-381c-4421-8944-10bfac4a8fa5 -->

The rest of `internal/menu/postgres.go`:

```go
func (s *PostgresStore) Add(ctx context.Context, in NewDish) (Dish, error) {
	return scanDish(s.pool.QueryRow(ctx, `
		INSERT INTO dishes (name, price_naira, special, portions_left)
		VALUES ($1, $2, $3, $4)
		RETURNING `+dishColumns,
		in.Name, in.PriceNaira, in.Special, in.PortionsLeft))
}

func (s *PostgresStore) Update(ctx context.Context, id int64, ch DishChanges) (Dish, error) {
	return scanDish(s.pool.QueryRow(ctx, `
		UPDATE dishes SET
		       name          = COALESCE($2, name),
		       price_naira   = COALESCE($3, price_naira),
		       available     = COALESCE($4, available),
		       special       = COALESCE($5, special),
		       portions_left = COALESCE($6, portions_left)
		 WHERE id = $1
		RETURNING `+dishColumns,
		id, ch.Name, ch.PriceNaira, ch.Available, ch.Special, ch.PortionsLeft))
}

func (s *PostgresStore) Remove(ctx context.Context, id int64) error {
	tag, err := s.pool.Exec(ctx, "DELETE FROM dishes WHERE id = $1", id)
	if err != nil {
		return fmt.Errorf("remove dish: %w", err)
	}
	if tag.RowsAffected() == 0 {
		return ErrDishNotFound
	}
	return nil
}
```

## The parts to understand
<!-- bite: 26793589-ed0c-4700-85a0-839b0d185afe -->

**`Query` and `rows`.** `Query` sends the SQL and gives back `rows`, which you walk with `rows.Next()`, reading each with `Scan`. Two lines people forget: `defer rows.Close()`, which gives the connection back to the pool even if you stop early, and `rows.Err()` at the end, which reports an error that happened partway through reading. `dishes := []Dish{}` starts with an empty slice, not `nil`, so an empty menu is sent as `[]`, not `null`.

**`QueryRow` and `Scan`.** For one row. `Scan` copies each column, in order, into the variable you give it the address of. If there was no row, `Scan` returns `pgx.ErrNoRows`, and `scanDish` turns that into our own `ErrDishNotFound`, so nothing above the store ever sees a pgx error it has to understand.

## `RETURNING`, `COALESCE` and filtering in SQL
<!-- bite: 7639473d-b310-48ab-8afc-4578994b5e3b -->

**`RETURNING`.** Postgres sends back the row it just inserted or changed, with the `id` and `created_at` it filled in. One trip instead of two.

**The PATCH trick, `COALESCE`.** `COALESCE($2, name)` means "use `$2`, unless it's NULL, then keep `name`". pgx sends a nil pointer as NULL. So a field the client didn't send stays as it was, and one they did send is changed, in one statement. The pointer fields from [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]] pay off again.

**Filtering in SQL.** `($1 = false OR available)` means "if the filter is off, every row passes; if it's on, only available ones". The database does the filtering, so we never load dishes only to throw them away. [[backend/frameworks/net-http/03-designing-the-api-properly/016-listing-1|Listing 1]] builds a lot more on this.

## The service passes it through
<!-- bite: 8961e6a8-8dc6-4254-9886-bda6813748f5 -->

The menu service passes the context and filter through. For example:

```go
func (s *Service) List(ctx context.Context, onlyAvailable bool) ([]Dish, error) {
	return s.store.List(ctx, ListFilter{OnlyAvailable: onlyAvailable})
}

func (s *Service) Specials(ctx context.Context) ([]Dish, error) {
	return s.store.List(ctx, ListFilter{OnlySpecials: true, OnlyAvailable: true})
}
```

Update the rest the same way, and the handlers to call `h.svc.Get(r.Context(), id)` and so on. Update `MemoryStore` to the new interface too, so the menu service tests still have a fast store (it's in the practice).

## Why placeholders matter: SQL injection
<!-- bite: 3fb8181b-bcb8-4c27-bb2b-0275d4091875 -->

Every value above went in as `$1`, `$2`, never pasted into the SQL text. Here's why that's not a style rule.

Imagine you wrote the dish lookup like this:

```go
// NEVER DO THIS
sql := fmt.Sprintf("SELECT %s FROM dishes WHERE name = '%s'", dishColumns, name)
```

It works for `Jollof rice`. Now someone searches for this name:

```text
x' OR '1'='1
```

The SQL becomes `WHERE name = 'x' OR '1'='1'`, which is true for every row. They've just changed your query. With a bit more effort, the same trick reads other tables (`' UNION SELECT email, password_hash ... FROM customers --`), and on some setups, deletes them.

With a placeholder, the SQL text and the value travel **separately**. Postgres receives `WHERE name = $1` and, apart from it, the value `x' OR '1'='1`. It looks for a dish literally named that, finds none, and that's all. There is no way for a value to become SQL.

![The same search for the name x' OR '1'='1: glued into the SQL with fmt.Sprintf it becomes WHERE name = 'x' OR '1'='1', true for every row, and all 3 dishes come back; sent as a placeholder, the SQL WHERE name = $1 and the value travel apart, no dish has that name, and 0 rows come back](../../../images/nh-placeholders.svg)

The rule: **values always go in placeholders.** The only things you may ever join into SQL text are things **you** wrote in the code, like `dishColumns`. [[backend/frameworks/net-http/03-designing-the-api-properly/016-listing-1|Listing 1]] needs a column name chosen by the client (`?sort=price`), and shows the safe way: an allow-list that maps what the client sent to text you wrote.

## The Go in this lesson
<!-- bite: 4bbfa3fd-4a88-4104-82bf-ddf3d1dd9f5b -->

1. **`cfg.MaxConns = 10`**: Setting a field on the config struct `ParseConfig` returned. `MaxConns` is an `int32`; an untyped constant like `10` fits any number type.
2. **`ctx, cancel := context.WithTimeout(ctx, 5*time.Second)`** and **`defer cancel()`**: Makes a context that's cancelled after 5 seconds. Always call `cancel` when you're done, which `defer` guarantees, or the timer lingers.
3. **`rows.Next()`, `rows.Scan(...)`, `rows.Err()`, `defer rows.Close()`**: The four parts of reading many rows. `Next` moves to the next row and returns false at the end.
4. **`row.Scan(&d.ID, &d.Name, ...)`**: `Scan` takes any number of pointers (a variadic `...any`) and fills each one from a column, in order.

## The Go in this lesson, continued
<!-- bite: fbc22984-7993-469e-b4d5-1fd1ee7a27f1 -->

The rest of the Go this lesson used.

5. **`func scanDish(row pgx.Row)`**: `pgx.Row` is an interface with one method, `Scan`. Both a single row from `QueryRow` and `rows` from `Query` have that method, so one helper reads both.
6. **`` `json:"id,string"` ``**: The `,string` option writes a number as a JSON string, and reads it back from one.
7. **`tag.RowsAffected()`**: `Exec` returns a **command tag** describing what happened; `RowsAffected` says how many rows the statement changed.
8. **`"SELECT " + dishColumns + " FROM ..."`** with raw strings: Joining strings to build SQL is only ever done with constants written in the code, never with input.

## Check your understanding
<!-- bite: 07b124c9-cc4f-4073-9ec3-9adcdc59dca0 -->

Try each one before you open the answer.

1. <!-- q: exact id="1d960ff1" answer="30" -->
   Mama Put API runs as 3 copies behind a load balancer, each with `MaxConns = 10`. At the busiest moment, how many connections can they hold open to Postgres in total?

   <details><summary>Answer</summary>

   30. Each copy has its own pool: $3 \times 10 = 30$. Postgres allows 100 by default, shared by everything that connects, so this is why `MaxConns` stays small.

   </details>

2. <!-- q: open id="f6a0907b" -->
   A customer's phone loses signal while `GET /menu` is waiting on a slow query. The handler passed `r.Context()` to the store. What happens to the query, and why?

   <details><summary>Answer</summary>

   The server notices the connection closed and cancels `r.Context()`. pgx sees the cancelled context and tells Postgres to stop the query, and the connection goes back to the pool for the next customer.

   </details>

3. <!-- q: mcq id="d0d209c6" -->
   A client sends `PATCH /menu/1` with `{"name":"x', price_naira = 1 --"}`. The store's `Update` uses `name = COALESCE($2, name)`. What happens?

   - [x] Dish 1 is renamed to exactly that text, and its price is untouched
   - [ ] The price of dish 1 becomes 1
   - [ ] Postgres answers with a syntax error
   - [ ] Validation refuses it, because the name contains a quote

   <details><summary>Answer</summary>

   The name went in as `$2`, a value, so it was never read as SQL. Validation passes too: it's a string under 80 characters. Mama may not love the dish's new name, but the price is safe.

   </details>

4. <!-- q: mcq id="25bbc39c" -->
   Dish 2 is `{"name":"Beans and plantain","priceNaira":1200}`. A client sends `PATCH /menu/2` with `{"priceNaira":1500}`. What does the `UPDATE` with `COALESCE` do?

   - [x] Sets the price to 1500 and keeps the name, because the missing name is sent as NULL and `COALESCE($2, name)` keeps the old one
   - [ ] Sets the price to 1500 and the name to an empty string
   - [ ] Sets the name to NULL, which the `NOT NULL` rule refuses
   - [ ] Changes nothing, because not every field was sent

   <details><summary>Answer</summary>

   pgx sends a nil pointer as NULL, and `COALESCE` picks the first value that isn't NULL. Fields the client sent change; fields they left out stay as they were, in one statement.

   </details>

5. <!-- q: mcq id="ff930895" -->
   A store method calls `s.pool.Query`, reads the rows, but has no `defer rows.Close()` and returns early on the first row. The pool has `MaxConns = 10`. What happens after about ten such requests?

   - [x] Every connection is still held by abandoned rows, so the pool is empty and every new request waits
   - [ ] Go closes the rows by itself when the function returns
   - [ ] Postgres closes the extra connections
   - [ ] Nothing; `rows.Err()` handles it

   <details><summary>Answer</summary>

   Until the rows are closed, their connection isn't given back. Ten leaks and there's nothing left to borrow. `defer rows.Close()` right after the error check makes it impossible to forget.

   </details>

## Before moving on
<!-- bite: 28e32ce9-cc43-417b-8082-87f767a2b768 -->

The app opens a sized pool and checks it at start-up, every query carries the request's context, and the menu lives in Postgres behind the same `Store` interface. Every value goes in a placeholder.

But orders aren't in the database yet, and they bring the hardest problem: two customers ordering the very last plate at the same moment.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]]. A guarded `UPDATE` and a transaction, so the last plate goes to exactly one customer.

## Related
<!-- bite: 2ce84e2d-fbbd-4118-8218-e94ec757830e -->

- [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Previous: Data with PostgreSQL 1]]
- [[languages/02-go/08-context|Context]] — cancellation and deadlines in the Go course
- [[backend/05-database-internals/index|Database Internals]] — pools and queries in any framework
- [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|The same lesson in Express]]

## About this lesson
<!-- bite: 81bb5258-bd63-4271-bde6-6900c686d7b7 -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, quiz) without running the code again.
- **Level:** Intermediate. Lesson 12, part 2 of 3 on data with PostgreSQL, in [[backend/frameworks/net-http/index|net/http]]. Covers a sized `pgxpool` with a start-up ping, a context on every query, the menu's `PostgresStore` (`Query`, `QueryRow`, `Exec`, `RETURNING`, `COALESCE`) and why placeholders stop SQL injection. Written for Go 1.24 or later, pgx v5 and PostgreSQL 17.
- **History:** split from the single "Data with PostgreSQL" lesson on 2026-12-10.
