---
id: 2dcb9918-e4c3-4ea9-8edc-45d85f6fa134
---

# Sagas 1: Booking a Rider, Step by Step

**A saga is a long piece of work split into steps, each a small transaction of its own, where every step that can be undone has a compensating step that undoes it.**

## Before you start
<!-- bite: 55009259-f4bd-4e0f-8d09-908cd567637f -->

You should have the gateway from [[backend/frameworks/axum/07-more-than-one-service/077-api-gateway|API Gateway]], the safe calls from [[backend/frameworks/axum/07-more-than-one-service/074-calling-services-safely-1|Calling Other Services Safely 1]] and [[backend/frameworks/axum/07-more-than-one-service/075-calling-services-safely-2|Calling Other Services Safely 2]] (deadlines, retries and the breaker), [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-2|Payments and Webhooks 2]]' signed webhooks, and the refunds from [[backend/frameworks/axum/05-what-real-products-need/047-payments-and-webhooks-4|Payments and Webhooks 4]].

The idea is taught in the core's [[backend/12-microservices/05-distributed-transactions/index|Distributed Transactions]] and [[backend/12-microservices/06-sagas-1/index|Sagas 1]]; these two lessons build Mama Put's.

After this lesson you will be able to:

1. Explain why a flow across services can't be one transaction, and what a saga does instead.
2. Choose between choreography and orchestration, and say why Mama Put orchestrates.
3. Write a saga as a state machine: a table that remembers where it is, and a pure function that decides what happens next.
4. Run its steps as commands that survive crashes, and move it on from a partner's webhooks.

## What a saga is
<!-- bite: 38fd83f0-6328-42d3-bd03-41180376825f -->

Mama Put starts delivering. After Ada pays, a rider has to be booked with Okada Riders before the kitchen cooks, or the food goes cold waiting. But Okada Riders' system isn't our database. So how do you make "paid, then rider booked, then cooked" happen reliably, when no transaction can cover all of it? **If a later step fails, the saga runs the compensations for the steps already done, in reverse, so the system ends up consistent without ever holding one transaction across everything.** It trades "all or nothing, instantly" for "all, or everything undone, eventually".

This is part 1 of 2 on sagas. This part builds the delivery saga and runs its happy path: paid, rider booked, cooked, picked up, delivered. [[backend/frameworks/axum/07-more-than-one-service/079-sagas-2|Sagas 2]] makes it fail, every way it can, and undoes it properly.

## Where we stopped
<!-- bite: c5d25b8c-cd96-4183-bf70-8f4cb62bf9de -->

Until now, Mama Put has been pick-up only: pay, wait for "ready", come and collect. Mama has a new rule for **delivery**:

1. A delivery order is paid for like any other.
2. The kitchen does **not** start cooking it until a rider is booked with Okada Riders. Jollof that waits 40 minutes for a rider is jollof nobody wants.
3. If no rider can be found within about 20 minutes, the order is cancelled, Ada gets all her money back, and she's told why.

That's four systems in one flow: our Postgres (the order, the plates), Okada Riders' booking API, Paystack (a refund, if it fails), and notifications (telling Ada). In [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] a transaction made "take a portion, write the order" all or nothing. Nothing like that exists across four systems. Okada Riders won't hold a lock in their database while we decide what to do in ours.

## Think of it like this
<!-- bite: 6d9ca4ae-b8e1-4df5-a226-67fe55a651bc -->

Planning a wedding is a saga.

You book the hall, then the caterer, then the band. Each is its own agreement, paid and confirmed on its own. If the band can't come and no other band is free, you don't pretend the other bookings never happened. You **cancel** them, one by one: call the caterer, call the hall, ask for your deposits back. Some cancellations cost something (the hall keeps ₦20,000). The end state is still clean: no wedding, no bookings, the money accounted for.

And someone keeps a notebook: what's booked, what's confirmed, what's been cancelled. Without it, after a long week, nobody knows whether the caterer was ever told.

**Where the picture stops working.** At a wedding, the planner decides on the day. Our saga is a program that can crash between any two lines, so the notebook isn't a nice extra: it's the only way the saga knows where it is when it starts again.

