---
id: 32bf163d-e9c0-4641-848a-ac2cf33ad591
---

# Sagas 2: When No Rider Comes

**Compensating means undoing a step's effect with a new action, because the step really happened and can't be rolled back.**

## Before you start
<!-- bite: cb6fe209-1e0c-4669-bb5d-16ec4eaf285e -->

You should have the delivery saga from [[backend/frameworks/express/07-more-than-one-service/071-sagas-1|Sagas 1]]: `decide`, `applyEvent`, the command runner, and Okada Riders' webhooks.

After this lesson you will be able to:

1. Handle a rejection and a missed deadline with a second attempt, and give up cleanly after it.
2. Write compensations that undo each step, are safe to repeat, and never stop trying.
3. Deal with events that arrive late, after the saga has moved on.
4. Choose the point of no return, and use states other code must respect while a saga runs.

## What compensating means
<!-- bite: 7a21caa3-e665-4613-9552-27c6f1b00145 -->

It's 12:03 on a Friday and Okada Riders says it has no riders. Ada has paid ₦4,500, her two plates are counted against the kitchen's limit, and she's watching "Finding a rider…". What happens next, and how do you make sure every bit of it is undone, even if the server dies halfway through undoing it? **Cancelling a booking, putting portions back and refunding a payment are compensations: each leaves a record that the step happened and was undone.** A rollback pretends something never happened. A compensation admits it did, and puts things right.

This is part 2 of 2 on sagas. Part 1 built the saga and its happy path. This part gives `decide` its failure branches, writes the compensations, handles late news, and decides where undoing stops being possible.

## Where we stopped
<!-- bite: d226495e-770b-4604-b13c-8913c5e77310 -->

Part 1's `decide` handled the happy path and passed everything else in `booking` to `failures(s, e)`, and everything in `compensating` and `cancelled` to `afterTheEnd(s, e)`. Both were left for now. Here's what they have to cover:

1. Okada Riders says **no riders** (`booking.rejected`).
2. Okada Riders **never answers**, and the 10-minute window passes.
3. Ada **cancels** while we're still looking.
4. A confirmation arrives **after** we've moved on: for an old attempt, or after we've cancelled.

And the rule from Mama: two attempts, about 20 minutes in all, then cancel and refund.

## Terms used in this lesson
<!-- bite: d7eeda95-656a-47d6-84e4-c3816f30e3df -->

1. **Pivot step**: This is the step after which a saga can't be undone, only finished. For a delivery, it's the rider picking up the food.
2. **Backward recovery**: This is undoing the steps done so far with compensations. Used before the pivot.
3. **Forward recovery**: This is pushing on to finish, often with a person's help, because undoing is no longer possible. Used after the pivot.
4. **Semantic lock**: This is a state on a record, like `awaiting-rider`, that tells other code "a saga is working on this; don't change it the usual way".
5. **Stale event**: This is an event about something the saga has already moved past, such as a confirmation for an abandoned booking.

## Step 1: a second attempt
<!-- bite: 73efaecc-bd1a-4209-b3c2-1f8c52029484 -->

`failures` in `decide.ts`:

```ts
function failures(s: Saga, e: SagaEvent): Decision {
  const thisAttemptFailed =
    (e.type === "booking-rejected" && e.attempt === s.attempt) ||
    (e.type === "deadline-passed" && e.attempt === s.attempt);

  if (thisAttemptFailed) {
    const abandon: Command[] = s.bookingId ? [{ kind: "cancel-booking", bookingId: s.bookingId }] : [];
    if (s.attempt < MAX_ATTEMPTS) {
      return {
        state: "booking",
        set: { attempt: s.attempt + 1, bookingId: null, deadlineMinutes: WINDOW_MINUTES },
        commands: [...abandon, { kind: "request-booking", attempt: s.attempt + 1 }],
      };
    }
    return compensate(s, e.type === "deadline-passed" ? "no-answer" : "no-rider");
  }

  if (e.type === "customer-cancelled") return compensate(s, "customer-cancelled");
  return { state: s.state, commands: [], ignored: true };
}
```

Three things to notice:

