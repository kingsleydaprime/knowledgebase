---
id: 446edc9b-5475-4cd6-8c4b-bf4f711ffa01
---

# Sagas 2: When No Rider Comes

**Compensating means undoing a step's effect with a new action, because the step really happened and can't be rolled back.**

## Before you start
<!-- bite: 384cfb82-5158-4e89-b10a-d203c8122aa1 -->

You should have the delivery saga from [[backend/frameworks/axum/07-more-than-one-service/078-sagas-1|Sagas 1]]: `decide`, `apply_event`, the command runner, and Okada Riders' webhooks.

After this lesson you will be able to:

1. Handle a rejection and a missed deadline with a second attempt, and give up cleanly after it.
2. Write compensations that undo each step, are safe to repeat, and never stop trying.
3. Deal with events that arrive late, after the saga has moved on.
4. Choose the point of no return, and use states other code must respect while a saga runs.

## What compensating means
<!-- bite: 44b22d5d-2aac-4b32-8319-446b1b20e66c -->

It's 12:03 on a Friday and Okada Riders says it has no riders. Ada has paid ₦4,500, her two plates are counted against the kitchen's limit, and she's watching "Finding a rider…". What happens next, and how do you make sure every bit of it is undone, even if the server dies halfway through undoing it? **Cancelling a booking, putting portions back and refunding a payment are compensations: each leaves a record that the step happened and was undone.** A rollback pretends something never happened. A compensation admits it did, and puts things right.

This is part 2 of 2 on sagas. [[backend/frameworks/axum/07-more-than-one-service/078-sagas-1|Sagas 1]] built the saga and its happy path. This part gives `decide` its failure branches, writes the compensations, handles late news, and decides where undoing stops being possible.

## Where we stopped
<!-- bite: 575974cf-de3b-4971-b153-98ccc9183b8c -->

Sagas 1's `decide` handled the happy path and passed everything else in `booking` to a `failures` function, and everything in `compensating` and `cancelled` to `after_the_end`. Both were left for now. Here's what they have to cover:

1. Okada Riders says **no riders** (`booking.rejected`).
2. Okada Riders **never answers**, and the 10-minute window passes.
3. Ada **cancels** while we're still looking.
4. A confirmation arrives **after** we've moved on: for an old attempt, or after we've cancelled.

And the rule from Mama: two attempts, about 20 minutes in all, then cancel and refund.

## Think of it like this
<!-- bite: 5d2a1e6f-154f-47f5-a378-5d6aabc9ac12 -->

Back to the wedding planner of Sagas 1, now with the bad news the band cannot come and no other band is free. She doesn't pretend the hall and caterer were never booked. She telephones them, one by one, in reverse order of booking — caterer first, then the hall — and asks for her deposits back. The calls are awkward and one of them fails twice before the caterer picks up; she keeps calling, because a cancellation half-done is worse than none.

And if the band does turn up at the gate after she has cancelled everything and paid the deposits back, she does one more thing: she makes sure they go away again, and is not charged for a performance nobody watched.

**Where the picture stops working.** The planner can apologise in person. Our compensations are commands in a table, retried by a loop that cannot tell the difference between "done" and "done, but don't do it again" — so each one must be built to be safe to repeat, and the loop must never give up on them.

## Terms used in this lesson
<!-- bite: 66628258-7888-4636-ab9f-1f5c718cc890 -->

1. **Pivot step**: This is the step after which a saga can't be undone, only finished. For a delivery, it's the rider picking up the food.
2. **Backward recovery**: This is undoing the steps done so far with compensations. Used before the pivot.
3. **Forward recovery**: This is pushing on to finish, often with a person's help, because undoing is no longer possible. Used after the pivot.
4. **Semantic lock**: This is a state on a record, like `awaiting-rider`, that tells other code "a saga is working on this; don't change it the usual way".
5. **Stale event**: This is an event about something the saga has already moved past, such as a confirmation for an abandoned booking.

## Step 1: a second attempt
<!-- bite: 791fae16-561f-4162-b04c-4ddee581302d -->