## Terms used in this lesson
<!-- bite: 81c6b528-f134-4898-84bf-39d0d355701a -->

1. **Saga**: This is a long piece of work split into local transactions, with a compensation for each step that can be undone.
2. **Compensation**: This is a step that undoes an earlier step's effect, such as cancelling a booking or refunding a payment. It's a new action, not a rollback: the earlier step really happened.
3. **Choreography**: This is a saga with no one in charge: each service listens for events and reacts with its own step.
4. **Orchestration**: This is a saga with one coordinator, the orchestrator, that keeps the saga's state and tells each part what to do next.
5. **Command**: This is a request for one step to be done, such as "book a rider for order 42, attempt 1". [[backend/frameworks/axum/07-more-than-one-service/069-splitting-out-a-microservice-2|Splitting Out a Microservice 2]] contrasted it with an event.

## Step 1: why not one transaction?
<!-- bite: 213db9e8-68be-4c6e-bf1f-842cb280fa4c -->

There are protocols for transactions across systems. The classic one is **two-phase commit**: a coordinator asks every system "can you commit?", each one locks what it changed and says yes, and then the coordinator tells them all to commit. Two reasons it's no use here:

1. **Okada Riders doesn't take part.** Their API books a rider. It doesn't offer "prepare a booking, hold it locked, and wait for my word". Neither does Paystack. Almost no outside API does.
2. **Even inside, it holds locks across the network.** Every system waits, locked, for the slowest one, and if the coordinator dies at the wrong moment they all wait for it to come back. Calling Other Services Safely 1–3 spent three lessons teaching us not to wait on other services. Two-phase commit is waiting, written into the protocol.

So we accept that each step commits on its own, and plan what to do when a later one fails. That's the saga.

## Step 2: choreography or orchestration?
<!-- bite: cb4c3ee4-d374-4600-b457-a9689266644b -->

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
<!-- bite: 8104d4ef-3ad8-4d3c-98e1-42760bde9ccf -->

The same delivery flow, run two ways.

![Choreography: order.paid is heard by a delivery consumer which books a rider and publishes rider.booked, which the kitchen hears; failures travel as more events, and no one place holds the flow. Orchestration: the orchestrator in the API worker reads the delivery_sagas row, sends request-booking to Okada Riders, hears booking-confirmed from their webhook, sends start-cooking to the kitchen, and on failure sends the compensations itself](../../../images/ax-saga-styles.svg)

## Step 3: delivery orders
<!-- bite: 37403906-2aea-41a8-a8d3-3087b4f9007b -->

First, the data. `migrations/0017a_delivery.sql`:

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

Two new statuses. **`awaiting-rider`**: paid, plates counted against the kitchen's 30-plate limit, but not to be cooked yet. **`cancelled`**: undone by Sagas 2's compensations.

In Rust, `Status` gains the two variants — `AwaitingRider` first and `Cancelled` last, with `rename_all = "lowercase"` spelling them `awaiting-rider` and `cancelled` for free — and `Fulfilment` joins it as a second text enum of the same shape. `Status::ALL` stays `[Pending, Ready, Collected]`: it is the cook's progression, and the kitchen-ready update computes its allowed-from list from it, so an `awaiting-rider` order cannot be marked ready by the kitchen's button while the saga runs (Sagas 2 returns to this). Every exhaustive `match` on `Status` now has two more arms to decide, which is the compiler doing its job.

One rule changes with the new status: the kitchen limit from [[backend/frameworks/axum/02-the-core-backend/017-transactions-and-isolation-3|Transactions and Isolation 3]] counts plates waiting to be cooked, and a delivery order's plates are waiting from the moment it's paid. The sum becomes:

```sql
SELECT coalesce(sum(quantity), 0)::bigint FROM orders
 WHERE status IN ('awaiting-rider', 'pending')
```

in both `place_in_tx` and `change_in_tx`, still inside the Serializable loop.

`POST /v2/orders` takes `{ "fulfilment": "delivery", "deliveryAddress": "..." }`. The address is personal data: it stays in the API's database, goes to Okada Riders in the booking (they need it), and never goes into an event. A delivery order without an address is refused in the service with 422 `delivery-needs-address` — the database `CHECK` above is the backstop, not the answer a customer sees.

