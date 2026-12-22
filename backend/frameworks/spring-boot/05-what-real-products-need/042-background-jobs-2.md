---
id: f5cca3d9-5f49-46dc-81b3-8959c3106fa5
---

# Background Jobs and Queues 2: Using Jobs Safely

**Using a job safely means every producer enqueues at its honest moment under a dedupe key, every delayed or lost piece of work is still findable in Postgres, and every worker can be stopped without losing the job in its hands.**

## Before you start
<!-- bite: 0dfc86f0-20de-402f-a0f2-47f78410b53c -->

You should have the Postgres queue, the `Jobs` door, the processors and the worker profile from [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs and Queues 1: Queues and a Worker]].

After this lesson you will be able to:

1. Delay jobs with `available_at` and schedule maintenance kinds with a planner tick whose dedupe keys name the slot.
2. Close the crash gap between two writes with a sweeper that re-derives lost work from Postgres truth — and reclaim stuck `running` rows by lease expiry.
3. Stop workers politely on context close, watch queue counts behind a permission gate, and test processors as plain methods against fakes and a fake clock.

## What using a job safely means
<!-- bite: c26c1d22-8f7a-47ed-ae05-fa66a0cebaf6 -->

The queue and worker run. So how do jobs get scheduled for later, what happens to work lost between two writes, how do workers stop politely, and how do we know the queues are healthy? The queue mechanics from part 1 are the easy half; this lesson is the discipline around them.

This is part 2 of 3. Part 3 makes the daily timetable trustworthy.

## Where we stopped
<!-- bite: 13e63018-7ddc-4ddb-887f-10f7756c7a20 -->

Part 1 left three producers half-wired: the receipt rides in its transaction, but the delivery wakeup and the photo job enqueue after their main writes, and nothing runs later or on a timetable. Crash between those two writes and the work is gone — the one gap the Postgres queue didn't close by itself.

## Terms used in this lesson
<!-- bite: a45b1a17-e7eb-4925-8081-d2d5695db83b -->

1. **Delayed job**: This is a job whose `available_at` is in the future. It sits in the table, invisible to claims, until its time arrives.
2. **Planner tick**: This is a small periodic check that enqueues scheduled kinds for the current slot. Naming the slot in the dedupe key is what stops five workers enqueueing five copies.
3. **Sweeper**: This is a scheduled job that compares Postgres truth against the queue and re-enqueues anything missing, under the same dedupe keys, so repeats are no-ops.

## Step 1: using the jobs (the producers, finished)
<!-- bite: 600a3aa8-89c8-46d8-90ad-810b4efc441e -->

Three producers now call the one door from part 1, `Jobs`, and each at its honest moment:

```java
// payments settle (inside markSucceeded's transaction, from Background Jobs 1):
jobsStore.enqueue("send_receipt", "{\"payment_id\":" + payment.id() + "}",
        "receipt-" + payment.id(), 0);

// orders ready (updateStatus, after the status change):
UUID deliveryId = deliveries.enqueue("okada-riders", deliveryUrl, "order.ready", Map.of(...));
jobs.deliverWebhook(deliveryId);                       // wakeup, dedupe webhook-<id>

// photo upload (Security 2's route, after the save):
jobs.processPhoto(dishId, fileName);                   // dedupe photo-<file_name>
```

The receipt enqueue is the special one: it happens **inside the settle transaction**, so the job and the paid order commit or roll back together. The other two are ordinary enqueues after their own writes — and the sweeper in Step 3 exists precisely because "after" can crash.

## Step 2: later, and on a timetable
<!-- bite: 199721cb-f2d1-4254-ab34-6bad5d55ea70 -->

**Delayed jobs.** Some work should happen later. Say Mama wants a "how was your food?" email an hour after an order is collected. When the kitchen marks an order `collected`, the service enqueues with a delay — the `Jobs` door gains one method, and `OrdersService`'s ready branch gains its sibling:

```java
    // in Jobs.java / PgJobs.java (this lesson's addition to the door):
    void sendReviewRequest(long orderId);
```

