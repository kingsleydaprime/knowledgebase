---
id: e3d7f76b-bda1-47d5-8aa9-b46ecf1dbe57
---

# Read Replicas 2: Routing Reads, and When the Primary Dies

**A read router sends each query to the primary or a replica, and sends a user to the primary only until the replica has their last write.**

## What a read router is
<!-- bite: 8b58475d-0b98-4944-8526-0d6d977db44b -->

[[backend/06-data-modelling/07-read-replicas-1/index|Read Replicas 1]] ended with a bug: Ada places an order, the next page reads from the replica, and her order isn't there. Sending every read to the primary fixes it, but then the replica does nothing. Sending every read to the replica is what caused it.

The answer sits in between. Only Ada has the problem, and only until the replica replays her write. A **read router** remembers where in the WAL each user's last write ended. When that user reads, it asks the replica whether it has replayed that far. If yes, replica; if not, primary. Everyone else always reads the replica. This lesson builds that router, then turns to the replica's other job: becoming the primary when the old one dies, and the orders that can go missing when it does.

## Before you start
<!-- bite: e8f68ae9-1a0e-426a-a9bf-cf43a24d8b53 -->

You should have finished [[backend/06-data-modelling/07-read-replicas-1/index|Read Replicas 1]]: you've run a primary and a replica and measured lag in bytes of WAL.

After this lesson you will be able to:

1. Route reads between a primary and a replica so users always see their own writes.
2. Explain why position in the WAL is a better test than "wait a few seconds".
3. Promote a replica to primary, and say which commits can be lost.
4. Explain split brain, and why the old primary has to be stopped.

## Where we stopped
<!-- bite: f320ad2a-3684-411e-b69d-21d65ef42df5 -->

`store/model/` has `replica.ts`: `placeOrder`, `getOrder`, `lagBytes` and `waitForReplica`. The API still has one database connection. Today it gets two pools and a router between them.

## Think of it like this
<!-- bite: 2c804018-0a4f-4416-912d-14b465d09d14 -->

Back at Mama Put's: the niece in the corner keeps a copy of the order book. Mama Put now gives every customer who places an order a ticket with a number: the line in the book where their order was written.

When a customer comes to check, the niece looks at their ticket. If her copy has reached that line, she answers. If not, she sends them to Mama Put. A customer with no ticket can always ask the niece: there's nothing of theirs she could be missing.

**Where the picture stops working.** The ticket is easy for the niece to check. The router has to ask the replica, a query, before deciding where to send the read. That costs a little, and only users who have written recently pay it.

## Terms used in this lesson
<!-- bite: 3e5ffa23-b684-4a63-9573-b60807b82ff1 -->

1. **Read router**: This is code that decides which database each query goes to.
2. **Read-your-writes**: This is the promise that a user always sees their own changes, even if other users' views lag behind.
3. **Failover**: This is making a replica the new primary when the old one fails.
4. **Promote**: This is the command that turns a replica into a primary: `SELECT pg_promote()`.
5. **Split brain**: This is two servers both acting as primary at once, each taking writes the other never sees.
6. **Fencing**: This is making sure the old primary can't take writes any more, by stopping it, cutting it off from clients, or both.

## Step 1: a router
<!-- bite: 11553bd2-6b17-4fe3-9074-a758ea2b7aee -->

In `store/model/`, create `router.ts`:

```ts
import pg from "pg";

// Sends writes to the primary and reads to the replica, except when the replica hasn't yet
// replayed this user's last write: then that user's read goes to the primary.
export class Router {
  primary: pg.Pool;
  replica: pg.Pool;
  lastWrite = new Map<string, string>();     // user → the primary's WAL position after their last write
  sent = { primary: 0, replica: 0 };

  constructor(primary: pg.Pool, replica: pg.Pool) {
    this.primary = primary;
    this.replica = replica;
  }

  async write(user: string, sql: string, params: unknown[] = []) {
    const result = await this.primary.query(sql, params);
    const { rows } = await this.primary.query("SELECT pg_current_wal_lsn() AS lsn");
    this.lastWrite.set(user, rows[0].lsn);
    this.sent.primary++;
    return result;
  }

  async read(user: string, sql: string, params: unknown[] = []) {
    const needed = this.lastWrite.get(user);
    if (needed && !(await this.replicaHas(needed))) {
      this.sent.primary++;
      return this.primary.query(sql, params);
    }
    this.sent.replica++;
    return this.replica.query(sql, params);
  }

  async replicaHas(lsn: string): Promise<boolean> {
    const { rows } = await this.replica.query("SELECT pg_last_wal_replay_lsn() >= $1::pg_lsn AS ok", [lsn]);
    return rows[0].ok;
  }
}
```