## Step 3: the saga's notebook
<!-- bite: e119bdc1-9fd3-4dcd-a12c-9ee83e118c54 -->

`migrations/0017b_delivery_sagas.sql`:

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

In code ids stay `String`s (this project's sqlx has no uuid feature switched on — like the relay's `id::text` casts in Splitting Out a Microservice 2, queries cast `($1::text)::uuid`).

## Step 4: the saga as a state machine
<!-- bite: 504c337a-071b-4ada-8664-474d57b5d29b -->

A saga is a **state machine**: it's in one state, an event arrives, and the event decides the next state and what to do. Six states for the delivery:

1. **booking**: asking Okada Riders for a rider (attempt 1 or 2).
2. **booked**: a rider is confirmed. The kitchen cooks.
3. **picked-up**: the rider has the food. There's no going back from here (Sagas 2 explains).
4. **delivered**: done.
5. **compensating**: undoing, after a failure.
6. **cancelled**: undone. Done, the other way.

The happy path is booking → booked → picked-up → delivered. Sagas 2 adds every other arrow.

## Seeing the state machine
<!-- bite: e073f6d9-a4c5-42a4-b4c3-c0b37ca09201 -->

All six states, and the events that move between them.

![The delivery saga's states: booking, with booking-accepted staying in booking; booking-confirmed moves to booked; picked-up moves to picked-up and delivered to delivered; a rejection or a deadline on attempt 1 stays in booking as attempt 2; on attempt 2, or when the customer cancels, it moves to compensating; compensated moves to cancelled; the happy path booking, booked, picked-up, delivered is drawn in green](../../../images/ax-saga-states.svg)

## Step 4: a function that decides
<!-- bite: 87a620b9-2f11-47ac-b10a-5506ad0ff70f -->

The whole flow lives in one **pure function**: no database, no network, no clock. Given the saga and an event, it returns the new state and the commands to send. `src/delivery/decide.rs`:

```rust
//! The delivery saga's rules: a pure function from (saga, event) to a decision.
//! No database, no network, no clock — every rule is table-testable in milliseconds.

use serde_json::Value;

#[derive(Clone, Copy, Debug, PartialEq, Eq, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "kebab-case")]
pub enum SagaState {
    Booking, Booked, PickedUp, Delivered, Compensating, Cancelled,
}

#[derive(Clone, Debug)]
pub struct Saga {
    pub state: SagaState,
    pub attempt: i32,
    pub booking_id: Option<String>,
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
#[serde(tag = "type", rename_all = "kebab-case")]
pub enum SagaEvent {
    #[serde(rename = "booking-accepted")]
    BookingAccepted { attempt: i32, booking_id: String },
    #[serde(rename = "booking-confirmed")]
    BookingConfirmed { attempt: i32, booking_id: String, rider_name: String, eta_minutes: i32 },
    #[serde(rename = "booking-rejected")]
    BookingRejected { attempt: i32, booking_id: String, reason: String },
    #[serde(rename = "deadline-passed")]
    DeadlinePassed { attempt: i32 },
    #[serde(rename = "customer-cancelled")]
    CustomerCancelled,
    #[serde(rename = "picked-up")]
    PickedUp { booking_id: String },
    #[serde(rename = "delivered")]
    Delivered { booking_id: String },
    Compensated,
}

#[derive(Clone, Debug)]
pub enum Command {
    RequestBooking { attempt: i32 },
    CancelBooking { booking_id: String },
    StartCooking,
    MarkCollected,
    ReleaseOrder,          // Sagas 2
    RefundPayment,         // Sagas 2
    Publish { kind: String, payload: Value }, // delivery.booked, delivery.picked-up, order.cancelled
}

/// What an event decides. The `set_*` fields are `None` for "don't touch"; a nested
/// `Some(None)` for `set_booking_id` means "clear it" — one `Option` can't say both.
pub struct Decision {
    pub state: SagaState,
    pub set_attempt: Option<i32>,
    pub set_booking_id: Option<Option<String>>,
    pub set_deadline_minutes: Option<i32>,
    pub set_failure: Option<String>,
    pub commands: Vec<Command>,
    pub ignored: bool,
}

impl Decision {
    /// Stay in `state`, touching nothing else.
    fn stay(state: SagaState) -> Self {
        Decision { state, set_attempt: None, set_booking_id: None, set_deadline_minutes: None,
                   set_failure: None, commands: vec![], ignored: false }
    }
    fn ignored(state: SagaState) -> Self {
        Decision { ignored: true, ..Self::stay(state) }
    }
    fn set_booking(mut self, booking: Option<String>) -> Self { self.set_booking_id = Some(booking); self }
    fn set_attempt(mut self, attempt: i32) -> Self { self.set_attempt = Some(attempt); self }
    fn set_deadline(mut self, minutes: Option<i32>) -> Self { self.set_deadline_minutes = minutes; self }
    fn set_failure(mut self, failure: Option<String>) -> Self { self.set_failure = failure; self }
    fn with_commands(mut self, commands: Vec<Command>) -> Self { self.commands = commands; self }
}

pub const MAX_ATTEMPTS: i32 = 2;
pub const WINDOW_MINUTES: i32 = 10; // per attempt

pub fn decide(s: &Saga, e: &SagaEvent) -> Decision {
    match s.state {
        SagaState::Booking => {
            if let SagaEvent::BookingAccepted { attempt, booking_id } = e
                && *attempt == s.attempt {
                return Decision::stay(s.state).set_booking(Some(booking_id.clone()));
            }
            if let SagaEvent::BookingConfirmed { attempt, booking_id, rider_name, eta_minutes } = e
                && *attempt == s.attempt
                && (s.booking_id.is_none() || s.booking_id.as_deref() == Some(booking_id.as_str())) {
                let mut d = Decision::stay(SagaState::Booked).set_booking(Some(booking_id.clone()));
                d.commands = vec![
                    Command::StartCooking,
                    Command::Publish {
                        kind: "delivery.booked".into(),
                        payload: serde_json::json!({
                            "bookingId": booking_id, "riderName": rider_name, "etaMinutes": eta_minutes }),
                    },
                ];
                return d;
            }
            failures(s, e) // Sagas 2
        }
        SagaState::Booked => {
            if let SagaEvent::PickedUp { booking_id } = e
                && s.booking_id.as_deref() == Some(booking_id.as_str()) {
                let mut d = Decision::stay(SagaState::PickedUp);
                d.commands = vec![
                    Command::MarkCollected,
                    Command::Publish { kind: "delivery.picked-up".into(),
                                       payload: serde_json::json!({ "bookingId": booking_id }) },
                ];
                return d;
            }
            Decision::ignored(s.state)
        }
        SagaState::PickedUp => {
            if let SagaEvent::Delivered { booking_id } = e
                && s.booking_id.as_deref() == Some(booking_id.as_str()) {
                return Decision::stay(SagaState::Delivered);
            }
            Decision::ignored(s.state)
        }
        _ => after_the_end(s, e), // Sagas 2
    }
}
```

Why does a confirmation match on the **attempt**, and not only the booking id? Because Okada Riders' webhook can arrive before our own call's answer does: their server confirms in a second, while our runner is still applying `booking-accepted`. Matching on the attempt lets a confirmation for the current attempt count even then.

Look at what isn't here: no `.await`, no SQL, no clock. That's the point. Every rule of the delivery flow can be tested with a table of "this saga, this event, expect this", hundreds of cases a second, with no containers. And every event that doesn't fit (a confirmation for an old booking, a `picked-up` before `booked`) falls through to `ignored: true`: logged, and nothing changes.

## Step 5: applying an event
<!-- bite: 277e278f-75c9-4288-b034-229d1ee6468b -->

One function moves a saga, `src/delivery/sagas.rs`, and it's the only code that writes `delivery_sagas`:

```rust
/// Applies one event: locks the saga row, decides, logs the event, saves the new state
/// and queues its commands — all in one transaction.
pub async fn apply_event(pool: &PgPool, saga_id: &str, event: &SagaEvent) -> Result<Decision, StoreError> {
    let mut tx = pool.begin().await?;
    let saga = load_for_update(&mut tx, saga_id).await?; // SELECT ... FOR UPDATE: one event at a time
    let d = decide(&saga, event);
    sqlx::query!(
        "INSERT INTO delivery_saga_log (saga_id, event, from_state, to_state, ignored)
         VALUES (($1::text)::uuid, $2, $3, $4, $5)",
        saga_id, serde_json::to_value(event).unwrap(), state_name(saga.state), state_name(d.state), d.ignored)
        .execute(&mut *tx).await?;
    if d.ignored {
        tx.commit().await?;
        return Ok(d);
    }
    save_state(&mut tx, saga_id, &d).await?; // state, and any fields the decision set
    for c in &d.commands {
        queue_command(&mut tx, saga_id, c).await?; // INSERT ... ON CONFLICT (saga_id, step_key) DO NOTHING
    }
    tx.commit().await?;
    Ok(d)
}
```

`FOR UPDATE` is [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]]' lesson: Okada Riders' confirmation and our deadline sweep can arrive at the same moment, and without the lock both would read `booking` and both would decide. With it, the second waits, then reads whatever the first wrote.

