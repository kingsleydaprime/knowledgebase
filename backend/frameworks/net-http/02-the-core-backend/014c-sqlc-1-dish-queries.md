---
id: 92e71db7-f27c-4db8-9a3c-02711be56830
---

# Optional 014c: sqlc 1 — Dish Queries, Generated

**sqlc is a SQL compiler for Go: it reads your schema and your annotated `.sql` queries and generates Go functions, structs and parameter types that run exactly those queries.**

## Before you start
<!-- bite: db12b320-6078-413c-8bcd-e27cfcdb8cdd -->

You should have the finished project from [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: pgx pool, `menu.PostgresStore` with its hand-written `scanDish`, `COALESCE` update and filter `WHERE`, tables from your migrations. This detour starts from that pgx project (if you took the GORM detour first, your `run()` currently builds `menu.NewGormStore` — step 5 puts the menu back on a `PostgresStore`, now sqlc-powered inside).

After this lesson you will be able to:

1. Write the menu queries as `.sql` files with `:one`, `:many`, `:execrows`, `sqlc.arg` and `sqlc.narg`.
2. Run `sqlc generate` and explain what it checks, and against what.
3. Rebuild `menu.PostgresStore` on generated code — same constructor, same `run()`, no `Scan` lines.
4. Convert between generated types (`int32`, generated structs) and your domain types at the boundary.

## What sqlc is, in this lesson
<!-- bite: 69edfd83-5451-4096-a707-d6d6b0451675 -->

GORM kept the hardest statement as raw SQL anyway. Go has a cheaper answer: write the SQL, generate the Go. It works for other languages too. Its inputs: your schema (here, the migration files themselves) and your queries (`.sql` files with small annotations). Output: Go functions, structs and parameter types — a `Queries` type with a method per query, ready to call against pgx. Nothing is invented: every generated function runs a statement you wrote, word for word. That is the whole difference from GORM, and for the guarded update in 014d it is decisive.

## Where we stopped
<!-- bite: 2fc0c410-727f-457a-9370-b5fb733986ef -->

`internal/menu/postgres.go` is the hand-written store from [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]]: `dishColumns`, `scanDish`, the filter `WHERE` with its `$1 = false OR available` trick, the `COALESCE` patch. All of it is about to move — the queries into `.sql` files, the plumbing into generated code — without the `menu.Store` interface or anything above it noticing.

## Terms used in this lesson
<!-- bite: 6b3ce4b9-6706-48b6-973a-62ed24ab4359 -->

