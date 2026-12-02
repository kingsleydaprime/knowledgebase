---
id: 4e1d28d3-80ad-4705-81bd-de95b425273e
---

# Queues and Workers 1: A Job Table and Workers That Share It

**A job queue is a list of work to do later: the request writes the job down and answers at once, and separate programs called workers take jobs off the list and do them.**

## What a job queue is
<!-- bite: 60f6b748-e932-4e83-aa26-790c745b2c79 -->

Some work doesn't have to happen before the customer gets an answer. When an order is placed, Mama Put texts the customer "order received". The text matters, but the customer doesn't need to wait for it, and the SMS provider is slow and sometimes down.

A **job queue** splits that work off. The request saves the order, writes down "text this customer" as a row in a `jobs` table, and answers. A **worker**, a separate loop running beside the server, takes jobs from the table one at a time and does them. If the SMS provider is slow, the worker waits for it, not the customer.

The hard part is having several workers. Four workers share one table, and every job must be done exactly once: not skipped, and not done by two of them. This lesson builds the table, gets it wrong first (100 jobs become 397 texts), then gets it right with one PostgreSQL clause, `SKIP LOCKED`.

## Before you start
<!-- bite: 7e4faeaf-e68e-4316-8407-551a4f0535a8 -->

You should have finished [[backend/05-database-internals/08-transactions-2/index|Transactions 2]], where `FOR UPDATE` locked a row so two requests couldn't sell the last plate twice. The [[architecture/02-building-blocks/04-messaging-and-async/index|Messaging & Async]] lesson in the Architecture subject explains queues in general; this one builds one.

After this lesson you will be able to:

1. Move slow work out of a request into a job, saved in the same transaction as the order.
2. Explain why "find a job, do it, then mark it done" makes several workers do the same job.
3. Claim jobs with `UPDATE … FOR UPDATE SKIP LOCKED` so each worker gets a different one.
4. Run several workers and measure how much faster they finish.

## Where we stopped
<!-- bite: cb1cedcb-aedf-4d8a-92fb-1e5be48b3dbe -->

Sections 05 and 06 grew `store/`, and section 09 grew `cache/`. This section grows `jobs/`, beside them. Lesson 01 adds four files: `jobs.sql` (the tables), `sms.ts` (a stand-in SMS provider), `queue.ts` (adding and claiming jobs) and `orders.ts` (placing an order, the slow way and the queued way).

The lab runs everything against a throwaway PostgreSQL, so each count and time below is measured, not guessed.

## Think of it like this
<!-- bite: 45942087-2fe6-40b5-8b0f-02ea3d0e69c3 -->

At lunchtime Mama Put's boy takes an order, then walks to the phone booth to text the customer, waits for the text to go, and walks back. Meanwhile the queue at the counter grows.

So Mama Put hangs a notebook on a nail. The boy writes "text 0803… order received" in it and goes straight back to the counter. Four cousins sit by the booth, take lines from the notebook, and send the texts.

On the first day all four cousins read the top line, all four send it, and the customer gets four texts. So Mama Put adds a rule: before you send a line, put your name next to it. Anyone who sees a name skips to the next line.

**Where the picture stops working.** The cousins can see each other's names being written. Workers on different machines can't see each other at all, so the "name next to it" has to be a lock that the database itself holds.

## Terms used in this lesson
<!-- bite: c2f2a589-55fa-492f-a105-e12286f3de72 -->

1. **Job**: This is one piece of work to do later, stored as a row: what kind of work, and the data it needs.
2. **Worker**: This is a loop, usually in its own process, that takes jobs one at a time and does them.
3. **Claiming a job**: This is a worker marking a job as its own before doing it, so no other worker takes it.
4. **Row lock**: This is PostgreSQL's mark that one transaction is changing a row. Another transaction that wants the same row normally waits.
5. **`SKIP LOCKED`**: This is a clause added to `FOR UPDATE` that tells PostgreSQL not to wait for locked rows: just pass over them and take the next.

## Step 1: tables and a slow SMS provider
<!-- bite: 1e21c64e-84a8-4110-ae35-f53177787463 -->

In `jobs/`, create `jobs.sql`. It has two dishes (one with a single portion left), orders, and the new `jobs` table:

