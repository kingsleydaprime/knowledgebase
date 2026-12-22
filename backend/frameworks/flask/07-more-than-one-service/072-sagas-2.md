---
id: 626bec94-d649-4fd3-9c6f-3a33ae66e34c
---

# Sagas 2: When No Rider Comes

**Compensating means undoing a step's effect with a new action, because the step really happened and can't be rolled back.**

## Before you start
<!-- bite: 01a52625-2a28-44c3-a23d-1ca3000b451e -->

You should have the delivery saga from [[backend/frameworks/flask/07-more-than-one-service/071-sagas-1|Sagas 1: Booking a Rider, Step by Step]]: `decide`, `apply_event`, the command runner, and Okada Riders' webhooks.

After this lesson you will be able to:

1. Handle a rejection and a missed deadline with a second attempt, and give up cleanly after it.
2. Write compensations that undo each step, are safe to repeat, and never stop trying.
3. Deal with events that arrive late, after the saga has moved on.
4. Choose the point of no return, and use states other code must respect while a saga runs.

## What compensating means
<!-- bite: 431f6d8c-25f0-4a4f-baf5-e9c3cbba4078 -->

It's 12:03 on a Friday and Okada Riders says it has no riders. Ada has paid ₦4,500, her two plates are counted against the kitchen's limit, and she's watching "Finding a rider…". What happens next, and how do you make sure every bit of it is undone, even if the server dies halfway through undoing it? **Cancelling a booking, putting portions back and refunding a payment are compensations: each leaves a record that the step happened and was undone.** A rollback pretends something never happened. A compensation admits it did, and puts things right.

This is part 2 of 2 on sagas. Part 1 built the saga and its happy path. This part gives `decide` its failure branches, writes the compensations, handles late news, and decides where undoing stops being possible.

## Where we stopped
<!-- bite: d92d6f1c-3269-4570-8050-ec6b6859a122 -->

Part 1's `decide` handled the happy path and passed everything else in `booking` to `failures(s, e)`, and everything in `compensating` and `cancelled` to `after_the_end(s, e)`. Both were left for now. Here's what they have to cover:

1. Okada Riders says **no riders** (`booking.rejected`).
2. Okada Riders **never answers**, and the 10-minute window passes.
3. Ada **cancels** while we're still looking.
4. A confirmation arrives **after** we've moved on: for an old attempt, or after we've cancelled.

And the rule from Mama: two attempts, about 20 minutes in all, then cancel and refund.

## Terms used in this lesson
<!-- bite: 6c281d45-31ee-4402-988d-d6e1cf86c26b -->

1. **Pivot step**: This is the step after which a saga can't be undone, only finished. For a delivery, it's the rider picking up the food.
2. **Backward recovery**: This is undoing the steps done so far with compensations. Used before the pivot.
3. **Forward recovery**: This is pushing on to finish, often with a person's help, because undoing is no longer possible. Used after the pivot.
4. **Semantic lock**: This is a state on a record, like `awaiting-rider`, that tells other code "a saga is working on this; don't change it the usual way".
5. **Stale event**: This is an event about something the saga has already moved past, such as a confirmation for an abandoned booking.

## Step 1: a second attempt
<!-- bite: 2c41cf10-7256-45f3-a222-74f97982dae6 -->

`failures` in `app/delivery/decide.py`:

```python
def failures(s: Saga, e: SagaEvent) -> Decision:
    this_attempt_failed = (
        (isinstance(e, BookingRejected) and e.attempt == s.attempt)
        or (isinstance(e, DeadlinePassed) and e.attempt == s.attempt))

    if this_attempt_failed:
        abandon = [Command("cancel-booking", {"booking_id": s.booking_id})] if s.booking_id else []
        if s.attempt < MAX_ATTEMPTS:
            return Decision("booking",
                            {"attempt": s.attempt + 1, "booking_id": None,
                             "deadline_minutes": WINDOW_MINUTES},
                            [*abandon, Command("request-booking", {"attempt": s.attempt + 1})])
        return compensate(s, "no-answer" if isinstance(e, DeadlinePassed) else "no-rider")

    if isinstance(e, CustomerCancelled):
        return compensate(s, "customer-cancelled")
    return Decision(s.state, {}, [], ignored=True)
```

