---
id: 42f27162-30fd-47d3-a8b2-267d25331fd5
---

# Sagas 1: Booking a Rider, Step by Step

**A saga is a long piece of work split into steps, each a small transaction of its own, where every step that can be undone has a compensating step that undoes it.**

## Before you start
<!-- bite: 3657f044-31bc-4f7a-aa42-3b276b800ffd -->

You should have the gateway from [[backend/frameworks/flask/07-more-than-one-service/070-api-gateway|API Gateway]], the safe calls from [[backend/frameworks/flask/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2]] (deadlines, retries and the breaker), [[backend/frameworks/flask/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]]'s signed webhooks, and the refunds from [[backend/frameworks/flask/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]].

The idea is taught in the core's [[backend/12-microservices/05-distributed-transactions/index|Distributed Transactions]] and [[backend/12-microservices/06-sagas-1/index|Sagas 1]]; these two lessons build Mama Put's.

After this lesson you will be able to:

1. Explain why a flow across services can't be one transaction, and what a saga does instead.
2. Choose between choreography and orchestration, and say why Mama Put orchestrates.
3. Write a saga as a state machine: a table that remembers where it is, and a pure function that decides what happens next.
4. Run its steps as commands that survive crashes, and move it on from a partner's webhooks.

## What a saga is
<!-- bite: 189836c4-40ad-4f21-afb8-c1e60dd63d65 -->

Mama Put starts delivering. After Ada pays, a rider has to be booked with Okada Riders before the kitchen cooks, or the food goes cold waiting. But Okada Riders' system isn't our database. So how do you make "paid, then rider booked, then cooked" happen reliably, when no transaction can cover all of it? **If a later step fails, the saga runs the compensations for the steps already done, in reverse, so the system ends up consistent without ever holding one transaction across everything.** It trades "all or nothing, instantly" for "all, or everything undone, eventually".

This is part 1 of 2 on sagas. This part builds the delivery saga and runs its happy path: paid, rider booked, cooked, picked up, delivered. Part 2 makes it fail, every way it can, and undoes it properly.

## Where we stopped
<!-- bite: b0332230-ac49-4e32-9d4e-f104affa0fb7 -->

Until now, Mama Put has been pick-up only: pay, wait for "ready", come and collect. Mama has a new rule for **delivery**:

1. A delivery order is paid for like any other.
2. The kitchen does **not** start cooking it until a rider is booked with Okada Riders. Jollof that waits 40 minutes for a rider is jollof nobody wants.
3. If no rider can be found within about 20 minutes, the order is cancelled, Ada gets all her money back, and she's told why.

That's four systems in one flow: our Postgres (the order, the plates), Okada Riders' booking API, Paystack (a refund, if it fails), and notifications (telling Ada). In [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] a transaction made "take a portion, write the order" all or nothing. Nothing like that exists across four systems. Okada Riders won't hold a lock in their database while we decide what to do in ours.

## Think of it like this
<!-- bite: d112105d-481e-44de-b093-f1c8d8f8df3f -->

Planning a wedding is a saga.

You book the hall, then the caterer, then the band. Each is its own agreement, paid and confirmed on its own. If the band can't come and no other band is free, you don't pretend the other bookings never happened. You **cancel** them, one by one: call the caterer, call the hall, ask for your deposits back. Some cancellations cost something (the hall keeps ₦20,000). The end state is still clean: no wedding, no bookings, the money accounted for.

And someone keeps a notebook: what's booked, what's confirmed, what's been cancelled. Without it, after a long week, nobody knows whether the caterer was ever told.

**Where the picture stops working.** At a wedding, the planner decides on the day. Our saga is a program that can crash between any two lines, so the notebook isn't a nice extra: it's the only way the saga knows where it is when it starts again.

## Terms used in this lesson
<!-- bite: 49708160-db2b-4f27-8487-dff41341ab5e -->

1. **Saga**: This is a long piece of work split into local transactions, with a compensation for each step that can be undone.
2. **Compensation**: This is a step that undoes an earlier step's effect, such as cancelling a booking or refunding a payment. It's a new action, not a rollback: the earlier step really happened.
3. **Choreography**: This is a saga with no one in charge: each service listens for events and reacts with its own step.
4. **Orchestration**: This is a saga with one coordinator, the orchestrator, that keeps the saga's state and tells each part what to do next.
5. **Command**: This is a request for one step to be done, such as "book a rider for order 42, attempt 1". [[backend/frameworks/flask/07-more-than-one-service/061-splitting-out-a-microservice-1|Splitting Out 1]] contrasted it with an event.

## Step 1: why not one transaction?
<!-- bite: ddc35407-31ee-414c-9b04-28a9ae448c75 -->