```sql
CREATE TABLE dishes (
  dish     text PRIMARY KEY,
  portions int  NOT NULL
);
INSERT INTO dishes VALUES ('jollof', 1000), ('egusi', 1);

CREATE TABLE orders (
  id    bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  phone text NOT NULL,
  dish  text NOT NULL REFERENCES dishes
);

-- One row per piece of work to do later. A worker changes status from queued to running to done.
CREATE TABLE jobs (
  id      bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  kind    text        NOT NULL,
  payload jsonb       NOT NULL,
  status  text        NOT NULL DEFAULT 'queued',
  created timestamptz NOT NULL DEFAULT now()
);
-- Workers only ever look for queued jobs, oldest first: a small index of just those.
CREATE INDEX jobs_queued ON jobs (id) WHERE status = 'queued';
```

`payload` is `jsonb`, so one table holds every kind of job: a text needs a phone and a message, and a receipt email would need different fields.

## Step 1: the stand-in provider
<!-- bite: c3cf7a2e-b7f4-4209-8ce7-6b0abd8e2db7 -->

Then create `sms.ts`, a fake provider that takes 20 ms a text and counts how many each phone got:

```ts
// A stand-in for the SMS provider. Each send takes `delayMs`, like a call over the internet,
// and `sent` counts how many texts each phone number got. Set `down` to make every send fail.
export class FakeSms {
  delayMs: number;
  down = false;
  sent = new Map<string, number>();
  constructor(delayMs: number) { this.delayMs = delayMs; }

  async send(phone: string, text: string): Promise<void> {
    await new Promise((z) => setTimeout(z, this.delayMs));
    if (this.down) throw new Error("SMS provider unavailable");
    this.sent.set(phone, (this.sent.get(phone) ?? 0) + 1);
  }

  total(): number {
    return [...this.sent.values()].reduce((a, b) => a + b, 0);
  }
}
```

Real providers take 200 ms or more. 20 ms keeps the lab quick, and the differences you'll see only grow with a slower provider.

**Done when** both files exist.

## Step 2: adding and claiming jobs
<!-- bite: 7c21cd02-6b27-4b95-a58e-19adcd7e83a9 -->

Create `queue.ts`. It has everything the lesson uses, and the next steps use each piece in turn:

```ts
import pg from "pg";

export type Job = { id: string; kind: string; payload: any };
type Claim = (db: pg.Pool) => Promise<Job | null>;

// Adding a job is one INSERT. Pass a transaction's client to add it in the same transaction as the order,
// so an order that rolls back leaves no job behind.
export async function enqueue(db: pg.Pool | pg.PoolClient, kind: string, payload: object): Promise<string> {
  const { rows } = await db.query("INSERT INTO jobs (kind, payload) VALUES ($1, $2) RETURNING id", [kind, payload]);
  return rows[0].id;
}

// The wrong way: find a queued job, and mark it done only after doing it.
// Until then, every other worker that looks finds the same job.
export const claimNaive: Claim = async (db) => {
  const { rows } = await db.query(
    "SELECT id, kind, payload FROM jobs WHERE status = 'queued' ORDER BY id LIMIT 1");
  return rows[0] ?? null;
};

// The right way: pick a queued job and mark it running in one statement.
// FOR UPDATE locks the row it picks; SKIP LOCKED makes other workers pass over locked rows
// instead of waiting for them, so at the same moment each worker gets a different job.
export const claim: Claim = async (db) => {
  const { rows } = await db.query(`
    UPDATE jobs SET status = 'running'
    WHERE id = (SELECT id FROM jobs WHERE status = 'queued' ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED)
    RETURNING id, kind, payload`);
  return rows[0] ?? null;
};

// A worker: claim a job, do it, mark it done, and repeat until no job is left. Returns how many it did.
export async function work(db: pg.Pool, handle: (job: Job) => Promise<void>, take: Claim = claim) {
  let done = 0;
  for (let job = await take(db); job; job = await take(db)) {
    await handle(job);
    await db.query("UPDATE jobs SET status = 'done' WHERE id = $1", [job.id]);
    done++;
  }
  return done;
}
```

## Step 2: what each part does
<!-- bite: d991d6be-11c0-402e-b0e6-f1a6f38587f0 -->