`failures` in `decide.rs`:

```rust
fn failures(s: &Saga, e: &SagaEvent) -> Decision {
    let this_attempt_failed = match e {
        SagaEvent::BookingRejected { attempt, .. } => *attempt == s.attempt,
        SagaEvent::DeadlinePassed { attempt } => *attempt == s.attempt,
        _ => false,
    };

    if this_attempt_failed {
        let mut commands = match &s.booking_id {
            Some(id) => vec![Command::CancelBooking { booking_id: id.clone() }],
            None => vec![],
        };
        if s.attempt < MAX_ATTEMPTS {
            let mut d = Decision::stay(s.state)
                .set_attempt(s.attempt + 1)
                .set_booking(None)                      // clear: attempt 1's rider is abandoned
                .set_deadline(Some(WINDOW_MINUTES));
            commands.push(Command::RequestBooking { attempt: s.attempt + 1 });
            d.commands = commands;
            return d;
        }
        return compensate(s, if matches!(e, SagaEvent::DeadlinePassed { .. }) { "no-answer" } else { "no-rider" });
    }

    if matches!(e, SagaEvent::CustomerCancelled) {
        return compensate(s, "customer-cancelled");
    }
    Decision::ignored(s.state)
}
```

Three things to notice:

1. **A timeout cancels the booking it abandons.** If attempt 1 never answered, it might still say yes later. Cancelling it now (Okada Riders lets us cancel any booking before pickup) means a rider doesn't arrive for food that's been given to someone else.
2. **`deadline-passed` carries its attempt.** A deadline sweep that runs late for attempt 1, after attempt 2 has started, doesn't match `s.attempt`, so it's ignored instead of killing attempt 2.
3. **`set_deadline_minutes`, not a time.** `decide` never reads the clock. `save_state` turns it into `deadline_at = now() + 10 minutes`, using the database's clock, the way [[backend/frameworks/axum/05-what-real-products-need/046-background-jobs-3|Background Jobs 3]]' timetable does.

## Step 1: the deadline sweep
<!-- bite: 4cce8995-a312-4279-bd8a-83890d24119e -->

Nothing happens when nothing happens, so someone has to notice the silence. A loop in the worker, every 30 seconds, beside the command runner:

```rust
/// Notices attempts nobody answered. Safe to run twice: apply_event locks the saga row,
/// and a second deadline-passed for attempt 1 arrives when the saga is already on attempt 2.
pub async fn sweep(pool: &PgPool, shutdown: impl Future<Output = ()>) {
    tokio::pin!(shutdown);
    loop {
        let due = sqlx::query_as!(
            DueSaga,
            "SELECT id::text AS \"id!\", attempt FROM delivery_sagas
              WHERE state = 'booking' AND deadline_at < now() LIMIT 100")
            .fetch_all(pool).await;
        match due {
            Ok(rows) => for r in rows {
                if let Err(e) = apply_event(pool, &r.id, &SagaEvent::DeadlinePassed { attempt: r.attempt }).await {
                    tracing::warn!(cause = %e, saga = %r.id, "deadline sweep failed for one saga; will retry");
                }
            },
            Err(e) => tracing::warn!(cause = %e, "deadline sweep query failed; will retry"),
        }
        tokio::select! {
            _ = &mut shutdown => return,
            _ = tokio::time::sleep(Duration::from_secs(30)) => {}
        }
    }
}
```

The sweep can find the same saga twice (two workers, or a slow run). That's fine: `apply_event` locks the row, and the second `deadline-passed` for attempt 1 arrives when the saga is already on attempt 2, so it's ignored. With a 30-second sweep, a deadline is noticed at most about 30 seconds late.

## Seeing Ada's bad Friday
<!-- bite: f97e92e8-3d50-4eae-84a3-be30daa11fbf -->

Every event in her saga, from paying to her refund.

