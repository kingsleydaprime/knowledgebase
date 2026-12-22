---
id: 6a5342e9-0395-4c9e-9a80-3cfc80dc614c
---

# Payments and Webhooks 4: Refunds and a Ledger That Balances

**A ledger is a list of every movement of money, written once and never changed.**

## Before you start
<!-- bite: 962a79ff-d404-44bb-8025-348fd1081673 -->

You should have:

1. `Settle`, `MarkSucceeded` and Paystack's webhook from [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2]], and the jobs from [[backend/frameworks/net-http/05-what-real-products-need/041-background-jobs-2|Background Jobs and Queues 2]].
2. `SELECT ... FOR UPDATE` from [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] — two staff refunding at once is that lesson's race again.
3. The policy table from [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-1|Authorization 1]], which grows one row today.

After this lesson you will be able to:

1. Record every movement of money as entries that add up to zero, in a ledger nobody edits.
2. Record Paystack's fee on each payment, so the books show what Mama really kept.
3. Refund all or part of a payment, without ever refunding more than was paid, and without sending a refund twice.

## What a ledger is
<!-- bite: a38ce5bb-905b-448b-844d-af1091e1a6b5 -->

Ada paid twice for one order. The cold suya needs ₦500 back. And Mama's accountant wants to know how much money Mama Put really kept last week, after Paystack's fees and every refund. Where in our database is that written down? **Each movement is two or more entries, one per account it touches, and the entries of a movement always add up to zero: money leaving an account is negative, money arriving is positive. An account's balance isn't stored anywhere; it's the sum of its entries.** That rule is called **double-entry**, and it's how accountants have kept books for 500 years, because a mistake that loses or invents money shows up as a sum that isn't zero.

This is part 4 of the payments lessons. Parts 1 to 3 took money and told our partner. This part records where the money goes and sends some of it back. Part 5 checks our books against Paystack's every morning.

## Where we stopped
<!-- bite: e9b0269f-4c01-4b1c-ba17-7ff165a13a0e -->

Payments and Webhooks 2 left two loose ends, both written as log lines:

1. **Paid twice.** When Ada pays in two tabs, `MarkSucceeded` logs "order paid twice, refund needed", and a person is meant to refund it from Paystack's dashboard.
2. **No fees.** Paystack keeps a fee from every payment. Our `payments` table records ₦3,000 paid, but only about ₦2,855 reaches Mama.

And now staff need to give money back: the wrong dish, food that came cold, a customer who waited an hour. Our `payments` table can say "paid". It can't say "paid ₦3,000, Paystack kept ₦145, then ₦500 went back".

## Think of it like this
<!-- bite: 30b038ea-2962-4423-b9ce-e7012330bdb5 -->

Mama keeps her money in three tins: one for the day's sales, one for what she owes the market association, one for change. When a customer pays ₦3,000, she doesn't just write "₦3,000". She writes where every naira went: ₦2,855 into sales, ₦145 to the association. If she gives ₦500 back for cold suya, she writes that too: ₦500 out of sales, back to the customer.

At the end of the day she adds every line. Money that went in has to equal money that came from somewhere. If her lines don't add up, she knows a line is wrong before she even counts the tins.

**Where the picture stops working.** Mama can cross out a wrong line. We never do: a mistake gets a new line that undoes it, so the history of what happened, mistakes included, is never lost.

## Terms used in this lesson
<!-- bite: 373d213f-ecdb-4711-aaef-eaeb56147ace -->

1. **Account**: This is one place money can be, such as `customers` (money customers have paid us), `mama_put` (money that is Mama's, held at Paystack until it's paid out to her bank), or `paystack_fees`.
2. **Movement**: This is one event that moves money, such as a capture or a refund. It's made of entries that add up to zero.
3. **Entry**: This is one line of a movement: an account and an amount in kobo, negative for money leaving, positive for money arriving.
4. **Capture**: This is the moment a payment's money really arrives. For Paystack, that's a successful charge.
5. **Refund**: This is money sent back to the customer's card or bank, for all or part of a payment.
6. **Append-only**: This means rows are only ever added, never changed or deleted.

## Step 1: the tables
<!-- bite: 83c571b7-4446-4288-b62f-27693262e5c6 -->

`migrations/013a_ledger_and_refunds.sql` (the `a` keeps it sitting between 013, the jobs bookkeeping, and 014):

