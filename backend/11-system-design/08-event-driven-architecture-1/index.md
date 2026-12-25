---
id: 974acbef-091e-44e4-95fb-2d20241cb348
---

# Event-Driven Architecture 1: Announcing Instead of Calling

**In an event-driven design, a service that has done something announces it as an event, "order placed", and the other services that care react on their own; the announcer doesn't know or wait for them, so one of them being slow or down doesn't hold up the rest.**

## What event-driven architecture is
<!-- bite: 2ddbf64b-2e94-4a50-a01e-afcd810bf12d -->

When a Mama Put order is placed, three other things must happen: the kitchen starts cooking, the customer gets a text, and loyalty points are added. The obvious design is for the order code to **call** each one: tell the kitchen, then the SMS service, then loyalty, and answer the customer when all three have said yes.

That design has three costs. The order code has to know every service that cares. The customer waits for all of them added together. And if loyalty is down, the order fails, although loyalty has nothing to do with cooking food.

In an **event-driven** design, the order code saves the order and records one **event**, "order 512 placed", and answers. Each other service is a **subscriber**: it reads the events and does its own job, at its own pace. This lesson builds both designs and breaks loyalty in each.

## Before you start
<!-- bite: 6e14c17a-fec2-4725-990e-8125a482222f -->

You should have finished [[backend/11-system-design/07-cqrs-2/index|CQRS 2]], where events in a table fed a read model, and know consumers from [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]].

After this lesson you will be able to:

1. Tell an event from a command, and choose which a message should be.
2. Compare calling services with announcing events, in latency and in failure.
3. Build subscribers that each keep track of what they've handled.
4. Add a subscriber without changing the service that announces.

## Where we stopped
<!-- bite: 06257977-5f73-4716-8eb8-491342e20eed -->

CQRS 2's projector was one subscriber to `order_events`, in the same database. Today we add `eda.sql`, with `orders`, `events` and `deliveries`, and `eda.ts`, with both versions of placing an order and a `deliver` function that's one subscriber's loop. The kitchen takes 30 ms, SMS 50 ms and loyalty 40 ms.

## Think of it like this
<!-- bite: b26ce5ef-b655-4830-8f87-7e21ba19e7fb -->

The waiter takes an order, then runs to the kitchen, then to the boy who sends texts, then to the woman who stamps loyalty cards, and only then tells the customer "your order's in". If the loyalty woman has gone to the market, the waiter says "sorry, we can't take your order", even though the kitchen has already started cooking it.

The new rule: the waiter writes the order on the board and tells the customer "your order's in". The kitchen, the text boy and the loyalty woman each check the board and tick off the orders they've dealt with. When the loyalty woman comes back from the market, she stamps every card she missed.

**Where the picture stops working.** Nobody tells the waiter if the kitchen never reads the board. In the event design, someone has to watch each subscriber's backlog, or a subscriber can be broken for days without anyone noticing.

## Terms used in this lesson
<!-- bite: 8b51547b-c7b4-40a1-90d2-e2c32eac7763 -->

1. **Command**: This is a message asking one receiver to do something, such as "send this text". It can be refused.
2. **Event**: This is a message saying something has happened, such as "order 512 placed". It can't be refused, because it's already true, and any number of subscribers may react.
3. **Publisher**: This is the service that records the event, here the order service.
4. **Subscriber**: This is a service that reads events and reacts to the ones it cares about.
5. **Coupling**: This is how much one service has to know about, or wait for, another.
6. **Choreography**: This is services each reacting to events, with no one in charge. Its opposite, **orchestration**, has one service telling the others what to do, step by step.

## Step 1: tables
<!-- bite: 9bd55ef2-742c-490a-9502-c1d8879175dc -->

Create `eda.sql`:

```sql
CREATE TABLE orders (id bigserial PRIMARY KEY, phone text NOT NULL, placed_at timestamptz NOT NULL DEFAULT now());

-- What happened, written with the order.
CREATE TABLE events (
  id   bigserial PRIMARY KEY,
  type text NOT NULL,
  data jsonb NOT NULL,
  at   timestamptz NOT NULL DEFAULT now()
);

-- Which subscriber has handled which event. Each subscriber looks for events it has no row for, so it never
-- moves past one that committed late (CQRS 2's trap), and one subscriber being down holds up nobody else.
CREATE TABLE deliveries (
  subscriber text NOT NULL,
  event_id   bigint NOT NULL REFERENCES events,
  PRIMARY KEY (subscriber, event_id)
);
```

