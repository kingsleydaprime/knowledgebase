---
id: 258f53ac-3484-495e-a505-812fd3db418f
---

# Sagas 2: When No Rider Comes

**Compensating means undoing a step's effect with a new action, because the step really happened and can't be rolled back.**

## Before you start
<!-- bite: c5d0b265-637f-433a-a9d2-b5935d539b43 -->

You should have the delivery saga from [[backend/frameworks/fastapi/07-more-than-one-service/071-sagas-1|Sagas 1]]: `decide`, `apply_event`, the command runner, and Okada Riders' webhooks.

After this lesson you will be able to:

1. Handle a rejection and a missed deadline with a second attempt, and give up cleanly after it.
2. Write compensations that undo each step, are safe to repeat, and never stop trying.
3. Deal with events that arrive late, after the saga has moved on — including the stray-booking rule that sits above the state machine.
4. Choose the point of no return, and use states other code must respect while a saga runs.

## What compensating means
<!-- bite: 0b1daa8e-babc-4632-b2df-ab2a6d50e7d1 -->

It's 12:03 on a Friday and Okada Riders says it has no riders. Ada has paid ₦4,500, her two plates are counted against the kitchen's limit, and she's watching "Finding a rider…". What happens next, and how do you make sure every bit of it is undone, even if the server dies halfway through undoing it? **Cancelling a booking, putting portions back and refunding a payment are compensations: each leaves a record that the step happened and was undone.** A rollback pretends something never happened. A compensation admits it did, and puts things right.

This is part 2 of 2 on sagas. Part 1 built the saga and its happy path. This part gives `decide` its failure branches, writes the compensations, handles late news, and decides where undoing stops being possible.

## Where we stopped
<!-- bite: d65d75a2-a983-43bc-9cd3-192b70341c33 -->

Part 1's `decide` handled the happy path and passed everything else in `booking` to `failures(s, e)`, and everything in `compensating` and `cancelled` to `after_the_end(s, e)`. Both were left for now. Here's what they have to cover:

1. Okada Riders says **no riders** (`booking.rejected`).
2. Okada Riders **never answers**, and the 10-minute window passes.
3. Ada **cancels** while we're still looking.
4. A confirmation arrives **after** we've moved on: for an old attempt, or after we've cancelled.

And the rule from Mama: two attempts, about 20 minutes in all, then cancel and refund.

## Terms used in this lesson
<!-- bite: 79cf307b-0f1c-4cb3-95a3-a22c13e62d10 -->

1. **Pivot step**: This is the step after which a saga can't be undone, only finished. For a delivery, it's the rider picking up the food.
2. **Backward recovery**: This is undoing the steps done so far with compensations. Used before the pivot.
3. **Forward recovery**: This is pushing on to finish, often with a person's help, because undoing is no longer possible. Used after the pivot.
4. **Semantic lock**: This is a state on a record, like `awaiting-rider`, that tells other code "a saga is working on this; don't change it the usual way".
5. **Stale event**: This is an event about something the saga has already moved past, such as a confirmation for an abandoned booking.

## Step 1: a second attempt
<!-- bite: a62cab0c-7c31-484d-99dd-e67fd0c19a87 -->

`failures` in `decide.py`:

```python
def failures(s: Saga, e: SagaEvent) -> Decision:
    this_attempt_failed = (
        (isinstance(e, BookingRejected) and e.attempt == s.attempt)
        or (isinstance(e, DeadlinePassed) and e.attempt == s.attempt)
    )
    if this_attempt_failed:
        abandon = [CancelBooking(s.booking_id)] if s.booking_id else []
        if s.attempt < MAX_ATTEMPTS:
            return Decision(
                "booking",
                {"attempt": s.attempt + 1, "booking_id": None, "deadline_minutes": WINDOW_MINUTES},
                [*abandon, RequestBooking(s.attempt + 1)],
            )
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
<!-- bite: 24482d61-3908-4855-8a40-01e33dc874d4 -->

Nothing happens when nothing happens, so someone has to notice the silence. A maintenance job every 30 seconds (Background Jobs 1's queue — a `deadline_sweep` processor kind enqueued on a slot, Background Jobs 2's pattern):

```python
async def deadline_sweep(deps, payload: dict) -> dict:
    async with deps.pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT id, attempt FROM delivery_sagas WHERE state = 'booking' AND deadline_at < now() LIMIT 100"
        )
    for row in rows:
        await apply_event(deps.pool, row["id"], DeadlinePassed(attempt=row["attempt"]))
    return {"swept": len(rows)}
