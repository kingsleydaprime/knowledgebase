---
id: 5bfd9039-2ae6-413d-9668-0ed7ea2babcb
---

# Optional 014a: GORM 1 — The Menu Store

**GORM is Go's best-known ORM: you describe tables as models (structs with tags) and query them with chained calls on a `*gorm.DB`, and GORM writes the SQL.**

## Before you start
<!-- bite: 46ef37ed-d36b-472f-b04a-410199aa8651 -->

You should have [[backend/frameworks/net-http/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]] and the finished project from [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: pgx pool in `internal/db`, `menu.PostgresStore` and `orders.PostgresStore` working, tables created by your own migrations in `migrations/001` and `002`.

After this lesson you will be able to:

1. Open GORM over Postgres with the SQL logger on, and say what `AutoMigrate` must never do to this database.
2. Map `dishModel` to your `Dish`, and explain why the domain type stays separate.
3. Implement `menu.Store` with GORM — including a PATCH that can really set `available` to `false`.
4. Translate GORM's and pgx's errors back into `ErrDishNotFound` and a new `ErrDishHasOrders`.

## What GORM is, in this lesson
<!-- bite: 6bea1893-04b2-4c5b-b4fe-420df800fdcb -->

[[backend/frameworks/net-http/02-the-core-backend/014-do-you-need-an-orm|Lesson 014]] put GORM at the far end of Go's spectrum. What does it look like inside Mama Put? This lesson builds it. The chained calls are `Where`, `Order`, `Find`, `First`, `Create`, `Updates`, `Delete`, `Preload`. GORM writes the SQL (and, with the logger on, shows it to you). Our tables already exist, created by [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner, so GORM models here are *descriptions* of those tables — exactly like Prisma's schema was in the Express subject's detour. Migrations stay owned by your SQL files; step 3 is explicit about the one GORM feature that would happily steal that job, and why it must not.

## Where we stopped
<!-- bite: 8e222130-6b7c-4acf-8f03-5584ff9d279c -->

The app runs on pgx: `db.Open` builds the pool, `menu.NewPostgresStore(pool)` and `orders.NewPostgresStore(pool)` are wired in `run()`, and the menu store's `COALESCE` update and filter `WHERE` from [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]] do the work by hand. GORM will sit beside pgx for this detour — its Postgres driver is pgx under the hood — and the orders store stays pgx until 014b.

## Terms used in this lesson
<!-- bite: 7ca304c5-e3d2-437d-8a1e-822affdb1ac9 -->

1. **Model**: This is GORM's struct shaped like a table — one field per column, tags for the primary key and names GORM's naming strategy can't guess. `dishModel` below is the model; `menu.Dish` remains the domain type.
2. **Naming strategy**: This is GORM's default rule turning Go field names into snake_case columns: `PriceNaira` → `price_naira`, `PortionsLeft` → `portions_left`, `CreatedAt` → `created_at`. Most columns need no tag because of it.
3. **`WithContext`**: This is GORM's way of carrying a `context.Context` into a query, so a client who hangs up cancels the database work — the rule from [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]] ("a function that does I/O takes ctx first"), in GORM form. Every call in this lesson uses it.
4. **`AutoMigrate`**: This is GORM's startup feature that reshapes tables to match your models automatically. Powerful in a scratch example, dangerous against a real database: it rewrites history silently. Step 3.

## Step 1: install and open
<!-- bite: 3605d8e5-1875-4ab6-abf7-99271f6e89e2 -->

```bash
go get gorm.io/gorm gorm.io/driver/postgres
```

`internal/db/gorm.go`, beside `db.go`:

```go
package db

import (
	"fmt"

	"gorm.io/driver/postgres"
	"gorm.io/gorm"
	"gorm.io/gorm/logger"
)

func OpenGORM(dsn string) (*gorm.DB, error) {
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{
		Logger: logger.Default.LogMode(logger.Info), // every SQL statement — development only
	})
	if err != nil {
		return nil, fmt.Errorf("open gorm: %w", err)
	}
	return db, nil
}
```

`logger.Info` prints every statement GORM sends — the window into the dishwasher, same habit as the Express detours taught. It is deliberately loud here; you will turn it down before anything calls this production config, because a log full of SQL is for learning, not for keeping.

## Step 2: the model, and the boundary it must not cross
<!-- bite: 288c07ec-64a1-4e69-9874-1ed684816d6a -->

Add the conflict error first, in `internal/menu/menu.go` beside `ErrDishNotFound` — the Express subject's repositories had a dish-has-orders answer; the Go pgx store let the raw foreign-key error bubble up as a 500. GORM's store will do better, deliberately:

```go
ErrDishHasOrders = apperr.New(apperr.RuleBroken, "dish-has-orders", "This dish has orders, so it can't be deleted. Mark it unavailable instead.")
```

Then the model and store in `internal/menu/gorm_store.go`:

```go
package menu

import (
	"context"
	"errors"
	"fmt"
	"time"

	"github.com/jackc/pgx/v5/pgconn"
	"gorm.io/gorm"
)

// dishModel is GORM's view of the dishes table. It is NOT menu.Dish:
// Dish is what the API speaks (json:"id,string" keeps int64 ids exact for
// JavaScript clients); dishModel is what the database speaks. The store
// translates between them, like scanDish did.
type dishModel struct {
	ID           int64 `gorm:"primaryKey"`
	Name         string
	PriceNaira   int
	Available    bool
	Special      bool
	PortionsLeft int
	CreatedAt    time.Time
}

func (dishModel) TableName() string { return "dishes" }

func (m dishModel) toDish() Dish {
	return Dish{
		ID: m.ID, Name: m.Name, PriceNaira: m.PriceNaira,
		Available: m.Available, Special: m.Special,
		PortionsLeft: m.PortionsLeft, CreatedAt: m.CreatedAt,
	}
}

type GormStore struct{ db *gorm.DB }

func NewGormStore(db *gorm.DB) *GormStore { return &GormStore{db: db} }
```

No column tags needed — the naming strategy handles `price_naira` and friends (check the logged SQL in step 5 to believe it). The separation is the point: `dishModel` has no JSON tags, so if one leaked into a handler the API would answer `{"ID":1,...}` with a *number* id — breaking every JavaScript client [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]] protected. Domain type out, model back in, translation in the store. Same reflex as `scanDish`, new clothes.

