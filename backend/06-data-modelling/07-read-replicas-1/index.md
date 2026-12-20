---
id: 4f4051ca-c0b1-43be-9ab3-a98829ed4fe4
---

# Read Replicas 1: A Second Database That Copies the First

**A read replica is a second database server that copies every change from the main one, the primary, so it can answer reads while the primary takes the writes.**

## What a read replica is
<!-- bite: d54402c5-e400-4546-9d46-1185f22fc288 -->

Most of Mama Put's traffic is reading: menus, order pages, the kitchen screen, reports. Writes are the orders themselves, a small share. When one server is busy answering all those reads, a second server holding the same data can take half of them, or more.

That second server is a **read replica**. The primary keeps a log of every change it makes, the WAL, and streams it to the replica, which replays each change in order. The replica answers `SELECT`s and refuses everything else. It's never quite up to date, though: there's always a moment between the primary committing a change and the replica replaying it. This lesson starts a real replica, measures how far behind it is, and shows the bug that gap causes: a customer who can't see the order they just placed.

## Before you start
<!-- bite: 0892743a-a529-43d0-a0f6-908e68587036 -->

You should have finished [[backend/06-data-modelling/06-partitioning-2/index|Partitioning 2]]. You also need `pg_basebackup`, which comes with PostgreSQL's server tools, as `initdb` does.

After this lesson you will be able to:

1. Start a streaming replica of a PostgreSQL primary and check which server is which.
2. Explain replication lag, and measure it in bytes of WAL and in seconds.
3. Show the read-your-own-write bug, and say when it happens.
4. Explain why a replica refuses writes.

## Where we stopped
<!-- bite: 2adcdc1a-65fb-433e-91e2-f875944ada0b -->

`store/model/` has well-shaped, partitioned tables on one server. Today it gets a second server. The lab's `with-replica.sh` makes both in a temporary folder; on a real system, your cloud provider's "add read replica" button does the same thing.

## Think of it like this
<!-- bite: 7b8fa098-1818-4341-b9b5-f61cb8038043 -->

Mama Put has one order book, and the queue to look things up in it is out of the door. So her niece sits in the corner with a copy. Every time Mama Put writes an order, she shouts it across, and the niece writes it into her copy. Customers who only want to check something ask the niece. Mama Put only has to deal with new orders.

Ada places an order with Mama Put, walks straight over to the niece and asks "is my order there?". The niece hasn't finished writing it down. "No order for you," she says, and Ada is confused, because she just paid.

**Where the picture stops working.** The niece can hear and write quickly, so the gap is usually tiny, milliseconds. But it's never zero, and when the copying gets busy or the line between them is slow, it can grow to seconds or minutes.

## Terms used with replicas
<!-- bite: e4d37e4e-d389-4b0a-9109-7b612880dd1d -->

1. **Primary**: This is the server that takes every write. There's one.
2. **Replica** (or **standby**): This is a server that copies the primary by replaying its WAL. It answers reads and refuses writes.
3. **Streaming replication**: This is the replica keeping a connection open to the primary and receiving WAL as it's written.
4. **Replay**: This is the replica applying a WAL record, making the same change the primary made.
5. **Replication lag**: This is how far the replica is behind: in bytes of WAL not yet replayed, or in seconds since the last replayed change.
6. **LSN** (log sequence number): This is a position in the WAL, such as `0/3000148`. The primary's current LSN against the replica's replay LSN gives the lag in bytes.

## Step 1: a primary and a replica
<!-- bite: a12dae25-c502-4059-97d5-3bc65ea0ba5a -->

The lab's `labs/shared/with-replica.sh` does four things. Read it once; these are the steps of setting up any replica:

1. `initdb` and `pg_ctl start` make and start the primary, as in section 05.
2. `pg_basebackup -h … -D replica -R -X stream` copies the running primary's files into a new folder. `-R` writes the settings that make the copy a replica, including where its primary is.
3. `pg_ctl -D replica start` starts the copy on another port. It sees those settings, connects to the primary and starts streaming.
4. The command you run gets `PGPORT` for the primary and `REPLICA_PORT` for the replica.

In your script, connect to both: `new pg.Pool()` for the primary, `new pg.Pool({ port: Number(process.env.REPLICA_PORT) })` for the replica.

## Step 1: which is which
<!-- bite: 38f0d81a-f4d5-41e9-96a7-f9276ecc00b1 -->

