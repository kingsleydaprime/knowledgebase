---
id: 02aa8973-4866-44e8-b9b4-c452ed97319f
---

# Sagas 1: Booking a Rider, Step by Step

**A saga is a long piece of work split into steps, each a small transaction of its own, where every step that can be undone has a compensating step that undoes it.**

## Before you start
<!-- bite: 629aa873-c934-4bc2-955d-e4cf4fbf94f8 -->

You should have:

1. The gateway from [[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]].
2. The safe calls from [[backend/frameworks/net-http/07-more-than-one-service/069-calling-services-safely-2|Calling Other Services Safely 2]] (deadlines, retries and the breaker) — the Okada Riders client uses all three.
3. [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2]]' signed webhooks, the refunds from [[backend/frameworks/net-http/05-what-real-products-need/043-payments-and-webhooks-4|Payments and Webhooks 4]], and the outbox `Add` from [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]] — `publish` commands reuse it.

The idea is taught in the core's [[backend/12-microservices/05-distributed-transactions/index|Distributed Transactions]] and [[backend/12-microservices/06-sagas-1/index|Sagas 1]]; these two lessons build Mama Put's.

After this lesson you will be able to:

1. Explain why a flow across services can't be one transaction, and what a saga does instead.
2. Choose between choreography and orchestration, and say why Mama Put orchestrates.
3. Write a saga as a state machine: a table that remembers where it is, and a pure function that decides what happens next.
4. Run its steps as commands that survive crashes, and move it on from a partner's webhooks.

## What a saga is
<!-- bite: a85c5b4d-5fca-4209-8440-88e8e2aa3042 -->

Mama Put starts delivering. After Ada pays, a rider has to be booked with Okada Riders before the kitchen cooks, or the food goes cold waiting. But Okada Riders' system isn't our database. So how do you make "paid, then rider booked, then cooked" happen reliably, when no transaction can cover all of it? **If a later step fails, the saga runs the compensations for the steps already done, in reverse, so the system ends up consistent without ever holding one transaction across everything.** It trades "all or nothing, instantly" for "all, or everything undone, eventually".

This is part 1 of 2 on sagas. This part builds the delivery saga and runs its happy path: paid, rider booked, cooked, picked up, delivered. [[backend/frameworks/net-http/07-more-than-one-service/073-sagas-2|Sagas 2]] makes it fail, every way it can, and undoes it properly.

## Where we stopped
<!-- bite: a8e23ca1-cc41-4c2d-af47-c3358b6fc7ef -->

Until now, Mama Put has been pick-up only: pay, wait for "ready", come and collect. Mama has a new rule for **delivery**:

1. A delivery order is paid for like any other.
2. The kitchen does **not** start cooking it until a rider is booked with Okada Riders. Jollof that waits 40 minutes for a rider is jollof nobody wants.
3. If no rider can be found within about 20 minutes, the order is cancelled, Ada gets all her money back, and she's told why.

That's four systems in one flow: our Postgres (the order, the plates), Okada Riders' booking API, Paystack (a refund, if it fails), and notifications (telling Ada). In [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] a transaction made "take a portion, write the order" all or nothing. Nothing like that exists across four systems. Okada Riders won't hold a lock in their database while we decide what to do in ours.

## Think of it like this
<!-- bite: 83dc428f-53de-4cad-9f04-4ac602dea710 -->

Planning a wedding is a saga.

You book the hall, then the caterer, then the band. Each is its own agreement, paid and confirmed on its own. If the band can't come and no other band is free, you don't pretend the other bookings never happened. You **cancel** them, one by one: call the caterer, call the hall, ask for your deposits back. Some cancellations cost something (the hall keeps ₦20,000). The end state is still clean: no wedding, no bookings, the money accounted for.

And someone keeps a notebook: what's booked, what's confirmed, what's been cancelled. Without it, after a long week, nobody knows whether the caterer was ever told.

**Where the picture stops working.** At a wedding, the planner decides on the day. Our saga is a program that can crash between any two lines, so the notebook isn't a nice extra: it's the only way the saga knows where it is when it starts again.

## Terms used in this lesson
<!-- bite: 6f8c7c2a-977f-4522-b499-f1875010fbee -->

