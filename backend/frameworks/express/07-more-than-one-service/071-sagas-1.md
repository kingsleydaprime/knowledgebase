---
id: 28d57bea-2af5-48d1-9f2e-83e4fc6d89b4
---

# Sagas 1: Booking a Rider, Step by Step

**A saga is a long piece of work split into steps, each a small transaction of its own, where every step that can be undone has a compensating step that undoes it.**

## Before you start
<!-- bite: 60086c79-bbf0-40c8-87b2-8a83b39d54f9 -->

You should have the gateway from [[backend/frameworks/express/07-more-than-one-service/070-api-gateway|API Gateway]], the safe calls from [[backend/frameworks/express/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2]] (deadlines, retries and the breaker), Payments and Webhooks 2's signed webhooks, and the refunds from [[backend/frameworks/express/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]].

The idea is taught in the core's [[backend/12-microservices/05-distributed-transactions/index|Distributed Transactions]] and [[backend/12-microservices/06-sagas-1/index|Sagas 1]]; these two lessons build Mama Put's.

After this lesson you will be able to:

1. Explain why a flow across services can't be one transaction, and what a saga does instead.
2. Choose between choreography and orchestration, and say why Mama Put orchestrates.
3. Write a saga as a state machine: a table that remembers where it is, and a pure function that decides what happens next.
4. Run its steps as commands that survive crashes, and move it on from a partner's webhooks.

## What a saga is
<!-- bite: 50771e91-9b7a-409c-99d3-044f091c7458 -->

Mama Put starts delivering. After Ada pays, a rider has to be booked with Okada Riders before the kitchen cooks, or the food goes cold waiting. But Okada Riders' system isn't our database. So how do you make "paid, then rider booked, then cooked" happen reliably, when no transaction can cover all of it? **If a later step fails, the saga runs the compensations for the steps already done, in reverse, so the system ends up consistent without ever holding one transaction across everything.** It trades "all or nothing, instantly" for "all, or everything undone, eventually".

This is part 1 of 2 on sagas. This part builds the delivery saga and runs its happy path: paid, rider booked, cooked, picked up, delivered. Part 2 makes it fail, every way it can, and undoes it properly.

## Where we stopped
<!-- bite: 44ec65d1-3f7d-4b1c-ba6b-d0ab6b480307 -->

Until now, Mama Put has been pick-up only: pay, wait for "ready", come and collect. Mama has a new rule for **delivery**:

1. A delivery order is paid for like any other.
2. The kitchen does **not** start cooking it until a rider is booked with Okada Riders. Jollof that waits 40 minutes for a rider is jollof nobody wants.
3. If no rider can be found within about 20 minutes, the order is cancelled, Ada gets all her money back, and she's told why.

That's four systems in one flow: our Postgres (the order, the plates), Okada Riders' booking API, Paystack (a refund, if it fails), and notifications (telling Ada). In Data with PostgreSQL 3 a transaction made "take a portion, write the order" all or nothing. Nothing like that exists across four systems. Okada Riders won't hold a lock in their database while we decide what to do in ours.

## Think of it like this
<!-- bite: 4746a542-4d5e-4757-bb5c-15842cbb9b0c -->

Planning a wedding is a saga.

You book the hall, then the caterer, then the band. Each is its own agreement, paid and confirmed on its own. If the band can't come and no other band is free, you don't pretend the other bookings never happened. You **cancel** them, one by one: call the caterer, call the hall, ask for your deposits back. Some cancellations cost something (the hall keeps ₦20,000). The end state is still clean: no wedding, no bookings, the money accounted for.

And someone keeps a notebook: what's booked, what's confirmed, what's been cancelled. Without it, after a long week, nobody knows whether the caterer was ever told.

**Where the picture stops working.** At a wedding, the planner decides on the day. Our saga is a program that can crash between any two lines, so the notebook isn't a nice extra: it's the only way the saga knows where it is when it starts again.

## Terms used in this lesson
<!-- bite: aa18521d-b364-4281-acf4-08bbb42bb2a6 -->