```sql
CREATE TABLE ledger_movements (
  id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  reference  text NOT NULL UNIQUE,        -- 'capture:mp-42-...', 'refund:7': posting twice is impossible
  kind       text NOT NULL CHECK (kind IN ('capture', 'refund', 'correction')),
  order_id   bigint REFERENCES orders (id),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE ledger_entries (
  movement_id bigint NOT NULL REFERENCES ledger_movements (id),
  account     text   NOT NULL CHECK (account IN ('customers', 'mama_put', 'paystack_fees')),
  amount_kobo bigint NOT NULL CHECK (amount_kobo <> 0),
  PRIMARY KEY (movement_id, account)
);

ALTER TABLE payments ADD COLUMN fees_kobo integer;
```

The same migration adds refunds:

```sql
CREATE TABLE refunds (
  id                 bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  payment_id         bigint  NOT NULL REFERENCES payments (id),
  amount_kobo        integer NOT NULL CHECK (amount_kobo > 0),
  reason             text    NOT NULL CHECK (reason IN ('paid-twice', 'staff')),
  status             text    NOT NULL DEFAULT 'requested'
                     CHECK (status IN ('requested', 'sending', 'pending', 'processed', 'failed')),
  provider_refund_id text UNIQUE,
  requested_by       bigint REFERENCES users (id),
  last_error         text,
  created_at         timestamptz NOT NULL DEFAULT now()
);

-- One automatic refund per double payment, however often it's noticed.
CREATE UNIQUE INDEX refunds_paid_twice_idx ON refunds (payment_id) WHERE reason = 'paid-twice';
```

Notice what isn't there: no `balance` column anywhere. A stored balance can drift from the entries (a bug updates one and not the other), and then which do you believe? A balance worked out from the entries can't disagree with them.

The ledger is append-only. When [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]] gives the app its own database user, revoke `UPDATE` and `DELETE` on both ledger tables from it, so even a bug can't rewrite history.

## Step 2: posting a movement
<!-- bite: f046ac18-32d0-4d7b-be17-9bb6dcdda583 -->

Every movement goes through one function, which refuses anything that doesn't add up. `internal/ledger/ledger.go`, a new small package:

```go
// Package ledger is Mama Put's money book: movements of entries that
// always add up to zero, posted once and never edited.
package ledger

import (
	"context"
	"errors"
	"fmt"

	"github.com/jackc/pgx/v5"
)

type Account string

const (
	Customers    Account = "customers"
	MamaPut      Account = "mama_put"
	PaystackFees Account = "paystack_fees"
)

type Entry struct {
	Account Account
	Amount  int64 // kobo; negative leaves the account, positive arrives
}

var ErrUnbalanced = errors.New("unbalanced movement")

// Post writes one movement inside the caller's transaction. It refuses
// entries that don't add up to zero, and posting the same reference
// twice is a no-op (posted=false), never an error.
func Post(ctx context.Context, tx pgx.Tx, reference, kind string, orderID *int64, entries []Entry) (bool, error) {
	var total int64
	for _, e := range entries {
		total += e.Amount
	}
	if total != 0 {
		return false, fmt.Errorf("%w: %s adds up to %d", ErrUnbalanced, reference, total)
	}

	var id int64
	err := tx.QueryRow(ctx, `
		INSERT INTO ledger_movements (reference, kind, order_id) VALUES ($1, $2, $3)
		ON CONFLICT (reference) DO NOTHING RETURNING id`, reference, kind, orderID).Scan(&id)
	if errors.Is(err, pgx.ErrNoRows) {
		return false, nil // already posted
	}
	if err != nil {
		return false, err
	}
	for _, e := range entries {
		if _, err := tx.Exec(ctx,
			"INSERT INTO ledger_entries (movement_id, account, amount_kobo) VALUES ($1, $2, $3)",
			id, string(e.Account), e.Amount); err != nil {
			return false, err
		}
	}
	return true, nil
}
```

