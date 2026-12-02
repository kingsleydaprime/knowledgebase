---
id: da12c391-118e-4eb1-9a29-dcdfd02e9dc0
---

# The Outbox 2: A Relay You Can Run in Production

**A production relay has to run as more than one copy without publishing rows twice, keep one order's events in order, publish within milliseconds without hammering the database, and stop the outbox growing for ever; row locks, an advisory lock, `LISTEN`/`NOTIFY` and a cleanup job do each.**

## What a production relay needs
<!-- bite: a3fb6b62-329c-4a73-8532-d02c87890a15 -->

[[backend/12-microservices/03-the-outbox-1/index|The Outbox 1]]'s relay was a loop called by hand. In production it's a process that runs all the time, next to the orders service, and that raises four questions.

**Copies**: you run two, so one can die, and now both see the same unsent rows. **Order**: order 512's "placed" must reach the kitchen before its "paid", and two relays can each take one. **Speed**: polling the outbox every few milliseconds is a query storm; polling every few seconds makes every event seconds late. **Size**: a sent row is never needed again, but it stays.

This lesson answers each one with something PostgreSQL already has, and measures it.

## Before you start
<!-- bite: d2b0b92d-060b-42bd-81a9-d55844a1d8cb -->

You should have finished [[backend/12-microservices/03-the-outbox-1/index|The Outbox 1]], and know `SKIP LOCKED` from [[backend/10-messaging-and-async/01-queues-and-workers-1/index|Queues and Workers 1]].

After this lesson you will be able to:

1. Run several relays that each publish a row once, with `FOR UPDATE SKIP LOCKED`.
2. Explain why that loses ordering, and keep it with a single leader chosen by an advisory lock.
3. Wake the relay at commit with `LISTEN`/`NOTIFY` instead of polling.
4. Clean up sent rows safely.

## Where we stopped
<!-- bite: 1203f4ae-159f-4218-8ad3-895eb3b3dbee -->

`outbox.ts` has a relay that publishes, then marks sent. Today we add `relay.sql`, the outbox plus a trigger that sends a notification on every insert, and `relay.ts`, with a relay pass that can lock rows, a leader relay, a listening relay and a cleanup.

## Think of it like this
<!-- bite: 047abb64-60a2-417f-9845-2bd5f397c388 -->

Mama Put now has two runners going through the order book's margin notes, in case one is off sick. On the first day both shout every note, and the kitchen hears everything twice. So each runner puts her thumb on the notes she's taking, and the other skips notes with a thumb on them.

That causes a new problem: runner one takes "order 12: placed", runner two takes "order 12: paid", and runner two is faster. The kitchen hears "paid" for an order it's never heard of. So Mama Put gives one runner a whistle: only the runner holding the whistle shouts, and if she goes home, she leaves the whistle and the other picks it up.

Instead of checking the book every minute, the runner now waits by the counter, and the counter boy rings a bell each time he writes an order.

**Where the picture stops working.** If the runner is in the toilet when the bell rings, she misses it. So she also checks the book every few minutes anyway.

## Terms used in this lesson
<!-- bite: 78f28b96-668b-4b30-a4f8-aa55d34def52 -->

1. **`FOR UPDATE SKIP LOCKED`**: This locks the rows a query returns and skips rows another transaction has locked, so concurrent relays split the rows between them.
2. **Advisory lock**: This is a lock on a number, not a row, that PostgreSQL holds for a session until it's released or the connection closes. Here it elects a leader.
3. **Leader**: This is the one copy, out of several, that does a job at a time.
4. **`LISTEN` and `NOTIFY`**: These are PostgreSQL's built-in messages: a session that has run `LISTEN outbox` is told whenever a committed transaction ran `NOTIFY outbox`.
5. **Retention**: This is how long sent rows are kept before they're deleted.

## Step 1: the outbox, with a bell
<!-- bite: f9bbbb1d-3ebc-496f-8f32-312ee1739257 -->

Create `relay.sql`:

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

-- Wake the relay the moment an outbox row is committed, instead of making it ask every second.
-- NOTIFY is delivered at COMMIT, and not at all if the transaction rolls back.
CREATE FUNCTION outbox_notify() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  PERFORM pg_notify('outbox', '');
  RETURN NULL;