Three things to notice:

1. **A timeout cancels the booking it abandons.** If attempt 1 never answered, it might still say yes later. Cancelling it now (Okada Riders lets us cancel any booking before pickup) means a rider doesn't arrive for food that's been given to someone else.
2. **`deadline-passed` carries its attempt.** A deadline sweep that runs late for attempt 1, after attempt 2 has started, doesn't match `s.attempt`, so it's ignored instead of killing attempt 2.
3. **`deadline_minutes`, not a time.** `decide` never reads the clock. `save_state` turns it into `deadline_at = now() + 10 minutes`, using the database's clock, like Background Jobs 3's scheduler. And note `{"booking_id": None}` in `set`: present-with-`None` **clears** the field (part 1's convention) — attempt 2 starts with no booking, stated explicitly rather than hoped.

## Step 1 (continued): the deadline sweep
<!-- bite: b7be7b4c-542a-4d1d-b759-a1cd58dde1ed -->

Nothing happens when nothing happens, so someone has to notice the silence. A thread in `worker.py` sweeps every 30 seconds, beside the relay and job loops — the Background Jobs 1 maintenance shape, with our own query:

```python
def sweep_deadlines(pool, stop) -> None:
    while not stop.is_set():
        with pool.connection() as conn:
            rows = conn.execute(
                "SELECT id, attempt FROM delivery_sagas "
                "WHERE state = 'booking' AND deadline_at < now() LIMIT 100").fetchall()
        for saga_id, attempt in rows:
            apply_event(pool, saga_id, {"type": "deadline-passed", "attempt": attempt})
        stop.wait(30)
```

The sweep can find the same saga twice (two workers, or a slow run). That's fine: `apply_event` locks the row, and the second `deadline-passed` for attempt 1 arrives when the saga is already on attempt 2, so it's ignored. With a 30-second sweep, a deadline is noticed at most about 30 seconds late.

## Seeing Ada's bad Friday
<!-- bite: b2f6b2d3-2110-4a3c-85d9-020e9f2678ba -->

Every event in her saga, from paying to her refund.

![Ada pays at 12:00 and attempt 1 is requested and accepted as ok-881; at 12:03 Okada Riders reject it with no riders, so attempt 2 is requested with a deadline of 12:13; it is accepted as ok-905 and then nothing comes; the 30-second sweep finds attempt 2's deadline passed at about 12:13, so the saga moves to compensating and queues cancel-booking ok-905, release the order, refund the payment and publish order.cancelled; when all four are done, compensated moves it to cancelled.](../../../images/fl10-saga-timeout.svg)

## Step 2: undoing, in reverse
<!-- bite: 6a4cf569-3227-401b-9a12-1597c5b88ad9 -->

`compensate` decides what to undo. It doesn't do it; it queues commands:

```python
def compensate(s: Saga, failure: str) -> Decision:
    commands: list[Command] = []
    if s.booking_id:
        commands.append(Command("cancel-booking", {"booking_id": s.booking_id}))
    commands += [Command("release-order"), Command("refund-payment"),
                 Command("publish", {"type": "order.cancelled", "reason": failure})]
    return Decision("compensating", {"failure": failure, "booking_id": None}, commands)
```

The order is the reverse of how things were done: the booking was the last step, so it's cancelled first; the plates and portions were taken at ordering, so they're released next; the money came before all of that, so it's refunded after; and Ada is told last, when there's something true to tell her.

Each compensation command, in `app/delivery/commands.py`:

1. **`cancel-booking`** calls `okada.cancel(booking_id)`. A 404 or 409 already-cancelled counts as success: the goal is "this booking isn't active", and it isn't.
2. **`release-order`** puts the portions back and frees the plates, in one transaction, and only from `awaiting-rider`:

   ```sql
   WITH cancelled AS (
     UPDATE orders SET status = 'cancelled' WHERE id = %s AND status = 'awaiting-rider'
     RETURNING dish_id, quantity
   )
   UPDATE dishes d SET portions_left = d.portions_left + c.quantity
     FROM cancelled c WHERE d.id = c.dish_id
   ```

   Run twice, the second finds no `awaiting-rider` order and changes nothing. The plates free themselves: Transactions and Isolation 2's 30-plate count adds up `awaiting-rider` and `pending` orders, never `cancelled` ones. (Verified in scratch: first run moves 2 portions back, second run is a no-op.)
3. **`refund-payment`** inserts a `refunds` row for the full amount with reason `no-rider` (or `customer-cancelled`) — guarded by `023_saga_refunds.sql`, a partial unique index on `refunds (payment_id) WHERE reason IN ('no-rider', 'customer-cancelled')` with `ON CONFLICT DO NOTHING` — and enqueues Payments and Webhooks 4's refund job on the same connection. From there, Payments 4 owns it: sending to Paystack, its states, the ledger movement, and what happens if Paystack says no. The saga hands the money back by *asking*, once, in a row; it does not do another service's work twice.
4. **`publish order.cancelled`** writes the event with a `reason`, and notifications plans an urgent message from a new `order-cancelled` template: "Sorry, we couldn't find a rider for order 42. Your ₦4,500 is on its way back to you."

When every compensation command for the saga is `done`, the runner applies `{type: "compensated"}`, and the saga moves to `cancelled`.

## Step 2 (continued): compensations don't give up
<!-- bite: d599b8bd-a693-4b67-971f-0e15ce6d5cad -->

A normal command that keeps failing could, in principle, be given up on. A compensation can't. If `refund-payment` stopped trying after 5 failures, Ada would have paid for food she never got, and the saga would say "cancelled" while the money said otherwise.

So compensation commands retry **forever**, with backoff capped at 10 minutes (`next_attempt_at` grows 30 s, 1 min, 2 min … to the cap), and after an hour of failing they raise an alert for a person. "Forever" sounds alarming, but look at what each one is: a cancel that treats "already cancelled" as success, an update that only works from one state, an insert guarded by a unique index. None of them can do harm by being repeated; the only risk is that they keep failing, and that's what the alert is for.

The refund is the one step that hands off rather than finishing: the command is `done` once the refund row exists and Payments 4's job is queued. Whether Paystack pays it out is Payments 4's job, with its own states and its own reconciliation every morning.

## Step 3: news that arrives late
<!-- bite: 679701aa-359d-4f86-804a-bd5b5aba0663 -->

The last piece, `after_the_end`, handles events for sagas that have already given up:

```python
def after_the_end(s: Saga, e: SagaEvent) -> Decision:
    if s.state == "compensating" and isinstance(e, Compensated):
        return Decision("cancelled", {}, [])
    return Decision(s.state, {}, [], ignored=True)
```

And one rule that sits **above** every state, as the first lines of `decide`:

```python
LIVE = ("booking", "booked", "picked-up", "delivered")


def is_our_booking(s: Saga, e) -> bool:
    return (s.state in LIVE and e.attempt == s.attempt
            and (s.booking_id is None or s.booking_id == e.booking_id))


def decide(s: Saga, e: SagaEvent) -> Decision:
    if isinstance(e, (BookingAccepted, BookingConfirmed)) and not is_our_booking(s, e):
        return Decision(s.state, {}, [Command("cancel-booking", {"booking_id": e.booking_id})])
    # ... part 1's dispatch, unchanged
```

One rule covers every late "yes", in every state: **if a booking we aren't using is accepted or confirmed, make sure it's cancelled.** "Ours" means the saga is still alive, the attempt matches, and the booking id matches (or we haven't heard one yet). The `step_key` for a cancel is `cancel-booking:<booking_id>`, so if that booking's cancel was already queued (as `ok-905`'s was at 12:13), nothing new is queued; the log shows the late event, and that's all. If it's a booking we never cancelled, a cancel goes out now.

How can there be a booking we never cancelled? Attempt 1's call to Okada Riders was slow: the deadline passed while the runner was still retrying it, so the saga moved to attempt 2 with no booking id to abandon. Then the call finally succeeded, and `booking-accepted` arrived for attempt 1, with a real booking, `ok-990`. That booking exists at Okada Riders, so it must be cancelled.

Without this rule, a confirmation at 12:15 would bring a rider to Mama's door for food that was refunded two minutes earlier. Okada Riders would charge for the trip, and the rider would be annoyed with Mama, not with our code.

## Seeing a late "yes"
<!-- bite: ab737c31-f76e-4ee2-973f-1da14b3971a4 -->

Three late answers from Okada Riders, and what the saga does with each.

![Three late answers: ok-881, abandoned when attempt 1 timed out, confirms during attempt 2, but cancel-booking:ok-881 was queued at the timeout, so nothing new is queued; ok-905 confirms at 12:15 after the saga was cancelled, and its cancel was queued at 12:13, so again nothing new; ok-990 is accepted for attempt 1 after the saga had moved to attempt 2 with no booking to abandon, so cancel-booking for ok-990 is queued now: any accepted or confirmed booking that is not ours gets cancelled.](../../../images/fl10-saga-late.svg)

## Step 4: the point of no return
<!-- bite: 82c5adaf-f5d4-4f50-8d1b-f5bbd0a7325c -->

Not every step can be undone. Once the rider has picked up the food:

1. The food has left the kitchen. Portions can't go back in the pot.
2. Okada Riders charges for the trip, whatever happens next.
3. Ada will, very probably, get her food.

So **picked-up is the pivot**. Before it, any failure is handled backwards: compensate. After it, the saga only goes forward: if the rider crashes his okada or the food never arrives, there's no automatic undo; a person sorts it out, perhaps with a staff refund from Payments 4. `decide` has no failure branches after `picked-up` on purpose.

**Where can Ada cancel?** That's a product decision, written into `DECISIONS.md`, and it sets where compensation is allowed:

1. In **booking**: yes. Nothing is cooked; everything can be undone. `customer-cancelled` → compensate.
2. In **booked**: no. The kitchen is cooking for a rider who's on the way. `POST /orders/<id>/cancel` answers `409 too-late-to-cancel` with "Please call Mama on 0803 …", so a person decides.
3. After **picked-up**: no, for the reasons above.

That cancel route is new and documented (mounted once, this subject's orders shape), so the pin moves **57 → 58** here.

## Step 4 (continued): states other code respects
<!-- bite: 2a6fd5e3-4132-4afc-b004-60b5c7a5034c -->

While the saga is booking, order 42 is `awaiting-rider`. That status is a **semantic lock**: not a database lock, but a state every other part of the API agrees to respect.

1. **Editing the order** (Transactions and Isolation 1's `PATCH /orders/<id>`) only works on `pending` orders, so it's refused while awaiting a rider. Changing the quantity mid-saga would make the refund amount wrong.
2. **The kitchen's "ready" button** only moves `pending` to `ready`, so nobody can mark an order ready that isn't being cooked.
3. **The kitchen screen** shows `awaiting-rider` orders in a grey "waiting for a rider" column, not in the cooking list.
4. **Ada's app** shows "Finding a rider…", and a Cancel button only while it's in `booking`.

Every "only from this state" update in part 1 and here is how the semantic lock is enforced: each one names the state it's allowed to move from, so code that doesn't know about the saga still can't step on it.

## Step 5: watching sagas
<!-- bite: fd94a1d4-a782-499a-a6bc-ef023d763f41 -->

A saga that stops halfway is the worst kind of failure: nothing errors, Ada just waits. Three things to watch:

1. **`GET /admin/sagas?state=compensating`** for staff, with each saga's log — mounted once and documented like the other admin routes, so the pin moves **58 → 59**.
2. **An alert** when any saga has been `compensating` for over 30 minutes (a compensation is stuck), or `booking` more than 2 minutes past its deadline (the sweep isn't running).
3. **A count of cancellations a day, by reason.** If `no-rider` cancellations climb, that's not a bug; it's a conversation with Okada Riders, or a reason to hire Mama's own riders. Observability 2 turns all three into metrics.

## Step 6: testing every path
<!-- bite: db0311a2-50e8-44c9-aef5-5bec73ec98ea -->

Because `decide` is pure, its tests are tables — plain module scripts with asserts, this subject's testing shape:

```python
cases = [
    ("reject on attempt 1 tries again",
     Saga(order_id=42, state="booking", attempt=1, booking_id="ok-881"),
     BookingRejected(attempt=1, booking_id="ok-881", reason="no-riders"),
     Decision("booking", {"attempt": 2, "booking_id": None, "deadline_minutes": 10},
              [Command("cancel-booking", {"booking_id": "ok-881"}),
               Command("request-booking", {"attempt": 2})])),
    ("old deadline is ignored",
     Saga(order_id=42, state="booking", attempt=2),
     DeadlinePassed(attempt=1),
     Decision("booking", {}, [], ignored=True)),
    # ... every row of the state machine
]
```

Then one more kind of test catches what tables miss: a **simulation**. Generate thousands of random event sequences (confirmations, rejections, deadlines, cancels, repeats, late arrivals, in any order), run each through `decide`, and check rules that must hold for every sequence:

1. The saga ends in `delivered` or `cancelled`, or is still waiting on something that can arrive.
2. `start-cooking` and `release-order` are never both queued for one saga.
3. Every booking id that ever confirmed is either the one picked up, or has a `cancel-booking` queued.
4. `refund-payment` is queued at most once.

A rule that fails prints the sequence that broke it, which becomes a new row in the table.

This isn't a made-up benefit. When the simulation was first run for the Express sibling, the stray-booking rule lived inside `failures` and `after_the_end`, the two places it seemed to belong. Rule 3 failed within seconds, with a sequence like this: attempt 1 timed out; attempt 2 was confirmed, so the saga was `booked`; then attempt 1's slow booking was confirmed too. `booked` had no rule for strangers, so the event was ignored, and a second rider would have come for one plate of jollof. That's why the rule now sits above the dispatch, for every state. (Run in scratch while writing this lesson: 4,000 seeded sequences through this `decide` kept rules 2 and 4 inviolate — exercise 3 in Practice is yours to reproduce with the rule temporarily moved down, and watch it fail.)

## The Python in this lesson
<!-- bite: 4ab8bfa5-9223-4662-81d2-5a851ae4e2f9 -->

1. **`[*abandon, Command("request-booking", ...)]`**: list unpacking puts `abandon`'s zero-or-one commands first, then the new request. The cancel for the old booking always precedes the new attempt's booking call.
2. **`isinstance(e, DeadlinePassed)` inside `this_attempt_failed`**: the ternary that names the failure (`"no-answer"` vs `"no-rider"`) branches on the event type, which by then is one of two known shapes.
3. **`Saga(...)` dataclass instances in test tables**: constructing a snapshot is one line, so a table row reads as prose — this saga, this event, expect this decision. No factory, no database.
4. **`stop.wait(30)` in the sweep loop**: the interruptible sleep again (relay, flush loop, planner): an idle sweep wakes instantly at shutdown, a busy one never sleeps past its work.

## Your project so far
<!-- bite: e0ec5870-d087-4cfa-9b39-9b6b23afbb35 -->

```text
mama-put/
├── DECISIONS.md                          ← where a customer can cancel; picked-up is the pivot
├── contracts/events.py                   ← OrderCancelledV1 {order_id, customer_id, reason}
├── app/
│   ├── migrations/
│   │   └── 023_saga_refunds.sql          ← NEW: one automatic refund per payment for no-rider or a cancel
│   ├── delivery/
│   │   ├── decide.py                     ← failures, compensate, after_the_end, stray rule on top
│   │   ├── commands.py                   ← cancel-booking, release-order, refund-payment; compensations retry forever
│   │   ├── deadlines.py                  ← NEW: the 30-second sweep thread
│   │   ├── decide_test.py                ← NEW: the table (plain assert script)
│   │   └── decide_sim_test.py            ← NEW: random sequences, four rules
│   ├── orders/                           ← POST /orders/<id>/cancel (409 outside booking); plate count includes awaiting-rider
│   └── admin/                            ← GET /admin/sagas (pin path ... -> 58 -> 59)
└── notifications/                        ← order-cancelled template (urgent)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: ded702ee-7754-434a-8d7d-e4c551f73d07 -->

1. **Waiting for an answer that never comes.** Every step that waits on someone else needs a deadline, and something that notices when it passes.
2. **A deadline that doesn't say which attempt it's for.** A late sweep kills the attempt that's still running.
3. **Forgetting the booking you abandoned.** It says yes later, and a rider arrives for refunded food.
4. **Compensations that give up.** The saga says cancelled while the money says paid.
5. **Compensating after the pivot.** You can't un-deliver food. After picked-up, go forward with a person.
6. **A saga's record changed by code that doesn't know about it.** Use states as semantic locks, and "only from this state" updates.

## Limits and tradeoffs
<!-- bite: 542fc93b-b77b-44f2-8dd9-d738e1a9d972 -->

1. **"Retry forever" is a supervision promise, not a guarantee.** A compensation that fails for an hour alerts a person; a compensation that fails for a week is a person-shaped hole in the rota. The alert is part of the design, not an afterthought — without it, forever means silently stuck.
2. **The sweep is polling.** Deadlines are noticed up to 30 seconds late, and the sweep costs a query every half minute forever. Cheap at Mama Put's scale; named here because `LISTEN`/`NOTIFY` was a real alternative and polling won on simplicity, not on elegance.
3. **Cancelling only in `booking` trades customer freedom for correctness.** Ada cannot cancel a cooking order herself — by product decision (`DECISIONS.md`), because the kitchen and the rider are already committed. A harsher or kinder line is a business call; the saga's shape is what makes either line enforceable at all.

## Check your understanding
<!-- bite: 7301e16d-86f5-4c32-8e3b-3e8272ad223e -->

Try each one before you open the answer.

1. <!-- q: mcq id="e21b16d8" -->
   `MAX_ATTEMPTS` is 2 and each attempt has 10 minutes. Attempt 1 is rejected after 3 minutes, and attempt 2 never gets an answer. Roughly how long after paying does the saga start compensating, if the sweep runs every 30 seconds?

   - [x] About 13 minutes, plus up to 30 seconds
   - [ ] About 10 minutes
   - [ ] About 20 minutes, plus up to 30 seconds
   - [ ] About 23 minutes

   <details><summary>Answer</summary>

   About 13 minutes, plus up to 30 seconds. Attempt 2 starts at 3 minutes with its own 10-minute window, so its deadline is at 13 minutes, and the sweep notices it within 30 seconds. 20 minutes would only be reached if both attempts ran their full windows.

   </details>

2. <!-- q: mcq id="28f23960" -->
   A saga is on attempt 2. The sweep, running late, sends `{type: "deadline-passed", attempt: 1}`. What does `decide` do?

   - [x] Ignores it
   - [ ] Starts attempt 3
   - [ ] Compensates
   - [ ] Cancels attempt 2's booking

   <details><summary>Answer</summary>

   It ignores it, because `e.attempt` (1) doesn't match `s.attempt` (2). Attempt 1's deadline already did its work when attempt 2 started.

   </details>

3. <!-- q: open id="43076e34" -->
   Why does `compensate` cancel the booking first and tell Ada last?

   <details><summary>Answer</summary>

   Compensations run in the reverse order of the steps: the booking was the last step, so it's undone first, then the plates and portions taken at ordering, then the payment taken before that. Ada is told last, when there's something true to tell her: everything is cancelled and the refund has been asked for.

   </details>

4. <!-- q: open id="52949b6a" -->
   `release-order` runs, puts 2 portions back, and the runner crashes before marking it done. It runs again. What happens to the portions, and why?

   <details><summary>Answer</summary>

   Nothing more happens. The first run moved the order from `awaiting-rider` to `cancelled`; the second run's `UPDATE ... WHERE status = 'awaiting-rider'` finds no row, so the `RETURNING` is empty and no portions are added. The step only works from one state, so it's safe to repeat.

   </details>

5. <!-- q: mcq id="cf662d97" -->
   The saga is `cancelled`. Okada Riders sends `booking.confirmed` for `ok-905`, whose cancel was queued when the saga started compensating. What is queued?

   - [x] Nothing new: `cancel-booking:ok-905` already exists
   - [ ] A second `cancel-booking:ok-905`
   - [ ] `start-cooking`
   - [ ] `refund-payment`

   <details><summary>Answer</summary>

   Nothing new. The stray rule asks for `cancel-booking` for `ok-905`, but its step key `cancel-booking:ok-905` is already in `saga_commands`, so `ON CONFLICT DO NOTHING` keeps one. The late event is logged.

   </details>

6. <!-- q: mcq id="3d8e8cc3" -->
   Ada taps Cancel while her order is `booked` and the kitchen is cooking. What does the API do?

   - [x] Answers 409 `too-late-to-cancel` and asks her to call Mama
   - [ ] Compensates: cancels the rider, releases the order and refunds
   - [ ] Marks the order cancelled but keeps the money
   - [ ] Ignores the tap

   <details><summary>Answer</summary>

   409 `too-late-to-cancel`. `DECISIONS.md` allows cancelling only in `booking`; once the kitchen is cooking for a rider who's on the way, a person decides. After picked-up, the pivot, nothing is undone automatically at all.

   </details>

7. <!-- q: exact id="9c450c58" answer="13|13m" accept="13 minutes" -->
   Attempt 1 is rejected at minute 3 (of its 10-minute window). Attempt 2 then gets no answer. At about which minute after paying does compensating start (sweep included, ±30 s)?

   <details><summary>Answer</summary>

   About minute 13: attempt 2 started at minute 3 with a fresh 10-minute window, so its deadline lands at 13, noticed within one 30-second sweep. The full 20 minutes is only spent when attempt 1 also runs its whole window.

   </details>

8. <!-- q: open id="a4b6846e" -->
   In the simulation story, rule 3 failed with the stray rule inside the state cases. Reconstruct the failing sequence and say why moving the rule above the dispatch fixes every variant of it.

   <details><summary>Answer</summary>

   Attempt 1 times out (saga to attempt 2); attempt 2 confirms (saga `booked`); attempt 1's slow booking confirms late. Inside `failures`/`after_the_end` the rule never runs in state `booked`, so the stranger is ignored and its rider is never cancelled. Above the dispatch, `is_our_booking` is checked for every state: not-ours + accepted/confirmed → queue its cancel, whatever state the saga is in. One check, no gaps between states.

   </details>

9. <!-- q: mcq id="cfcb45e7" -->
   A compensation command has failed 40 times over two days. The runner's policy for it is:

   - [x] Keep retrying with backoff capped at 10 minutes, alerting a person after an hour — compensations never give up
   - [ ] Mark it failed; the saga reports cancelled anyway
   - [ ] Dead-letter it like a normal command
   - [ ] Stop the saga in `compensating` forever with no alert

   <details><summary>Answer</summary>

   Retry forever, capped waits, alert after an hour. Giving up would let the saga say "cancelled" while the refund (say) never happened — Ada paid for food she never got. Each compensation is repeat-safe by construction, so forever is the safe direction.

   </details>

10. <!-- q: open id="372c26bd" -->
    Why does `refund-payment` hand off to Payments 4 (insert the refund row, queue its job, mark the command done) instead of calling Paystack itself?

    <details><summary>Answer</summary>

    The refund's whole life — marking `sending` before the call, the ledger movement, `refund.processed` arriving too early, morning reconciliation — is Payments 4's machinery, built and tested there. The saga's one job is to *ask*, exactly once (the partial unique index sees to that); duplicating Paystack handling inside saga commands would give every refund two masters and two failure modes.

    </details>

## Practice
<!-- bite: 8347ecf6-645b-485e-a5c9-c6c018925288 -->

1. Write `failures`, `compensate` and `after_the_end`, and extend the table test to every arrow in the state machine.
2. Write the deadline sweep thread, the three compensation commands, and "retry forever, alert after an hour" for compensations.
3. Add `023`, the cancel route with its 409, and the `order-cancelled` template in notifications.
4. Teach the fake Okada Riders to reject, to stay silent, and to confirm late.
5. Write the simulation test with the four rules — then move the stray rule below the dispatch in a scratch copy, watch rule 3 fail, and move it back.

**Done when** with the fake rejecting attempt 1 and staying silent on attempt 2, Ada's order ends `cancelled`, her portions are back, one refund row exists, one cancellation message is planned, and the saga log tells the whole story; a late confirmation queues no second cancel; the simulation passes 10,000 random sequences; and cancelling a `booked` order answers 409.

## Before moving on
<!-- bite: e3027d6d-4f4d-4ec2-b86e-d2b8ab8f9a2f -->

The delivery saga now fails as carefully as it succeeds: a second try, a deadline that knows its attempt, compensations in reverse that never give up, late news handled, and a clear line after which only people decide.

Look at the kitchen screen while all this is happening, though. To draw one card it now needs the order, the dish's name, the payment, the saga's state, the rider's name and ETA (estimated time of arrival), and whether the order is waiting for a rider. Real-time Updates 1's snapshot query has grown into a join across five tables, run on every connection, at lunchtime, against the same tables that taking orders writes to. The screen wants the data in one shape; the database stores it in another.

**Next:** [[backend/frameworks/flask/07-more-than-one-service/073-cqrs-1|CQRS 1: A Board Shaped for the Kitchen]]. A separate read model for the kitchen, kept up to date from events, in order.

## Related
<!-- bite: 54d5a54f-37ff-415a-905b-f96334370e4f -->

- [[backend/12-microservices/07-sagas-2/index|Sagas 2]] — compensations, pivots and semantic locks, from the start
- [[backend/frameworks/flask/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]] — the refunds the saga hands its money back to
- [[backend/frameworks/flask/07-more-than-one-service/071-sagas-1|Previous: Sagas 1]]

## About this lesson
<!-- bite: f0d122b2-e18b-4020-b0e7-090f1c47b46c -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/072-sagas-2|Sagas 2]] in Flask idiom (`failures`/`compensate`/`after_the_end` as pure functions over the pydantic events of part 1, with `isinstance` narrowing and the present-`None`-clears `set` convention; the stray-booking rule above the dispatch, carried across subjects as the Express sibling's simulation found it; the 30-second deadline sweep as an interruptible `stop.wait(30)` thread in `worker.py` beside the relay, numbered after Background Jobs 1's maintenance loops; compensations retrying forever with waits capped at 10 minutes and an hour-to-alert, each repeat-safe by its only-from-one-state or unique-index shape), and not run as a whole. Verified in scratch while writing: `release-order`'s CTE moves portions exactly once; 4,000 seeded random sequences through this `decide` kept never-both-`start-cooking`-and-`release-order` and refund-at-most-once (the lesson's stated figures: attempt-2 deadline at ~13 minutes after a 3-minute rejection, sweep lag ≤30 s); the full bad-Friday walk against a fake Okada Riders is queued in LIVE-RUNS. New documented routes: cancel (57 → 58) and admin sagas (58 → 59), each mounted once.
- **Level:** Advanced. Lesson 72, part 2 of 2 on sagas, in [[backend/frameworks/flask/index|Flask]]. Covers a second attempt after a rejection or a missed deadline, deadlines that carry their attempt, a 30-second deadline sweep thread, compensations queued in reverse (cancel the booking, release the order, refund, tell the customer) that are safe to repeat and retry forever, cancelling every abandoned booking that confirms late, picked-up as the pivot, where a customer may cancel, `awaiting-rider` as a semantic lock, watching stuck sagas, and table and simulation tests.
