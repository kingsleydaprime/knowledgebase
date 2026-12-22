---
id: c20ef00c-93e3-4b5f-a92f-0ea9619e44a4
---

# Background Jobs and Queues 2: Using Jobs Safely

**Using a job safely means assuming every job may run twice, may never be added, or may be cut off halfway, and choosing what happens in each case on purpose, instead of finding out in production.**

## Before you start
<!-- bite: 73370f25-e65a-4aac-b3e3-488f4ff4e8ff -->

You should have Redis, the queues and `worker.ts` from [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]].

After this lesson you will be able to:

1. Make jobs safe to run more than once, with job ids that stop duplicates.
2. Run jobs later (delayed) and on a schedule (every hour).
3. Catch jobs that got lost between Postgres and Redis, with a sweeper.
4. Shut workers down without dropping half-done work, and test jobs without Redis.

## What using a job safely means
<!-- bite: 9a1e62dd-3c86-4d8a-8c80-747488cebb3b -->

The worker runs jobs off Redis. So how does the app hand it work, how do jobs run later or every hour, and what happens to work that never reached Redis at all?

This is part 2 of 2. We queue receipts and photos, schedule work, add a sweeper, stop workers politely, watch the queues and test the processors.

## Where we stopped
<!-- bite: 24ac6ce7-06dc-4418-b7fa-eedbc44c8496 -->

Part 1 built the queues and the worker. The payments service still doesn't queue receipts, uploads don't queue photo jobs, and the hourly payment check from Payments and Webhooks 2 has nowhere to run.

## Terms used in this lesson
<!-- bite: cc67ad1b-950b-4b51-8b8b-b032d9bd25cb -->

1. **Delayed job**: This is a job that shouldn't start until a certain time, like "in 10 minutes".
2. **Scheduled (repeating) job**: This is a job added again and again on a timetable, like "at five past every hour".

## Step 1: using the jobs
<!-- bite: f7d97fd1-c341-4742-98b9-0f76341f7f82 -->

**Receipts.** In the payments service's `settle`, from Payments and Webhooks 2:

```ts
const result = await payments.markSucceeded(reference);
if (result === "paid") await jobs.sendReceipt(payment.id);
```

Only on `"paid"`: the one call that actually changed the payment. Repeats of the webhook return `"already-settled"` and queue nothing.

**Webhooks.** In the orders service, `deliveries.enqueue` now returns the new row's id, and the job is added right after:

```ts
const deliveryId = await deliveries.enqueue(deliveryWebhookUrl, "order.ready", { orderId: order.id, ... });
await jobs.deliverWebhook(deliveryId);
```

Delete Payments and Webhooks 3's `sender.ts`, `claimDue` and the `setInterval`. BullMQ now does the timing, the retries, and makes sure two workers never take the same job. `webhook_deliveries` stays as our **record** of every webhook: what was sent, when it was delivered, the last error. That's what the admin route from Payments and Webhooks 3's practice reads, and its "retry" button now just calls `jobs.deliverWebhook(id)` again.

**Photos.** In the photo upload route from Security 2, after `setPhoto`:

```ts
await jobs.processPhoto(id, fileName);
```

and the processor, `src/jobs/processors/process-photo.ts`:

```ts
import sharp from "sharp";
import { UnrecoverableError } from "bullmq";

export async function processPhoto(
  deps: { menuRepository: MenuRepository; photosFolder: URL },
  data: { dishId: string; fileName: string },
) {
  const original = new URL(data.fileName, deps.photosFolder);
  const base = data.fileName.replace(/\.[a-z]+$/, "");
  const large = `${base}-large.webp`;
  const thumb = `${base}-thumb.webp`;

  try {
    const image = sharp(original.pathname).rotate();   // turn it the right way up
    await image.clone().resize({ width: 1200, withoutEnlargement: true }).webp({ quality: 80 })
      .toFile(new URL(large, deps.photosFolder).pathname);
    await image.clone().resize({ width: 400, height: 400, fit: "cover" }).webp({ quality: 75 })
      .toFile(new URL(thumb, deps.photosFolder).pathname);
  } catch (err) {
    // A file sharp can't read will never become readable. Don't retry it 5 times.
    throw new UnrecoverableError(`can't process ${data.fileName}: ${(err as Error).message}`);
  }

  await deps.menuRepository.setProcessedPhoto(data.dishId, data.fileName, { large, thumb });
}
```

Three things are going on:

1. **Re-encoding.** sharp decodes the image into plain pixels and writes a brand-new WebP. Anything hidden in the original file (Security 2's worry) doesn't survive that. By default sharp also leaves out the metadata, including the GPS location phones put in photos. `.rotate()` with no arguments first turns the picture the right way up, using the phone's orientation note, before that note is thrown away.
2. **`UnrecoverableError`.** Some failures will never succeed, however often you try: a corrupt file, a missing dish. Throwing `UnrecoverableError` tells BullMQ "fail this now, no retries". Retrying hopeless jobs wastes time and hides the real failures among noise.
3. **`setProcessedPhoto(dishId, fileName, ...)` checks the file name.** Its SQL is `UPDATE dishes SET photo = $3, thumbnail = $4 WHERE id = $1 AND photo = $2`. If the cook uploaded a *newer* photo while this job was running, the old job's result doesn't overwrite it. Jobs run late, and late work must not undo newer work.

Until the job finishes, the menu shows the original photo; after, the presenter shows the `large` and `thumbnail` versions. Ada never waits for any of it.

## Step 2: later, and on a timetable
<!-- bite: cd4dfd86-e9aa-418d-9a92-b2d75b999b62 -->

**Delayed jobs.** Some work should happen *later*. Say Mama wants a "how was your food?" email an hour after an order is collected:

```ts
await queues.emails.add("ask-for-review", { orderId }, { jobId: `review-${orderId}`, delay: 60 * 60 * 1000 });
```

The job sits in the queue as *delayed* and becomes ready after an hour. Redis holds it, so a restart of our app doesn't lose it.

**Scheduled jobs.** Payments and Webhooks 2's safety net: once an hour, check every payment that's still `started` after 15 minutes. In `worker.ts`:

```ts
await queues.maintenance.upsertJobScheduler(
  "check-unsettled-payments",
  { pattern: "5 * * * *" },                   // at 5 minutes past every hour
  { name: "check-unsettled-payments" },
);
await queues.maintenance.upsertJobScheduler(
  "sweep-lost-jobs",
  { every: 10 * 60 * 1000 },                  // every 10 minutes
  { name: "sweep-lost-jobs" },
);
```

`upsertJobScheduler` means "create this schedule, or update it if it already exists". Run five workers and they all call it, and there's still exactly **one** schedule, and each hour's job runs once. That's the big difference from a `setInterval` in each worker, which would run five times an hour.

The `pattern` is a **cron** pattern: five fields for minute, hour, day of the month, month, and day of the week. `5 * * * *` means "minute 5, every hour, every day". `0 7 * * 1` would be "7:00 every Monday".

The maintenance processor looks at the job's name:

```ts
export async function runMaintenance(deps: MaintenanceDeps, job: Job) {
  switch (job.name) {
    case "check-unsettled-payments": {
      const stuck = await deps.payments.startedBetween("15 minutes", "24 hours");
      for (const payment of stuck) {
        await deps.paymentsService.settle(payment.reference, await deps.provider.verify(payment.reference));
      }
      return { checked: stuck.length };
    }
    case "sweep-lost-jobs":
      return sweepLostJobs(deps);
    default:
      throw new UnrecoverableError(`unknown maintenance job ${job.name}`);
  }
}
```

Every payment goes through the same `settle` as the webhook and the verify route. That's three doors into one room, and the room is safe to enter twice.

## Step 3: the gap between Postgres and Redis
<!-- bite: c3f721df-fbb9-4b89-92df-40928aa2a3cb -->

Look at the receipts code again:

```ts
const result = await payments.markSucceeded(reference);   // Postgres
if (result === "paid") await jobs.sendReceipt(payment.id); // Redis
```

Two different databases. If our app crashes between those two lines, or Redis is down for a moment, the payment is marked paid and the receipt job never exists. Nothing will ever send it. And there's no transaction that covers both Postgres and Redis.

The fix is to let **Postgres** be the truth and check it now and then. Everything a job is about is already written down in Postgres: a paid payment with no `receipt_sent_at`, a webhook delivery with no `delivered_at`. So every 10 minutes, the sweeper looks for those and queues them again:

```ts
async function sweepLostJobs(deps: MaintenanceDeps) {
  const receipts = await deps.payments.paidWithoutReceipt("10 minutes");
  for (const id of receipts) await deps.jobs.sendReceipt(id);

  const webhooks = await deps.deliveries.undeliveredOlderThan("10 minutes");
  for (const id of webhooks) await deps.jobs.deliverWebhook(id);

  return { receipts: receipts.length, webhooks: webhooks.length };
}
```

This is safe because of the jobIds from step 3. If the job does exist (it's just waiting for its next retry), adding it again with the same id does nothing. If it was really lost, now it exists. The "older than 10 minutes" stops the sweeper from racing with work that was queued a second ago and is about to run.

(`undeliveredOlderThan` leaves out the deliveries we gave up on. When the last attempt fails, the `failed` handler marks the row as given up, so the sweeper doesn't bring it back to life every 10 minutes.)

There's a neater way to close this gap, where the job is written into Postgres *in the same transaction* as the change, and a relay moves it to the queue. That's the **outbox** in [[backend/frameworks/express/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]. The sweeper is the simpler cousin, and for receipts it's enough.

## Seeing the sweeper
<!-- bite: aa7b9980-0eab-4734-a06c-a6a6c764e335 -->

The crash from this step, and how the sweeper fills the gap.

![Closing the gap between Postgres and Redis: payment 17 is committed as paid in Postgres, then the app crashes before jobs.sendReceipt; every 10 minutes sweep-lost-jobs finds paid payments with no receipt_sent_at and queues send-receipt with jobId receipt-17, so a repeat is ignored, and the worker sends then marks receipt_sent_at](../../../images/ex-sweeper.svg)

## Step 4: stopping workers politely
<!-- bite: d011bba6-577a-40c5-81af-edc71e121ac8 -->

When you deploy a new version, the old worker gets a signal to stop (`SIGTERM`). If it just dies, the photo it was halfway through becomes a stalled job. BullMQ will notice and run it again (after about 30 seconds), so it isn't lost. But it's wasted work, and a webhook halfway through might be sent twice.

Better to finish what's in hand, and take nothing new. At the end of `worker.ts`:

```ts
let stopping = false;
async function shutdown(signal: string) {
  if (stopping) return;
  stopping = true;
  console.log(`${signal}: finishing current jobs`);
  await Promise.all(workers.map((worker) => worker.close()));  // waits for running jobs
  await connection.quit();
  await pool.end();
  process.exit(0);
}
process.on("SIGTERM", () => shutdown("SIGTERM"));
process.on("SIGINT", () => shutdown("SIGINT"));   // Ctrl+C
```

`worker.close()` stops taking new jobs and waits for the running ones to finish. Then we close Redis and Postgres and exit. Press Ctrl+C on `npm run worker` while a photo is processing and watch it finish first.

This is the reason jobs must be fairly short. A job that takes 20 minutes can't finish politely in the few seconds a deploy gives it. Split long work into many small jobs. [[backend/frameworks/express/08-production/085-production-config-and-docker-1|Production Config and Docker 1]] does the same for the web server.

## Step 5: watching the queues
<!-- bite: 9d58c001-b6c6-4fbc-b69f-539b89784606 -->

You'll want to know: how many jobs are waiting? Which failed, and why? A queue that's quietly growing is a problem you want to see on Tuesday, not discover on Friday.

1. **Counts.** `await queues.emails.getJobCounts("waiting", "active", "delayed", "failed")` gives the numbers. Add them to an admin-only route, `GET /v2/admin/queues`. Observability 2 and 3 turns them into graphs and alerts.
2. **A dashboard.** **Bull Board** (`@bull-board/express`) is a ready-made web page that lists every queue and job, shows the errors, and has a "retry" button. It's very useful, and it shows job data and errors, so it must only ever be reachable by admins, never on the open internet. (That's one more reason job data holds ids, not personal details.)

## Step 6: testing jobs
<!-- bite: f0ab51cb-743e-49e5-859d-5d2504a862b1 -->

**Processors are plain functions**, so they're tested like services, with no Redis at all:

```ts
it("sends one receipt, then skips", async () => {
  const sent: string[] = [];
  const mailer = { send: async (mail: { to: string }) => { sent.push(mail.to); } };
  const payments = fakePaymentsWithOnePaid({ paymentId: "17", email: "ada@test.example" });

  assert.equal(await sendReceipt({ payments, mailer }, { paymentId: "17" }), "sent");
  assert.equal(await sendReceipt({ payments, mailer }, { paymentId: "17" }), "skipped");
  assert.deepEqual(sent, ["ada@test.example"]);
});
```

**HTTP tests use a fake `Jobs`** that just records what was asked:

```ts
export function createRecordingJobs() {
  const added: { name: string; args: string[] }[] = [];
  const record = (name: string) => async (...args: string[]) => { added.push({ name, args }); };
  return {
    added,
    sendReceipt: record("sendReceipt"),
    deliverWebhook: record("deliverWebhook"),
    processPhoto: record("processPhoto"),
  };
}
```

Then a test can check "a signed `charge.success` webhook queues exactly one receipt, and sending it three times still queues one".

**An integration test with real Redis** checks the wiring once: start a `Worker` on a test queue, add a job that fails twice and then succeeds, and check it ran three times. Point it at a separate Redis database (`redis://localhost:6379/1`) and empty it with `flushdb` before each test, the same care as Testing 2's `_test` Postgres database.