END $$;
CREATE TRIGGER outbox_notify AFTER INSERT ON outbox FOR EACH STATEMENT EXECUTE FUNCTION outbox_notify();
```

The trigger fires once per `INSERT` statement, not once per row, and the notification is held until the transaction commits. A rolled-back order rings no bell.

**Done when** `relay.sql` exists.

## Step 2: the relays
<!-- bite: 42c1e6c9-7eab-4142-878f-68221f3f3302 -->

Create `relay.ts`:

```ts
import pg from "pg";

export class FakeBroker {
  published: { id: number; payload: any }[] = [];
  async publish(id: number, payload: any) { this.published.push({ id, payload }); }
}

// Add an event to the outbox, as placeOrderWithOutbox did, on its own here so the relay has work.
export async function addEvent(db: pg.Pool, payload: any) {
  await db.query("INSERT INTO outbox (topic, payload) VALUES ('orders', $1)", [payload]);
}

// One pass of the relay: take up to `batch` unsent rows, publish them, mark them sent, in one transaction.
//   lock "none":  any number of relays can take the same rows, and each publishes them.
//   lock "skip":  FOR UPDATE SKIP LOCKED: each row goes to one relay, as with section 10's job table.
export async function relayOnce(db: pg.Pool, broker: FakeBroker, o: { batch: number; lock: "none" | "skip" }) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const { rows } = await c.query(`SELECT id, payload FROM outbox WHERE sent_at IS NULL ORDER BY id LIMIT $1
                                    ${o.lock === "skip" ? "FOR UPDATE SKIP LOCKED" : ""}`, [o.batch]);
    for (const r of rows) await broker.publish(Number(r.id), r.payload);
    if (rows.length) await c.query("UPDATE outbox SET sent_at = now() WHERE id = ANY($1)", [rows.map((r) => r.id)]);
    await c.query("COMMIT");
    return rows.length;
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}

// A relay that only publishes while it holds a PostgreSQL advisory lock, so of several copies one is the
// leader and publishes everything in order; if it dies, its connection closes, the lock is released, and
// another copy takes over on its next try.
export async function leaderRelay(broker: FakeBroker, db: pg.Pool) {
  const me = new pg.Client();
  await me.connect();
  return {
    async tryOnce() {
      const { rows: [{ got }] } = await me.query("SELECT pg_try_advisory_lock(4242) AS got");
      if (!got) return -1;                                   // someone else is the leader
      let n = 0, k;
      while ((k = await relayOnce(db, broker, { batch: 100, lock: "none" })) > 0) n += k;
      return n;
    },
    die: () => me.end(),                                     // the connection closes: the lock goes with it
  };
}

// Wait for NOTIFY instead of polling: run a pass whenever an outbox row is committed, and every `fallbackMs`
// anyway, in case a notification was missed while the relay was reconnecting.
export async function listeningRelay(db: pg.Pool, broker: FakeBroker, fallbackMs: number) {
  const listener = new pg.Client();
  await listener.connect();
  let running = Promise.resolve();
  const pass = () => { running = running.then(() => relayOnce(db, broker, { batch: 100, lock: "skip" })).then(() => {}); };
  listener.on("notification", pass);
  await listener.query("LISTEN outbox");
  const timer = setInterval(pass, fallbackMs);
  return { stop: async () => { clearInterval(timer); await running; await listener.end(); } };
}