1. **Saga**: This is a long piece of work split into local transactions, with a compensation for each step that can be undone.
2. **Compensation**: This is a step that undoes an earlier step's effect, such as cancelling a booking or refunding a payment. It's a new action, not a rollback: the earlier step really happened.
3. **Choreography**: This is a saga with no one in charge: each service listens for events and reacts with its own step.
4. **Orchestration**: This is a saga with one coordinator, the orchestrator, that keeps the saga's state and tells each part what to do next.
5. **Command**: This is a request for one step to be done, such as "book a rider for order 42, attempt 1". Splitting Out a Microservice 1 contrasted it with an event.

## Step 1: why not one transaction?
<!-- bite: 65d90723-5a9f-4ea2-8175-40001834f1b2 -->

There are protocols for transactions across systems. The classic one is **two-phase commit**: a coordinator asks every system "can you commit?", each one locks what it changed and says yes, and then the coordinator tells them all to commit. Two reasons it's no use here:

1. **Okada Riders doesn't take part.** Their API books a rider. It doesn't offer "prepare a booking, hold it locked, and wait for my word". Neither does Paystack. Almost no outside API does.
2. **Even inside, it holds locks across the network.** Every system waits, locked, for the slowest one, and if the coordinator dies at the wrong moment they all wait for it to come back. Calling Other Services Safely 1–3 spent three lessons teaching us not to wait on other services. Two-phase commit is waiting, written into the protocol.

So we accept that each step commits on its own, and plan what to do when a later one fails. That's the saga.

## Step 2: choreography or orchestration?
<!-- bite: 0a077519-9452-4a04-baeb-667f0e1a2781 -->

There are two ways to run the steps.

**Choreography**: no one in charge. Payments publishes `order.paid`; a delivery consumer hears it and books a rider, then publishes `rider.booked`; the kitchen hears that and starts cooking; if booking fails, a `rider.unavailable` event makes payments refund and orders cancel. Every service reacts to others' events.

**Orchestration**: one orchestrator owns the saga. It remembers where the saga is, sends each step as a command, hears each answer, and decides the next step, including when to undo.

| | Choreography | Orchestration |
|---|---|---|
| Who knows the whole flow | Nobody: it's spread across every service's handlers | The orchestrator: one function |
| "Where is order 42's delivery?" | Piece it together from events | One row |
| Adding a step | Every service that reacts must change | The orchestrator changes |
| Good for | Short flows of 2 or 3 steps, within a team | Longer flows, outside partners, timeouts, compensations |

Mama Put's flow has an outside partner, a deadline, a retry, and four compensations. In choreography, the rule "after 2 failed attempts, cancel and refund" would live in no particular place. So Mama Put **orchestrates**, in the API's worker, because the API owns orders and payments, the two things the saga changes most.

## Seeing both ways
<!-- bite: f790c3fb-f231-4100-930a-1faefff39ad0 -->

The same delivery flow, run two ways.

![Choreography: order.paid is heard by a delivery consumer which books a rider and publishes rider.booked, which the kitchen hears; failures travel as more events, and no one place holds the flow. Orchestration: the orchestrator in the API worker reads the delivery_sagas row, sends request-booking to Okada Riders, hears booking-confirmed from their webhook, sends start-cooking to the kitchen, and on failure sends the compensations itself](../../../images/ex-saga-styles.svg)

## Step 3: delivery orders
<!-- bite: 10f7e19d-da43-464e-9775-ed5c2ca1e564 -->

First, the data. `api/migrations/023_delivery.sql`:

```sql
ALTER TABLE orders ADD COLUMN fulfilment text NOT NULL DEFAULT 'pickup'
  CHECK (fulfilment IN ('pickup', 'delivery'));
ALTER TABLE orders ADD COLUMN delivery_address text;
ALTER TABLE orders ADD CONSTRAINT delivery_needs_address
  CHECK (fulfilment = 'pickup' OR delivery_address IS NOT NULL);

ALTER TABLE orders DROP CONSTRAINT orders_status_check;
ALTER TABLE orders ADD CONSTRAINT orders_status_check
  CHECK (status IN ('awaiting-rider', 'pending', 'ready', 'collected', 'cancelled'));
```

Two new statuses. **`awaiting-rider`**: paid, plates counted against the kitchen's 30-plate limit, but not to be cooked yet. **`cancelled`**: undone by part 2's compensations.