1. **Annotation**: This is the comment on a query telling sqlc what to generate: `:one` (one row, struct + error), `:many` (a slice), `:exec` (run it, no result), `:execrows` (run it, return affected count). The SQL after it is yours, unchanged.
2. **`sqlc.arg('name')` / `sqlc.narg('name')`**: These are named parameters. `arg` is a required value; a generated params struct gets a field per name. `narg` is a *nullable* arg — the generated field is a pointer, `nil` meaning SQL `NULL`. That is exactly what [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s `COALESCE` patch needs.
3. **Generated code**: This is the Go sqlc writes under `internal/menu/db/` — functions, structs, a `DBTX` interface. Committed to the repo like any source, regenerated on every query change, never edited by hand.
4. **`DBTX`**: This is the small interface generated code runs against — `Exec`, `Query`, `QueryRow` with a context. Your `*pgxpool.Pool` already satisfies it, which is why the wiring below is one line.

## Step 1: install sqlc
<!-- bite: ac470176-1078-4cb6-8940-aed24c053cf1 -->

```bash
go install github.com/sqlc-dev/sqlc/cmd/sqlc@latest
```

That drops the binary in your Go bin folder (`~/go/bin`, on your `PATH` if Go's setup lesson did its job). In a real project, pin the version you developed against; here, latest is fine, and `sqlc version` proves it landed.

## Step 2: point sqlc at your migrations and your queries
<!-- bite: a17b608f-d62f-492d-8c53-1d234c5a2c2d -->

`sqlc.yaml` in the project root — one entry per package of queries (orders gets its own in 014d):

```yaml
version: "2"
sql:
  - engine: "postgresql"
    schema: "migrations"
    queries: "internal/menu/queries/dishes.sql"
    gen:
      go:
        package: "db"
        sql_package: "pgx/v5"
        out: "internal/menu/db"
        emit_interface: true
```

Read the choices: `schema: "migrations"` means sqlc checks every query against the *actual* files that built your tables — the same 001/002 from [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|lesson 011]], checks and all (queries can be validated against columns that truly exist; a typo'd column fails generation, not 3 a.m. production). `sql_package: "pgx/v5"` generates pgx code. `emit_interface: true` also writes a `Querier` interface of all the methods — handy for tests, and the shape generated transactions take in 014d.

## Step 3: the queries — lesson 012's SQL, with annotations
<!-- bite: 7d216d18-69ae-4b0f-a9c9-932345ab120e -->

`internal/menu/queries/dishes.sql`. Every statement is one you already wrote:

```sql
-- name: ListDishes :many
SELECT id, name, price_naira, available, special, portions_left, created_at
FROM dishes
WHERE (sqlc.arg('only_available') = false OR available)
  AND (sqlc.arg('only_specials') = false OR special)
ORDER BY id;

-- name: GetDish :one
SELECT id, name, price_naira, available, special, portions_left, created_at
FROM dishes
WHERE id = $1;

-- name: CreateDish :one
INSERT INTO dishes (name, price_naira, special, portions_left)
VALUES ($1, $2, $3, $4)
RETURNING id, name, price_naira, available, special, portions_left, created_at;

-- name: UpdateDish :one
UPDATE dishes SET
       name          = COALESCE(sqlc.narg('name'), name),
       price_naira   = COALESCE(sqlc.narg('price_naira'), price_naira),
       available     = COALESCE(sqlc.narg('available'), available),
       special       = COALESCE(sqlc.narg('special'), special),
       portions_left = COALESCE(sqlc.narg('portions_left'), portions_left)
 WHERE id = sqlc.arg('id')
RETURNING id, name, price_naira, available, special, portions_left, created_at;

-- name: DeleteDish :execrows
DELETE FROM dishes WHERE id = $1;
```

[[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Lesson 012]]'s two tricks survive translation intact: the filter `WHERE` (now with named booleans instead of `$1`, `$2` — the generated params struct gets `OnlyAvailable`, `OnlySpecials` fields), and the `COALESCE` patch, where each `narg` becomes a *pointer* in `UpdateDishParams` — `nil` sends NULL and the column keeps its value. `DishChanges`' fields are pointers for the same reason; the two shapes were made for each other. `:execrows` on the delete generates a `(int64, error)` — the affected count `Remove` needs, without a `CommandTag` dance.

## Step 4: generate, and look at what you got
<!-- bite: 242ce7ed-6fe3-4092-9fd7-4a88b9183a84 -->

```bash
sqlc generate
```

Three files appear in `internal/menu/db/`: `models.go` (a `Dish` struct per table — note `price_naira` and `portions_left` come out as `int32`, sqlc's mapping for `integer`), `dishes.sql.go` (one method per query, with the SQL as a constant you can read), and `db.go` (the `Queries` type, its `New`, and the `DBTX` interface). If a query referenced a column that migrations never created, generation would have *failed* — that check is the feature.

Notice what is not here: no model of yours to keep in sync, no tags, no hooks. The generated `Dish` is a row shape; your `menu.Dish` stays the domain shape, and the store translates between them in a handful of lines (the `int32` → `int` conversions included).

## Seeing the flow
<!-- bite: 3ddcdf42-b444-4e11-8056-1adadeadec5b -->

Your SQL and your migrations go in; checked Go comes out; the store calls it behind the same interface.

![sqlc in Mama Put: you write the SQL in .sql files, sqlc checks every query against the real migrations schema and generates the Go methods and structs for it, and the PostgresStore calls the generated code behind the same menu.Store interface, so services never notice](../../../images/nh-sqlc-flow.svg)

## Step 5: rebuild the store on generated code
<!-- bite: e89e5e4c-2dbe-48fa-ba79-c6529f362eb5 -->

Replace `internal/menu/postgres.go`'s insides. The constructor keeps its signature — `NewPostgresStore(pool)` — so `run()` does not change at all, which is this detour's party trick:

```go
package menu

import (
	"context"
	"errors"
	"fmt"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"

	dbgen "mama-put/internal/menu/db"
)

type PostgresStore struct {
	q *dbgen.Queries
}

func NewPostgresStore(pool *pgxpool.Pool) *PostgresStore {
	return &PostgresStore{q: dbgen.New(pool)}
}

func toDish(row dbgen.Dish) Dish {
	return Dish{
		ID: row.ID, Name: row.Name, PriceNaira: int(row.PriceNaira),
		Available: row.Available, Special: row.Special,
		PortionsLeft: int(row.PortionsLeft), CreatedAt: row.CreatedAt,
	}
}

func i32ptr(p *int) *int32 {
	if p == nil {
		return nil
	}
	v := int32(*p)
	return &v
}

func (s *PostgresStore) List(ctx context.Context, f ListFilter) ([]Dish, error) {
	rows, err := s.q.ListDishes(ctx, dbgen.ListDishesParams{
		OnlyAvailable: f.OnlyAvailable,
		OnlySpecials:  f.OnlySpecials,
	})
	if err != nil {
		return nil, fmt.Errorf("list dishes: %w", err)
	}
	dishes := make([]Dish, 0, len(rows))
	for _, r := range rows {
		dishes = append(dishes, toDish(r))
	}
	return dishes, nil
}

func (s *PostgresStore) Find(ctx context.Context, id int64) (Dish, error) {
	row, err := s.q.GetDish(ctx, id)
	if errors.Is(err, pgx.ErrNoRows) {
		return Dish{}, ErrDishNotFound
	}
	if err != nil {
		return Dish{}, fmt.Errorf("find dish: %w", err)
	}
	return toDish(row), nil
}

func (s *PostgresStore) Add(ctx context.Context, in NewDish) (Dish, error) {
	row, err := s.q.CreateDish(ctx, dbgen.CreateDishParams{
		Name: in.Name, PriceNaira: int32(in.PriceNaira),
		Special: in.Special, PortionsLeft: int32(in.PortionsLeft),
	})
	if err != nil {
		return Dish{}, fmt.Errorf("add dish: %w", err)
	}
	return toDish(row), nil
}

func (s *PostgresStore) Update(ctx context.Context, id int64, ch DishChanges) (Dish, error) {
	row, err := s.q.UpdateDish(ctx, dbgen.UpdateDishParams{
		ID: id, Name: ch.Name, PriceNaira: i32ptr(ch.PriceNaira),
		Available: ch.Available, Special: ch.Special, PortionsLeft: i32ptr(ch.PortionsLeft),
	})
	if errors.Is(err, pgx.ErrNoRows) {
		return Dish{}, ErrDishNotFound
	}
	if err != nil {
		return Dish{}, fmt.Errorf("update dish: %w", err)
	}
	return toDish(row), nil
}

func (s *PostgresStore) Remove(ctx context.Context, id int64) error {
	n, err := s.q.DeleteDish(ctx, id)
	if err != nil {
		return fmt.Errorf("remove dish: %w", err)
	}
	if n == 0 {
		return ErrDishNotFound
	}
	return nil
}
```

Gone: `dishColumns`, `scanDish`, every `Scan` line, the placeholder arithmetic. Kept: the wrap-`%w`-and-translate discipline, `ErrDishNotFound` mapping (`:one` with no row is `pgx.ErrNoRows`, same as [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]]), and the exact SQL semantics — `COALESCE` patch, filter flags and all, because the SQL never changed. One parity note: like the pgx store, this `Remove` lets a foreign-key refusal bubble as a wrapped 500; if you took the GORM detour first, `ErrDishHasOrders` (014a) exists in this package and mapping the `23503` `pgconn` error to it here is four lines — the detours share the package, so they share the improvement.

`go test ./...`, restart, and walk the menu as before: filters, patch with `available: false`, delete-missing gives your not-found. Then open `internal/menu/db/dishes.sql.go` and read a generated method end to end — it is [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s code with the names filled in. That readability is not an accident; it is the design.

## The Go in this lesson
<!-- bite: ba8f7def-817d-4a63-a5ac-4fe2a1c0aae7 -->

1. **`dbgen.New(pool)`**: the generated constructor takes anything satisfying `DBTX` — `*pgxpool.Pool` qualifies, and so does a `pgx.Tx` (014d's whole trick) or a fake in tests.
2. **`sqlc.narg` → pointer fields**: nullable args generate `*string`, `*int32`, `*bool` — which is why `UpdateDishParams` takes `ch.Name` directly but needs `i32ptr` for the integer fields (`DishChanges` uses `int`, generated code uses `int32` for `integer` columns).
3. **`:one` and `ErrNoRows`**: a `:one` query that matches nothing returns `pgx.ErrNoRows`, so `Find` and `Update` keep [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s `scanDish` translation, one level up.
4. **`:execrows`**: returns the affected count as `int64` — `DeleteDish`'s `n == 0` is [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s `RowsAffected() == 0` with the plumbing generated.

## Your project so far
<!-- bite: 3a18ad51-4b12-41e7-afaa-0b42c0d24d28 -->

```text
mama-put/
├── sqlc.yaml                        ← NEW: schema = migrations/, queries per package, pgx/v5
├── internal/
│   └── menu/
│       ├── menu.go                  (unchanged)
│       ├── queries/dishes.sql       ← NEW: your SQL, annotated (:one, :many, narg, :execrows)
│       ├── db/                      ← NEW (generated by `sqlc generate`, committed): models.go,
│       │                                dishes.sql.go, db.go — never edit by hand
│       └── postgres.go              ← REBUILT: same constructor + Store, generated calls inside;
│                                      scanDish and dishColumns gone
└── cmd/api/main.go                  ← unchanged: NewPostgresStore(pool) as before
```

## Common mistakes
<!-- bite: af68e6ab-ba6b-40ec-96e9-8e7a8247d958 -->

1. **Editing generated files.** Your edit survives exactly until the next `sqlc generate`. Change the `.sql`, regenerate, commit both.
2. **Forgetting to regenerate.** The code still compiles with stale queries — until a param changes and the compiler collects the debt all at once. Edit query → generate → commit, every time; CI enforcement is 014d.
3. **Pointing `schema:` at the wrong thing.** It must be the migrations as written (the truth), not a hand-maintained schema file that can drift from them. Generation failing on a bad column is the feature working.
4. **Fighting the `int32`s.** Generated types follow Postgres types (`integer` → `int32`). Convert at the boundary (`int(...)`, `i32ptr`) and keep domain types yours.
5. **Expecting dynamic queries.** sqlc queries are fixed statements. Listing filters that must be *built* (the 017+ lessons) are the known seam — 014d faces it directly.

## Check your understanding
<!-- bite: fe94fd73-7747-45cc-b032-73dea3ce81b4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="08e68555" -->
   A query is annotated `-- name: DeleteDish :execrows`. What does the generated Go function return, beyond the error?

   - [ ] The deleted row as a struct
   - [x] The number of rows affected (int64)
   - [ ] Nothing — it's fire and forget, like `:exec`
   - [ ] A slice of deleted rows

   <details><summary>Answer</summary>

   `:execrows` returns the affected count — here, 1 if the dish existed, 0 if not, which is exactly what `Remove` needs to answer `ErrDishNotFound`. (`:exec` discards the count.)

   </details>

2. <!-- q: gap id="1dc67223" answers="pointer" -->
   `sqlc.narg('name')` generates a `*string` field in the params struct — a ___ that is `nil` exactly when the API client didn't send the field, which `COALESCE` turns into "keep the column".

   <details><summary>Answer</summary>

   A pointer. `narg` = nullable named arg; required `sqlc.arg` values generate plain fields. The pointer shape is why `DishChanges`' pointer fields pass straight through.

   </details>

3. <!-- q: open id="1a845d01" -->
   You rename `price_naira` to `price` in a *new* migration, but forget a query in `dishes.sql`. Narrate what happens with sqlc, and when.

   <details><summary>Answer</summary>

   `sqlc generate` (against `schema: migrations`, which now parses the new name) fails immediately, naming the query and column — at development time, before the code compiles, let alone runs. With hand-written pgx SQL, the same typo compiles fine and fails at runtime on the first affected request. The schema check moving left is the core win.

   </details>

4. <!-- q: open id="adb53d4f" -->
   `Update` passes `ch.Name` (a `*string`) directly but needs `i32ptr(ch.PriceNaira)`. Why the asymmetry?

   <details><summary>Answer</summary>

   sqlc maps Postgres types to Go types: `text` → `string`, so the generated `*string` matches `DishChanges.Name` exactly. `integer` → `int32`, while your domain uses `int`, so the pointer needs converting (`i32ptr` handles nil). The generated types follow the database; your types follow the domain; the store translates.

   </details>

5. <!-- q: mcq id="5d97fc87" -->
   After this lesson, what does `git diff` show for `cmd/api/main.go`?

   - [ ] The menu store now built from a `*gorm.DB`
   - [ ] A new `sqlc` wiring block replacing the pool
   - [x] Nothing — `NewPostgresStore(pool)` kept its signature; only the store's insides changed
   - [ ] The pgx pool removed entirely

   <details><summary>Answer</summary>

   Nothing. `dbgen.New(pool)` fits inside the existing constructor because the pool already satisfies the generated `DBTX` interface. The detour's diff is `postgres.go` rewritten, plus new `queries/`, generated `db/` and `sqlc.yaml`. Compare GORM (014a), where `run()` grew a second opening.

   </details>

## Practice
<!-- bite: e53c0d26-39ce-4f18-b649-abccb7268885 -->

1. Add a query to `dishes.sql` — `-- name: CountDishes :one` with `SELECT count(*) FROM dishes;` — run `sqlc generate`, and call `CountDishes` from a scratch program against the real database. Note the generated return type for `count(*)` and why.
2. Break it on purpose: rename a column in one query to `price_naria`, run `sqlc generate`, and read the failure. Fix the typo, regenerate, and confirm generation is clean again.

**Done when** the count prints through generated code, the deliberate typo fails at generation (not at runtime), the menu routes behave identically (filters, patch, not-found), and `internal/menu/db/` in your tree is generated code you committed but never edited.

## Before moving on
<!-- bite: 57e5a3f5-d1eb-4481-8756-64b1b75f39e9 -->

The menu store's SQL never changed — only its plumbing did, and `run()` didn't notice. Now the transaction: orders queries, `WithTx`, and the last plate as a generated `:one` — plus the seams sqlc honestly has (dynamic listing queries, and keeping generated code fresh in CI).

**Next:** [[backend/frameworks/net-http/02-the-core-backend/014d-sqlc-2-orders-and-the-last-plate|Optional 014d: sqlc 2]]. **Next (main track, anytime):** [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: b35d813c-8dee-4091-b0cf-2734a3815137 -->

- [[backend/frameworks/net-http/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]]: where sqlc sits on Go's spectrum, and why it isn't an ORM
- [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]: the hand-written SQL this lesson moves, word for word, into `.sql` files
- [[backend/frameworks/net-http/02-the-core-backend/014a-gorm-1-the-menu-store|Optional 014a]]: the same store through GORM — compare what each approach deleted

## About this lesson
<!-- bite: 2e4559e7-f4d0-4723-8684-77690ec8edf9 -->

- **Not run yet:** written on 2026-12-12 without executing the code (sqlc generation and its checked-against-migrations failures, the rebuilt store and the menu walk are unverified). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate, optional. Optional lesson 014c in [[backend/frameworks/net-http/index|net/http]], part 1 of 2 on sqlc. Written against Go 1.24, pgx v5 (`sql_package: pgx/v5`) and sqlc v2 config (`sqlc.yaml`, annotations `:one`/`:many`/`:execrows`, `sqlc.arg`/`narg`) over PostgreSQL 17. Generated type names follow your sqlc version; if yours spells a field differently, its output wins — the workflow (write SQL → generate → call) is the lesson.