The state change and its commands commit **together**. It's the outbox idea from Splitting Out a Microservice 2 again: "the saga moved to booked" and "start cooking" can't be saved one without the other. `step_key` is `kind` plus the attempt (`request-booking:2`) or just the kind (`start-cooking`), so applying the same event twice can never queue the same step twice.

The saga **starts** inside [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-1|Payments and Webhooks 1]]' `mark_succeeded`: for a delivery order, the same transaction that marks the payment succeeded also sets the order to `awaiting-rider`, inserts the saga row in `booking` with a deadline 10 minutes ahead, and queues `request-booking:1`. Paid and "a rider will be looked for" are one commit. The cash path's `mark_paid` calls the same start helper, so a delivery paid at the counter starts its saga the same way.

## Step 6: running commands
<!-- bite: b0222fd1-9402-4f7a-b852-4d725757889a -->

A loop in the API's worker runs due commands, like [[backend/frameworks/axum/05-what-real-products-need/043-payments-and-webhooks-3|Payments and Webhooks 3]]' webhook sender and the outbox relay: claim with `FOR UPDATE SKIP LOCKED`, run, then mark `done`, or set `next_attempt_at` with backoff and try again later. `src/delivery/commands.rs`:

```rust
const RUN: ... // one arm per Command kind, in run_command below

/// Runs one claimed command. Everything here must be safe to run twice.
async fn run_command(deps: &Deps, saga: &SagaRow, command: &CommandRow) -> Result<(), String> {
    match &command.kind {
        CommandKind::RequestBooking { attempt } => {
            let order = deps.orders.for_delivery(saga.order_id).await.map_err(|e| e.to_string())?;
            let answer = deps.okada.book(&deps.okada_for(saga), saga, *attempt, &order).await?;
            apply_event(&deps.pool, &saga.id, &SagaEvent::BookingAccepted {
                attempt: *attempt, booking_id: answer.booking_id }).await.map_err(|e| e.to_string())?;
            Ok(())
        }
        CommandKind::StartCooking => deps.orders.set_status_from(saga.order_id, AwaitingRider, Pending).await.map(|_| ()),
        CommandKind::MarkCollected => deps.orders.set_status_from(saga.order_id, Ready, Collected).await.map(|_| ()),
        CommandKind::Publish { kind, payload } => outbox::add_with_id(&mut deps.conn(), &command.id, kind, payload).await,
        // cancel-booking, release-order, refund-payment: Sagas 2
    }
}
```

