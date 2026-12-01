---
id: 020dade7-a457-465d-905f-c09289979d2a
---

# Modular Monolith to Services 2: What the Network Changes

**When a call between two modules crosses a network, it can fail, hang, arrive twice or arrive late, and nothing can wrap both sides in one transaction; the code has to be written for all of that.**

## What this lesson is about
<!-- bite: e7658f3e-5ae7-4534-b9fc-9ea4d1cbbbf3 -->

In [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/index|part 1]], payments and orders lived in one program and talked through a published interface and events. Step 4 of the strangler fig moves payments out. Nothing in the calling code has to change, and that's both the point and the trap: **the code stays the same, but the guarantees underneath it don't.**

This lesson lists what changes, then shows the commonest surprise on Mama Put's own payments: a broker that delivers each event twice, and a customer credited ₦10,000 for a ₦5,000 payment.

## Before you start
<!-- bite: 9c8c215e-3065-4fcb-bdbf-97afa6559f51 -->

You should have finished [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/index|Modular Monolith to Services 1]].

After this lesson you will be able to:

1. List what changes when a function call becomes a network call.
2. Work out how often a request that fans out to many services is slow.
3. Show why a message broker forces **idempotent** consumers, and write one.

## The kid version first
<!-- bite: ef14baa6-2b63-47e5-80bb-b74959323d20 -->

Inside the buka, Mama Put shouts "Ada has paid!" to the cook, and the cook hears it once.

Now payments moves to an office across town, and the news comes by text message. Texts can be late. Sometimes the network sends the same text twice. If the cook adds ₦5,000 to Ada's balance every time a "paid" text arrives, Ada has suddenly paid ₦10,000.

The fix: every text has a number, and the cook keeps a list of the numbers already dealt with.

**Where the analogy stops working.** A cook would notice two identical texts a second apart. Code doesn't notice anything you don't write.

## Terms used in this lesson
<!-- bite: 0237bd18-687a-4273-9b6e-862704a33104 -->

1. **Message broker**: This is a separate system, such as RabbitMQ, Kafka or SQS, that stores events and delivers them to whoever subscribes, even if they were briefly down.
2. **At-least-once delivery**: This is the promise most brokers make: every event arrives, but some may arrive more than once.
3. **Idempotent**: This describes an operation that has the same effect whether it runs once or several times. "Mark order o1 paid" is idempotent; "add ₦5,000 to the balance" is not.
4. **Saga**: This is a multi-step operation across services where each step has an **undo step** (a compensating action) to run if a later step fails, because no single transaction can cover them all.
5. **Fan-out**: This is one request calling many services and waiting for all of them.
6. **Tail latency**: This is how slow the slowest requests are, such as the slowest 1 in 100, rather than the average.

## What changes over a network
<!-- bite: 65b55375-54f6-468f-b5fc-c29d2753d3de -->

![A table. In one program, the call returns or throws; across a network, it can fail, hang or be slow, so you need timeouts, retries and circuit breakers. One database transaction becomes no transaction, so a saga with undo steps. Each event handled once becomes at least once, so consumers must be idempotent. Change a signature and fix every caller becomes a backward-compatible rollout for every change. One stack trace becomes distributed tracing, set up before you need it](../../images/bl-network-changes.svg)

Two of these need a word more. **Undo steps are business decisions**: you can refund a payment, but you can't un-send a text. And **versioning is now for ever**: you can no longer change a function and fix every caller in one commit, because the callers deploy on their own.

→ [[backend/12-microservices/06-sagas-1/index|Sagas 1]] · [[architecture/03-architectural-patterns/02-resilience-patterns/index|resilience patterns]]

## Slow calls multiply
<!-- bite: b9ae59f8-cc97-464c-8123-0ebc28c823c0 -->

Say each of Mama Put's services is slow once in every 100 calls. A request that calls one service is slow 1% of the time. A request that calls ten and waits for all of them is slow whenever **any** of the ten is:

![Each service is slow 1 time in 100. A request that calls 1 service is slow 1.0% of the time; 5 services, 4.9%; 10 services, 9.6%; 20 services, 18.2%. The chance that at least one call is slow is 1 minus 0.99 to the power of the number of calls](../../images/bl-fanout-tail.svg)

