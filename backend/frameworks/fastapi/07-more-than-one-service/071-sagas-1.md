---
id: 3eb41660-50b1-4d85-a649-49cc4e1b2b43
---

# Sagas 1: Booking a Rider, Step by Step

**A saga is a long piece of work split into steps, each a small transaction of its own, where every step that can be undone has a compensating step that undoes it.**

## Before you start
<!-- bite: 55e8318b-ac1e-4fa9-a25b-a5b9f8ea21ce -->

You should have the gateway from [[backend/frameworks/fastapi/07-more-than-one-service/070-api-gateway|API Gateway]], the safe calls from [[backend/frameworks/fastapi/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2]] (deadlines, retries and the breaker), Payments and Webhooks 2's signed webhooks, and the refunds from [[backend/frameworks/fastapi/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]].

The idea is taught in the core's [[backend/12-microservices/05-distributed-transactions/index|Distributed Transactions]] and [[backend/12-microservices/06-sagas-1/index|Sagas 1]]; these two lessons build Mama Put's.

After this lesson you will be able to:

1. Explain why a flow across services can't be one transaction, and what a saga does instead.
2. Choose between choreography and orchestration, and say why Mama Put orchestrates.
3. Write a saga as a state machine: a table that remembers where it is, and a pure function that decides what happens next.
4. Run its steps as commands that survive crashes, and move it on from a partner's webhooks.

## What a saga is
<!-- bite: 748eb83e-c40f-414a-ba09-c92c7dcf3df9 -->

Mama Put starts delivering. After Ada pays, a rider has to be booked with Okada Riders before the kitchen cooks, or the food goes cold waiting. But Okada Riders' system isn't our database. So how do you make "paid, then rider booked, then cooked" happen reliably, when no transaction can cover all of it? **If a later step fails, the saga runs the compensations for the steps already done, in reverse, so the system ends up consistent without ever holding one transaction across everything.** It trades "all or nothing, instantly" for "all, or everything undone, eventually".

This is part 1 of 2 on sagas. This part builds the delivery saga and runs its happy path: paid, rider booked, cooked, picked up, delivered. Part 2 makes it fail, every way it can, and undoes it properly.

## Where we stopped
<!-- bite: 8f116cb9-6748-44b0-aba3-844699d3ec73 -->

Until now, Mama Put has been pick-up only: pay, wait for "ready", come and collect. Mama has a new rule for **delivery**:

1. A delivery order is paid for like any other.
2. The kitchen does **not** start cooking it until a rider is booked with Okada Riders. Jollof that waits 40 minutes for a rider is jollof nobody wants.
3. If no rider can be found within about 20 minutes, the order is cancelled, Ada gets all her money back, and she's told why.

That's four systems in one flow: our Postgres (the order, the plates), Okada Riders' booking API, Paystack (a refund, if it fails), and notifications (telling Ada). In Data with PostgreSQL 3 a transaction made "take a portion, write the order" all or nothing. Nothing like that exists across four systems. Okada Riders won't hold a lock in their database while we decide what to do in ours.

## Think of it like this
<!-- bite: 4081378c-fb48-4dae-afd8-fecae3606b98 -->

Planning a wedding is a saga.

You book the hall, then the caterer, then the band. Each is its own agreement, paid and confirmed on its own. If the band can't come and no other band is free, you don't pretend the other bookings never happened. You **cancel** them, one by one: call the caterer, call the hall, ask for your deposits back. Some cancellations cost something (the hall keeps ₦20,000). The end state is still clean: no wedding, no bookings, the money accounted for.

And someone keeps a notebook: what's booked, what's confirmed, what's been cancelled. Without it, after a long week, nobody knows whether the caterer was ever told.

**Where the picture stops working.** At a wedding, the planner decides on the day. Our saga is a program that can crash between any two lines, so the notebook isn't a nice extra: it's the only way the saga knows where it is when it starts again.

## Terms used in this lesson
<!-- bite: 7492f084-0773-407e-8cd0-0a3a0c887a6c -->