Every command must be safe to run twice, because the loop can crash after running one and before marking it `done`:

1. **`request-booking`** sends an `Idempotency-Key`, so Okada Riders returns the same booking for a repeat (the same deal as [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-1|Idempotency 1]], from the other side). Its body carries `reference: mama-put-{order_id}-a{attempt}` — their webhooks send it back, so we always know which order and attempt a webhook is about.
2. **`start-cooking`** moves the order only **from** `awaiting-rider` (a conditional UPDATE, the way every status change in this project works): a second run finds it already `pending` and changes nothing.
3. **`publish`** writes to the outbox using the **command's own id** as the event id, with `ON CONFLICT (id) DO NOTHING` — a small `add_with_id` beside the relay's `add`. Run twice, the second insert changes nothing: one command, one event, however often it runs.

`deps.okada` is a small reqwest client built with Calling Other Services Safely 1's habits: a 3-second timeout per call, up to 3 tries with growing waits for the booking POST (safe because of the idempotency key). It has no breaker of its own: the breaker from [[backend/frameworks/axum/07-more-than-one-service/075-calling-services-safely-2|Calling Other Services Safely 2]] lives in the notifications crate, and this crate may not import it — the runner's claim limit is the bulkhead here, holding at most a handful of bookings in flight however slow Okada Riders gets.

