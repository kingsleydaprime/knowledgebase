---
id: 30e9a505-a9e9-409f-a9fd-343325268ee8
---

# Sagas 2: When No Rider Comes

**Compensating means undoing a step's effect with a new action, because the step really happened and can't be rolled back.**

## Before you start
<!-- bite: 9d2ca24b-803f-4a50-8e5a-846063920f58 -->

You should have the delivery saga from [[backend/frameworks/net-http/07-more-than-one-service/072-sagas-1|Sagas 1]]: `Decide`, `ApplyEvent`, the command runner, and Okada Riders' webhooks.

After this lesson you will be able to:

1. Handle a rejection and a missed deadline with a second attempt, and give up cleanly after it.
2. Write compensations that undo each step, are safe to repeat, and never stop trying.
3. Deal with events that arrive late, after the saga has moved on.
4. Choose the point of no return, and use states other code must respect while a saga runs.

## What compensating means
<!-- bite: 278718da-d0b9-4792-b7c4-78fb0cdc6c4a -->

It's 12:03 on a Friday and Okada Riders says it has no riders. Ada has paid ₦4,500, her two plates are counted against the kitchen's limit, and she's watching "Finding a rider…". What happens next, and how do you make sure every bit of it is undone, even if the server dies halfway through undoing it? **Cancelling a booking, putting portions back and refunding a payment are compensations: each leaves a record that the step happened and was undone.** A rollback pretends something never happened. A compensation admits it did, and puts things right.

This is part 2 of 2 on sagas. Part 1 built the saga and its happy path. This part gives `Decide` its failure branches, writes the compensations, handles late news, and decides where undoing stops being possible.

## Where we stopped
<!-- bite: 4774e42b-4d66-4d2c-a91e-ce43f554ddac -->

Part 1's `Decide` handled the happy path and passed everything else in `booking` to `failures(s, e)`, and everything in `compensating` and `cancelled` to `afterTheEnd(s, e)`. Both were left for now. Here's what they have to cover:

1. Okada Riders says **no riders** (`booking.rejected`).
2. Okada Riders **never answers**, and the 10-minute window passes.
3. Ada **cancels** while we're still looking.
4. A confirmation arrives **after** we've moved on: for an old attempt, or after we've cancelled.

And the rule from Mama: two attempts, about 20 minutes in all, then cancel and refund.

## Terms used in this lesson
<!-- bite: 6d03ba10-4fad-407a-bfdc-b7c110f2f38a -->

1. **Pivot step**: This is the step after which a saga can't be undone, only finished. For a delivery, it's the rider picking up the food.
2. **Backward recovery**: This is undoing the steps done so far with compensations. Used before the pivot.
3. **Forward recovery**: This is pushing on to finish, often with a person's help, because undoing is no longer possible. Used after the pivot.
4. **Semantic lock**: This is a state on a record, like `awaiting-rider`, that tells other code "a saga is working on this; don't change it the usual way".
5. **Stale event**: This is an event about something the saga has already moved past, such as a confirmation for an abandoned booking.

## Step 1: a second attempt
<!-- bite: de896535-b763-41d8-85ab-529b6140c0ea -->

`failures` in `decide.go`:

```go
func failures(s Saga, e Event) Decision {
	thisAttemptFailed := (e.Type == "booking-rejected" && e.Attempt == s.Attempt) ||
		(e.Type == "deadline-passed" && e.Attempt == s.Attempt)

	if thisAttemptFailed {
		var abandon []Command
		if s.BookingID != nil {
			abandon = []Command{{Kind: "cancel-booking", BookingID: *s.BookingID}}
		}
		if s.Attempt < MaxAttempts {
			return Decision{
				State:           "booking",
				Attempt:         s.Attempt + 1,
				ClearBooking:    true,
				DeadlineMinutes: WindowMinutes,
				Commands:        append(abandon, Command{Kind: "request-booking", Attempt: s.Attempt + 1}),
			}
		}
		if e.Type == "deadline-passed" {
			return compensate(s, "no-answer")
		}
		return compensate(s, "no-rider")
	}

	if e.Type == "customer-cancelled" {
		return compensate(s, "customer-cancelled")
	}
	return Decision{State: s.State, Ignored: true}
}
```

