---
id: c480bcb8-cc11-46d4-b361-6f2250d0515a
---

# Data with PostgreSQL 2: The Pool and a Real Repository

**This lesson carries on from [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1: Tables and Migrations]].**

## Step 4: the pool
<!-- bite: cca446e5-b64d-4a39-83e9-b710c0e9d4a3 -->

`cmd/migrate` called `db.Open`. Here it is, `internal/db/db.go`:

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

The pool settings decide whether you survive a busy lunchtime, so each one deserves a sentence:

1. **`MaxConns = 10`**: at most 10 connections open at once. When all 10 are busy, the next query **waits** for one to come free. That's on purpose. Postgres can only handle so many connections (100 by default, shared by everything), and each costs it memory. If you run 3 copies of the app with 10 each, that's 30. Ten busy connections can serve a surprising number of requests, because most queries take a millisecond or two.
2. **`MinConns = 2`**: keep 2 open even when quiet, so the first request after a lull doesn't wait for a new connection.
3. **`MaxConnLifetime = time.Hour`**: replace each connection after an hour. Connections that live forever can collect problems, and when the database moves (a failover), old connections keep pointing at the old place.
4. **`MaxConnIdleTime`**: close connections nobody has used for 15 minutes.

The **ping** at the end checks the database actually answers, with a 5-second limit, **at start-up**. Without it, a wrong password would only show up when the first customer opens the menu. Like the staff key in lesson 3: fail loudly at start, not quietly later.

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

Why the context? Look at what happens without it. A customer opens the menu on a bad connection and gives up after 3 seconds. Your handler is still waiting on the database, and will be for as long as the query takes, holding a connection the next customer needs. With the context, the moment the client goes away, `r.Context()` is **cancelled**, pgx notices, tells Postgres to stop the query, and the connection goes back to the pool. Lesson 14 adds a deadline to every request, and the same context carries it into every query, with no extra code.

Why the error? Because a database can fail in ways memory couldn't: the network drops, Postgres restarts, a query times out. Every call to it can fail, so every call returns an error.

The rule in Go is simple: **a function that does I/O (network, disk, database) takes a context as its first argument, called `ctx`.** Never store a context in a struct; pass it down.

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
3. **`Update` takes the changes, not a function.** In lesson 2, the store ran your function while holding its lock. A database can't run Go code; the change has to be said in SQL.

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

Look at `json:"id,string"`. The `,string` option tells `encoding/json` to write this number **as a JSON string**: `"id":"2"`, exactly as before. Clients built against lesson 7 see no change. It's also kind to JavaScript, which can't hold every `int64` exactly as a number.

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

The parts to understand:

**`Query` and `rows`.** `Query` sends the SQL and gives back `rows`, which you walk with `rows.Next()`, reading each with `Scan`. Two lines people forget: `defer rows.Close()`, which gives the connection back to the pool even if you stop early, and `rows.Err()` at the end, which reports an error that happened partway through reading. `dishes := []Dish{}` starts with an empty slice, not `nil`, so an empty menu is sent as `[]`, not `null`.

**`QueryRow` and `Scan`.** For one row. `Scan` copies each column, in order, into the variable you give it the address of. If there was no row, `Scan` returns `pgx.ErrNoRows`, and `scanDish` turns that into our own `ErrDishNotFound`, so nothing above the store ever sees a pgx error it has to understand.

**`RETURNING`.** Postgres sends back the row it just inserted or changed, with the `id` and `created_at` it filled in. One trip instead of two.

**The PATCH trick, `COALESCE`.** `COALESCE($2, name)` means "use `$2`, unless it's NULL, then keep `name`". pgx sends a nil pointer as NULL. So a field the client didn't send stays as it was, and one they did send is changed, in one statement. The pointer fields from lesson 2 pay off again.

**Filtering in SQL.** `($1 = false OR available)` means "if the filter is off, every row passes; if it's on, only available ones". The database does the filtering, so we never load dishes only to throw them away. Lesson 9 builds a lot more on this.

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

The rule: **values always go in placeholders.** The only things you may ever join into SQL text are things **you** wrote in the code, like `dishColumns`. Lesson 9 needs a column name chosen by the client (`?sort=price`), and shows the safe way: an allow-list that maps what the client sent to text you wrote.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]].

## About this lesson
<!-- bite: 81bb5258-bd63-4271-bde6-6900c686d7b7 -->

Part 2 of 3 of the old lesson *Data with PostgreSQL*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]] until it is brought to the standard.