## The TypeScript in this lesson
<!-- bite: 73d7752a-87f0-4fff-8311-701490fae609 -->

1. **`image.clone()`**: Not TypeScript, but worth knowing: a sharp image is a recipe of steps. `clone()` lets two different recipes (large and thumbnail) start from the same decoded picture.
2. **`switch (job.name) { case "...": {...} }`**: Picks a branch by the value. The `{ }` after a `case` gives it its own block, so `const stuck` in one case can't clash with a `const` in another. `default` catches every other value.
3. **`const record = (name: string) => async (...args: string[]) => {...}`**: A function that *returns* a function. `record("sendReceipt")` makes a recording function for that name. `...args` collects however many arguments it's called with into an array.
4. **`process.on("SIGTERM", () => shutdown("SIGTERM"))`**: Runs our function when the operating system asks the program to stop. Without a handler, Node just exits.

## Your project so far
<!-- bite: b9b0645e-e4d9-4963-af16-3ea285a53188 -->

```text
mama-put-api/
├── .env · .env.example           ← NEW: REDIS_URL
├── .env.test · .gitignore · tsconfig.json
├── package.json                  ← bullmq, ioredis, sharp; NEW "worker" script
├── migrations/
│   ├── 001 … 014
│   └── 015_job_bookkeeping.sql   ← NEW: payments.receipt_sent_at, dishes.thumbnail
├── uploads/photos/               ← originals, plus -large.webp and -thumb.webp made by the worker
├── openapi/ · test/integration/  ← + a real-Redis test of retries
└── src/
    ├── server.ts                 ← the producer: builds Redis, queues and Jobs; no sender loop any more
    ├── worker.ts                 ← NEW: the second program: four Workers, schedules, polite shutdown
    ├── jobs/
    │   ├── queues.ts             ← NEW: queue names, createRedis, createQueues with default retries
    │   ├── jobs.ts               ← NEW: the Jobs type and its BullMQ version, with our own jobIds
    │   ├── recording-jobs.ts     ← NEW: the fake Jobs for tests
    │   └── processors/
    │       ├── send-receipt.ts   ← NEW: send, then mark sent (two is better than none)
    │       ├── deliver-webhook.ts ← NEW: Payments and Webhooks 3's send, records failures and rethrows
    │       ├── process-photo.ts  ← NEW: sharp re-encode, large + thumbnail, UnrecoverableError
    │       ├── maintenance.ts    ← NEW: check-unsettled-payments, sweep-lost-jobs
    │       └── *.test.ts         ← NEW: processors tested as plain functions
    ├── webhooks/
    │   ├── deliveries.ts         ← enqueue returns the id; findById, recordFailure, undeliveredOlderThan
    │   └── backoff.ts            ← backoffSeconds, moved out of the old sender.ts (deleted)
    ├── payments/                 ← settle queues a receipt on "paid"; new repository queries for the jobs
    ├── menu/                     ← photo upload queues processPhoto; setProcessedPhoto checks the file name
    ├── shared/
    │   └── mailer.ts             ← NEW: the Mailer type; a console version for development
    └── orders/ · auth/ · admin/ · docs/ · db/ · types/ · test-support/
```