## Step 7: hearing back from Okada Riders
<!-- bite: 66a7117e-0cae-43ba-a01e-a574a12ea5b4 -->

Okada Riders tells us what happened with a signed webhook to `POST /webhooks/okada-riders`, exactly like Paystack's in [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-2|Payments and Webhooks 2]]: raw body, HMAC over `timestamp.body` with the secret they gave us, reject anything older than 5 minutes. It lives outside the versions, beside `/webhooks/paystack`, for the same reason. Then it turns their event into ours:

```rust
// the reference says which order and attempt: mama-put-42-a1
let Some((order_id, attempt)) = parse_reference(&body.data.reference) else { return StatusCode::OK };
let Some(saga_id) = sagas.id_for_order(order_id).await? else {
    return Ok(StatusCode::OK); // not ours, or too old: say thanks, do nothing
};
let event = to_saga_event(&body, attempt); // booking.confirmed -> BookingConfirmed, with the attempt read back
apply_event(&pool, &saga_id, &event).await?;
Ok(StatusCode::OK)
```

The route answers 200 once the event is applied, never before: if `apply_event` fails, the 500 makes Okada Riders retry, and the saga hears the news later instead of never. A repeated webhook is harmless all by itself: `apply_event` dedupes by `step_key`, and an event that no longer fits is logged as ignored.

## Seeing the happy path
<!-- bite: 6de02d2d-1d43-4675-9525-80bd029ddd51 -->

Ada's delivery order, all the way.

![Ada pays at 12:00: one transaction marks the payment, sets order 42 to awaiting-rider, starts the saga in booking and queues request-booking:1; the command runner calls Okada Riders with Idempotency-Key saga:1 and gets booking ok-881; at 12:02 their signed webhook booking.confirmed moves the saga to booked, which queues start-cooking and publish delivery.booked; the order becomes pending and the kitchen cooks; at 12:31 picked-up moves it to picked-up and marks the order collected; at 12:48 delivered ends it](../../../images/ax-saga-happy.svg)

## The Rust in this lesson
<!-- bite: 53b4146d-9046-4fa0-9824-639228092cdb -->

1. **A serde-tagged enum for events**, `#[serde(tag = "type", rename_all = "kebab-case")]`: the same shape as `KitchenEvent` in Real-time Updates 1. After matching `SagaEvent::BookingAccepted { … }`, the compiler knows those fields exist — a discriminated union the type system checks, with the wire spelling (`booking-accepted`) written once per variant.
2. **`if let … && …` let-chains**: `if let SagaEvent::BookingConfirmed { … } = e && *attempt == s.attempt` — pattern and guard in one readable line, no nested `if`s. The same form guards the `picked-up` arm.
3. **`Option<Option<String>>` for "set to nothing"**: the outer `None` means "don't touch this field", `Some(None)` means "clear it", `Some(Some(id))` means "set it". Two levels, because one pointer-like level can't say both.
4. **`match` on an enum with a wildcard arm**: `SagaState::Booked` and `::PickedUp` get their arms; everything else falls to `after_the_end` in Sagas 2. Add a state and forget its arm, and the wildcard silently takes it — which is why Sagas 2's tests cover every state.

## Your project so far
<!-- bite: daf31055-b1b1-4a49-bddb-14f35ddd2429 -->