There are protocols for transactions across systems. The classic one is **two-phase commit**: a coordinator asks every system "can you commit?", each one locks what it changed and says yes, and then the coordinator tells them all to commit. Two reasons it's no use here:

1. **Okada Riders doesn't take part.** Their API books a rider. It doesn't offer "prepare a booking, hold it locked, and wait for my word". Neither does Paystack. Almost no outside API does.
2. **Even inside, it holds locks across the network.** Every system waits, locked, for the slowest one, and if the coordinator dies at the wrong moment they all wait for it to come back. Calling Safely 1–3 spent three lessons teaching us not to wait on other services. Two-phase commit is waiting, written into the protocol.

So we accept that each step commits on its own, and plan what to do when a later one fails. That's the saga.

## Step 2: choreography or orchestration?
<!-- bite: f427673d-d8b4-4c9c-9ae2-1a13579f5bd5 -->

There are two ways to run the steps.

**Choreography**: no one in charge. Payments publishes `order.paid`; a delivery consumer hears it and books a rider, then publishes `delivery.booked`; the kitchen hears that and starts cooking; if booking fails, a `rider.unavailable` event makes payments refund and orders cancel. Every service reacts to others' events.

**Orchestration**: one orchestrator owns the saga. It remembers where the saga is, sends each step as a command, hears each answer, and decides the next step, including when to undo.

| | Choreography | Orchestration |
|---|---|---|
| Who knows the whole flow | Nobody: it's spread across every service's handlers | The orchestrator: one function |
| "Where is order 42's delivery?" | Piece it together from events | One row |
| Adding a step | Every service that reacts must change | The orchestrator changes |
| Good for | Short flows of 2 or 3 steps, within a team | Longer flows, outside partners, timeouts, compensations |

Mama Put's flow has an outside partner, a deadline, a retry, and four compensations. In choreography, the rule "after 2 failed attempts, cancel and refund" would live in no particular place. So Mama Put **orchestrates**, in the API's worker, because the API owns orders and payments, the two things the saga changes most.

## Seeing both ways
<!-- bite: 6cf0f3dc-b8e2-412f-888d-8234bab1fdc6 -->

The same delivery flow, run two ways.

![Choreography: order.paid is heard by a delivery consumer which books a rider and publishes delivery.booked, which the kitchen hears; failures travel as more events, and no one place holds the flow. Orchestration: the orchestrator in the API worker reads the delivery_sagas row, sends request-booking to Okada Riders, hears booking-confirmed from their webhook, sends start-cooking to the kitchen, and on failure sends the compensations itself.](../../../images/fl10-saga-styles.svg)

## Step 3: delivery orders
<!-- bite: e167c20a-5f5b-49be-b762-7a6b31525616 -->

First, the data. `migrations/021_delivery.sql` (the next number after `020_outbox`):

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

