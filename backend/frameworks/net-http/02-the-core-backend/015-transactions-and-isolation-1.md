---
id: 0fa1ec25-f94e-4e34-8e6b-ee6457319e0f
---

# Transactions and Isolation 1: Lost Updates and Consistent Reads

**Isolation is how much one transaction is allowed to see of the others running at the same time.**

## Before you start
<!-- bite: b2955098-0d62-4a1b-ac2f-65b51328cfdd -->

You should have the pool, the orders `PostgresStore` and the last-plate transaction (`pgx.BeginFunc`) from [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]].

After this lesson you will be able to:

1. Spot a lost update, and fix it with an `UPDATE` that works from the current value.
2. Lock a row with `SELECT ... FOR UPDATE` when the code must read it before deciding.
3. Read several numbers from one consistent snapshot with Repeatable Read, using `pgx.TxOptions`.

## What isolation is
<!-- bite: 0b783724-90bd-4b9c-bace-a835c2289600 -->

The last plate now goes to exactly one customer. But that was one race, on one row, fixed with one `UPDATE`. What happens when two staff restock the same pot, or the kitchen reads two numbers that should agree? **Postgres lets you choose a level per transaction: Read Committed (the default), Repeatable Read, or Serializable. The higher the level, the more it behaves as if each transaction ran alone, and the more often Postgres has to refuse one and ask you to try again.** A transaction makes its own changes all-or-nothing. Isolation is about everyone else's changes, arriving in the middle of yours.

This is part 1 of 2. Here we fix two races that Read Committed allows, a lost restock and a double-edited order, and give the kitchen a summary whose numbers agree. Part 2 meets a rule no single row can protect, and Serializable.

## Where we stopped
<!-- bite: 65abf732-dd48-414b-adf1-a70b42d63d3d -->

Data with PostgreSQL 1–3 made Mama Put's data last, and the last-plate `UPDATE` made "look and take" one step. Postgres ran every statement at its default level, **Read Committed**, and for that one statement it was enough.

But Mama Put now has three more jobs that read and then write: staff restocking the pot, customers changing a pending order, and the kitchen reading its numbers for the day.

## Think of it like this
<!-- bite: 74bb5002-eb6a-44ee-9645-2c12212cb10a -->

Mama has one notebook where she writes how many plates are left. Tunde cooks 10 more plates of jollof. He looks: "3 left". He goes to wash his hands. Meanwhile Kemi cooks 5 more, looks ("3 left"), and writes "8". Tunde comes back and writes "13". The pot holds 18 plates; the notebook says 13. Five plates vanished from the books, though nobody ate them.

The fix is to stop writing the answer and start writing the change: "add 10", "add 5". Whoever writes second adds to what's there *now*.

**Where the picture stops working.** In Mama's notebook, Kemi can see Tunde's pen hovering. A database transaction can't see another one's work until it commits, and at Read Committed each statement sees the latest committed value, not the value your earlier statement saw. That gap between two statements is where every race in this lesson lives.

## Terms used in this lesson
<!-- bite: 238467aa-2b95-4c6d-bb65-031b69b6227a -->

1. **Isolation level**: This is the setting that decides what a transaction sees of other transactions' committed changes while it runs.
2. **Read Committed**: This is Postgres's default level. Each statement sees everything committed before that statement started, so two statements in one transaction can see different data.
3. **Repeatable Read**: This is the level where the whole transaction sees one **snapshot**: the database as it was when the transaction's first statement ran.
4. **Lost update**: This is when two transactions read the same value, each works out a new one, and the second write silently replaces the first.
5. **Row lock**: This is a mark Postgres puts on a row being changed (or read with `FOR UPDATE`). Another transaction that wants to change or lock the same row waits until the first commits or rolls back.

## Step 1: the lost restock
<!-- bite: f0c62549-34a1-4506-91cc-e60c8a805fb6 -->

Today staff restock with `PATCH /menu/{id}` from [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]], sending the new total: `{"portionsLeft": 13}`. The kitchen tablet works it out itself: read the dish, add what was cooked, send the result. That's the notebook story exactly. Two tablets, two reads of `3`, two writes, one lost.

Nothing is wrong with each request on its own. The problem is that **the client did the sum on a value that was already stale when it arrived**. No isolation level on the server fixes that, because the read and the write are two separate requests.