1. **`enqueue`** is a plain `INSERT`. It takes either the pool or one client from it, so it can run inside someone else's transaction.
2. **`claimNaive`** only reads. The job stays `queued` until `work` marks it `done`, after the text has gone.
3. **`claim`** reads and marks in one `UPDATE`. The inner `SELECT … FOR UPDATE SKIP LOCKED` picks the oldest queued row that no one else has locked, and the outer `UPDATE` sets it to `running` before the statement ends.
4. **`work`** is the worker loop. Pass it `claimNaive` or `claim` to compare them. It stops when a claim finds nothing.

**Done when** `queue.ts` exists.

## Step 3: placing an order, two ways
<!-- bite: cefd89ec-fdd9-416c-803c-43f0c5050528 -->

Create `orders.ts`:

```ts
import pg from "pg";
import type { FakeSms } from "./sms.ts";
import { enqueue } from "./queue.ts";

// Before: the request saves the order, then texts the customer, and only then answers.
export async function placeOrderInline(db: pg.Pool, sms: FakeSms, phone: string, dish: string) {
  const { rows } = await db.query("INSERT INTO orders (phone, dish) VALUES ($1, $2) RETURNING id", [phone, dish]);
  await sms.send(phone, `Mama Put: order ${rows[0].id} received`);
  return rows[0].id;
}

// After: the request saves the order and a job in one transaction, and answers. A worker sends the text later.
export async function placeOrder(db: pg.Pool, phone: string, dish: string) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const { rows } = await c.query("INSERT INTO orders (phone, dish) VALUES ($1, $2) RETURNING id", [phone, dish]);
    await enqueue(c, "sms", { phone, text: `Mama Put: order ${rows[0].id} received` });
    const left = await c.query(
      "UPDATE dishes SET portions = portions - 1 WHERE dish = $1 AND portions > 0", [dish]);
    if (left.rowCount === 0) throw new Error(`${dish} is sold out`); // ROLLBACK removes the order and the job
    await c.query("COMMIT");
    return rows[0].id;
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}
```

Place 50 jollof orders one after another with each function, timing both, with a 20 ms provider. Predict both times first.

## Step 3: what you should see
<!-- bite: 399d4977-0343-493e-a685-27a1a3cad23b -->

<details><summary>What you should see</summary>

Texting inside the request: about 1,130 ms for 50 orders, at least 50 × 20 ms. With a job instead: about 260 ms, about 5 ms an order, which is the transaction's four statements. None of the 50 queued customers has a text yet: 50 jobs wait in the table.

</details>

![50 orders with a 20 ms SMS provider: about 1,130 ms when the text is sent in the request, about 260 ms when a job is added instead](../../images/bq-request-path.svg)

Now set `sms.down = true` and place one order each way. Inline, the customer gets an error, but the order was already saved, so they may well order again and pay twice. Queued, the order goes through, and the job waits until the provider is back.

**Done when** you've seen both times, and the inline error for an order that exists.

## Step 4: the job leaves with its order
<!-- bite: e7dd645d-26c0-4b37-af58-b51e4d969c94 -->

`egusi` has one portion. Place two egusi orders with `placeOrder`.

<details><summary>What you should see</summary>

The first succeeds. The second throws `egusi is sold out`. It had already inserted its order and its job, but `ROLLBACK` removed both: 1 order, 1 job. Nobody gets "order received" for an order that wasn't placed.

</details>

![One transaction saves the order and its job; four workers take jobs from the table and send the texts](../../images/bq-job-flow.svg)

That's the main reason to keep the queue in the same database as the orders. A queue in Redis or a broker can't join PostgreSQL's transaction, so "save the order, add the job" can half happen. Section 12's outbox lesson deals with that case.

**Done when** the sold-out order left no job.

## Step 5: four naive workers
<!-- bite: 0a6b85d8-6a65-41ed-8e2f-95c12564ec18 -->

Add 100 jobs with `enqueue`, each for a different phone. Start four workers at once, all using `claimNaive`:

```ts
const send = (job: Job) => sms.send(job.payload.phone, job.payload.text);
await Promise.all([1, 2, 3, 4].map(() => work(db, send, claimNaive)));
console.log(sms.total());
```

Predict how many texts 100 jobs produce.

<details><summary>What you should see</summary>