`deliveries` records which subscriber has handled which event. Each subscriber has its own rows, so each is behind or caught up on its own.

**Done when** `eda.sql` exists.

## Step 2: both designs
<!-- bite: 38432624-4b44-49ba-8326-3bcbf83eb929 -->

Create `eda.ts`:

```ts
import type pg from "pg";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// A stand-in for another service (the kitchen, SMS, loyalty points): it takes `ms` to do its job, can be down,
// and records which orders it handled.
export type Service = { name: string; ms: number; down: boolean; handled: number[] };
export const service = (name: string, ms: number): Service => ({ name, ms, down: false, handled: [] });
async function handle(s: Service, orderId: number) {
  await sleep(s.ms);
  if (s.down) throw new Error(`${s.name} is down`);
  s.handled.push(orderId);
}

// Calls: the order service tells every other service what to do, one after another, and waits for each.
// It has to know all of them, its answer takes as long as all of them together, and any one being down
// turns the customer's order into an error, after the order was saved and the others had acted on it.
export async function placeOrderWithCalls(db: pg.Pool, phone: string, services: Service[]) {
  const { rows: [o] } = await db.query("INSERT INTO orders (phone) VALUES ($1) RETURNING id", [phone]);
  for (const s of services) await handle(s, o.id);
  return Number(o.id);
}

// An event: the order service saves the order and says "order placed", in one transaction, and answers.
// It doesn't know who's listening.
export async function placeOrderWithEvent(db: pg.Pool, phone: string) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const { rows: [o] } = await c.query("INSERT INTO orders (phone) VALUES ($1) RETURNING id", [phone]);
    await c.query("INSERT INTO events (type, data) VALUES ('order_placed', $1)", [{ order: Number(o.id), phone }]);
    await c.query("COMMIT");
    return Number(o.id);
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}

// A subscriber: handle, oldest first, every event it hasn't handled yet, recording each one as it goes.
// Stops at the first failure and leaves that event for next time. Returns how many it handled.
export async function deliver(db: pg.Pool, s: Service) {
  let n = 0;
  for (;;) {
    const { rows: [e] } = await db.query(`
      SELECT id, data FROM events e
       WHERE NOT EXISTS (SELECT 1 FROM deliveries d WHERE d.subscriber = $1 AND d.event_id = e.id)
       ORDER BY id LIMIT 1`, [s.name]);
    if (!e) return n;
    try {
      await handle(s, e.data.order);
    } catch {
      return n;
    }
    await db.query("INSERT INTO deliveries VALUES ($1, $2)", [s.name, e.id]);
    n++;
  }
}
```

1. **`placeOrderWithCalls`** saves the order, then waits for each service in turn. It takes the list of services: it has to know them all.
2. **`placeOrderWithEvent`** saves the order and its event in one transaction, so there's never one without the other, and returns.
3. **`deliver`** is one subscriber's loop: find the oldest event it has no delivery for, handle it, record the delivery. A failure stops the loop and leaves that event for next time.

In production, `deliver` would run all the time in each subscriber's own process, and the events would often travel through a broker like Kafka from section 10. The idea is the same; this table keeps it visible.

**Done when** `eda.ts` exists.

## Step 3: how long the customer waits
<!-- bite: 533470a8-e027-4212-839d-eaee31e5098a -->

Place one order each way and time it.

<details><summary>What you should see</summary>

With calls, about 125 ms: 30 + 50 + 40 for the services plus the insert. With an event, a few milliseconds: one transaction with two inserts. Every service added to the call chain adds its time to every order, and the slowest service on a bad day sets the time for all of them.

</details>

![Calls: the order waits for the kitchen, SMS and loyalty in turn, about 125 ms; an event: the order commits with its event and answers in a few ms, and the services react afterwards](../../images/bs-calls-vs-event.svg)

