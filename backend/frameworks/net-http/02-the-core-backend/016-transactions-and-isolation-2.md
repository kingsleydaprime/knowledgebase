---
id: 253cdf7c-9270-41c8-a342-c95114af7160
---

# Transactions and Isolation 2: Write Skew, Serializable and Deadlocks

**Write skew is when two transactions read the same rows, each decides from what it read that its own change is allowed, and each writes something different.**

## Before you start
<!-- bite: ac24e535-45e0-43c3-9a5a-cd757395736b -->

You should have the restock route, `ChangeQuantity` with `SELECT ... FOR UPDATE`, and `pgx.BeginTxFunc` with `pgx.TxOptions` from [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

After this lesson you will be able to:

1. Recognise write skew: two transactions that each check a rule, both pass, and together break it.
2. Run a transaction at Serializable and retry it when Postgres refuses it.
3. Explain a deadlock, and avoid it by always locking rows in the same order.
4. Test a race in Go with two connections.

## What write skew is
<!-- bite: 7fc5a358-a5bd-4a7a-9432-ffc1d793b766 -->

Mama's kitchen can only have 30 plates waiting at once. Checking "is there room?" means adding up many orders, and the order that would break the rule doesn't exist yet. So what do you lock when there's nothing to lock? **Neither overwrites the other, so no row lock notices, but together they break a rule that each one checked.** It's the race that Read Committed and even Repeatable Read let through.

This is part 2 of 2. We add Mama's kitchen limit, watch it break, fix it with Serializable and a retry, and then meet the other way two transactions can trip over each other: a deadlock.

## Where we stopped
<!-- bite: 27d79309-478f-4f83-a4f8-6b5bfa9b35c5 -->

Part 1 fixed lost updates by writing changes instead of totals, and by locking a row with `FOR UPDATE` before deciding. Both worked because there was one row that everyone touched: the dish, or the order.

## Think of it like this
<!-- bite: 2e178f5c-9faf-47a7-964b-44d874ba2a73 -->

Mama's rule: no more than 30 plates on the pass at once, or food goes cold before anyone collects it. Two waiters each glance at the pass. Each counts 28 plates. Each thinks "2 more is fine" and puts down 2. Now there are 32.

Neither waiter moved the other's plates. Neither did anything wrong by their own count. The rule broke in the gap between counting and putting down, and it broke because they counted the same thing and added different things.

**Where the picture stops working.** In a kitchen, the second waiter would see the first one's plates land. Two transactions at Repeatable Read each see their own snapshot, taken before the other's plates landed, until both have committed. Only Serializable notices that their two counts can't both have been true.

## Terms used in this lesson
<!-- bite: 9859d5c2-eab1-42c7-81b1-e2411b0a51c7 -->

1. **Write skew**: This is two transactions reading overlapping data, writing different rows, and together breaking a rule each one checked.
2. **Serializable**: This is the isolation level where Postgres promises the result is the same as if the transactions had run one after another, in some order. When it can't keep that promise, it refuses one of them.
3. **Serialization failure**: This is the error Postgres gives the transaction it refuses, with code `40001`. It means "nothing was saved; run me again".
4. **Deadlock**: This is two transactions each holding a lock the other is waiting for. Neither can go on, so Postgres stops one with code `40P01`.

## Step 1: the kitchen limit
<!-- bite: c07653a3-eded-4b4a-a201-fb75964d332d -->

The rule goes into `PlaceTakingPortions` from [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]], at the top of the transaction, before taking the portions. In `internal/orders/postgres.go`:

```go
const KitchenLimit = 30

// inside the transaction, first:
var plates int
err := tx.QueryRow(ctx,
	"SELECT coalesce(sum(quantity), 0) FROM orders WHERE status = 'pending'").Scan(&plates)
if err != nil {
	return fmt.Errorf("count waiting plates: %w", err)
}
if plates+quantity > KitchenLimit {
	return ErrKitchenFull
}
// ... then the last-plate UPDATE and the INSERT, as before
```

`err` is now declared on the first line, so the last-plate `UPDATE` below it changes from `err := tx.QueryRow(...)` to `err = tx.QueryRow(...)`. Go refuses `:=` when every name on the left already exists ("no new variables").

And the error, with the others in `orders.go`:

```go
ErrKitchenFull = apperr.New(apperr.RuleBroken, "kitchen-full", "The kitchen is full right now. Try again in a few minutes.")
```