Three things to notice:

1. **A timeout cancels the booking it abandons.** If attempt 1 never answered, it might still say yes later. Cancelling it now (Okada Riders lets us cancel any booking before pickup) means a rider doesn't arrive for food that's been given to someone else.
2. **`deadline-passed` carries its attempt.** A deadline sweep that runs late for attempt 1, after attempt 2 has started, doesn't match `s.Attempt`, so it's ignored instead of killing attempt 2.
3. **`DeadlineMinutes`, not a time.** `Decide` never reads the clock. `saveState` turns it into `deadline_at = now() + ($n || ' minutes')::interval`, using the database's clock, like [[backend/frameworks/net-http/05-what-real-products-need/042-background-jobs-3|Background Jobs and Queues 3]]' scheduler.

## Step 1: the deadline sweep
<!-- bite: cf98fa19-19fe-4250-992e-e0e400946a67 -->

Nothing happens when nothing happens, so someone has to notice the silence. A maintenance job in the worker every 30 seconds (the job queue from [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]]):

```go
func (r *Runner) SweepDeadlines(ctx context.Context) error {
	rows, err := r.pool.Query(ctx, `
		SELECT id, attempt FROM delivery_sagas
		 WHERE state = 'booking' AND deadline_at < now()
		 LIMIT 100`)
	if err != nil {
		return err
	}
	due, err := pgx.CollectRows(rows, pgx.RowToStructByPos[struct {
		ID      string
		Attempt int
	}])
	if err != nil {
		return err
	}
	for _, s := range due {
		if _, err := ApplyEvent(ctx, r.pool, s.ID, Event{Type: "deadline-passed", Attempt: s.Attempt}); err != nil {
			return err
		}
	}
	return nil
}
```

The sweep can find the same saga twice (two workers, or a slow run). That's fine: `ApplyEvent` locks the row, and the second `deadline-passed` for attempt 1 arrives when the saga is already on attempt 2, so it's ignored. With a 30-second sweep, a deadline is noticed at most about 30 seconds late.

## Seeing Ada's bad Friday
<!-- bite: 3f1ec690-86e6-4c52-9144-18b82297524d -->

Every event in her saga, from paying to her refund.

![Ada pays at 12:00 and attempt 1 is requested; Okada Riders accepts it as ok-881; at 12:03 they reject it with no riders, so attempt 2 is requested with a deadline of 12:13; it is accepted as ok-905 and then nothing comes; the sweep at about 12:13 finds the deadline passed on the last attempt, so the saga moves to compensating and queues cancel ok-905, release the order, refund the payment and publish order.cancelled; when all four are done, compensated moves it to cancelled](../../../images/nh-saga-timeout.svg)

## Step 2: undoing, in reverse
<!-- bite: c7f6cd2d-01b9-45b8-bbce-6bec488ea0fe -->

`compensate` decides what to undo. It doesn't do it; it queues commands:

```go
func compensate(s Saga, failure string) Decision {
	var commands []Command
	if s.BookingID != nil {
		commands = append(commands, Command{Kind: "cancel-booking", BookingID: *s.BookingID})
	}
	commands = append(commands,
		Command{Kind: "release-order"},
		Command{Kind: "refund-payment"},
		Command{Kind: "publish", Type: "order.cancelled"})
	return Decision{State: "compensating", Failure: failure, ClearBooking: true, Commands: commands}
}
```

The order is the reverse of how things were done: the booking was the last step, so it's cancelled first; the plates and portions were taken at ordering, so they're released next; the money came before all of that, so it's refunded after; and Ada is told last, when there's something true to tell her.

Each compensation command, in `commands.go`:

1. **`cancel-booking`** calls `okada.Cancel(bookingID)`. A `404` or `409 already-cancelled` counts as success: the goal is "this booking isn't active", and it isn't.
2. **`release-order`** puts the portions back and frees the plates, in one transaction, and only from `awaiting-rider`:

   ```sql
   WITH cancelled AS (
     UPDATE orders SET status = 'cancelled' WHERE id = $1 AND status = 'awaiting-rider'
     RETURNING dish_id, quantity
   )
   UPDATE dishes d SET portions_left = d.portions_left + c.quantity
     FROM cancelled c WHERE d.id = c.dish_id
   ```

   Run twice, the second finds no `awaiting-rider` order and changes nothing. The plates free themselves: [[backend/frameworks/net-http/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2]]' 30-plate count adds up `awaiting-rider` and `pending` orders, never `cancelled` ones.