## Step 3: the `AutoMigrate` decision — say no, on purpose
<!-- bite: 0a198cd2-17d3-4cd3-883c-ca9d11b7360a -->

GORM can reshape your tables from the models at startup:

```go
// NEVER in the real app's startup path:
db.AutoMigrate(&dishModel{})
```

It would create missing tables and add missing columns to match the structs — silently, with no reviewed SQL and no record of what ran. Mama Put's schema has a history (migrations 001/002, applied by your runner, with `CHECK`s no struct can express). The rule for this project, same as the Express detours reached: **migrations you wrote and read own the database; models must match them.** If a model and a migration disagree, the answer is to fix the model (or write a new migration), never to let startup quietly rewrite the tables. `AutoMigrate` belongs in throwaway experiments on databases you own end-to-end — not here.

## Step 4: the store — and the struct-update trap
<!-- bite: e3137541-e0d9-47b0-8ff4-917999a86f7c -->

Here is the trap, before the store. GORM's `Updates` with a *struct* only writes non-zero fields — it is protecting you from wiping columns with a half-filled struct. Which means this can never set availability off:

```go
// Tempting, wrong for PATCH: Available:false and PortionsLeft:0 are zero values,
// so GORM leaves those columns alone. The patch "succeeds" and nothing changes.
s.db.Model(&dishModel{ID: id}).Updates(dishModel{Available: false})
```