The fix is a route that sends the *change*, and SQL that adds it to whatever is there at the moment of writing:

```sql
UPDATE dishes
   SET portions_left = portions_left + $2
 WHERE id = $1
RETURNING id, name, price_naira, available, special, portions_left, created_at
```

`portions_left + $2` is worked out by Postgres while it holds the row lock. If Tunde's update runs first, Kemi's waits for it, then adds 5 to 13. Nothing is lost.

## Step 1: the store method
<!-- bite: 7723bb74-251e-43f7-b3a7-dbf4a9f1d538 -->

In `internal/menu/postgres.go`:

```go
func (s *PostgresStore) Restock(ctx context.Context, id int64, add int) (Dish, error) {
	dish, err := scanDish(s.pool.QueryRow(ctx, `
		UPDATE dishes SET portions_left = portions_left + $2
		 WHERE id = $1
		RETURNING `+dishColumns,
		id, add))
	var pgErr *pgconn.PgError
	if errors.As(err, &pgErr) && pgErr.Code == "23514" {
		return Dish{}, ErrBadCorrection
	}
	return dish, err
}
```

`scanDish` already turns "no row" into `ErrDishNotFound`. The other error is new. A correction that would take the pot below zero breaks the `CHECK (portions_left >= 0)` from [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], and Postgres answers with error code `23514` (check violation). pgx puts that code on a `*pgconn.PgError`, which `errors.As` finds. Import `github.com/jackc/pgx/v5/pgconn`.

The new error goes with the others in `internal/menu/menu.go`:

```go
ErrBadCorrection = apperr.New(apperr.RuleBroken, "not-enough-portions", "That correction would leave fewer than 0 portions.")
```

## Step 1: the input and the route
<!-- bite: fc42c2cc-bc9a-41bc-a141-5daed77100aa -->

The input, in `menu.go`. Up to 200 plates at a time, and a negative number is allowed, so staff can correct a miscount:

```go
type Restock struct {
	Add int `json:"add" validate:"ne=0,gte=-200,lte=200"`
}
```

`ne=0` means "not equal to 0": a restock of nothing is a mistake. `describeRule` from [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Validation 1]] doesn't know `ne` or `gte` yet, so add two cases:

```go
case "gte":
	return "must be at least " + fe.Param()
case "ne":
	return "can't be " + fe.Param()
```

The handler, in `internal/menu/handlers.go`, and its line in `Register`, behind the staff key:

```go
mux.Handle("POST /menu/{id}/restock", staff(httpx.HandlerFunc(h.restock)))

func (h *Handler) restock(w http.ResponseWriter, r *http.Request) error {
	id, err := httpx.PathID(r, "id")
	if err != nil {
		return err
	}
	in, err := httpx.Decode[Restock](w, r)
	if err != nil {
		return err
	}
	dish, err := h.svc.Restock(r.Context(), id, in.Add)
	if err != nil {
		return err
	}
	return httpx.WriteData(w, http.StatusOK, dish)
}
```

`Restock` joins the `Store` interface in `service.go`, and the service method just passes it on: `return s.store.Restock(ctx, id, add)`.

## Seeing the lost restock
<!-- bite: 3a2b1b01-f50c-4784-af7b-82f193cd5394 -->

Tunde's and Kemi's restocks, sent as totals and sent as changes.

![Two staff restock jollof, which has 3 portions: sent as totals with PATCH, both read 3, Tunde writes 13 and Kemi writes 8, so the pot shows 8 instead of 18; sent as changes with POST /menu/{id}/restock, Kemi's update waits for Tunde's row lock, then adds 5 to 13, giving 18](../../../images/nh-lost-restock.svg)

## Step 2: when the code has to read first
<!-- bite: a5c68272-7f1c-409e-b8e4-2a7367cf2c73 -->

Some changes can't be written as one `UPDATE`, because the code needs to look before it decides. Customers can now change a pending order: `PATCH /orders/{id}` with a new quantity. The steps are:

1. Read the order: its dish, its quantity, and whether it's still pending.
2. Work out the difference: from 2 plates to 3 means take 1 more portion; from 3 to 1 means give 2 back.
3. Take or give back that many portions, and save the new quantity.

Two edits at once, from a phone that sent twice or two family members on one account, both read "2 plates", both work out their difference from 2, and the pot ends up wrong. That's a lost update again, inside our own code.