**Done when** you have both times.

## Step 4: loyalty is down, with calls
<!-- bite: fe1f66fa-8fbd-4445-b4af-67101de4b639 -->

Mark loyalty as down and place 10 orders with calls. Count the errors, the saved orders, and what each service did.

<details><summary>What you should see</summary>

10 errors, 10 orders saved, 10 cooked, 10 texted, 0 loyalty. Every customer was told their order failed, while the kitchen cooked it and they got a text saying it was coming. Some of them order again. Making the code roll back the order doesn't fix it: the food is cooking and the texts are sent. A chain of calls to other systems can't be made one transaction.

</details>

**Done when** you've seen 10 errors with 10 meals cooked.

## Step 5: loyalty is down, with an event
<!-- bite: 01a9f621-5fb7-4507-b1e7-2c887e14a73a -->

Mark loyalty as down, place 10 orders with events, run every subscriber's `deliver`, then bring loyalty back and run its `deliver` again.

<details><summary>What you should see</summary>

All 10 orders succeed. Kitchen 10, SMS 10, loyalty 0 while it's down. Once it's back, loyalty handles all 10, in the same order as the kitchen did. Its points arrive a few minutes late; nobody's order failed.

</details>

![Who knows whom: with calls, the order service knows and waits for all three services; with events, it only writes events, and each service reads them on its own](../../images/bs-coupling.svg)

**Done when** loyalty caught up after coming back.

## Step 6: a new subscriber
<!-- bite: d01457f6-ffa2-431f-b357-90492aab5278 -->

Place 20 orders, then create an `analytics` subscriber and run its `deliver`.

<details><summary>What you should see</summary>

20: it handled every event since the start, and nobody changed the order code. With calls, adding analytics means editing, testing and redeploying the order service, and adding analytics' time and failures to every order.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py event-driven-architecture-1/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** the new subscriber handled 20.

## Step 7: what events cost
<!-- bite: 1db7ad59-302c-4652-a0ac-8bc866aaced8 -->

Events are not free. Each of these is the price of Step 5:

1. **The customer is told before the work is done.** "Your order's in" is true; "the kitchen has it" isn't yet. Screens have to say what's actually known.
2. **No one answer for "did it all happen?"** Finding out what became of order 512 means asking each subscriber. [[backend/14-production-engineering/03-distributed-tracing/index|Distributed tracing]], and logging the event ID everywhere, make that possible.
3. **A broken subscriber is silent.** Watch each subscriber's backlog (events without a delivery) and alert when it grows, the way section 10 alerted on dead letters.
4. **Some steps need an answer.** If the payment is declined, the order mustn't be cooked. That's a decision, not a reaction, and it needs either a command with a reply or a saga, from [[backend/12-microservices/index|section 12]].

**Done when** you can name a step in Mama Put that should stay a call.

## Step 8: your turn
<!-- bite: 12643a37-4ede-4035-a154-65cf0147c6a0 -->

On your own, without the lab: sort these into events and commands, and for each command, say which service should receive it: "charge ₦3,000 to this card", "order 512 was cancelled", "send this text to 0801…", "dish egusi is sold out", "refund order 512".

<details><summary>What you should see</summary>

Events: "order 512 was cancelled" and "egusi is sold out": they report something already true, and any service may care (kitchen, SMS, the menu page). Commands: "charge this card" (to payments), "send this text" (to SMS) and "refund order 512" (to payments): each asks one receiver to do something it might refuse. A good test: if the sender would mind the message being ignored, or needs to know the result, it's a command. A common mix is a subscriber that turns an event into its own commands: the SMS service reads "order 512 was cancelled" and sends itself the command "text the customer".

</details>

**Done when** each message is sorted, with a receiver for each command.

## Check your understanding
<!-- bite: 5fa224c6-cad0-466f-bff0-20ccc2b2fa48 -->

Try each one before you open the answer.

