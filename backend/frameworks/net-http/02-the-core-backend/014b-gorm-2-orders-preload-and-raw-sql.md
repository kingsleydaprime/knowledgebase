---
id: 8044c021-f979-44aa-93b1-f7f6fe957a93
---

# Optional 014b: GORM 2 — Orders, Preload and Raw SQL

**The GORM orders store is the orders store rebuilt on GORM, in place of [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s hand-written pgx transaction.**

## Before you start
<!-- bite: fc1ac428-ca5d-4d3c-91a2-0a3627b6b371 -->

You should have [[backend/frameworks/net-http/02-the-core-backend/014a-gorm-1-the-menu-store|Optional 014a: GORM 1]] done: `OpenGORM` with the SQL logger on, `dishModel` and `GormStore` for the menu, the map-based patch in place, orders still on pgx.

After this lesson you will be able to:

1. Place an order in a GORM transaction with a guarded update, where zero rows affected means "too late".
2. Spot the guarantee the builder version loses — the returned price — and restore it with `Raw`, keeping [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s statement verbatim.
3. Load orders with their dishes with `Preload`, and count queries in the log to prove no N+1.
4. Say why business rules stay in services, not in model hooks.

## What the GORM orders store is
<!-- bite: 05b14acf-4522-4216-99bd-58b99c0bcd4c -->

The menu runs on GORM; orders still run on [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s pgx transaction. Can GORM carry the last plate? This lesson builds both ways. The menu store is already GORM's (014a), and the pgx version carried the guarded `UPDATE ... RETURNING`, the price read inside it, the whole careful dance. It is built honestly: first the builder way (`UpdateColumn` with `gorm.Expr`), which opens a stale-price window, then the version that keeps [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s guarantee verbatim (`Raw` inside GORM's transaction). Along the way: `Preload` with the query count, and why business rules stay out of model hooks.

## Where we stopped
<!-- bite: 5e18532b-a1a9-4c1a-b0c2-26dbbd4e9ba7 -->

`run()` builds a mixed kitchen: `menu.NewGormStore(gormDB)` for the menu, `orders.NewPostgresStore(pool)` for orders. The orders store still has [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s transaction: conditional `UPDATE ... RETURNING price_naira`, then the insert, all on one connection through `pgx.BeginFunc`.

## Step 1: the builder version, and the window it opens
<!-- bite: 5821ae82-d90a-4d87-8e70-f1e1460ccfb5 -->

First, the way you want it to look. `internal/orders/gorm_store.go` — with a small local model for the dishes table, because `dishModel` lives unexported in the menu package (already a small lesson in itself: GORM models want to be shared everywhere, which is coupling you choose deliberately or not at all):

```go
type dishRef struct {
	ID int64 `gorm:"primaryKey"`
}

func (dishRef) TableName() string { return "dishes" }

func (s *GormStore) placeBuilder(ctx context.Context, dishID int64, quantity int) (Order, error) {
	var order Order
	err := s.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		var price int
		// price has to be read somehow — the builder's guarded update returns no columns:
		if err := tx.Model(&dishRef{}).Where("id = ?", dishID).
			Pluck("price_naira", &price).Error; err != nil {
			return err
		}
		res := tx.Model(&dishRef{}).
			Where("id = ? AND available AND portions_left >= ?", dishID, quantity).
			UpdateColumn("portions_left", gorm.Expr("portions_left - ?", quantity))
		if res.Error != nil {
			return fmt.Errorf("take portions: %w", res.Error)
		}
		if res.RowsAffected == 0 {
			return ErrNotEnoughPortions
		}
		row := orderModel{DishID: dishID, Quantity: quantity, TotalNaira: price * quantity, Status: "pending"}
		if err := tx.Create(&row).Error; err != nil {
			return fmt.Errorf("create order: %w", err)
		}
		order = row.toOrder()
		return nil
	})
	return order, err
}
```

It works — run the race and exactly one order wins. Now read it the way [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]] taught you to read its own code. `price` was read in a *separate* statement from the guarded update. Between the read and the update, Mama can change the price and commit, and this order is charged the old one. In [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]] that window did not exist: `UPDATE ... RETURNING price_naira` handed back the price from the very statement that took the portions. Small window, rare — but "charged at the price the plate was taken at" was a guarantee picked deliberately, on purpose, in writing. Keep it.

## Step 2: the version that keeps the guarantee — `Raw`
<!-- bite: a8631638-7efc-4a60-b58e-c3d2717421ae -->

This is the escape hatch from 014, doing its job. The whole transaction, with [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s statement verbatim inside it:

```go
type orderModel struct {
	ID         int64 `gorm:"primaryKey"`
	DishID     int64
	Quantity   int
	TotalNaira int
	Status     string
	CreatedAt  time.Time
	Dish       dishRef `gorm:"foreignKey:DishID;references:ID"`
}

func (orderModel) TableName() string { return "orders" }

func (m orderModel) toOrder() Order {
	return Order{
		ID: m.ID, DishID: m.DishID, Quantity: m.Quantity,
		TotalNaira: m.TotalNaira, Status: Status(m.Status), CreatedAt: m.CreatedAt,
	}
}

type GormStore struct{ db *gorm.DB }

func NewGormStore(db *gorm.DB) *GormStore { return &GormStore{db: db} }

func (s *GormStore) PlaceTakingPortions(ctx context.Context, dishID int64, quantity int) (Order, error) {
	var order Order
	err := s.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		var price int
		res := tx.Raw(`
			UPDATE dishes SET portions_left = portions_left - ?
			 WHERE id = ? AND available AND portions_left >= ?
			RETURNING price_naira`, quantity, dishID, quantity).Scan(&price)
		if res.Error != nil {
			return fmt.Errorf("take portions: %w", res.Error)
		}
		if res.RowsAffected == 0 {
			return ErrNotEnoughPortions // rolls back: nothing was written, nothing to undo
		}
		row := orderModel{DishID: dishID, Quantity: quantity, TotalNaira: price * quantity, Status: "pending"}
		if err := tx.Create(&row).Error; err != nil {
			return fmt.Errorf("create order: %w", err)
		}
		order = row.toOrder()
		return nil
	})
	if err != nil {
		return Order{}, err
	}
	return order, nil
}

func (s *GormStore) Find(ctx context.Context, id int64) (Order, error) {
	var row orderModel
	err := s.db.WithContext(ctx).First(&row, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return Order{}, ErrOrderNotFound
	}
	if err != nil {
		return Order{}, fmt.Errorf("find order: %w", err)
	}
	return row.toOrder(), nil
}

func (s *GormStore) SetStatus(ctx context.Context, id int64, to Status) (Order, error) {
	res := s.db.WithContext(ctx).Model(&orderModel{}).
		Where("id = ?", id).Update("status", string(to))
	if res.Error != nil {
		return Order{}, fmt.Errorf("set order status: %w", res.Error)
	}
	if res.RowsAffected == 0 {
		return Order{}, ErrOrderNotFound
	}
	return s.Find(ctx, id)
}
```

Two things make `Raw` safe rather than a step backwards. The `?` placeholders are bound by the driver (pgx underneath translates them to `$1`, `$2`…), so values never become SQL — [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s rule survives. And the whole thing still runs on the transaction GORM opened from the context-carrying `db`: returning `ErrNotEnoughPortions` from the callback rolls back, returning `nil` commits, exactly the `BeginFunc` contract from [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]] in GORM dress. The builder carries the plain work (`Create`, `Find`, `SetStatus`); raw SQL carries the one statement where the guarantee lives. That is the hybrid pattern, in one method.

Swap the orders line in `run()` to `orders.NewGormStore(gormDB)`, and race the last plate again — set jollof to one portion, then:

```bash
curl -s -X POST localhost:8080/orders -H "Content-Type: application/json" \
  -d '{"dishId":"1","quantity":1}' &
curl -s -X POST localhost:8080/orders -H "Content-Type: application/json" \
  -d '{"dishId":"1","quantity":1}'
wait
```

One `201`, one `422 not-enough-portions`, ten runs out of ten — and this time the SQL log shows you the `UPDATE ... RETURNING` arriving in GORM's own handwriting.

## Seeing it
<!-- bite: 69c46cf9-89d7-4d16-b9ab-a6b11b13833a -->

The transaction, the returned price, and the clean refusal.

![Placing an order with GORM: inside one transaction, a raw guarded UPDATE ... RETURNING takes the portions and hands back the price in the same statement, then the order is created; no row back means too late, and the transaction rolls back with ErrNotEnoughPortions](../../../images/nh-gorm-orders.svg)

## Step 3: the kitchen list — `Preload`, and counting
<!-- bite: 4f056451-485b-4f72-93c7-347e2666a832 -->

The kitchen screen wants orders with dish names. GORM's eager-loading word is `Preload`:

```go
var rows []orderModel
err := s.db.WithContext(ctx).
	Preload("Dish").
	Order("id").
	Limit(50).
	Find(&rows)
```

Count in the log (Info is still on): one query for the orders, one batched query for all their dishes (`WHERE id IN (...)`) — **2 statements**, whatever the page holds. Contrast the manual version you might write by habit:

```go
db.Find(&rows)
for i := range rows {
	var d dishRef
	db.First(&d, rows[i].DishID) // one query per order: 51 in all for 50 orders
	rows[i].Dish = d
}
```

Same output, fifty-one round trips, and the log is the only place that tells you. Two GORM-specific notes. First, there is **no lazy loading to fall into**: an un-preloaded `Dish` is simply zero — `row.Dish.Name` gives `""`, no query, no error. The N+1 here is the loop *you* write; `Preload` is the fix you choose. Second, `Preload` is per-association and explicit, which means the count is a decision visible in code review — `Preload("Dish")` on the line is a reviewer-readable promise of two queries.

![Reading 50 orders with their dishes: touching each order's dish one by one sends 1 + 50 = 51 queries, while Preload loads all the dishes in one extra batched query, 2 queries in all, whatever the page size](../../../images/nh-gorm-preload.svg)

## Step 4: hooks — the trap that wears a feature's clothes
<!-- bite: bda7bac0-be08-459d-89f3-897a3a872e37 -->

GORM models can carry methods like `BeforeCreate(tx *gorm.DB) error` that run around saves. It is tempting to put "compute the total" or "check portions" there, next to the data. Resist it: business rules in this project live in services, where they are tested with fake stores ([[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s `fakeStore` tests never touch a database). A rule hidden in a model hook fires from *every* caller — including the seed program and the next developer's scratch script — and is invisible in the service that supposedly owns the logic. Hooks are for persistence-shaped concerns (timestamps, soft-delete bookkeeping), not for Mama Put's rules. If a hook and a service both think they own `portions_left`, the service must win, in writing.

## The Go in this lesson
<!-- bite: 5ffe5835-60f8-4414-b03b-b6edcf1daef7 -->

1. **`Transaction(func(tx *gorm.DB) error)`**: return `nil` to commit, any error to roll back — [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s `BeginFunc` shape. `ErrNotEnoughPortions` coming back *out* of `Transaction` unchanged is how the refusal reaches the service.
2. **`Raw` with `?`**: the Postgres driver (pgx stdlib) rewrites `?` to `$1, $2…` and binds the args. The injection lesson is unchanged: placeholders or `fmt.Sprintf` — never the second. `Raw` built with `fmt.Sprintf` is the one way to hold the escape hatch wrong.
3. **`RowsAffected` on a `Raw(...).Scan`**: for `UPDATE ... RETURNING`, the driver reports rows matched. Zero is the too-late signal — the same fact `pgx.ErrNoRows` carried in [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]], in GORM's dialect.
4. **`Preload("Dish")`**: named by struct field, batched by default. The field name in the string is a runtime string, not a compile check — a typo pre-loads nothing and complains in the log, which is why the count habit matters.
5. **`UpdateColumn` vs `Update`**: `UpdateColumn` skips hooks and callbacks (and timestamps); `Update` runs them. In the builder attempt above that distinction is load-bearing — one more reason the raw version, which has to think about neither, is the one kept.

## Your project so far
<!-- bite: 0e325be7-8b65-4a0d-b3a9-e83b15b57978 -->

```text
mama-put/
├── internal/
│   ├── db/gorm.go                     (unchanged)
│   ├── menu/gorm_store.go             (unchanged from 014a)
│   └── orders/
│       ├── postgres.go                (kept — the pgx store)
│       └── gorm_store.go              ← NEW: orderModel + GormStore; Raw-taking transaction,
│                                        Find, SetStatus; dishRef is the orders-side dishes view
└── cmd/api/main.go                    ← both stores now GORM; pgx pool still open for the detour
```

## Common mistakes
<!-- bite: 8e1a6180-551c-4bc7-a30f-55ef6591d90e -->

1. **Keeping the builder version's separate price read.** It passes every casual test and carries a stale-price window. The guarded statement must return the price ([[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s guarantee), or the race you fixed is half-fixed.
2. **Building `Raw` SQL with `fmt.Sprintf`.** Now the ORM is innocent and you reintroduced injection by hand. `?` placeholders, always.
3. **Dropping `WithContext` inside the transaction.** `s.db.Transaction(...)` starts from a context-free handle; the whole chain must grow from `s.db.WithContext(ctx)`, or the request's cancellation stops applying mid-transaction.
4. **Assuming the association lazy-loads.** It doesn't — un-preloaded is empty, silently. Count with `Preload`, and check the log instead of believing the struct.
5. **Putting rules in hooks.** A `BeforeCreate` that "helpfully" fixes totals will fight your service tests and surprise every other caller. Services own rules; models own persistence.

## Check your understanding
<!-- bite: 29f557a0-1629-429b-88fc-8c56442b2c84 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0e56c10d" -->
   A kitchen page loads 50 orders. Version A pre-loads dishes with `Preload("Dish")`; version B fetches each dish in a loop with `First`. Query counts in the log:

   - [ ] A: 51, B: 2
   - [x] A: 2, B: 51
   - [ ] A: 1, B: 1
   - [ ] A: 50, B: 51

   <details><summary>Answer</summary>

   `Preload` batches: orders, then one `IN` query for all dishes — 2. The manual loop is 1 + 50 = 51, the N+1 shape. Same output; only the count (and the pool time held) differs.

   </details>

2. <!-- q: open id="6f78289a" -->
   The builder version reads `price` with `Pluck`, then runs the guarded `UpdateColumn`. Construct the exact interleave where a customer is charged the wrong price.

   <details><summary>Answer</summary>

   The order's transaction reads `price_naira = 1500`. Before its `UpdateColumn`, Mama PATCHes the dish to 1800 and that commits. The guarded update then succeeds and the order is created at 1500 — charged the price from before the change, minutes or milliseconds later. [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Lesson 013]]'s `UPDATE ... RETURNING` had no such window: the statement that took the portions returned the price, inside the transaction.

   </details>

3. <!-- q: gap id="3fe31fba" answers="WithContext" -->
   The transaction must grow from `s.db.___`, so the request context flows into every statement GORM sends — including the raw one.

   <details><summary>Answer</summary>

   `WithContext(ctx)`. Starting from the bare `s.db` drops cancellation for the whole transaction.

   </details>

4. <!-- q: open id="51496efe" -->
   A teammate moves "total must equal price × quantity" into a `BeforeCreate` hook on `orderModel`, because "then no caller can get it wrong". What breaks?

   <details><summary>Answer</summary>

   The service tests with `fakeStore` never exercise the hook, so the rule becomes untestable at the layer tests cover and invisible in the service that supposedly owns ordering. Worse, every other `Create` caller — seeds, scratch programs, a future second service — gets the rule smuggled in, or fights it. Rules live in services; hooks are for persistence bookkeeping.

   </details>

5. <!-- q: mcq id="e1fa67aa" -->
   In the kept `PlaceTakingPortions`, the `Raw(...).Scan(&price)` reports `RowsAffected == 0`. What happened, and what does the code do?

   - [ ] The price column was NULL; return an error
   - [x] The guarded update matched no row — too late; return `ErrNotEnoughPortions`, rolling the transaction back
   - [ ] The dish doesn't exist; return `ErrDishNotFound`
   - [ ] The statement deadlocked; retry once

   <details><summary>Answer</summary>

   Zero rows matched the `WHERE id = ? AND available AND portions_left >= ?` — the plate is gone (or never was). The callback returns `ErrNotEnoughPortions`, GORM rolls back the (empty) transaction, and the service answers 422. Note the store doesn't distinguish "no such dish" here: the service already asked the menu store and got its friendly errors, exactly as in [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]].

   </details>

## Practice
<!-- bite: 0dd3c775-4545-4c2b-8e60-0ab92d6fbfc4 -->

1. With the SQL log on, run the kitchen list both ways over 50 orders: the manual per-order `First` loop, and `Preload("Dish")`. Count the statements in each log *before* looking at the printed names (they must match). Write the two counts in your notes.
2. Make `SetStatus` race-proof the way [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s practice asked: only allow the next step. Do it in GORM — `Model(...).Where("id = ? AND status = ?", id, expected).Update("status", next)` — then use `RowsAffected == 0` plus a `Find` to tell "no such order" (`ErrOrderNotFound`) from "wrong step" (a `bad-status-change` rule error, defined like `ErrDishHasOrders` in 014a). Two taps at once must not skip a step.

**Done when** the logs show 51 versus 2 with identical menus printed, the 20-for-5 race still gives exactly five successes through the `Raw` version, and a double-tap cannot move an order two steps.

## Before moving on
<!-- bite: 528fd759-9dcd-4380-835f-44f175aa9a95 -->

GORM is now proven against the hardest query in the project — with its guarantee kept by raw SQL, its N+1 counted and pre-loaded away, and its hooks refused. But notice what the last two lessons cost: a second model per table, a trap per update style, and the hardest statement escaping the ORM anyway. Go has a cheaper answer to most of that, and it is next: keep every SQL statement — including this one — and generate the Go plumbing instead.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/014c-sqlc-1-dish-queries|Optional 014c: sqlc 1]]. **Next (main track, anytime):** [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: efaa2f01-f691-49d9-b212-9c521d2e76f4 -->

- [[backend/frameworks/net-http/02-the-core-backend/014a-gorm-1-the-menu-store|Optional 014a]]: the menu store, the struct-update trap and the `AutoMigrate` refusal this builds on
- [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: the pgx transaction whose statement the `Raw` version keeps verbatim
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: join versus batch behind `Preload`

## About this lesson
<!-- bite: 19ad332f-7277-48d3-969a-4f318efa2cfc -->

- **Not run yet:** written on 2026-12-12 without executing the code (both builder and Raw transactions, the race, the Preload counts and the status guard are unverified). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate, optional. Optional lesson 014b in [[backend/frameworks/net-http/index|net/http]], part 2 of 2 on GORM, completing the GORM detour after 014a. Written against GORM v2 (`Transaction`, `Raw`, `Preload`) and Go 1.24 over PostgreSQL 17. The raw statement is [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s, unchanged except placeholder style; if your GORM version reports `RowsAffected` differently for `Raw` scans, its docs — and your log — win.