397 texts, and all 100 customers got more than one. All four workers read job 1, all four send it, and all four mark it done. Then all four read job 2. It's 397 rather than 400 because, near the end, the workers drift out of step and now and then one marks a job done just before another looks.

</details>

## The naive race, drawn
<!-- bite: c445b934-69f4-4344-b089-ba7f45c8d095 -->

![Two naive workers both read job 1 as queued, both send it, and both mark it done](../../images/bq-naive-race.svg)

Adding a check such as `UPDATE … WHERE status = 'queued'` before sending doesn't fix it on its own: two workers can still both read `queued` before either writes. Reading and marking have to be one step that only one worker can win.

**Done when** you've seen about 400 texts for 100 jobs.

## Step 6: claiming with SKIP LOCKED
<!-- bite: 4031dfed-37c1-4eb6-802f-f9ca1a70fe52 -->

Run Step 5 again with `claim` (just leave out the third argument to `work`), and print how many jobs each worker did.

<details><summary>What you should see</summary>

100 texts, one per customer, and each worker did 25. Every job ends `done`.

</details>

![Texts for 100 jobs with 4 workers: 397 when workers find a job and mark it later, 100 when they claim with UPDATE … SKIP LOCKED](../../images/bq-duplicates.svg)

## SKIP LOCKED, drawn
<!-- bite: b9528db0-49fa-49bd-8ffb-d500703adec7 -->

![Four claims at once: each passes over rows already locked and takes the next free one](../../images/bq-skip-locked.svg)

`FOR UPDATE` alone is correct but slow: workers 2, 3 and 4 wait for the lock on row 1, then PostgreSQL moves them on to row 2, where they wait again. Claims happen one at a time. In the lab, a claim without `SKIP LOCKED` waits the full 300 ms another connection holds row 1, then takes job 2; with it, job 2 comes back at once.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py queues-and-workers-1/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** 4 workers send exactly 100 texts.

## Step 7: what four workers buy
<!-- bite: bf1247b5-3951-451b-918f-7c0210ed8364 -->

Time one worker on 100 jobs, set every job back to `queued`, then time four.

<details><summary>What you should see</summary>

One worker: about 2,300 ms, the 100 × 20 ms of sending plus the claims. Four workers: about 610 ms, close to a quarter.

</details>

![100 texts of 20 ms each: about 2,300 ms with 1 worker, about 610 ms with 4](../../images/bq-workers-time.svg)

The work is mostly waiting for the provider, so more workers help almost in proportion, until the provider or the database becomes the slow part. Libraries such as pg-boss and graphile-worker (Node), Oban (Elixir) and good_job (Ruby) are built on this same `SKIP LOCKED` claim.

**Done when** you've timed both.

## Step 8: your turn
<!-- bite: a76ce77b-8d8e-4c8c-a5d1-cbab5faf495f -->

On your own, without the lab: the number to watch on a queue is not how many jobs are waiting, but how old the oldest one is. Write `queueStats(db)`, returning the count of queued jobs and the age in milliseconds of the oldest one. Add 200 jobs, run one worker for 1 second, stop it, and print the stats.

<details><summary>What you should see</summary>

About 157 queued, and an oldest age of about a second: one worker does about 43 jobs a second (100 in about 2,300 ms). The query is `SELECT count(*), extract(epoch FROM now() - min(created)) * 1000 FROM jobs WHERE status = 'queued'`. If that age keeps growing, jobs arrive faster than workers finish them, and you need more workers or faster handlers. A count of 10,000 is fine if they're all a second old.

</details>

**Done when** you can print both numbers.

## Check your understanding
<!-- bite: 6a21b60c-8c2c-4d2e-b200-8e541d90142b -->

Try each one before you open the answer.

1. <!-- q: mcq id="75043d3d" -->
   Which work belongs in a background job rather than in the request?

   - [ ] checking the customer's password
   - [ ] reading the price of the dish being ordered
   - [x] emailing a receipt after the order is saved
   - [ ] saving the order itself

   <details><summary>Answer</summary>

   The receipt. The customer doesn't need it before they get their answer, it calls a slow outside service, and it can be retried later. The other three decide what the answer is, so they have to happen in the request.

   </details>