```text
mama-put/
├── migrations/
│   ├── 0017a_delivery.sql             ← NEW: fulfilment, delivery_address, awaiting-rider and cancelled
│   └── 0017b_delivery_sagas.sql       ← NEW: delivery_sagas, delivery_saga_log, saga_commands
├── contracts/src/events.rs            ← DeliveryBookedV1, DeliveryPickedUpV1 added
├── examples/
│   └── fake_okada_bookings.rs         ← NEW: a pretend Okada Riders that books and webhooks back
└── src/
    ├── delivery/
    │   ├── decide.rs                  ← NEW: the pure state machine
    │   ├── sagas.rs                   ← NEW: apply_event, the only writer of delivery_sagas
    │   ├── commands.rs                ← NEW: the command runner and each happy-path step
    │   ├── okada.rs                   ← NEW: book(), with deadlines and retries on an idempotency key
    │   └── okada_webhook.rs           ← NEW: signed webhooks to saga events
    ├── payments/                      ← mark_succeeded starts the saga for delivery orders
    ├── orders/                        ← fulfilment and address on POST /v2/orders; kitchen limit counts awaiting-rider
    └── bin/worker.rs                  ← spawns the saga command runner
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: a70ee32d-c8b7-493a-a340-8b2e585ea889 -->

1. **Reaching for a distributed transaction.** Outside APIs won't take part, and the locks wait on the network. Plan compensations instead.
2. **The flow spread across handlers.** With choreography for a long flow, no one place says what happens when step 3 fails. Orchestrate when there are outside partners, deadlines or compensations.
3. **Deciding inside the I/O.** If the rules live between `.await`s, they can only be tested with everything running. Keep `decide` pure.
4. **Saving the state and sending the step separately.** A crash between them loses the step. Commit the state and its commands together.
5. **Steps that aren't safe to repeat.** Every command will run twice one day. Use idempotency keys and "only from this state" updates.

## Check your understanding
<!-- bite: 80177e28-2dd5-40dd-bb2d-35b96d6b8d21 -->

Try each one before you open the answer.

1. <!-- q: open id="4530005d" -->
   Give two reasons from the lesson why Mama Put doesn't use two-phase commit across Postgres and Okada Riders.

   <details><summary>Answer</summary>

   Okada Riders' API doesn't take part: it can't prepare a booking, hold it locked and wait for our word, and nor can Paystack. And two-phase commit holds locks while waiting on the network, so every system waits for the slowest, and all of them wait if the coordinator dies at the wrong moment.

   </details>

2. <!-- q: mcq id="0b3c74e2" -->
   Which is the best reason Mama Put orchestrates its delivery saga rather than using choreography?

   - [x] The flow has an outside partner, a deadline, a retry and compensations, and orchestration keeps all those rules in one function
   - [ ] Choreography can't use events
   - [ ] Orchestration needs no database
   - [ ] Choreography is never used in real systems

   <details><summary>Answer</summary>

   With several failure rules, choreography spreads them across every service's handlers with no one place that says what happens when booking fails twice. Orchestration puts them in `decide`. Choreography is fine, and common, for short flows.

   </details>

3. <!-- q: mcq id="979baa17" -->
   A saga is in `booking` on attempt 2, with `booking_id = "ok-905"`. The event `BookingConfirmed { attempt: 1, booking_id: "ok-881", … }` arrives. What does `decide` from this lesson return, and what does Sagas 2 add?

   - [x] Ignored here (attempt 1 is not the current attempt); Sagas 2 adds the rule that queues a cancel for ok-881
   - [ ] `booked`, with `start-cooking`
   - [ ] `compensating`
   - [ ] It returns an error

   <details><summary>Answer</summary>

   It's ignored in this lesson's `decide`: the confirmation is for attempt 1, and the saga is on attempt 2, so it isn't the current booking. It's logged in `delivery_saga_log` with `ignored = true`, and nothing changes. But a rider really was confirmed for `ok-881`; Sagas 2 adds the rule that cancels it.

   </details>

4. <!-- q: open id="a3780a4d" -->
   The command runner calls Okada Riders for `request-booking:1`, gets `ok-881` back, and crashes before marking the command done. What happens when it runs again, and why doesn't Ada end up with two riders?

   <details><summary>Answer</summary>

   The command is still `queued`, so it runs again and calls Okada Riders with the same `Idempotency-Key` (`<saga id>:1`). Okada Riders returns the same booking, `ok-881`, instead of making a new one. `BookingAccepted` is applied again and sets the same `booking_id`. One rider.

   </details>

5. <!-- q: mcq id="5be0a79b" -->
   Why does `apply_event` load the saga with `SELECT ... FOR UPDATE`?

   - [x] So two events for one saga, like a confirmation and a deadline, are decided one after the other, each seeing the other's result
   - [ ] So the saga can't be read by the kitchen screen
   - [ ] Because `decide` writes to the database
   - [ ] To make the query faster

   <details><summary>Answer</summary>

   Without the lock, both events could read `booking` and both decide, one moving to `booked` and the other starting another attempt. With it, the second waits for the first to commit, then decides from the new state.

   </details>

## Practice
<!-- bite: dfd030e1-ca2b-47fd-bb2e-459ea74b5617 -->

1. Add `0017a` and `0017b`, and `fulfilment` and `deliveryAddress` to `POST /v2/orders`.
2. Write `decide` for the happy path, with a table test of at least 8 cases, including ignored ones.
3. Write `apply_event`, the command runner, and the four happy-path commands.
4. Write `examples/fake_okada_bookings.rs` (a small Axum app on another port) that accepts a booking and, a few seconds later, sends signed `booking.confirmed`, `booking.picked_up` and `booking.delivered` webhooks.
5. Start the saga in `mark_succeeded` (and in the cash path's `mark_paid`).

**Done when** a paid delivery order goes `awaiting-rider`, then `pending` when the fake confirms, then `collected`; `delivery_saga_log` shows every event in order; sending the fake's `booking.confirmed` twice leaves one `start-cooking` command; and killing the worker in the middle of a booking and restarting it books one rider, not two.

## Before moving on
<!-- bite: c43bb08b-b070-4b69-b7bf-30bfb5668dd1 -->

Ada's delivery now runs as a saga: one row that knows where it is, one pure function that knows the rules, and commands that survive crashes and repeats. When everything works, it's quietly reliable.

But this whole lesson was the happy path. What if Okada Riders has no riders at lunch? What if they never answer? What if they say yes after we've given up? And once we've taken Ada's money and counted her plates, how exactly do we give all of it back?

**Next:** [[backend/frameworks/axum/07-more-than-one-service/079-sagas-2|Sagas 2: When No Rider Comes]]. Rejections, deadlines, a second try, compensations that always finish, and the point of no return.

## Related
<!-- bite: 68a01f70-e7c9-4b7d-b4d8-5f1f693621bb -->

- [[backend/12-microservices/06-sagas-1/index|Sagas 1]]: steps and compensations, from the start
- [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-2|Payments and Webhooks 2]]: the signed-webhook checks Okada Riders' webhooks reuse
- [[backend/frameworks/axum/07-more-than-one-service/077-api-gateway|Previous: API Gateway]]

## About this lesson
<!-- bite: 0d633307-8afb-4a71-b154-2302b21bdac5 -->

- **Not run yet:** written from the [[backend/frameworks/express/07-more-than-one-service/071-sagas-1|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/07-more-than-one-service/077-api-gateway|API Gateway]] (the pure `decide` is a Rust function over serde-tagged enums with `Option<Option<String>>` for clearing the booking; the command runner is a worker loop in the relay/sender shape, not an apalis job, because saga commands are claimed rows like `webhook_deliveries`; the fake Okada Riders is a new example beside Payments 3's webhook-receiver fake), without running the code. Migrations `0017a`/`0017b` sit after `0017` until the subject's migrations are renumbered together. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 78, part 1 of 2 on sagas, in [[backend/frameworks/axum/index|Axum]]. Covers why two-phase commit doesn't fit outside APIs, choreography and orchestration compared, delivery orders with `awaiting-rider` (and the kitchen limit counting them), the saga's state, log and command tables, a pure `decide` function as a state machine, `apply_event` committing state and commands together under `FOR UPDATE`, a command runner whose steps are safe to repeat, and Okada Riders' signed webhooks driving the saga. Written against sqlx 0.9, reqwest and PostgreSQL 18; not run yet.