1. **Saga**: This is a long piece of work split into local transactions, with a compensation for each step that can be undone.
2. **Compensation**: This is a step that undoes an earlier step's effect, such as cancelling a booking or refunding a payment. It's a new action, not a rollback: the earlier step really happened.
3. **Choreography**: This is a saga with no one in charge: each service listens for events and reacts with its own step.
4. **Orchestration**: This is a saga with one coordinator, the orchestrator, that keeps the saga's state and tells each part what to do next.
5. **Command**: This is a request for one step to be done, such as "book a rider for order 42, attempt 1". [[backend/frameworks/net-http/07-more-than-one-service/062-splitting-out-a-microservice-1|Splitting Out a Microservice 1]] contrasted it with an event.

## Step 1: why not one transaction?
<!-- bite: c1116024-17a2-4133-8c49-9ff1865826e5 -->

There are protocols for transactions across systems. The classic one is **two-phase commit**: a coordinator asks every system "can you commit?", each one locks what it changed and says yes, and then the coordinator tells them all to commit. Two reasons it's no use here:

1. **Okada Riders doesn't take part.** Their API books a rider. It doesn't offer "prepare a booking, hold it locked, and wait for my word". Neither does Paystack. Almost no outside API does.
2. **Even inside, it holds locks across the network.** Every system waits, locked, for the slowest one, and if the coordinator dies at the wrong moment they all wait for it to come back. [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-1|Calling Other Services Safely 1]] spent a lesson teaching us not to wait on other services. Two-phase commit is waiting, written into the protocol.

So we accept that each step commits on its own, and plan what to do when a later one fails. That's the saga.

## Step 2: choreography or orchestration?
<!-- bite: e211b70d-c805-42de-b2cf-c6e7a934c0b8 -->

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
<!-- bite: 001c077f-3ae9-4eb9-8959-4f99b93b1b26 -->

The same delivery flow, run two ways.

![Choreography: order.paid is heard by a delivery consumer which books a rider and publishes rider.booked, which the kitchen hears; failures travel as more events, and no one place holds the flow. Orchestration: the orchestrator in the API worker reads the delivery_sagas row, sends request-booking to Okada Riders, hears booking-confirmed from their webhook, sends start-cooking to the kitchen, and on failure sends the compensations itself](../../../images/nh-saga-styles.svg)

## Step 3: delivery orders
<!-- bite: 1c3aaefe-45d0-4a50-878b-68462213ca86 -->

First, the data. `migrations/017a_delivery.sql`:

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

`POST /v2/orders` takes `{ "fulfilment": "delivery", "deliveryAddress": "..." }`. The address is personal data: it stays in the API's database, goes to Okada Riders in the booking (they need it), and never goes into an event. Validation asks for it exactly when `fulfilment` is `delivery` — and the CHECK above is the backstop when validation is bypassed, the same belt as other rules in this course.

## Step 3: the saga's notebook
<!-- bite: 60ba5cda-58b8-4145-bae9-c27bba916eb9 -->

`migrations/017b_delivery_sagas.sql`:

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
  saga_id    uuid        NOT NULL REFERENCES delivery_sagas (id),
  at         timestamptz NOT NULL DEFAULT now(),
  event      jsonb       NOT NULL,             -- what happened
  from_state text NOT NULL, to_state text NOT NULL,
  ignored    boolean     NOT NULL DEFAULT false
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

Three tables, three jobs. `delivery_sagas` is **where we are**: one row per delivery order, `UNIQUE (order_id)` so an order can never have two sagas. `delivery_saga_log` is **how we got here**: every event the saga saw, even ignored ones, which is what support reads when Ada phones. `saga_commands` is **what we still have to do**: steps waiting to run, with retries, the same shape as the outbox relay's claim loop and [[backend/frameworks/net-http/05-what-real-products-need/039-payments-and-webhooks-3|Payments and Webhooks 3]]' `webhook_deliveries`.

## Step 4: the saga as a state machine
<!-- bite: a280e162-3764-4f45-8bc9-7f5479c8cd2b -->

A saga is a **state machine**: it's in one state, an event arrives, and the event decides the next state and what to do. Six states for the delivery:

1. **booking**: asking Okada Riders for a rider (attempt 1 or 2).
2. **booked**: a rider is confirmed. The kitchen cooks.
3. **picked-up**: the rider has the food. There's no going back from here (part 2 explains).
4. **delivered**: done.
5. **compensating**: undoing, after a failure.
6. **cancelled**: undone. Done, the other way.

The happy path is booking → booked → picked-up → delivered. Part 2 adds every other arrow.

## Seeing the state machine
<!-- bite: 6e61ab3e-7424-4445-971e-145529a855bc -->

All six states, and the events that move between them.

![The delivery saga's states: booking, with booking-accepted staying in booking; booking-confirmed moves to booked; picked-up moves to picked-up and delivered to delivered; a rejection or a deadline on attempt 1 stays in booking as attempt 2; on attempt 2, or when the customer cancels, it moves to compensating; compensated moves to cancelled; the happy path booking, booked, picked-up, delivered is drawn in green](../../../images/nh-saga-states.svg)

## Step 4: a function that decides
<!-- bite: f8f17ecd-5900-48a7-b42c-58fa0345ea26 -->

The whole flow lives in one **pure function**: no database, no network, no clock. Given the saga and an event, it returns the new state and the commands to send. `internal/delivery/decide.go`:

```go
package delivery

type Saga struct {
	ID        string
	OrderID   int64
	State     string // "booking" | "booked" | "picked-up" | "delivered" | "compensating" | "cancelled"
	Attempt   int
	BookingID *string // nil until Okada Riders accept a booking
}

type Event struct {
	Type      string // "booking-accepted", "booking-confirmed", "booking-rejected",
	// "deadline-passed", "customer-cancelled", "picked-up", "delivered", "compensated"
	Attempt   int
	BookingID string
	RiderName string
	ETA       int
	Reason    string
}

type Command struct {
	Kind      string // "request-booking", "cancel-booking", "start-cooking", "mark-collected",
	// "release-order", "refund-payment", "publish"
	Attempt   int
	BookingID string
	Type      string // for Kind == "publish": "delivery.booked", "delivery.picked-up", "order.cancelled"
}

type Decision struct {
	State     string
	BookingID *string // set when non-nil; ClearBooking empties it
	ClearBooking bool
	Attempt   int     // 0 means unchanged
	Failure   string
	DeadlineMinutes int // 0 means unchanged; saveState turns it into now() + n minutes
	Commands  []Command
	Ignored   bool
}

const (
	MaxAttempts   = 2
	WindowMinutes = 10 // per attempt
)

func Decide(s Saga, e Event) Decision {
	switch s.State {
	case "booking":
		if e.Type == "booking-accepted" && e.Attempt == s.Attempt {
			return Decision{State: "booking", BookingID: &e.BookingID}
		}
		if e.Type == "booking-confirmed" && e.Attempt == s.Attempt &&
			(s.BookingID == nil || e.BookingID == *s.BookingID) {
			return Decision{State: "booked", BookingID: &e.BookingID, Commands: []Command{
				{Kind: "start-cooking"},
				{Kind: "publish", Type: "delivery.booked"},
			}}
		}
		return failures(s, e) // part 2
	case "booked":
		if e.Type == "picked-up" && s.BookingID != nil && e.BookingID == *s.BookingID {
			return Decision{State: "picked-up", Commands: []Command{
				{Kind: "mark-collected"},
				{Kind: "publish", Type: "delivery.picked-up"},
			}}
		}
	case "picked-up":
		if e.Type == "delivered" && s.BookingID != nil && e.BookingID == *s.BookingID {
			return Decision{State: "delivered"}
		}
	default:
		return afterTheEnd(s, e) // part 2
	}
	return Decision{State: s.State, Ignored: true}
}
```

Why does a confirmation match on the **attempt**, and not only the booking id? Because Okada Riders' webhook can arrive before our own call's answer does: their server confirms in a second, while our runner is still applying `booking-accepted`. Matching on the attempt lets a confirmation for the current attempt count even then.

Look at what isn't here: no database, no HTTP, no `time.Now()`. That's the point. Every rule of the delivery flow can be tested with a table of "this saga, this event, expect this", hundreds of cases a second, with no containers. And every event that doesn't fit (a confirmation for an old booking, a `picked-up` before `booked`) falls through to `Ignored: true`: logged, and nothing changes. (Part 2 adds one rule above this switch — a booking we aren't using that confirms gets cancelled. For today, it's logged and ignored.)

## Step 5: applying an event
<!-- bite: c6c32ecf-87f9-4ad6-bf58-27599d22e577 -->

One function moves a saga, in `internal/delivery/sagas.go`, and it's the only code that writes `delivery_sagas`:

```go
func ApplyEvent(ctx context.Context, pool *pgxpool.Pool, sagaID string, e Event) (Decision, error) {
	var d Decision
	err := pgx.BeginFunc(ctx, pool, func(tx pgx.Tx) error {
		saga, err := loadForUpdate(ctx, tx, sagaID) // SELECT ... FOR UPDATE: one event at a time
		if err != nil {
			return err
		}
		d = Decide(saga, e)
		raw, _ := json.Marshal(e)
		if _, err := tx.Exec(ctx, `
			INSERT INTO delivery_saga_log (saga_id, event, from_state, to_state, ignored)
			VALUES ($1, $2, $3, $4, $5)`, sagaID, raw, saga.State, d.State, d.Ignored); err != nil {
			return err
		}
		if d.Ignored {
			return nil
		}
		if err := saveState(ctx, tx, saga, d); err != nil { // state, fields, deadline = now() + n minutes
			return err
		}
		for _, c := range d.Commands {
			if err := queueCommand(ctx, tx, saga, c); err != nil { // ON CONFLICT (saga_id, step_key) DO NOTHING
				return err
			}
		}
		return nil
	})
	return d, err
}
```

`FOR UPDATE` is [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]]' lesson: Okada Riders' confirmation and our deadline sweep can arrive at the same moment, and without the lock both would read `booking` and both would decide. With it, the second waits, then reads whatever the first wrote.