PATCH needs the opposite: write exactly the fields sent, including `false` and `0`. The `map` form does that — keys present are written, keys absent are not — so the store builds the map from your pointer fields, [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s `COALESCE` rule translated:

```go
func (s *GormStore) List(ctx context.Context, f ListFilter) ([]Dish, error) {
	q := s.db.WithContext(ctx).Model(&dishModel{})
	if f.OnlyAvailable {
		q = q.Where("available")
	}
	if f.OnlySpecials {
		q = q.Where("special")
	}
	var rows []dishModel
	if err := q.Order("id").Find(&rows).Error; err != nil {
		return nil, fmt.Errorf("list dishes: %w", err)
	}
	dishes := make([]Dish, 0, len(rows))
	for _, r := range rows {
		dishes = append(dishes, r.toDish())
	}
	return dishes, nil
}

func (s *GormStore) Find(ctx context.Context, id int64) (Dish, error) {
	var row dishModel
	err := s.db.WithContext(ctx).First(&row, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return Dish{}, ErrDishNotFound
	}
	if err != nil {
		return Dish{}, fmt.Errorf("find dish: %w", err)
	}
	return row.toDish(), nil
}

func (s *GormStore) Add(ctx context.Context, in NewDish) (Dish, error) {
	// Available is set explicitly: NewDish has no available field, and leaving
	// the zero value would insert false, overriding the table's DEFAULT true.
	row := dishModel{
		Name: in.Name, PriceNaira: in.PriceNaira, Special: in.Special,
		PortionsLeft: in.PortionsLeft, Available: true,
	}
	if err := s.db.WithContext(ctx).Create(&row).Error; err != nil {
		return Dish{}, fmt.Errorf("add dish: %w", err)
	}
	return row.toDish(), nil // Create fills ID and CreatedAt on the struct
}

func (s *GormStore) Update(ctx context.Context, id int64, ch DishChanges) (Dish, error) {
	updates := map[string]any{}
	if ch.Name != nil {
		updates["name"] = *ch.Name
	}
	if ch.PriceNaira != nil {
		updates["price_naira"] = *ch.PriceNaira
	}
	if ch.Available != nil {
		updates["available"] = *ch.Available
	}
	if ch.Special != nil {
		updates["special"] = *ch.Special
	}
	if ch.PortionsLeft != nil {
		updates["portions_left"] = *ch.PortionsLeft
	}
	if err := s.db.WithContext(ctx).Model(&dishModel{}).
		Where("id = ?", id).Updates(updates).Error; err != nil {
		return Dish{}, fmt.Errorf("update dish: %w", err)
	}
	return s.Find(ctx, id) // read back, for the same ErrDishNotFound behaviour as pgx
}

func (s *GormStore) Remove(ctx context.Context, id int64) error {
	res := s.db.WithContext(ctx).Delete(&dishModel{}, id)
	if res.Error != nil {
		var pgErr *pgconn.PgError
		if errors.As(res.Error, &pgErr) && pgErr.Code == "23503" {
			return ErrDishHasOrders
		}
		return fmt.Errorf("remove dish: %w", res.Error)
	}
	if res.RowsAffected == 0 {
		return ErrDishNotFound
	}
	return nil
}
```

Three things to carry out of this code:

1. **The map is the `COALESCE` trick with the roles swapped.** pgx's version sent NULLs and let SQL keep columns; GORM's map simply omits unsent keys. Same contract — only sent fields change — and `false`/`0` now work because presence in the map is the signal, not the value.
2. **`Create` sends zero values.** That is why `Available: true` is written by hand: `NewDish` cannot express it, and the zero `false` would override the column default. (Models can carry `default:true` tags to change this; explicit is clearer here.)
3. **`First` + `ErrRecordNotFound` → `ErrDishNotFound`**, and `Delete`'s `RowsAffected` plus the `pgconn` error code — GORM translates nothing for you at this layer; you still map database facts into domain errors, as `scanDish` did.

## Seeing the shape of it
<!-- bite: bce37206-9934-42f3-b8cd-ac1ac2df44cd -->

Migrations stay the source of truth, models must match them, and the store implements the same interface.

![GORM in Mama Put: the SQL migrations from Data with PostgreSQL 1 stay the source of truth, GORM models with tags must match them, and a GormStore implements the same menu.Store interface, so services never notice; turning on the SQL logger while developing shows every query GORM sends](../../../images/nh-gorm-map.svg)

## Step 5: swap the menu store in `run()`
<!-- bite: af69185c-1888-44d5-a7a2-e7817d6a2f74 -->

In `cmd/api/main.go`'s `run`, beside the existing pgx pool opening, open GORM from the same `DATABASE_URL` and hand it to the menu:

```go
gormDB, err := db.OpenGORM(cfg.DatabaseURL)
if err != nil {
	return err
}
// ...where the menu store is built today:
menuStore := menu.NewGormStore(gormDB)
```

The orders store is untouched — `orders.NewPostgresStore(pool)` still runs pgx. Mixed stores are fine (each satisfies its interface) and normal during any real adoption. `go test ./...`, restart the API, and walk the menu: list (with `?available=true`), get one, add a dish (check it arrives `available: true` — step 4's trap, sprung or avoided), patch `available` to `false` and `portionsLeft` to `0` (restart and re-read: both must stick — the struct version would have lied to you), and delete a dish that has orders for the new `dish-has-orders` answer.

## Trying it: every trap, sprung or avoided
<!-- bite: 75f9c634-bca3-4d06-ac4f-be20b0c4e2c4 -->

With the logger still on, each trap from step 4 is one request away from exposed. Watch the SQL log as you do it: the filter from [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]] appears only when the flags are on, the patch becomes an `UPDATE` listing exactly the sent columns, and `price_naira` gets spelled right by the naming strategy without a tag anywhere.

## The Go in this lesson
<!-- bite: 8bf5c5df-0151-42c2-8467-042030320fbd -->

1. **Naming strategy**: GORM's default converts `PriceNaira` → `price_naira`. Verify in the log rather than trusting this paragraph — then you will know when a name *does* need an explicit `gorm:"column:..."` tag.
2. **`WithContext(ctx)` on every chain**: without it, GORM runs on `context.Background()` and a departed client's request keeps its query running. The lesson-012 rule (ctx first, never stored) still applies; GORM just carries it differently.
3. **`map[string]any` updates**: presence is the signal. This is the one `Updates` form that can express a PATCH including `false` and `0`, and the reason the struct form is a trap for exactly this endpoint.
4. **`errors.As` to `*pgconn.PgError`**: the Postgres driver is pgx, so its errors are pgx's errors, reachable through GORM's wrapping. `Code == "23503"` is the foreign-key refusal — database fact, translated once, in the store.

## Your project so far
<!-- bite: 110a0aa5-2051-4f18-b102-707e7e6f4d78 -->

```text
mama-put/
├── go.mod                            ← now requires gorm.io/gorm + gorm.io/driver/postgres
├── internal/
│   ├── db/
│   │   ├── db.go · migrate.go        (unchanged — pgx pool, migrations still the history)
│   │   └── gorm.go                   ← NEW: OpenGORM, SQL logger at Info for development
│   └── menu/
│       ├── menu.go                   ← ErrDishHasOrders added beside ErrDishNotFound
│       ├── postgres.go               (kept — the pgx store)
│       └── gorm_store.go             ← NEW: dishModel + GormStore behind menu.Store
│   └── orders/                       (unchanged until 014b)
└── cmd/api/main.go                   ← menu store now built on GORM; orders still pgx
```

## Common mistakes
<!-- bite: 766c43c1-619e-4662-b041-bca1e10053f0 -->

1. **Patching with struct `Updates`.** Zero values are skipped, so `available: false` and `portionsLeft: 0` silently do nothing while returning success. Maps express PATCH; structs express "set the non-zero fields".
2. **Calling `AutoMigrate` at startup.** It rewrites tables to match structs with no reviewed SQL and no history. Your migrations own this database; models must match them.
3. **Forgetting `Available: true` on create.** The zero value `false` is sent and wins over the column default — every new dish arrives unavailable and nobody gets an error.
4. **Leaking `dishModel` upward.** No JSON tags, wrong field names, numeric int64 ids — the API contract breaks quietly. Translate in the store, always.
5. **Skipping `WithContext`.** Queries outlive the request that asked for them. Cancellation is a feature you will miss the first time a client crosses a tunnel.

## Check your understanding
<!-- bite: d94eeb6c-c582-4950-b435-a859ebf86db7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="bffb6e65" -->
   A PATCH sets `available` to `false` and `portionsLeft` to `0`. The store used struct `Updates(dishModel{Available: false, PortionsLeft: 0})`. What does the row look like afterwards?

   - [ ] Both fields updated, as sent
   - [ ] The update fails with an error
   - [x] Unchanged — GORM skips zero-value struct fields, silently
   - [ ] The whole row zeroed out

   <details><summary>Answer</summary>

   Unchanged. Struct updates only write non-zero fields (a guard against wiping columns with a half-filled struct), so `false` and `0` are indistinguishable from "not sent". The map form writes exactly the keys present, which is why PATCH uses it.

   </details>

2. <!-- q: open id="2666e037" -->
   A teammate adds `db.AutoMigrate(&dishModel{})` to `OpenGORM` "to save writing migrations". What breaks, slowly?

   <details><summary>Answer</summary>

   Startup now reshapes the real tables to match the structs — adding or altering columns with no reviewed SQL, no migration record, and no way to reconstruct which database has which history. The `CHECK`s from migrations 001/002 aren't in any struct, so a from-scratch AutoMigrate database quietly loses the guards. Migrations must stay the written, reviewed history; models match them.

   </details>

3. <!-- q: open id="45f444b7" -->
   `NewDish` has no `Available` field. The trap version of `Add` builds `dishModel{Name: ..., PriceNaira: ...}` and calls `Create`. What do customers see, and why didn't the database default save you?

   <details><summary>Answer</summary>

   The new dish arrives `available: false` — invisible on the menu. `Create` sends every field including the zero `false`, and an explicit value in the INSERT wins over the column's `DEFAULT true`. Setting `Available: true` in the model (or an appropriate default tag) is the fix; the lesson sets it explicitly because `NewDish` cannot express it.

   </details>

4. <!-- q: gap id="3c17aec5" answers="ErrRecordNotFound" -->
   `First` on a missing id returns GORM's ___, which the store translates to `ErrDishNotFound` so services never learn GORM exists.

   <details><summary>Answer</summary>

   `gorm.ErrRecordNotFound` (matched with `errors.Is`). Same translation job `pgx.ErrNoRows` did in [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]], different sentinel.

   </details>