```

The sweep can find the same saga twice (two workers, or a slow run). That's fine: `apply_event` locks the row, and the second `deadline-passed` for attempt 1 arrives when the saga is already on attempt 2, so it's ignored. With a 30-second sweep, a deadline is noticed at most about 30 seconds late.

## Seeing Ada's bad Friday
<!-- bite: 27fb50df-7359-415d-a1f0-20c2f4d2e0bb -->

Every event in her saga, from paying to her refund — the same walk the diagram asserts step by step.

![Ada pays at 12:00 and attempt 1 is requested; Okada Riders accepts it as ok-881; at 12:03 they reject it with no riders, so attempt 2 is requested with a deadline of 12:13; it is accepted as ok-905 and then nothing comes; the sweep at about 12:13 finds the deadline passed on the last attempt, so the saga moves to compensating and queues cancel ok-905, release the order, refund the payment and publish order.cancelled; when all four are done, compensated moves it to cancelled](../../../images/fa-saga-states.svg)

## Step 2: undoing, in reverse
<!-- bite: 2e175d00-247f-42ae-b721-249fb837622d -->

`compensate` decides what to undo. It doesn't do it; it queues commands:

```python
def compensate(s: Saga, failure: str) -> Decision:
    commands: list = []
    if s.booking_id:
        commands.append(CancelBooking(s.booking_id))
    commands += [ReleaseOrder(), RefundPayment(), Publish("order.cancelled")]
    return Decision("compensating", {"failure": failure, "booking_id": None}, commands)
```

The order is the reverse of how things were done: the booking was the last step, so it's cancelled first; the plates and portions were taken at ordering, so they're released next; the money came before all of that, so it's refunded after; and Ada is told last, when there's something true to tell her.

Each compensation command, in `commands.py`:

1. **`cancel-booking`** calls `okada.cancel(booking_id)`. A `404` or `409 already-cancelled` counts as success: the goal is "this booking isn't active", and it isn't.
2. **`release-order`** puts the portions back and frees the plates, in one transaction, and only from `awaiting-rider`:

   ```sql
   WITH cancelled AS (
     UPDATE orders SET status = 'cancelled' WHERE id = $1 AND status = 'awaiting-rider'
     RETURNING dish_id, quantity
   )
   UPDATE dishes d SET portions_left = d.portions_left + c.quantity
     FROM cancelled c WHERE d.id = c.dish_id
   ```

   Run twice, the second finds no `awaiting-rider` order and changes nothing. The plates free themselves: Transactions and Isolation 2's 30-plate count adds up `awaiting-rider` and `pending` orders, never `cancelled` ones — which is why `awaiting-rider` counts in the first place.
3. **`refund-payment`** inserts a `refunds` row for the full amount with reason `no-rider` (or `customer-cancelled`), with `ON CONFLICT DO NOTHING` on a new unique index from `api/migrations/023_saga_refunds.sql`:

   ```sql
   CREATE UNIQUE INDEX refunds_saga_idx ON refunds (payment_id)
     WHERE reason IN ('no-rider', 'customer-cancelled');
   ```

   (reasons added to the refunds `CHECK` by the same migration), then calls Payments 4's refund path. From there, Payments 4 owns it: sending to Paystack, its states, the ledger movement, and what happens if Paystack says no.
4. **`publish order.cancelled`** writes the event with a `reason`, and notifications plans an urgent message from a new `order-cancelled` template: "Sorry, we couldn't find a rider for order 42. Your ₦4,500 is on its way back to you."

When every compensation command for the saga is `done`, the runner applies `Compensated`, and the saga moves to `cancelled`.

## Step 2 (continued): compensations don't give up
<!-- bite: 86ea7a63-1c77-474b-8d4c-f260687c8bad -->

A normal command that keeps failing could, in principle, be given up on. A compensation can't. If `refund-payment` stopped trying after 5 failures, Ada would have paid for food she never got, and the saga would say "cancelled" while the money said otherwise.

So compensation commands retry **forever**, with backoff capped at 10 minutes, and after an hour of failing they raise an alert for a person. "Forever" sounds alarming, but look at what each one is: a cancel that treats "already cancelled" as success, an update that only works from one state, an insert guarded by a unique index. None of them can do harm by being repeated; the only risk is that they keep failing, and that's what the alert is for.

The refund is the one step that hands off rather than finishing: the command is `done` once the refund row exists and Payments 4 has been asked. Whether Paystack pays it out is Payments 4's job, with its own states and its own reconciliation every morning. The saga doesn't do another service's work twice.

## Step 3: news that arrives late — and the rule above the state machine
<!-- bite: c3df186c-a271-456d-8df4-a122f9769bdb -->

The last piece, `after_the_end`, handles events for sagas that have already given up:

```python
def after_the_end(s: Saga, e: SagaEvent) -> Decision:
    if s.state == "compensating" and isinstance(e, Compensated):
        return Decision("cancelled", {}, [])
    return Decision(s.state, {}, [], ignored=True)