![Ada pays at 12:00 and attempt 1 is requested; Okada Riders accepts it as ok-881; at 12:03 they reject it with no riders, so attempt 2 is requested with a deadline of 12:13; it is accepted as ok-905 and then nothing comes; the sweep at about 12:13 finds the deadline passed on the last attempt, so the saga moves to compensating and queues cancel ok-905, release the order, refund the payment and publish order.cancelled; when all four are done, compensated moves it to cancelled](../../../images/ax-saga-timeout.svg)

## Step 2: undoing, in reverse
<!-- bite: bd51ecd0-4edd-48f3-a941-03de0c0285f9 -->

`compensate` decides what to undo. It doesn't do it; it queues commands:

```rust
fn compensate(s: &Saga, failure: &str) -> Decision {
    let mut commands = match &s.booking_id {
        Some(id) => vec![Command::CancelBooking { booking_id: id.clone() }],
        None => vec![],
    };
    commands.push(
        Command::ReleaseOrder,
        Command::RefundPayment,
        Command::Publish { kind: "order.cancelled".into(),
                           payload: serde_json::json!({ "reason": failure }) },
    );
    Decision::stay(SagaState::Compensating)
        .set_failure(Some(failure.to_string()))
        .set_booking(None)
        .with_commands(commands)
}
```

The order is the reverse of how things were done: the booking was the last step, so it's cancelled first; the plates and portions were taken at ordering, so they're released next; the money came before all of that, so it's refunded after; and Ada is told last, when there's something true to tell her.

Each compensation command, in `commands.rs`:

1. **`cancel-booking`** calls `okada.cancel(booking_id)`. A `404` or `409 already-cancelled` counts as success: the goal is "this booking isn't active", and it isn't.
2. **`release-order`** puts the portions back and frees the plates, in one transaction, and only from `awaiting-rider`:

   ```sql
   WITH cancelled AS (
     UPDATE orders SET status = 'cancelled', version = version + 1, updated_at = now()
      WHERE id = $1 AND status = 'awaiting-rider'
     RETURNING dish_id, quantity
   )
   UPDATE dishes d SET portions_left = d.portions_left + c.quantity
     FROM cancelled c WHERE d.id = c.dish_id
   ```

   Run twice, the second finds no `awaiting-rider` order and changes nothing. The plates free themselves: [[backend/frameworks/axum/02-the-core-backend/017-transactions-and-isolation-3|Transactions and Isolation 3]]' 30-plate count adds up `awaiting-rider` and `pending` orders, never `cancelled` ones. (The `version` bump here is for CQRS 1, which reads it; harmless now.)
3. **`refund-payment`** inserts a `refunds` row for the full amount with reason `no-rider` (or `customer-cancelled`), guarded by a new partial unique index, then queues [[backend/frameworks/axum/05-what-real-products-need/047-payments-and-webhooks-4|Payments and Webhooks 4]]' `RequestRefund` job in the same transaction. `migrations/0017c_saga_refunds.sql`:

   ```sql
   CREATE UNIQUE INDEX refunds_saga_idx ON refunds (payment_id)
     WHERE reason IN ('no-rider', 'customer-cancelled');
   ```

   `ON CONFLICT (payment_id) WHERE reason IN ('no-rider', 'customer-cancelled') DO NOTHING` makes the insert safe to repeat, and only a row actually inserted queues the job. From there, Payments 4 owns it: sending to Paystack, its states, the ledger movement, and what happens if Paystack says no.
4. **`publish order.cancelled`** writes the event with a `reason` (a new `OrderCancelledV1` in `contracts`), and notifications plans an urgent message: "Sorry, we couldn't find a rider for order 42. Your ₦4,500 is on its way back to you."

When every compensation command for the saga is `done`, the runner applies `SagaEvent::Compensated`, and the saga moves to `cancelled`.

## Step 2: compensations don't give up
<!-- bite: ee8e5d10-50be-4598-a2fc-d7124908b0da -->

A normal command that keeps failing could, in principle, be given up on. A compensation can't. If `refund-payment` stopped trying after 5 failures, Ada would have paid for food she never got, and the saga would say "cancelled" while the money said otherwise.