The chance none of ten is slow is 0.99 multiplied by itself ten times, about 0.904. So about **9.6%** of requests are slow, nearly ten times as many. Splitting a monolith into many services that call each other turns rare slowness into common slowness.

## Step 1: two modules, one event
<!-- bite: 7fb44742-cbcb-465b-889b-9578dd2cedec -->

Two modules in one process. `payments` publishes `PaymentSucceeded`; `orders` subscribes and tracks how much each order has been paid. **`orders` never imports `payments`** — they share only the event's shape, in `shared/`.

```text
mono/
├── mono.test.ts
└── src/
    ├── shared/bus.ts       event types + the bus: the seam between modules
    ├── payments/api.ts
    └── orders/api.ts
```

## Step 1: the bus between them
<!-- bite: 9ec43311-a1be-4889-b964-293991a4efca -->

```ts
// src/shared/bus.ts — the seam between modules. In-process today; a broker later.
export type PaymentSucceeded = { type: "PaymentSucceeded"; eventId: string; orderId: string; amountKobo: number };
export type Event = PaymentSucceeded;
export type Handler = (event: Event) => Promise<void>;

export interface EventBus {
  publish(event: Event): Promise<void>;
  subscribe(type: Event["type"], handler: Handler): void;
}

export function inProcessBus(): EventBus {
  const handlers: Handler[] = [];
  return {
    subscribe: (_type, handler) => { handlers.push(handler); },
    publish: async (event) => { for (const h of handlers) await h(event); },
  };
}

// What a message broker really promises: at-least-once. This one delivers every event twice.
export function atLeastOnceBus(): EventBus {
  const inner = inProcessBus();
  return {
    subscribe: inner.subscribe,
    publish: async (event) => { await inner.publish(event); await inner.publish(event); },
  };
}
```

![payments/api.ts calls recordSuccess(o1, 500,000) and publishes a PaymentSucceeded event, with an eventId, an orderId and an amount in kobo, through shared/bus.ts, which delivers it to orders/api.ts and its paidSoFar(o1). Orders never imports payments](../../images/bl-event-seam.svg)

`atLeastOnceBus` stands in for a real broker: it keeps the same interface, and delivers everything twice, the worst case of what a broker promises.

## Step 2: the payments module
<!-- bite: 9088ab7f-4c97-451b-8053-98a88c4e6f14 -->

```ts
// src/payments/api.ts — the only file other modules may import from payments/
import type { EventBus } from "../shared/bus.ts";

export function makePayments(bus: EventBus) {
  let n = 0;
  return {
    async recordSuccess(orderId: string, amountKobo: number) {
      n++;
      await bus.publish({ type: "PaymentSucceeded", eventId: `evt_${n}`, orderId, amountKobo });
    },
  };
}
```

## Step 2: the orders module
<!-- bite: 99145458-74a0-47ce-9b18-75b489f98245 -->

```ts
// src/orders/api.ts — orders reacts to payments without importing payments/ at all
import type { EventBus } from "../shared/bus.ts";

export function makeOrders(bus: EventBus, options: { idempotent: boolean }) {
  const paidKobo = new Map<string, number>(); // orders' own table: nobody else touches it
  const seen = new Set<string>();

  bus.subscribe("PaymentSucceeded", async (event) => {
    if (options.idempotent) {
      if (seen.has(event.eventId)) return; // already handled this exact event
      seen.add(event.eventId);
    }
    paidKobo.set(event.orderId, (paidKobo.get(event.orderId) ?? 0) + event.amountKobo);
  });

  return { paidSoFar: (orderId: string) => paidKobo.get(orderId) ?? 0 };
}
```

`orders` keeps its own map of what each order has been paid: its own table, which nobody else touches. With `idempotent: true`, it remembers each `eventId` it has handled and skips repeats.

## Step 3: predict, then test
<!-- bite: dc99f86e-4d77-4474-8c80-a6f7e5a564cb -->

**Predict before running.** You replace the in-process bus with the at-least-once one, as if you'd moved to a real broker. The orders module is unchanged and not idempotent. A ₦5,000 payment (500,000 kobo) succeeds. What does `paidSoFar("o1")` return?

```ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { atLeastOnceBus, inProcessBus } from "./src/shared/bus.ts";
import { makeOrders } from "./src/orders/api.ts";
import { makePayments } from "./src/payments/api.ts";

test("in-process: one payment, recorded once", async () => {
  const bus = inProcessBus();
  const orders = makeOrders(bus, { idempotent: false });
  await makePayments(bus).recordSuccess("o1", 500_000);
  assert.equal(orders.paidSoFar("o1"), 500_000);
});

test("at-least-once delivery + a naive consumer = the customer is credited twice", async () => {
  const bus = atLeastOnceBus();
  const orders = makeOrders(bus, { idempotent: false });
  await makePayments(bus).recordSuccess("o1", 500_000);
  assert.equal(orders.paidSoFar("o1"), 1_000_000);
});

test("at-least-once delivery + an idempotent consumer = correct", async () => {
  const bus = atLeastOnceBus();
  const orders = makeOrders(bus, { idempotent: true });
  const payments = makePayments(bus);
  await payments.recordSuccess("o1", 500_000);
  await payments.recordSuccess("o1", 250_000); // a genuinely second payment still counts
  assert.equal(orders.paidSoFar("o1"), 750_000);
});
```

## Step 3: run it
<!-- bite: 99f715e5-a470-4819-b669-0218315fcaee -->