`WriteError` turns it into a 422, like every `RuleBroken`.

## Step 1: how the limit breaks
<!-- bite: 17318128-ace3-4fb0-96d7-babab9eb2d29 -->

Now the lunch rush. 28 plates are waiting. Ada orders 2 jollof and Bayo orders 2 rice, at the same moment, in two transactions:

1. Ada's transaction sums the pending plates: 28. 28 + 2 is fine.
2. Bayo's transaction sums the pending plates: 28. Ada hasn't committed, so he can't see her order. Fine.
3. Ada's takes 2 jollof and inserts her order. Commits.
4. Bayo's takes 2 rice and inserts his order. Commits.

32 plates are waiting. The two transactions touched **different** dish rows and inserted **different** order rows, so no row lock ever made one wait for the other.

Can part 1's tools fix it? Not well. `FOR UPDATE` can lock the pending orders that exist, but the danger is the orders that *don't exist yet*: Ada's new row. (And Postgres doesn't allow `FOR UPDATE` with `sum()` anyway.) Repeatable Read gives each transaction a steadier snapshot, but both snapshots still say 28.

## Seeing write skew
<!-- bite: 81833477-3aa8-465e-aa24-4835fe659dc9 -->

Ada's and Bayo's orders against the 30-plate limit, at Read Committed and at Serializable.

![28 plates waiting and a limit of 30: at Read Committed, Ada and Bayo each count 28, each add 2 to different rows, both commit, and 32 plates are waiting; at Serializable, Ada commits, Bayo's transaction is refused with 40001, his retry counts 30, and he is told the kitchen is full](../../../images/nh-write-skew.svg)

## Step 2: Serializable, and trying again
<!-- bite: 89ed1b74-2f4d-461f-b27e-fa151bdb81ea -->

At **Serializable**, Postgres watches what each transaction read and what each one wrote. If Ada's writes change what Bayo read (his sum), and the two can't be put in an order that would give the same result, it refuses one of them with `40001`. Nothing of that transaction is saved.

That refusal is not a bug. It's Postgres saying "run me again". When Bayo's transaction runs again, Ada's order has committed, the sum says 30, and he gets `kitchen-full`. Correct.

So Serializable always comes with a retry. It belongs next to the pool, in a new file `internal/db/tx.go`:

```go
package db

import (
	"context"
	"errors"
	"math/rand/v2"
	"time"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgconn"
	"github.com/jackc/pgx/v5/pgxpool"
)

// Retryable reports whether Postgres refused a transaction and it is worth running again:
// 40001 is a serialization failure, 40P01 a deadlock.
func Retryable(err error) bool {
	var pgErr *pgconn.PgError
	return errors.As(err, &pgErr) && (pgErr.Code == "40001" || pgErr.Code == "40P01")
}
```

## Step 2: the retry helper
<!-- bite: 8f7a2e0c-bc77-4dfb-b6a3-881304162b7e -->

The helper itself, in the same file:

```go
// InSerializableTx runs work in a Serializable transaction, and runs the whole of it
// again, up to 3 times in all, when Postgres refuses it.
func InSerializableTx(ctx context.Context, pool *pgxpool.Pool, work func(pgx.Tx) error) error {
	const tries = 3
	opts := pgx.TxOptions{IsoLevel: pgx.Serializable}
	for attempt := 1; ; attempt++ {
		err := pgx.BeginTxFunc(ctx, pool, opts, work)
		if err == nil || !Retryable(err) || attempt == tries {
			return err
		}
		wait := time.Duration(20<<attempt) * time.Millisecond // 40 ms, then 80 ms
		select {
		case <-time.After(wait/2 + rand.N(wait)):
		case <-ctx.Done():
			return ctx.Err()
		}
	}
}
```

Each wait is a random time between half and one and a half times `wait`, so two refused transactions don't retry at the same instant. The `select` stops waiting if the client leaves, the same `ctx` that stops queries ([[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]).

`PlaceTakingPortions` now calls `db.InSerializableTx(ctx, s.pool, func(tx pgx.Tx) error { ... })` instead of `pgx.BeginFunc(ctx, s.pool, ...)`, with the same function inside. If all three tries are refused, the store turns that into an error the client understands:

```go
if db.Retryable(err) {
	return Order{}, ErrBusy
}

ErrBusy = apperr.New(apperr.Conflict, "busy-try-again", "Lots of orders right now. Please try again.")
```

A 409 the app can retry. The service never sees a pgx error.

## Step 2: rules for the retry
<!-- bite: 2427566f-49cf-42a4-bcb1-85a54be67c21 -->

The retry is simple, but it has rules, and breaking them brings the races back.

1. **The whole transaction runs again, from `BEGIN`.** Not just the last statement. The sum must be read again, or the retry decides from the old 28. That's why the helper takes the whole function.
2. **Nothing outside the database happens inside `work`.** No email, no call to Paystack, no message to a queue. A retried transaction would do it twice. Do those after the commit ([[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs 1]] and [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]] show the safe ways).
3. **Anything `work` sets outside itself is set again on each try.** Here, the outer `order` variable. That's fine, because only the last try's value is used. Don't append to a slice from inside `work`, or a retry appends twice.
4. **Few tries, with a growing, random wait.** Like the retries in [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-1|Calling Services Safely 1]] later.
5. **Every transaction that can break the rule must be Serializable.** Postgres only checks transactions running at Serializable against each other. Part 1's `ChangeQuantity`, which can add plates, gets the kitchen check (`plates + difference > KitchenLimit`) and `db.InSerializableTx` too. The kitchen marking orders ready only *lowers* the load, so it can stay at Read Committed.