The state change and its commands commit **together**. It's the outbox idea from [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]] again: "the saga moved to booked" and "start cooking" can't be saved one without the other. `step_key` is `kind` plus the attempt (`request-booking:2`), the booking id (`cancel-booking:ok-881`), or the event type (`publish:delivery.booked`), so applying the same event twice can never queue the same step twice.

The saga **starts** inside [[backend/frameworks/net-http/05-what-real-products-need/043-payments-and-webhooks-4|Payments and Webhooks 4]]' `MarkSucceeded`: for a delivery order, the same transaction that marks the payment succeeded also sets the order to `awaiting-rider`, inserts the saga row in `booking` with a deadline 10 minutes ahead, and queues `request-booking:1`. Paid and "a rider will be looked for" are one commit.

## Step 6: running commands
<!-- bite: f996c820-4989-4448-bd2e-f9089ea9cb1d -->

A loop in the API's worker runs due commands, like the outbox relay and part 3's webhook sender: claim a batch with `FOR UPDATE SKIP LOCKED`, run each, then mark `done`, or set `next_attempt_at` with backoff and try again later. Each kind is one function, selected by a `switch` on `c.Kind` in `internal/delivery/commands.go`:

```go
func (r *Runner) runOne(ctx context.Context, saga Saga, c CommandRow) error {
	switch c.Kind {
	case "request-booking":
		order, err := r.orders.ForDelivery(ctx, saga.OrderID)
		if err != nil {
			return err
		}
		answer, err := r.okada.Book(ctx, BookRequest{
			IdempotencyKey: fmt.Sprintf("%s:%d", saga.ID, c.Attempt), // a retry books nothing new
			Reference:      fmt.Sprintf("mama-put-%d-a%d", saga.OrderID, c.Attempt), // their webhooks send it back
			Dropoff:        BookDropoff{Address: order.DeliveryAddress, Phone: order.CustomerPhone},
			ReadyInMinutes: 25,
		})
		if err != nil {
			return err
		}
		_, err = ApplyEvent(ctx, r.pool, saga.ID, Event{
			Type: "booking-accepted", Attempt: c.Attempt, BookingID: answer.BookingID})
		return err
	case "start-cooking":
		return r.orders.SetStatusFrom(ctx, saga.OrderID, "awaiting-rider", "pending") // only from awaiting-rider
	case "mark-collected":
		return r.orders.SetStatusFrom(ctx, saga.OrderID, "ready", "collected")
	case "publish":
		return pgx.BeginFunc(ctx, r.pool, func(tx pgx.Tx) error {
			// The command's own id is the event's id: run twice, one event.
			return outbox.AddWithID(ctx, tx, c.ID, c.Type, 1, OrderFact{OrderID: saga.OrderID})
		})
	}
	return fmt.Errorf("unknown saga command %q", c.Kind)
	// cancel-booking, release-order, refund-payment: part 2
}
```