The fix is to lock the order row when we read it, with `SELECT ... FOR UPDATE`. The second edit's `SELECT` then waits until the first edit commits, and reads the new quantity.

A new error in `internal/orders/orders.go`, for an order the kitchen has already moved on:

```go
ErrOrderNotPending = apperr.New(apperr.Conflict, "order-not-pending", "That order is already being cooked, so it can't change.")
```

## Step 2: the store method
<!-- bite: 417d6110-5d4c-4416-b4c3-758cd7d84a8a -->

In `internal/orders/postgres.go`:

```go
func (s *PostgresStore) ChangeQuantity(ctx context.Context, id int64, quantity int) (Order, error) {
	var order Order
	err := pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		current, err := scanOrder(tx.QueryRow(ctx,
			"SELECT "+orderColumns+" FROM orders WHERE id = $1 FOR UPDATE", id))
		if err != nil {
			return err // ErrOrderNotFound, or a real failure
		}
		if current.Status != StatusPending {
			return ErrOrderNotPending
		}

		difference := quantity - current.Quantity // +1 takes a portion, -2 gives two back
		var price int
		err = tx.QueryRow(ctx, `
			UPDATE dishes SET portions_left = portions_left - $2
			 WHERE id = $1 AND portions_left >= $2 AND (available OR $2 <= 0)
			RETURNING price_naira`,
			current.DishID, difference).Scan(&price)
		if errors.Is(err, pgx.ErrNoRows) {
			return ErrNotEnoughPortions
		}
		if err != nil {
			return fmt.Errorf("change portions: %w", err)
		}

		order, err = scanOrder(tx.QueryRow(ctx,
			"UPDATE orders SET quantity = $2, total_naira = $3 WHERE id = $1 RETURNING "+orderColumns,
			id, quantity, price*quantity))
		return err
	})
	if err != nil {
		return Order{}, err
	}
	return order, nil
}
```

## Step 2: what the lock does
<!-- bite: d028b82f-5665-4ba8-8c7e-2c1988c2f1d1 -->

Three things in that code are worth slowing down for.

1. **`FOR UPDATE` locks only for this transaction.** The lock is released at `COMMIT` or `ROLLBACK`, which `BeginFunc` always does. That's why the read and the writes must be inside one transaction: a lock taken outside one ends with its own statement.
2. **The status check is inside the lock.** If the kitchen marks the order ready while the customer is editing, one of them waits for the other. The edit either sees `pending` and finishes, or sees `ready` and returns `ErrOrderNotPending`. Never both.
3. **Giving portions back uses the same statement.** When `difference` is negative, `portions_left - (-2)` adds 2, and `portions_left >= -2` is always true. One statement for both directions. `(available OR $2 <= 0)` means a finished dish can still take portions back, but can't give more out.

The order is charged at today's price, which may differ from the price when it was placed. That's a business choice; Mama has decided it's fair.

## Step 2: the service and the route
<!-- bite: bdce7759-9c7b-4f56-b415-bd4afa52aafa -->

The service checks the quantity the same way `Place` does, then lets the store do the locked part:

```go
func (s *Service) ChangeQuantity(ctx context.Context, id int64, quantity int) (Order, error) {
	if quantity < 1 || quantity > 20 {
		return Order{}, ErrBadQuantity
	}
	return s.store.ChangeQuantity(ctx, id, quantity)
}
```

`ChangeQuantity` joins the orders `Store` interface. The input and the handler, in `orders.go` and `handlers.go`:

```go
type QuantityChange struct {
	Quantity int `json:"quantity" validate:"gte=1,lte=20"`
}

mux.Handle("PATCH /orders/{id}", httpx.HandlerFunc(h.change))
```

`h.change` is the same shape as `restock`: `PathID`, `Decode[QuantityChange]`, the service, `WriteData` with 200. `WriteError` already maps the kinds: `ErrOrderNotFound` is 404, `ErrOrderNotPending` is 409, and `ErrNotEnoughPortions` is 422. Who may edit which order comes in [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-1|Authorization 1]]; for now anyone with the order's id can.

## Seeing the order edit with a lock
<!-- bite: 17521e07-75ec-483f-a99b-6dad8036dbec -->

Two edits of one order, at the same moment, without and with `FOR UPDATE`.

