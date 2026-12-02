---
id: 7d9cedd4-0f92-4182-be0f-21e05871f77a
---

# The Outbox 1: Saving and Publishing as One Step

**Saving a change to the database and publishing an event to a broker are two separate steps, and a crash or an outage between them loses the event; the outbox writes the event to a table in the same transaction as the change, and a relay publishes it from there afterwards.**

## What the outbox is
<!-- bite: 2729ce0b-f21f-4bd9-b5a1-31db51c02d82 -->

Once Mama Put is split, the orders service must tell the others about each order: "order 512 placed". So it saves the order in PostgreSQL and publishes the event to a broker, RabbitMQ or Kafka from [[backend/10-messaging-and-async/index|section 10]]. That's a **dual write**: two systems, two steps, no transaction covering both. [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]]'s last step met this and left it open.

If the process dies after the commit and before the publish, the order exists and nobody hears of it: no cooking, no text, no payment. Publishing first doesn't help: then a rollback after the publish announces an order that doesn't exist.

The **outbox** makes it one step. The orders service writes the event into an `outbox` table in the same transaction as the order, so both are saved or neither is. A **relay** reads unsent rows and publishes them, marking each one sent. This lesson crashes the dual write and the relay on purpose and counts what each loses.

## Before you start
<!-- bite: 83260373-8b02-482f-a565-27c06f408da9 -->

You should have finished [[backend/12-microservices/02-service-boundaries-2/index|Service Boundaries 2]], and seen events in a table in [[backend/11-system-design/07-cqrs-2/index|CQRS 2]].

After this lesson you will be able to:

1. Explain why a dual write can't be made safe by ordering the two steps.
2. Write an event to an outbox in the same transaction as its change.
3. Write a relay that publishes from the outbox.
4. Say what the outbox guarantees (nothing lost) and what it doesn't (nothing twice).

## Where we stopped
<!-- bite: 1c759b8d-32e3-44ac-b560-e7ad146909d4 -->

Section 11's events stayed in one database and were read there. Now they have to reach other services through a broker. Today we add `outbox.sql`, `orders` and `outbox`, and `outbox.ts`, with a stand-in broker, both ways of placing an order, and the relay.

## Think of it like this
<!-- bite: a7f64c25-628a-4a3c-981d-df824ad13f37 -->

The order counter writes each order in the book, then runs across the yard to shout it to the kitchen. One day the counter boy trips after writing an order and before shouting it. The order is in the book; the kitchen never cooks it; the customer waits for ever.

The new rule: write the order in the book, and on the same page, in the margin, write "tell the kitchen". A runner goes through the book all day, shouts every margin note to the kitchen, and ticks it. If the counter boy trips, the note is already in the book. If the runner trips after shouting and before ticking, the next runner shouts that one again, and the kitchen hears it twice.

**Where the picture stops working.** The runner can't tell whether the kitchen heard him before he tripped. So the kitchen has to cope with hearing an order twice, which is the next lesson's job, and section 11's.

## Terms used in this lesson
<!-- bite: ef80db17-c4b7-456c-852b-cec97edd9416 -->

1. **Dual write**: This is changing two systems, such as a database and a broker, as two separate steps with nothing to keep them in step.
2. **Outbox**: This is a table of events waiting to be published, written in the same transaction as the change each one describes.
3. **Relay**: This is the process that reads the outbox, publishes each event and marks it sent. Some call it a message relay or an outbox publisher.
4. **At least once**: This is the outbox's guarantee: every event is published, and some more than once.
5. **Phantom event**: This is an event published for a change that was then rolled back.

## Step 1: the tables
<!-- bite: b50669b5-3dae-410a-9361-9259e89c1e1d -->

Create `outbox.sql`:

```sql
CREATE TABLE orders (id bigserial PRIMARY KEY, phone text NOT NULL, total_kobo int NOT NULL);

-- The outbox: events waiting to be published, written in the same transaction as the change they describe.
-- The relay publishes each one to the broker and then marks it sent.
CREATE TABLE outbox (
  id      bigserial PRIMARY KEY,
  topic   text NOT NULL,
  payload jsonb NOT NULL,
  sent_at timestamptz
);
CREATE INDEX outbox_unsent ON outbox (id) WHERE sent_at IS NULL;
```

The partial index keeps finding unsent rows fast however many sent rows pile up.

**Done when** `outbox.sql` exists.

## Step 2: both ways, and the relay
<!-- bite: 680305f6-4a53-40b4-884d-01f176229926 -->

Create `outbox.ts`:

```ts
import type pg from "pg";

// A stand-in for a broker such as RabbitMQ or Kafka from section 10: it keeps what it was sent, and can be down.
export class FakeBroker {
  published: { topic: string; payload: any }[] = [];
  down = false;
  async publish(topic: string, payload: any) {
    if (this.down) throw new Error("broker unavailable");
    this.published.push({ topic, payload });
  }
}

// `crash` stands in for the process dying at the worst moment: a deploy, an out-of-memory kill, a power cut.
export class Crash extends Error {}

// Two steps: commit the order, then publish its event. A crash between them leaves an order nobody hears of.
export async function placeOrderDualWrite(db: pg.Pool, broker: FakeBroker, phone: string, total: number, crash = false) {
  const { rows: [o] } = await db.query("INSERT INTO orders (phone, total_kobo) VALUES ($1, $2) RETURNING id", [phone, total]);
  if (crash) throw new Crash();
  await broker.publish("orders", { type: "order_placed", order: Number(o.id), total });
  return Number(o.id);
}

// One step: the order and its event are written in one transaction. Publishing is the relay's job, later.
export async function placeOrderWithOutbox(db: pg.Pool, phone: string, total: number) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const { rows: [o] } = await c.query("INSERT INTO orders (phone, total_kobo) VALUES ($1, $2) RETURNING id", [phone, total]);
    await c.query("INSERT INTO outbox (topic, payload) VALUES ('orders', $1)",
                  [{ type: "order_placed", order: Number(o.id), total }]);
    await c.query("COMMIT");
    return Number(o.id);
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}

// The relay: publish unsent outbox rows, oldest first, marking each sent after the broker has it. If the broker
// is down it stops and tries again next run. A crash after publishing but before marking means that row is
// published again next run: the outbox gives at-least-once, never less. Returns how many it published.
export async function relay(db: pg.Pool, broker: FakeBroker, o: { batch: number; crashAfterPublish?: (id: number) => boolean }) {
  const { rows } = await db.query("SELECT id, topic, payload FROM outbox WHERE sent_at IS NULL ORDER BY id LIMIT $1", [o.batch]);
  let n = 0;
  for (const r of rows) {
    try {
      await broker.publish(r.topic, r.payload);
    } catch {
      return n;
    }
    if (o.crashAfterPublish?.(Number(r.id))) throw new Crash();
    await db.query("UPDATE outbox SET sent_at = now() WHERE id = $1", [r.id]);
    n++;
  }
  return n;
}
```

1. **`placeOrderDualWrite`** commits (each `db.query` outside a transaction commits on its own) and then publishes. `crash` throws between the two.
2. **`placeOrderWithOutbox`** writes the order and the outbox row in one transaction, and never talks to the broker.
3. **`relay`** publishes, then marks sent. `crashAfterPublish` throws between those two.

**Done when** `outbox.ts` exists.

## Step 3: crashing the dual write
<!-- bite: 276c5691-8aea-429d-9035-286d3b0a18d8 -->

Place 100 orders with the dual write, crashing between commit and publish on every 10th.

<details><summary>What you should see</summary>

100 orders saved, 90 events published. Ten customers paid and nobody cooked. In production nobody would see an error for most of these, because the crash took the error log with it. The ratio here is forced; in real life it's rare, which makes it worse: it happens a few times a month, on deploy days, and each one is a support ticket nobody can explain.

</details>

![Dual write: the order commits, then the process dies before publishing, so the order exists and its event never does](../../images/bm-dual-write.svg)

**Done when** you've seen 10 orders without events.

## Step 4: the broker is down
<!-- bite: 346d5a58-ffb9-4274-bb05-6ac4ae47091d -->

Mark the broker as down and place one order with the dual write.

<details><summary>What you should see</summary>

The call fails, but the order is saved and its event is gone. Retrying the publish in a loop helps until the process restarts; catching the error and moving on loses it for certain. With the dual write, the broker's uptime is part of every order's.

</details>

**Done when** you've seen a saved order with no event.

## Step 5: the outbox with the broker down
<!-- bite: 4b675516-24ee-4aba-8834-e62bee506995 -->

Mark the broker as down, place 20 orders through the outbox, run the relay, then bring the broker back and run it again.

<details><summary>What you should see</summary>

All 20 orders succeed. 0 published while the broker was down, and all 20 once it was back. The relay stopped at the first failed publish and left everything unsent for the next run.

</details>

![The outbox: the order and its outbox row commit together; the relay publishes each row and marks it sent, retrying while the broker is down](../../images/bm-outbox.svg)

**Done when** the relay published all 20 after the broker came back.

## Step 6: crashing the relay
<!-- bite: a5a7f49f-c3f6-4dd0-b257-0ab96d7f2732 -->

Place 100 orders through the outbox, then run the relay with a crash after the publish of every 10th row (once each), restarting it each time.

<details><summary>What you should see</summary>

All 100 orders heard of, and 110 messages published: each crashed row was published, not marked, and published again after the restart. Nothing lost, 10 twice. There's no way to close that gap, because the publish and the mark are in two systems again; the outbox moved the dual write to a place where retrying is safe. Every subscriber must be idempotent, as in [[backend/11-system-design/09-event-driven-architecture-2/index|Event-Driven Architecture 2]]; the event's outbox id makes a good key.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py the-outbox-1/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** you've seen 100 heard of and 110 published.