Every command must be safe to run twice, because the loop can crash after running one and before marking it `done`:

1. **`request-booking`** sends an `Idempotency-Key`, so Okada Riders returns the same booking for a repeat (the same deal as [[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency 1]], from the other side).
2. **`start-cooking`** moves the order only **from** `awaiting-rider`: a second run finds it already `pending` and changes nothing.
3. **`publish`** writes to the outbox using the **command's own id** as the event id, with `ON CONFLICT (id) DO NOTHING` — `outbox` gains an `AddWithID` beside part 2's `Add`, same `pgx.Tx` rule. Run twice, the second insert changes nothing: one command, one event, however often it runs.

`r.okada` is a client built with [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-1|Calling Other Services Safely 1]]' habits: a 3-second deadline per call, up to 3 tries with backoff (safe because of the idempotency key; a `POST` that creates must carry one), and its own circuit breaker from [[backend/frameworks/net-http/07-more-than-one-service/069-calling-services-safely-2|Calling Other Services Safely 2]], so a down Okada Riders fails fast instead of piling up.

## Step 7: hearing back from Okada Riders
<!-- bite: c9a94a2e-15bc-42aa-8c52-91c57a6bed29 -->

Okada Riders tells us what happened with a signed webhook to `POST /webhooks/okada-riders`, exactly like Paystack's in [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2]]: raw body, HMAC over `timestamp.body` with the secret they gave us, reject anything older than 5 minutes, skip event ids we've seen. Then it turns their event into ours:

```go
sagaID, ok := findSagaForBooking(r.Context(), bookingID) // or by the reference, for safety
if !ok {
	w.WriteHeader(http.StatusOK) // not ours, or too old: say thanks, do nothing
	return
}
event := toSagaEvent(body) // booking.confirmed -> booking-confirmed, attempt read from the reference
if _, err := delivery.ApplyEvent(r.Context(), pool, sagaID, event); err != nil {
	// 500: Okada Riders retries, and the saga hears the news later instead of never.
	httpx.WriteError(w, r, apperr.ErrInternal)
	return
}
w.WriteHeader(http.StatusOK)
```

The route answers 200 once the event is applied, never before: if `ApplyEvent` fails, the 500 makes Okada Riders retry, and the saga hears the news later instead of never.

## Seeing the happy path
<!-- bite: be7dd089-6a8c-4b73-b17b-5d088b6881fe -->

Ada's delivery order, all the way.

![Ada pays at 12:00: one transaction marks the payment, sets order 42 to awaiting-rider, starts the saga in booking and queues request-booking:1; the command runner calls Okada Riders with Idempotency-Key saga:1 and gets booking ok-881; at 12:02 their signed webhook booking.confirmed moves the saga to booked, which queues start-cooking and publish delivery.booked; the order becomes pending and the kitchen cooks; at 12:31 picked-up moves it to picked-up and marks the order collected; at 12:48 delivered ends it](../../../images/nh-saga-happy.svg)

## The Go in this lesson
<!-- bite: 0838befb-339a-4a4b-a1b6-5bb71b69f492 -->

1. **One `Event` struct with a `Type string`, not a union of types**: Go has no discriminated unions, so the event is a struct whose irrelevant fields are zero, and `Decide` switches on `Type`. The discipline Express's compiler gave for free ("after the type check, this field exists") is ours to keep by convention — and by the table test.
2. **Pointers for "set to nothing"**: `BookingID *string` distinguishes "don't touch" (nil pointer on the Decision) from a value; `ClearBooking bool` says "empty it". Two fields, because one pointer can't say both.
3. **`pgx.BeginFunc` + `SELECT ... FOR UPDATE`**: the load-decide-save of step 5 is one transaction, the same shape as `MarkSucceeded`'s — learn it once, use it everywhere a row has one writer at a time.
4. **`ON CONFLICT (saga_id, step_key) DO NOTHING`**: the step key is computed in Go (`kind:attempt`, `kind:bookingID`, `publish:type`) and uniqueness lives in the table, so applying an event twice queues a step once.