![An order for 2 plates is edited to 3 and to 4 at the same moment: without a lock both read 2, take 1 and 2 portions, 3 in all, while the order ends at 4 plates, which needed only 2 more; with FOR UPDATE the second edit waits, reads 3, takes 1 more, so 2 portions are taken in all and the books match](../../../images/nh-order-edit-lock.svg)

## Step 3: a summary whose numbers agree
<!-- bite: 386fd3b1-2ea5-4fb6-92c6-75a134c81407 -->

The kitchen wants one screen at the start of each shift: how many orders are waiting, how many plates that is, today's takings, and what's left in each pot. `GET /orders/summary`, behind the staff key, needs three queries:

```sql
SELECT count(*), coalesce(sum(quantity), 0)
  FROM orders WHERE status = 'pending';

SELECT coalesce(sum(total_naira), 0)
  FROM orders WHERE created_at >= date_trunc('day', now() AT TIME ZONE 'Africa/Lagos') AT TIME ZONE 'Africa/Lagos';

SELECT name, portions_left FROM dishes WHERE available ORDER BY name;
```

At Read Committed each statement gets its own fresh view. If an order is placed between the first and the second query, the screen shows "12 orders waiting" next to takings that already include a 13th, and a pot that's already one plate lower. Each number was true; together they never were.

At **Repeatable Read**, all three see the snapshot taken at the first query. pgx has a second helper for this, `pgx.BeginTxFunc`, which is `BeginFunc` plus options:

```go
opts := pgx.TxOptions{IsoLevel: pgx.RepeatableRead, AccessMode: pgx.ReadOnly}
err := pgx.BeginTxFunc(ctx, s.pool, opts, func(tx pgx.Tx) error {
	// the three queries, each with tx
})
```

`pgx.RepeatableRead` and `pgx.ReadOnly` are constants pgx turns into `BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY`. No text of yours goes into that SQL, so there's nothing a request could slip into it.

`READ ONLY` makes Postgres refuse any write in the transaction, which documents the intent and catches a mistake. And a read-only Repeatable Read transaction is never refused: only transactions that *write* can hit the "could not serialize" error that part 2 deals with.

## Step 3: the summary in Go
<!-- bite: 30b68777-beb0-4d82-b198-92906578744b -->

The result type, in `orders.go`:

```go
type Pot struct {
	Name         string `json:"name"`
	PortionsLeft int    `json:"portionsLeft"`
}

type Summary struct {
	OrdersWaiting int   `json:"ordersWaiting"`
	PlatesWaiting int   `json:"platesWaiting"`
	TakingsNaira  int   `json:"takingsNaira"`
	Pots          []Pot `json:"pots"`
}
```

The store method fills it inside the transaction. The first two queries use `QueryRow(...).Scan`, and the pots use `tx.Query` and `pgx.CollectRows`:

```go
rows, _ := tx.Query(ctx, "SELECT name, portions_left FROM dishes WHERE available ORDER BY name")
sum.Pots, err = pgx.CollectRows(rows, pgx.RowToStructByPos[Pot])
```

`CollectRows` reads every row, closes `rows` and checks `rows.Err()` for you, the three jobs [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] did by hand. An error from `Query` itself shows up there too, which is why it's safe to ignore it with `_` on the line above.

The route goes in `Register`, behind the staff key:

```go
mux.Handle("GET /orders/summary", staff(httpx.HandlerFunc(h.summary)))
```

It doesn't clash with `GET /orders/{id}`. Both match `/orders/summary`, and the more specific pattern wins, as in [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]]. So `summary` is never read as an order id.

## Seeing one snapshot
<!-- bite: 3ac2cb49-7d69-4e7b-bfea-d47ca152b718 -->

The same three queries, with an order placed between the first and the second.

![The summary's three queries with order 13 committed after the first one: at Read Committed the first says 12 orders waiting, the second's takings include order 13, and the third shows the pot one plate lower, so the numbers disagree; at Repeatable Read all three see the snapshot from the first query, and order 13 appears in the next summary](../../../images/nh-snapshot.svg)

## The Go in this lesson
<!-- bite: a1d682e8-0c05-4ab1-b80a-0bc551083e4f -->