So compensation commands retry **forever**, with backoff capped at 10 minutes, and after an hour of failing they raise a `tracing::error!` for a person. "Forever" sounds alarming, but look at what each one is: a cancel that treats "already cancelled" as success, an update that only works from one state, an insert guarded by a unique index. None of them can do harm by being repeated; the only risk is that they keep failing, and that's what the alert is for.

The refund is the one step that hands off rather than finishing: the command is `done` once the refund row exists and Payments 4's job is queued. Whether Paystack pays it out is Payments 4's job, with its own states and its own reconciliation every morning. The saga doesn't do another service's work twice.

## Step 3: news that arrives late
<!-- bite: 70a7122a-fa5b-4fa0-81af-99d3db0317be -->

The last piece, `after_the_end`, handles events for sagas that have already given up:

```rust
fn after_the_end(s: &Saga, e: &SagaEvent) -> Decision {
    if s.state == SagaState::Compensating && matches!(e, SagaEvent::Compensated) {
        return Decision::stay(SagaState::Cancelled);
    }
    Decision::ignored(s.state)
}
```

And one rule that sits **above** every state, as the first lines of `decide`:

```rust
pub fn decide(s: &Saga, e: &SagaEvent) -> Decision {
    if is_stray_booking(s, e) {
        let booking_id = match e {
            SagaEvent::BookingAccepted { booking_id, .. } => booking_id.clone(),
            SagaEvent::BookingConfirmed { booking_id, .. } => booking_id.clone(),
            _ => unreachable!(),
        };
        return Decision::stay(s.state)
            .with_commands(vec![Command::CancelBooking { booking_id }]);
    }
    match s.state { /* ... Sagas 1's arms, unchanged ... */ }
}

fn is_stray_booking(s: &Saga, e: &SagaEvent) -> bool {
    // "Ours" means: the saga is still alive, the attempt matches, and the booking id
    // matches (or we haven't heard one yet).
    let ours = matches!(s.state, SagaState::Booking | SagaState::Booked | SagaState::PickedUp | SagaState::Delivered)
        && match e {
            SagaEvent::BookingAccepted { attempt, booking_id } =>
                *attempt == s.attempt && (s.booking_id.is_none() || s.booking_id.as_deref() == Some(booking_id.as_str())),
            SagaEvent::BookingConfirmed { attempt, booking_id, .. } =>
                *attempt == s.attempt && (s.booking_id.is_none() || s.booking_id.as_deref() == Some(booking_id.as_str())),
            _ => false,
        };
    !ours && matches!(e, SagaEvent::BookingAccepted { .. } | SagaEvent::BookingConfirmed { .. })
}
```

One rule covers every late "yes", in every state: **if a booking we aren't using is accepted or confirmed, make sure it's cancelled.** The `step_key` for a cancel is `cancel-booking:<bookingId>`, so if that booking's cancel was already queued (as `ok-905`'s was at 12:13), nothing new is queued; the log shows the late event, and that's all. If it's a booking we never cancelled, a cancel goes out now.

How can there be a booking we never cancelled? Attempt 1's call to Okada Riders was slow: the deadline passed while the runner was still retrying it, so the saga moved to attempt 2 with no booking id to abandon. Then the call finally succeeded, and `booking-accepted` arrived for attempt 1, with a real booking, `ok-990`. That booking exists at Okada Riders, so it must be cancelled.

Without this rule, a confirmation at 12:15 would bring a rider to Mama's door for food that was refunded two minutes earlier. Okada Riders would charge for the trip, and the rider would be annoyed with Mama, not with our code.

## Seeing a late "yes"
<!-- bite: 9d8b5f3d-61da-44db-be5f-ab708be92ab1 -->

Three late answers from Okada Riders, and what the saga does with each.

![Three late answers: ok-881, abandoned when attempt 1 timed out, confirms during attempt 2, but cancel-booking:ok-881 was queued at the timeout, so nothing new is queued; ok-905 confirms at 12:15 after the saga was cancelled, and its cancel was queued at 12:13, so again nothing new; ok-990 is accepted for attempt 1 after the saga had moved to attempt 2 with no booking to abandon, so cancel-booking:ok-990 is queued now](../../../images/ax-saga-late.svg)