Load 1,000 orders on the primary (the lab's `orders.sql`, with an identity `id`). Then ask each server `SELECT pg_is_in_recovery()`, and count the orders on the replica.

<details><summary>What you should see</summary>

The primary says `false`, the replica `true`: a replica is, to PostgreSQL, a server permanently recovering from the primary's log. The replica has all 1,000 orders, though you only ever wrote to the primary.

</details>

**Done when** the replica has 1,000 orders and says it's in recovery.

## Step 2: tools for watching the copy
<!-- bite: 13ef79ba-c782-4285-a964-4cfe695a9776 -->

In `store/model/`, create `replica.ts`:

```ts
import pg from "pg";

type Db = pg.Pool | pg.PoolClient | pg.Client;

// The two halves of an order endpoint, each given the database it should use.
export async function placeOrder(db: Db, phone: string, dish: string): Promise<number> {
  const { rows } = await db.query("INSERT INTO orders (phone, dish) VALUES ($1, $2) RETURNING id", [phone, dish]);
  return Number(rows[0].id);
}

export async function getOrder(db: Db, id: number) {
  const { rows } = await db.query("SELECT id, phone, dish FROM orders WHERE id = $1", [id]);
  return rows[0] ?? null;            // null becomes a 404
}

// How far behind the replica is, in bytes of WAL: what the primary has written minus what the replica has replayed.
export async function lagBytes(primary: Db, replica: Db): Promise<number> {
  const p = (await primary.query("SELECT pg_current_wal_lsn() AS lsn")).rows[0].lsn;
  const r = (await replica.query("SELECT pg_last_wal_replay_lsn() AS lsn")).rows[0].lsn;
  const { rows } = await primary.query("SELECT pg_wal_lsn_diff($1, $2) AS bytes", [p, r]);
  return Number(rows[0].bytes);
}

// Wait until the replica has replayed everything the primary had written when we asked.
export async function waitForReplica(primary: Db, replica: Db, timeoutMs = 5000) {
  const target = (await primary.query("SELECT pg_current_wal_lsn() AS lsn")).rows[0].lsn;
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    const { rows } = await replica.query("SELECT pg_last_wal_replay_lsn() >= $1::pg_lsn AS done", [target]);
    if (rows[0].done) return;
    await new Promise((r) => setTimeout(r, 10));
  }
  throw new Error("replica did not catch up in time");
}
```

## Step 2: what each piece does
<!-- bite: c8bb12b6-041b-47e8-9ed9-699117eab1d7 -->

1. **`placeOrder` and `getOrder`** are the two halves of an order endpoint, each given whichever database it should use. Today we'll hand `getOrder` the replica.
2. **`pg_current_wal_lsn()`** is the primary's position in its log: how much it has written.
3. **`pg_last_wal_replay_lsn()`** is the replica's position: how much it has replayed.
4. **`pg_wal_lsn_diff`** subtracts one from the other, giving the lag in bytes. 0 means caught up.
5. **`waitForReplica`** notes the primary's position, then polls the replica until it has replayed that far. The lab uses it to wait for the copy before checking.

## Step 3: a write reaches the replica
<!-- bite: c6073ba1-5615-4c27-ab30-cf0890e14856 -->

Place an order on the primary, wait, and read it from the replica:

```ts
const id = await placeOrder(primary, "08000000042", "jollof");
await waitForReplica(primary, replica);
console.log(await getOrder(replica, id), await lagBytes(primary, replica));
```

<details><summary>What you should see</summary>

Order 1001, Ada's jollof, on the replica, and a lag of `0`. On a quiet laptop the wait is a few milliseconds.

</details>

![A read replica: the primary streams its write-ahead log to a second server, which replays it and answers reads](../../images/bm-replication.svg)

**Done when** you've read an order from the replica that you wrote to the primary.

## Step 4: reading your own write too soon
<!-- bite: bb9fa96c-5e96-485a-a64b-7515be112859 -->

A real replica falls behind when it's busy, or far away, or replaying a big change. To make the lag stay put long enough to look at, pause replay on the replica: `SELECT pg_wal_replay_pause()`. It keeps receiving WAL but stops applying it. Then:

```ts
const id = await placeOrder(primary, "08000000042", "suya");
console.log(await getOrder(primary, id), await getOrder(replica, id), await lagBytes(primary, replica));
```

Predict first: what does the replica say?

<details><summary>What you should see</summary>

The primary has order 1002. The replica returns `null`: the endpoint would answer `404 Not Found`. The lag is about 200 bytes, one order's worth of WAL. Run `SELECT pg_wal_replay_resume()`, wait, and the replica has it.

</details>

## The bug, drawn
<!-- bite: 68b8b96f-3366-4f88-a0a0-9e188efecfb7 -->

![Reading your own write too soon: the order is on the primary, but the replica hasn't replayed it yet](../../images/bm-read-your-write.svg)

This is the **read-your-own-write** problem. It's the most common replica bug: a customer submits a form, the next page reads from a replica, and their change "didn't save". Refresh, and it's there. It only shows when the reads after a write are quick and lag is high, which is why it slips through testing on a laptop and turns up in production at the busiest hour.

## Who the bug affects
<!-- bite: edaa3d91-fe6c-4b8f-a599-a7fd73ba4405 -->

Every other user is fine: they don't know the order exists, so not seeing it yet is no surprise. The problem is only for the user who made the change. [[backend/06-data-modelling/08-read-replicas-2/index|Read Replicas 2]] fixes it for exactly that user.

**Done when** you've seen `null` from the replica and the order from the primary at the same moment.

## Step 5: how big the lag gets
<!-- bite: 4b079a6c-c8e7-46d4-95bd-75f683063052 -->

Lag grows with how much the primary writes while the replica isn't keeping up. Pause replay again, insert 1,000 orders in one `INSERT … SELECT`, and measure `lagBytes`.

<details><summary>What you should see</summary>

About 166,000 bytes, and the replica's count hasn't moved. One order was about 200 bytes; 1,000 orders in one statement is about 166 bytes each. Resume, wait, and all 1,000 appear at once.

</details>

## Lag, drawn
<!-- bite: d753a79b-be95-472d-bd5d-d481973b204f -->

![How far behind a paused replica is, in bytes of WAL: about 200 after 1 order, about 166,000 after 1,000](../../images/bm-lag-bytes.svg)

Bytes tell you how much the replica has to catch up on. Seconds tell you how stale its answers are: on the replica, `SELECT now() - pg_last_xact_replay_timestamp()` is the time since the last change it replayed. Watch both. Alert when lag in seconds passes what the app can live with, and investigate when bytes keep climbing.

**Done when** you've seen the lag grow and drop back to 0.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py read-replicas-1/typescript` starts a throwaway primary and replica, runs the checks, and checks this page still shows the same code.

## Step 6: the replica refuses writes
<!-- bite: 00bf2332-fd83-420e-bbe0-4203a91fd968 -->

Call `placeOrder(replica, "08000000042", "jollof")`.

<details><summary>What you should see</summary>

`ERROR 25006: cannot execute INSERT in a read-only transaction`. A replica only changes by replaying the primary's log. If it took writes of its own, its copy would no longer match, and the next WAL record from the primary could clash with them.

</details>

That error is also a good alarm. If your API ever sees `25006`, some write went to a replica: usually a connection string mixed up in config, or a read pool used for a write by mistake.

**Done when** you've seen `25006`.

## Why lag happens at all
<!-- bite: 2c728536-2cc6-4e64-ae61-876a29388f20 -->

By default, replication is **asynchronous**: the primary commits, tells the client "done", and sends the WAL on its way. It doesn't wait for the replica. That's what keeps writes fast, and it's also why lag exists.

PostgreSQL can be told to wait instead (`synchronous_commit` with a named synchronous standby), so a commit only returns once a replica has the WAL. That removes the risk of losing a commit if the primary dies, but every write now waits for a round trip to the replica. And "has received" isn't "has replayed", so even then, a read on the replica straight after can miss the write. Most systems stay asynchronous and handle lag in the application.

## Step 7: your turn
<!-- bite: 88400a99-53ad-46db-8893-4e449d92ae73 -->

On your own, without the lab: write `lagSeconds(replica)` using `pg_last_xact_replay_timestamp()`. Then pause replay, wait 2 seconds, place an order on the primary, wait 1 more second, and print it. Predict the number first.

<details><summary>What you should see</summary>

At least 3 seconds, not 1. `pg_last_xact_replay_timestamp()` is the commit time of the last transaction the replica replayed, which was before you paused, so it counts from then. The measure only says how old the replica's data is, not how long ago a particular write happened. On a primary with no writes at all, it climbs too, though nothing is missing.

</details>

**Done when** you can explain the number you got.

## Check your understanding
<!-- bite: f71c38de-eaed-4ae7-8ed7-d2b35ef54335 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4c1e8b70" -->
   A user changes their profile name, and the next page, which reads from a replica, still shows the old name. Refreshing a second later shows the new one. What is this?

   - [ ] a lost update
   - [x] reading your own write before the replica replayed it
   - [ ] the replica refusing the write
   - [ ] drift in a copied column

   <details><summary>Answer</summary>

   The write went to the primary and the read to a replica that hadn't replayed it yet. A second later it has, so the refresh shows the new name.

   </details>

2. <!-- q: exact id="a9f3c25e" answer="0" -->
   A primary's current LSN and a replica's replay LSN are both `0/5A0001C8`. What is the replication lag in bytes?

   <details><summary>Answer</summary>

   0: the replica has replayed everything the primary has written.

   </details>

3. <!-- q: mcq id="2d7e5f13" -->
   An API logs `ERROR 25006: cannot execute UPDATE in a read-only transaction`. What's the most likely cause?

   - [ ] the table is locked
   - [ ] the user lacks permission
   - [x] the write was sent to a replica
   - [ ] the transaction was rolled back

   <details><summary>Answer</summary>

   A replica refuses all writes with `25006`. Some code used the read connection, or the replica's address, for a write.

   </details>

4. <!-- q: mcq id="96b0e4ad" -->
   Why is replication asynchronous by default?

   - [ ] replicas can't receive WAL while it's being written
   - [x] so a commit doesn't wait for the replica, keeping writes fast
   - [ ] synchronous replication isn't possible in PostgreSQL
   - [ ] so replicas can take writes too

   <details><summary>Answer</summary>

   The primary commits and answers the client without waiting for any replica. That keeps writes fast, at the cost of lag, and of possibly losing the newest commits if the primary fails before sending them.

   </details>

5. <!-- q: open id="7f2b0c86" -->
   A team moves every `SELECT` in their API to a read replica to take load off the primary. Within a day, users report that new orders "vanish" after checkout and reappear later. Explain what's happening, why testing didn't catch it, and two ways to fix it.

   <details><summary>Answer</summary>

   The order confirmation page reads the order from the replica straight after it was written to the primary, and the replica hasn't replayed it yet, so it looks missing until it catches up. On a test machine the lag is milliseconds, shorter than the gap between requests, so it never shows; in production, under load, lag grows. Fixes: send a user's reads to the primary for a while after they write, or compare the replica's replay position with the position after the user's write and use the primary until the replica passes it (Read Replicas 2). For the confirmation page itself, simply return the order from the write's own `RETURNING` and don't read it back at all.

   </details>

## Before moving on
<!-- bite: 4c4ee73f-57a1-4590-93a0-a9adc437d448 -->

The replica takes reads off the primary, but sends some of them back wrong: the user who just wrote can't see their write. In [[backend/06-data-modelling/08-read-replicas-2/index|Read Replicas 2]] we write a router that sends reads to the replica unless that user's own last write hasn't arrived yet. Then we look at the other thing a replica is for: taking over when the primary dies, and what goes missing when it does.

## Related
<!-- bite: 5b6a8aa9-c8f6-47df-95da-f98a03c743a3 -->

- [[databases/32-replication-and-scaling-1|Replication and scaling]]: synchronous and asynchronous replication, and the consistency problem, as theory.
- [[databases/29-durability-and-recovery-1|Durability and recovery]]: the WAL a replica replays.
- [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]]: a second server means a second pool.

## About this lesson
<!-- bite: c295a296-e9a7-4088-9e96-86ede6339620 -->

- **Level:** intermediate. Part 1 of 2 on read replicas, backend section 06.
- **Checked:** the lab starts a throwaway PostgreSQL 18.6 primary and a streaming replica made with `pg_basebackup -R`, and asserts: the replica is in recovery, has the primary's 1,000 orders and refuses a write with `25006`; a new order reaches the replica after `waitForReplica` with a lag of 0; with replay paused, the new order is on the primary and `null` on the replica, at a lag between 100 and 400 bytes (200 in every run so far), and on the replica after resuming; 1,000 orders while paused give a lag between 140,000 and 200,000 bytes (165,920 every run so far), and all arrive after resuming. Pausing replay stands in for a slow replica. The synchronous replication settings are from PostgreSQL's documentation, not run here. Step 7 is the learner's own and isn't in the lab.