`POST /v2/orders` takes `{ "fulfilment": "delivery", "deliveryAddress": "..." }`. The address is personal data: it stays in the API's database, goes to Okada Riders in the booking (they need it), and never goes into an event.

## Step 3: the saga's notebook
<!-- bite: 22020c30-a8ef-433e-b18c-1de5209bb24c -->

`024_delivery_sagas.sql`:

```sql
CREATE TABLE delivery_sagas (
  id          uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  order_id    bigint      NOT NULL UNIQUE REFERENCES orders (id),
  state       text        NOT NULL CHECK (state IN
                ('booking', 'booked', 'picked-up', 'delivered', 'compensating', 'cancelled')),
  attempt     integer     NOT NULL DEFAULT 1,
  booking_id  text,                          -- Okada Riders' id for the current attempt
  deadline_at timestamptz,                   -- when the current attempt gives up
  failure     text,                          -- why it's compensating, if it is
  created_at  timestamptz NOT NULL DEFAULT now(),
  updated_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE delivery_saga_log (
  saga_id  uuid        NOT NULL REFERENCES delivery_sagas (id),
  at       timestamptz NOT NULL DEFAULT now(),
  event    jsonb       NOT NULL,             -- what happened
  from_state text NOT NULL, to_state text NOT NULL,
  ignored  boolean     NOT NULL DEFAULT false
);

CREATE TABLE saga_commands (
  id              uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  saga_id         uuid        NOT NULL REFERENCES delivery_sagas (id),
  kind            text        NOT NULL,      -- 'request-booking', 'start-cooking', 'refund-payment', ...
  step_key        text        NOT NULL,      -- 'request-booking:1': one command per step and attempt
  payload         jsonb       NOT NULL DEFAULT '{}',
  status          text        NOT NULL DEFAULT 'queued' CHECK (status IN ('queued', 'done', 'failed')),
  attempts        integer     NOT NULL DEFAULT 0,
  next_attempt_at timestamptz NOT NULL DEFAULT now(),
  last_error      text,
  UNIQUE (saga_id, step_key)
);
```

Three tables, three jobs. `delivery_sagas` is **where we are**: one row per delivery order, `UNIQUE (order_id)` so an order can never have two sagas. `delivery_saga_log` is **how we got here**: every event the saga saw, even ignored ones, which is what support reads when Ada phones. `saga_commands` is **what we still have to do**: steps waiting to run, with retries, the same shape as Payments and Webhooks 3's `webhook_deliveries`.

## Step 4: the saga as a state machine
<!-- bite: 098eebf2-524b-4a4b-a13a-1a4969d194f4 -->

A saga is a **state machine**: it's in one state, an event arrives, and the event decides the next state and what to do. Six states for the delivery:

1. **booking**: asking Okada Riders for a rider (attempt 1 or 2).
2. **booked**: a rider is confirmed. The kitchen cooks.
3. **picked-up**: the rider has the food. There's no going back from here (part 2 explains).
4. **delivered**: done.
5. **compensating**: undoing, after a failure.
6. **cancelled**: undone. Done, the other way.

The happy path is booking → booked → picked-up → delivered. Part 2 adds every other arrow.

## Seeing the state machine
<!-- bite: fde577af-ac44-4242-97b2-4fa542f2ca41 -->

All six states, and the events that move between them.