`POST /orders` takes `{ "fulfilment": "delivery", "delivery_address": "..." }` in the guard model (snake_case, this subject's JSON dialect), and the address is validated at the 400 door like every other field. The address is personal data: it stays in the API's database, goes to Okada Riders in the booking (they need it), and never goes into an event.

## Step 3 (continued): the saga's notebook
<!-- bite: 94eccf1d-8865-42f6-8d1a-d9bc270b6605 -->

`022_delivery_sagas.sql`:

```sql
CREATE TABLE delivery_sagas (
  id          uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  order_id    bigint      NOT NULL UNIQUE REFERENCES orders (id),
  state       text        NOT NULL CHECK (state IN
                ('booking', 'booked', 'picked-up', 'delivered', 'compensating', 'cancelled')),
  attempt     integer     NOT NULL DEFAULT 1,
  booking_id  text,                          -- Okada Riders' id for the current attempt
  deadline_at timestamptz,                   -- when the current attempt gives up
  failure     text,                          -- why it is compensating, if it is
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
  kind            text        NOT NULL,      -- 'request-booking', 'start-cooking', ...
  step_key        text        NOT NULL,      -- 'request-booking:1': one command per step and attempt
  payload         jsonb       NOT NULL DEFAULT '{}',
  status          text        NOT NULL DEFAULT 'queued' CHECK (status IN ('queued', 'done', 'failed')),
  attempts        integer     NOT NULL DEFAULT 0,
  next_attempt_at timestamptz NOT NULL DEFAULT now(),
  last_error      text,
  UNIQUE (saga_id, step_key)
);

CREATE TABLE okada_events (                  -- webhook ids already applied (dedupe)
  event_id     text PRIMARY KEY,
  received_at  timestamptz NOT NULL DEFAULT now()
);
```

Three tables, three jobs. `delivery_sagas` is **where we are**: one row per delivery order, `UNIQUE (order_id)` so an order can never have two sagas. `delivery_saga_log` is **how we got here**: every event the saga saw, even ignored ones, which is what support reads when Ada phones. `saga_commands` is **what we still have to do**: steps waiting to run, with retries, the same shape as Payments and Webhooks 3's `webhook_deliveries` and Background Jobs 1's queue. (`okada_events` is the webhook dedupe memory: Okada Riders retries webhooks, and applying one twice must be a no-op.)

## Step 4: the saga as a state machine
<!-- bite: 8f16bd92-a58b-4dd7-a996-197ef38456c7 -->

A saga is a **state machine**: it's in one state, an event arrives, and the event decides the next state and what to do. Six states for the delivery:

1. **booking**: asking Okada Riders for a rider (attempt 1 or 2).
2. **booked**: a rider is confirmed. The kitchen cooks.
3. **picked-up**: the rider has the food. There's no going back from here (part 2 explains).
4. **delivered**: done.
5. **compensating**: undoing, after a failure.
6. **cancelled**: undone. Done, the other way.

The happy path is booking → booked → picked-up → delivered. Part 2 adds every other arrow.

## Seeing the state machine
<!-- bite: 25b12880-3c74-48ce-8955-5377ef8a5bc2 -->

All six states, and the events that move between them.

![The delivery saga states: it starts in booking, booking-accepted stays in booking with the booking id recorded, booking-confirmed for the current attempt moves to booked, picked-up moves to picked-up and delivered to delivered; a rejection or a passed deadline on attempt 1 stays in booking as attempt 2; on attempt 2, or when the customer cancels in booking, it moves to compensating; compensated moves to cancelled; the happy path booking, booked, picked-up, delivered is the only path that delivers food.](../../../images/fl10-saga-states.svg)

## Step 4 (continued): a function that decides
<!-- bite: 3702e747-6b9a-47b5-8e0f-894152e1b3cd -->

The whole flow lives in one **pure function**: no database, no network, no clock. Given the saga and an event, it returns the new state and the commands to send. In this subject the events are pydantic models (the schema language since Input Validation 1) and the saga snapshot is a plain dataclass, because Python has no `Option<T>` for fields that must be *cleared* — the convention, stated aloud since the FastAPI sibling's batch 10 made the same call, is that `Decision.set` is a dict where a key **present with `None` clears the field** and an **absent key leaves it alone**:

```python
# app/delivery/decide.py
from dataclasses import dataclass, field
from typing import Literal

from pydantic import BaseModel, TypeAdapter


@dataclass
class Saga:
    order_id: int
    state: str                       # booking | booked | picked-up | delivered | compensating | cancelled
    attempt: int = 1
    booking_id: str | None = None


class BookingAccepted(BaseModel):
    type: Literal["booking-accepted"] = "booking-accepted"
    attempt: int
    booking_id: str


class BookingConfirmed(BaseModel):
    type: Literal["booking-confirmed"] = "booking-confirmed"
    attempt: int
    booking_id: str
    rider_name: str
    eta_minutes: int


class BookingRejected(BaseModel):
    type: Literal["booking-rejected"] = "booking-rejected"
    attempt: int
    booking_id: str
    reason: str


class DeadlinePassed(BaseModel):
    type: Literal["deadline-passed"] = "deadline-passed"
    attempt: int


class CustomerCancelled(BaseModel):
    type: Literal["customer-cancelled"] = "customer-cancelled"


class PickedUp(BaseModel):
    type: Literal["picked-up"] = "picked-up"
    booking_id: str


class Delivered(BaseModel):
    type: Literal["delivered"] = "delivered"
    booking_id: str


class Compensated(BaseModel):
    type: Literal["compensated"] = "compensated"


SagaEvent = BookingAccepted | BookingConfirmed | BookingRejected | DeadlinePassed \
    | CustomerCancelled | PickedUp | Delivered | Compensated
_saga_event = TypeAdapter(SagaEvent)     # a union alias has no model_validate of its own (WebSockets 1)


@dataclass
class Command:
    kind: str
    payload: dict = field(default_factory=dict)


@dataclass
class Decision:
    state: str
    set: dict = field(default_factory=dict)      # present-None clears; absent leaves
    commands: list[Command] = field(default_factory=list)
    ignored: bool = False


MAX_ATTEMPTS = 2
WINDOW_MINUTES = 10            # per attempt


def decide(s: Saga, e: SagaEvent) -> Decision:
    if s.state == "booking":
        if isinstance(e, BookingAccepted) and e.attempt == s.attempt:
            return Decision("booking", {"booking_id": e.booking_id}, [])
        if (isinstance(e, BookingConfirmed) and e.attempt == s.attempt
                and (s.booking_id is None or e.booking_id == s.booking_id)):
            return Decision("booked", {"booking_id": e.booking_id}, [
                Command("start-cooking"),
                Command("publish", {"type": "delivery.booked",
                                    "rider_name": e.rider_name,
                                    "eta_minutes": e.eta_minutes}),
            ])
        return failures(s, e)          # part 2
    if s.state == "booked":
        if isinstance(e, PickedUp) and e.booking_id == s.booking_id:
            return Decision("picked-up", {}, [
                Command("mark-collected"),
                Command("publish", {"type": "delivery.picked-up"}),
            ])
    elif s.state == "picked-up":
        if isinstance(e, Delivered) and e.booking_id == s.booking_id:
            return Decision("delivered", {}, [])
    else:
        return after_the_end(s, e)     # part 2
    return Decision(s.state, {}, [], ignored=True)
```

Why does a confirmation match on the **attempt**, and not only the booking id? Because Okada Riders' webhook can arrive before our own call's answer does: their server confirms in a second, while our runner is still applying `booking-accepted`. Matching on the attempt lets a confirmation for the current attempt count even then.

Look at what isn't here: no SQL, no network, no clock. That's the point. Every rule of the delivery flow can be tested with a table of "this saga, this event, expect this", hundreds of cases a second, with no containers. And every event that doesn't fit (a confirmation for an old booking, a `picked-up` before `booked`) falls through to `ignored=True`: logged, and nothing changes. (The `set`-dict convention is the one real disagreement with the Express sibling's `Partial<SagaFields>`: TypeScript distinguishes "absent" from "explicitly null" in the type; Python dicts make you state the same distinction yourself — present-`None` clears, absent leaves — and `save_state` below is written to honour exactly that.)

