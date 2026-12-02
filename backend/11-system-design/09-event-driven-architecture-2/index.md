---
id: f9e804f0-54a7-4e17-823e-7460f247aeb9
---

# Event-Driven Architecture 2: Duplicates, Order and Changing Events

**Subscribers will get some events twice, some in the wrong order, and some in a shape older than their code; each has a standard defence: remember which events you've applied, apply an event only if it's newer than what you have, and turn old shapes into the new one before reading them.**

## What goes wrong with real events
<!-- bite: bb805b19-76ee-4492-a6ff-dadcba8e8656 -->

[[backend/11-system-design/08-event-driven-architecture-1/index|Event-Driven Architecture 1]]'s subscribers got each event once, in order, in one shape. Real ones don't.

**Twice**: every broker in section 10, and the `deliveries` table, deliver at least once. A subscriber that handles an event and crashes before recording it handles it again after the restart. **Out of order**: events for one order can come through different partitions, retries or services, so "delivered" can arrive before "cooking". **In an old shape**: events are kept for months, and subscribers replay them, but the publisher's code changes. Last year's `order_placed` has `phone`; this year's has `customer.phone`.

This lesson delivers an event twice to a loyalty subscriber, sends an order's status events out of order to a tracking page, and gives a new subscriber an old event, and fixes each.

## Before you start
<!-- bite: d53dc4c1-5e0e-4158-9bf4-8c9505818fcc -->

You should have finished [[backend/11-system-design/08-event-driven-architecture-1/index|Event-Driven Architecture 1]], and know at-least-once delivery from [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]].

After this lesson you will be able to:

1. Make a subscriber idempotent, so a duplicate changes nothing.
2. Apply events by their sequence, so a late one can't undo a newer one.
3. Change an event's shape without breaking the subscribers that read it.
4. Say which changes to an event are safe to make in place.

## Where we stopped
<!-- bite: 56b8a528-8812-440d-ae41-d71719b5d242 -->