5. <!-- q: mcq id="a53390ea" -->
   The model has no `gorm:"column:price_naira"` tag, yet the logged SQL says `price_naira`. Why?

   - [ ] GORM guesses from the JSON tag on `Dish`
   - [x] The default naming strategy converts `PriceNaira` to snake_case automatically
   - [ ] The Postgres driver rewrites column names
   - [ ] `TableName()` renamed the column too

   <details><summary>Answer</summary>

   GORM's default naming strategy turns CamelCase fields into snake_case columns: `PriceNaira` → `price_naira`, `PortionsLeft` → `portions_left`. Explicit `column:` tags are for the names the strategy can't guess.

   </details>

## Practice
<!-- bite: a77c9709-13de-4c8f-8b97-3ccc6ec78703 -->

1. Prove the trap exists, in a scratch program against a scratch database (or a transaction you roll back): update a dish with struct `Updates(dishModel{Available: false})`, read the row back, and look at the logged SQL. Then do it with the map form. Write down which columns each statement set.
2. Through the real API, patch a dish to `"available": false` and `"portionsLeft": 0`, restart the server, and read the dish back. Both must persist — that is the whole reason `Update` builds a map.

**Done when** the scratch experiment shows the struct form setting nothing (and the log proving it), the map form sets exactly the sent fields, a newly added dish is `available: true`, and deleting an ordered dish answers `dish-has-orders` instead of a 500.