1. **Saga**: This is a long piece of work split into local transactions, with a compensation for each step that can be undone.
2. **Compensation**: This is a step that undoes an earlier step's effect, such as cancelling a booking or refunding a payment. It's a new action, not a rollback: the earlier step really happened.
3. **Choreography**: This is a saga with no one in charge: each service listens for events and reacts with its own step.
4. **Orchestration**: This is a saga with one coordinator, the orchestrator, that keeps the saga's state and tells each part what to do next.
5. **Command**: This is a request for one step to be done, such as "book a rider for order 42, attempt 1". Splitting Out a Microservice 1 contrasted it with an event.

## Step 1: why not one transaction?
<!-- bite: acbff88f-053b-4f8c-8033-c68404fb89c3 -->

There are protocols for transactions across systems. The classic one is **two-phase commit**: a coordinator asks every system "can you commit?", each one locks what it changed and says yes, and then the coordinator tells them all to commit. Two reasons it's no use here:

1. **Okada Riders doesn't take part.** Their API books a rider. It doesn't offer "prepare a booking, hold it locked, and wait for my word". Neither does Paystack. Almost no outside API does.
2. **Even inside, it holds locks across the network.** Every system waits, locked, for the slowest one, and if the coordinator dies at the wrong moment they all wait for it to come back. Calling Other Services Safely 1–3 spent three lessons teaching us not to wait on other services. Two-phase commit is waiting, written into the protocol.

So we accept that each step commits on its own, and plan what to do when a later one fails. That's the saga.

## Step 2: choreography or orchestration?
<!-- bite: da3e5d59-14f4-4553-b4e1-aac0f09b76dc -->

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
<!-- bite: 581ce334-2775-4f33-842e-43efb9eb55df -->

The same delivery flow, run two ways — in this subject, choreography would ride the `events:orders` stream from Splitting Out 2, while orchestration keeps one `delivery_sagas` row as the notebook.

![Choreography: order.paid is heard by a delivery consumer which books a rider and publishes rider.booked, which the kitchen hears; failures travel as more events, and no one place holds the flow. Orchestration: the orchestrator in the API worker reads the delivery_sagas row, sends request-booking to Okada Riders, hears booking-confirmed from their webhook, sends start-cooking to the kitchen, and on failure sends the compensations itself](../../../images/fa-saga-states.svg)

## Step 3: delivery orders
<!-- bite: 69d5c723-476d-41f5-b085-d47f30c35056 -->