## Step 2: another way, and why not here
<!-- bite: f94ac080-31b2-464f-ad69-543f8a5537e3 -->

There's a second way to protect this rule: keep one row with the number of pending plates, and change it with the last-plate trick:

```sql
UPDATE kitchen SET pending = pending + $1 WHERE pending + $1 <= 30
```

Then the rule lives on one row, and plain row locks are enough. It's faster under heavy load, but every path that changes pending plates must remember to update that row, including marking an order ready. Serializable needs no extra bookkeeping. For Mama Put's traffic, Serializable is the simpler choice.

## Seeing the retry
<!-- bite: fdafdad4-8214-47f4-adb0-c540c21af61a -->

What `InSerializableTx` does with a refusal, from Bayo's side.

![InSerializableTx for Bayo's order: try 1 is refused with 40001, so it waits between 20 and 60 ms and runs the whole function again from BEGIN; try 2 reads the sum again, now 30, and returns ErrKitchenFull, which is not retryable, so it comes back as 422 kitchen-full; only if three tries in a row are refused does the store return ErrBusy, a 409 busy-try-again](../../../images/nh-serializable-retry.svg)

## Step 3: two transactions waiting for each other
<!-- bite: 57bcafd0-e92f-49b5-93bc-786678a76e6a -->

The kitchen tablet now restocks several dishes at once at the start of a shift: `POST /menu/restock` with `{"items": [{"dishId": "1", "add": 10}, {"dishId": "2", "add": 5}]}`, in one transaction, one `UPDATE` per dish.

Tunde's tablet sends jollof then rice. Kemi's sends rice then jollof. At the same moment:

1. Tunde's transaction updates jollof and holds its row lock.
2. Kemi's transaction updates rice and holds its row lock.
3. Tunde's now wants rice. Kemi holds it, so he waits.
4. Kemi's now wants jollof. Tunde holds it, so she waits.

Each waits for the other, forever. That's a **deadlock**. Postgres checks for one after a second of waiting (its `deadlock_timeout`), finds the circle, and stops one transaction with `40P01`. The other carries on.

`db.Retryable` would cope, since `40P01` is in it. Better is never to deadlock. A deadlock needs two transactions taking the same locks **in different orders**, so the fix is to always take them in the same order.

## Step 3: locking in id order
<!-- bite: 86d28e11-e29e-44f8-ba33-c5d3e9e220b6 -->

The input, in `internal/menu/menu.go`. `dive` tells the validator to check each item too:

```go
type RestockItem struct {
	DishID int64 `json:"dishId,string" validate:"gt=0"`
	Add    int   `json:"add" validate:"ne=0,gte=-200,lte=200"`
}

type RestockBatch struct {
	Items []RestockItem `json:"items" validate:"min=1,max=50,dive"`
}
```

The store method, in `postgres.go`:

```go
func (s *PostgresStore) RestockMany(ctx context.Context, items []RestockItem) ([]Dish, error) {
	sorted := slices.Clone(items)
	slices.SortFunc(sorted, func(a, b RestockItem) int { return cmp.Compare(a.DishID, b.DishID) })

	var dishes []Dish
	err := pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		dishes = nil
		for _, it := range sorted {
			dish, err := scanDish(tx.QueryRow(ctx, `
				UPDATE dishes SET portions_left = portions_left + $2 WHERE id = $1
				RETURNING `+dishColumns, it.DishID, it.Add))
			if err != nil {
				return err // ErrDishNotFound rolls the whole batch back
			}
			dishes = append(dishes, dish)
		}
		return nil
	})
	return dishes, err
}
```

Now both tablets lock jollof (id 1) first. Kemi's transaction waits at jollof, *before* it holds rice, so Tunde can finish. Waiting, not deadlocking. The route is `mux.Handle("POST /menu/restock", staff(httpx.HandlerFunc(h.restockMany)))`, decoding a `RestockBatch`; it doesn't clash with `POST /menu/{id}/restock`, which has one more segment.

## Seeing the deadlock
<!-- bite: 4005b4c6-2767-4a98-870b-bcf7f2110f51 -->

Two batch restocks, in opposite orders and in the same order.

![Tunde's batch locks jollof then wants rice while Kemi's locks rice then wants jollof: each waits for the other in a circle until Postgres stops one with 40P01 after a second; sorted by dish id, both lock jollof first, so Kemi waits before holding anything and Tunde finishes](../../../images/nh-deadlock.svg)

## Step 4: testing a race
<!-- bite: 09335c28-dbda-42db-9d29-21786432a4e5 -->

A race needs two connections and a pause in the middle, or it passes by luck. [[backend/frameworks/net-http/04-who-can-do-what/036-testing-2|Testing 2]] sets up the database tests properly; for now, a test that runs against your local database, `internal/orders/race_test.go`. The start opens two connections, one per customer:

```go
package orders_test

import (
	"context"
	"errors"
	"os"
	"testing"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgconn"
)

func TestSerializableRefusesWriteSkew(t *testing.T) {
	url := os.Getenv("DATABASE_URL")
	if url == "" {
		t.Skip("DATABASE_URL is not set")
	}
	ctx := context.Background()
	ada, err := pgx.Connect(ctx, url)
	if err != nil {
		t.Fatal(err)
	}
	defer ada.Close(ctx)
	bayo, err := pgx.Connect(ctx, url)
	if err != nil {
		t.Fatal(err)
	}
	defer bayo.Close(ctx)
```

## Step 4: the race, step by step
<!-- bite: 8bc5c45c-7398-4942-8920-802b6cd0afd7 -->

The rest of the same test. Both transactions read the load before either inserts, exactly the moment the race needs:

```go
	opts := pgx.TxOptions{IsoLevel: pgx.Serializable}
	txA, err := ada.BeginTx(ctx, opts)
	if err != nil {
		t.Fatal(err)
	}
	defer txA.Rollback(ctx) // does nothing once committed
	txB, err := bayo.BeginTx(ctx, opts)
	if err != nil {
		t.Fatal(err)
	}
	defer txB.Rollback(ctx)

	const sum = "SELECT coalesce(sum(quantity), 0) FROM orders WHERE status = 'pending'"
	const insert = "INSERT INTO orders (dish_id, quantity, total_naira) VALUES ($1, $2, $3)"
	var plates int
	must(t, txA.QueryRow(ctx, sum).Scan(&plates))
	must(t, txB.QueryRow(ctx, sum).Scan(&plates)) // both have now read the load
	_, err = txA.Exec(ctx, insert, 1, 2, 3000)
	must(t, err)
	must(t, txA.Commit(ctx))

	// Postgres may refuse Bayo's insert or his commit.
	_, err = txB.Exec(ctx, insert, 2, 2, 2400)
	if err == nil {
		err = txB.Commit(ctx)
	}
	var pgErr *pgconn.PgError
	if !errors.As(err, &pgErr) || pgErr.Code != "40001" {
		t.Fatalf("Bayo's order: got %v, want a 40001 serialization failure", err)
	}
}

func must(t *testing.T, err error) {
	t.Helper()
	if err != nil {
		t.Fatal(err)
	}
}
```

Change both `pgx.Serializable` to `pgx.ReadCommitted` and the test fails: both commit. That failing version is worth seeing once. (The test leaves Ada's order behind; Testing 2 gives each test a clean database.)

## The Go in this lesson
<!-- bite: d9ad84a0-d65c-4bc1-aae4-8e04a5df02e4 -->

1. **`20<<attempt`**: Shifts 20 left by `attempt` bits, which doubles it each time: 40 for attempt 1, 80 for attempt 2. `time.Duration(...) * time.Millisecond` turns the number into a duration.
2. **`rand.N(wait)`**: From `math/rand/v2`. A random value from 0 up to (not including) `wait`. It's generic, so it works on a `time.Duration` directly.
3. **`select` with `time.After` and `ctx.Done()`**: Waits for whichever happens first: the timer, or the request being cancelled.
4. **`slices.Clone` and `slices.SortFunc(..., cmp.Compare)`**: Copy the slice first, so the caller's slice isn't reordered behind its back, then sort by id. `cmp.Compare` returns −1, 0 or 1, which is what `SortFunc` wants.
5. **`validate:"min=1,max=50,dive"`**: On a slice, `min` and `max` count items; `dive` then runs each item's own rules.
6. **`package orders_test`**: A test in its own package, which can only use what `orders` exports, like any other user of it. `t.Helper()` makes a failure inside `must` point at the line that called it.

## Your project so far
<!-- bite: 87966632-aa0d-4f46-9e9e-8657f7908c47 -->

```text
mama-put/
└── internal/
    ├── db/
    │   └── tx.go                ← NEW: Retryable (40001, 40P01), InSerializableTx
    ├── menu/
    │   ├── menu.go              ← RestockItem, RestockBatch
    │   ├── postgres.go          ← RestockMany: locks dishes in id order
    │   └── handlers.go          ← POST /menu/restock (staff, a batch)
    └── orders/
        ├── orders.go            ← ErrKitchenFull, ErrBusy
        ├── postgres.go          ← the 30-plate kitchen limit, at Serializable, in place and ChangeQuantity
        └── race_test.go         ← NEW: two connections, one refused with 40001
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: e2d536f1-d87b-42b6-97e8-623d95b86e1b -->

1. **Using Serializable without a retry.** Refusals are normal at Serializable. Without a retry, they reach customers as errors.
2. **Retrying only the last statement.** The decision was made from an earlier read. Run the whole function again.
3. **Side effects inside a transaction that may be retried.** The email goes out twice. Send after commit.
4. **Making only some of the rule's transactions Serializable.** Postgres only checks Serializable transactions against each other. Every path that can break the rule needs it.
5. **Locking the same rows in different orders.** That's how deadlocks are made. Sort first.
6. **Retrying every error.** A broken query or `ErrKitchenFull` will fail the same way every time. Retry only `40001` and `40P01`.

## Check your understanding
<!-- bite: 08257584-41bb-4e4d-a4e5-860ca6e43cf1 -->

Try each one before you open the answer.

1. <!-- q: open id="d59f1929" -->
   27 plates are waiting, and the limit is 30. Chidi orders 3 plates of egusi and Funmi orders 2 plates of fried rice at the same moment, at Read Committed. How many plates end up waiting, and why didn't a row lock stop it?

   <details><summary>Answer</summary>

   32. Chidi counts 27 (27 + 3 = 30, fine) and Funmi counts 27 (27 + 2 = 29, fine) before either commits. They lock different dish rows and insert different order rows, so neither ever waits for the other, and both commit: 27 + 3 + 2 = 32.

   </details>

2. <!-- q: mcq id="c257b1a0" -->
   At Serializable, Bayo's transaction is refused with `40001`. What should `InSerializableTx` do?

   - [x] Run the whole function again from `BEGIN`, a few times at most
   - [ ] Run only the failed `INSERT` again
   - [ ] Return the order as placed
   - [ ] Switch to Read Committed and try again

   <details><summary>Answer</summary>

   Run the whole function again. Nothing was saved, and the retry must read the sum again: it will now see Ada's order, count 30, and return `ErrKitchenFull`.

   </details>

3. <!-- q: open id="9f8c36cb" -->
   Why must no email be sent inside the function passed to `db.InSerializableTx`?

   <details><summary>Answer</summary>

   Because that function can run more than once. If the first try sends an email and is then refused with `40001`, the retry sends it again, even though only one order was saved. Anything outside the database happens after the commit.

   </details>

4. <!-- q: mcq id="4f6d21f6" -->
   Tunde's batch restocks jollof (id 1) then rice (id 2). Kemi's restocks rice then jollof. What stops them deadlocking?

   - [x] Sorting each batch by dish id, so both lock jollof first
   - [ ] Running both at Serializable
   - [ ] A longer `deadlock_timeout`
   - [ ] Reading both dishes with `FOR UPDATE` first, in the order sent

   <details><summary>Answer</summary>

   A deadlock needs the same locks taken in different orders. Sorted, both take jollof first, so Kemi waits before she holds anything, and Tunde can finish. Serializable or `FOR UPDATE` in the order sent would still take the locks in opposite orders.

   </details>

5. <!-- q: exact id="080321a4" answer="80" -->
   In `InSerializableTx`, `wait` is `time.Duration(20<<attempt) * time.Millisecond`. How many milliseconds is `wait` after the second refused try (`attempt` is 2)? Answer with a number.

   <details><summary>Answer</summary>

   80. `20 << 2` is 20 × 2 × 2 = 80. The actual sleep is then a random time between 40 and 120 ms (`wait/2 + rand.N(wait)`).

   </details>

6. <!-- q: open id="62348cb9" -->
   Part 1's `ChangeQuantity` can raise an order from 2 plates to 6. Does it need to be Serializable too? Why?

   <details><summary>Answer</summary>

   Yes. It adds plates to the kitchen, so it can break the 30-plate limit with a new order placed at the same moment. Postgres only checks Serializable transactions against each other, so every path that can add plates must check the limit and run in `db.InSerializableTx`.

   </details>

## Practice
<!-- bite: fc65d6c9-fc8e-4842-a88e-d9b31b5f3ac3 -->

1. Add the kitchen limit to `PlaceTakingPortions` and `ChangeQuantity`, both through `db.InSerializableTx`, with `ErrBusy` after three refusals.
2. Add `POST /menu/restock` for a batch, sorted by id.
3. Write the race test, run it with `make test`, then change both `pgx.Serializable` to `pgx.ReadCommitted` and watch it fail.
4. With 28 plates waiting, send 10 orders of 2 plates at once with `curl ... &` and `wait`.

**Done when** the race test passes at Serializable and fails at Read Committed; the 10 parallel orders leave exactly 30 plates waiting, with one `201` and the rest `kitchen-full` or `busy-try-again`; and two opposite batch restocks run together ten times without a `40P01` in the logs.

## Before moving on
<!-- bite: b984e571-3a2e-46bd-bc3a-67c141e258f3 -->

Mama Put now keeps rules that span many rows: the kitchen never has more than 30 plates waiting, even at the lunch rush, and batch restocks never deadlock.

Meanwhile the orders keep coming. Soon there are thousands, and the kitchen screen still asks for `GET /orders`, all of them at once.

**Next:** [[backend/frameworks/net-http/03-designing-the-api-properly/017-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1: Designing the Query and Checking It]]. Filters, search, sort, field selection and page numbers, built safely on top of SQL.

## Related
<!-- bite: b2ff832f-3ec5-4b7d-91f5-fd6f896097e0 -->

- [[backend/05-database-internals/10-isolation-levels-2/index|Isolation Levels 2]]: write skew and the retry, stepped through on two connections
- [[databases/index|Databases]]: how Postgres's Serializable works inside
- [[backend/frameworks/express/02-the-core-backend/016-transactions-and-isolation-2|The same lesson in Express]]
- [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Previous: Transactions and Isolation 1]]

## About this lesson
<!-- bite: 36f7ef28-c8d1-4e69-8947-16a660f23378 -->

- **Not run yet:** written on 2026-12-11 without running the code (see the subject's live-run list).
- **Level:** Intermediate → Advanced. Lesson 16, part 2 of 2 on transactions and isolation, in [[backend/frameworks/net-http/index|net/http]]. Covers write skew on a rule across many rows (the 30-plate kitchen limit), Serializable with a whole-transaction retry in `db.InSerializableTx` and its rules, the single-counter-row alternative, deadlocks and locking in a fixed order, and testing a race with two pgx connections. Written for Go 1.24 or later, pgx v5 and PostgreSQL 17.
- **History:** planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order; written on 2026-12-11 from the [[backend/frameworks/express/02-the-core-backend/016-transactions-and-isolation-2|Express version]].