## Step 5: applying an event
<!-- bite: bb38a0f0-f587-4cf8-9c45-7f780402e4d3 -->

One function moves a saga, `app/delivery/sagas.py`, and it's the only code that writes `delivery_sagas`. It runs on a pooled psycopg connection inside an explicit transaction (the shape since Transactions and Isolation 1):

```python
import json

from psycopg.rows import dict_row

from app.delivery.decide import _saga_event, decide


def apply_event(pool, saga_id: str, raw_event: dict) -> dict:
    event = _saga_event.validate_python(raw_event)
    with pool.connection() as conn:
        with conn.transaction():
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    "SELECT * FROM delivery_sagas WHERE id = %s FOR UPDATE", (saga_id,))
                saga_row = cur.fetchone()
            saga = Saga(order_id=saga_row["order_id"], state=saga_row["state"],
                        attempt=saga_row["attempt"], booking_id=saga_row["booking_id"])
            decision = decide(saga, event)
            conn.execute(
                "INSERT INTO delivery_saga_log (saga_id, event, from_state, to_state, ignored) "
                "VALUES (%s, %s::jsonb, %s, %s, %s)",
                (saga_id, json.dumps(raw_event), saga.state, decision.state, decision.ignored))
            if decision.ignored:
                return {"state": decision.state, "ignored": True}
            save_state(conn, saga_row, decision)
            for command in decision.commands:
                queue_command(conn, saga_id, command, attempt=saga.attempt)
            return {"state": decision.state, "ignored": False}


def save_state(conn, saga_row, decision) -> None:
    # Present-None clears; absent leaves. Only these columns may ever be set.
    assignments, params = [], []
    if "booking_id" in decision.set:
        assignments.append("booking_id = %s"); params.append(decision.set["booking_id"])
    if "attempt" in decision.set:
        assignments.append("attempt = %s"); params.append(decision.set["attempt"])
    if "failure" in decision.set:
        assignments.append("failure = %s"); params.append(decision.set["failure"])
    if "deadline_minutes" in decision.set:      # decide never reads a clock; the DB does
        assignments.append("deadline_at = now() + (%s || ' minutes')::interval")
        params.append(str(decision.set["deadline_minutes"]))
    assignments.append("state = %s"); params.append(decision.state)
    assignments.append("updated_at = now()"); params.append(saga_row["id"])
    conn.execute(f"UPDATE delivery_sagas SET {', '.join(assignments)} WHERE id = %s", params)


def step_key_for(command, attempt: int) -> str:
    if command.kind == "request-booking":
        return f"request-booking:{command.payload['attempt']}"
    if command.kind == "publish":
        return f"publish:{command.payload['type']}"
    if command.kind == "cancel-booking":
        return f"cancel-booking:{command.payload['booking_id']}"
    return command.kind


def queue_command(conn, saga_id: str, command, attempt: int) -> None:
    conn.execute(
        "INSERT INTO saga_commands (saga_id, kind, step_key, payload) VALUES (%s, %s, %s, %s::jsonb) "
        "ON CONFLICT (saga_id, step_key) DO NOTHING",
        (saga_id, command.kind, step_key_for(command, attempt), json.dumps(command.payload)))
```