1. **A timeout cancels the booking it abandons.** If attempt 1 never answered, it might still say yes later. Cancelling it now (Okada Riders lets us cancel any booking before pickup) means a rider doesn't arrive for food that's been given to someone else.
2. **`deadline-passed` carries its attempt.** A deadline sweep that runs late for attempt 1, after attempt 2 has started, doesn't match `s.attempt`, so it's ignored instead of killing attempt 2.
3. **`deadlineMinutes`, not a time.** `decide` never reads the clock. `saveState` turns it into `deadline_at = now() + 10 minutes`, using the database's clock, like Background Jobs and Queues 3's scheduler.

## Step 1: the deadline sweep
<!-- bite: 5caa8f3e-b81d-4282-90f4-2868a86c8ab7 -->

Nothing happens when nothing happens, so someone has to notice the silence. A maintenance job every 30 seconds (Background Jobs and Queues 1's queue):

```ts
const { rows } = await pool.query<{ id: string; attempt: number }>(
  "SELECT id, attempt FROM delivery_sagas WHERE state = 'booking' AND deadline_at < now() LIMIT 100",
);
for (const r of rows) await applyEvent(pool, r.id, { type: "deadline-passed", attempt: r.attempt });
```

The sweep can find the same saga twice (two workers, or a slow run). That's fine: `applyEvent` locks the row, and the second `deadline-passed` for attempt 1 arrives when the saga is already on attempt 2, so it's ignored. With a 30-second sweep, a deadline is noticed at most about 30 seconds late.

## Seeing Ada's bad Friday
<!-- bite: 56dc9d0e-a0bd-4216-a1f2-f6a3284f5348 -->

Every event in her saga, from paying to her refund.

![Ada pays at 12:00 and attempt 1 is requested; Okada Riders accepts it as ok-881; at 12:03 they reject it with no riders, so attempt 2 is requested with a deadline of 12:13; it is accepted as ok-905 and then nothing comes; the sweep at about 12:13 finds the deadline passed on the last attempt, so the saga moves to compensating and queues cancel ok-905, release the order, refund the payment and publish order.cancelled; when all four are done, compensated moves it to cancelled](../../../images/ex-saga-timeout.svg)

## Step 2: undoing, in reverse
<!-- bite: 95f5a657-64a4-4790-b958-a8fa4be32fc9 -->

`compensate` decides what to undo. It doesn't do it; it queues commands:

```ts
function compensate(s: Saga, failure: string): Decision {
  const commands: Command[] = [];
  if (s.bookingId) commands.push({ kind: "cancel-booking", bookingId: s.bookingId });
  commands.push({ kind: "release-order" }, { kind: "refund-payment" },
                { kind: "publish", type: "order.cancelled" });
  return { state: "compensating", set: { failure, bookingId: null }, commands };
}
```

The order is the reverse of how things were done: the booking was the last step, so it's cancelled first; the plates and portions were taken at ordering, so they're released next; the money came before all of that, so it's refunded after; and Ada is told last, when there's something true to tell her.

Each compensation command, in `commands.ts`:

1. **`cancel-booking`** calls `okada.cancel(bookingId)`. A `404` or `409 already-cancelled` counts as success: the goal is "this booking isn't active", and it isn't.
2. **`release-order`** puts the portions back and frees the plates, in one transaction, and only from `awaiting-rider`:

   ```sql
   WITH cancelled AS (
     UPDATE orders SET status = 'cancelled' WHERE id = $1 AND status = 'awaiting-rider'
     RETURNING dish_id, quantity
   )
   UPDATE dishes d SET portions_left = d.portions_left + c.quantity
     FROM cancelled c WHERE d.id = c.dish_id
   ```

   Run twice, the second finds no `awaiting-rider` order and changes nothing. The plates free themselves: Transactions and Isolation 2's 30-plate count adds up `awaiting-rider` and `pending` orders, never `cancelled` ones.
3. **`refund-payment`** inserts a `refunds` row for the full amount with reason `no-rider` (or `customer-cancelled`), with `ON CONFLICT DO NOTHING` on a new unique index `(payment_id) WHERE reason IN ('no-rider', 'customer-cancelled')`, then calls Payments 4's `requestRefund`. From there, Payments 4 owns it: sending to Paystack, its states, the ledger movement, and what happens if Paystack says no.
4. **`publish order.cancelled`** writes the event with a `reason`, and notifications plans an urgent message from a new `order-cancelled` template: "Sorry, we couldn't find a rider for order 42. Your ₦4,500 is on its way back to you."

When every compensation command for the saga is `done`, the runner applies `{ type: "compensated" }`, and the saga moves to `cancelled`.

## Step 2: compensations don't give up
<!-- bite: 6c2133af-ba67-4496-9dd4-30b5d8af90bb -->

A normal command that keeps failing could, in principle, be given up on. A compensation can't. If `refund-payment` stopped trying after 5 failures, Ada would have paid for food she never got, and the saga would say "cancelled" while the money said otherwise.

So compensation commands retry **forever**, with backoff capped at 10 minutes, and after an hour of failing they raise an alert for a person. "Forever" sounds alarming, but look at what each one is: a cancel that treats "already cancelled" as success, an update that only works from one state, an insert guarded by a unique index. None of them can do harm by being repeated; the only risk is that they keep failing, and that's what the alert is for.

The refund is the one step that hands off rather than finishing: the command is `done` once the refund row exists and Payments 4 has been asked. Whether Paystack pays it out is Payments 4's job, with its own states and its own reconciliation every morning. The saga doesn't do another service's work twice.

## Step 3: news that arrives late
<!-- bite: efea2090-d24c-4895-b2b1-1a82155b1ca8 -->

The last piece, `afterTheEnd`, handles events for sagas that have already given up:

```ts
function afterTheEnd(s: Saga, e: SagaEvent): Decision {
  if (s.state === "compensating" && e.type === "compensated")
    return { state: "cancelled", commands: [] };
  return { state: s.state, commands: [], ignored: true };
}
```

And one rule that sits **above** every state, as the first lines of `decide`:

```ts
const LIVE: SagaState[] = ["booking", "booked", "picked-up", "delivered"];

export function decide(s: Saga, e: SagaEvent): Decision {
  if ((e.type === "booking-accepted" || e.type === "booking-confirmed") && !isOurBooking(s, e))
    return { state: s.state, commands: [{ kind: "cancel-booking", bookingId: e.bookingId }] };
  switch (s.state) {
    // ... part 1's cases, unchanged
  }
}

function isOurBooking(s: Saga, e: { attempt: number; bookingId: string }) {
  return LIVE.includes(s.state) && e.attempt === s.attempt && (s.bookingId === null || s.bookingId === e.bookingId);
}
```

One rule covers every late "yes", in every state: **if a booking we aren't using is accepted or confirmed, make sure it's cancelled.** "Ours" means the saga is still alive, the attempt matches, and the booking id matches (or we haven't heard one yet). The `step_key` for a cancel is `cancel-booking:<bookingId>`, so if that booking's cancel was already queued (as `ok-905`'s was at 12:13), nothing new is queued; the log shows the late event, and that's all. If it's a booking we never cancelled, a cancel goes out now.

How can there be a booking we never cancelled? Attempt 1's call to Okada Riders was slow: the deadline passed while the runner was still retrying it, so the saga moved to attempt 2 with no booking id to abandon. Then the call finally succeeded, and `booking-accepted` arrived for attempt 1, with a real booking, `ok-990`. That booking exists at Okada Riders, so it must be cancelled.

Without this rule, a confirmation at 12:15 would bring a rider to Mama's door for food that was refunded two minutes earlier. Okada Riders would charge for the trip, and the rider would be annoyed with Mama, not with our code.

## Seeing a late "yes"
<!-- bite: 90c92116-9e1e-435d-8acc-f6090f57e609 -->

Three late answers from Okada Riders, and what the saga does with each.

![Three late answers: ok-881, abandoned when attempt 1 timed out, confirms during attempt 2, but cancel-booking:ok-881 was queued at the timeout, so nothing new is queued; ok-905 confirms at 12:15 after the saga was cancelled, and its cancel was queued at 12:13, so again nothing new; ok-990 is accepted for attempt 1 after the saga had moved to attempt 2 with no booking to abandon, so cancel-booking:ok-990 is queued now](../../../images/ex-saga-late.svg)

## Step 4: the point of no return
<!-- bite: 3d1654ee-1075-4b9b-a337-b5d1f5e5859f -->

Not every step can be undone. Once the rider has picked up the food:

1. The food has left the kitchen. Portions can't go back in the pot.
2. Okada Riders charges for the trip, whatever happens next.
3. Ada will, very probably, get her food.

So **picked-up is the pivot**. Before it, any failure is handled backwards: compensate. After it, the saga only goes forward: if the rider crashes his okada or the food never arrives, there's no automatic undo; a person sorts it out, perhaps with a staff refund from Payments 4. `decide` has no failure branches after `picked-up` on purpose.

**Where can Ada cancel?** That's a product decision, written into `DECISIONS.md`, and it sets where compensation is allowed:

1. In **booking**: yes. Nothing is cooked; everything can be undone. `customer-cancelled` → compensate.
2. In **booked**: no. The kitchen is cooking for a rider who's on the way. `POST /v2/orders/:id/cancel` answers `409 too-late-to-cancel` with "Please call Mama on 0803 …", so a person decides.
3. After **picked-up**: no, for the reasons above.

## Step 4: states other code respects
<!-- bite: a6d8b7be-5f9e-4f2c-bfca-f2f5185e9575 -->

While the saga is booking, order 42 is `awaiting-rider`. That status is a **semantic lock**: not a database lock, but a state every other part of the API agrees to respect.

1. **Editing the order** (Transactions and Isolation 1's `PATCH /orders/:id`) only works on `pending` orders, so it's refused while awaiting a rider. Changing the quantity mid-saga would make the refund amount wrong.
2. **The kitchen's "ready" button** only moves `pending` to `ready`, so nobody can mark an order ready that isn't being cooked.
3. **The kitchen screen** shows `awaiting-rider` orders in a grey "waiting for a rider" column, not in the cooking list.
4. **Ada's app** shows "Finding a rider…", and a Cancel button only while it's in `booking`.

Every "only from this state" update in part 1 and here is how the semantic lock is enforced: each one names the state it's allowed to move from, so code that doesn't know about the saga still can't step on it.

## Step 5: watching sagas
<!-- bite: e8accce0-edc4-40eb-88c3-c7b7a7ec7c72 -->

A saga that stops halfway is the worst kind of failure: nothing errors, Ada just waits. Three things to watch:

1. **`GET /v2/admin/sagas?state=compensating`** for staff, with each saga's log.
2. **An alert** when any saga has been `compensating` for over 30 minutes (a compensation is stuck), or `booking` more than 2 minutes past its deadline (the sweep isn't running).
3. **A count of cancellations a day, by reason.** If `no-rider` cancellations climb, that's not a bug; it's a conversation with Okada Riders, or a reason to hire Mama's own riders. Observability 2 turns all three into metrics.

## Step 6: testing every path
<!-- bite: da073ebd-77bd-416c-80aa-1badb523b361 -->

Because `decide` is pure, its tests are tables:

```ts
const cases: [string, Saga, SagaEvent, Partial<Decision>][] = [
  ["reject on attempt 1 tries again", saga({ state: "booking", attempt: 1, bookingId: "ok-881" }),
   { type: "booking-rejected", attempt: 1, bookingId: "ok-881", reason: "no-riders" },
   { state: "booking", commands: [{ kind: "cancel-booking", bookingId: "ok-881" }, { kind: "request-booking", attempt: 2 }] }],
  ["old deadline is ignored", saga({ state: "booking", attempt: 2 }),
   { type: "deadline-passed", attempt: 1 }, { state: "booking", ignored: true }],
  // ... every row of the state machine
];
```

Then one more kind of test catches what tables miss: a **simulation**. Generate thousands of random event sequences (confirmations, rejections, deadlines, cancels, repeats, late arrivals, in any order), run each through `decide`, and check rules that must hold for every sequence:

1. The saga ends in `delivered` or `cancelled`, or is still waiting on something that can arrive.
2. `start-cooking` and `release-order` are never both queued for one saga.
3. Every booking id that ever confirmed is either the one picked up, or has a `cancel-booking` queued.
4. `refund-payment` is queued at most once.

A rule that fails prints the sequence that broke it, which becomes a new row in the table.

This isn't a made-up benefit. When the simulation was first run for this lesson, the stray-booking rule lived inside `failures` and `afterTheEnd`, the two places it seemed to belong. Rule 3 failed within seconds, with a sequence like this: attempt 1 timed out; attempt 2 was confirmed, so the saga was `booked`; then attempt 1's slow booking was confirmed too. `booked` had no rule for strangers, so the event was ignored, and a second rider would have come for one plate of jollof. That's why the rule now sits above the `switch`, for every state.

## The TypeScript in this lesson
<!-- bite: c4239ca5-d9ed-4460-8bd5-d6c156b1c5d3 -->

1. **`[...abandon, { kind: "request-booking", attempt: s.attempt + 1 }]`**: spread puts `abandon`'s commands (none or one) first, then the new request.
2. **`const cases: [string, Saga, SagaEvent, Partial<Decision>][]`**: an array of tuples, each a fixed list of four values with their own types.
3. **`e.type === "deadline-passed" ? "no-answer" : "no-rider"`**: inside `if (thisAttemptFailed)`, `e` is one of two types, and the check picks the failure's name.

## Your project so far
<!-- bite: d930844f-2db2-418a-8fd1-4b2e969839f9 -->

```text
mama-put/
├── DECISIONS.md                          ← where a customer can cancel; picked-up is the pivot
├── contracts/events.ts                   ← OrderCancelledV1 { orderId, customerId, reason }
├── api/
│   ├── migrations/
│   │   └── 025_saga_refunds.sql         ← NEW: one automatic refund per payment for no-rider or a cancel
│   └── src/
│       ├── delivery/
│       │   ├── decide.ts                 ← failures, compensate, afterTheEnd
│       │   ├── commands.ts               ← cancel-booking, release-order, refund-payment; compensations retry forever
│       │   ├── deadlines.ts              ← NEW: the 30-second sweep
│       │   ├── decide.test.ts            ← NEW: the table
│       │   └── decide.sim.test.ts        ← NEW: random sequences, four rules
│       ├── orders/                       ← POST /v2/orders/:id/cancel; the plate count includes awaiting-rider
│       └── admin/                        ← GET /v2/admin/sagas
└── notifications/                        ← order-cancelled template (urgent)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 299d1d63-a216-4686-a095-ec187b03c92c -->

1. **Waiting for an answer that never comes.** Every step that waits on someone else needs a deadline, and something that notices when it passes.
2. **A deadline that doesn't say which attempt it's for.** A late sweep kills the attempt that's still running.
3. **Forgetting the booking you abandoned.** It says yes later, and a rider arrives for refunded food.
4. **Compensations that give up.** The saga says cancelled while the money says paid.
5. **Compensating after the pivot.** You can't un-deliver food. After picked-up, go forward with a person.
6. **A saga's record changed by code that doesn't know about it.** Use states as semantic locks, and "only from this state" updates.

## Check your understanding
<!-- bite: 561650d1-5026-42b6-9d89-bd82b42c4f98 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b44683fc" -->
   `MAX_ATTEMPTS` is 2 and each attempt has 10 minutes. Attempt 1 is rejected after 3 minutes, and attempt 2 never gets an answer. Roughly how long after paying does the saga start compensating, if the sweep runs every 30 seconds?

   - [x] About 13 minutes, plus up to 30 seconds
   - [ ] About 10 minutes
   - [ ] About 20 minutes, plus up to 30 seconds
   - [ ] About 23 minutes

   <details><summary>Answer</summary>

   About 13 minutes, plus up to 30 seconds. Attempt 2 starts at 3 minutes with its own 10-minute window, so its deadline is at 13 minutes, and the sweep notices it within 30 seconds. 20 minutes would only be reached if both attempts ran their full windows.

   </details>

2. <!-- q: mcq id="98bc8f30" -->
   A saga is on attempt 2. The sweep, running late, sends `{ type: "deadline-passed", attempt: 1 }`. What does `decide` do?

   - [x] Ignores it
   - [ ] Starts attempt 3
   - [ ] Compensates
   - [ ] Cancels attempt 2's booking

   <details><summary>Answer</summary>

   It ignores it, because `e.attempt` (1) doesn't match `s.attempt` (2). Attempt 1's deadline already did its work when attempt 2 started.

   </details>

3. <!-- q: open id="17c2b8d1" -->
   Why does `compensate` cancel the booking first and tell Ada last?

   <details><summary>Answer</summary>

   Compensations run in the reverse order of the steps: the booking was the last step, so it's undone first, then the plates and portions taken at ordering, then the payment taken before that. Ada is told last, when there's something true to tell her: everything is cancelled and the refund has been asked for.

   </details>

4. <!-- q: open id="b58eed73" -->
   `release-order` runs, puts 2 portions back, and the runner crashes before marking it done. It runs again. What happens to the portions, and why?

   <details><summary>Answer</summary>

   Nothing more happens. The first run moved the order from `awaiting-rider` to `cancelled`; the second run's `UPDATE ... WHERE status = 'awaiting-rider'` finds no row, so the `RETURNING` is empty and no portions are added. The step only works from one state, so it's safe to repeat.

   </details>

5. <!-- q: mcq id="70c4f28b" -->
   The saga is `cancelled`. Okada Riders sends `booking.confirmed` for `ok-905`, whose cancel was queued when the saga started compensating. What is queued?

   - [x] Nothing new: `cancel-booking:ok-905` already exists
   - [ ] A second `cancel-booking:ok-905`
   - [ ] `start-cooking`
   - [ ] `refund-payment`

   <details><summary>Answer</summary>

   Nothing new. `afterTheEnd` asks for `cancel-booking` for `ok-905`, but its step key `cancel-booking:ok-905` is already in `saga_commands`, so `ON CONFLICT DO NOTHING` keeps one. The late event is logged.

   </details>

6. <!-- q: mcq id="ad497b84" -->
   Ada taps Cancel while her order is `booked` and the kitchen is cooking. What does the API do?

   - [x] Answers 409 too-late-to-cancel and asks her to call Mama
   - [ ] Compensates: cancels the rider, releases the order and refunds
   - [ ] Marks the order cancelled but keeps the money
   - [ ] Ignores the tap

   <details><summary>Answer</summary>

   409 `too-late-to-cancel`. `DECISIONS.md` allows cancelling only in `booking`; once the kitchen is cooking for a rider who's on the way, a person decides. After picked-up, the pivot, nothing is undone automatically at all.

   </details>

## Practice
<!-- bite: e9742452-e4d0-49ba-bbc0-2640928d3fa6 -->

1. Write `failures`, `compensate` and `afterTheEnd`, and extend the table test to every arrow in the state machine.
2. Write the deadline sweep, the three compensation commands, and "retry forever, alert after an hour" for compensations.
3. Add `025`, the cancel route with its 409, and the `order-cancelled` template in notifications.
4. Teach the fake Okada Riders to reject, to stay silent, and to confirm late.
5. Write the simulation test with the four rules.

**Done when** with the fake rejecting attempt 1 and staying silent on attempt 2, Ada's order ends `cancelled`, her portions are back, one refund row exists, one cancellation message is planned, and the saga log tells the whole story; a late confirmation queues no second cancel; the simulation passes 10,000 random sequences; and cancelling a `booked` order answers 409.

## Before moving on
<!-- bite: 94138cca-dc35-44ed-8fb8-db95d8486cf8 -->

The delivery saga now fails as carefully as it succeeds: a second try, a deadline that knows its attempt, compensations in reverse that never give up, late news handled, and a clear line after which only people decide.

Look at the kitchen screen while all this is happening, though. To draw one card it now needs the order, the dish's name, the payment, the saga's state, the rider's name and ETA, and whether the order is waiting for a rider. Real-time Updates 1's snapshot query has grown into a join across five tables, run on every connection, at lunchtime, against the same tables that taking orders writes to. The screen wants the data in one shape; the database stores it in another.

**Next:** [[backend/frameworks/express/07-more-than-one-service/073-cqrs-1|CQRS 1: A Board Shaped for the Kitchen]]. A separate read model for the kitchen, kept up to date from events, in order.

## Related
<!-- bite: 8ea6cbf8-8136-4ba1-9e33-04c1f42ad4cd -->

- [[backend/12-microservices/07-sagas-2/index|Sagas 2]]: compensations, pivots and semantic locks, from the start
- [[backend/frameworks/express/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]]: the refunds the saga hands its money back to
- [[backend/frameworks/express/07-more-than-one-service/071-sagas-1|Previous: Sagas 1]]

## About this lesson
<!-- bite: cd6b1fa2-211b-4208-9dc3-b930e36deed4 -->

**Level:** Advanced. Lesson 72, part 2 of 2 on sagas, in [[backend/frameworks/express/index|Express]]. Covers a second attempt after a rejection or a missed deadline, deadlines that carry their attempt, a 30-second deadline sweep, compensations queued in reverse (cancel the booking, release the order, refund, tell the customer) that are safe to repeat and retry forever, cancelling every abandoned booking that confirms late, picked-up as the pivot, where a customer may cancel, `awaiting-rider` as a semantic lock, watching stuck sagas, and table and simulation tests. Added on 2026-12-10 as one of the missing Mama Put steps. Written against `pg` 8 and PostgreSQL 17; not run yet (see the subject's live-run list).
