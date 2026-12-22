---
id: 82f5efb9-529e-4536-a85f-536bd7baef58
---

# Background Jobs and Queues 1: Queues and a Worker

**A background job is a piece of work the server does *after* it has answered the request, or on a timer, instead of while the customer waits.**

## Before you start
<!-- bite: e7ff5eff-c5eb-4873-8137-c8eb56bffd96 -->

You should have payments and webhooks from [[backend/frameworks/express/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]], including its hand-made webhook sender, because this lesson replaces it.

After this lesson you will be able to:

1. Say which work belongs in the request and which belongs in a job.
2. Run Redis and BullMQ, and give the app one door for adding jobs.
3. Run jobs in a separate worker program, with retries, backoff, and jobs that should never be retried.

## What a background job is
<!-- bite: 56364f4d-800f-498d-b65f-c9c04d85b589 -->

Payments and Webhooks 3 ended with a little job queue we built by hand, and more slow work is coming: receipts, photos, hourly checks. So where does work go that the customer shouldn't have to wait for, and who does it? **A queue is the list those jobs wait in, and a worker is the program that takes jobs off the list and does them.** Ada taps "Pay", and her screen should say "Paid!" in a second. The receipt email, the delivery partner's webhook, the photo resizing: none of that needs to happen *before* she sees it. It just needs to happen, reliably, soon.

This is part 1 of 2. Here we decide what goes in a job, start Redis and BullMQ, and build the worker. Part 2 uses the jobs, schedules them, closes the gap between Postgres and Redis, and tests them.

## Where we stopped
<!-- bite: 919fd95b-d166-409e-be31-b3d5380b9b87 -->

At the end of Payments and Webhooks 3 we had built, without saying so, a little job queue: the `webhook_deliveries` table, a loop that wakes every 5 seconds, a lease so two servers don't send the same webhook, backoff with jitter.

It works. But look at what's coming:

1. **Receipts.** When a payment succeeds, Ada should get an email.
2. **Photos.** Security 2 said real systems re-encode every uploaded photo and make smaller copies. That takes a second or two of hard work per photo.
3. **The safety net.** Payments and Webhooks 2 promised an hourly check on payments still `started`, in case a webhook never arrived.
4. **Webhooks** to Okada Riders, which already have their own loop.

Write a table, a loop and a lease for each of those, and you have four little queues, each with its own bugs. Time for a real one.

## Think of it like this
<!-- bite: 33d99bbc-05df-414f-af27-6a77a0747319 -->

At Mama Put, the person who takes your order isn't the person who cooks it. The waiter writes your order on a slip and pins it to the board in the kitchen. Then he's free to take the next customer's order.

The cooks take slips off the board, one at a time, and cook. If there's a rush, Mama calls in another cook, and two people take slips off the same board. If a cook burns a pot, he puts the slip back up and tries again.

The board is the queue. Each slip is a job. The cooks are workers. And the waiter, who just pins slips up and moves on, is our Express app.

**Where the picture stops working.** At Mama Put, if the board falls off the wall, the slips are on the floor and someone picks them up. In software, if the queue loses a job, nobody knows it was ever there. So we'll also keep a record in Postgres, and check it now and then.

## Terms used in background jobs
<!-- bite: 7c302ec3-1991-4905-8cdf-8b9bb81eb628 -->

1. **Job**: This is one piece of work to do later, with a name and a little data, like `send-receipt` with `{ paymentId: "17" }`.
2. **Queue**: This is where jobs wait. Ours live in Redis.
3. **Producer**: This is the code that adds jobs. Our Express app is a producer.
4. **Worker**: This is the code that takes jobs from a queue and runs them. Ours runs as its own program, `worker.ts`, separate from the web server.
5. **Concurrency**: This is how many jobs one worker runs at the same time.
6. **Retry** and **backoff**: A retry runs a failed job again; backoff is waiting longer between each try.
7. **Stalled job**: This is a job a worker took but never finished, because the worker crashed or froze. The queue notices and gives it to someone else.
8. **Redis**: This is an in-memory database. BullMQ uses it to hold queues, because Redis can hand out jobs very fast and safely to many workers at once.

## Step 1: what goes in a job?
<!-- bite: e6b67e04-a577-4e35-8834-015d88de3867 -->