1. **`var pgErr *pgconn.PgError` and `errors.As(err, &pgErr)`**: `errors.As` looks down the error chain for a value of that type and, if it finds one, puts it in `pgErr`. Then `pgErr.Code` is Postgres's five-character error code.
2. **`validate:"ne=0,gte=-200,lte=200"`**: Three rules on one number, checked in order. `ne` is "not equal", `gte` "greater than or equal", `lte` "less than or equal".
3. **`pgx.TxOptions{IsoLevel: pgx.RepeatableRead, AccessMode: pgx.ReadOnly}`**: A struct of options with named fields. Fields left out keep their zero value, which pgx reads as "the server's default".
4. **`pgx.CollectRows(rows, pgx.RowToStructByPos[Pot])`**: A generic function. `RowToStructByPos[Pot]` fills a `Pot` from the row's columns in order: the first column into `Name`, the second into `PortionsLeft`.

## Your project so far
<!-- bite: a894d9a1-2c75-4adb-b11b-ee224ab06528 -->

```text
mama-put/
└── internal/
    ├── httpx/
    │   └── json.go              ← describeRule knows gte and ne
    ├── menu/
    │   ├── menu.go              ← NEW: Restock input, ErrBadCorrection
    │   ├── postgres.go          ← Restock: portions_left = portions_left + $2, 23514 → ErrBadCorrection
    │   ├── service.go           ← Store has Restock
    │   └── handlers.go          ← POST /menu/{id}/restock (staff)
    └── orders/
        ├── orders.go            ← NEW: QuantityChange, Summary, Pot, ErrOrderNotPending
        ├── postgres.go          ← ChangeQuantity with SELECT ... FOR UPDATE; Summary at Repeatable Read
        ├── service.go           ← ChangeQuantity, Summary
        └── handlers.go          ← PATCH /orders/{id}, GET /orders/summary (staff)
```

Only the changed files are shown.

## Common mistakes
<!-- bite: 14af5f39-993f-4903-8b43-3694fbc2dca5 -->

1. **Sending totals for things that are changed by adding.** Two clients, one lost. Send the change and add it in SQL.
2. **Reading, deciding, then writing without a lock.** Another transaction changes the row in between. `SELECT ... FOR UPDATE`, inside a transaction.
3. **Taking a lock outside a transaction.** A `FOR UPDATE` through `s.pool` locks only for its own statement and protects nothing.
4. **Using `s.pool` inside `BeginFunc`.** That query runs on another connection, outside the transaction and outside its lock. Use `tx` for everything.
5. **Reading related numbers in separate statements at Read Committed.** Each is true; together they may not be. Use one Repeatable Read, read-only transaction.

## Check your understanding
<!-- bite: c72e6f99-b759-4877-af7c-6106db4b5630 -->

Try each one before you open the answer.

1. <!-- q: open id="825e9767" -->
   Jollof has 3 portions. Tunde's tablet sends `{"portionsLeft": 13}` and Kemi's sends `{"portionsLeft": 8}`, both worked out from 3. How many portions does the database show, and how many are really in the pot?

   <details><summary>Answer</summary>

   It shows whichever was written last, 8 or 13. The pot really holds 18 (3 + 10 + 5). Each tablet did its sum on a value that was already out of date, so one restock was lost.

   </details>

2. <!-- q: mcq id="1f296aa4" -->
   Which statement restocks egusi safely, whatever other staff do at the same moment?

   - [x] `UPDATE dishes SET portions_left = portions_left + 5 WHERE id = 4`
   - [ ] `UPDATE dishes SET portions_left = 9 WHERE id = 4`
   - [ ] `SELECT portions_left FROM dishes WHERE id = 4`, then an `UPDATE` with the result plus 5
   - [ ] The same as the second, at Repeatable Read

   <details><summary>Answer</summary>

   The first: Postgres adds 5 to the value it finds while holding the row lock, so a second restock waits and adds to the new value. The others all write a number worked out from a value that may already be stale.

   </details>

3. <!-- q: mcq id="3a9a13f6" -->
   Why does `ChangeQuantity` read the order with `SELECT ... FOR UPDATE`, through `tx`?

   - [x] So a second edit of the same order waits, then reads the new quantity
   - [ ] So the kitchen can't read the order at all
   - [ ] Because `SELECT` can't run inside a transaction without it
   - [ ] So Postgres checks the quantity is between 1 and 20

   <details><summary>Answer</summary>

   The code works out the difference from the quantity it read. With the lock, a second edit's `SELECT` waits until the first commits, so it works from the new quantity. Ordinary reads by the kitchen aren't blocked.

   </details>