## Common mistakes
<!-- bite: 4827f915-1855-4b48-96b7-cac8302f4162 -->

1. **No jobId.** Then every repeat of a webhook queues another receipt.
2. **Forgetting that jobs run at least once.** Ask "what if this runs twice?" of every job, and pick which way to be wrong.
3. **A `setInterval` for scheduled work.** It runs once per copy of the app. Use a job scheduler, which runs once however many workers you have.
4. **Trusting Redis to remember everything.** Keep the truth in Postgres and sweep for work that got lost.

## Check your understanding
<!-- bite: 6c9a8024-05eb-4a2e-b020-a0e445314ec8 -->

Try each one before you open the answer.

1. <!-- q: open id="daad8532" -->
   Why does the receipt job carry `{ paymentId }` instead of `{ email, name, amount }`?

   <details><summary>Answer</summary>

   The details could go stale by the time the job runs, they take up memory, and they leak personal data into Redis, dashboards and logs. With the id, the job reads the current details from Postgres when it runs.

   </details>

2. <!-- q: exact id="38202e47" answer="1" accept="one" -->
   Paystack's `charge.success` webhook for payment 17 arrives three times. How many receipt jobs exist afterwards?

   <details><summary>Answer</summary>

   One. Only the first `markSucceeded` returns `"paid"`, so only one call queues a receipt; and even two calls would both use jobId `receipt-17`, which BullMQ won't add twice.

   </details>