2. <!-- q: exact id="c15253f4" answer="300" -->
   Three workers share a job table and claim with "find a queued job, do it, then mark it done", always in step. 100 jobs are queued. Roughly how many times are jobs done in all?

   <details><summary>Answer</summary>

   About 300. All three find the same oldest job, all three do it, and all three mark it done, for every job. The lab's four workers turned 100 jobs into 397 texts.

   </details>

3. <!-- q: mcq id="761ff971" -->
   A claim uses `SELECT … FOR UPDATE` without `SKIP LOCKED`. What happens when four workers claim at the same moment?

   - [ ] each gets a different job at once
   - [ ] all four get the same job
   - [x] one gets the oldest job; the others wait for its lock, then move on to the next row, one at a time
   - [ ] PostgreSQL reports an error

   <details><summary>Answer</summary>

   It's correct but slow. The other three wait on the lock for row 1. When it's released, PostgreSQL sees row 1 is no longer `queued` and moves each of them on to the next row, where they wait for each other again, so the claims happen one after another. `SKIP LOCKED` lets them pass over row 1 and take rows 2, 3 and 4 straight away.

   </details>

4. <!-- q: mcq id="a604fe2b" -->
   Why add the job with the same database client, inside the order's transaction?

   - [ ] it's faster than a separate `INSERT`
   - [x] if the order rolls back, the job rolls back with it, so no text is sent for an order that doesn't exist
   - [ ] workers can only see jobs added in a transaction
   - [ ] it stops two workers taking the same job

   <details><summary>Answer</summary>

   So both happen or neither does. In the lab, the sold-out egusi order inserted its job, then rolled back, and the job was gone too.

   </details>

5. <!-- q: open id="5f318282" -->
   A team sends welcome emails from a job table with four workers. Most days the queue is empty. On launch day 50,000 people sign up in an hour, and the oldest queued job is 40 minutes old by evening. What is happening, and what would you check before adding workers?

   <details><summary>Answer</summary>

   Jobs arrive faster than the workers finish them, so the backlog and the oldest job's age keep growing. Before adding workers, check what each job is waiting on. If it's the email provider, more workers help until you reach the provider's rate limit, after which they only cause errors. If it's the database answering claims, more workers make it worse. Also check the handlers aren't failing and retrying. Adding workers is the right fix when the work is mostly waiting and the provider has room.

   </details>

## Before moving on
<!-- bite: c422805e-1d90-414b-bdc1-bd2a2c84d1c9 -->

Every job here succeeds. Set `sms.down = true` and run a worker: the handler throws, the worker stops, and the job it was holding stays `running` for ever. No other worker will claim it, because `claim` only takes `queued` jobs. The same happens if a worker's process is killed mid-job. In [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]] we give each claim a lease that runs out, retry failed jobs with growing waits, and stop workers without leaving jobs behind.

## Related
<!-- bite: e9ce623c-f1ca-4228-921e-cf6e43d8b4b0 -->

- [[architecture/02-building-blocks/04-messaging-and-async/index|Messaging & Async]]: queues, at-least-once delivery and load levelling, in general.
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: `FOR UPDATE` and the race it prevents.
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries 1]]: why work that runs twice must be harmless.

## About this lesson
<!-- bite: e34084e3-5022-4c4c-bc28-d4c41bfbc6d4 -->

- **Level:** intermediate. Part 1 of 2 on queues and workers, backend section 10.
- **Checked:** the lab runs against a throwaway PostgreSQL 18.6 and asserts: 50 inline orders with a 20 ms provider take at least 1,000 ms and queued ones under half that (about 1,130 and 260 ms in four runs); with the provider down, inline throws for an order that was saved, and queued adds the job; a sold-out order leaves 1 order and 1 job; 4 naive workers send 380 to 400 texts for 100 jobs, with at least 95 customers texted more than once (397 and 100 in every run); 4 workers claiming with `SKIP LOCKED` send exactly 100, one per phone, each doing at least 15 (25 each in every run); 1 worker takes at least 2,000 ms and 4 under a third of that (about 2,300 and 610 ms); while one connection holds row 1, `claim` returns job 2 at once, and the same claim without `SKIP LOCKED` waits until the lock is released (300 ms) and then returns job 2. Step 8 is the learner's own and isn't in the lab.