```java
    @Override
    public void sendReviewRequest(long orderId) {
        store.enqueue("send_review_request", payload(Map.of("order_id", orderId)),
                "review-" + orderId, 3600);
    }
```

```java
        if ("collected".equals(status)) {
            jobs.sendReviewRequest(updated.id());
        }
```

The job sits in `jobs` with `available_at` an hour out, `status='queued'`, invisible to `claimDue` until the clock passes. A restart loses nothing — it's a row. (The review-request processor itself is a `sendReceipt`-shaped method: read the order and its customer, mail them. It earns no new machinery, and its two lookups are why `Processors` gains the orders and users repositories in this lesson.)

**Scheduled jobs.** Payments and Webhooks 2's safety net: once an hour, check every payment still `started` after 15 minutes; every ten minutes, sweep for lost enqueues. In our Postgres shape there is no broker scheduler to upsert into; instead the worker runs a **planner tick** — a small `@Scheduled` method beside the claim poll that, every 60 seconds, asks "which scheduled slots became due?" and enqueues one job per slot, deduped by slot name. `jobs/Planner.java`, this lesson's version (part 3 makes the daily half of it trustworthy):

```java
package com.mamaput.mamaput.jobs;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import org.springframework.context.annotation.Profile;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component
@Profile("worker")
public class Planner {

    private static final DateTimeFormatter HOUR_SLOT =
            DateTimeFormatter.ofPattern("yyyy-MM-dd'T'HH").withZone(ZoneOffset.UTC);
    private static final DateTimeFormatter TEN_MINUTE_SLOT =
            DateTimeFormatter.ofPattern("yyyy-MM-dd'T'HH:mm").withZone(ZoneOffset.UTC);

    private final JobsStore store;
    private final Clock clock;

    public Planner(JobsStore store, Clock clock) {
        this.store = store;
        this.clock = clock;
    }

    @Scheduled(fixedDelay = 60000)
    public void tick() {
        plan(clock.instant());
    }

    public void plan(Instant now) {
        store.enqueue("check_unsettled", "{}",
                "check-unsettled-" + HOUR_SLOT.format(now), 0);
        Instant bucket = now.minusSeconds(now.getEpochSecond() % 600);
        store.enqueue("sweep_lost", "{}",
                "sweep-lost-" + TEN_MINUTE_SLOT.format(bucket), 0);
    }
}
```