3. **`refund-payment`** inserts a `refunds` row for the full amount with reason `no-rider` (or `customer-cancelled`), guarded by a new partial unique index, then asks [[backend/frameworks/net-http/05-what-real-products-need/043-payments-and-webhooks-4|Payments and Webhooks 4]]' refund job to send it. `migrations/017c_saga_refunds.sql`:

   ```sql
   ALTER TABLE refunds DROP CONSTRAINT refunds_reason_check;
   ALTER TABLE refunds ADD CONSTRAINT refunds_reason_check
     CHECK (reason IN ('paid-twice', 'staff', 'no-rider', 'customer-cancelled'));
   CREATE UNIQUE INDEX refunds_saga_once_idx ON refunds (payment_id)
     WHERE reason IN ('no-rider', 'customer-cancelled');
   ```

   ```go
   var refundID int64
   err := tx.QueryRow(ctx, `
   	INSERT INTO refunds (payment_id, amount_kobo, reason) VALUES ($1, $2, $3)
   	ON CONFLICT (payment_id) WHERE reason IN ('no-rider', 'customer-cancelled') DO NOTHING
   	RETURNING id`, paymentID, amountKobo, reason).Scan(&refundID)
   if errors.Is(err, pgx.ErrNoRows) {
   	return nil // already refunding this payment once: done
   }
   if err != nil {
   	return err
   }
   return refundJobs.RequestRefund(ctx, refundID) // Payments 4 owns it from here
   ```

   From there, Payments 4 owns it: sending to Paystack, its states, the ledger movement, and what happens if Paystack says no.
4. **`publish order.cancelled`** writes the event with a `reason`, and notifications plans an urgent message from a new `order-cancelled` template: "Sorry, we couldn't find a rider for order 42. Your ₦4,500 is on its way back to you."

When every compensation command for the saga is `done`, the runner applies `{Type: "compensated"}`, and the saga moves to `cancelled`.

## Step 2: compensations don't give up
<!-- bite: 49bb489d-95c3-488f-95e7-f61936d17947 -->

A normal command that keeps failing could, in principle, be given up on. A compensation can't. If `refund-payment` stopped trying after 5 failures, Ada would have paid for food she never got, and the saga would say "cancelled" while the money said otherwise.

So compensation commands retry **forever**, with backoff capped at 10 minutes — the runner knows which kinds are compensations (`cancel-booking`, `release-order`, `refund-payment`) and never marks them `failed` — and step 5's watcher alerts a person when a saga sits in `compensating` for over 30 minutes. "Forever" sounds alarming, but look at what each one is: a cancel that treats "already cancelled" as success, an update that only works from one state, an insert guarded by a unique index. None of them can do harm by being repeated; the only risk is that they keep failing, and that's what the alert is for.

The refund is the one step that hands off rather than finishing: the command is `done` once the refund row exists and Payments 4 has been asked. Whether Paystack pays it out is Payments 4's job, with its own states and its own reconciliation every morning. The saga doesn't do another service's work twice.

## Step 3: news that arrives late
<!-- bite: 42855e46-5d9f-47d3-be12-ee4f6ce65ac7 -->

The last piece, `afterTheEnd`, handles events for sagas that have already given up:

```go
func afterTheEnd(s Saga, e Event) Decision {
	if s.State == "compensating" && e.Type == "compensated" {
		return Decision{State: "cancelled"}
	}
	return Decision{State: s.State, Ignored: true}
}
```

And one rule that sits **above** every state, as the first lines of `Decide` (part 1 ended without it, on purpose):

```go
var liveStates = map[string]bool{
	"booking": true, "booked": true, "picked-up": true, "delivered": true,
}

func Decide(s Saga, e Event) Decision {
	if (e.Type == "booking-accepted" || e.Type == "booking-confirmed") && !isOurBooking(s, e) {
		return Decision{State: s.State, Commands: []Command{
			{Kind: "cancel-booking", BookingID: e.BookingID}}}
	}
	switch s.State {
	// ...part 1's cases, unchanged
	}
}

func isOurBooking(s Saga, e Event) bool {
	return liveStates[s.State] && e.Attempt == s.Attempt &&
		(s.BookingID == nil || e.BookingID == *s.BookingID)
}
```