## Step 1: what each piece does
<!-- bite: 9a928664-cffd-4456-adea-a85a4b58214c -->

1. **`write`** sends the statement to the primary, then records the primary's WAL position for this user. That position is at or past the end of their write.
2. **`read`** checks whether this user has written. If not, they can't be missing anything of their own, so it goes to the replica.
3. **`replicaHas`** asks the replica whether its replay position has passed the user's. One small query.
4. **`sent`** counts where queries went, so the lab can check the routing.

The parameters are written as fields and assigned in the constructor, rather than `constructor(private primary …)`, because Node runs this TypeScript by stripping the types, and that shorthand isn't a type.

## Step 2: Ada and Bayo
<!-- bite: 346d19c1-1eba-459b-afb2-c20a32db548b -->

Pause the replica's replay, as in Read Replicas 1, so it stays behind. Then:

```ts
const router = new Router(primary, replica);
await router.write("ada", "INSERT INTO orders (phone, dish) VALUES ($1, $2) RETURNING id", ["08000000042", "jollof"]);
const MINE = "SELECT count(*)::int AS n FROM orders WHERE phone = $1";
console.log((await router.read("ada", MINE, ["08000000042"])).rows, (await router.read("bayo", MINE, ["08000000042"])).rows);
console.log(router.sent);
```

Ada had 5 orders before. Predict both counts, and where each read went.

<details><summary>What you should see</summary>

Ada sees 6: her read went to the primary, because the replica hadn't reached her write. Bayo, looking at the same customer, sees 5 from the replica, a moment behind. `sent` is `{ primary: 2, replica: 1 }`: Ada's write and read, and Bayo's read.

</details>

## Step 2: after the replica catches up
<!-- bite: 7b08605d-3460-482a-a3ed-03e779381d41 -->

Resume replay, wait with `waitForReplica`, and read as Ada again.

<details><summary>What you should see</summary>

6 again, but now from the replica: `sent` becomes `{ primary: 2, replica: 2 }`. Once the replica has passed her write, Ada is just another reader.

</details>

![The router: a read goes to the replica unless the replica hasn't yet replayed this user's own last write](../../images/bm-router.svg)

**Done when** Ada sees 6 both times, and the second read went to the replica.

## How much reaches the primary
<!-- bite: d88d6f12-da65-4f57-9063-faad6e83a03d -->

The lab runs one write by Ada, waits for the replica, then sends 100 reads from 100 different users. `sent` is `{ primary: 1, replica: 100 }`: the primary does only the write.