(Five workers ticking at once enqueue the same slot key five times; the partial unique index admits one. That is the whole trick — naming the slot *is* the schedule's memory. And notice what a missed hour means in this version: while every worker is down, no tick runs, so those slots are simply never enqueued. Part 3 fixes exactly that hole with run claims and catch-up policies; here, the dedupe key alone prevents duplicates among living workers.)

The worker's kind table gains the two maintenance kinds, one edited line in `WorkerLoop.CONCURRENCY` (the `Map.of` grows from three entries to five: `check_unsettled` capped at 1, `sweep_lost` at 1 — maintenance is serial by nature, and a second sweeper instance would only contend for the same rows):

```java
    static final Map<String, Integer> CONCURRENCY = Map.of(
            "send_receipt", 5,
            "deliver_webhook", 10,
            "process_photo", 1,
            "check_unsettled", 1,
            "sweep_lost", 1);
```

and `WorkerLoop.runOne`'s switch gains the two cases calling the new processors below.

## Worked example 1: the review request that waits an hour
<!-- bite: 57493efa-44e2-4e12-bb52-1275025fce64 -->

Order 42 is collected at 14:00. `sendReviewRequest(42)` enqueues with delay 3600 seconds and dedupe key `review-42`:

| Moment | `available_at` | A claim then sees |
|---|---|---|
| 14:00 + 0 s | 15:00 | nothing — row invisible |
| 14:30 | 15:00 | nothing — and a restart here loses nothing, the row is in Postgres |
| 15:00 exactly | 15:00 | the row (`available_at <= now()`) |
| 15:00 + 1 s | 15:00 | the row, runs, customer mailed an hour late rather than never |

Re-enqueue at 14:10 (a retried status change): the dedupe key already exists, the insert is a no-op, and there is still exactly one review request. "Late is fine" is this job's policy, written down; part 3 examines the jobs where late is wrong.

## Seeing a delayed job
<!-- bite: 75cb058c-4b42-448d-96d6-173a35fcd014 -->

The hour from the worked example, and why being down for it changes nothing.

![A delayed job: enqueue sets available_at one hour ahead with a dedupe key, claims before that moment cannot see the row, a worker restart loses nothing because the row waits in Postgres, and the first claim after the hour runs it late rather than never.](../../../images/sb7-delayed.svg)

## Step 3: the gap that remains, and the sweeper
<!-- bite: 5c4d033d-b5b5-43c8-9449-01e5572d34ba -->

With the queue in Postgres, the classic two-database gap (commit in Postgres, enqueue in a broker, crash between) is mostly gone — the receipt job literally shares `markSucceeded`'s transaction. What remains is every *other* producer: the delivery wakeup enqueued after the status change, the photo job after the upload. Crash between those writes and the work is lost.

The fix is the same reasoning as before: let **Postgres be the truth** and check it now and then. Everything a job is about is already written down: a paid payment with no `receipt_sent_at`, a webhook delivery with no `delivered_at`. So every ten minutes the sweeper (Step 2's scheduled job) looks for those and queues them again. The two maintenance processors, added to `Processors` (its constructor gains, appended after the `Clock`: `PaymentsService`, `PaymentProvider`, the `Jobs` door, the orders repository and the users repository — the tool-belt grows again, and the container wires it the same way; the class also gains a logger for the check's failures below):

```java
    public String checkUnsettled(Job job) {
        int checked = 0;
        for (Payment payment : payments.startedBetween(15, 24)) {
            try {
                paymentsService.settle(payment.reference(), provider.verify(payment.reference()));
                checked++;
            } catch (Exception ex) {
                LOGGER.log(Level.WARNING, "unsettled check failed for {0}: {1}",
                        payment.reference(), ex.getClass().getSimpleName());
            }
        }
        return "checked=" + checked;
    }

    public String sweepLost(Job job) {
        var receipts = payments.paidWithoutReceiptSent(10);
        receipts.forEach(jobs::sendReceipt);
        var lostDeliveries = deliveries.undeliveredOlderThan(10);
        lostDeliveries.forEach(jobs::deliverWebhook);
        return "receipts=" + receipts.size() + ",webhooks=" + lostDeliveries.size();
    }
```

with the two new repository queries joining `PaymentsRepository` in this lesson (`startedBetween`: `status = 'started'` with `created_at` between `now() - make_interval(hours => :maxHours)` and `now() - make_interval(mins => :minMinutes)`; `paidWithoutReceiptSent`: `status = 'succeeded' AND receipt_sent_at IS NULL AND settled_at < now() - make_interval(mins => :minutes)` — PostgreSQL and in-memory twin alike), and `Processors` gaining a logger for the check's failures. Every payment goes through the same `settle` as the webhook and the verify route. That's three doors into one room, and the room is safe to enter twice.

This is safe because of the dedupe keys from Background Jobs 1. If the job does exist (it's just waiting for its next retry), enqueueing again with the same key does nothing. If it was really lost, now it exists. The "older than 10 minutes" stops the sweeper from racing with work queued a second ago and about to run. (Both queries also exclude terminal rows: `undeliveredOlderThan` leaves out deliveries given up on — parked at `9999-01-01` — so the sweeper doesn't resurrect them every ten minutes. The same shape, re-queueing `requested` refunds older than ten minutes under their dedupe key, is how the refunds work later in the money arc will defend itself.)

Two different recoveries live in this step, and keeping them apart matters:

1. **Stuck `running` rows** — a worker died mid-job. No sweeper job is needed: `claimDue` already includes rows whose lease expired (`status = 'running' AND lease_expires_at < now()`), so the next poll anywhere reclaims them. The lease expiry *is* the reclaim.
2. **Never-enqueued work** — a crash between two writes. No lease exists to expire; only the sweeper, re-deriving from Postgres truth, can restore it.

## Worked example 2: the wakeup that was lost, restored once
<!-- bite: 818176ac-6b9a-416a-ac9d-87042a0f8526 -->

Walk the crash from Step 3 with real rows. Order 42 is marked ready; the delivery row `d-1` is written; the app is killed before `jobs.deliverWebhook(d-1)` runs. Ten minutes later the sweeper ticks:

| Moment | Postgres truth | Sweeper action |
|---|---|---|
| t=0 | delivery `d-1` undelivered, no job row | — (crash) |
| t=10 min | `undeliveredOlderThan(10)` returns `d-1` | enqueue `deliver_webhook`, key `webhook-d-1` → inserted |
| t=20 min | same row still undelivered (worker busy, or delivery retrying) | enqueue again, same key → **no-op**, insert returns false |
| t≈21 min | worker claims the one job | sends `d-1` once, marks delivered |

One delivery, one wakeup, however many times the sweeper asks — because asking twice is the normal case, not an error. The batch diagram script models exactly this sequence (too-young at 4 minutes, requeued at 11, already-there at 21; one key in the set at the end).

## Seeing the sweeper
<!-- bite: 109f16a5-20c7-483a-9bc4-f9be4641d153 -->

The crash from the worked example, and how the sweeper fills the gap.

![Closing the crash gap: the delivery wakeup is lost between the status write and the enqueue, every ten minutes the sweeper finds paid payments with no receipt sent and undelivered webhooks older than ten minutes from Postgres truth and requeues them under their dedupe keys, so a repeat is ignored and the lost one is restored once.](../../../images/sb7-sweeper.svg)

## Step 4: stopping workers politely (the rest of the story)
<!-- bite: 7633a9ef-27cd-4fd7-9336-a98512382bf0 -->

Background Jobs 1's `WorkerLoop.stop()` already wires the drain: the context closing runs `@PreDestroy`, the poll claims nothing new, the executor awaits in-flight jobs for up to 30 seconds, and only then does the process let go. This lesson's job is to make you trust it, and to know its edges:

1. **Finish in hand, take nothing new.** `stopping` is checked before every claim, and `awaitTermination` runs the photo to completion and stops its heartbeat rather than cancelling it mid-write. Nothing half-sends. The planner's `@Scheduled` methods stop with the context — the scheduler is Boot's to shut down, and a tick in flight simply does not enqueue its second slot.
2. **The lease is the backstop, not the plan.** If a worker is killed outright anyway, its running jobs' leases expire within a minute and another worker reclaims them (Step 3's first recovery). Polite shutdown is the common case; the lease is the guarantee.
3. **Jobs must be fairly short.** A job that takes twenty minutes can't finish politely inside a deploy's grace period. Split long work into many small jobs. The production lessons do the same dance for the web server.
4. **A second stop signal means "now" — and it still drains first.** The context-close hook runs once; pressing stop again does not call `stop()` twice, and only a hard kill cancels mid-job, where the lease story applies. That is acceptable *because* every processor here is idempotent-safe (send-then-mark where duplication is benign, delivery-row state where it isn't).

## Step 5: watching the queues
<!-- bite: 090dba27-18b1-4f5a-bf74-1afcad760df0 -->

You'll want to know: how many jobs are waiting? Which failed, and why? A queue that's quietly growing is a problem you want to see on Tuesday, not discover on Friday.

1. **Counts.** One query over the table you already have — `JobsStore.counts()` from part 1, `GROUP BY kind, status`. Expose it on the admin controller behind a permission of its own. This subject's policy is an enum with an exhaustive switch, so the honest addition is a new action, decided aloud against reusing an orders one: `ORDER_LIST_ALL` says "this staff member may list every order"; it does not say "this staff member may read the job queues", and reusing it would silently widen queue visibility if the order rule ever changed. `Action` gains `JOBS_READ("jobs:read")`, the switch's staff branch gains it in the same edit (the compiler refuses the enum without the case — Authorization 1's completeness habit, still paying rent), and the policy cells grow from 21 to 24 (3 roles × 8 actions), each corner decided by the same switch row-write:

```java
public enum Action {
    // ...the seven from Authorization 1, unchanged...
    JOBS_READ("jobs:read");
}
```

```java
            case MENU_WRITE, ORDER_UPDATE_STATUS, ORDER_LIST_ALL, JOBS_READ -> isStaff(actor);
```

2. **The route.** In `jobs/AdminQueuesController.java` (a jobs-package home for a jobs question; the admin users route keeps its own controller):

```java
package com.mamaput.mamaput.jobs;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.shared.Envelope;
import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/admin")
public class AdminQueuesController {

    private final JobsStore store;

    public AdminQueuesController(JobsStore store) {
        this.store = store;
    }

    @GetMapping("/queues")
    @RequiresPermission(Action.JOBS_READ)
    public Envelope<List<JobsStore.JobCount>> queues(AuthUser currentUser) {
        return new Envelope<>(store.counts(), null);
    }
}
```

The handler takes the resolved `AuthUser` like every gated handler in this subject (the gate has already refused anonymous and customer callers before it runs; the parameter documents who asked, and the audit counts the mapping in the permission set).

3. **A dashboard** would be a ready-made page listing queues and jobs with a retry button. It shows job payloads and errors, so it must only ever be reachable by staff, never on the open internet — one more reason job data holds ids, not personal details. Ours is the counts route above until the need is proven.

(This route adds one operation: pin 42 → **43**, permission set 21 → **22** (14 public + 7 login + 22 permission), derived in the open and moved in the contract test in the same change.)

## Step 6: testing jobs
<!-- bite: 2f003ee0-9c2f-43d4-b568-dc05dd352b9e -->

**Processors are plain methods**, so they're tested like services, with no worker at all — hand fakes at the seams, from Testing 1's discipline:

```java
package com.mamaput.mamaput.jobs;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.payments.Payment;
import com.mamaput.mamaput.payments.PaymentStatus;
import com.mamaput.mamaput.payments.PaymentsRepository;
import com.mamaput.mamaput.payments.ReceiptDetails;
import com.mamaput.mamaput.shared.Mailer;
import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class ProcessorsTest {

    static final class FakeMailer implements Mailer {

        final List<String> sentTo = new ArrayList<>();

        @Override
        public void send(String to, String subject, String text) {
            sentTo.add(to);
        }
    }

    static final class FakePayments implements PaymentsRepository {

        boolean receiptSent;

        @Override
        public Payment create(long orderId, String reference, int amountKobo) {
            throw new UnsupportedOperationException();
        }

        @Override
        public Optional<Payment> findByReference(String reference) {
            throw new UnsupportedOperationException();
        }

        @Override
        public boolean markFailed(String reference) {
            throw new UnsupportedOperationException();
        }

        @Override
        public String markSucceeded(String reference) {
            throw new UnsupportedOperationException();
        }

        @Override
        public Optional<ReceiptDetails> receiptDetails(long paymentId) {
            return Optional.of(new ReceiptDetails(paymentId, 42, "ada@example.com", "Ada", 300000,
                    receiptSent ? OffsetDateTime.now() : null));
        }

        @Override
        public void markReceiptSent(long paymentId) {
            receiptSent = true;
        }

        @Override
        public List<Payment> startedBetween(int minMinutesAgo, int maxHoursAgo) {
            return List.of();
        }

        @Override
        public List<Long> paidWithoutReceiptSent(int minutesAgo) {
            return List.of();
        }
    }

    @Test
    void sendReceiptSendsOnceThenSkips() throws Exception {
        FakeMailer mailer = new FakeMailer();
        FakePayments payments = new FakePayments();
        // Processors is built with the remaining collaborators as nulls this test never
        // touches: the fake-isolation rule, stated plainly rather than hidden in a mock.
        Processors processors = new Processors(payments, null, null, null, mailer, null,
                new com.fasterxml.jackson.databind.ObjectMapper(), "uploads/photos",
                java.time.Clock.systemUTC(),
                null, null, null, null, null);   // + PaymentsService, PaymentProvider, Jobs, orders, users
        Job job = new Job(17, "send_receipt", "{\"payment_id\":17}", 1);

        assertEquals("sent", processors.sendReceipt(job));
        assertEquals("skipped", processors.sendReceipt(job));
        assertEquals(List.of("ada@example.com"), mailer.sentTo);
    }
}
```

**Delayed work is tested against the fake clock**, Testing 1's `MutableClock` driving the in-memory store — no sleeping, no wall-clock races:

```java
package com.mamaput.mamaput.jobs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.shared.MutableClock;
import java.time.Instant;
import java.util.List;
import org.junit.jupiter.api.Test;

class DelayedJobTest {

    @Test
    void aDelayedJobBecomesClaimableOnlyAfterItsHour() {
        MutableClock clock = new MutableClock(Instant.parse("2026-12-15T14:00:00Z"));
        InMemoryJobsStore store = new InMemoryJobsStore(clock);

        assertTrue(store.enqueue("send_review_request", "{\"order_id\":42}", "review-42", 3600));
        assertTrue(store.claimDue(List.of("send_review_request"), 10, 60).isEmpty());

        clock.advanceSeconds(3601);
        var due = store.claimDue(List.of("send_review_request"), 10, 60);
        assertEquals(1, due.size());
        assertEquals("send_review_request", due.get(0).kind());
    }
}
```

**HTTP/service tests use a recording `Jobs`.** A fake `Jobs` that appends `(method, argument)` pairs to a list — the door is an interface precisely so tests can hold a recording one — then a test can check "settling a payment three times still queues one receipt" without a worker ever running. And the real `SKIP LOCKED` claim gets one integration outing in Testing 2's style against a container database: six due jobs, two claims, disjoint batches — the exact run this batch's scratch SQL observed, waiting for its first live container run.

## The Java in this lesson
<!-- bite: b154bc84-8123-4b96-b21c-4e62bd79ac85 -->

1. **`@Scheduled(fixedDelay = 60000)` on the planner tick**: The tally wakes once a minute and enqueues by slot name; the tick itself is three lines because the dedupe key carries the memory.
2. **`now.minusSeconds(now.getEpochSecond() % 600)`**: Bucketing an instant to its ten-minute floor by epoch arithmetic — the slot name for "the 14:10 sweep". (Zone-honest daily slots are part 3; maintenance slots are instants, named in UTC, and the lesson says so.)
3. **`JOBS_READ` as a new enum constant**: Adding an `Action` forces the policy switch to grow a case or the project stops compiling — the completeness the compiler enforced in Authorization 1, doing the same work here.
4. **`receipts.forEach(jobs::sendReceipt)`**: The sweeper talks to the door, never to the store — producers and sweepers enqueue through one method per kind, so dedupe keys live in exactly one place.
5. **`claimDue`'s expired-running branch, reused as the reclaim**: No new sweep job for stuck rows; the claim query's second disjunct has been the reclaim since part 1, waiting for this lesson to name it.
6. **A fake `Mailer` with a plain `send`**: Test doubles for this subject's interfaces are hand-written classes, not mock-framework expectations — the behaviour asserted is "Ada was mailed once", never "send was called once on a mock".

## Your project so far
<!-- bite: d14e0a3e-7a10-4c29-8614-4308c6bc6dd6 -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── auth/
    │   ├── Action.java                     ← + JOBS_READ("jobs:read")
    │   └── Policy.java                     ← staff branch gains JOBS_READ (cells 21 → 24)
    ├── orders/
    │   └── OrdersService.java              ← collected enqueues the delayed review request
    ├── payments/
    │   └── PaymentsRepository.java         ← + startedBetween, paidWithoutReceiptSent
    └── jobs/
        ├── Jobs.java · PgJobs.java         ← + sendReviewRequest(orderId), delayed 3600 s
        ├── Planner.java                    ← NEW @Profile("worker"): slot-named maintenance ticks
        ├── Processors.java                 ← + checkUnsettled, sweepLost, sendReviewRequest
        ├── WorkerLoop.java                 ← CONCURRENCY gains the two maintenance kinds
        └── AdminQueuesController.java      ← NEW: GET /admin/queues behind JOBS_READ (pin 43)
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: 69e29b8e-311a-4b8e-9146-ad709cadd55b -->

1. **Scheduled jobs via `while` loops in N workers.** N copies enqueue N times. Name the slot; dedupe on it.
2. **A sweeper without dedupe keys.** It becomes a duplicator. Every re-queue path must use the same key the original used — `receipt-<id>`, `webhook-<id>`, never a fresh random name.
3. **Sweeping too eagerly.** "Older than 10 minutes" is what stops the sweeper racing live work. Younger thresholds re-send in-flight jobs.
4. **Cancelling in-flight jobs on shutdown.** Drain first (`awaitTermination`), close last. Leases are the backstop for a hard kill, not the plan.
5. **Testing processors only through the worker.** Plain-method processors test in milliseconds with fakes and a fake clock; the worker loop needs one integration outing, not a unit suite.
6. **Reusing an orders permission for the queues.** `ORDER_LIST_ALL` would silently widen with any future change to the order rule. Name the permission the route actually checks.

## Check your understanding
<!-- bite: 9e1642c9-15a3-43fc-9058-b5a1ba5e17d7 -->

Try each one before you open the answer.

1. <!-- q: open id="bf1f8131" -->
   A review-request email should go out one hour after collection. How is that expressed in this queue, and what happens if every worker — and every web copy, since enqueues happen there — is down for that hour?

   <details><summary>Answer</summary>

   Enqueue with `available_at` an hour out (delay 3600 seconds) and dedupe key `review-<order_id>`. If everything is down, the row simply waits in Postgres; the first claim after recovery picks it up late, not never — which is the behaviour a review request wants (part 3 examines when "late" is wrong).

   </details>

2. <!-- q: mcq id="486e9b2f" -->
   The sweeper finds a paid payment whose receipt job exists (queued 11 minutes ago, worker busy). It enqueues `send_receipt` again. What happens?

   - [x] Nothing: the dedupe key `receipt-<payment_id>` already exists, so the insert is a no-op
   - [ ] A second job queues and Ada gets two receipts
   - [ ] The existing job is cancelled and replaced
   - [ ] Postgres errors and the sweeper fails

   <details><summary>Answer</summary>

   The partial unique index on `dedupe_key` swallows the duplicate. That is what makes sweeping safe to run blindly every 10 minutes.

   </details>

3. <!-- q: open id="9e03785b" -->
   A deploy closes the worker's context while a photo job is mid-thumbnail. Walk through what each layer does, in order.

   <details><summary>Answer</summary>

   `@PreDestroy stop()` flips `stopping`; the poll claims nothing new; the executor drain (`awaitTermination`) runs the photo to completion and stops its heartbeat; only then does the process exit and the pool close. If the process were killed outright instead, the job's lease would expire in a minute and another worker would redo the thumbnail — wasted work, not lost work.

   </details>

4. <!-- q: mcq id="da1dbe95" -->
   Counts show `deliver_webhook` failed = 40 and growing, others zero. What is the counts route for, in one sentence?

   - [x] Seeing a quietly growing failure backlog on Tuesday instead of discovering it Friday — per-kind, per-status numbers behind the jobs permission
   - [ ] Replacing the worker's retry logic
   - [ ] Letting customers retry their own jobs
   - [ ] Proving the queue is Postgres-backed

   <details><summary>Answer</summary>

   `GET /admin/queues` groups `jobs` by kind and status; a growing failed count with a reason in `last_error` is the earliest warning a partner or a processor is broken.

   </details>

5. <!-- q: open id="af510176" -->
   Why test processors as plain methods with recording fakes instead of only through a running worker?

   <details><summary>Answer</summary>

   The processor owns the rule ("send once, skip if sent"); the worker owns transport (claim, retry, shutdown). Testing the rule directly is milliseconds-fast and pinpoints failures; the worker loop gets one integration test for the transport. Testing everything through the worker would tangle the two and slow the suite to the queue's pace.

   </details>

6. <!-- q: exact id="eb6808ea" answer="1" accept="one" -->
   Five worker processes each run the planner tick for the 14:00 slot. How many `check_unsettled` jobs exist for 14:00 afterwards?

   <details><summary>Answer</summary>

   1: the dedupe key `check-unsettled-<date>T14` admits a single insert, the other four are no-ops — the same partial-unique-index trick as the idempotency keys, now naming time slots instead of requests.

   </details>

## Practice
<!-- bite: 3728292a-bc2c-44c2-82fd-d3adb6fbdc37 -->

1. Point the review-request delay at a real collected order: enqueue, watch `available_at` in `psql`, confirm the job runs only after the delay (use 10 seconds while practising, not an hour).
2. Simulate the crash gap: stop the worker, settle a payment via webhook (receipt job queued in-transaction), then delete the delivery wakeup job row by hand (`DELETE FROM jobs WHERE kind='deliver_webhook'`). Restart the worker and watch the sweeper re-queue it within its tick, exactly once.

**Done when** the delayed job demonstrably waits for its `available_at`, the deleted wakeup job is resurrected by the sweeper exactly once (one delivery, `webhooks: 1` in its return), and `/admin/queues` shows the counts moving.

## Before moving on
<!-- bite: 8aba9caf-3717-48fd-8e85-d1a47a5cf411 -->

Jobs are delayed, scheduled, swept, watched and politely stopped. The remaining scheduling hole is the daily kind: a summary that must run once per Lagos day, survive outages without losing days or doubling, and be able to answer "did Tuesday's run happen?".

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/043-background-jobs-3|Background Jobs and Queues 3: A Scheduler You Can Trust]]. Lagos time by zone name, one run per slot claimed in Postgres, catch-up policies, and schedules as code.