`FOR UPDATE` is Transactions and Isolation 1's lesson: Okada Riders' confirmation and our deadline sweep can arrive at the same moment, and without the lock both would read `booking` and both would decide. With it, the second waits, then reads whatever the first wrote.

The state change and its commands commit **together**. It's the outbox idea from Splitting Out 2 again: "the saga moved to booked" and "start cooking" can't be saved one without the other. `step_key` is `kind` plus the attempt (`request-booking:2`) or just the kind (`start-cooking`), so applying the same event twice can never queue the same step twice.

The saga **starts** inside Payments and Webhooks 2's `mark_succeeded`: for a delivery order, the same transaction that marks the payment succeeded also sets the order to `awaiting-rider`, inserts the saga row in `booking` with a deadline 10 minutes ahead, and queues `request-booking:1` — on that transaction's own connection, the ledger-`post` rule. Paid and "a rider will be looked for" are one commit.

## Step 6: running commands
<!-- bite: 6684c703-ba68-478d-bb94-172d28409e97 -->

A loop thread in the API's `worker.py` runs due commands, beside the relay and job loops: claim with `FOR UPDATE SKIP LOCKED`, run, then mark `done`, or set `next_attempt_at` with backoff and try again later. `app/delivery/commands.py`:

```python
def run_request_booking(deps, saga_row, command_row) -> None:
    order = deps.orders.for_delivery(saga_row["order_id"])
    answer = deps.okada.book(
        idempotency_key=f"{saga_row['id']}:{command_row['payload']['attempt']}",
        reference=f"mama-put-{saga_row['order_id']}-a{command_row['payload']['attempt']}",
        dropoff_address=order["delivery_address"], phone=order["customer_phone"],
        ready_in_minutes=25)
    apply_event(deps.pool, saga_row["id"],
                {"type": "booking-accepted", "attempt": command_row["payload"]["attempt"],
                 "booking_id": answer["booking_id"]})


RUN = {
    "request-booking": run_request_booking,
    "start-cooking": lambda deps, s, c: deps.orders.set_status_from(
        s["order_id"], "awaiting-rider", "pending"),
    "mark-collected": lambda deps, s, c: deps.orders.set_status_from(
        s["order_id"], "ready", "collected"),
    "publish": lambda deps, s, c: deps.outbox.add_once(
        c["id"], c["payload"]["type"], 1, {"order_id": s["order_id"]}),
    # cancel-booking, release-order, refund-payment: part 2
}
```

Every command must be safe to run twice, because the loop can crash after running one and before marking it `done`:

1. **`request-booking`** sends an `Idempotency-Key`, so Okada Riders returns the same booking for a repeat (the same deal as Idempotency 1, from the other side).
2. **`start-cooking`** moves the order only **from** `awaiting-rider`: a second run finds it already `pending` and changes nothing.
3. **`publish`** writes to the outbox using the **command's own id** as the event id, with `ON CONFLICT (id) DO NOTHING` (`add_once`). Run twice, the second insert changes nothing: one command, one event, however often it runs.

`deps.okada` is a client built with Calling Safely 1's habits: a 3-second deadline per call (the sync httpx timeout with all four phases named), up to 3 tries with backoff for `POST` (safe because of the idempotency key) via `with_retry`'s shape, and its own circuit breaker from Calling Safely 2, so a down Okada Riders fails fast instead of piling up. It is built in the worker's composition root and injected — never module-global.

## Step 7: hearing back from Okada Riders
<!-- bite: 2adb545c-e3ac-45cf-8f4f-a7ab5b9b8d0e -->

Okada Riders tells us what happened with a signed webhook to `POST /webhooks/okada-riders`, exactly like Paystack's in Payments and Webhooks 2: raw body via `request.get_data()`, HMAC over `timestamp.body` with the secret they gave us (`compare_digest`), reject anything older than 5 minutes, skip event ids we've seen (`okada_events`). Then it turns their event into ours:

```python
@app.post("/webhooks/okada-riders")
def okada_webhook():
    raw = request.get_data()                       # exact bytes, before any parsing
    # ... signature + freshness checks (401 / 400 in this subject's door dialect) ...
    body = json.loads(raw)
    saga_id = sagas.id_for_booking(body["data"]["booking_id"])   # or by reference, for safety
    if saga_id is None:
        return "", 200                             # not ours, or too old: say thanks, do nothing
    event = to_saga_event(body)                    # booking.confirmed -> booking-confirmed, attempt from reference
    apply_event(pool, saga_id, event)
    return "", 200
```