// Delete rows sent more than `olderThan` ago. Unsent rows are never deleted.
export async function cleanup(db: pg.Pool, olderThan: string) {
  const r = await db.query("DELETE FROM outbox WHERE sent_at < now() - $1::interval", [olderThan]);
  return r.rowCount ?? 0;
}
```

1. **`relayOnce`** publishes and marks a batch in one transaction. With `lock: "skip"`, its rows are locked until it commits, so another relay skips them.
2. **`leaderRelay`** asks for advisory lock 4242. Only one session can hold it; the others get `false` and do nothing.
3. **`listeningRelay`** runs a pass on each notification, one at a time, and every `fallbackMs` as well.
4. **`cleanup`** deletes rows sent more than a given time ago.

**Done when** `relay.ts` exists.

## Step 3: two relays, with and without locking
<!-- bite: e0914c82-6ff4-41ac-a5b8-bccde8a927ce -->

Fill the outbox with 100 events ("placed" then "paid" for 50 orders), and run two relays at once with batches of 5: first with no locking, then with `SKIP LOCKED`.

<details><summary>What you should see</summary>

No locking: more than 100 published, probably close to 200: both relays read the same unsent rows and both publish them. `SKIP LOCKED`: exactly 100, each id once. But look at the order: some orders likely had "paid" published before "placed", because one relay took the batch with "placed" and the other the batch after it, and finished first.

</details>

![Two relays with SKIP LOCKED share the rows, so each is published once, but batches finish in any order: order 12's paid can be published before its placed](../../images/bm-skip-locked.svg)

**Done when** `SKIP LOCKED` published exactly 100.

## Step 4: one leader
<!-- bite: 83ba88dd-82e2-4634-945f-97b8c55399c1 -->

Start two leader relays. Have the first try, then the second. Then make the first "die" (close its connection), add 10 events, and have the second try again.

<details><summary>What you should see</summary>

The first publishes all 100; the second gets -1, "not the leader". After the first dies, the second gets the lock and publishes the 10 new events. No order had "paid" before "placed": one relay, reading in id order, publishes in id order.

</details>

A leader keeps order and makes the relay's speed one process's speed. If that's too slow, split by key: relay $k$ of $n$ takes only orders with `order_id % n = k`, each with its own advisory lock, which keeps each order's events in order, the way Kafka's partitions do in [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]].

**Done when** the leader handed over after it died.

## Step 5: woken by `NOTIFY`
<!-- bite: ef3da714-31d0-4271-9f3c-665bb495e2e7 -->

Start a listening relay with a 1-second fallback, add 10 events at random moments, and time each from commit to publish.

<details><summary>What you should see</summary>

An average of a few milliseconds. A relay polling every second would average about 500 ms: half the interval, on average, before it next looks. The fallback still matters: notifications sent while the listener was reconnecting are lost, and the next timed pass picks those rows up.

</details>

![Time from commit to publish: polling every second waits up to 1,000 ms, about 500 on average; LISTEN/NOTIFY wakes the relay within a few ms](../../images/bm-notify.svg)

**Done when** the average was under 50 ms.

## Step 6: cleaning up
<!-- bite: c1a277c6-20bb-4b2d-896e-ba143eaab8ad -->

Publish the 100 events, add 5 more and leave them unsent, age the sent rows by 8 days, and delete rows sent more than 7 days ago.

<details><summary>What you should see</summary>

100 deleted, 5 left, all unsent. Keep sent rows a few days so you can answer "was order 512's event published, and when?", then delete them in a nightly job. At Mama Put's 100,000 orders a month, an outbox never cleaned grows by 100,000 rows a month and its index with it. Very busy systems drop daily partitions instead of deleting, as in [[backend/06-data-modelling/06-partitioning-2/index|Partitioning 2]].

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py the-outbox-2/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** cleanup deleted only sent rows.

## Step 7: your turn
<!-- bite: bec79fca-3dc9-4d7d-8569-1df3b446c2b9 -->

On your own, without the lab: instead of a relay, some teams use change data capture: Debezium reads PostgreSQL's write-ahead log and publishes each new outbox row to Kafka. Find out what that needs (a replication slot, `wal_level = logical`), and write down one thing it does better than this lesson's relay and one new thing it can break.

<details><summary>What you should see</summary>

Better: no polling and no relay code to maintain; it reads committed changes in commit order straight from the log, with very low lag, and doesn't need `sent_at` at all. New risk: a replication slot keeps every bit of WAL the reader hasn't confirmed, so if Debezium stops for a day, PostgreSQL's disk fills with WAL and the database itself can stop. It needs monitoring of slot lag, and a plan to drop the slot if the reader is gone for good. It's also one more system (Kafka Connect) to run.

</details>

**Done when** you have one advantage and one risk.

## Check your understanding
<!-- bite: b909e5b1-a212-42ce-ba1c-3c1fd312a283 -->

Try each one before you open the answer.

1. <!-- q: mcq id="13e11ca6" -->
   Two relays run the same `SELECT … WHERE sent_at IS NULL LIMIT 10` at the same moment, without locking. What happens?

   - [ ] PostgreSQL gives them different rows
   - [x] they get the same 10 rows, and each publishes them
   - [ ] the second one waits
   - [ ] one of them fails

   <details><summary>Answer</summary>

   A plain `SELECT` doesn't lock, so both see the same unsent rows. `FOR UPDATE SKIP LOCKED` makes the second skip rows the first has locked.

   </details>

2. <!-- q: mcq id="19845cd9" -->
   Why do relays using `SKIP LOCKED` lose the order of one order's events?

   - [ ] `SKIP LOCKED` sorts randomly
   - [x] consecutive batches go to different relays, which can finish in either order
   - [ ] PostgreSQL reorders committed rows
   - [ ] the broker reorders them

   <details><summary>Answer</summary>

   Each relay keeps id order within its own batch, but nothing orders one relay's batch against the other's.

   </details>

3. <!-- q: exact id="2d8d5659" answer="2500" -->
   A relay polls every 5 seconds. On average, how many milliseconds does an event wait in the outbox before the relay sees it?

   <details><summary>Answer</summary>

   Events arrive at random points between polls, so on average halfway: 2,500 ms.

   </details>

4. <!-- q: mcq id="e12e1459" -->
   The leader relay's machine loses its network. What happens to the advisory lock?

   - [ ] it's held for ever, and nothing is published until someone removes it
   - [x] PostgreSQL ends the dead session once it notices the connection is gone, releasing the lock, and another relay takes over
   - [ ] both relays become leader
   - [ ] the lock moves with the relay

   <details><summary>Answer</summary>

   An advisory lock lives as long as its session. When the connection is detected as gone (by TCP keepalives or a timeout), the session ends and the lock is released. Set keepalive settings so that's seconds, not hours.

   </details>

5. <!-- q: open id="cd58e909" -->
   A teammate adds a cleanup that runs `DELETE FROM outbox WHERE id < (SELECT max(id) - 1000 FROM outbox)`, keeping the last 1,000 rows. Explain what can go wrong, and fix it.

   <details><summary>Answer</summary>

   It deletes by position, not by whether a row was published. If the broker is down for an hour and 5,000 events pile up unsent, the cleanup deletes 4,000 of them, and they're lost, which the outbox exists to prevent. Delete only rows that are sent and old enough to be of no more use: `DELETE FROM outbox WHERE sent_at < now() - interval '7 days'`. Add an alert on the number and age of unsent rows, since a growing backlog means the relay or broker is stuck.

   </details>

## Before moving on
<!-- bite: f98a9cfb-7b2b-4e32-8c16-33c7a0e90f8b -->

The outbox gets an event from one service to another reliably. It doesn't make a change in two services one step: the order can be saved while the payment fails. The textbook answer is a transaction across both databases. [[backend/12-microservices/05-distributed-transactions/index|Distributed Transactions]] builds one with two-phase commit, and shows why it's avoided.

## Related
<!-- bite: 1646a920-635a-4f2a-9f2b-6eb9842373bd -->

- [[backend/12-microservices/03-the-outbox-1/index|The Outbox 1]]: why the outbox exists.
- [[backend/10-messaging-and-async/01-queues-and-workers-1/index|Queues and Workers 1]]: `SKIP LOCKED` on a job table.
- [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]]: keys and partitions for ordering.

## About this lesson
<!-- bite: 9815876b-a697-47d6-8be0-47c88ba77f8a -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on the outbox, backend section 12.
- **Checked (once run):** the lab runs against a throwaway PostgreSQL with `pg` 8.23.1 and a stand-in broker, and asserts: two relays without locking publish more than 100 of 100 rows, and with `SKIP LOCKED` exactly 100, each once; of two leader relays, the first publishes 100 and the second gets -1, and after the first's connection closes the second publishes the 10 new rows, with no order's "paid" before its "placed"; a listening relay publishes 10 events an average of under 50 ms after commit; cleanup of rows sent over 7 days ago deletes 100 and leaves the 5 unsent. "Close to 200" and "a few milliseconds" are worked out, not measured. Step 7 is the learner's own and isn't in the lab.