## Your project so far
<!-- bite: 210c91d1-9046-43ac-9ed8-a51a2347a653 -->

```text
mama-put/
└── migrations/
    ├── 017a_delivery.sql             ← NEW: fulfilment, delivery_address, awaiting-rider and cancelled
    └── 017b_delivery_sagas.sql       ← NEW: delivery_sagas, delivery_saga_log, saga_commands
└── internal/
    └── delivery/                     ← NEW
        ├── decide.go                 ← the pure state machine
        ├── sagas.go                  ← ApplyEvent, the only writer of delivery_sagas
        ├── commands.go               ← the command runner and each step
        ├── okada.go                  ← book (and, in part 2, cancel): deadlines, retries, a breaker
        └── okada_webhook.go          ← signed webhooks to saga events
    (payments MarkSucceeded starts the saga for delivery orders; the worker runs the runner)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: a0c46460-a650-4141-82f6-3a9fba8241aa -->

1. **Reaching for a distributed transaction.** Outside APIs won't take part, and the locks wait on the network. Plan compensations instead.
2. **The flow spread across handlers.** With choreography for a long flow, no one place says what happens when step 3 fails. Orchestrate when there are outside partners, deadlines or compensations.
3. **Deciding inside the I/O.** If the rules live between database calls, they can only be tested with everything running. Keep `Decide` pure — no `tx`, no `time.Now()`.
4. **Saving the state and sending the step separately.** A crash between them loses the step. Commit the state and its commands together.
5. **Steps that aren't safe to repeat.** Every command will run twice one day. Use idempotency keys and "only from this state" updates.

## Check your understanding
<!-- bite: 94a2b7f6-acaa-4789-969e-66cb55e5ca72 -->

Try each one before you open the answer.

1. <!-- q: open id="41f99e0e-7ba1-4f4c-9cee-2e022f6db860" -->
   Give two reasons from the lesson why Mama Put doesn't use two-phase commit across Postgres and Okada Riders.

   <details><summary>Answer</summary>

   Okada Riders' API doesn't take part: it can't prepare a booking, hold it locked and wait for our word, and nor can Paystack. And two-phase commit holds locks while waiting on the network, so every system waits for the slowest, and all of them wait if the coordinator dies at the wrong moment.

   </details>

2. <!-- q: mcq id="895ea44a-44b6-4594-bcf5-7d68cef1371c" -->
   Which is the best reason Mama Put orchestrates its delivery saga rather than using choreography?

   - [x] The flow has an outside partner, a deadline, a retry and compensations, and orchestration keeps all those rules in one function
   - [ ] Choreography can't use events
   - [ ] Orchestration needs no database
   - [ ] Choreography is never used in real systems

   <details><summary>Answer</summary>

   With several failure rules, choreography spreads them across every service's handlers with no one place that says what happens when booking fails twice. Orchestration puts them in `Decide`. Choreography is fine, and common, for short flows.

   </details>

3. <!-- q: mcq id="7b4544ea-8325-4f3b-b294-3484a546be45" -->
   A saga is in `booking` on attempt 2, with `BookingID = "ok-905"`. The event `{booking-confirmed, attempt 1, booking ok-881}` arrives. What does this lesson's `Decide` return?

   - [x] The same state, no commands, `Ignored: true`
   - [ ] `booked`, with `start-cooking`
   - [ ] `compensating`
   - [ ] An error

   <details><summary>Answer</summary>

   It's ignored. The confirmation is for attempt 1, and the saga is on attempt 2, so it isn't the current booking. It's logged in `delivery_saga_log` with `ignored = true`, and nothing changes. But a rider really was confirmed for `ok-881`; part 2 adds the rule that cancels it.

   </details>

4. <!-- q: open id="09dee684-7d63-4e83-82da-a05095346671" -->
   The command runner calls Okada Riders for `request-booking:1`, gets `ok-881` back, and crashes before marking the command done. What happens when it runs again, and why doesn't Ada end up with two riders?

   <details><summary>Answer</summary>

   The command is still `queued`, so it runs again and calls Okada Riders with the same `Idempotency-Key` (`<saga id>:1`). Okada Riders returns the same booking, `ok-881`, instead of making a new one. `booking-accepted` is applied again and sets the same `BookingID`. One rider.

   </details>

5. <!-- q: mcq id="7cb69e5e-dd4e-4be5-8e2c-e7e4870b36de" -->
   Why does `ApplyEvent` load the saga with `SELECT ... FOR UPDATE`?

   - [x] So two events for one saga, like a confirmation and a deadline, are decided one after the other, each seeing the other's result
   - [ ] So the saga can't be read by the kitchen screen
   - [ ] Because `Decide` writes to the database
   - [ ] To make the query faster

   <details><summary>Answer</summary>

   Without the lock, both events could read `booking` and both decide, one moving to `booked` and the other starting another attempt. With it, the second waits for the first to commit, then decides from the new state.

   </details>

## Practice
<!-- bite: f78ecbc2-76d8-4d93-aa4f-4db16921268a -->

1. Add `017a` and `017b`, and `fulfilment` and `deliveryAddress` to `POST /v2/orders`.
2. Write `Decide` for the happy path, with a table test of at least 8 cases, including ignored ones.
3. Write `ApplyEvent`, the command runner, and the four happy-path commands.
4. Write a fake Okada Riders (a small Go program on another port, `httptest` is enough for tests) that accepts a booking and, a few seconds later, sends signed `booking.confirmed`, `booking.picked_up` and `booking.delivered` webhooks.
5. Start the saga in `MarkSucceeded`.

**Done when** a paid delivery order goes `awaiting-rider`, then `pending` when the fake confirms, then `collected`; `delivery_saga_log` shows every event in order; sending the fake's `booking.confirmed` twice leaves one `start-cooking` command; and killing the worker in the middle of a booking and restarting it books one rider, not two.

## Before moving on
<!-- bite: b6119e28-bca0-4221-b35e-75f29d7a1763 -->

Ada's delivery now runs as a saga: one row that knows where it is, one pure function that knows the rules, and commands that survive crashes and repeats. When everything works, it's quietly reliable.

But this whole lesson was the happy path. What if Okada Riders has no riders at lunch? What if they never answer? What if they say yes after we've given up? And once we've taken Ada's money and counted her plates, how exactly do we give all of it back?

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/073-sagas-2|Sagas 2: When No Rider Comes]]. Rejections, deadlines, a second try, compensations that always finish, and the point of no return.

## Related
<!-- bite: ad885144-0ea1-4e0b-80d4-c246a0dc58e6 -->

- [[backend/12-microservices/06-sagas-1/index|Sagas 1]]: steps and compensations, from the start
- [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2]]: the signed-webhook checks Okada Riders' webhooks reuse
- [[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|Previous: API Gateway]]
- [[backend/frameworks/express/07-more-than-one-service/071-sagas-1|The same lesson in Express]] — a discriminated union for the events, done by the type system

## About this lesson
<!-- bite: 77373329-188a-477b-87c7-96aafa7f12a4 -->

- **Not run yet:** written from the Express version in Go on 2026-12-12, not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 72, part 1 of 2 on sagas, in [[backend/frameworks/net-http/index|net/http]]. Covers why two-phase commit doesn't fit outside APIs, choreography and orchestration compared, delivery orders with `awaiting-rider`, the saga's state, log and command tables, a pure `Decide` function as a state machine, `ApplyEvent` committing state and commands together under `FOR UPDATE`, a command runner whose steps are safe to repeat, and Okada Riders' signed webhooks driving the saga. Written for Go 1.24 or later, pgx v5 and PostgreSQL 17. Migrations `017a`/`017b` sit after `017` until the section's renumber.
- **History:** written on 2026-12-12 from [[backend/frameworks/express/07-more-than-one-service/071-sagas-1|Sagas 1 in Express]], with pgx transactions in place of the pg pool helper.