## Step 4: the point of no return
<!-- bite: 24d61e24-973c-45d0-9663-8fb1a21727ea -->

Not every step can be undone. Once the rider has picked up the food:

1. The food has left the kitchen. Portions can't go back in the pot.
2. Okada Riders charges for the trip, whatever happens next.
3. Ada will, very probably, get her food.

So **picked-up is the pivot**. Before it, any failure is handled backwards: compensate. After it, the saga only goes forward: if the rider crashes his okada or the food never arrives, there's no automatic undo; a person sorts it out, perhaps with a staff refund from Payments 4. `decide` has no failure branches after `picked-up` on purpose.

**Where can Ada cancel?** That's a product decision, written into `DECISIONS.md`, and it sets where compensation is allowed:

1. In **booking**: yes. Nothing is cooked; everything can be undone. `CustomerCancelled` → compensate.
2. In **booked**: no. The kitchen is cooking for a rider who's on the way. `POST /v2/orders/{id}/cancel` answers `409 too-late-to-cancel` with "Please call Mama on 0803 …", so a person decides.
3. After **picked-up**: no, for the reasons above.

## Step 4: states other code respects
<!-- bite: 06f952a8-c5f7-440e-ac0b-10085a397955 -->

While the saga is booking, order 42 is `awaiting-rider`. That status is a **semantic lock**: not a database lock, but a state every other part of the API agrees to respect.