3. <!-- q: open id="3b77aee9" -->
   Why does `send-receipt` send the email *before* marking it sent?

   <details><summary>Answer</summary>

   We have to pick a way to be wrong if the worker crashes in the middle. Send-then-mark risks a duplicate receipt; mark-then-send risks none at all. A duplicate is a small annoyance; a missing receipt is a customer wondering if they paid.

   </details>

4. <!-- q: mcq id="7040e933" -->
   You run three copies of `worker.ts`. How many times an hour does `check-unsettled-payments` run?

   - [x] Once
   - [ ] Three times
   - [ ] Never; schedulers need a separate program
   - [ ] Once per worker per minute

   <details><summary>Answer</summary>

   `upsertJobScheduler` keeps one schedule in Redis however many workers call it, and each scheduled job is taken by exactly one worker.

   </details>

5. <!-- q: open id="6d9c6ef7" -->
   The app marks a payment paid, then crashes before `jobs.sendReceipt`. What happens to Ada's receipt?

   <details><summary>Answer</summary>

   Within about 10 minutes the sweeper finds a paid payment with no `receipt_sent_at` and queues the receipt. Postgres remembered the work even though Redis never heard of it.

   </details>

## Practice
<!-- bite: dad5e69a-410d-4ff2-88c5-cb195f815ea6 -->

1. Write `migrations/015_job_bookkeeping.sql` and the repository queries the jobs use: `receiptDetails`, `markReceiptSent`, `paidWithoutReceipt`, `startedBetween`, and `undeliveredOlderThan`.
2. In the `failed` handler, when a webhook job fails for good, mark its delivery row as given up (set `next_attempt_at` to `'infinity'` like Payments and Webhooks 3), so the sweeper skips it.
3. Add `thumbnailUrl` to the v2 dish presenter (and to `DishV2Schema`, so the contract test from Testing 2 still passes). It's `null` until the worker has made the thumbnail. `photoUrl` needs no change: it shows the original until the job swaps in the large WebP.
4. Add `GET /v2/admin/queues` (admin only) that returns the waiting, active, delayed and failed counts for each queue.
5. Add the "how was your food?" email as a delayed job, queued when an order becomes `collected`. Check what happens if the order is collected twice.
6. Write the processor tests from step 10, and one integration test with real Redis showing a job that fails twice, then succeeds.

**Done when** paying for an order sends exactly one receipt (printed by the console mailer) even when the webhook arrives three times; uploading a photo returns at once and a `-thumb.webp` appears a moment later; stopping `npm run worker` for a few minutes and starting it again delivers everything that was waiting; deleting a receipt job from Redis by hand gets it sent anyway by the next sweep; and Ctrl+C during a photo job lets it finish first.

## Before moving on
<!-- bite: ca947493-6f57-4a8c-bc71-03712313ee6d -->

Mama Put API now has two programs: the web server, which answers quickly, and the worker, which does the slow and unreliable things in the background, with retries, schedules, and a sweeper that catches anything that slipped through.

But one kind of job is still fragile: the ones that run on a clock. Mama now wants a summary email at 6 every morning, one per day. In a container on UTC it arrives at 7, a stalled run can send it twice, and if every worker is down for two days, two summaries are simply never sent.

**Next:** [[backend/frameworks/express/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3: A Scheduler You Can Trust]]. Lagos time, one run per slot claimed in Postgres, and catching up on missed runs.

## Related
<!-- bite: 8e621751-bae3-4d78-abac-3da4a9bd0387 -->

- [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-1|Previous: Background Jobs and Queues 1]]
- [[backend/frameworks/express/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]] — the hand-made queue this lesson replaced
- [[backend/frameworks/express/04-who-can-do-what/032-idempotency-1|Idempotency]] — the same "a name for the work makes repeats harmless" idea
- [[backend/frameworks/express/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice]] — the outbox, which closes the Postgres-to-queue gap properly

## About this lesson
<!-- bite: 6002e881-c6c8-4d96-b323-57b1eba697bb -->

**Level:** Advanced. Lesson 40, part 2 of 2 on background jobs, in [[backend/frameworks/express/index|Express]]. Covers queueing work from services with job ids, delayed and scheduled jobs that run once however many workers, a sweeper for work lost between Postgres and Redis, graceful shutdown on `SIGTERM`, watching queues, and testing processors without Redis. Split from the single "Background Jobs and Queues" lesson on 2026-12-09.