1. <!-- q: exact id="97a8a73e" answer="155" -->
   An order calls four services in turn, taking 30, 50, 40 and 35 ms. How many milliseconds does the customer wait for them, ignoring the order's own work?

   <details><summary>Answer</summary>

   Calls in turn add up: 30 + 50 + 40 + 35 = 155 ms. With an event, the customer waits for none of them.

   </details>

2. <!-- q: mcq id="b55ecc1d" -->
   With calls, loyalty is down and the order code returns an error. What has already happened?

   - [ ] nothing, because the error stops everything
   - [x] the order is saved, the kitchen has it and the customer has been texted
   - [ ] only loyalty has been tried
   - [ ] everything has been rolled back

   <details><summary>Answer</summary>

   Each earlier service acted when it was called. A database transaction can't undo a meal being cooked or a text being sent, so the customer's error message is simply false.

   </details>

3. <!-- q: mcq id="5fb77d1e" -->
   Which of these is an event, not a command?

   - [ ] send a text to 08012345678
   - [ ] charge this card ₦3,000
   - [x] payment for order 512 succeeded
   - [ ] cook order 512

   <details><summary>Answer</summary>

   It reports something that has happened and can't be refused. The others ask one receiver to do something.

   </details>

4. <!-- q: mcq id="9bc40e55" -->
   In the event design, the SMS subscriber has had a bug for two days and has handled nothing. Nobody noticed. What would have caught it?

   - [ ] the order service's error rate
   - [x] an alert on each subscriber's backlog: events it hasn't handled, and how old the oldest is
   - [ ] a bigger events table
   - [ ] calling SMS from the order service as well

   <details><summary>Answer</summary>

   The order service is fine, which is the point of the design, so its error rate shows nothing. Each subscriber needs its own health signal: backlog size and the age of its oldest unhandled event.

   </details>

5. <!-- q: open id="13a4a182" -->
   A teammate proposes making everything an event, including taking the payment: "the order service announces 'order placed', payments charges the card, and the kitchen starts when it sees 'order placed'". Explain what goes wrong, and how you'd change the flow.

   <details><summary>Answer</summary>

   The kitchen reacts to "order placed" without knowing whether the payment worked, so declined cards get cooked meals. The payment is a decision the rest depends on, not a side effect. Change the flow so the kitchen waits for the right event: the order service announces "order placed", payments charges the card and announces "payment succeeded" or "payment failed", and the kitchen and SMS subscribe to "payment succeeded". A failure then leads to "order cancelled", which the others react to. That's choreography with events in the right order. If the steps grow and need undoing when later ones fail, one service coordinating them as a saga ([[backend/12-microservices/index|section 12]]) is easier to follow than events bouncing between five services.

   </details>

## Before moving on
<!-- bite: 6814c44c-a287-4247-a1a7-9047bcc34030 -->

Every subscriber here handled each event exactly once, in order, and every event looked the same. None of that holds for long. [[backend/11-system-design/09-event-driven-architecture-2/index|Event-Driven Architecture 2]] delivers events twice, out of order, and in a new shape, and makes the subscribers cope.

## Related
<!-- bite: 4d9cd811-b61c-4aec-aafc-bcf4031720b6 -->

- [[backend/11-system-design/07-cqrs-2/index|CQRS 2]]: events feeding a read model.
- [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]]: a broker built for many subscribers to one stream of events.
- [[architecture/02-building-blocks/04-messaging-and-async/index|Messaging & Async]]: events, commands and delivery guarantees in the Architecture subject.

## About this lesson
<!-- bite: a15ba237-db97-489a-875a-a4b2eeaa5b37 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 1 of 2 on event-driven architecture, backend section 11.
- **Checked (once run):** the lab runs against a throwaway PostgreSQL with `pg` 8.23.1, with stand-in services taking 30, 50 and 40 ms, and asserts: an order with calls takes at least 120 ms; with loyalty down, 10 orders with calls all error while all 10 are saved, cooked and texted and none get points; an order with an event takes under 30 ms; with loyalty down, 10 orders with events all succeed, kitchen and SMS handle 10, loyalty 0, and after it's back loyalty handles the same 10 in the same order; a new subscriber handles all 20 earlier events. "About 125 ms" is worked out, not measured. Step 8 is the learner's own and isn't in the lab.