## Step 7: your turn
<!-- bite: 5bc57026-868f-44e3-b847-1d15ac621dc1 -->

On your own, without the lab: Mama Put's payments service charges a card through a provider's API and then saves the payment in its database. That's a dual write too. Work out what a crash between the two does, and which order of steps, plus what else, makes it safe.

<details><summary>What you should see</summary>

Charge then crash: the customer is charged and Mama Put has no record, so it may charge again. Save then charge then crash: a record says "charging" with no result. The safe pattern: save a payment row as `pending` with a fresh idempotency key first, commit, then call the provider with that key, then save the result. After a crash, a job finds `pending` rows and calls the provider again with the same key; the provider sees the key and returns the first result instead of charging twice. An outbox can't help with the provider, since it's not your broker, but the same idea applies: write down what you're about to do before doing it, and make doing it twice harmless.

</details>

**Done when** your steps survive a crash at any point.

## Check your understanding
<!-- bite: 1688f8f0-f406-4a17-83e0-316e281e8150 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0d851df3" -->
   The orders service publishes the event first and then commits the order. The commit fails because a dish sold out. What happened?

   - [ ] nothing: the event is rolled back with the transaction
   - [x] the kitchen and payments heard about an order that doesn't exist
   - [ ] the broker refuses the event
   - [ ] the order is saved anyway

   <details><summary>Answer</summary>

   A broker isn't part of the database transaction, so a publish can't be rolled back. Publishing first trades lost events for phantom ones.

   </details>

2. <!-- q: exact id="761ab7d5" answer="0" -->
   With the outbox, the orders service crashes between its `INSERT INTO outbox` and its `COMMIT`, 50 times in a month. How many events are lost?

   <details><summary>Answer</summary>

   None. Without a commit, neither the order nor its outbox row exists, so there's no order to have lost an event for.

   </details>

3. <!-- q: mcq id="471e6739" -->
   The relay publishes a row and crashes before marking it sent. What happens next?

   - [ ] the row is lost
   - [x] after the restart it's published again, so subscribers get it twice
   - [ ] the broker removes the duplicate
   - [ ] the order is rolled back

   <details><summary>Answer</summary>

   The relay only knows what it marked. That's at least once, which is why subscribers must handle duplicates.

   </details>

4. <!-- q: mcq id="1a72c01b" -->
   Why is the outbox a table in the orders service's own database, not in a shared one?

   - [ ] shared databases are slower
   - [x] only a table in the same database can be written in the same transaction as the order
   - [ ] the relay can only read local tables
   - [ ] for security

   <details><summary>Answer</summary>

   The whole point is one transaction covering the change and its event, which is only possible inside one database.

   </details>

5. <!-- q: open id="92c51ca3" -->
   A teammate says: "Our broker has 99.99% uptime, so the dual write is fine; the outbox is extra complexity." Reply, with numbers if you can.

   <details><summary>Answer</summary>

   Broker uptime is only one of the ways to lose an event. The others are the process dying between commit and publish (every deploy, every crash, every out-of-memory kill), a network blip on the publish, and a timeout that doesn't say whether the publish happened. At 100,000 orders a month, losing even 1 in 10,000 is 10 orders a month that were paid for and never cooked, with no error anywhere to find them by. And 99.99% uptime is still about 4 minutes a month during which every order loses its event. The outbox costs one table, one insert in the transaction, and a relay loop, and turns all of those into "published a bit later" or "published twice", both of which the subscribers already have to handle.

   </details>

## Before moving on
<!-- bite: 541e719c-6b96-4ee2-af54-57a014b3c38f -->

The relay here was the simplest possible: a loop that someone calls. A real one runs all the time, has to keep events in order when it runs as several copies, must not let the outbox grow for ever, and shouldn't poll the table every few milliseconds to be quick. [[backend/12-microservices/04-the-outbox-2/index|The Outbox 2]] builds that relay.

## Related
<!-- bite: 24028c21-0d49-4bfe-b1d7-cd0279511562 -->

- [[architecture/03-architectural-patterns/05-transactional-outbox/index|Transactional Outbox]]: the pattern in the Architecture subject.
- [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]]: where the dual write first showed up.
- [[backend/11-system-design/09-event-driven-architecture-2/index|Event-Driven Architecture 2]]: subscribers that cope with duplicates.

## About this lesson
<!-- bite: 798a4920-d28b-40fa-8f03-39e4867b8185 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 1 of 2 on the outbox, backend section 12.
- **Checked (once run):** the lab runs against a throwaway PostgreSQL with `pg` 8.23.1 and a stand-in broker, and asserts: 100 dual-write orders crashing between commit and publish on every 10th give 100 orders and 90 events; a dual write with the broker down saves the order and publishes nothing; 20 outbox orders with the broker down all succeed, 0 are published while it's down and all 20 after; 100 outbox orders with the relay crashing after every 10th publish are all heard of, with 110 messages published. Step 7 is the learner's own and isn't in the lab.