![The delivery saga's states: booking, with booking-accepted staying in booking; booking-confirmed moves to booked; picked-up moves to picked-up and delivered to delivered; a rejection or a deadline on attempt 1 stays in booking as attempt 2; on attempt 2, or when the customer cancels, it moves to compensating; compensated moves to cancelled; the happy path booking, booked, picked-up, delivered is drawn in green](../../../images/ex-saga-states.svg)

## Step 4: a function that decides
<!-- bite: b23ee34f-9603-4f79-a9c1-944abb8c2875 -->

The whole flow lives in one **pure function**: no database, no network, no clock. Given the saga and an event, it returns the new state and the commands to send. `api/src/delivery/decide.ts`:

```ts
export type SagaState = "booking" | "booked" | "picked-up" | "delivered" | "compensating" | "cancelled";

export type SagaEvent =
  | { type: "booking-accepted"; attempt: number; bookingId: string }
  | { type: "booking-confirmed"; attempt: number; bookingId: string; riderName: string; etaMinutes: number }
  | { type: "booking-rejected"; attempt: number; bookingId: string; reason: string }
  | { type: "deadline-passed"; attempt: number }
  | { type: "customer-cancelled" }
  | { type: "picked-up"; bookingId: string }
  | { type: "delivered"; bookingId: string }
  | { type: "compensated" };

export type Command =
  | { kind: "request-booking"; attempt: number }
  | { kind: "cancel-booking"; bookingId: string }
  | { kind: "start-cooking" }
  | { kind: "mark-collected" }
  | { kind: "release-order" }
  | { kind: "refund-payment" }
  | { kind: "publish"; type: "delivery.booked" | "delivery.picked-up" | "order.cancelled" };

export type Decision = { state: SagaState; set?: Partial<SagaFields>; commands: Command[]; ignored?: true };

export const MAX_ATTEMPTS = 2;
export const WINDOW_MINUTES = 10;            // per attempt

export function decide(s: Saga, e: SagaEvent): Decision {
  switch (s.state) {
    case "booking":
      if (e.type === "booking-accepted" && e.attempt === s.attempt)
        return { state: "booking", set: { bookingId: e.bookingId }, commands: [] };
      if (e.type === "booking-confirmed" && e.attempt === s.attempt && (s.bookingId === null || e.bookingId === s.bookingId))
        return { state: "booked", set: { bookingId: e.bookingId },
                 commands: [{ kind: "start-cooking" }, { kind: "publish", type: "delivery.booked" }] };
      return failures(s, e);                 // part 2
    case "booked":
      if (e.type === "picked-up" && e.bookingId === s.bookingId)
        return { state: "picked-up", commands: [{ kind: "mark-collected" }, { kind: "publish", type: "delivery.picked-up" }] };
      break;
    case "picked-up":
      if (e.type === "delivered" && e.bookingId === s.bookingId) return { state: "delivered", commands: [] };
      break;
    default:
      return afterTheEnd(s, e);              // part 2
  }
  return { state: s.state, commands: [], ignored: true };
}
```

Why does a confirmation match on the **attempt**, and not only the booking id? Because Okada Riders' webhook can arrive before our own call's answer does: their server confirms in a second, while our runner is still applying `booking-accepted`. Matching on the attempt lets a confirmation for the current attempt count even then.

Look at what isn't here: no `await`, no SQL, no `fetch`, no `Date.now()`. That's the point. Every rule of the delivery flow can be tested with a table of "this saga, this event, expect this", hundreds of cases a second, with no containers. And every event that doesn't fit (a confirmation for an old booking, a `picked-up` before `booked`) falls through to `ignored: true`: logged, and nothing changes.

## Step 5: applying an event
<!-- bite: 968b4195-def1-4e5a-adfe-2e0cef6fd4d2 -->

One function moves a saga, `api/src/delivery/sagas.ts`, and it's the only code that writes `delivery_sagas`:

```ts
export async function applyEvent(pool: pg.Pool, sagaId: string, event: SagaEvent) {
  return inTransaction(pool, async (tx) => {
    const saga = await loadForUpdate(tx, sagaId);             // SELECT ... FOR UPDATE: one event at a time
    const d = decide(saga, event);
    await tx.query(
      "INSERT INTO delivery_saga_log (saga_id, event, from_state, to_state, ignored) VALUES ($1, $2, $3, $4, $5)",
      [sagaId, event, saga.state, d.state, d.ignored ?? false],
    );
    if (d.ignored) return d;

    await saveState(tx, saga, d);                             // state, and any fields in d.set
    for (const c of d.commands) await queueCommand(tx, saga, c);   // INSERT ... ON CONFLICT (saga_id, step_key) DO NOTHING
    return d;
  });
}
```

`FOR UPDATE` is Transactions and Isolation 1's lesson: Okada Riders' confirmation and our deadline sweep can arrive at the same moment, and without the lock both would read `booking` and both would decide. With it, the second waits, then reads whatever the first wrote.

The state change and its commands commit **together**. It's the outbox idea from Splitting Out a Microservice 2 again: "the saga moved to booked" and "start cooking" can't be saved one without the other. `step_key` is `kind` plus the attempt (`request-booking:2`) or just the kind (`start-cooking`), so applying the same event twice can never queue the same step twice.

The saga **starts** inside Payments and Webhooks 2's `markSucceeded`: for a delivery order, the same transaction that marks the payment succeeded also sets the order to `awaiting-rider`, inserts the saga row in `booking` with a deadline 10 minutes ahead, and queues `request-booking:1`. Paid and "a rider will be looked for" are one commit.

## Step 6: running commands
<!-- bite: c6d8afcd-ec0e-4f1c-b37f-a81a9ecaf41a -->

A loop in the API's worker runs due commands, like Payments and Webhooks 3's webhook sender: claim with `FOR UPDATE SKIP LOCKED`, run, then mark `done`, or set `next_attempt_at` with backoff and try again later. `api/src/delivery/commands.ts`:

```ts
const RUN: Record<Command["kind"], (deps: Deps, saga: Saga, c: any) => Promise<void>> = {
  async "request-booking"(deps, saga, c) {
    const order = await deps.orders.forDelivery(saga.orderId);
    const answer = await deps.okada.book({
      idempotencyKey: `${saga.id}:${c.attempt}`,           // a retry of this call books nothing new
      reference: `mama-put-${saga.orderId}-a${c.attempt}`,  // their webhooks send it back: order and attempt
      dropoff: { address: order.deliveryAddress, phone: order.customerPhone },
      readyInMinutes: 25,
    });
    await applyEvent(deps.pool, saga.id, { type: "booking-accepted", attempt: c.attempt, bookingId: answer.bookingId });
  },
  async "start-cooking"(deps, saga) {
    await deps.orders.setStatus(saga.orderId, "awaiting-rider", "pending");   // only from awaiting-rider
  },
  async "mark-collected"(deps, saga) {
    await deps.orders.setStatus(saga.orderId, "ready", "collected");
  },
  async publish(deps, saga, c) {
    await deps.outbox.addOnce(c.id, c.type, 1, { orderId: String(saga.orderId) });   // event id = command id
  },
  // cancel-booking, release-order, refund-payment: part 2
};
```

Every command must be safe to run twice, because the loop can crash after running one and before marking it `done`:

1. **`request-booking`** sends an `Idempotency-Key`, so Okada Riders returns the same booking for a repeat (the same deal as Idempotency 1, from the other side).
2. **`start-cooking`** moves the order only **from** `awaiting-rider`: a second run finds it already `pending` and changes nothing.
3. **`publish`** writes to the outbox using the **command's own id** as the event id, with `ON CONFLICT (id) DO NOTHING`. Run twice, the second insert changes nothing: one command, one event, however often it runs.

`deps.okada` is a client built with Calling Other Services Safely 1's habits: a 3-second deadline per call, up to 3 tries with backoff for `POST` (safe because of the idempotency key), and its own circuit breaker, so a down Okada Riders fails fast instead of piling up.

## Step 7: hearing back from Okada Riders
<!-- bite: 0118e81e-9ba0-4406-ab6c-b297bfe8b0cc -->

Okada Riders tells us what happened with a signed webhook to `POST /webhooks/okada-riders`, exactly like Paystack's in Payments and Webhooks 2: raw body, HMAC over `timestamp.body` with the secret they gave us, reject anything older than 5 minutes, skip event ids we've seen. Then it turns their event into ours:

```ts
const sagaId = await sagas.idForBooking(body.data.bookingId);      // or by reference, for safety
if (!sagaId) return res.status(200).end();                         // not ours, or too old: say thanks, do nothing

const event = toSagaEvent(body);      // booking.confirmed -> booking-confirmed, with the attempt read from the reference
await applyEvent(pool, sagaId, event);
res.status(200).end();
```

The route answers 200 once the event is applied, never before: if `applyEvent` fails, the 500 makes Okada Riders retry, and the saga hears the news later instead of never.

## Seeing the happy path
<!-- bite: 7af33648-66e9-4c39-9936-ab7327384812 -->

Ada's delivery order, all the way.

![Ada pays at 12:00: one transaction marks the payment, sets order 42 to awaiting-rider, starts the saga in booking and queues request-booking:1; the command runner calls Okada Riders with Idempotency-Key saga:1 and gets booking ok-881; at 12:02 their signed webhook booking.confirmed moves the saga to booked, which queues start-cooking and publish delivery.booked; the order becomes pending and the kitchen cooks; at 12:31 picked-up moves it to picked-up and marks the order collected; at 12:48 delivered ends it](../../../images/ex-saga-happy.svg)

## The TypeScript in this lesson
<!-- bite: 394e82a3-b7fb-44c7-b5b2-9e74081695c8 -->

1. **A union of object types with a `type` field** (`SagaEvent`): a discriminated union. After `e.type === "booking-accepted"`, TypeScript knows `e.bookingId` exists.
2. **`switch (s.state)` over a union**: if you add a state and forget it, a `default` that returns or a `never` check (part 2) makes the compiler point at the gap.
3. **`Partial<SagaFields>`**: every field optional, so `set` lists only the fields that change.
4. **`Record<Command["kind"], ...>`**: an object with exactly one entry per command kind. Leave one out, and TypeScript says which.

## Your project so far
<!-- bite: 23347c07-2f1e-45ce-8f7d-c4fadbf0f539 -->

```text
mama-put/
└── api/
    ├── migrations/
    │   ├── 023_delivery.sql             ← NEW: fulfilment, delivery_address, awaiting-rider and cancelled
    │   └── 024_delivery_sagas.sql       ← NEW: delivery_sagas, delivery_saga_log, saga_commands
    └── src/
        ├── delivery/
        │   ├── decide.ts                 ← NEW: the pure state machine
        │   ├── sagas.ts                  ← NEW: applyEvent, the only writer of delivery_sagas
        │   ├── commands.ts               ← NEW: the command runner and each step
        │   ├── okada.client.ts           ← NEW: book and cancel, with deadlines, retries and a breaker
        │   └── okada.webhook.ts          ← NEW: signed webhooks to saga events
        ├── payments/                     ← markSucceeded starts the saga for delivery orders
        ├── orders/                       ← fulfilment and address on POST /v2/orders
        └── worker.ts                     ← runs the command runner
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: be2c7abd-691b-480e-8971-b6cce065c22d -->

1. **Reaching for a distributed transaction.** Outside APIs won't take part, and the locks wait on the network. Plan compensations instead.
2. **The flow spread across handlers.** With choreography for a long flow, no one place says what happens when step 3 fails. Orchestrate when there are outside partners, deadlines or compensations.
3. **Deciding inside the I/O.** If the rules live between `await`s, they can only be tested with everything running. Keep `decide` pure.
4. **Saving the state and sending the step separately.** A crash between them loses the step. Commit the state and its commands together.
5. **Steps that aren't safe to repeat.** Every command will run twice one day. Use idempotency keys and "only from this state" updates.

## Check your understanding
<!-- bite: 0873588e-c12d-42de-a97c-f0ff86f94c85 -->

Try each one before you open the answer.

1. <!-- q: open id="ca395caa" -->
   Give two reasons from the lesson why Mama Put doesn't use two-phase commit across Postgres and Okada Riders.

   <details><summary>Answer</summary>

   Okada Riders' API doesn't take part: it can't prepare a booking, hold it locked and wait for our word, and nor can Paystack. And two-phase commit holds locks while waiting on the network, so every system waits for the slowest, and all of them wait if the coordinator dies at the wrong moment.

   </details>

2. <!-- q: mcq id="dec0599b" -->
   Which is the best reason Mama Put orchestrates its delivery saga rather than using choreography?

   - [x] The flow has an outside partner, a deadline, a retry and compensations, and orchestration keeps all those rules in one function
   - [ ] Choreography can't use events
   - [ ] Orchestration needs no database
   - [ ] Choreography is never used in real systems

   <details><summary>Answer</summary>

   With several failure rules, choreography spreads them across every service's handlers with no one place that says what happens when booking fails twice. Orchestration puts them in `decide`. Choreography is fine, and common, for short flows.

   </details>

3. <!-- q: mcq id="7d816a7e" -->
   A saga is in `booking` on attempt 2, with `bookingId = "ok-905"`. The event `{ type: "booking-confirmed", attempt: 1, bookingId: "ok-881" }` arrives. What does this lesson's `decide` return?

   - [x] The same state, no commands, `ignored: true`
   - [ ] `booked`, with `start-cooking`
   - [ ] `compensating`
   - [ ] It throws an error

   <details><summary>Answer</summary>

   It's ignored. The confirmation is for attempt 1, and the saga is on attempt 2, so it isn't the current booking. It's logged in `delivery_saga_log` with `ignored = true`, and nothing changes. But a rider really was confirmed for `ok-881`; part 2 adds the rule that cancels it.

   </details>

4. <!-- q: open id="7eba2e8e" -->
   The command runner calls Okada Riders for `request-booking:1`, gets `ok-881` back, and crashes before marking the command done. What happens when it runs again, and why doesn't Ada end up with two riders?

   <details><summary>Answer</summary>

   The command is still `queued`, so it runs again and calls Okada Riders with the same `Idempotency-Key` (`<saga id>:1`). Okada Riders returns the same booking, `ok-881`, instead of making a new one. `booking-accepted` is applied again and sets the same `bookingId`. One rider.

   </details>

5. <!-- q: mcq id="335260ac" -->
   Why does `applyEvent` load the saga with `SELECT ... FOR UPDATE`?

   - [x] So two events for one saga, like a confirmation and a deadline, are decided one after the other, each seeing the other's result
   - [ ] So the saga can't be read by the kitchen screen
   - [ ] Because `decide` writes to the database
   - [ ] To make the query faster

   <details><summary>Answer</summary>

   Without the lock, both events could read `booking` and both decide, one moving to `booked` and the other starting another attempt. With it, the second waits for the first to commit, then decides from the new state.

   </details>

## Practice
<!-- bite: 13f0c461-8055-4f45-90cc-ba37dcd2c269 -->

1. Add `023` and `024`, and `fulfilment` and `deliveryAddress` to `POST /v2/orders`.
2. Write `decide` for the happy path, with a table test of at least 8 cases, including ignored ones.
3. Write `applyEvent`, the command runner, and the four happy-path commands.
4. Write a fake Okada Riders (a small Express app on another port) that accepts a booking and, a few seconds later, sends signed `booking.confirmed`, `booking.picked_up` and `booking.delivered` webhooks.
5. Start the saga in `markSucceeded`.

**Done when** a paid delivery order goes `awaiting-rider`, then `pending` when the fake confirms, then `collected`; `delivery_saga_log` shows every event in order; sending the fake's `booking.confirmed` twice leaves one `start-cooking` command; and killing the worker in the middle of a booking and restarting it books one rider, not two.

## Before moving on
<!-- bite: 6f1e32cf-25f1-4a96-b226-203fbd0cd86d -->

Ada's delivery now runs as a saga: one row that knows where it is, one pure function that knows the rules, and commands that survive crashes and repeats. When everything works, it's quietly reliable.

But this whole lesson was the happy path. What if Okada Riders has no riders at lunch? What if they never answer? What if they say yes after we've given up? And once we've taken Ada's money and counted her plates, how exactly do we give all of it back?

**Next:** [[backend/frameworks/express/07-more-than-one-service/072-sagas-2|Sagas 2: When No Rider Comes]]. Rejections, deadlines, a second try, compensations that always finish, and the point of no return.

## Related
<!-- bite: cf7fb8f9-2b3d-4897-a2af-3a09c5f2d043 -->

- [[backend/12-microservices/06-sagas-1/index|Sagas 1]]: steps and compensations, from the start
- [[backend/frameworks/express/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]]: the signed-webhook checks Okada Riders' webhooks reuse
- [[backend/frameworks/express/07-more-than-one-service/070-api-gateway|Previous: API Gateway]]

## About this lesson
<!-- bite: b23770a3-7527-4d6a-862b-be59a71d5826 -->

**Level:** Advanced. Lesson 71, part 1 of 2 on sagas, in [[backend/frameworks/express/index|Express]]. Covers why two-phase commit doesn't fit outside APIs, choreography and orchestration compared, delivery orders with `awaiting-rider`, the saga's state, log and command tables, a pure `decide` function as a state machine, `applyEvent` committing state and commands together under `FOR UPDATE`, a command runner whose steps are safe to repeat, and Okada Riders' signed webhooks driving the saga. Added on 2026-12-10 as one of the missing Mama Put steps. Written against `pg` 8 and PostgreSQL 17; not run yet (see the subject's live-run list).