**Lab:** these files are in [`backend/04-structuring-a-backend/12-modular-monolith-to-services-2/labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/backend/04-structuring-a-backend/12-modular-monolith-to-services-2/labs/typescript). From the vault root, `python3 labs/run.py modular-monolith-to-services-2/typescript` runs them and checks this page still shows the same code.

**Run it.** From `mono/`: `node --test` (Node 23.6 or later; checked with Node 26). Expected:

```text
ℹ tests 3
ℹ pass 3
ℹ fail 0
```

## The answer: paid twice
<!-- bite: 6ab22257-fc23-4b5d-9e42-ebeceb1f75ca -->

![A ₦5,000 payment, and a broker that delivers every event twice. The naive consumer: evt_1 arrives, paid ₦5,000; evt_1 arrives again, paid ₦10,000; paidSoFar(o1) is 1,000,000 kobo. The idempotent consumer: evt_1 arrives, paid ₦5,000, and it remembers evt_1; evt_1 again, seen it, skip; paidSoFar(o1) is 500,000 kobo](../../images/bl-paid-twice.svg)

**The answer: 1,000,000 kobo** — the customer has been credited twice for one payment. The second test asserts that wrong value on purpose. Nothing in `orders` or `payments` changed. The only thing that changed was the transport, and that's the point: **the event seam lets you swap the transport without touching the call sites, but it doesn't make the network's guarantees go away.** The fix is in the consumer — remember each `eventId` you've handled — and the third test shows it still counts a genuinely second payment, which has a new `eventId`.

**In production**, `seen` would be a database table with a unique constraint on `event_id`, written in the same transaction as the balance update, so a crash can't record one without the other. The producer side has the matching problem — saving and publishing as one step — and the [[architecture/03-architectural-patterns/05-transactional-outbox/index|transactional outbox]] solves it.

## Check your understanding
<!-- bite: 6c0a2f91-7d48-4e35-b1a9-e5f3c8d0b742 -->

Try each one before you open the answer.

1. <!-- q: exact id="3a6e0f92" answer="1500000" accept="1,500,000|1 500 000|₦15,000|15000" -->
   The broker delivers every event **three** times. A naive orders consumer receives one ₦5,000 payment (500,000 kobo). What does `paidSoFar` say, in kobo?

   <details><summary>Answer</summary>

   1,500,000 kobo (₦15,000): 500,000 added once per delivery, three times. An idempotent consumer would still say 500,000.

   </details>

2. <!-- q: mcq id="c9b4d176" -->
   Why did the duplicate only appear after switching to `atLeastOnceBus`, though the orders code didn't change?

   - [ ] the in-process bus had a bug that hid it
   - [x] the in-process bus delivers exactly once, so the consumer's missing idempotency never showed; the new transport changed the guarantee, not the code
   - [ ] `atLeastOnceBus` changes the amount
   - [ ] orders reads the payments table directly

   <details><summary>Answer</summary>

   The seam let you swap the transport without touching the callers, which is the point of it. But the network's guarantees came with the new transport, and the consumer wasn't written for them.

   </details>

3. <!-- q: mcq id="8e27a3fd" -->
   Which of these operations is idempotent?

   - [ ] add the payment's amount to the order's balance
   - [ ] send the customer a "payment received" text
   - [x] set order o1's status to paid
   - [ ] add one to the count of orders today

   <details><summary>Answer</summary>

   Setting a status to "paid" gives the same result however many times it runs. Adding, counting and sending a text all change something every time.

   </details>

4. <!-- q: exact id="f15c80b2" answer="18.2" accept="18|18.2%|about 18" -->
   Each service is slow 1 time in 100. Roughly what percentage of requests are slow if each request calls 20 services and waits for all of them? (1 − 0.99 to the power of 20.)

   <details><summary>Answer</summary>

   About 18.2%. 0.99 to the power of 20 is about 0.818, so about 18.2% of requests hit at least one slow call.

   </details>

5. <!-- q: open id="d4b8e95a" -->
   In production, the consumer's `seen` set becomes a database table. Why must the row for the event and the balance update be written in the same transaction?

   <details><summary>Answer</summary>

   If the balance is updated and the program crashes before the event id is saved, the broker redelivers and the payment is counted twice. If the id is saved and it crashes before the balance update, the redelivery is skipped and the payment is lost. Written in one transaction, either both happen or neither does, and a redelivery is handled correctly either way. A unique constraint on the event id makes a second insert fail.

   </details>

## Your turn
<!-- bite: 62f22f25-d994-461c-9822-9a25f36ff746 -->

**Extend the worked example into a three-module monolith.**

1. Add an `inventory` module that reserves stock when it receives `PaymentSucceeded`, and publishes `StockReserved` or `StockUnavailable`.
2. Make `orders` mark an order `confirmed` on `StockReserved`, and publish `RefundRequested` on `StockUnavailable` — a compensating action, as in a saga.
3. Make every consumer idempotent, and run the whole flow on `atLeastOnceBus`.
4. Add an ESLint `no-restricted-paths` zone (or a `grep` test) proving no module imports another module's files — only `shared/`.

**Done when:** on the at-least-once bus, an out-of-stock order ends with exactly one refund request and an in-stock order with exactly one reservation, and the boundary check fails if you add a cross-module import.

## Before moving on
<!-- bite: 88b8a86a-a617-48c2-9f2b-5e6a50e27d36 -->

You can list what a network changes, work out how fan-out multiplies slowness, and write a consumer that's safe under at-least-once delivery.

**The choice isn't monolith or microservices. It's where your boundaries are, and how strongly they're enforced.** A modular monolith and microservices can have the same boundaries; they differ only in whether crossing one is a function call or a network call. Get the boundaries right first, in the cheap place, and treat the network as a decision you make later, for a named reason. A big ball of mud spread across a network is the worst of both, and the commonest result of starting with microservices.

That ends section 04. [[backend/05-database-internals/index|05. Database Internals]] goes down a level, into how the database under every repository actually works.

## Related
<!-- bite: c761af32-3125-44a9-9e4c-619c40c8a3b8 -->

- [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/in-other-languages|The modular monolith in other languages]]: the event plumbing and the idempotent consumer in seven languages.
- [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]]: what happens to an event a consumer can never handle.
- [[architecture/03-architectural-patterns/05-transactional-outbox/index|Transactional outbox]]: the producer's matching problem, saving and publishing as one step.

## About this lesson
<!-- bite: 0da13638-5af4-49cb-a4fd-65f5743655cf -->

- **Level:** intermediate to advanced. Backend section 04, part 2 of 2 on the modular monolith and services.
- **Checked:** the lab was run with Node 26: one payment recorded once in process; credited twice (1,000,000 kobo) with a naive consumer on the at-least-once bus; 750,000 kobo for two real payments with an idempotent one. The picture script asserts the same doubled amount and the fan-out percentages (9.6% for 10 calls, 18.2% for 20).
- **History:** split on 2026-12-01 from the August 2026 lesson "Modular Monolith → Services": its network section, its worked example (kept word for word so the run lab still matches) and its practice task.