Ask one question about every piece of work in a request: **does the customer need the result in this answer?**

| Work | Needs it now? | Where it goes |
|---|---|---|
| Check the order, take the portions, write the row | Yes: the answer says "order placed" | In the request |
| Mark the payment paid (from the webhook) | Yes: it *is* the webhook's job | In the request |
| Send the receipt email | No | A job |
| Tell Okada Riders the order is ready | No | A job |
| Re-encode a photo and make a thumbnail | No: show the original until it's done | A job |
| Check payments stuck in `started` | Nobody asked; it's on a timer | A scheduled job |

Two more signs something should be a job:

1. **It talks to a service that can be slow or down.** Email providers, partners' servers. You don't want their bad day to become your customer's error.
2. **It's heavy.** Resizing an image uses the CPU for a second or more. Node runs your JavaScript on one thread (Your First Express App), so a second of image work in the web server is a second where *no* request gets answered.

And one sign it should **not**: if the work failing must make the request fail. "Take the portions" can't be a job, because if it fails, Ada must hear "sorry, finished", not "order placed".

## Step 2: Redis and BullMQ
<!-- bite: 1022f480-0ad6-42b6-8885-6c6a680c67d3 -->

Start Redis in Docker:

```bash
docker run -d --name mama-put-redis -p 6379:6379 redis:7 \
  redis-server --appendonly yes --maxmemory-policy noeviction
```

The two settings matter for a queue:

1. **`--appendonly yes`** writes every change to disk too. Without it, restarting Redis empties every queue.
2. **`--maxmemory-policy noeviction`** says "if memory is full, refuse new data; never delete old data to make room". The default for some Redis setups is to quietly delete keys when memory runs low, which is fine for a cache (Caching with Redis 1) and terrible for a queue: your jobs would just disappear. BullMQ warns you at start-up if this isn't set.

Then:

```bash
npm install bullmq ioredis sharp
```

`bullmq` is the queue library. `ioredis` is the Redis client it uses. `sharp` is for the photo work in step 5.

In `.env`:

```text
REDIS_URL=redis://localhost:6379
```

## Step 3: the queues, and one door into them
<!-- bite: f331548b-28ad-4599-95fa-e8b3b2ad395c -->

`src/jobs/queues.ts`:

```ts
import { Queue } from "bullmq";
import { Redis } from "ioredis";

export const QUEUES = ["emails", "webhooks", "photos", "maintenance"] as const;
export type QueueName = (typeof QUEUES)[number];

export function createRedis(url: string) {
  return new Redis(url, { maxRetriesPerRequest: null });
}

export function createQueues(connection: Redis) {
  const make = (name: QueueName) =>
    new Queue(name, {
      connection,
      defaultJobOptions: {
        attempts: 5,
        backoff: { type: "exponential", delay: 10_000 },  // 10 s, 20 s, 40 s, ...
        removeOnComplete: { age: 24 * 60 * 60, count: 1000 },
        removeOnFail: { age: 7 * 24 * 60 * 60 },
      },
    });

  return {
    emails: make("emails"),
    webhooks: make("webhooks"),
    photos: make("photos"),
    maintenance: make("maintenance"),
  };
}

export type Queues = ReturnType<typeof createQueues>;
```

Why four queues, not one? So each kind of work has its own workers and its own speed. A thousand photos waiting to be resized shouldn't hold up Ada's receipt.

The default job options, in words:

1. **`attempts: 5`**: try up to five times.
2. **`backoff: exponential, 10 s`**: wait 10 seconds before the second try, 20 before the third, then 40, 80.
3. **`removeOnComplete`**: keep finished jobs for a day (at most 1,000), so you can look at recent ones, then clean them up. Without this, Redis fills up with every job ever done.
4. **`removeOnFail`**: keep failed jobs for a week, so a person can see what failed and why.

(`maxRetriesPerRequest: null` is something BullMQ requires of its Redis connection. It means "if Redis is briefly unreachable, keep waiting instead of throwing", which is what a worker that waits for jobs needs.)

Now, the rest of the app should not know BullMQ exists. The orders service doesn't know about SQL, and it won't know about queues. It gets a small type with one method per job.

`src/jobs/jobs.ts`:

```ts
import type { Queues } from "./queues.ts";

export type Jobs = {
  sendReceipt(paymentId: string): Promise<void>;
  deliverWebhook(deliveryId: string): Promise<void>;
  processPhoto(dishId: string, fileName: string): Promise<void>;
};

export function createBullJobs(queues: Queues): Jobs {
  return {
    async sendReceipt(paymentId) {
      await queues.emails.add("send-receipt", { paymentId }, { jobId: `receipt-${paymentId}` });
    },
    async deliverWebhook(deliveryId) {
      await queues.webhooks.add(
        "deliver-webhook",
        { deliveryId },
        { jobId: `webhook-${deliveryId}`, attempts: 15, backoff: { type: "webhook" } },
      );
    },
    async processPhoto(dishId, fileName) {
      await queues.photos.add("process-photo", { dishId, fileName }, { jobId: `photo-${fileName}` });
    },
  };
}
```

Two habits here that matter more than they look.

**Every job has a `jobId` we choose.** BullMQ won't add a job whose id already exists. So if the payment webhook arrives twice and both try to queue Ada's receipt, the second `add` does nothing. Same idea as the idempotency keys in Idempotency 1: a name for the work makes "add it again" harmless. (BullMQ doesn't allow `:` in a custom id, which is why these use `-`.)

**The job data is tiny: ids, not objects.** `send-receipt` carries `{ paymentId: "17" }`, not Ada's email address and her order. Three reasons:

1. **Freshness.** The job might run a minute later, or (after retries) an hour later. Ada might have changed her email by then. The worker reads the current data from Postgres when it runs.
2. **Privacy.** Job data sits in Redis, shows up in queue dashboards, and often ends up in logs when a job fails. An id there tells nobody anything. An email address and a phone number tell them a lot.
3. **Size.** Redis keeps everything in memory. A million small ids is fine; a million copies of order details isn't.

## Seeing the two programs
<!-- bite: 0d788483-94b1-426f-a676-7f85df69f22a -->

How the web server, Redis and the worker fit together, with the retry gaps from `attempts: 5` and a 10-second exponential backoff.

![Two programs and a queue: server.ts, the producer, answers fast and adds small jobs carrying only ids, like sendReceipt with a paymentId, to Redis queues for emails, webhooks, photos and maintenance; worker.ts, a second program, takes them off with some concurrency, reads and writes Postgres, and retries a failed job after 10, 20, 40 and 80 seconds](../../../images/ex-queue.svg)

## Step 4: the worker program
<!-- bite: ed2cb5d3-5e92-4057-8efe-37af9e9ec625 -->

The worker is a **second program**, with its own composition root, like `server.ts`. Same code folder, same repositories and services, but it doesn't listen on a port. It just takes jobs and runs them.

Why separate? Because the two jobs pull in different directions. The web server must answer every request quickly; a worker resizing photos hogs the CPU. Separate, you can run three web servers and one worker, or one web server and five workers at lunchtime, and a crashing photo job can never take the website down with it.

First, the work itself, as **plain functions** that take their dependencies and the job's data. No BullMQ in them, which makes them easy to test.

`src/jobs/processors/send-receipt.ts`:

```ts
import type { PaymentsRepository } from "../../payments/payments.pg-repository.ts";
import type { Mailer } from "../../shared/mailer.ts";

export async function sendReceipt(
  deps: { payments: PaymentsRepository; mailer: Mailer },
  data: { paymentId: string },
) {
  const receipt = await deps.payments.receiptDetails(data.paymentId);
  if (!receipt || receipt.receiptSentAt) return "skipped";    // gone, or already sent

  await deps.mailer.send({
    to: receipt.email,
    subject: `Mama Put receipt for order ${receipt.orderId}`,
    text: `Thank you, ${receipt.name}! We received ₦${(receipt.amountKobo / 100).toLocaleString("en-NG")} for order ${receipt.orderId}.`,
  });
  await deps.payments.markReceiptSent(data.paymentId);
  return "sent";
}
```

(`receiptDetails` joins payments, orders and users to get what the email needs. `markReceiptSent` sets a new column, `payments.receipt_sent_at`, from `migrations/015_job_bookkeeping.sql`, which also adds `dishes.thumbnail`. The `Mailer` is a type with one method, `send`; in development it just prints the email to the terminal, and in production it calls whichever email service Mama picks.)

Now the question you must ask of **every** job: *what if it runs twice?*

BullMQ promises each job runs at least once, not exactly once. Picture the worker sending the email, and then crashing before it tells Redis "done". The job looks stalled, and another worker runs it again. Ada gets two receipts.

Can we stop that completely? Not here: we can't send an email and write to Postgres as one atomic step. So we choose which way to be wrong:

1. **Mark sent, then send**: a crash in between means Ada gets **no** receipt.
2. **Send, then mark sent**: a crash in between means Ada gets **two**.

For a receipt, two is far better than none, so we send first. The `receiptSentAt` check at the top still stops every *normal* repeat (the jobId already stops most of them). For money, we made the opposite kind of choice in Payments and Webhooks 2, where the database's conditional `UPDATE` makes "twice" impossible. Every job deserves this question, and the answer depends on what "twice" costs.

`src/jobs/processors/deliver-webhook.ts` is Payments and Webhooks 3's `send`, now run by BullMQ:

```ts
export async function deliverWebhook(
  deps: { deliveries: Deliveries; secret: string },
  data: { deliveryId: string },
) {
  const delivery = await deps.deliveries.findById(data.deliveryId);
  if (!delivery || delivery.deliveredAt) return "skipped";

  try {
    await signAndSend(delivery, deps.secret);   // Payments and Webhooks 3's send(), moved into its own function
  } catch (err) {
    await deps.deliveries.recordFailure(delivery.id, err instanceof Error ? err.message : String(err));
    throw err;                                  // tell BullMQ it failed, so it retries
  }
  await deps.deliveries.markDelivered(delivery.id);
  return "sent";
}
```

The `throw err` after recording is the important line. A processor tells BullMQ "this failed, try again later" by throwing. Catch an error and *not* rethrow it, and BullMQ thinks the job succeeded.

Now the worker program, `src/worker.ts`:

```ts
import pg from "pg";
import { Worker, type Job } from "bullmq";
import { createRedis } from "./jobs/queues.ts";
import { backoffSeconds } from "./webhooks/backoff.ts";
import { sendReceipt } from "./jobs/processors/send-receipt.ts";
import { deliverWebhook } from "./jobs/processors/deliver-webhook.ts";
import { processPhoto } from "./jobs/processors/process-photo.ts";
import { runMaintenance } from "./jobs/processors/maintenance.ts";
// ...the repositories, mailer and provider, built exactly as in server.ts

const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });
const connection = createRedis(process.env.REDIS_URL!);
// const payments = ..., deliveries = ..., mailer = ..., and so on

const workers = [
  new Worker("emails", (job) => sendReceipt({ payments, mailer }, job.data), {
    connection,
    concurrency: 5,
  }),
  new Worker("webhooks", (job) => deliverWebhook({ deliveries, secret }, job.data), {
    connection,
    concurrency: 10,
    settings: {
      backoffStrategy: (attemptsMade: number) => backoffSeconds(attemptsMade) * 1000,
    },
  }),
  new Worker("photos", (job) => processPhoto({ menuRepository, photosFolder }, job.data), {
    connection,
    concurrency: 1,
  }),
  new Worker("maintenance", (job) => runMaintenance(maintenanceDeps, job), {
    connection,
    concurrency: 1,
  }),
];

for (const worker of workers) {
  worker.on("failed", (job: Job | undefined, err: Error) => {
    const willRetry = job != null && job.attemptsMade < (job.opts.attempts ?? 1);
    console.error(JSON.stringify({
      msg: willRetry ? "job failed, will retry" : "job failed for good",
      queue: worker.name, job: job?.name, id: job?.id, attempt: job?.attemptsMade, error: err.message,
    }));
  });
}

console.log("worker started");
```

Run it in a second terminal, next to the server:

```json
"scripts": {
  "dev": "node --env-file=.env --watch src/server.ts",
  "worker": "node --env-file=.env --watch src/worker.ts"
}
```

```bash
npm run worker
```

Things to notice:

1. **Concurrency is chosen per queue.** Emails and webhooks mostly *wait* on the network, so one worker can usefully have 5 or 10 going at once. Photos are CPU work, and one at a time is right on a small server. Two photo jobs at once just take twice as long each.
2. **The webhook backoff is Payments and Webhooks 3's**, moved to `src/webhooks/backoff.ts`: 30 seconds, then doubling up to 6 hours, with jitter. Jobs say `backoff: { type: "webhook" }`, and the worker's `backoffStrategy` says how long that means. With `attempts: 15`, that's still about a day and a half before giving up.
3. **`failed` fires on every failed attempt**, not just the last. Comparing `attemptsMade` with `attempts` tells you which it was. "Failed for good" is the one a person needs to see (Observability 3 sends it to an alert).

And in `server.ts`, the producer side is two lines:

```ts
const redis = createRedis(process.env.REDIS_URL!);
const jobs = createBullJobs(createQueues(redis));
```

`jobs` goes into `deps`, like everything else.

## The TypeScript in this lesson
<!-- bite: 89392a1c-8457-49b4-9abc-b97489872e1d -->

1. **`import { Redis } from "ioredis"`**: ioredis gives its client class as a named export. `new Redis(url, {...})` connects.
2. **`(typeof QUEUES)[number]`**: `QUEUES` is an `as const` array, so its type is the exact list `readonly ["emails", "webhooks", ...]`. Indexing that type with `number` means "the type of any item", which is `"emails" | "webhooks" | "photos" | "maintenance"`. The list of names and the type can never drift apart.
3. **`const make = (name: QueueName) => new Queue(...)`**: A small arrow function inside `createQueues`, so the shared options are written once.
4. **`new Worker("emails", (job) => sendReceipt(...), {...})`**: The second argument is the processor: a function BullMQ calls with each job. Whatever it returns (or the promise resolves to) is saved as the job's result; if it throws, the job failed.

## The TypeScript in this lesson, continued
<!-- bite: ffa667bd-22cc-4d18-b1e8-f4f1c5b55cb0 -->

The rest of the TypeScript this lesson used.

5. **`import { Worker, type Job } from "bullmq"`**: `type` inside the braces imports `Job` only as a type, which `verbatimModuleSyntax` requires for things used only as types. `Worker` is a real class we use at runtime, so it's a normal import.
6. **`job: Job | undefined`**: BullMQ may call `failed` without a job in rare cases (when the job couldn't even be loaded), so the type allows `undefined`, and the code uses `job?.name`.
7. **`job.opts.attempts ?? 1`**: The job's options may not set `attempts`. `??` uses 1 if it's missing.
8. **`(err as Error).message`**: `as` tells TypeScript "treat this as an `Error`". It checks nothing at runtime; it's us promising. It's acceptable here because sharp only throws `Error`s; in general prefer `err instanceof Error ? ... : ...`, as in `deliverWebhook`.

## Your project so far
<!-- bite: 69b3058b-1a6e-448f-b247-76910bab8811 -->

```text
mama-put-api/
├── .env · .env.example           ← NEW: REDIS_URL
├── package.json                  ← bullmq, ioredis, sharp; NEW "worker" script
└── src/
    ├── server.ts                 ← the producer: builds Redis, queues and Jobs
    ├── worker.ts                 ← NEW: the second program: Workers and polite shutdown
    └── jobs/
        ├── queues.ts             ← NEW: queue names, createRedis, createQueues with default retries
        ├── jobs.ts               ← NEW: the Jobs type and its BullMQ version, with our own jobIds
        └── processors/           ← NEW: send-receipt, deliver-webhook, process-photo
```

Only the new and changed files are shown. Part 2 makes the rest of the app use the jobs.

## Common mistakes
<!-- bite: b2b90e26-f4c5-4e9c-8646-51b55a2d26b4 -->

1. **Putting must-succeed work in a job.** If the customer must hear about a failure, it belongs in the request.
2. **Heavy work in the web server.** One photo resize blocks every request for a second. Do it in the worker.
3. **Whole objects in job data.** They go stale, take up memory, and leak personal details into Redis, dashboards and logs. Send ids.
4. **Catching an error in a processor and not rethrowing it.** BullMQ thinks the job succeeded and never retries.
5. **Retrying hopeless jobs.** A corrupt file fails five times and buries the real failures. Throw `UnrecoverableError`.
6. **Redis that can throw jobs away.** Without `noeviction` and `appendonly`, memory pressure or a restart silently loses queued work.

## Check your understanding
<!-- bite: 73d34cf1-fda7-4a86-a09c-fa5ec306aa70 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d370fab2" -->
   Which of these should be background jobs? Choose all that apply.

   - [x] Sending Bayo a "your order is ready" text message
   - [x] Making a PDF of last month's sales for Mama
   - [ ] Checking Ada's password at login
   - [ ] Taking the portions for an order

   <details><summary>Answer</summary>

   Sending a text talks to a slow outside service and Bayo doesn't need it inside any response; a sales PDF is heavy and nobody's waiting on it. Checking a password and taking portions must give their answer in the response.

   </details>

2. <!-- q: exact id="6bc9573d" answer="40" -->
   A queue sets `attempts: 5` and `backoff: { type: "exponential", delay: 10_000 }`. How many seconds does BullMQ wait before the 4th try?

   <details><summary>Answer</summary>

   10, then 20, then 40: the wait before try 4 is 40 seconds.

   </details>

3. <!-- q: open id="b769b6e6" -->
   Why does the worker run as its own program (`worker.ts`) instead of inside the Express server?

   <details><summary>Answer</summary>

   Heavy jobs like resizing a photo would block every request the server handles for a second or two. As its own program, the worker can be restarted, scaled and given more CPU without touching the web server.

   </details>

4. <!-- q: mcq id="bd5cd0d2" -->
   A processor catches an error, logs it, and returns normally. What does BullMQ do?

   - [x] Marks the job completed and never retries it
   - [ ] Retries it anyway
   - [ ] Moves it to failed
   - [ ] Stops the worker

   <details><summary>Answer</summary>

   BullMQ only knows a job failed if the processor throws. Swallowing the error marks it done and it's never retried.

   </details>

5. <!-- q: mcq id="6aa481e2" -->
   A photo job hits a corrupt file that will fail every time. What should the processor throw?

   - [x] UnrecoverableError, so BullMQ doesn't retry it
   - [ ] A normal Error, so it retries five times
   - [ ] Nothing; return null
   - [ ] An AppError with kind invalid

   <details><summary>Answer</summary>

   `UnrecoverableError` tells BullMQ not to retry, so a hopeless job doesn't fail five times and bury the real failures.

   </details>

## Practice
<!-- bite: ca51a1cb-dec1-48b6-96ee-5bd0f795ed1d -->

1. Start Redis with the settings from step 2 and check them with `redis-cli CONFIG GET maxmemory-policy` (it should say `noeviction`).
2. Run `npm run worker` in a second terminal and add a test job from a scratch file with `jobs.processPhoto(...)` on a real uploaded photo.

**Done when** the worker logs the job, `-large.webp` and `-thumb.webp` appear in `uploads/photos/`, and a job for a text file renamed `.jpg` fails once, without retries.

## Before moving on
<!-- bite: 63e20b84-07a4-43ef-b82b-f705ed1a7eaa -->

Redis holds the queues, one door adds jobs, and a second program runs them with retries, backoff and hopeless jobs marked as such.

But the rest of the app doesn't use the jobs yet, nothing runs on a timetable, and if the app crashes between writing Postgres and adding a job, that job is lost.

**Next:** [[backend/frameworks/express/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]]. Receipts and photos as jobs, delayed and scheduled jobs, a sweeper for lost work, polite shutdown, and tests.

## Related
<!-- bite: 147b16e7-9fb5-45e9-8727-9cae7c3b0cff -->

- [[backend/10-messaging-and-async/index|Messaging and Async]]: queues and workers in any framework
- [[backend/frameworks/express/05-what-real-products-need/038-payments-and-webhooks-3|Previous: Payments and Webhooks 3]]

## About this lesson
<!-- bite: 23e23c5a-e3c1-49bd-89d0-5d96ede3a049 -->

**Level:** Advanced. Lesson 39, part 1 of 2 on background jobs, in [[backend/frameworks/express/index|Express]]. Covers what belongs in a job, Redis configured not to lose work, BullMQ queues with default retries, exponential backoff and clean-up, ids in job data, and a worker as a second program with `UnrecoverableError`. Split from the single "Background Jobs and Queues" lesson on 2026-12-09.

