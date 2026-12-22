---
id: 614937b6-708c-4e18-8ff2-d004c30401d7
---

# Payments and Webhooks 5: Reconciling with Paystack Every Morning

**Reconciliation is comparing your own record of money with someone else's record of the same money, line by line, and explaining every difference.**

## Before you start
<!-- bite: 99a7e9fb-3d81-4e2f-a469-230a120fa677 -->

You should have:

1. The ledger and refunds from [[backend/frameworks/net-http/05-what-real-products-need/043-payments-and-webhooks-4|Payments and Webhooks 4]].
2. The scheduler from [[backend/frameworks/net-http/05-what-real-products-need/042-background-jobs-3|Background Jobs and Queues 3]] — `asynq.NewScheduler`, `Unique`, and one worker running it. Reconciliation joins that timetable at 06:30 Lagos.

After this lesson you will be able to:

1. Fetch one Lagos day of successful payments from Paystack, page by page.
2. Compare them with our payments and ledger, and sort every difference into a kind with its own fix.
3. Fix what's safe to fix automatically, and tell a person about the rest, every morning.

## What reconciliation is
<!-- bite: cb01e01c-d723-4f30-ba8c-25397add8c6d -->

Our ledger balances. But a ledger can balance perfectly and still be wrong, if a payment happened that it never heard about. How do we find out what we don't know? **Your books can only be checked against themselves; reconciliation checks them against the outside world.** Banks, shops and payment companies all do it daily, because a difference found the next morning is a small problem, and one found at the end of the year is a big one.

This is part 5, the last of the payments lessons. Part 4 made our books balance. This part checks they're *true*.

## Where we stopped
<!-- bite: a156d8d4-fc60-4653-bcf1-8705dab8ee1e -->

We already have two safety nets for lost webhooks: the verify call after checkout (Payments and Webhooks 2) and the hourly check on payments still `started` ([[backend/frameworks/net-http/05-what-real-products-need/042-background-jobs-3|Background Jobs and Queues 3]]). Both start from **our** list: they only ask Paystack about payments we know we started.

Reconciliation starts from **Paystack's** list. It asks: "here is everything you say happened yesterday; does our side agree?" That catches things our own lists can't: an amount Paystack collected that differs from what we asked, a payment we marked as succeeded that Paystack never had, and fees that don't match.

## Think of it like this
<!-- bite: 6d065a8e-35af-44fd-98aa-94fa0d4278b8 -->

At the end of the month, Mama's bank sends a statement. She puts it next to her own sales book and ticks off each line that appears in both. What's left over is what she needs to look at: a deposit she forgot to write down, a payment the bank shows for a different amount, a sale she wrote down that the bank never received.

Each kind of leftover has its own fix. A forgotten deposit, she just writes down. A wrong amount, she takes to the bank.

**Where the picture stops working.** Mama's statement and book cover the same month. Paystack's day and ours don't quite line up: Paystack records times in UTC, Mama's day is in Lagos, and a payment made at 23:59 might reach us at 00:01. Step 2 deals with that.

## Terms used in this lesson
<!-- bite: 5b6a09b1-b144-45c4-bca0-55e3e69a01e8 -->

1. **Reconciliation**: This is comparing two records of the same money and explaining every difference.
2. **Matched**: This is a payment both sides agree on: same reference, same amount, both succeeded.
3. **Missed webhook**: This is a payment Paystack says succeeded that we still have as `started`.
4. **Amount mismatch**: This is a payment where Paystack collected a different amount from the one we asked for.
5. **Ours only**: This is a payment we have as succeeded that Paystack has no record of. It should never happen.
6. **Report**: This is the saved result of one day's reconciliation: what matched, what was fixed, and what a person must look at.

## Step 1: Paystack's list
<!-- bite: 7fb4b5b1-ad93-4785-b228-e62d14ad3b74 -->

Paystack lists transactions with `GET /transaction`, filtered by status and date, 100 at a time. `Provider` gets one more method. In Go there is no async generator handing back one transaction at a time (the Express subject has one, and it is lovely), so `ListSuccessful` fetches the pages itself and returns the whole window as a slice. A day at Mama Put is a few hundred payments, which fits in memory easily; a business with millions a day would page through with a callback instead.