1. **Editing the order** ([[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]]' `PATCH /orders/{id}`) only works on `pending` orders, so it's refused while awaiting a rider. Changing the quantity mid-saga would make the refund amount wrong.
2. **The kitchen's "ready" button** only moves `pending` to `ready` — its allowed-from list comes from `Status::ALL`, which deliberately excludes `awaiting-rider` — so nobody can mark an order ready that isn't being cooked.
3. **The kitchen screen** shows `awaiting-rider` orders in a grey "waiting for a rider" column, not in the cooking list.
4. **Ada's app** shows "Finding a rider…", and a Cancel button only while it's in `booking`.

Every "only from this state" update in Sagas 1 and here is how the semantic lock is enforced: each one names the state it's allowed to move from, so code that doesn't know about the saga still can't step on it.

## Step 5: watching sagas
<!-- bite: 931cb50d-83e6-414d-b2ac-257a86362195 -->

A saga that stops halfway is the worst kind of failure: nothing errors, Ada just waits. Three things to watch:

1. **`GET /v2/admin/sagas?state=compensating`** for staff, with each saga's log — behind a new admin-only policy action, the way Payments 5's reconciliation routes are guarded.
2. **An alert** when any saga has been `compensating` for over 30 minutes (a compensation is stuck), or `booking` more than 2 minutes past its deadline (the sweep isn't running).
3. **A count of cancellations a day, by reason.** If `no-rider` cancellations climb, that's not a bug; it's a conversation with Okada Riders, or a reason to hire Mama's own riders. Observability 2 turns all three into metrics.

## Step 6: testing every path
<!-- bite: 08b508f6-db68-40ca-afe4-8851071fd019 -->

Because `decide` is pure, its tests are tables. In Rust a case is a tuple of (name, saga, event, expected state, expected commands):

```rust
let cases: Vec<(&str, Saga, SagaEvent, Decision)> = vec![
    ("reject on attempt 1 tries again",
     Saga { state: SagaState::Booking, attempt: 1, booking_id: Some("ok-881".into()) },
     SagaEvent::BookingRejected { attempt: 1, booking_id: "ok-881".into(), reason: "no-riders".into() },
     Decision::stay(SagaState::Booking).with_commands(vec![
         Command::CancelBooking { booking_id: "ok-881".into() },
         Command::RequestBooking { attempt: 2 }])),   // attempt 2 picked up by set_attempt
    ("old deadline is ignored",
     Saga { state: SagaState::Booking, attempt: 2, booking_id: None },
     SagaEvent::DeadlinePassed { attempt: 1 },
     Decision::ignored(SagaState::Booking)),
    // ... every row of the state machine
];
```

Then one more kind of test catches what tables miss: a **simulation**. Generate thousands of random event sequences (confirmations, rejections, deadlines, cancels, repeats, late arrivals, in any order), run each through `decide`, and check rules that must hold for every sequence:

1. The saga ends in `delivered` or `cancelled`, or is still waiting on something that can arrive.
2. `start-cooking` and `release-order` are never both queued for one saga.
3. Every booking id that ever confirmed is either the one picked up, or has a `cancel-booking` queued.
4. `refund-payment` is queued at most once.

A rule that fails prints the sequence that broke it, which becomes a new row in the table. The test generates its sequences with a small deterministic generator (an LCG in the test file — no new dependency), 4,000 of them, so a failure is reproducible to the sequence.

This isn't a made-up benefit. When the simulation was first run for Express's version of this lesson, the stray-booking rule lived inside `failures` and `afterTheEnd`, the two places it seemed to belong. Rule 3 failed within seconds, with a sequence like this: attempt 1 timed out; attempt 2 was confirmed, so the saga was `booked`; then attempt 1's slow booking was confirmed too. `booked` had no rule for strangers, so the event was ignored, and a second rider would have come for one plate of jollof. That's why the rule now sits above the `match`, for every state — and why the picture script for this batch re-runs the same 4,000-sequence simulation against the same rules before drawing anything.

## Seeing the simulation
<!-- bite: 796b6f67-f674-4ac2-82ec-a99c365d155c -->

The four rules, checked over 4,000 random sequences through the same `decide`.

![The simulation behind Sagas 2: 4,000 random event sequences of 1 to 12 events in any order through the same pure decide function, checking that every sequence ends delivered, cancelled or still waiting on something that can arrive; that start-cooking and release-order are never both queued; that every confirmed booking is the one picked up or has a cancel queued; and that refund-payment is queued at most once](../../../images/ax-saga-sim.svg)

## The Rust in this lesson
<!-- bite: a93efeb0-e776-4efe-9845-9bc5e3068c90 -->

1. **`match` on the event to read its attempt**: `SagaEvent::BookingRejected { attempt, .. }` binds just the field the rule needs, and `..` says the rest doesn't matter. The `matches!` macro version in `failures` reads the same way.
2. **Builder-style methods on `Decision`**, `.set_attempt(…).set_booking(None).with_commands(…)`: each returns `Self`, so a decision reads as a sentence. `set_booking(None)`-the-clearer is the `Option<Option<String>>` from Sagas 1 doing its one job.
3. **A tuple table for tests**, `Vec<(&str, Saga, SagaEvent, Decision)>`: four values per case with their own types, iterated in one `for` with an `assert_eq!` per field that names the case when it fails.
4. **A loop with a pinned shutdown future in the sweep**: the same `tokio::pin!` + `select!` shape as the relay's run loop — check the deadlines, then sleep, until Ctrl+C.

## Your project so far
<!-- bite: fd8c29e7-f9ab-4291-ad3a-67331dae9ee9 -->

```text
mama-put/
├── DECISIONS.md                          ← where a customer can cancel; picked-up is the pivot
├── contracts/src/events.rs             ← OrderCancelledV1 { orderId, customerId, reason }
├── migrations/
│   └── 0017c_saga_refunds.sql          ← NEW: one automatic refund per payment for no-rider or a cancel
└── src/delivery/
    ├── decide.rs                       ← failures, compensate, after_the_end, the stray-booking rule on top
    ├── commands.rs                     ← cancel-booking, release-order, refund-payment; compensations retry forever
    ├── deadlines.rs                    ← NEW: the 30-second sweep
    ├── decide.rs (tests)               ← NEW: the table, every arrow of the state machine
    └── decide_sim.rs (tests)           ← NEW: 4,000 random sequences, four rules
├── src/orders/                         ← POST /v2/orders/{id}/cancel; the plate count includes awaiting-rider
├── src/admin/                          ← GET /v2/admin/sagas
└── notifications/                      ← order-cancelled message (urgent)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 83dc25c1-ccbb-4aa9-a314-03d23250da71 -->

1. **Waiting for an answer that never comes.** Every step that waits on someone else needs a deadline, and something that notices when it passes.
2. **A deadline that doesn't say which attempt it's for.** A late sweep kills the attempt that's still running.
3. **Forgetting the booking you abandoned.** It says yes later, and a rider arrives for refunded food.
4. **Compensations that give up.** The saga says cancelled while the money says paid.
5. **Compensating after the pivot.** You can't un-deliver food. After picked-up, go forward with a person.
6. **A saga's record changed by code that doesn't know about it.** Use states as semantic locks, and "only from this state" updates.

## Check your understanding
<!-- bite: 4518db5f-4040-437f-8300-4100437d6409 -->

Try each one before you open the answer.

1. <!-- q: mcq id="af795232" -->
   `MAX_ATTEMPTS` is 2 and each attempt has 10 minutes. Attempt 1 is rejected after 3 minutes, and attempt 2 never gets an answer. Roughly how long after paying does the saga start compensating, if the sweep runs every 30 seconds?

   - [x] About 13 minutes, plus up to 30 seconds
   - [ ] About 10 minutes
   - [ ] About 20 minutes, plus up to 30 seconds
   - [ ] About 23 minutes

   <details><summary>Answer</summary>

   About 13 minutes, plus up to 30 seconds. Attempt 2 starts at 3 minutes with its own 10-minute window, so its deadline is at 13 minutes, and the sweep notices it within 30 seconds. 20 minutes would only be reached if both attempts ran their full windows.

   </details>

2. <!-- q: mcq id="4631fa8e" -->
   A saga is on attempt 2. The sweep, running late, sends `DeadlinePassed { attempt: 1 }`. What does `decide` do?

   - [x] Ignores it
   - [ ] Starts attempt 3
   - [ ] Compensates
   - [ ] Cancels attempt 2's booking

   <details><summary>Answer</summary>

   It ignores it, because `e.attempt` (1) doesn't match `s.attempt` (2). Attempt 1's deadline already did its work when attempt 2 started.

   </details>

3. <!-- q: open id="b6f21ec7" -->
   Why does `compensate` cancel the booking first and tell Ada last?

   <details><summary>Answer</summary>

   Compensations run in the reverse order of the steps: the booking was the last step, so it's undone first, then the plates and portions taken at ordering, then the payment taken before that. Ada is told last, when there's something true to tell her: everything is cancelled and the refund has been asked for.

   </details>

4. <!-- q: open id="c0b56572" -->
   `release-order` runs, puts 2 portions back, and the runner crashes before marking it done. It runs again. What happens to the portions, and why?

   <details><summary>Answer</summary>

   Nothing more happens. The first run moved the order from `awaiting-rider` to `cancelled`; the second run's `UPDATE … WHERE status = 'awaiting-rider'` finds no row, so no portions are added. The step only works from one state, so it's safe to repeat.

   </details>

5. <!-- q: mcq id="f120a8eb" -->
   The saga is `cancelled`. Okada Riders sends `BookingConfirmed` for `ok-905`, whose cancel was queued when the saga started compensating. What is queued?

   - [x] Nothing new: `cancel-booking:ok-905` already exists
   - [ ] A second `cancel-booking:ok-905`
   - [ ] `start-cooking`
   - [ ] `refund-payment`

   <details><summary>Answer</summary>

   Nothing new. The stray-booking rule asks for `cancel-booking` for `ok-905`, but its step key `cancel-booking:ok-905` is already in `saga_commands`, so `ON CONFLICT DO NOTHING` keeps one. The late event is logged.

   </details>

6. <!-- q: mcq id="8b32ba38" -->
   Ada taps Cancel while her order is `booked` and the kitchen is cooking. What does the API do?

   - [x] Answers 409 too-late-to-cancel and asks her to call Mama
   - [ ] Compensates: cancels the rider, releases the order and refunds
   - [ ] Marks the order cancelled but keeps the money
   - [ ] Ignores the tap

   <details><summary>Answer</summary>

   409 `too-late-to-cancel`. `DECISIONS.md` allows cancelling only in `booking`; once the kitchen is cooking for a rider who's on the way, a person decides. After picked-up, the pivot, nothing is undone automatically at all.

   </details>

## Practice
<!-- bite: 5cf28255-6213-4e2a-9774-75ea716240d3 -->

1. Write `failures`, `compensate` and `after_the_end` (with the stray-booking rule on top of `decide`), and extend the table test to every arrow in the state machine.
2. Write the deadline sweep, the three compensation commands, and "retry forever, alert after an hour" for compensations.
3. Add `0017c`, the cancel route with its 409, and the `order-cancelled` message in notifications.
4. Teach the fake Okada Riders to reject, to stay silent, and to confirm late.
5. Write the simulation test with the four rules.

**Done when** with the fake rejecting attempt 1 and staying silent on attempt 2, Ada's order ends `cancelled`, her portions are back, one refund row exists, one cancellation message is planned, and the saga log tells the whole story; a late confirmation queues no second cancel; the simulation passes 4,000 random sequences; and cancelling a `booked` order answers 409.

## Before moving on
<!-- bite: afd218b2-abfa-45c7-a613-0f33dc4a105b -->

The delivery saga now fails as carefully as it succeeds: a second try, a deadline that knows its attempt, compensations in reverse that never give up, late news handled, and a clear line after which only people decide.

Look at the kitchen screen while all this is happening, though. To draw one card it now needs the order, the dish's name, the payment, the saga's state, the rider's name and ETA, and whether the order is waiting for a rider. [[backend/frameworks/axum/05-what-real-products-need/053-real-time-1|Real-time Updates 1]]' snapshot query has grown into a join across five tables, run on every connection, at lunchtime, against the same tables that taking orders writes to. The screen wants the data in one shape; the database stores it in another.

**Next:** [[backend/frameworks/axum/07-more-than-one-service/080-cqrs-1|CQRS 1: A Board Shaped for the Kitchen]]. A separate read model for the kitchen, kept up to date from events, in order.

## Related
<!-- bite: 3fef4809-e395-40d7-ad24-5d7958453486 -->

- [[backend/12-microservices/07-sagas-2/index|Sagas 2]]: compensations, pivots and semantic locks, from the start
- [[backend/frameworks/axum/05-what-real-products-need/047-payments-and-webhooks-4|Payments and Webhooks 4]]: the refunds the saga hands its money back to
- [[backend/frameworks/axum/07-more-than-one-service/078-sagas-1|Previous: Sagas 1]]

## About this lesson
<!-- bite: 163fb37e-3f4d-4776-b005-0f22e089f30e -->

- **Not run yet:** written from the [[backend/frameworks/express/07-more-than-one-service/072-sagas-2|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/07-more-than-one-service/078-sagas-1|Sagas 1]] (the refund compensation queues Payments 4's existing apalis `RequestRefund` job instead of a service call; the deadline sweep is a worker loop beside the relay, not a job; `release-order` also bumps the order version CQRS 1 needs; the simulation uses a dependency-free generator so failures reproduce), without running the code. Migration `0017c` sits after `0017b` until the subject's migrations are renumbered together. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 79, part 2 of 2 on sagas, in [[backend/frameworks/axum/index|Axum]]. Covers a second attempt after a rejection or a missed deadline, deadlines that carry their attempt, a 30-second deadline sweep, compensations queued in reverse (cancel the booking, release the order, refund, tell the customer) that are safe to repeat and retry forever, cancelling every abandoned booking that confirms late, picked-up as the pivot, where a customer may cancel, `awaiting-rider` as a semantic lock, watching stuck sagas, and table and simulation tests. Written against sqlx 0.9 and PostgreSQL 18; not run yet.