The route answers 200 once the event is applied, never before: if `apply_event` raises, the 500 makes Okada Riders retry, and the saga hears the news later instead of never. The route is deliberately undocumented in flasgger (the Paystack and GraphQL precedents), so the contract pin stays **57** through this lesson.

## Seeing the happy path
<!-- bite: 8ba8a87b-6077-420f-8b28-be8b87818780 -->

Ada's delivery order, all the way.

![Ada pays at 12:00: one transaction marks the payment, sets order 42 to awaiting-rider, starts the saga in booking and queues request-booking:1; the command runner calls Okada Riders with the saga idempotency key and gets booking ok-881; at 12:02 their signed booking.confirmed moves the saga to booked, which queues start-cooking and publish delivery.booked; the order becomes pending and the kitchen cooks; at 12:31 picked-up moves it to picked-up and marks the order collected; at 12:48 delivered ends it.](../../../images/fl10-saga-happy.svg)

## The Python in this lesson
<!-- bite: 6e4fce2e-71ca-4bb9-ac61-d219028d6f47 -->

1. **`TypeAdapter(SagaEvent)` for the union alias**: a `X | Y` alias of pydantic models has no `model_validate` of its own, so the adapter is built once at module level — the same catch WebSockets 1 hit with its chat protocol, and the same fix.
2. **`isinstance(e, BookingConfirmed)` narrowing**: after the check, Python's readers (and you) know `e.rider_name` exists. The discriminated `type` literals are in the models for JSON round-trips through the log table; the decision branches on types.
3. **`f"UPDATE ... SET {', '.join(assignments)} ..."` with every value a `%s` parameter**: the column *names* are chosen from a fixed allow-list in this function (Listing 1's rule — identifiers can never be parameters), and every value still travels as a bound parameter. Nothing from an event ever reaches the SQL text.
4. **`ON CONFLICT (saga_id, step_key) DO NOTHING`**: the step key is the idempotency of the command queue itself. `apply_event` can be called with the same event twice (a retried webhook) and the second call queues nothing new.

## Your project so far
<!-- bite: 11295b86-ea89-4dce-8664-ab8fd66ad6a6 -->

```text
mama-put/
└── app/
    ├── migrations/
    │   ├── 021_delivery.sql             ← NEW: fulfilment, delivery_address, awaiting-rider and cancelled
    │   └── 022_delivery_sagas.sql       ← NEW: delivery_sagas, delivery_saga_log, saga_commands, okada_events
    ├── delivery/
    │   ├── decide.py                     ← NEW: the pure state machine (pydantic events)
    │   ├── sagas.py                      ← NEW: apply_event, the only writer of delivery_sagas
    │   ├── commands.py                   ← NEW: the command runner and each step
    │   ├── okada_client.py               ← NEW: book and cancel, with deadlines, retries and a breaker
    │   └── okada_webhook.py              ← NEW: signed webhooks to saga events
    ├── payments/                         ← mark_succeeded starts the saga for delivery orders
    ├── orders/                           ← fulfilment and address on POST /orders
    └── worker.py                         ← runs the saga command loop beside relay + jobs
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 849d45f2-d9ee-49f2-8e09-bd338af5e525 -->

1. **Reaching for a distributed transaction.** Outside APIs won't take part, and the locks wait on the network. Plan compensations instead.
2. **The flow spread across handlers.** With choreography for a long flow, no one place says what happens when step 3 fails. Orchestrate when there are outside partners, deadlines or compensations.
3. **Deciding inside the I/O.** If the rules live between database calls, they can only be tested with everything running. Keep `decide` pure.
4. **Saving the state and sending the step separately.** A crash between them loses the step. Commit the state and its commands together.
5. **Steps that aren't safe to repeat.** Every command will run twice one day. Use idempotency keys and "only from this state" updates.

## Limits and tradeoffs
<!-- bite: 64255db1-d670-4e79-96bd-0c68671752c1 -->

1. **The log table is the only witness.** `delivery_saga_log` grows one row per event forever; at Mama Put's volume that's nothing, but it is a table someone must eventually archive, and the subject is honest that nobody has written that job yet.
2. **Commands retry with backoff, but "done" is a guess at the edges.** A `request-booking` that keeps failing backs off and retries — through part 2's deadline machinery, not forever. The happy path here deliberately leaves the give-up rules to part 2, where they belong.
3. **One saga per order is enforced by `UNIQUE (order_id)`.** A second delivery attempt for the same order after cancellation needs a new order row, not a resurrected saga — a product decision wearing a constraint's clothes, written down here so nobody "fixes" it blindly.

## Check your understanding
<!-- bite: defd4b8f-f2e7-47ab-99a4-1744b5b0b691 -->

Try each one before you open the answer.

1. <!-- q: open id="f32bb919" -->
   Give two reasons from the lesson why Mama Put doesn't use two-phase commit across Postgres and Okada Riders.

   <details><summary>Answer</summary>

   Okada Riders' API doesn't take part: it can't prepare a booking, hold it locked and wait for our word, and nor can Paystack. And two-phase commit holds locks while waiting on the network, so every system waits for the slowest, and all of them wait if the coordinator dies at the wrong moment.

   </details>

2. <!-- q: mcq id="a703506c" -->
   Which is the best reason Mama Put orchestrates its delivery saga rather than using choreography?

   - [x] The flow has an outside partner, a deadline, a retry and compensations, and orchestration keeps all those rules in one function
   - [ ] Choreography can't use events
   - [ ] Orchestration needs no database
   - [ ] Choreography is never used in real systems

   <details><summary>Answer</summary>

   With several failure rules, choreography spreads them across every service's handlers with no one place that says what happens when booking fails twice. Orchestration puts them in `decide`. Choreography is fine, and common, for short flows.

   </details>

3. <!-- q: mcq id="8f288ca1" -->
   A saga is in `booking` on attempt 2, with `booking_id = "ok-905"`. The event `{type: "booking-confirmed", attempt: 1, booking_id: "ok-881"}` arrives. What does this lesson's `decide` return?

   - [x] The same state, no commands, `ignored: true`
   - [ ] `booked`, with `start-cooking`
   - [ ] `compensating`
   - [ ] It raises an error

   <details><summary>Answer</summary>

   It's ignored. The confirmation is for attempt 1, and the saga is on attempt 2, so it isn't the current booking. It's logged in `delivery_saga_log` with `ignored = true`, and nothing changes. But a rider really was confirmed for `ok-881`; part 2 adds the rule that cancels it.

   </details>

4. <!-- q: open id="0f40e2c1" -->
   The command runner calls Okada Riders for `request-booking:1`, gets `ok-881` back, and crashes before marking the command done. What happens when it runs again, and why doesn't Ada end up with two riders?

   <details><summary>Answer</summary>

   The command is still `queued`, so it runs again and calls Okada Riders with the same `Idempotency-Key` (`<saga id>:1`). Okada Riders returns the same booking, `ok-881`, instead of making a new one. `booking-accepted` is applied again and sets the same `booking_id`. One rider.

   </details>

5. <!-- q: mcq id="d405eacc" -->
   Why does `apply_event` load the saga with `SELECT ... FOR UPDATE`?

   - [x] So two events for one saga, like a confirmation and a deadline, are decided one after the other, each seeing the other's result
   - [ ] So the saga can't be read by the kitchen screen
   - [ ] Because `decide` writes to the database
   - [ ] To make the query faster

   <details><summary>Answer</summary>

   Without the lock, both events could read `booking` and both decide, one moving to `booked` and the other starting another attempt. With it, the second waits for the first to commit, then decides from the new state.

   </details>

6. <!-- q: gap id="c7a4e02d" answers="request-booking:2" -->
   A `request-booking` command for attempt 2 is queued with step key `request-booking:___`.

   <details><summary>Answer</summary>

   `request-booking:2` — kind plus attempt. The step key is what `ON CONFLICT DO NOTHING` dedupes on, so applying the same event twice can never queue the same step twice.

   </details>

7. <!-- q: open id="743b870c" -->
   `decide` returns `Decision("booking", {"attempt": 2, "booking_id": None})` for some event (part 2's shape). Which fields does `save_state` change, and which does it leave alone — and why is `booking_id` present at all?

   <details><summary>Answer</summary>

   It sets `attempt` to 2 and `booking_id` to NULL (present-with-`None` clears), and leaves every unlisted column — `failure`, `deadline_at` — untouched. `booking_id` is present precisely because attempt 2 must start with *no* booking: without an explicit clear, the old attempt's id would linger and the next confirmation would be matched against the wrong rider. Present-`None` clears, absent leaves: that is the whole convention.

   </details>

8. <!-- q: mcq id="c3f79438" -->
   The `publish` command runs twice (crash after the outbox write, before marking done). How many `delivery.booked` events exist?

   - [x] One: `add_once` inserts with the command's own id as the event id and `ON CONFLICT DO NOTHING`, so the second run inserts nothing
   - [ ] Two, and notifications sends two texts
   - [ ] Zero: the second run deletes the first
   - [ ] One per attempt

   <details><summary>Answer</summary>

   One. The event's identity *is* the command row's id, assigned when the command was queued — so re-running the command re-attempts the same insert, which the conflict clause turns into a no-op. One command, one event, however often it runs.

   </details>

9. <!-- q: open id="09badce2" -->
   Why does the Okada webhook route answer 200 only *after* `apply_event`, and what answers instead on failure?

   <details><summary>Answer</summary>

   If `apply_event` raises, the 500 makes Okada Riders retry the webhook, and the saga hears the confirmed booking later instead of never. Answering 200 first would ack news the saga lost — the same ack-after-handling rule as Splitting Out 3's consumer, at a webhook's door.

   </details>

10. <!-- q: exact id="5a84fb92" answer="2" -->
    How many attempts does a delivery saga make before giving up (`MAX_ATTEMPTS`), each with a 10-minute window?

    <details><summary>Answer</summary>

    2 attempts, about 20 minutes in all at most. Part 2 wires what happens when both are spent: compensate — cancel, release, refund, publish.

    </details>

## Practice
<!-- bite: e55592ab-0da7-4545-8cb5-c46ee71e4c80 -->

1. Add `021` and `022`, and `fulfilment` and `delivery_address` to `POST /orders`.
2. Write `decide` for the happy path, with a table test of at least 8 cases, including ignored ones.
3. Write `apply_event`, the command runner, and the four happy-path commands.
4. Write a fake Okada Riders (a small Flask app on another port) that accepts a booking and, a few seconds later, sends signed `booking.confirmed`, `booking.picked_up` and `booking.delivered` webhooks.
5. Start the saga in `mark_succeeded`.

**Done when** a paid delivery order goes `awaiting-rider`, then `pending` when the fake confirms, then `collected`; `delivery_saga_log` shows every event in order; sending the fake's `booking.confirmed` twice leaves one `start-cooking` command; and killing the worker in the middle of a booking and restarting it books one rider, not two.

## Before moving on
<!-- bite: 5c2f29fa-e871-4e5e-8c97-9dfe6e982eaf -->

Ada's delivery now runs as a saga: one row that knows where it is, one pure function that knows the rules, and commands that survive crashes and repeats. When everything works, it's quietly reliable.

But this whole lesson was the happy path. What if Okada Riders has no riders at lunch? What if they never answer? What if they say yes after we've given up? And once we've taken Ada's money and counted her plates, how exactly do we give all of it back?

**Next:** [[backend/frameworks/flask/07-more-than-one-service/072-sagas-2|Sagas 2: When No Rider Comes]]. Rejections, deadlines, a second try, compensations that always finish, and the point of no return.

## Related
<!-- bite: 5f33da7e-c5db-497d-a92f-e57bd4ad8e92 -->

- [[backend/12-microservices/06-sagas-1/index|Sagas 1]] — steps and compensations, from the start
- [[backend/frameworks/flask/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]] — the signed-webhook checks Okada Riders' webhooks reuse
- [[backend/frameworks/flask/07-more-than-one-service/070-api-gateway|Previous: API Gateway]]

## About this lesson
<!-- bite: 5b349771-6681-4661-b958-21fb166a89af -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/071-sagas-1|Sagas 1]] in Flask idiom (orchestration in `worker.py`'s threads beside the relay and job loops, over the sync psycopg repositories; `decide` pure over **pydantic event models** discriminated by `Literal` type fields and validated through a `TypeAdapter` union — WebSockets 1's catch, reused — with the `set` dict convention pinned aloud: present-`None` clears, absent leaves, since Python has no `Option`; `apply_event` on a pooled connection's transaction with `FOR UPDATE`, state and commands committed together, column names from a fixed allow-list with all values bound; migrations `021_delivery`/`022_delivery_sagas` — this subject's next numbers after `020_outbox`; Okada webhook read with `request.get_data()` and left undocumented in flasgger by stated choice), and not run as a whole. Verified in scratch while writing: the `delivery_needs_address` and status constraints, the steps' SQL shapes (including part 2's release-order single-statement update, run once and then as a no-op), and a 4,000-sequence seeded simulation through this `decide` shape keeping the never-both and refund-at-most-once rules. The full paid-delivery walk against a fake Okada Riders is queued in LIVE-RUNS. No documented routes added; pin stays 57.
- **Level:** Advanced. Lesson 71, part 1 of 2 on sagas, in [[backend/frameworks/flask/index|Flask]]. Covers why two-phase commit doesn't fit outside APIs, choreography and orchestration compared, delivery orders with `awaiting-rider`, the saga's state, log and command tables, a pure `decide` function as a state machine over pydantic events, `apply_event` committing state and commands together under `FOR UPDATE`, a command runner whose steps are safe to repeat, and Okada Riders' signed webhooks driving the saga.