(`Post` takes the **transaction**, not the pool. It must run inside the caller's transaction, so the money is recorded together with the change that moved it, or not at all. And the unique `reference` makes posting the same movement twice do nothing, the same idea as an idempotency key.)

## Step 3: posting the capture
<!-- bite: b2a48eb1-7946-40bb-8644-76c19291ae3d -->

Paystack tells us its fee in the webhook and in the verify answer, as `data.fees`, in kobo. `Seen` gains a field, the webhook's charge gains one, and `Verify` decodes it:

```go
type Seen struct {
	Succeeded bool
	Amount    money.Kobo
	Currency  string
	Fees      money.Kobo // what Paystack kept, from data.fees
}
```

Use the fee Paystack reports, not one you work out yourself: their prices change, and the reported fee is the one they really took.

Now `MarkSucceeded` records the money in the same transaction that marks the payment. It takes the fee, and its answer grows a refund ID:

```go
// MarkResult is what settling changed: the outcome, and the automatic
// refund's ID when the order was already paid by another payment.
type MarkResult struct {
	Outcome  Outcome
	RefundID int64 // 0 when there is no paid-twice refund
}

func (s *PostgresStore) MarkSucceeded(ctx context.Context, reference string, fees money.Kobo) (MarkResult, error) {
	result := MarkResult{Outcome: AlreadySettled}
	err := pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		var p Payment
		err := tx.QueryRow(ctx, `
			UPDATE payments SET status = 'succeeded', settled_at = now(), fees_kobo = $2
			 WHERE reference = $1 AND status = 'started'
			RETURNING id, order_id, amount_kobo`, reference, int64(fees)).
			Scan(&p.ID, &p.OrderID, &p.Amount)
		if errors.Is(err, pgx.ErrNoRows) {
			return nil // someone settled it first; nothing to do
		}
		if err != nil {
			return err
		}

		if _, err := ledger.Post(ctx, tx, "capture:"+reference, "capture", &p.OrderID, []ledger.Entry{
			{ledger.Customers, -int64(p.Amount)},
			{ledger.MamaPut, int64(p.Amount - fees)},
			{ledger.PaystackFees, int64(fees)},
		}); err != nil {
			return err
		}

		tag, err := tx.Exec(ctx, "UPDATE orders SET paid_at = now() WHERE id = $1 AND paid_at IS NULL", p.OrderID)
		if err != nil {
			return err
		}
		result.Outcome = Paid
		if tag.RowsAffected() == 0 {
			result.Outcome = OrderWasAlreadyPaid
			// Ada's money really did arrive twice. Decide the refund here,
			// in this transaction, so nothing depends on a log line.
			err := tx.QueryRow(ctx, `
				INSERT INTO refunds (payment_id, amount_kobo, reason) VALUES ($1, $2, 'paid-twice')
				ON CONFLICT DO NOTHING RETURNING id`, p.ID, int64(p.Amount)).Scan(&result.RefundID)
			if err != nil && !errors.Is(err, pgx.ErrNoRows) {
				return err // no rows: the paid-twice refund already exists
			}
		}
		return nil
	})
	return result, err
}
```

Two things changed from Payments and Webhooks 2, and both matter:

1. **The second payment is captured too.** Ada's money really did arrive twice, so both captures go in the ledger. Pretending the second didn't happen would make our books disagree with Paystack's.
2. **The refund is decided in the same transaction.** The old log line becomes a `refunds` row. If the app crashes a moment later, the row is still there, and nothing depends on someone reading a log.

`Settle` reads the richer answer and queues the refund job — logging, not returning, a queueing failure, exactly as receipts did in [[backend/frameworks/net-http/05-what-real-products-need/041-background-jobs-2|Background Jobs and Queues 2]] (the sweeper catches a lost queueing in Step 5):

```go
result, err := s.store.MarkSucceeded(ctx, reference, seen.Fees)
if err != nil {
	return "", err
}
if result.Outcome == OrderWasAlreadyPaid && result.RefundID > 0 {
	if err := s.refundJobs.RequestRefund(ctx, result.RefundID); err != nil {
		s.log.Error("could not queue paid-twice refund", "refund", result.RefundID, "error", err)
	}
}
return result.Outcome, nil
```

Anything that checks `Settle`'s answer for `Paid` keeps working, because `Settle` still returns the same outcome words. (The `RefundJobs` interface is one method, `RequestRefund(ctx, refundID int64) error`, declared in `payments` and satisfied by the jobs door in Step 5 — nothing in `payments` imports asynq.)

## Seeing the ledger
<!-- bite: b15f6390-69a3-42ca-9906-d2be87413367 -->

Order 42 for ₦3,000, paid, then refunded in full. Paystack's fee was ₦145 (1.5% plus ₦100, its local-card price when this was written).

![Order 42, N3,000, paid then refunded, in the ledger: the capture moves -300,000 kobo from customers, +285,500 to mama_put and +14,500 to paystack_fees; the refund moves +300,000 back to customers and -300,000 from mama_put; each movement adds up to zero, and mama_put ends at -14,500: the refund cost N145](../../../images/nh-ledger.svg)

Look at where `mama_put` ends: −14,500 kobo. Paystack keeps its fee when you refund, so a refunded order costs Mama ₦145. The ledger shows that without anyone having to remember it. (Check this against your own Paystack statement: fee rules differ by country and payment method.)

## Step 4: asking for a refund
<!-- bite: 7c5b909a-5ca9-4bb7-af87-cd613fe703b5 -->

Staff refund with a new route, `POST /v2/payments/{reference}/refunds`, body `{"amount": 50000}`, behind a new policy action, `payments:refund`, for staff. The rule that matters: **never refund more than was paid**, counting every earlier refund that hasn't failed.

Two staff refunding the same payment at the same moment is the lost-update race from [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] again. So the store locks the payment row first. `internal/payments/refunds.go`:

```go
// RequestOutcome is what asking for a refund decided.
type RequestOutcome struct {
	Kind     string // "requested", "not-found", "not-paid", "too-much"
	RefundID int64
	Left     money.Kobo // valid when Kind is "too-much"
}

func (r *Refunds) Request(ctx context.Context, reference string, amount money.Kobo, staffID int64) (RequestOutcome, error) {
	var out RequestOutcome
	err := pgx.BeginFunc(ctx, r.pool, func(tx pgx.Tx) error {
		var p Payment
		err := tx.QueryRow(ctx,
			"SELECT id, amount_kobo, status FROM payments WHERE reference = $1 FOR UPDATE", reference).
			Scan(&p.ID, &p.Amount, &p.Status)
		if errors.Is(err, pgx.ErrNoRows) {
			out.Kind = "not-found"
			return nil
		}
		if err != nil {
			return err
		}
		if p.Status != StatusSucceeded {
			out.Kind = "not-paid"
			return nil
		}

		var taken int64
		if err := tx.QueryRow(ctx,
			"SELECT coalesce(sum(amount_kobo), 0) FROM refunds WHERE payment_id = $1 AND status <> 'failed'",
			p.ID).Scan(&taken); err != nil {
			return err
		}
		if money.Kobo(taken)+amount > p.Amount {
			out.Kind = "too-much"
			out.Left = p.Amount - money.Kobo(taken)
			return nil
		}

		out.Kind = "requested"
		return tx.QueryRow(ctx, `
			INSERT INTO refunds (payment_id, amount_kobo, reason, requested_by) VALUES ($1, $2, 'staff', $3)
			RETURNING id`, p.ID, int64(amount), staffID).Scan(&out.RefundID)
	})
	return out, err
}
```

The service turns the kinds into answers: `not-found` is the familiar 404 `payment-not-found`, `not-paid` is `409 payment-not-succeeded`, and `too-much` is `422 refund-too-large` — "that much has already been refunded; at most this much is left". On `requested` it calls `refundJobs.RequestRefund` and answers `202 Accepted`: the refund is on its way, not done. The route also gets [[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency 1]]'s `idempotent` wrapper, so a double tap on "Refund" makes one refund:

```go
mux.Handle("POST /v2/payments/{reference}/refunds",
	idempotent(auth.RequirePermission(auth.PaymentsRefund)(httpx.HandlerFunc(h.refund))))
```

The policy gains its row beside the others, and `AllActions` with it, so the completeness test still proves every action has a rule:

```go
PaymentsRefund Action = "payments:refund"
// in rules: PaymentsRefund: func(a Identity, _ Resource) bool { return isStaff(a) }
```

## Step 5: sending a refund to Paystack
<!-- bite: a3fa56f1-8eb2-493c-9451-d4ad11d7ebf6 -->

`Provider` gains a method, and `paystack.go` gets its body:

```go
// Provider, plus:
Refund(ctx context.Context, reference string, amount money.Kobo) (providerRefundID string, err error)

// in paystack.go:
func (p *Paystack) Refund(ctx context.Context, reference string, amount money.Kobo) (string, error) {
	var out struct {
		Status bool `json:"status"`
		Data   struct {
			ID int64 `json:"id"`
		} `json:"data"`
	}
	err := p.call(ctx, "POST", "/refund", map[string]any{
		"transaction": reference, "amount": int64(amount),
	}, &out)
	if err != nil {
		return "", err
	}
	return strconv.FormatInt(out.Data.ID, 10), nil
}
```

`call` from Payments and Webhooks 1 wraps every non-2xx as `payment-provider-error`. For refunds we need to tell "Paystack said no" (a 4xx, such as a payment already fully refunded) from "the by-now upstream error". So `call` now wraps a second sentinel for 4xx — Go 1.20's multi-`%w` lets one error carry both, so `errors.As` still finds the calm apperr for customers while `errors.Is` finds the refusal for the job:

```go
var ErrRefused = errors.New("payment provider refused the request")

if res.StatusCode >= 400 && res.StatusCode < 500 {
	return fmt.Errorf("%w: %w: status %d", errUpstream("payment-provider-refused"), ErrRefused, res.StatusCode)
}
```

The job, through the one door in `internal/jobs` — a new type, payload and method, `TaskID` `refund-<id>` so the sweeper below is harmless:

```go
TypeRequestRefund = "refund:request"

type RefundPayload struct {
	RefundID int64 `json:"refundId"`
}

func (c *Client) RequestRefund(ctx context.Context, refundID int64) error {
	return c.add(ctx, TypeRequestRefund, RefundPayload{RefundID: refundID},
		asynq.Queue("webhooks"), asynq.TaskID(fmt.Sprintf("refund-%d", refundID)), asynq.MaxRetry(3))
}
```

and the work itself, a plain function in `internal/payments` that the worker's thin handler calls:

```go
// ProcessRefundRequest sends one requested refund to Paystack.
// It marks the refund sending BEFORE the call — see "which way to be wrong".
func ProcessRefundRequest(ctx context.Context, refunds *Refunds, provider Provider, refundID int64) (string, error) {
	refund, err := refunds.StartSending(ctx, refundID) // requested -> sending, or ErrNotRequested
	if errors.Is(err, ErrNotRequested) {
		return "skipped", nil
	}
	if err != nil {
		return "", err
	}

	providerRefundID, err := provider.Refund(ctx, refund.Payment.Reference, refund.Amount)
	if err == nil {
		return "pending", refunds.MarkPending(ctx, refundID, providerRefundID)
	}
	if errors.Is(err, ErrRefused) {
		// Paystack said no, clearly. Record why, and stop.
		return "refused", refunds.MarkFailed(ctx, refundID, err.Error())
	}
	// No answer: Paystack may or may not have the refund. Don't guess, and
	// don't retry — a retry might send it twice. SkipRetry parks the job;
	// the refund stays in "sending" for a person (and Part 5's report).
	return "", fmt.Errorf("refund %d unknown outcome: check Paystack before doing anything: %w",
		refundID, asynq.SkipRetry)
}
```

`StartSending` is a conditional `UPDATE ... SET status = 'sending' WHERE id = $1 AND status = 'requested' RETURNING ...`, so only one run ever gets past it.

## Step 5: which way to be wrong
<!-- bite: 4e95351c-ec68-4aee-b865-969d2d29b389 -->

Background Jobs and Queues 2 asked of every job: *what if it runs twice?* For receipts, we chose "send, then mark", because two receipts are better than none. For refunds, the answer flips.

1. **Mark, then send** (what we do): a crash or a timeout in between leaves the refund in `sending`. Ada gets her money a little late, after a person checks Paystack's dashboard and either marks it `pending` or puts it back to `requested`.
2. **Send, then mark**: a crash in between means a retry sends it again. For a partial refund Paystack would happily accept the second one. Mama pays twice.

Late money is a phone call. Money sent twice may never come back. So a refund is marked *before* it's sent, and a run with no answer isn't retried. Part 5's reconciliation lists every refund stuck in `sending`, so none is forgotten.

Add `requested` refunds older than 10 minutes to Background Jobs and Queues 3's sweeper, for the crash between the transaction and `RequestRefund`. The job id `refund-<id>` keeps the sweeper harmless.

## Step 6: Paystack's answer
<!-- bite: 112861cd-2a75-4fa9-ba80-b9f177da1b19 -->

A refund takes time: Paystack accepts it as `pending`, and later sends a webhook, `refund.processed` (or `refund.failed`). In the Paystack webhook handler, beside `charge.success`:

```go
case "refund.processed":
	outcome, err := h.refunds.MarkProcessed(r.Context(), providerRefundID)
	if err != nil {
		return err
	}
	if outcome == UnknownRefund {
		// Our job hasn't saved the provider ID yet: 503 says "try again later".
		w.WriteHeader(http.StatusServiceUnavailable)
		return nil
	}
case "refund.failed":
	if err := h.refunds.MarkFailedByProviderID(r.Context(), providerRefundID, "Paystack could not complete the refund"); err != nil {
		return err
	}
```

`MarkProcessed` changes the refund and posts the money in one transaction:

```go
// RefundOutcome is what MarkProcessed decided.
type RefundOutcome string

const (
	Processed        RefundOutcome = "processed"
	AlreadyProcessed RefundOutcome = "already-processed"
	UnknownRefund    RefundOutcome = "unknown"
)

func (r *Refunds) MarkProcessed(ctx context.Context, providerRefundID string) (RefundOutcome, error) {
	outcome := UnknownRefund
	err := pgx.BeginFunc(ctx, r.pool, func(tx pgx.Tx) error {
		var refundID, amount int64
		var orderID *int64
		err := tx.QueryRow(ctx, `
			UPDATE refunds r SET status = 'processed'
			  FROM payments p
			 WHERE r.provider_refund_id = $1 AND r.status IN ('sending', 'pending') AND p.id = r.payment_id
			RETURNING r.id, r.amount_kobo, p.order_id`, providerRefundID).
			Scan(&refundID, &amount, &orderID)
		if errors.Is(err, pgx.ErrNoRows) {
			// Known already (a repeat webhook), or not ours yet?
			var known bool
			if err := tx.QueryRow(ctx,
				"SELECT EXISTS (SELECT 1 FROM refunds WHERE provider_refund_id = $1)", providerRefundID).Scan(&known); err != nil {
				return err
			}
			if known {
				outcome = AlreadyProcessed
			}
			return nil
		}
		if err != nil {
			return err
		}
		outcome = Processed
		_, err = ledger.Post(ctx, tx, fmt.Sprintf("refund:%d", refundID), "refund", orderID, []ledger.Entry{
			{ledger.Customers, amount},
			{ledger.MamaPut, -amount},
		})
		return err
	})
	return outcome, err
}
```

The money is posted when the refund is **processed**, not when it's asked for. Until Paystack says it's done, the money hasn't moved.

The 503 handles a real race: Paystack can finish a refund and send the webhook before our job has stored `provider_refund_id`. Answering 503 tells Paystack to try again later, the same way Payments and Webhooks 2's webhook asks for a retry when something on our side isn't ready.

## Seeing a refund's life
<!-- bite: 5e79075e-c477-4ee0-a51f-545da0227b21 -->

Every state a refund can be in, and what moves it on.

![A refund's life: requested in the same transaction as the decision; a job moves it to sending BEFORE calling Paystack; Paystack accepts (pending) or refuses (failed); a timeout leaves it in sending for a person, listed by Part 5's reconciliation; refund.processed marks it processed and posts the ledger movement customers +, mama_put −](../../../images/nh-refund-states.svg)

## Step 7: reading the books
<!-- bite: db5a7e12-e26d-419c-b0a2-2d67795528af -->

Now the accountant's questions are queries. Balances, worked out from the entries:

```sql
SELECT account, sum(amount_kobo) AS balance_kobo FROM ledger_entries GROUP BY account;
```

What Mama kept on one Lagos day, after fees and refunds:

```sql
SELECT coalesce(sum(e.amount_kobo), 0) AS kept_kobo
  FROM ledger_entries e JOIN ledger_movements m ON m.id = e.movement_id
 WHERE e.account = 'mama_put'
   AND m.created_at >= $1::date::timestamp AT TIME ZONE 'Africa/Lagos'
   AND m.created_at <  ($1::date + 1)::timestamp AT TIME ZONE 'Africa/Lagos';
```

And the check that should always find nothing, because every movement adds up to zero:

```sql
SELECT movement_id, sum(amount_kobo) FROM ledger_entries GROUP BY movement_id HAVING sum(amount_kobo) <> 0;
```

If that ever returns a row, money was created or lost by a bug. Stop and look. Part 5 runs it every morning.

## The Go in this lesson
<!-- bite: 152b0570-1249-42d9-8b77-44a1e7fafe55 -->

1. **`fmt.Errorf("%w: %w: ...", a, b)`**: One error wrapping two sentinels (Go 1.20+). `errors.As` still finds the apperr for the customer; `errors.Is` finds `ErrRefused` for the job. Two readers, one error.
2. **`ON CONFLICT (reference) DO NOTHING RETURNING id`**: Post-or-skip in one statement. No rows back means the movement was already posted — the ledger's version of an idempotency key.
3. **`UPDATE ... FROM`**: Update one table using another's rows — `refunds` marked processed by matching its payment, returning everything the ledger post needs in one round trip.
4. **`EXISTS (SELECT 1 ...)`** in a scan: "Known already, or not ours yet?" as a boolean, for the 503 race.
5. **A result struct with a `Kind` string** (`RequestOutcome`, `MarkResult`): Go functions return several shapes; a small struct with a kind field is the honest way to say which one came back, and the caller switches on it.

## Your project so far
<!-- bite: 9fc12000-671a-401e-af4f-b85f77bfc371 -->

```text
mama-put/
├── migrations/
│   └── 013a_ledger_and_refunds.sql ← NEW: ledger_movements, ledger_entries, refunds, payments.fees_kobo
└── internal/
    ├── ledger/
    │   └── ledger.go              ← NEW: Post(): refuses unbalanced movements, posts each reference once
    ├── payments/
    │   ├── paystack.go            ← fees in Verify; Refund(); 4xx wraps ErrRefused too
    │   ├── service.go             ← Settle passes the fee, queues the paid-twice refund
    │   ├── postgres.go            ← MarkSucceeded posts the capture; paid twice inserts a refund
    │   ├── refunds.go             ← NEW: Request (FOR UPDATE), StartSending, MarkPending, MarkProcessed, MarkFailed
    │   ├── refunds_job.go         ← NEW: ProcessRefundRequest — mark sending, then call; no answer = no retry
    │   ├── handlers.go            ← POST /v2/payments/{reference}/refunds (staff, idempotent, 202)
    │   └── webhooks.go            ← refund.processed, refund.failed
    ├── jobs/
    │   ├── jobs.go                ← RequestRefund(refundID), TaskID refund-<id>
    │   └── handlers.go            ← refund:request wired to ProcessRefundRequest
    ├── maintenance/
    │   └── maintenance.go         ← the sweeper also finds requested refunds
    └── auth/
        └── policy.go              ← NEW action: payments:refund
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 2caa6423-b1d4-4c5c-9bad-b38e817fb967 -->

1. **Storing balances.** They drift from the entries. Work them out with `sum`.
2. **Editing or deleting ledger rows to fix a mistake.** Post a correcting movement instead, so the history stays true.
3. **Working out the fee yourself.** Prices change. Record the fee the provider reports.
4. **Retrying a refund that got no answer.** It may already be on its way. Mark it before sending, and let a person check.
5. **Posting a refund when it's asked for.** The money hasn't moved yet. Post when the provider says it's processed.

## Check your understanding
<!-- bite: 2ae779b9-28c5-4615-b6ff-19939f5a8b71 -->

Try each one before you open the answer.

1. <!-- q: open id="b7cfef55-8adc-44cd-94ce-96b5a1f86a1d" -->
   Order 42: ₦3,000 paid, Paystack's fee ₦145, then the whole payment refunded. Write the capture and refund entries, and say where each account ends.

   <details><summary>Answer</summary>

   Capture (`capture:mp-42-...`): customers −300,000, mama_put +285,500, paystack_fees +14,500 — sum 0. Refund (`refund:7`, posted when Paystack processes it): customers +300,000, mama_put −300,000 — sum 0. Ends: customers 0, paystack_fees +14,500, mama_put −14,500. A fully refunded order costs Mama the ₦145 fee, because Paystack keeps its fee on refunds.

   </details>

2. <!-- q: open id="bd53bd9e-574c-4576-9f9b-fa53e9e033e2" -->
   Why does the capture post inside `MarkSucceeded`'s transaction, rather than in `Settle` afterwards?

   <details><summary>Answer</summary>

   So the money is recorded together with the payment becoming succeeded, or not at all. Posted afterwards, a crash between the two leaves a succeeded payment with no capture — the books balance but are wrong, and Part 5's `succeededWithoutCapture` check exists precisely to catch that shape. Inside the transaction there is no between.

   </details>

3. <!-- q: open id="ad4797bf-b348-48b5-9c7a-6a5d266f4c45" -->
   A payment of 300,000 kobo already has refunds of 100,000 (`pending`). Two staff refund at the same moment: one asks 250,000, the other 150,000. What does each get, and what stops both succeeding?

   <details><summary>Answer</summary>

   The first to lock the payment row sums the existing refunds (100,000) and refuses 250,000: 100,000 + 250,000 > 300,000, so `too-much` with 200,000 left. The second then locks, sees the same 100,000 taken (the first inserted nothing), and 150,000 fits: `requested`. The `SELECT ... FOR UPDATE` serialises them — without it both could read 100,000 taken and both insert, refunding 400,000 on a 300,000 payment.

   </details>

4. <!-- q: open id="c9596544-69e5-4ca1-bdce-af89f1efde6c" -->
   The refund job marks a refund `sending`, calls Paystack, and the request times out with no answer. Why doesn't the job retry — and what happens to Ada's ₦500?

   <details><summary>Answer</summary>

   Because Paystack may have accepted it: a retry could send a second, real refund that never comes back. So the job parks (`SkipRetry`) and the refund stays in `sending`. Ada's money is late, not lost twice over: a person checks Paystack's dashboard, and either marks it `pending` or puts it back to `requested` for another try. Part 5's reconciliation lists every refund stuck in `sending` older than an hour, so none is forgotten.

   </details>

5. <!-- q: mcq id="5ee80690-9a09-4db3-aa03-8f180a885701" -->
   When is a refund written into the ledger?

   - [ ] When staff ask for it (`requested`)
   - [ ] When the job sends it (`sending`)
   - [x] When Paystack says it's processed (`refund.processed`)
   - [ ] Every night, in a batch

   <details><summary>Answer</summary>

   At `processed`, inside `MarkProcessed`'s transaction. Until Paystack confirms, the money hasn't moved — posting earlier would claim Mama Put paid out money that might still be sitting at Paystack, and a `refund.failed` would need an undoing entry for money that never left.

   </details>

## Practice
<!-- bite: 4936cb3a-6f5e-478d-aadf-65cc9bd9747a -->

1. Write the rest of `refunds.go`: `StartSending` (guarded update returning the refund with its payment reference), `MarkPending`, `MarkFailed`, and `MarkFailedByProviderID` for the webhook. Test `Request`: not-found, not-paid, too-much with the exact left amount, and two concurrent requests whose sum fits only one.
2. Write the refund route's HTTP tests: staff 202 and the refund job queued; customer 403; double tap with one idempotency key makes one refund; a refund on a `started` payment is 409.
3. Test `ProcessRefundRequest` against a fake provider: refusal (4xx) marks `failed`; a timeout error leaves `sending` and returns a `SkipRetry` error; a second run of the same job returns `skipped`.
4. Add the book queries as store methods — balances, one Lagos day kept, unbalanced movements — and a test that posts a capture and a refund and checks `mama_put` ends at −14,500 for the ₦3,000 order.
5. Run the unbalanced check daily by hand for a week (`psql` with the query in Step 7). It should always be empty.

**Done when** a double-paid order creates its `paid-twice` refund and queues the job itself; a staff refund of ₦500 on a ₦3,000 payment is 202, moves `requested → sending → pending → processed`, posts `refund:<id>` exactly once however often the webhook repeats, and leaves the unbalanced query empty; and refunding more than was paid is refused even when two staff try at once.

## Before moving on
<!-- bite: 387e70de-469b-4acf-aa39-2bd0453b7a86 -->

Mama Put's books now balance, and can prove it: every kobo that arrived is in the ledger with Paystack's fee beside it, every kobo that went back is posted when Paystack confirms it, and no refund can exceed what was paid or go out twice on a timeout.

But a ledger that balances can still be wrong — if a payment happened that we never heard about, our books agree beautifully with themselves and with nothing else. Checking them against Paystack's own list, every morning, is next.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/044-payments-and-webhooks-5|Payments and Webhooks 5: Reconciling with Paystack Every Morning]]. One Lagos day of Paystack's payments against ours, the safe fix automated, and every other difference reported to a person.

## Related
<!-- bite: 4dab6fb4-2242-4cc8-ba09-199662518756 -->

- [[backend/frameworks/net-http/05-what-real-products-need/042-background-jobs-3|Previous: Background Jobs and Queues 3: A Scheduler You Can Trust]]
- [[backend/frameworks/net-http/05-what-real-products-need/044-payments-and-webhooks-5|Next: Payments and Webhooks 5: Reconciling with Paystack Every Morning]]
- [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] — the lock this part's refund race reuses
- [[backend/frameworks/express/05-what-real-products-need/042-payments-and-webhooks-4|The same lesson in Express]] — `post()` and the job that refuses to guess

## About this lesson
<!-- bite: f9ebb332-5a7c-48b2-bb88-3e07b63c4a66 -->

- **Not run yet:** written on 2026-12-11 from the Express version, in Go, without running the code. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 43, part 4 on payments and webhooks, in [[backend/frameworks/net-http/index|net/http]]. Covers double-entry movements that add up to zero, posting the capture with Paystack's reported fee inside `MarkSucceeded`'s transaction, the paid-twice refund decided there, staff refunds guarded by `FOR UPDATE` and a policy row, refunds marked sending before they are sent (never retried on no answer), and posting the refund movement when Paystack processes it. Written for Go 1.24 or later and pgx v5. Migration `013a` sits between 013 and 014 until the subject's migrations are renumbered with the later sections.
- **History:** planned from the Express lesson list on 2026-12-10 as a stub; written on 2026-12-11.