```go
// Listed is one successful payment on Paystack's list.
type Listed struct {
	Reference string
	Amount    money.Kobo
	Currency  string
	Fees      money.Kobo
	PaidAt    time.Time // UTC, from paid_at
}

// in paystack.go, on *Paystack — its call() from Payments and Webhooks 1,
// with the same timeout and shape-checking on every page:
func (p *Paystack) ListSuccessful(ctx context.Context, fromDay, toDay string) ([]Listed, error) {
	var all []Listed
	for page := 1; ; page++ {
		q := url.Values{
			"status":  {"success"},
			"from":    {fromDay},
			"to":      {toDay},
			"perPage": {"100"},
			"page":    {strconv.Itoa(page)},
		}
		var out struct {
			Data []struct {
				Reference string    `json:"reference"`
				Amount    int64     `json:"amount"`
				Currency  string    `json:"currency"`
				Fees      int64     `json:"fees"`
				PaidAt    time.Time `json:"paid_at"`
			} `json:"data"`
			Meta struct {
				Page       int `json:"page"`
				PageCount  int `json:"pageCount"`
			} `json:"meta"`
		}
		if err := p.call(ctx, "GET", "/transaction?"+q.Encode(), nil, &out); err != nil {
			return nil, err
		}
		for _, t := range out.Data {
			all = append(all, Listed{t.Reference, money.Kobo(t.Amount), t.Currency, money.Kobo(t.Fees), t.PaidAt})
		}
		if page >= out.Meta.PageCount {
			return all, nil
		}
	}
}
```

A change in Paystack's answer fails loudly here — a decode error, a 502 for the job to retry — instead of quietly reconciling against nothing.

## Step 2: which day is a payment in?
<!-- bite: 2d8df4bc-7fac-4eaf-a7d5-e0a34fa3c4e2 -->

Paystack's `paid_at` is in UTC. Mama's day is a Lagos day, one hour ahead. A payment at 23:15 UTC on 8 December was made at 00:15 on the 9th in Lagos, so it belongs to the 9th.

We don't trust Paystack's `from` and `to` to cut the day where we would. So we fetch a day on either side and keep only what falls on our day, in Lagos time:

```go
var lagos = func() *time.Location {
	loc, err := time.LoadLocation("Africa/Lagos")
	if err != nil {
		panic(err) // no tzdata, no reconciliation: fail at startup, not at 06:30
	}
	return loc
}()

// LagosDay is the Lagos date (2006-01-02) a moment falls on.
func LagosDay(t time.Time) string {
	return t.In(lagos).Format("2006-01-02")
}

// addDays shifts a YYYY-MM-DD day by n days, the same format out.
func addDays(day string, n int) string {
	d, err := time.ParseInLocation("2006-01-02", day, lagos)
	if err != nil {
		return day // a bad day string fails loudly at the Paystack call instead
	}
	return d.AddDate(0, 0, n).Format("2006-01-02")
}
```

Go formats dates by reference layout — `2006-01-02` means "year-month-day, four digits, two, two" — so no rearranging is needed, and no locale tricks. The fetched window covers three days; the report covers one. Everything fetched, including the extra days, is still kept for lookups, which Step 3 needs.

## Seeing the day window
<!-- bite: 4c57a527-f400-45e0-9ef8-c024c4e36424 -->

Three payments, and which report each belongs to.