4. <!-- q: exact id="54f75461" answer="5" -->
   An order for 1 plate of fried rice is edited to 3 and to 4 at the same moment, with no lock, so both edits read 1. How many portions are taken from the pot in all? Answer with a number.

   <details><summary>Answer</summary>

   5. The edit to 3 takes 3 − 1 = 2, and the edit to 4 takes 4 − 1 = 3. The order ends at 4 plates, which needed only 3 more than the original 1, so one portion vanished from the pot.

   </details>

5. <!-- q: gap id="f9c55652" answers="RepeatableRead|pgx.RepeatableRead" -->
   For the kitchen summary, all three queries should see one snapshot. In `pgx.TxOptions{IsoLevel: pgx.___}`, the blank is ___.

   <details><summary>Answer</summary>

   `RepeatableRead`. Every statement in the transaction sees the database as it was at the transaction's first query.

   </details>

6. <!-- q: open id="05715be9" -->
   The summary runs at Repeatable Read and `READ ONLY`. Can Postgres refuse it with a "could not serialize" error? Why or why not?

   <details><summary>Answer</summary>

   No. That error is for transactions that write something conflicting with another transaction's writes. A read-only transaction only reads its snapshot, so there's nothing to conflict, and it always succeeds.

   </details>

## Practice
<!-- bite: 5e3638e5-fddf-472d-98e5-627a0e18e70a -->

1. Add `POST /menu/{id}/restock`, and `Restock` to `menu.MemoryStore` so the service tests still compile. Keep `PATCH /menu/{id}` for name, price and availability.
2. Add `PATCH /orders/{id}` with `ChangeQuantity`, a `ChangeQuantity` on the test `fakeStore`, and the summary route at Repeatable Read.
3. Run the lost-restock race by hand: two `curl` restocks of `+10` and `+5` started together with `&`, then `wait`, ten times. Then the same with two `PATCH` totals of `13` and `8`.

**Done when** `make test` passes; ten runs of the two restocks always add exactly 15 portions; two parallel edits of one order (to 3 and to 4) leave the pot matching the final quantity; and editing an order the kitchen has marked ready gets `409 order-not-pending`.

## Before moving on
<!-- bite: 902d499c-2a67-41cc-93db-3cc70bbfdfc1 -->

Mama Put no longer loses restocks or miscounts edited orders, and the kitchen's summary shows numbers that were all true at the same moment.

Every fix so far locked a row that already existed. But Mama has a new rule: the kitchen can only have 30 plates waiting at once. "Is there room?" is a question about many orders, including ones that don't exist yet. There's no single row to lock.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]. A rule across many rows, Serializable with a retry, and two transactions waiting for each other forever.

## Related
<!-- bite: b75ca31c-e615-4924-9857-02e6c66abcbd -->

- [[backend/05-database-internals/09-isolation-levels-1/index|Isolation Levels 1]]: Read Committed and Repeatable Read, stepped through on two connections
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: atomic updates and `FOR UPDATE`, in any framework
- [[backend/frameworks/express/02-the-core-backend/015-transactions-and-isolation-1|The same lesson in Express]]
- [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Previous: Data with PostgreSQL 3]]

## About this lesson
<!-- bite: 0a767c0b-52b2-4981-a97d-3e27a0ca6aab -->

- **Not run yet:** written on 2026-12-11 without running the code (see the subject's live-run list).
- **Level:** Intermediate. Lesson 15, part 1 of 2 on transactions and isolation, in [[backend/frameworks/net-http/index|net/http]]. Covers isolation levels, lost updates from client-side sums and the relative `UPDATE` that fixes them, Postgres error codes through `*pgconn.PgError`, `SELECT ... FOR UPDATE` for read-decide-write inside `pgx.BeginFunc`, editing a pending order safely, and a read-only Repeatable Read snapshot with `pgx.BeginTxFunc`. Written for Go 1.24 or later, pgx v5 and PostgreSQL 17.
- **History:** planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order; written on 2026-12-11 from the [[backend/frameworks/express/02-the-core-backend/015-transactions-and-isolation-1|Express version]].