```

And one rule that sits **above** every state, as the first lines of `decide`:

```python
LIVE = ["booking", "booked", "picked-up", "delivered"]


def decide(s: Saga, e: SagaEvent) -> Decision:
    if isinstance(e, (BookingAccepted, BookingConfirmed)) and not is_our_booking(s, e):
        return Decision(s.state, {}, [CancelBooking(e.booking_id)])
    ...


def is_our_booking(s: Saga, e) -> bool:
    return s.state in LIVE and e.attempt == s.attempt and (s.booking_id is None or e.booking_id == s.booking_id)
```

One rule covers every late "yes", in every state: **if a booking we aren't using is accepted or confirmed, make sure it's cancelled.** "Ours" means the saga is still alive, the attempt matches, and the booking id matches (or we haven't heard one yet). The `step_key` for a cancel is `cancel-booking:<bookingId>`, so if that booking's cancel was already queued (as `ok-905`'s was at 12:13), nothing new is queued; the log shows the late event, and that's all. If it's a booking we never cancelled, a cancel goes out now.

How can there be a booking we never cancelled? Attempt 1's call to Okada Riders was slow: the deadline passed while the runner was still retrying it, so the saga moved to attempt 2 with no booking id to abandon. Then the call finally succeeded, and `booking-accepted` arrived for attempt 1, with a real booking, `ok-990`. That booking exists at Okada Riders, so it must be cancelled.

Without this rule, a confirmation at 12:15 would bring a rider to Mama's door for food that was refunded two minutes earlier. Okada Riders would charge for the trip, and the rider would be annoyed with Mama, not with our code.

This rule was not designed in an armchair — it was found by simulation (Step 6), and it is asserted there too.

## Seeing a late "yes"
<!-- bite: 1d341a20-6d0a-40e6-9916-a33a858d9fb2 -->

Three late answers from Okada Riders, and what the saga does with each.

![Three late answers: ok-881, abandoned when attempt 1 timed out, confirms during attempt 2, but cancel-booking:ok-881 was queued at the timeout, so nothing new is queued; ok-905 confirms at 12:15 after the saga was cancelled, and its cancel was queued at 12:13, so again nothing new; ok-990 is accepted for attempt 1 after the saga had moved to attempt 2 with no booking to abandon, so cancel-booking:ok-990 is queued now; the rule sits above every state: an unused booking that is accepted or confirmed gets cancelled](../../../images/fa-saga-late.svg)

## Step 4: the point of no return
<!-- bite: 1c831c80-3a57-482a-ac4b-da652c8ce807 -->

Not every step can be undone. Once the rider has picked up the food:

1. The food has left the kitchen. Portions can't go back in the pot.
2. Okada Riders charges for the trip, whatever happens next.
3. Ada will, very probably, get her food.

So **picked-up is the pivot**. Before it, any failure is handled backwards: compensate. After it, the saga only goes forward: if the rider crashes his okada or the food never arrives, there's no automatic undo; a person sorts it out, perhaps with a staff refund from Payments 4. `decide` has no failure branches after `picked-up` on purpose.

**Where can Ada cancel?** That's a product decision, written into `DECISIONS.md`, and it sets where compensation is allowed:

1. In **booking**: yes. Nothing is cooked; everything can be undone. `CustomerCancelled` → compensate.
2. In **booked**: no. The kitchen is cooking for a rider who's on the way. `POST /orders/{id}/cancel` answers `409 too-late-to-cancel` with "Please call Mama on 0803 …", so a person decides.
3. After **picked-up**: no, for the reasons above.

The cancel route — `POST /orders/{order_id}/cancel`, owner-or-404 via the orders service, one operation per mount — takes the contract pin 119 → **122** on regeneration.

## Step 4 (continued): states other code respects
<!-- bite: b2480a17-48bf-49a6-98e0-9fdd6bd6fdbe -->

While the saga is booking, order 42 is `awaiting-rider`. That status is a **semantic lock**: not a database lock, but a state every other part of the API agrees to respect.

1. **Editing the order** (Transactions and Isolation 1's `PATCH /orders/{id}`) only works on `pending` orders, so it's refused while awaiting a rider. Changing the quantity mid-saga would make the refund amount wrong.
2. **The kitchen's "ready" button** only moves `pending` to `ready`, so nobody can mark an order ready that isn't being cooked.
3. **The kitchen screen** shows `awaiting-rider` orders in a grey "waiting for a rider" column, not in the cooking list.
4. **Ada's app** shows "Finding a rider…", and a Cancel button only while it's in `booking`.

Every "only from this state" update in part 1 and here is how the semantic lock is enforced: each one names the state it's allowed to move from, so code that doesn't know about the saga still can't step on it.

## Step 5: watching sagas
<!-- bite: fa3ad57f-68ad-42d4-8046-9a86b11cade1 -->

A saga that stops halfway is the worst kind of failure: nothing errors, Ada just waits. Three things to watch:

1. **A staff view of stuck sagas** (`state = 'compensating'`, with each saga's log). It arrives properly with Observability's admin work; for now the same answer is a `psql` query joining `delivery_sagas` to their logs — honest scoping beats a half-built admin surface in a saga lesson.
2. **An alert** when any saga has been `compensating` for over 30 minutes (a compensation is stuck), or `booking` more than 2 minutes past its deadline (the sweep isn't running).
3. **A count of cancellations a day, by reason.** If `no-rider` cancellations climb, that's not a bug; it's a conversation with Okada Riders, or a reason to hire Mama's own riders. Observability 2 turns all three into metrics.

## Step 6: testing every path — tables, then simulation
<!-- bite: 77fd1db7-c3f8-4e16-9d7c-7ab89d8caf25 -->

Because `decide` is pure, its tests are tables:

```python
CASES = [
    ("reject on attempt 1 tries again",
     Saga(id="s1", order_id=42, state="booking", attempt=1, booking_id="ok-881"),
     BookingRejected(attempt=1, booking_id="ok-881", reason="no-riders"),
     Decision("booking", {"attempt": 2, "booking_id": None, "deadline_minutes": 10},
              [CancelBooking("ok-881"), RequestBooking(2)])),
    ("old deadline is ignored",
     Saga(id="s1", order_id=42, state="booking", attempt=2),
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

A rule that fails prints the sequence that broke it, which becomes a new row in the table. Our diagram script runs exactly this simulation (4,000 random sequences) against the shared model before drawing anything — it is not a claim, it is a run.

This isn't a made-up benefit. When the simulation was first run for this lesson (in the subject that designed it), the stray-booking rule lived inside `failures` and `after_the_end`, the two places it seemed to belong. Rule 3 failed within seconds, with a sequence like this: attempt 1 timed out; attempt 2 was confirmed, so the saga was `booked`; then attempt 1's slow booking was confirmed too. `booked` had no rule for strangers, so the event was ignored, and a second rider would have come for one plate of jollof. That's why the rule now sits above the `switch` — in Python, at the top of `decide` before the state branches — for every state. (The Python `decide` above still shows part 1's shape; part 2's first edit is moving that rule up, and the simulation test is what keeps it there.)

## The Python in this lesson
<!-- bite: 65800ed8-bb45-4871-8184-9cd51e279053 -->

1. **`isinstance(e, BookingRejected)` narrowing**: after the check, Pydantic's union member is typed for the branch — `e.attempt` and `e.reason` are known without casts or dict lookups.
2. **`{"booking_id": None}` in `set`**: present-`None` clears (part 1's convention, exercised by the attempt-2 transition). Absent keys leave fields alone.
3. **`[*abandon, RequestBooking(...)]`**: list unpacking puts the maybe-empty abandon list first — the conditional-cancel idiom without an if-statement.
4. **A sweep that re-derives events from rows**: `DeadlinePassed(attempt=row.attempt)` is *constructed* from the row, so a late sweep for attempt 1 is ignored by the same attempt check as any other stale event. Idempotence by construction, not by sweep bookkeeping.
5. **Random-sequence simulation with `random.Random(seed)`**: seeded, so a failure reproduces exactly; the failing sequence is printed and becomes a table case.

## Your project so far
<!-- bite: 7b449289-2eea-400e-9905-13c69cf59389 -->

```text
mama-put/
├── DECISIONS.md                          ← where a customer can cancel; picked-up is the pivot
├── contracts/events.py                   ← OrderCancelledV1 { order_id, customer_id, reason }
├── openapi.json                          ← regenerated: 122 operations (cancel route x3)
└── api/
    ├── migrations/
    │   └── 023_saga_refunds.sql          ← NEW: one automatic refund per payment (no-rider / customer-cancelled)
    └── app/delivery/
        ├── decide.py                     ← failures, compensate, after_the_end, stray rule on top
        ├── commands.py                   ← cancel-booking, release-order, refund-payment; compensations retry forever
        ├── deadlines.py                  ← NEW: the 30-second sweep as a scheduled processor
        ├── decide_test.py                ← NEW: the table
        └── decide_sim_test.py            ← NEW: random sequences, four rules
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: aabade81-3985-47e7-8778-f022861d3438 -->

1. **Waiting for an answer that never comes.** Every step that waits on someone else needs a deadline, and something that notices when it passes.
2. **A deadline that doesn't say which attempt it's for.** A late sweep kills the attempt that's still running.
3. **Forgetting the booking you abandoned.** It says yes later, and a rider arrives for refunded food. The stray rule sits above every state.
4. **Compensations that give up.** The saga says cancelled while the money says paid. Backoff capped, alert after an hour, but never stop.
5. **Compensating after the pivot.** You can't un-deliver food. After picked-up, go forward with a person.
6. **A saga's record changed by code that doesn't know about it.** Use states as semantic locks, and "only from this state" updates.

## Check your understanding
<!-- bite: 5088ec94-f43f-4b5a-b3ba-cc47751eaa7c -->

Try each one before you open the answer.

1. <!-- q: mcq id="13e237c2" -->
   `MAX_ATTEMPTS` is 2 and each attempt has 10 minutes. Attempt 1 is rejected after 3 minutes, and attempt 2 never gets an answer. Roughly how long after paying does the saga start compensating, if the sweep runs every 30 seconds?

   - [x] About 13 minutes, plus up to 30 seconds
   - [ ] About 10 minutes
   - [ ] About 20 minutes, plus up to 30 seconds
   - [ ] About 23 minutes

   <details><summary>Answer</summary>

   About 13 minutes, plus up to 30 seconds. Attempt 2 starts at 3 minutes with its own 10-minute window, so its deadline is at 13 minutes, and the sweep notices it within 30 seconds. 20 minutes would only be reached if both attempts ran their full windows.

   </details>

2. <!-- q: mcq id="55707b95" -->
   A saga is on attempt 2. The sweep, running late, sends `DeadlinePassed(attempt=1)`. What does `decide` do?

   - [x] Ignores it
   - [ ] Starts attempt 3
   - [ ] Compensates
   - [ ] Cancels attempt 2's booking

   <details><summary>Answer</summary>

   It ignores it, because `e.attempt` (1) doesn't match `s.attempt` (2) — logged as ignored, nothing queued. Attempt 1's deadline already did its work when attempt 2 started.

   </details>

3. <!-- q: open id="578fa850" -->
   Why does `compensate` cancel the booking first and tell Ada last?

   <details><summary>Answer</summary>

   Reverse order of doing: the booking was the last step taken, so it's undone first; portions next; the refund after; and the message to Ada last, when it's true ("your money is on its way back") rather than a promise that might still fail.

   </details>

4. <!-- q: open id="755b1bb7" -->
   Attempt 2 is confirmed and the saga is `booked`. Then attempt 1's slow call finally gets accepted as `ok-990`. What happens, and which rule produces it?

   <details><summary>Answer</summary>

   `CancelBooking("ok-990")` is queued, state unchanged. The stray-booking rule above every state: attempt 1 ≠ current attempt, so this isn't our booking; an unused confirmed/accepted booking is cancelled wherever it surfaces. `booked` alone would have ignored it — exactly the simulation-found hole.

   </details>

5. <!-- q: exact id="f790de6d" answer="4000" accept="4,000" -->
   The simulation runs how many random event sequences against the shared model in the diagram script?

   <details><summary>Answer</summary>

   4,000 sequences (seeded, so failures reproduce). Rules asserted every time: never both start-cooking and release-order, refund at most once, and every confirmed booking is active/picked-up or has a cancel queued.

   </details>

## Practice
<!-- bite: 6888559b-ac72-4472-b301-6fbea6b2b4bb -->

1. Add `failures`, `compensate`, `after_the_end`, the stray rule on top, the three compensation commands, the sweep, migration 023, and the cancel route.
2. Write the decide table, then the simulation. Run the simulation *before* moving the stray rule up, in a scratch copy, and watch rule 3 fail — then move it and watch it pass.

**Done when** Ada's bad Friday walks exactly as diagrammed (refund row exists once, portions back, order `cancelled`, one `order.cancelled` event); a late `ok-990` gets cancelled and never cooks; compensations survive a killed worker mid-undo; and `POST /orders/{id}/cancel` in `booked` answers `409 too-late-to-cancel`.

## Before moving on
<!-- bite: b66dec22-dbcd-42f4-b0e4-f808a4fc615d -->

Failures now have a second attempt, a deadline noticed by a sweep, compensations that retry forever in reverse, and a rule that disarms every late "yes" — with picked-up as the honest point of no return.

One screen still hurts: the kitchen tablet, which joins five tables to draw one card, on every reconnect, at lunchtime. The saga changed the write side of orders; the read side is next.

**Next:** [[backend/frameworks/fastapi/07-more-than-one-service/073-cqrs-1|CQRS 1: A Board Shaped for the Kitchen]]. A read model filled from events, where newer versions win.

## Related
<!-- bite: c649ab3b-2304-4326-b355-1f0199071d8e -->

- [[backend/frameworks/fastapi/07-more-than-one-service/071-sagas-1|Previous: Sagas 1]]
- [[backend/frameworks/fastapi/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]] — refund states the compensation hands off to
- [[backend/frameworks/fastapi/05-what-real-products-need/039-background-jobs-1|Background Jobs 1]] — claimed rows the commands reuse

## About this lesson
<!-- bite: 9b27b8e4-1b6d-40b3-8a2d-117ff8de8462 -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/072-sagas-2|Sagas 2]] in FastAPI/Pydantic/asyncpg idiom, and not run. Adaptations pinned: `failures` gives attempt 2 its own 10-minute window (attempt-carrying events; a late sweep for attempt 1 is ignored by the attempt check, and the 30-second sweep is a scheduled processor constructing `DeadlinePassed` from rows); compensations queue in reverse (cancel booking → release order with portions returned in one conditional-UPDATE transaction → refund via Payments 4 with a migration-023 partial unique index over the new saga reasons → publish `order.cancelled`), retry forever with backoff capped at 10 minutes and an hour-alert, and `refund-payment` hands off to Payments 4's own states; the **stray-booking rule sits above every state in `decide`** — the simulation-found hole (asserted over 4,000 seeded random sequences in the diagram script from the shared Express model: never both start-cooking and release-order, refund at most once, every confirmed booking active/picked or cancelled); `picked-up` is the pivot, customer cancel only in `booking` (`409 too-late-to-cancel` after), and `awaiting-rider` is taught as a semantic lock other code respects via from-state guards. The cancel route (×3 mounts) takes the contract pin 119 → 122, stated in-lesson. Live-check risks: Pydantic union narrowing performance in table tests, sweep/claim contention with the command runner, refund-reason `CHECK` widening in migration 023, and simulation coverage of `compensated` only-from-compensating sequences.
- **Level:** Advanced. Lesson 72, part 2 of 2 on sagas, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers second attempts with attempt-carrying deadlines, the deadline sweep, reverse-order compensations that never give up, the stray-booking rule above the state machine (found by simulation), picked-up as pivot, semantic locks, and testing every path with tables plus 4,000-sequence simulation.