![Which day is a payment in? Paystack's paid_at is in UTC: 23:15 UTC on 8 December is 00:15 on 9 December in Lagos, so it belongs to the 9th; 23:30 UTC on 9 December is 00:30 on the 10th; fetch a day either side and keep the ones whose Lagos date is the day](../../../images/nh-day-window.svg)

## Step 3: comparing
<!-- bite: b615f32f-cae3-4887-bb4b-68984fa411f8 -->

`internal/payments/reconcile.go`. The comparison is a plain function, with no database and no Paystack in it, so it's easy to test:

```go
// Problem is one difference a person must look at.
type Problem struct {
	Kind      string     `json:"kind"` // amount-mismatch, fee-mismatch, theirs-unknown, ours-only, unbalanced, uncaptured, refund-stuck
	Reference string     `json:"reference,omitempty"`
	Asked     money.Kobo `json:"asked,omitempty"`
	Collected money.Kobo `json:"collected,omitempty"`
	Ours      *int64     `json:"ours,omitempty"`   // fees, when they differ
	Theirs    *int64     `json:"theirs,omitempty"`
}

// Compare sorts one Lagos day into matched, fixable and problems.
func Compare(day string, window []Listed, ours map[string]Payment) (matched []string, missed []Listed, problems []Problem, byRef map[string]Listed) {
	byRef = make(map[string]Listed, len(window))
	for _, t := range window {
		byRef[t.Reference] = t
	}
	for _, t := range window {
		if !strings.HasPrefix(t.Reference, "mp-") || LagosDay(t.PaidAt) != day {
			continue // not ours to start, or not this Lagos day
		}
		o, ok := ours[t.Reference]
		switch {
		case !ok:
			problems = append(problems, Problem{Kind: "theirs-unknown", Reference: t.Reference})
		case t.Currency != "NGN" || t.Amount != o.Amount:
			problems = append(problems, Problem{Kind: "amount-mismatch", Reference: t.Reference, Asked: o.Amount, Collected: t.Amount})
		case o.Status != StatusSucceeded:
			missed = append(missed, t)
		case o.Fees == nil || int64(*o.Fees) != int64(t.Fees):
			var oursFees *int64
			if o.Fees != nil {
				v := int64(*o.Fees)
				oursFees = &v
			}
			theirs := int64(t.Fees)
			problems = append(problems, Problem{Kind: "fee-mismatch", Reference: t.Reference, Ours: oursFees, Theirs: &theirs})
		default:
			matched = append(matched, t.Reference)
		}
	}
	return matched, missed, problems, byRef
}
```

(`Payment` gains a `Fees *money.Kobo`, scanned from `fees_kobo` — a payment settled before Part 4 has none, which is itself a fee-mismatch worth a person's eye.)

`ours` holds our payments for the day's references plus every payment we settled that day — the store's `ForReconciliation(day, refs)` query, with the Lagos day's bounds computed in Go and passed as parameters:

```sql
SELECT id, order_id, reference, amount_kobo, status, fees_kobo, created_at
  FROM payments
 WHERE reference = ANY($1)
    OR (status = 'succeeded' AND settled_at >= $2 AND settled_at < $3)
```

The `mp-` check skips anything on Mama's Paystack account that this app didn't start (a payment link Mama sent by hand, say).

## Step 3: the other direction
<!-- bite: 2986a7b5-d539-4f72-9010-36a4edc8b78b -->

That loop starts from Paystack's day. The last check goes the other way: every payment *we* settled that Lagos day must be somewhere in Paystack's window.

```go
// in the job, after Compare:
for _, o := range oursList {
	if o.Status == StatusSucceeded && LagosDay(o.SettledAt) == day {
		if _, found := byRef[o.Reference]; !found {
			problems = append(problems, Problem{Kind: "ours-only", Reference: o.Reference})
		}
	}
}
```

(`Payment` also gains `SettledAt *time.Time`, scanned from `settled_at`.)

The lookup uses the whole three-day window, not just the day. A payment Paystack timed at 23:59 on the 8th that we settled at 00:01 on the 9th is on Paystack's list for the 8th; looking only at the 9th, it would look like it was ours only.

**Ours only** is the most serious line in any report. It means we cooked and handed over food for money that never arrived: a forged webhook getting past the signature check, a bug that marks payments paid, or someone editing the database. Before raising the alarm, the job asks once more with `provider.Verify(reference)`, in case Paystack's list was simply late.

## Seeing a reconciliation
<!-- bite: 4f462c19-77d5-4dda-ac94-19f24ae357a9 -->

One day, five payments, four kinds of answer.

![Reconciling 9 December: Paystack lists mp-41 to mp-44; mp-41 and mp-42 match; mp-43 was paid but is still started here, a lost webhook, so it is settled now; mp-44 collected 200,000 kobo where we asked 250,000, so a person is told; mp-45 is paid here but Paystack has no record, the most serious line](../../../images/nh-reconcile.svg)

## Step 4: fixing what's safe to fix
<!-- bite: b0491bd7-ed6d-436a-b7cb-6aa05b1884cd -->

Each kind of difference has its own fix, and only one of them is safe for a machine:

1. **Matched**: nothing to do.
2. **Missed webhook**: settle it now. Paystack says it succeeded, the amount is what we asked, and `Settle` is safe to call any number of times. This is the third door into the same room, after the webhook and the verify call:

   ```go
   for _, t := range missed {
       seen := Seen{Succeeded: true, Amount: t.Amount, Currency: t.Currency, Fees: t.Fees}
       if _, err := svc.Settle(ctx, t.Reference, seen); err != nil {
           return err // the job retries; settled ones are skipped next time
       }
   }
   ```

3. **Amount or fee mismatch**: a person looks. Something sent the wrong amount, or Paystack's fee isn't what it reported. A machine shouldn't guess which side is right.
4. **Theirs unknown**: a payment with our `mp-` prefix that we have no row for. A person looks.
5. **Ours only**: alert at once (after the re-verify above).

Then the checks on our own books, from Part 4:

```go
unbalanced, err := store.UnbalancedMovements(ctx)     // should always be empty
uncaptured, err := store.SucceededWithoutCapture(ctx) // succeeded payments with no capture movement
stuck, err := refunds.SendingOlderThan(ctx, time.Hour) // refunds with no answer from Paystack
```

`SucceededWithoutCapture` is one `LEFT JOIN` from `payments` to `ledger_movements` on `'capture:' || reference`, keeping rows with no movement. Each of the three adds its rows to `problems` — kinds `unbalanced`, `uncaptured` and `refund-stuck`:

```go
func oursOnly(ctx context.Context, d ReconDeps, day string, ours []Payment, byRef map[string]Listed) []Problem
func bookChecks(ctx context.Context, d ReconDeps) []Problem
```

Signatures only — the bodies are the loops above plus one `Verify` re-check inside `oursOnly` before it reports, and the three queries turned into problems. Write them in the practice.

## Step 5: the report
<!-- bite: 3172da33-97fb-49d3-a2e6-94fb96ab213d -->

`migrations/013b_reconciliation_reports.sql`:

```sql
CREATE TABLE reconciliation_reports (
  day         date        PRIMARY KEY,         -- a Lagos day
  matched     integer     NOT NULL,
  fixed       integer     NOT NULL,            -- missed webhooks settled by this run
  problems    jsonb       NOT NULL,            -- [] on a good day
  finished_at timestamptz NOT NULL DEFAULT now()
);
```

The job, in `internal/payments/reconcile.go` beside `Compare` — a plain function the worker's thin handler calls:

```go
// Result is one day's reconciliation, saved as the report.
type Result struct {
	Day      string    `json:"day"`
	Matched  int       `json:"matched"`
	Fixed    int       `json:"fixed"`
	Problems []Problem `json:"problems"`
}

// ReconDeps is what the job needs — interfaces, so tests can fake Paystack.
type ReconDeps struct {
	Provider Provider
	Store    ReconStore
	Service  *Service
	Log      *slog.Logger
}

// ReconcilePayments checks one Lagos day against Paystack and saves the report.
// An empty day means yesterday, Lagos time (what the 06:30 cron asks for).
func ReconcilePayments(ctx context.Context, d ReconDeps, day string) (Result, error) {
	if day == "" {
		day = LagosDay(time.Now().AddDate(0, 0, -1))
	}
	from, to := addDays(day, -1), addDays(day, 1)
	window, err := d.Provider.ListSuccessful(ctx, from, to)
	if err != nil {
		return Result{}, err
	}
	refs := make([]string, 0, len(window))
	for _, t := range window {
		refs = append(refs, t.Reference)
	}
	oursList, ours, err := d.Store.ForReconciliation(ctx, day, refs)
	if err != nil {
		return Result{}, err
	}
	matched, missed, problems, byRef := Compare(day, window, ours)

	for _, t := range missed {
		seen := Seen{Succeeded: true, Amount: t.Amount, Currency: t.Currency, Fees: t.Fees}
		if _, err := d.Service.Settle(ctx, t.Reference, seen); err != nil {
			return Result{}, err
		}
	}
	problems = append(problems, oursOnly(ctx, d, day, oursList, byRef)...)
	problems = append(problems, bookChecks(ctx, d)...)

	res := Result{Day: day, Matched: len(matched), Fixed: len(missed), Problems: problems}
	if err := d.Store.SaveReport(ctx, res); err != nil {
		return Result{}, err
	}
	if len(problems) > 0 {
		d.Log.Error("reconciliation found problems", "day", day, "problems", len(problems))
		// mail the accounts address the listed problems, one per line
	}
	return res, nil
}
```

`SaveReport` is an `INSERT ... ON CONFLICT (day) DO UPDATE`, so running a day again replaces its report. That matters, because a person who fixes a mismatch will want to run the day again and see it clean.

## Step 5: running it every morning
<!-- bite: 5126d442-d381-4715-85d6-1e0145f389b3 -->

Reconciliation is a daily job where each day is its own report, so it joins the same timetable as Background Jobs and Queues 3 — one more entry in the worker's scheduler table, still started only where `RUN_SCHEDULER=true`, still `Unique` as the backstop, and still a job that is safe to run twice:

```go
{"30 6 * * *", jobs.TypeReconcilePayments, 23 * time.Hour}, // 06:30 every morning, Lagos
```

The task's payload is `{"day": ""}` — empty means yesterday, which is what `ReconcilePayments` computes. (A cron registration bakes its payload in when the scheduler starts, so the payload cannot say "yesterday" itself; the handler works it out each run.)

Through the jobs door, like every job:

```go
const TypeReconcilePayments = "payments:reconcile"

type ReconcilePayload struct {
	Day string `json:"day"` // "" = yesterday, Lagos
}

func (c *Client) ReconcilePayments(ctx context.Context, day string) error {
	opts := []asynq.Option{asynq.Queue("maintenance"), asynq.MaxRetry(2)}
	if day != "" {
		opts = append(opts, asynq.TaskID("reconcile-"+day)) // a re-run for a fixed day gets its own ID
	} else {
		opts = append(opts, asynq.Unique(23*time.Hour)) // the cron copy: once a day, however asked
	}
	return c.add(ctx, TypeReconcilePayments, ReconcilePayload{Day: day}, opts...)
}
```

Why 06:30 and not just after midnight? A payment made at 23:58 may have its webhook retried for a while, and Paystack's own records can take a little time to settle. A few hours' gap means the report shows real problems, not ones that would have fixed themselves by breakfast. And if the worker is down at 06:30, the day is simply run by hand or at the next start — the report for a day is still waiting to be written, and the next morning's run covers yesterday, not the missed day. Catching up several days is the planner's job in the Express subject; here, an admin re-runnable route (below) is the honest version.

Add two admin routes, behind a new staff action `reconciliations:read`: `GET /v2/admin/reconciliations/{day}` returns the saved report (404 `report-not-found` if the day was never run), and `POST` on the same path queues `ReconcilePayments(ctx, day)` for after a fix.


## The Go in this lesson
<!-- bite: 39d65938-4817-421f-881f-3906c79db61a -->

1. **`time.Time.Format("2006-01-02")`**: Go's reference-layout dates — write the layout with a real date's numbers in the right places, and `Format` substitutes yours. `t.In(loc)` converts the moment first.
2. **`url.Values{...}`** and **`q.Encode()`**: Query parameters as a map of slices, encoded for you — no string concatenation, no forgotten escaping.
3. **A pure `Compare` function**: No database, no Paystack, no clock. Maps and slices in, sorted kinds out — the easiest function in the lesson to test, and the one most worth testing.
4. **`strings.HasPrefix(t.Reference, "mp-")`**: One cheap check that keeps other people's payments on Mama's account out of our report.
5. **`INSERT ... ON CONFLICT (day) DO UPDATE`**: Re-running a day replaces its report, so a fixed day can be re-proven clean instead of argued about.

## Your project so far
<!-- bite: d5c25d0a-c827-4375-9e9c-5e83a16b50d7 -->

```text
mama-put/
├── migrations/
│   └── 013b_reconciliation_reports.sql ← NEW: reconciliation_reports
└── internal/
    ├── payments/
    │   ├── paystack.go            ← ListSuccessful: pages of 100, status=success
    │   ├── reconcile.go           ← NEW: Compare (pure), LagosDay, ReconcilePayments, oursOnly, bookChecks
    │   ├── postgres.go            ← ForReconciliation, UnbalancedMovements, SucceededWithoutCapture, SaveReport; Payment gains Fees, SettledAt
    │   ├── refunds.go             ← SendingOlderThan
    │   └── handlers.go            ← GET/POST /v2/admin/reconciliations/{day}
    ├── jobs/
    │   └── jobs.go                ← TypeReconcilePayments, ReconcilePayments(day)
    └── auth/
        └── policy.go              ← NEW action: reconciliations:read
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: a88e618f-232f-4556-8ba1-6d0cb35d2569 -->

1. **Comparing only today's window.** Boundary payments look like problems that aren't. Fetch a day either side; look up in all of it.
2. **Auto-fixing mismatches.** Settle the missed webhook (safe, amounts agree); anything else is a person. A machine guessing which side is right invents money.
3. **Running it at midnight.** Late webhooks and late Paystack records become false problems. 06:30, after the dust settles.
4. **Trusting your own books alone.** A balanced ledger can still miss a payment entirely. Reconciliation starts from *their* list.
5. **Alerting on ours-only without re-verifying.** Paystack's list can lag. One `Verify` first; then alarm.

## Check your understanding
<!-- bite: 5e9266c9-e6ad-4dcd-a79e-4ef21b39bbbe -->

Try each one before you open the answer.

1. <!-- q: open id="99e9266d-97ea-44bd-9c5e-89c39e931702" -->
   Paystack shows `paid_at` 2026-12-08T23:15:00Z for one payment. Which report does it belong to, what does `LagosDay` return for it, and why fetch a day either side?

   <details><summary>Answer</summary>

   The 9 December report: 23:15 UTC is 00:15 in Lagos on the 9th, so `LagosDay` returns `2026-12-09`. Fetching a day either side means Paystack's own `from`/`to` cutting the day in UTC can't hide a boundary payment from the lookup — the window is three days wide, ours-only checks look in all of it, and only the day filter decides which report a payment belongs to.

   </details>

2. <!-- q: open id="07eeb7f6-c170-42eb-b73a-22744d9eb56d" -->
   `mp-43` is on Paystack's list for 450,000 kobo, and here it is still `started`. What kind is it, and why is settling it automatically safe when settling an amount-mismatch would not be?

   <details><summary>Answer</summary>

   A missed webhook. The amount is exactly what we asked, the currency is NGN, and Paystack — the only other witness — says it succeeded. `Settle` re-checks all of that and is safe to call twice, so the job settles it through the same door as the webhook and the verify call. An amount mismatch means the two witnesses disagree on the money itself; no machine should pick which is right.

   </details>

3. <!-- q: open id="5d182acd-0a61-47e6-82e3-08f713edcfcb" -->
   `mp-44`: we asked 250,000, Paystack collected 200,000. What happens in the report — and what does a person check first?

   <details><summary>Answer</summary>

   An `amount-mismatch` problem with both numbers recorded; nothing is settled or changed. A person checks whether a discount or part-payment was agreed outside the app, whether the checkout was started with a different order total, and calls Paystack if neither side can explain it. It stays in the report until someone resolves it and the day is re-run.

   </details>

4. <!-- q: open id="3553f6dd-15b6-460a-8ea8-20c160a375ea" -->
   `mp-45` is `succeeded` here, settled yesterday, and Paystack's three-day window has no `mp-45` at all. Why is this the most serious line in the report, and what does the job do before reporting it?

   <details><summary>Answer</summary>

   It means we are cooking and handing over food for money that never arrived — a forged webhook past the signature check, a bug marking payments paid, or a hand-edited row. Before reporting, the job asks Paystack once more with `Verify`: if Paystack now knows the payment, the list was merely late and the line clears; if not, a person is told at once.

   </details>

5. <!-- q: mcq id="689af1cb-4265-4636-b67d-40b9a593ec1e" -->
   Mama fixes `mp-44`'s cause on Tuesday and re-runs Monday. What happens to Monday's report?

   - [ ] A second report row appears, and both must be read
   - [x] The Monday row is replaced (`ON CONFLICT (day) DO UPDATE`): matched/fixed/problems now show Monday clean
   - [ ] Nothing — reports are written once and never change
   - [ ] The job refuses: a day can only be reconciled once

   <details><summary>Answer</summary>

   Replaced. `SaveReport` upserts on the day's primary key, so the re-run's numbers are the ones the admin route serves. A report is a statement about today: "as of this run, Monday agrees" — not a fossil of the first run's alarm.

   </details>

## Practice
<!-- bite: 95ba0758-7812-4250-8d19-ddb2abd9fb36 -->

1. Write `Compare`'s tests: matched, missed webhook, amount mismatch, fee mismatch (including our fee `NULL` from before Part 4), theirs-unknown, a payment on the wrong Lagos day skipped, and a non-`mp-` reference skipped.
2. Write `UnbalancedMovements`, `SucceededWithoutCapture` and `SendingOlderThan` with tests: plant a succeeded payment with no capture (a raw `UPDATE` in the test), a refund stuck in `sending` for two hours, and check all three are found. Then remove the plants and check the queries are empty.
3. Run a reconciliation by hand for a test-mode day: pay for two orders in test mode, delete one webhook delivery by hand (or stop the server during one payment), run the job, and check the report shows one matched and one fixed.
4. Add `GET /v2/admin/reconciliations/{day}` tests: a day never run is 404 `report-not-found`; a customer gets 403; the JSON is the saved report.
5. Extend the lagos-day picture in code: a test table for `LagosDay` — 23:30Z on the 9th is the 10th in Lagos, 12:00Z on the 9th is the 9th, 23:15Z on the 8th is the 9th.

**Done when** a day with a lost webhook reconciles to one `fixed` and no problems after the re-run; a planted ours-only payment is reported (after one re-verify) and emailed; the three book checks find the planted rows and nothing else; and the 06:30 cron run writes tomorrow's report with no help.

## Before moving on
<!-- bite: e994696f-8bff-4d99-9738-2ac19eaed670 -->

Mama Put's money is now checked against the outside world every morning: Paystack's list against ours, differences sorted into kinds, the safe one fixed by machine and the rest put in front of a person with both numbers attached. The ledger balances, the refunds behave, and a payment nobody told us about has nowhere left to hide.

That closes the payments run: money in, webhooks both ways, money out only as refunds, books reconciled every morning. What real products need next is speed under load that doesn't hurt: thousands of phones asking for the same menu at lunchtime.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/045-caching-1|Caching with Redis 1: Cache-Aside, at the Right Layer]]. What to cache, for how long, and what must never be decided from a cached answer.

## Related
<!-- bite: 0ca9ec12-9a1e-4768-9de8-f10e130d5031 -->

- [[backend/frameworks/net-http/05-what-real-products-need/043-payments-and-webhooks-4|Previous: Payments and Webhooks 4: Refunds and a Ledger That Balances]]
- [[backend/frameworks/net-http/05-what-real-products-need/045-caching-1|Next: Caching with Redis 1: Cache-Aside, at the Right Layer]]
- [[backend/frameworks/net-http/05-what-real-products-need/042-background-jobs-3|Background Jobs and Queues 3]] — the scheduler this job joins
- [[backend/frameworks/express/05-what-real-products-need/043-payments-and-webhooks-5|The same lesson in Express]] — an async generator for Paystack's pages

## About this lesson
<!-- bite: 2b2ce1c2-2882-53e9-98bd-4e3b0c2d23ea -->

- **Not run yet:** written on 2026-12-11 from the Express version, in Go, without running the code. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 44, part 5 on payments and webhooks, in [[backend/frameworks/net-http/index|net/http]]. Covers fetching a Paystack day page by page, Lagos-day windows fetched a day wide on either side, a pure `Compare` sorting matched / missed-webhook / mismatches / ours-only, settling missed webhooks through the same `Settle`, the book checks from Part 4, a saved report per day that a re-run replaces, and the 06:30 scheduler job. Written for Go 1.24 or later and pgx v5. Migration `013b` sits between 013 and 014 until the subject's migrations are renumbered with the later sections.
- **History:** planned from the Express lesson list on 2026-12-10 as a stub; written on 2026-12-11.