`eda.ts` had subscribers that handled each event once, in order. Today we add `consumers.sql` (loyalty points, a `processed` table, and the tracking page's `order_status`) and `consumers.ts`, with a naive and a safe version of each subscriber and an upcaster.

## Think of it like this
<!-- bite: 557054a8-360a-46dc-9482-b5ed7bf81178 -->

The loyalty woman stamps a card for every order on the board. One day the board's order slip is copied twice by mistake, and the customer gets two stamps. So she writes each slip's number in her notebook, and before stamping, she checks it isn't there already.

The delivery boy shouts the order's progress across the yard: "placed!", "cooking!", "delivered!". The wind carries "delivered" across first, then "cooking". The girl at the tracking board writes whatever she hears last, so the board says "cooking" for an order the customer is already eating. Now each shout carries a number, and she ignores a shout with a lower number than the one on the board.

Last year's slips said "phone: 0801…". This year's say "customer: phone 0801…". When she gets an old slip, she copies it onto a new-style slip first, then reads it the usual way.

**Where the picture stops working.** Her notebook only protects her own stamps. If the slip also made someone send a text, that person needs a notebook too.

## Terms used in this lesson
<!-- bite: 937e5a9f-a6f0-4c4f-ae20-cd4876ba3604 -->

1. **At least once**: This is a delivery guarantee: every event arrives, and some arrive more than once.
2. **Idempotent subscriber**: This is a subscriber for which handling an event twice has the same effect as handling it once.
3. **Sequence number**: This is a number that orders one thing's events, here one order's, so a later event always has a higher one.
4. **Schema version**: This is a number on each event saying which shape its data has.
5. **Upcaster**: This is a function that turns an event in an older shape into the newest shape.
6. **Backward compatible**: A change is backward compatible when readers written for the old shape still work with the new events.

## Step 1: tables
<!-- bite: 04ed8ca5-7a6e-4340-bf66-ebeef5924ac8 -->

Create `consumers.sql`:

```sql
-- Loyalty: 10 points for every order. `processed` remembers which events this subscriber has already applied.
CREATE TABLE loyalty_points (phone text PRIMARY KEY, points int NOT NULL);
CREATE TABLE processed (subscriber text NOT NULL, event_id bigint NOT NULL, PRIMARY KEY (subscriber, event_id));

-- The tracking page: one row per order with its latest status, and the sequence number of the event that set it.
CREATE TABLE order_status (order_id bigint PRIMARY KEY, status text NOT NULL, seq int NOT NULL);
```

**Done when** `consumers.sql` exists.

## Step 2: subscribers, naive and safe
<!-- bite: 6ab8a086-1549-45c3-a02a-d81cfd931c57 -->

Create `consumers.ts`:

```ts
import type pg from "pg";

// An event as a subscriber receives it. `id` is unique per event; `version` is the shape of `data`.
export type Event = { id: number; type: string; version: number; data: any };

// ---- Duplicates: the same event delivered twice

// Adds 10 points every time it's called, so a second delivery of the same event adds 10 more.
export async function awardNaive(db: pg.Pool, e: Event) {
  await db.query(`INSERT INTO loyalty_points VALUES ($1, 10)
                  ON CONFLICT (phone) DO UPDATE SET points = loyalty_points.points + 10`, [phone(e)]);
}

// Records the event's id and adds the points in one transaction. A second delivery finds the id already there
// and does nothing, so applying an event twice has the same effect as applying it once.
export async function awardOnce(db: pg.Pool, e: Event) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const seen = await c.query("INSERT INTO processed VALUES ('loyalty', $1) ON CONFLICT DO NOTHING", [e.id]);
    if (seen.rowCount === 1) {
      await c.query(`INSERT INTO loyalty_points VALUES ($1, 10)
                     ON CONFLICT (phone) DO UPDATE SET points = loyalty_points.points + 10`, [phone(e)]);
    }
    await c.query("COMMIT");
  } catch (err) {
    await c.query("ROLLBACK");
    throw err;
  } finally {
    c.release();
  }
}

// ---- Order: events for one order arriving in the wrong order

// Sets whatever status arrived last.
export async function statusNaive(db: pg.Pool, e: Event) {
  await db.query(`INSERT INTO order_status VALUES ($1, $2, $3)
                  ON CONFLICT (order_id) DO UPDATE SET status = EXCLUDED.status, seq = EXCLUDED.seq`,
                 [e.data.order, e.data.status, e.data.seq]);
}

// Sets the status only if this event comes later in the order's own sequence than the one already applied.
export async function statusInSequence(db: pg.Pool, e: Event) {
  await db.query(`INSERT INTO order_status VALUES ($1, $2, $3)
                  ON CONFLICT (order_id) DO UPDATE SET status = EXCLUDED.status, seq = EXCLUDED.seq
                  WHERE order_status.seq < EXCLUDED.seq`,
                 [e.data.order, e.data.status, e.data.seq]);
}

// ---- Shape: order_placed changed from version 1 to version 2
//   v1: { order, phone, total_kobo }
//   v2: { order, customer: { phone }, total: { amount: kobo, currency } }

// Turn any version into the newest, so the rest of the subscriber is written once, for version 2 only.
export function upcast(e: Event): Event {
  if (e.type === "order_placed" && e.version === 1) {
    const { order, phone, total_kobo } = e.data;
    return { ...e, version: 2, data: { order, customer: { phone }, total: { amount: total_kobo, currency: "NGN" } } };
  }
  return e;
}

// The phone number, read the version 2 way.
export function phone(e: Event): string {
  return e.data.customer.phone;
}
```

1. **`awardOnce`** inserts the event's id into `processed` and adds points in the same transaction. If the id is already there, `ON CONFLICT DO NOTHING` inserts nothing, `rowCount` is 0, and the points are skipped.
2. **`statusInSequence`** adds `WHERE order_status.seq < EXCLUDED.seq` to the upsert: a row is replaced only by a later event.
3. **`upcast`** rewrites a version 1 `order_placed` as version 2. Everything after it, like `phone`, is written for version 2 only.

**Done when** `consumers.ts` exists.

## Step 3: the same event twice
<!-- bite: 9c57d5df-09ab-49b6-bdc9-16b7fb8b8ccf -->

Deliver one `order_placed` event twice to `awardNaive`, and another twice to `awardOnce`. Then deliver one to `awardOnce` twice at the same moment.

<details><summary>What you should see</summary>

Naive: 20 points for one order. Idempotent: 10, both times. In the simultaneous case, the second transaction's insert into `processed` waits on the first one's uncommitted row, then finds it and does nothing. Recording the event and applying its effect in the same transaction is what makes this safe: there's no moment where one has happened without the other.

</details>

![The same event delivered twice: the naive subscriber adds 10 points each time; the idempotent one records the event id with the first delivery and skips the second](../../images/bs-duplicate.svg)

When the effect isn't in your database, such as a text sent or a card charged, this trick can't cover it. Pass the event's id as an idempotency key to the provider, which will refuse a second request with the same key; most payment providers accept one.

**Done when** the idempotent subscriber gave 10 points both ways.

## Step 4: events out of order
<!-- bite: 247b8918-2797-41a4-8372-0af4badf48c0 -->

Order 9's status events arrive as "placed" (seq 1), "delivered" (seq 3), then "cooking" (seq 2). Apply them with `statusNaive`, then with `statusInSequence`.

<details><summary>What you should see</summary>

Naive: "cooking", for an order already delivered. In sequence: "delivered": the late "cooking" had a lower `seq` than the row, so the `WHERE` stopped the update.

</details>

![Order 9's statuses arrive placed, delivered, cooking: the naive page ends on cooking; the page that checks sequence numbers ignores the late cooking and stays on delivered](../../images/bs-out-of-order.svg)

The sequence number must come from the publisher, which knows the true order, not from arrival time or the event's global id. Keying Kafka messages by order id, as in [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]], keeps one order's events in one partition, in order, but a redrive from section 10 or a retry can still deliver one late, so check anyway.

**Done when** the sequenced page stayed on "delivered".

## Step 5: an event older than the code
<!-- bite: 41180f89-0c61-4edd-b19d-3590c3794567 -->

Give an old version 1 `order_placed` to the subscriber, first directly (call `phone` on it), then through `upcast`.

<details><summary>What you should see</summary>

Directly: a `TypeError`, because `e.data.customer` is undefined in version 1. Through `upcast`: 10 points, and the upcast event's data is exactly what a version 2 event for the same order would hold. The subscriber is written once, for version 2, and every version it will ever meet goes through one function first.

</details>

![Version 1 and version 2 of order_placed: the upcaster maps phone to customer.phone and total_kobo to total.amount with currency NGN, so the subscriber only ever reads version 2](../../images/bs-upcast.svg)

**Done when** the old event gave 10 points after upcasting.

## Step 6: changing an event safely
<!-- bite: 344f259e-72b7-46b4-b5bd-d8da4e0823f1 -->

Some changes need a new version; some don't. The rule is to think about the readers, not the writer:

1. **Adding a field** is backward compatible. Old readers ignore it; new readers must cope with old events that lack it.
2. **Removing or renaming a field** breaks every reader that uses it. Make a new version, upcast old events, and keep publishing the old field until every subscriber has moved.
3. **Changing a field's meaning** (kobo to naira, local time to UTC) is the most dangerous, because nothing errors: totals are just a hundred times wrong. Always a new field or a new version.
4. **Never edit stored events.** They're the record of what was said at the time. Fix how they're read.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py event-driven-architecture-2/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** you can say which of the four kinds each change you'd make is.

## Step 7: your turn
<!-- bite: 78143f4a-5b97-492f-a9ef-41ae2a5ca6f5 -->

On your own, without the lab: Mama Put wants to add a `delivery_area` to `order_placed` and, separately, to change `total.amount` from kobo to naira. For each, write what changes in the publisher, in the upcaster and in each subscriber, and in what order you'd deploy them.

<details><summary>What you should see</summary>

`delivery_area` is an added field. Publish it now, in version 2 or a 2.1; subscribers that want it treat it as optional (`e.data.delivery_area ?? "unknown"`), since old events don't have it; nothing else changes. Kobo to naira changes a field's meaning, so don't do it in place: add `total.naira` beside `total.amount`, or make version 3 with an upcaster from 2 that divides by 100. Deploy in this order: the upcaster and subscribers that understand version 3 first, then the publisher, so no subscriber ever meets an event it can't read. Keeping amounts in kobo is the simpler answer: integers don't round.

</details>

**Done when** each change has an order of deployment.

## Check your understanding
<!-- bite: 954e4f87-75ef-43a4-9efe-552bca6c1787 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7bdf9ac6" -->
   A subscriber adds points and then records the event id, in two separate transactions. It crashes between them. What happens after the restart?

   - [ ] nothing: the points are rolled back
   - [x] the event is delivered again and the points are added a second time
   - [ ] the event is skipped
   - [ ] the broker removes the duplicate

   <details><summary>Answer</summary>

   The points were committed but the record of the event wasn't, so the subscriber can't tell it already applied it. Recording and applying have to be one transaction.

   </details>

2. <!-- q: exact id="b4040cac" answer="3" -->
   An order's events have seqs 1 (placed), 2 (paid), 3 (cooking), 4 (delivered), and arrive in the order 1, 2, 4, 3. With a sequence check like `statusInSequence`, how many of the four arrivals change the row?

   <details><summary>Answer</summary>

   1 creates it, 2 and 4 replace it, and 3 arrives with a lower seq than 4, so it's ignored: 3 changes.

   </details>

3. <!-- q: mcq id="75d05033" -->
   Which change to `order_placed` is backward compatible?

   - [ ] renaming `phone` to `customer_phone`
   - [x] adding an optional `note` field
   - [ ] changing `total` from kobo to naira
   - [ ] removing `order`

   <details><summary>Answer</summary>

   Readers that don't know `note` ignore it. The others break readers, or, for the units change, give silently wrong numbers.

   </details>

4. <!-- q: mcq id="675a695a" -->
   Why does the subscriber upcast old events instead of the team running an `UPDATE` that rewrites every stored version 1 event into version 2?

   - [ ] `UPDATE` can't change jsonb
   - [x] stored events are the record of what was said; rewriting them risks losing facts, and other readers, copies and archives still hold the old shape
   - [ ] upcasting is faster
   - [ ] version 1 events are deleted after a year

   <details><summary>Answer</summary>

   Events copied to Kafka, backups and other services keep their old shape whatever you do to one table, so every reader needs to handle old versions anyway. An upcaster does that in one place, and the original record stays untouched.

   </details>

5. <!-- q: open id="d1db85ab" -->
   The SMS subscriber texts customers "your order is on its way" when it gets `order_dispatched`. After a redrive of dead letters from section 10, about 200 customers get the text twice, some for orders delivered last week. Explain the two problems and how to fix each.

   <details><summary>Answer</summary>

   First, duplicates: the subscriber isn't idempotent. Keep a `processed` row per event id, written in the same transaction as recording "text sent", and pass the event id to the SMS provider as an idempotency key, since the text itself can't be rolled back. Second, staleness and order: a dispatch event from last week shouldn't text anyone now. Check the current state before acting: if the order is already delivered, or its status's sequence is past "dispatched", skip the text. As in [[backend/10-messaging-and-async/09-dead-letter-queues-2/index|Dead-Letter Queues 2]], a redriven event arrives late, so subscribers have to act on what's true now, not on what the event said was true then.

   </details>

## Before moving on
<!-- bite: ed72dc5f-6564-414f-997a-a2354a555696 -->

That completes the section: copies of one server sharing work, finding each other and keeping no state of their own, and inside them, reading split from writing and services told what happened instead of told what to do. Section 12 cuts Mama Put into separate services that own their own data, and needs all of it: [[backend/12-microservices/index|Microservices]] starts with where to draw the lines, and comes back to the outbox, which writes events like these for other services to read.

## Related
<!-- bite: e57127fa-1929-4585-9f16-5b02d44af8aa -->

- [[backend/11-system-design/08-event-driven-architecture-1/index|Event-Driven Architecture 1]]: events against calls.
- [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]]: why delivery is at least once.
- [[backend/10-messaging-and-async/09-dead-letter-queues-2/index|Dead-Letter Queues 2]]: redrives, which deliver late on purpose.

## About this lesson
<!-- bite: 70207942-d1cd-4b3b-bb72-f227331e6413 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on event-driven architecture, backend section 11.
- **Checked (once run):** the lab runs against a throwaway PostgreSQL with `pg` 8.23.1 and asserts: one event delivered twice gives 20 points through `awardNaive` and 10 through `awardOnce`, and two simultaneous deliveries to `awardOnce` give 10; status events arriving with seqs 1, 3, 2 leave the naive row on "cooking" and the sequenced row on "delivered"; a version 1 event makes `phone` throw a `TypeError`, and after `upcast` gives 10 points, with data equal to the version 2 event's. Step 7 is the learner's own and isn't in the lab.