## Related
<!-- bite: 588a8be3-56ef-4fdb-a733-84569daf14e0 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Previous: Background Jobs and Queues 1]]
- [[backend/frameworks/spring-boot/04-who-can-do-what/036-testing-1|Testing 1]] — the fake-clock and hand-fake discipline the job tests reuse

## About this lesson
<!-- bite: b51f148e-d100-47a4-aa93-c1d17190d1b3 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]]. Written from that lesson in Spring idiom (delayed work as `available_at` plus the door's 3600-second review method; the timetable as a `@Scheduled` planner tick on the `Clock` seam naming slots in dedupe keys, with the missed-while-down hole left explicitly open for part 3; the sweeper re-deriving lost enqueues from Postgres truth under the same keys, with lease-expiry reclaim of stuck `running` rows named as the claim query's second disjunct rather than a separate job; `@PreDestroy` draining taught in depth against lease backstop; `JOBS_READ` added as a new policy action — the exhaustive switch forcing its case, cells 21 → 24 — argued aloud against reusing `ORDER_LIST_ALL`; processors tested as plain methods with hand fakes and `MutableClock`-driven delayed claims), against the post-Background-Jobs-1 state (pin 42 → 43, permission set 21 → 22), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the slot-naming, sweeper-restore and delayed-claim counts were modelled in the batch diagram script (`scripts/diagrams/spring_batch7.py`, asserted before drawing) — but no Maven resolution, no planner tick, no `@PreDestroy` drain timing, no sweep against a live database and no HTTP answer was observed, there being no Spring jars locally and no network installs; epoch-bucket slot naming, scheduler lifecycle on context close, and the policy-switch growth head this batch's live-check list. Lessons pin `postgres:17`; sweep and claim SQL shapes were exercised on a labelled scratch `postgres:16-alpine`.
- **Level:** Intermediate → Advanced. Lesson 42, part 2 of 3 on background jobs, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers using jobs from every producer, delayed jobs, a slot-named planner tick, the sweeper for lost enqueues and lease reclaim for stuck rows, polite worker shutdown, the staff-gated queue counts behind a new `JOBS_READ` action, and testing processors and delayed claims with fakes and a fake clock.