One rule covers every late "yes", in every state: **if a booking we aren't using is accepted or confirmed, make sure it's cancelled.** "Ours" means the saga is still alive, the attempt matches, and the booking id matches (or we haven't heard one yet). The `step_key` for a cancel is `cancel-booking:<bookingId>`, so if that booking's cancel was already queued (as `ok-905`'s was at 12:13), nothing new is queued; the log shows the late event, and that's all. If it's a booking we never cancelled, a cancel goes out now.

How can there be a booking we never cancelled? Attempt 1's call to Okada Riders was slow: the deadline passed while the runner was still retrying it, so the saga moved to attempt 2 with no booking id to abandon. Then the call finally succeeded, and `booking-accepted` arrived for attempt 1, with a real booking, `ok-990`. That booking exists at Okada Riders, so it must be cancelled.

Without this rule, a confirmation at 12:15 would bring a rider to Mama's door for food that was refunded two minutes earlier. Okada Riders would charge for the trip, and the rider would be annoyed with Mama, not with our code.

## Seeing a late "yes"
<!-- bite: 1f12f5c9-6908-4c9d-8ae5-a0162251c4f5 -->

Three late answers from Okada Riders, and what the saga does with each.

![Three late answers: ok-881, abandoned when attempt 1 timed out, confirms during attempt 2, but cancel-booking:ok-881 was queued at the timeout, so nothing new is queued; ok-905 confirms at 12:15 after the saga was cancelled, and its cancel was queued at 12:13, so again nothing new; ok-990 is accepted for attempt 1 after the saga had moved to attempt 2 with no booking to abandon, so cancel-booking:ok-990 is queued now](../../../images/nh-saga-late.svg)

## Step 4: the point of no return
<!-- bite: ad75ebfc-3648-47ce-9c04-e99a3e03ffa2 -->

Not every step can be undone. Once the rider has picked up the food:

1. The food has left the kitchen. Portions can't go back in the pot.
2. Okada Riders charges for the trip, whatever happens next.
3. Ada will, very probably, get her food.

So **picked-up is the pivot**. Before it, any failure is handled backwards: compensate. After it, the saga only goes forward: if the rider crashes his okada or the food never arrives, there's no automatic undo; a person sorts it out, perhaps with a staff refund from Payments 4. `Decide` has no failure branches after `picked-up` on purpose.

**Where can Ada cancel?** That's a product decision, written into `DECISIONS.md`, and it sets where compensation is allowed:

1. In **booking**: yes. Nothing is cooked; everything can be undone. `customer-cancelled` → compensate.
2. In **booked**: no. The kitchen is cooking for a rider who's on the way. `POST /v2/orders/{id}/cancel` answers `409 too-late-to-cancel` with "Please call Mama on 0803 …", so a person decides.
3. After **picked-up**: no, for the reasons above.

## Step 4: states other code respects
<!-- bite: 89d20e90-962a-4a03-907b-5c814c0adcf7 -->

While the saga is booking, order 42 is `awaiting-rider`. That status is a **semantic lock**: not a database lock, but a state every other part of the API agrees to respect.

1. **Editing the order** ([[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]]' `PATCH /orders/{id}`) only works on `pending` orders, so it's refused while awaiting a rider. Changing the quantity mid-saga would make the refund amount wrong.
2. **The kitchen's "ready" button** only moves `pending` to `ready`, so nobody can mark an order ready that isn't being cooked.
3. **The kitchen screen** shows `awaiting-rider` orders in a grey "waiting for a rider" column, not in the cooking list.
4. **Ada's app** shows "Finding a rider…", and a Cancel button only while it's in `booking`.

Every "only from this state" update in part 1 and here is how the semantic lock is enforced: each one names the state it's allowed to move from, so code that doesn't know about the saga still can't step on it.

## Step 5: watching sagas
<!-- bite: 3a48cd7b-e7e1-4f18-beda-f1288d375499 -->

A saga that stops halfway is the worst kind of failure: nothing errors, Ada just waits. Three things to watch:

1. **`GET /v2/admin/sagas?state=compensating`** for staff, with each saga's log.
2. **An alert** when any saga has been `compensating` for over 30 minutes (a compensation is stuck), or `booking` more than 2 minutes past its deadline (the sweep isn't running).
3. **A count of cancellations a day, by reason.** If `no-rider` cancellations climb, that's not a bug; it's a conversation with Okada Riders, or a reason to hire Mama's own riders. [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]] turns all three into metrics.

## Step 6: testing every path
<!-- bite: a761d5b5-5b25-48aa-aa9b-12c62d3699c7 -->

Because `Decide` is pure, its tests are tables:

```go
cases := []struct {
	name  string
	saga  Saga
	event Event
	want  Decision // the fields this row cares about
}{
	{"reject on attempt 1 tries again",
		Saga{State: "booking", Attempt: 1, BookingID: strptr("ok-881")},
		Event{Type: "booking-rejected", Attempt: 1, BookingID: "ok-881", Reason: "no-riders"},
		Decision{State: "booking", Commands: []Command{
			{Kind: "cancel-booking", BookingID: "ok-881"},
			{Kind: "request-booking", Attempt: 2}}}},
	{"old deadline is ignored",
		Saga{State: "booking", Attempt: 2},
		Event{Type: "deadline-passed", Attempt: 1},
		Decision{State: "booking", Ignored: true}},
	// ... every row of the state machine
}
```

(`strptr` is the usual test helper — `func strptr(s string) *string { return &s }` — for building a `Saga` with a booking id inline.)

Then one more kind of test catches what tables miss: a **simulation**. Generate thousands of random event sequences (confirmations, rejections, deadlines, cancels, repeats, late arrivals, in any order), run each through `Decide`, and check rules that must hold for every sequence:

1. The saga ends in `delivered` or `cancelled`, or is still waiting on something that can arrive.
2. `start-cooking` and `release-order` are never both queued for one saga.
3. Every booking id that ever confirmed is either the one picked up, or has a `cancel-booking` queued.
4. `refund-payment` is queued at most once.

A rule that fails prints the sequence that broke it, which becomes a new row in the table.

This isn't a made-up benefit. When the simulation was first run for this lesson (in Express, whose `saga` model the pictures here assert against), the stray-booking rule lived inside `failures` and `afterTheEnd`, the two places it seemed to belong. Rule 3 failed within seconds, with a sequence like this: attempt 1 timed out; attempt 2 was confirmed, so the saga was `booked`; then attempt 1's slow booking was confirmed too. `booked` had no rule for strangers, so the event was ignored, and a second rider would have come for one plate of jollof. That's why the rule now sits above the `switch`, for every state.

## The Go in this lesson
<!-- bite: 4bc61996-873e-4735-a327-c0756b47eef8 -->

1. **`append(abandon, Command{...})`**: `abandon` is nil or one command; appending gives "cancel the old booking first, then ask again" in one expression, with no `if` duplicated.
2. **`pgx.RowToStructByPos[struct{...}]`**: the sweep's rows become a typed slice in one call — the same helper [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] uses for the summary snapshot.
3. **`errors.Is(err, pgx.ErrNoRows)` on an `INSERT ... ON CONFLICT DO NOTHING ... RETURNING`**: no row back means "already exists" — the refund is asked for once, whichever copy of the command got there first.
4. **A package-level `map[string]bool` for live states**: `liveStates[s.State]` reads as the sentence "is this saga still alive", and a test can range over it.

## Your project so far
<!-- bite: 48edc5e5-0e67-4a82-8353-3b958d9ba3b8 -->

```text
mama-put/
├── DECISIONS.md                          ← where a customer can cancel; picked-up is the pivot
├── migrations/
│   └── 017c_saga_refunds.sql            ← NEW: refund reasons + one saga refund per payment
└── internal/
    ├── contracts/events/events.go       ← OrderCancelledV1 { orderId, customerId, reason }
    └── delivery/
        ├── decide.go                    ← failures, compensate, afterTheEnd, the stray-booking rule
        ├── commands.go                  ← cancel-booking, release-order, refund-payment;
        │                                  compensations retry forever, backoff capped at 10 min
        ├── deadlines.go                 ← NEW: the 30-second sweep
        ├── decide_test.go               ← NEW: the table
        └── decide_sim_test.go           ← NEW: random sequences, four rules
    (orders: POST /v2/orders/{id}/cancel with its 409; admin: GET /v2/admin/sagas;
     notifications: the order-cancelled template, urgent)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 335904a4-ef52-4fc5-95e8-ad1990d013e7 -->

1. **Waiting for an answer that never comes.** Every step that waits on someone else needs a deadline, and something that notices when it passes.
2. **A deadline that doesn't say which attempt it's for.** A late sweep kills the attempt that's still running.
3. **Forgetting the booking you abandoned.** It says yes later, and a rider arrives for refunded food.
4. **Compensations that give up.** The saga says cancelled while the money says paid.
5. **Compensating after the pivot.** You can't un-deliver food. After picked-up, go forward with a person.
6. **A saga's record changed by code that doesn't know about it.** Use states as semantic locks, and "only from this state" updates.

## Check your understanding
<!-- bite: 0d872410-ec5c-4434-8d36-857097d27dbd -->

Try each one before you open the answer.

1. <!-- q: mcq id="b71197a1-7b00-4126-a601-5a812daec569" -->
   `MaxAttempts` is 2 and each attempt has 10 minutes. Attempt 1 is rejected after 3 minutes, and attempt 2 never gets an answer. Roughly how long after paying does the saga start compensating, if the sweep runs every 30 seconds?

   - [x] About 13 minutes, plus up to 30 seconds
   - [ ] About 10 minutes
   - [ ] About 20 minutes, plus up to 30 seconds
   - [ ] About 23 minutes

   <details><summary>Answer</summary>

   About 13 minutes, plus up to 30 seconds. Attempt 2 starts at 3 minutes with its own 10-minute window, so its deadline is at 13 minutes, and the sweep notices it within 30 seconds. 20 minutes would only be reached if both attempts ran their full windows.

   </details>

2. <!-- q: mcq id="f2547fac-79b2-4838-b76b-2f1132b99a03" -->
   A saga is on attempt 2. The sweep, running late, sends `{deadline-passed, attempt 1}`. What does `Decide` do?

   - [x] Ignores it
   - [ ] Starts attempt 3
   - [ ] Compensates
   - [ ] Cancels attempt 2's booking

   <details><summary>Answer</summary>

   It ignores it, because `e.Attempt` (1) doesn't match `s.Attempt` (2). Attempt 1's deadline already did its work when attempt 2 started.

   </details>

3. <!-- q: open id="e2532f92-d434-4460-9207-cf9265bae654" -->
   Why does `compensate` cancel the booking first and tell Ada last?

   <details><summary>Answer</summary>

   Compensations run in the reverse order of the steps: the booking was the last step, so it's undone first, then the plates and portions taken at ordering, then the payment taken before that. Ada is told last, when there's something true to tell her: everything is cancelled and the refund has been asked for.

   </details>

4. <!-- q: open id="9cd53a0e-1adb-4062-9a7d-3d419a071e0a" -->
   `release-order` runs, puts 2 portions back, and the runner crashes before marking it done. It runs again. What happens to the portions, and why?

   <details><summary>Answer</summary>

   Nothing more happens. The first run moved the order from `awaiting-rider` to `cancelled`; the second run's `UPDATE ... WHERE status = 'awaiting-rider'` finds no row, so the `RETURNING` is empty and no portions are added. The step only works from one state, so it's safe to repeat.

   </details>

5. <!-- q: mcq id="b8cce608-b3a7-4b8f-94a3-09678d5f1977" -->
   The saga is `cancelled`. Okada Riders sends `booking.confirmed` for `ok-905`, whose cancel was queued when the saga started compensating. What is queued?

   - [x] Nothing new: `cancel-booking:ok-905` already exists
   - [ ] A second `cancel-booking:ok-905`
   - [ ] `start-cooking`
   - [ ] `refund-payment`

   <details><summary>Answer</summary>

   Nothing new. The stray-booking rule asks for `cancel-booking` for `ok-905`, but its step key `cancel-booking:ok-905` is already in `saga_commands`, so `ON CONFLICT DO NOTHING` keeps one. The late event is logged.

   </details>

6. <!-- q: mcq id="69f90b3d-bd20-4ae3-9db4-8e739d53efb5" -->
   Ada taps Cancel while her order is `booked` and the kitchen is cooking. What does the API do?

   - [x] Answers 409 `too-late-to-cancel` and asks her to call Mama
   - [ ] Compensates: cancels the rider, releases the order and refunds
   - [ ] Marks the order cancelled but keeps the money
   - [ ] Ignores the tap

   <details><summary>Answer</summary>

   409 `too-late-to-cancel`. `DECISIONS.md` allows cancelling only in `booking`; once the kitchen is cooking for a rider who's on the way, a person decides. After picked-up, the pivot, nothing is undone automatically at all.

   </details>

## Practice
<!-- bite: fef2d695-58ab-4ff8-a4b3-a0c24a472b0d -->

1. Write `failures`, `compensate` and `afterTheEnd`, and extend the table test to every arrow in the state machine.
2. Write the deadline sweep, the three compensation commands, and "compensations retry forever, backoff capped at 10 minutes" in the runner.
3. Add `017c`, the cancel route with its 409, and the `order-cancelled` template in notifications.
4. Teach the fake Okada Riders to reject, to stay silent, and to confirm late.
5. Write the simulation test with the four rules.

**Done when** with the fake rejecting attempt 1 and staying silent on attempt 2, Ada's order ends `cancelled`, her portions are back, one refund row exists, one cancellation message is planned, and the saga log tells the whole story; a late confirmation queues no second cancel; the simulation passes 10,000 random sequences; and cancelling a `booked` order answers 409.

## Before moving on
<!-- bite: 5b661cbb-4092-4535-84bf-796c12de7d6c -->

The delivery saga now fails as carefully as it succeeds: a second try, a deadline that knows its attempt, compensations in reverse that never give up, late news handled, and a clear line after which only people decide.

Look at the kitchen screen while all this is happening, though. To draw one card it now needs the order, the dish's name, the payment, the saga's state, the rider's name and ETA, and whether the order is waiting for a rider. [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]]' snapshot query has grown into a join across five tables, run on every connection, at lunchtime, against the same tables that taking orders writes to. The screen wants the data in one shape; the database stores it in another.

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/074-cqrs-1|CQRS 1: A Board Shaped for the Kitchen]]. A separate read model for the kitchen, kept up to date from events, in order.

## Related
<!-- bite: 53173fb0-c651-4593-b9b8-fb4b98b220ab -->

- [[backend/12-microservices/07-sagas-2/index|Sagas 2]]: compensations, pivots and semantic locks, from the start
- [[backend/frameworks/net-http/05-what-real-products-need/043-payments-and-webhooks-4|Payments and Webhooks 4]]: the refunds the saga hands its money back to
- [[backend/frameworks/net-http/07-more-than-one-service/072-sagas-1|Previous: Sagas 1]]
- [[backend/frameworks/express/07-more-than-one-service/072-sagas-2|The same lesson in Express]] — the simulation that found the stray-booking hole, in TypeScript

## About this lesson
<!-- bite: 9a37ea62-95ae-4b60-99dc-33619aca868e -->

- **Not run yet:** written from the Express version in Go on 2026-12-12, not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 73, part 2 of 2 on sagas, in [[backend/frameworks/net-http/index|net/http]]. Covers a second attempt after a rejection or a missed deadline, deadlines that carry their attempt, a 30-second deadline sweep, compensations queued in reverse (cancel the booking, release the order, refund, tell the customer) that are safe to repeat and retry forever, cancelling every abandoned booking that confirms late, picked-up as the pivot, where a customer may cancel, `awaiting-rider` as a semantic lock, watching stuck sagas, and table and simulation tests. Written for Go 1.24 or later, pgx v5 and PostgreSQL 17. Migration `017c` sits after `017` until the section's renumber.
- **History:** written on 2026-12-12 from [[backend/frameworks/express/07-more-than-one-service/072-sagas-2|Sagas 2 in Express]].