## Before moving on
<!-- bite: 34e8be65-f66d-4e3c-93fa-3b3397318162 -->

The menu runs on GORM, PATCH semantics survived translation, and `AutoMigrate` has been refused in writing. The orders store is the harder half: the last plate inside a GORM transaction, where the builder's clean path loses the returned price and `Raw` earns its keep — plus `Preload`, the query count, and hooks.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/014b-gorm-2-orders-preload-and-raw-sql|Optional 014b: GORM 2]]. **Next (main track, anytime):** [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] — it continues from the pgx stores, so take the detour first or come back after.

## Related
<!-- bite: 40d5b16a-83a1-4138-9ab1-b93c8a582e00 -->

- [[backend/frameworks/net-http/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]]: the spectrum, and why sqlc exists beside GORM
- [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]: the pgx menu store this replaces (`COALESCE` patch, `scanDish`)
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: preload versus lazy, counted

## About this lesson
<!-- bite: c430ff69-b4b7-4b97-aa0a-8a279338eb64 -->

- **Not run yet:** written on 2026-12-12 without executing the code (the GORM builds, the false/0 patch persistence and the error mappings are unverified). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate, optional. Optional lesson 014a in [[backend/frameworks/net-http/index|net/http]], part 1 of 2 on GORM. Written against GORM v2 (`gorm.io/gorm`, `gorm.io/driver/postgres`) and Go 1.24 over the PostgreSQL 17 tables from [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|lesson 011]]–[[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]]; the driver is pgx's stdlib underneath. The orders store, transactions, `Preload` and hooks are in 014b. If your GORM version spells a config field differently, its docs for your version win.