First, the data. `api/migrations/021_delivery.sql` (the API's sequence continues after `020_outbox.sql`):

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

Two new statuses (the `cancelled` one arrived in MCP in Production 1's migration for the unpaid canceller and is reused here). **`awaiting-rider`**: paid, plates counted against the kitchen's 30-plate limit, but not to be cooked yet.

`POST /v2/orders` takes `{ "fulfilment": "delivery", "delivery_address": "..." }`. The address is personal data: it stays in the API's database, goes to Okada Riders in the booking (they need it), and never goes into an event.

## Step 3 (continued): the saga's notebook
<!-- bite: 415cceba-d0f3-4a65-be8a-8ab2ce4f201b -->

`api/migrations/022_delivery_sagas.sql`:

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
CREATE INDEX delivery_saga_log_saga_idx ON delivery_saga_log (saga_id, at);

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

Three tables, three jobs. `delivery_sagas` is **where we are**: one row per delivery order, `UNIQUE (order_id)` so an order can never have two sagas. `delivery_saga_log` is **how we got here**: every event the saga saw, even ignored ones, which is what support reads when Ada phones. `saga_commands` is **what we still have to do**: steps waiting to run, with retries, the same shape as Payments and Webhooks 3's `webhook_deliveries` — Background Jobs 1's claimed-rows machinery, pointed at saga steps.

## Step 4: the saga as a state machine
<!-- bite: c3ff73f2-3e66-4664-bc89-193e9fa48ec1 -->

A saga is a **state machine**: it's in one state, an event arrives, and the event decides the next state and what to do. Six states for the delivery:

1. **booking**: asking Okada Riders for a rider (attempt 1 or 2).
2. **booked**: a rider is confirmed. The kitchen cooks.
3. **picked-up**: the rider has the food. There's no going back from here (part 2 explains).
4. **delivered**: done.
5. **compensating**: undoing, after a failure.
6. **cancelled**: undone. Done, the other way.

The happy path is booking → booked → picked-up → delivered. Part 2 adds every other arrow.

## Seeing the state machine
<!-- bite: 37bfec3e-eecb-44a3-a6da-808b99f69659 -->

All six states, and the events that move between them.

![The delivery saga's states: booking, with booking-accepted staying in booking; booking-confirmed moves to booked; picked-up moves to picked-up and delivered to delivered; a rejection or a deadline on attempt 1 stays in booking as attempt 2; on attempt 2, or when the customer cancels, it moves to compensating; compensated moves to cancelled; picked-up is the pivot after which there is no undo](../../../images/fa-saga-states.svg)

## Step 4 (continued): a function that decides — pure, over Pydantic events
<!-- bite: 3a063aea-ccf9-4e1c-94ad-b1593503ee9e -->

The whole flow lives in one **pure function**: no database, no network, no clock. Given the saga and an event, it returns the new state and the commands to send. `api/app/delivery/decide.py`. Events are a Pydantic tagged union (the GraphQL 2 and WebSockets 1 discriminator shape, reused), and the saga itself is a dataclass:

```python
from dataclasses import dataclass
from typing import Annotated, Literal, Union

from pydantic import BaseModel, Field


@dataclass
class Saga:
    id: str
    order_id: int
    state: str                      # booking | booked | picked-up | delivered | compensating | cancelled
    attempt: int = 1
    booking_id: str | None = None
    failure: str | None = None


class BookingAccepted(BaseModel):
    type: Literal["booking-accepted"]
    attempt: int
    booking_id: str


class BookingConfirmed(BaseModel):
    type: Literal["booking-confirmed"]
    attempt: int
    booking_id: str
    rider_name: str
    eta_minutes: int


class BookingRejected(BaseModel):
    type: Literal["booking-rejected"]
    attempt: int
    booking_id: str
    reason: str


class DeadlinePassed(BaseModel):
    type: Literal["deadline-passed"]
    attempt: int


class CustomerCancelled(BaseModel):
    type: Literal["customer-cancelled"]


class PickedUp(BaseModel):
    type: Literal["picked-up"]
    booking_id: str


class Delivered(BaseModel):
    type: Literal["delivered"]
    booking_id: str


class Compensated(BaseModel):
    type: Literal["compensated"]


SagaEvent = Annotated[
    Union[BookingAccepted, BookingConfirmed, BookingRejected, DeadlinePassed,
          CustomerCancelled, PickedUp, Delivered, Compensated],
    Field(discriminator="type"),
]
```

Commands are plain dataclasses (`RequestBooking`, `StartCooking`, …), and a `Decision` carries the new state, a `set` dict of fields to change, and the commands. One Python honesty point, because other languages have a type for it and Python doesn't: there is no `Option` type here. "Clear this field" is represented by the key being **present with value `None`** in `set` (`{"booking_id": None}`), while "leave it alone" is the key being **absent**. `save_state` applies exactly the keys present — present-`None` clears, absent leaves. That convention is the whole lesson; write it in the docstring, because a reader from an `Option`-typed language will look for the type and should find the rule instead.

```python
MAX_ATTEMPTS = 2
WINDOW_MINUTES = 10            # per attempt


@dataclass
class Decision:
    state: str
    set: dict                  # field -> new value; present-None CLEARS, absent leaves alone
    commands: list
    ignored: bool = False


def decide(s: Saga, e: SagaEvent) -> Decision:
    if s.state == "booking":
        if isinstance(e, BookingAccepted) and e.attempt == s.attempt:
            return Decision("booking", {"booking_id": e.booking_id}, [])
        if isinstance(e, BookingConfirmed) and e.attempt == s.attempt and (
            s.booking_id is None or e.booking_id == s.booking_id
        ):
            return Decision("booked", {"booking_id": e.booking_id},
                            [StartCooking(), Publish("delivery.booked")])
        return failures(s, e)                       # part 2
    if s.state == "booked":
        if isinstance(e, PickedUp) and e.booking_id == s.booking_id:
            return Decision("picked-up", {}, [MarkCollected(), Publish("delivery.picked-up")])
    elif s.state == "picked-up":
        if isinstance(e, Delivered) and e.booking_id == s.booking_id:
            return Decision("delivered", {}, [])
    else:
        return after_the_end(s, e)                  # part 2
    return Decision(s.state, {}, [], ignored=True)
```

Why does a confirmation match on the **attempt**, and not only the booking id? Because Okada Riders' webhook can arrive before our own call's answer does: their server confirms in a second, while our runner is still applying `booking-accepted`. Matching on the attempt lets a confirmation for the current attempt count even then.

Look at what isn't here: no `await`, no SQL, no network, no clock read. That's the point. Every rule of the delivery flow can be tested with a table of "this saga, this event, expect this", hundreds of cases a second, with no containers. And every event that doesn't fit (a confirmation for an old booking, a `picked-up` before `booked`) falls through to `ignored=True`: logged, and nothing changes.

## Step 5: applying an event
<!-- bite: 72ed1694-e69a-4b27-a9f8-565f74dcaed3 -->

One function moves a saga, `api/app/delivery/sagas.py`, and it's the only code that writes `delivery_sagas`:

```python
async def apply_event(pool, saga_id: str, event: SagaEvent) -> Decision:
    async with pool.acquire() as conn:
        async with conn.transaction():
            saga = await load_for_update(conn, saga_id)       # SELECT ... FOR UPDATE: one event at a time
            decision = decide(saga, event)
            await conn.execute(
                """INSERT INTO delivery_saga_log (saga_id, event, from_state, to_state, ignored)
                   VALUES ($1, $2::jsonb, $3, $4, $5)""",
                saga_id, event.model_dump_json(), saga.state, decision.state, decision.ignored,
            )
            if decision.ignored:
                return decision
            await save_state(conn, saga, decision)            # applies decision.set: present-None clears
            for command in decision.commands:
                await queue_command(conn, saga, command)      # INSERT ... ON CONFLICT (saga_id, step_key) DO NOTHING
            return decision
```

`FOR UPDATE` is Transactions and Isolation 1's lesson: Okada Riders' confirmation and our deadline sweep can arrive at the same moment, and without the lock both would read `booking` and both would decide. With it, the second waits, then reads whatever the first wrote.

The state change and its commands commit **together**. It's the outbox idea from Splitting Out a Microservice 2 again: "the saga moved to booked" and "start cooking" can't be saved one without the other. `step_key` is `kind` plus the attempt (`request-booking:2`) or just the kind (`start-cooking`), so applying the same event twice can never queue the same step twice.

The saga **starts** inside Payments and Webhooks 2/4's `mark_succeeded`: for a delivery order, the same transaction that marks the payment succeeded also sets the order to `awaiting-rider`, inserts the saga row in `booking` with a deadline 10 minutes ahead, and queues `request-booking:1`. Paid and "a rider will be looked for" are one commit.

## Step 6: running commands — claimed rows, Background Jobs 1's machinery
<!-- bite: 29fbff9f-5d84-4c56-84db-688fddb0cf88 -->

A loop in the API's worker runs due commands: claim with `FOR UPDATE SKIP LOCKED` (Background Jobs 1's claim shape, over `saga_commands`), run, then mark `done`, or set `next_attempt_at` with backoff and try again later. `api/app/delivery/commands.py`:

```python
async def run_request_booking(deps, saga: Saga, command: RequestBooking) -> None:
    order = await deps.orders.for_delivery(saga.order_id)
    answer = await deps.okada.book(
        idempotency_key=f"{saga.id}:{command.attempt}",            # a retry of this call books nothing new
        reference=f"mama-put-{saga.order_id}-a{command.attempt}",  # their webhooks send it back: order and attempt
        dropoff={"address": order.delivery_address, "phone": order.customer_phone},
        ready_in_minutes=25,
        timeout=3.0,                                               # Calling Safely 1's deadline, required
    )
    await apply_event(deps.pool, saga.id, BookingAccepted(
        attempt=command.attempt, booking_id=answer.booking_id))


async def run_start_cooking(deps, saga, command) -> None:
    await deps.orders.set_status(saga.order_id, "awaiting-rider", "pending")   # only FROM awaiting-rider

async def run_publish(deps, saga, command: Publish) -> None:
    await add_to_outbox_once(deps.pool, command.id, command.type, 1, {"order_id": saga.order_id})
```

Every command must be safe to run twice, because the loop can crash after running one and before marking it `done`:

1. **`request-booking`** sends an `Idempotency-Key`, so Okada Riders returns the same booking for a repeat (the same deal as Idempotency 1, from the other side).
2. **`start-cooking`** moves the order only **from** `awaiting-rider`: a second run finds it already `pending` and changes nothing.
3. **`publish`** writes to the outbox using the **command's own id** as the event id, with `ON CONFLICT (id) DO NOTHING` (`add_to_outbox_once`). Run twice, the second insert changes nothing: one command, one event, however often it runs.

`deps.okada` is a client built with Calling Other Services Safely 1–2's habits: a 3-second deadline per call, up to 3 tries with backoff for `POST` (safe because of the idempotency key), and its own circuit breaker, so a down Okada Riders fails fast instead of piling up.

## Step 7: hearing back from Okada Riders
<!-- bite: e5bc5bf1-3dfb-4501-bf74-461b1ae59a79 -->

Okada Riders tells us what happened with a signed webhook to `POST /webhooks/okada-riders`, exactly like Paystack's in Payments and Webhooks 2: raw body via `await request.body()`, HMAC over `timestamp.body` with the secret they gave us, reject anything older than 5 minutes, skip event ids we've seen. Then it turns their event into ours:

```python
saga_id = await sagas.id_for_booking(body["data"]["bookingId"])   # or by reference, for safety
if saga_id is None:
    return Response(status_code=200)                              # not ours, or too old: thanks, nothing
event = to_saga_event(body)        # booking.confirmed -> BookingConfirmed, attempt read from the reference
await apply_event(pool, saga_id, event)
return Response(status_code=200)
```

The route answers 200 once the event is applied, never before: if `apply_event` fails, the 500 makes Okada Riders retry, and the saga hears the news later instead of never. (This is one more route on the API, outside the version mounts like Paystack's webhook; it adds one OpenAPI operation, counted in part 2's cancel route update below — see the About line for the pin arithmetic.)

## The Python in this lesson
<!-- bite: e2190541-8d86-4afc-b097-dbff3d526f00 -->

1. **`Annotated[Union[...], Field(discriminator="type")]`**: The tagged union for saga events. `isinstance` checks after validation give the pure function typed branches with no dict-key spelunking.
2. **`set: dict` with present-`None`-clears**: Python has no `Option` type; the convention — key present with `None` clears the field, key absent leaves it — is the honest substitute, documented on `Decision` and applied by `save_state` over exactly the keys present.
3. **`dataclass` for `Saga`/`Decision`**: Plain records for the pure core. No Pydantic needed where nothing crosses a wire; events (which cross several) get models.
4. **`FOR UPDATE` + `INSERT ... ON CONFLICT DO NOTHING` in one transaction**: Serialize decisions per saga, serialize step-queuing per step key. Both idempotencies are structural, not hoped for.
5. **Commands as claimed rows**: `saga_commands` reuses Background Jobs 1's claim/retry shape, so saga steps get leases, backoff and crash recovery for free.

## Your project so far
<!-- bite: 6757c94d-dd04-4fd4-ab8d-6f99a5b14a70 -->

```text
mama-put/
└── api/
    ├── migrations/
    │   ├── 021_delivery.sql            ← NEW: fulfilment, delivery_address, awaiting-rider status
    │   └── 022_delivery_sagas.sql      ← NEW: delivery_sagas, delivery_saga_log, saga_commands
    └── app/delivery/
        ├── decide.py                   ← NEW: pure decide() over Pydantic tagged-union events
        ├── sagas.py                    ← NEW: apply_event (FOR UPDATE, log + state + commands in one tx)
        ├── commands.py                 ← NEW: the command runner (claimed rows, idempotent steps)
        └── okada.py                    ← NEW: client with deadline/retries/breaker (Calling Safely)
```

Only the new and changed files are shown. The saga starts inside `mark_succeeded`; part 2 adds failure branches, compensations and the customer cancel route.

## Common mistakes
<!-- bite: 3a4cf38e-7813-420e-a1ac-751171ae0f10 -->

1. **One transaction across systems.** Two-phase commit needs partners who lock and wait; Okada Riders and Paystack don't. Steps with compensations instead.
2. **Rules scattered across handlers.** The whole flow in one pure `decide` — testable as tables, no containers.
3. **State and commands saved separately.** A crash between them strands the saga. One transaction, always.
4. **Commands that aren't safe to repeat.** The runner *will* re-run them after a crash. Idempotency keys, from-state guards, `ON CONFLICT` everywhere.
5. **Matching webhooks by booking id only.** Attempt races: match the attempt from the reference too, or a late confirmation for attempt 1 hijacks attempt 2.

## Check your understanding
<!-- bite: c37fc4a4-609d-4f37-918c-89c2e3ea92ac -->

Try each one before you open the answer.

1. <!-- q: mcq id="d9bb0edd" -->
   Why orchestration here rather than choreography, given the events stream already exists?

   - [x] The flow has an outside partner, a deadline, a retry and compensations; one orchestrator row answers "where is order 42?" and one function holds the give-up rule
   - [ ] Choreography can't use Redis Streams
   - [ ] Events can't carry order facts
   - [ ] Orchestration needs no tests

   <details><summary>Answer</summary>

   In choreography "after 2 attempts, cancel and refund" lives in no particular place, spread across reactors. The orchestrator (API worker, which owns orders and payments anyway) keeps that rule in `decide`, one row per saga.

   </details>

2. <!-- q: open id="298fa25c" -->
   Two events race: Okada Riders' confirmation webhook and the deadline sweep, both read state `booking`. What stops both deciding?

   <details><summary>Answer</summary>

   `apply_event` takes `SELECT ... FOR UPDATE` on the saga row inside its transaction. The second event waits, then re-reads the state the first one committed — one decision at a time per saga.

   </details>

3. <!-- q: exact id="fd29502a" answer="2" -->
   Attempts are capped at `MAX_ATTEMPTS = 2`, 10 minutes each. A confirmation for attempt 1 arrives while `s.attempt == 2`. Accepted or ignored?

   <details><summary>Answer</summary>

   Ignored: `e.attempt == s.attempt` fails, so the decision falls through to `ignored=True` (logged, nothing queued — and part 2's above-everything rule cancels that stray booking instead). Answer: attempt 2 is the current one; only its confirmation counts.

   </details>

4. <!-- q: open id="8b0296f3" -->
   In `Decision.set`, what is the difference between `{"booking_id": None}` and `{}`?

   <details><summary>Answer</summary>

   Present-with-`None` **clears** the field; absent **leaves it alone**. Python has no `Option` type, so this presence convention is the explicit substitute — `save_state` applies exactly the keys present.

   </details>

5. <!-- q: mcq id="2fb7fa95" -->
   The command runner crashes after `start-cooking` ran but before marking it `done`. On restart it runs again. What happens?

   - [x] Nothing: the status update only fires from `awaiting-rider`, and the order is already `pending`
   - [ ] The kitchen starts a second batch
   - [ ] The saga fails permanently
   - [ ] A duplicate event is published

   <details><summary>Answer</summary>

   Nothing. Every command is built to be repeat-safe — from-state guards, idempotency keys, `ON CONFLICT` on publish — because the runner *will* re-run commands after crashes.

   </details>

## Practice
<!-- bite: a3d456e4-7276-42d7-952b-5c5a0b6335b4 -->

1. Add migrations 021–022, the pure `decide` with table tests for the happy path, `apply_event`, the command runner, and the Okada webhook route.
2. Start a delivery saga from `mark_succeeded` (test payment) and watch `request-booking:1` run.

**Done when** a paid delivery order appears as `awaiting-rider` with a saga in `booking` and one queued command; a booking confirmation (signed test webhook) moves it to `booked` → order `pending` → one `delivery.booked` outbox event; re-applying the same confirmation changes nothing; and a confirmation for the wrong attempt is ignored and logged.

## Before moving on
<!-- bite: 021b8783-7945-46f9-b711-ceffe37bd332 -->

The happy path runs: paid, rider booked, cooking, picked up, delivered — each step durable, each command repeat-safe, every decision in one pure function.

Fridays, however, are not happy paths. Part 2 makes it fail: no riders, silence, a customer cancelling, a "yes" that arrives after we've given up — and undoes everything, in reverse, without ever giving up on the undoing.

**Next:** [[backend/frameworks/fastapi/07-more-than-one-service/072-sagas-2|Sagas 2: When No Rider Comes]]. A second attempt, deadlines, compensations that always finish, late answers, and the point of no return.

## Related
<!-- bite: f87eb829-2621-4ea1-aaf6-66228cf31de5 -->

- [[backend/frameworks/fastapi/07-more-than-one-service/070-api-gateway|Previous: API Gateway]]
- [[backend/12-microservices/06-sagas-1/index|Sagas 1]] — the pattern in the core, before Mama Put's version
- [[backend/frameworks/fastapi/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]] — the refund machinery compensations will reuse

## About this lesson
<!-- bite: 44c628d0-fc00-4ed9-974a-c642e5b98047 -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/071-sagas-1|Sagas 1]] in FastAPI/Pydantic/asyncpg idiom, and not run. Adaptations pinned: orchestration in the API worker (choreography rejected for this flow, reasons tabled); `decide` is a pure function over Pydantic tagged-union events (`Field(discriminator="type")`, as in WebSockets 1) and dataclass commands, with the no-`Option`-type convention stated aloud — a present key with `None` in `Decision.set` clears a field, an absent key leaves it; `apply_event` serializes via `FOR UPDATE` and commits log+state+commands in one transaction (outbox discipline); commands are claimed rows in Background Jobs 1's shape, each idempotent (partner idempotency key, from-state guards, publish event id = command id with `ON CONFLICT DO NOTHING`); the saga starts inside `mark_succeeded`'s transaction. Migrations `021_delivery.sql`, `022_delivery_sagas.sql` continue the API sequence after `020_outbox.sql`. The Okada webhook route adds one OpenAPI operation (pin 118 → 119; part 2's cancel route takes it to 122 — arithmetic done in-lesson there). Live-check risks: Pydantic discriminated-union validation in the installed version, `FOR UPDATE` contention behaviour between webhook and sweep, claim-loop lease/backoff tuning, and attempt parsing from partner references.
- **Level:** Advanced. Lesson 71, part 1 of 2 on sagas, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers why cross-service flows can't be one transaction, orchestration over choreography for this flow, delivery orders and the saga notebook tables, a pure `decide()` state machine over Pydantic tagged-union events, transactional event application, claimed-row commands safe to repeat, and partner webhooks as saga events.