That's the point of the design. Only a user's reads straight after their own write, while lag lasts, go to the primary. On a site where most visits are reading, nearly all the read load moves to replicas, and every user still sees their own changes.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py read-replicas-2/typescript` starts a throwaway primary and replica, runs the checks, and checks this page still shows the same code.

## Why not "primary for 5 seconds after a write"?
<!-- bite: 91e135ad-0ba0-4e73-ad35-b489d348fa55 -->

The common shortcut is a timer: after a user writes, send their reads to the primary for a few seconds. It's simpler, and it's wrong in both directions:

1. **When lag is short**, which is nearly always, it sends reads to the primary for no reason.
2. **When lag is long**, during a big migration, a busy hour, or a replica far away, 5 seconds isn't enough, and the bug comes back exactly when it does the most harm.

The WAL position is the real answer to "has the replica got my write?". A timer only guesses.

Two practical notes. `lastWrite` lives in one process's memory here. With several API servers behind a load balancer, keep it where all of them can see it: in the user's session, or a cookie holding the LSN. And with several replicas, check the one you're about to read from, since each has its own lag.

## Step 3: when the primary dies
<!-- bite: 1d59a158-ddcd-4d17-a9f5-968c3a1d760f -->

A replica's other job is to take over. The primary's disk fails; you **promote** the replica and point the API at it. With asynchronous replication, though, the primary told some clients "done" before sending their WAL. The lab acts that out. First it cuts the replica off from the primary, as a network fault or a dead primary would:

```sql
ALTER SYSTEM SET primary_conninfo = '';
SELECT pg_reload_conf();
```

Then it places an order on the primary, which commits and returns its id. Then it promotes the replica: `SELECT pg_promote();`. Predict: does the new primary have that order?

<details><summary>What you should see</summary>

`pg_promote()` returns `true`, and `pg_is_in_recovery()` is now `false`: the replica is a primary. The order isn't on it. The old primary confirmed it to the customer, but its WAL never reached the replica. On the new primary, it never happened.

</details>

**Done when** you've promoted the replica and seen the confirmed order missing.

## Step 3: two primaries
<!-- bite: 024e55dd-50c9-4cb9-b001-88110cccf13f -->

The old primary isn't dead in the lab; it's just cut off. Write one order to each server:

<details><summary>What you should see</summary>

Both accept the write. The old primary now has the lost order and its new one; the new primary has only its own. Two servers, both taking orders, with different histories that can't simply be merged.

</details>

![Failover with asynchronous replication: the replica is promoted without the order it never received, and the old primary keeps taking writes](../../images/bm-failover.svg)

This is **split brain**, and it's why failover is more than one command. Before promoting, the old primary must be **fenced**: stopped, or cut off so no client can reach it. Tools that manage failover, such as Patroni, or a cloud provider's managed database, fence first and promote second. Doing it by hand at 3 am is how two primaries happen.

## What failover costs, in orders
<!-- bite: def983b2-a23a-4d2e-8422-ef82287974bb -->

With asynchronous replication, a failover can lose the last moments of commits: whatever was in the WAL but not yet sent. Read Replicas 1's lag numbers are what that means in practice. Under normal load the replica is a few hundred bytes behind, a handful of orders. Under heavy load it's more.

If that's not acceptable for some data, say payments, there are three options:

1. **Synchronous replication** for the whole server, so a commit waits until a replica has the WAL. Every write gets slower.
2. **`SET LOCAL synchronous_commit = remote_apply`** in just the transactions that matter, such as payments. Those wait; the rest don't.
3. **Make the client safe to retry.** With an idempotency key from [[backend/03-api-engineering/09-idempotency-and-retries-2/index|Idempotency and Retries 2]], a payment that vanished in a failover is retried and recorded once.

## Step 4: your turn
<!-- bite: 22182b4f-3a4d-43e4-9850-a95e2ef0cd5c -->

On your own, without the lab: extend `Router` with a `maxWaitMs` option. When a user's read finds the replica behind, wait up to `maxWaitMs` for it to catch up (poll `replicaHas` every 10 ms) before falling back to the primary. Test it with replay paused (it should fall back after the wait) and with replay running (it should usually go to the replica).

<details><summary>What you should see</summary>

With replay paused, the read takes about `maxWaitMs` and goes to the primary. With replay running and a few milliseconds of lag, a wait of 50 ms usually sees the replica catch up, and the read goes to the replica. This trades a little latency on that one read for less load on the primary, which is worth it when the primary is the bottleneck.

</details>

**Done when** both cases route as described.

## Check your understanding
<!-- bite: 6bad3358-7ad3-47e9-9adc-8aebeaacac72 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0f6a9d42" -->
   With the router, which read goes to the primary?

   - [ ] any read while the replica has any lag
   - [x] a read by a user whose last write the replica hasn't replayed yet
   - [ ] every read for 5 seconds after any write
   - [ ] reads by users who have never written

   <details><summary>Answer</summary>

   Only a user whose own last write is past the replica's replay position. Users who haven't written, or whose writes the replica has replayed, read the replica.

   </details>

2. <!-- q: exact id="d58c1e7b" answer="2" -->
   With replay paused, Ada writes once and reads once, and Bayo, who has never written, reads once. How many of these three queries go to the primary?

   <details><summary>Answer</summary>

   2: Ada's write, and Ada's read, because the replica hasn't replayed her write. Bayo's read goes to the replica.

   </details>

3. <!-- q: mcq id="7a3f60c5" -->
   Why is "send a user to the primary for 5 seconds after they write" a weak fix?

   - [ ] it's too slow to compute
   - [x] lag is usually far shorter, wasting the primary, and sometimes longer, bringing the bug back
   - [ ] replicas refuse reads for 5 seconds after a write
   - [ ] it breaks transactions

   <details><summary>Answer</summary>

   It guesses at the lag. Usually lag is milliseconds, so most of those reads didn't need the primary; under load it can be longer than 5 seconds, and then the user can't see their write again.

   </details>

4. <!-- q: mcq id="b2e47f18" -->
   A primary fails and its asynchronous replica is promoted. Which orders can be missing on the new primary?

   - [ ] none: replication copies everything
   - [ ] every order from the last hour
   - [x] orders the old primary committed but hadn't yet sent to the replica
   - [ ] orders still in progress when it failed, but no committed ones

   <details><summary>Answer</summary>

   With asynchronous replication, the primary confirms a commit before sending its WAL. Commits whose WAL hadn't reached the replica when the primary failed are gone, though their clients were told they succeeded.

   </details>

5. <!-- q: open id="35c9e8a0" -->
   During an outage, an engineer promotes the replica, but the old primary had only lost its network for 30 seconds. It comes back, and some API servers still have it in their config. Describe what happens to the data, what this is called, and what should have been done first.

   <details><summary>Answer</summary>

   Both servers take writes: some API servers send orders to the old primary, others to the new one. Each has orders the other doesn't, and ids can clash, so the two histories can't simply be combined. That's split brain. Before promoting, the old primary should have been fenced: stopped, or cut off from every client (and its address removed from config), so only one server could take writes. Failover tools such as Patroni, or a managed database, fence first and promote second.

   </details>

## Before moving on
<!-- bite: 52696d77-ca62-4022-b503-164b5cc8a546 -->

Replicas spread the reads. Every replica still holds all the data, though, and every write still goes to one primary. When the writes, or the data itself, are too much for one server, the only way left is to split the data across servers: some customers on one, some on another. In [[backend/06-data-modelling/09-sharding-1/index|Sharding 1]] we spread Mama Put's customers across four databases by a hash of their phone number, and find the queries that now have to ask all four.

## Related
<!-- bite: 0225bbbd-97b3-435e-b6ae-6b22e564da22 -->

- [[backend/06-data-modelling/07-read-replicas-1/index|Read Replicas 1]]: the replica, lag and the read-your-own-write bug.
- [[databases/32-replication-and-scaling-1|Replication and scaling]]: failover, synchronous replication and consistency, as theory.
- [[backend/03-api-engineering/09-idempotency-and-retries-2/index|Idempotency and Retries 2]]: retrying safely after a lost commit.

## About this lesson
<!-- bite: 18cc988b-24f7-4bcf-aa2c-4c290feac636 -->

- **Level:** intermediate. Part 2 of 2 on read replicas, backend section 06.
- **Checked:** the lab starts a throwaway PostgreSQL 18.6 primary and streaming replica and asserts: with replay paused, after Ada's write her read sees 6 orders from the primary and Bayo's sees 5 from the replica (`sent` 2 and 1); after catching up, Ada's read goes to the replica; one write and 100 reads by other users send 1 query to the primary and 100 to the replica; with the replica cut off (`primary_conninfo` emptied), an order committed on the primary is missing after `pg_promote()`, which returns `true`; both servers then accept a write, and their counts differ by one. Patroni, managed failover and the `synchronous_commit` settings are from their documentation, not run here. Step 4 is the learner's own and isn't in the lab.
