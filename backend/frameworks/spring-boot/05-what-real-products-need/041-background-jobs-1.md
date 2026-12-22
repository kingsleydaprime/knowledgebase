---
id: ed733cc0-88f5-4f20-aa59-7a0ee847784c
---

# Background Jobs and Queues 1: Queues and a Worker

**A background job is a piece of work written down to be done later by another program, instead of inside the request that noticed it needed doing.**

## Before you start
<!-- bite: c3dd92bf-32a2-418e-b70b-8db8547341d1 -->

You should have signed outgoing webhooks from [[backend/frameworks/spring-boot/05-what-real-products-need/040-payments-and-webhooks-3|Payments and Webhooks 3: Sending Our Own Webhooks]], including its hand-made sender, because this lesson replaces that loop.

After this lesson you will be able to:

1. Decide what belongs in a job with one question, and say what must never be one.
2. Keep the queue in Postgres — this subject's choice, argued aloud against an in-process shortcut and an external broker — with dedupe keys, leases and heartbeats.
3. Enqueue the receipt email inside the payment transaction, and run it from the worker profile of the same app, claimed with `FOR UPDATE SKIP LOCKED`.

## What a background job is
<!-- bite: 0292ab59-c0d4-49ed-acc8-51262050ae99 -->

Payments 3 ended with a hand-made sender loop. Mama now wants a receipt email after every payment, the hourly check on stuck payments, photo thumbnails, and refunds later. So what belongs in a job, where does the queue live, and how does a second program run the work? The request's whole job becomes "write the job down"; a worker picks jobs up, runs them, and marks them done — surviving restarts, deploys, and the worker being down for an hour, because the queue is a table, not a memory.

This is part 1 of 3. We choose the queue, build the store and the one door into it, put the receipt job inside the payment transaction, and start the worker. Part 2 adds delayed and scheduled kinds, a sweeper for lost enqueues, polite shutdown in depth, queue watching and tests. Part 3 makes schedules trustworthy.

## Where we stopped
<!-- bite: 6aef8c7a-ab6c-421c-963e-41aaa506d53b -->

Payments 3's sender loop works, for exactly one kind of work. Meanwhile Ada pays and nobody emails her a receipt; the kitchen uploads a dish photo and no thumbnail is made; a payment whose webhook was lost sits `started` until someone remembers the verify route. Each of those wants its own little loop, its own retry policy, its own claim logic. That's a job queue wearing a trench coat. Time to build the general one.

## Think of it like this
<!-- bite: d32fea26-ae91-46f2-b7b9-7dfcb2047a7c -->

Mama's kitchen has two jobs: cooking lunch, and everything else. When the lunch rush hits, nobody should stop cooking to go buy more yams. Instead, someone writes "buy yams" on the order pad by the door — what, how much — and the runner at the market works down the pad between trips.

The web app is the cook: it must answer every request fast. The worker is the runner: it takes the pad (the `jobs` table), does the fetching and carrying in the background, and ticks each line off. A line stays on the pad until it's done, so a runner going home early loses nothing.

**Where the picture stops working.** A pad line can be read by two runners at once, and a runner can forget what he already fetched. So the pad needs rules a kitchen never needed — a name for each line so it can't be written twice, and a time limit on holding a line — which is exactly the queue mechanics below.

## Terms used in background jobs
<!-- bite: 4121af7f-d01e-45dd-a949-0e7a3644ee0a -->

1. **Job**: This is one named piece of later work: a kind (`send_receipt`), a small payload of ids, and a status.
2. **Queue**: This is where waiting jobs live, here a Postgres table. Jobs wait there until a worker claims them.
3. **Worker**: This is a second program that claims jobs and runs them, beside the web app. Ours is the same app under the `worker` profile, in its own terminal.
4. **Lease**: This is a claim with an expiry. A claimed job is `running` until its lease time; a heartbeat renews it while work continues, and an expired lease makes the job claimable again by anyone.
5. **Dedupe key**: This is a unique name we choose for a piece of work (`receipt-17`). Queueing it twice is harmless because the second insert does nothing.

## Step 1: what goes in a job?
<!-- bite: bc0487d6-8eb8-4c1e-8b55-fc38c4f479de -->

Ask one question about every piece of work in a request: **does the customer need the result in this answer?** — sharpened by two more signs from the payments lessons: is it slow or retryable (a partner or inbox that can be down), and must it survive a restart (written down, not remembered)? All three must hold; the first question alone is the test, the other two are its usual reasons.

| Work | Needs it now? | Where it goes |
|---|---|---|
| Check the order, take the portions, write the row | Yes: the answer says "order placed" | In the request |
| Mark the payment paid (from the webhook) | Yes: it is the webhook's job | In the request |
| Send the receipt email | No | A job |
| Tell Okada Riders the order is ready | No | A job (already `webhook_deliveries`, generalised here) |
| Re-encode a photo and make a thumbnail | No: show the original until it's done | A job |
| Check payments stuck in `started` | Nobody asked; it's on a timer | A scheduled job (part 2) |

Two more signs something should be a job:

1. **It talks to a service that can be slow or down.** Email providers, partners' servers. You don't want their bad day to become your customer's error.
2. **It's heavy.** Resizing an image uses the CPU. In this app a heavy synchronous step inside a request delays that customer's answer by seconds for work they never asked to wait on.

And one sign it should **not**: if the work failing must make the request fail. "Take the portions" can't be a job, because if it fails, Ada must hear "sorry, finished", not "order placed".

## Step 2: the queue lives in Postgres — decided out loud
<!-- bite: 1cc9d5bf-c143-405f-a626-460364f0765f -->

Three honest homes for later work offer themselves:

1. **In-process, with `@Async` or a scheduled method and a memory queue.** One annotation and no table. It loses on the lesson's own test: restart the app — a deploy does this every day — and everything in memory is gone, including the receipt Ada was owed and the webhook Okada Riders never got. "Must survive restart" was not decorative.
2. **An external broker** (Redis with BullMQ, RabbitMQ, Kafka). Express's subject chose BullMQ on Redis here, and it is the right tool at real scale: no polling, priorities, fan-out. It loses today on this subject's facts, stated plainly: it is a second system to run, back up and explain, this subject has no Redis until the caching lessons, and it re-opens the two-database crash gap — commit in Postgres, enqueue in the broker, crash between — that the receipt transaction below exists to close.
3. **Postgres, a `jobs` table in the database already standing** (this subject's choice, and the Flask and FastAPI siblings' line). **For:** the queue is in the same database as the effects it describes, so a payment and its receipt job commit in one transaction; claiming is `FOR UPDATE SKIP LOCKED`, already taught twice; nothing new to operate. **Against, honestly:** polling every 500 ms is wasted queries at scale; Postgres is not a broker — no priorities beyond ordering, throughput capped by claim contention. The revisit trigger is named, not vague: when job volume or latency demands it, the broker replaces the table behind the same store interface below, and the processors do not change. The shape — enqueue small payloads, claim with leases, dedupe keys, processors as plain methods — is identical either way, which is why this subject teaches it on the database already standing.

The bookkeeping to add (migration `V013__jobs.sql`, the next number after `V012__webhook_deliveries.sql` — four migrations into this arc, each in its own lesson: payments, received events, deliveries, now jobs):

```sql
CREATE TABLE jobs (
  id               bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  kind             text NOT NULL,
  payload          jsonb NOT NULL DEFAULT '{}'::jsonb,
  dedupe_key       text,
  status           text NOT NULL DEFAULT 'queued'
                   CHECK (status IN ('queued', 'running', 'done', 'failed')),
  attempts         integer NOT NULL DEFAULT 0,
  available_at     timestamptz NOT NULL DEFAULT now(),
  lease_expires_at timestamptz,
  last_error       text,
  created_at       timestamptz NOT NULL DEFAULT now(),
  finished_at      timestamptz
);
CREATE UNIQUE INDEX jobs_dedupe_idx ON jobs (dedupe_key) WHERE dedupe_key IS NOT NULL;
CREATE INDEX jobs_due_idx ON jobs (available_at) WHERE status IN ('queued', 'running');
ALTER TABLE payments ADD COLUMN receipt_sent_at timestamptz;
ALTER TABLE dishes ADD COLUMN thumbnail text;
```

`receipt_sent_at` is how the receipt processor knows "already sent" (Step 4); `thumbnail` is the processed photo's file name (Step 6). The prayerful detail is the **partial** unique index: many jobs may carry a `NULL` dedupe key, but a named one exists at most once.

## Step 3: the store, and one door into it
<!-- bite: defd8697-9f15-4b6b-a7c2-28e65d790591 -->

`jobs/JobsStore.java` — the queue mechanics, and nothing else — behind the subject's usual pair. `PgJobsStore` is printed; `InMemoryJobsStore` (`@Profile("!postgres")`, a synchronized list driven by the injected `Clock`, the same dedupe and due rules) mirrors it for the no-database tests, the Idempotency 1 twin discipline. A claimed job, as a record, in `jobs/Job.java`:

```java
package com.mamaput.mamaput.jobs;

public record Job(long id, String kind, String payloadJson, int attempts) {
}
```

```java
package com.mamaput.mamaput.jobs;

import java.time.OffsetDateTime;
import java.util.List;

public interface JobsStore {

    record JobCount(String kind, String status, long count) {
    }

    /** True if this call inserted the row; false if the dedupe key already existed. */
    boolean enqueue(String kind, String payloadJson, String dedupeKey, long delaySeconds);

    List<Job> claimDue(List<String> kinds, int limit, int leaseSeconds);

    void complete(long id);

    void fail(long id, String error, OffsetDateTime nextAttemptAt, boolean giveUp);

    void heartbeat(long id, int leaseSeconds);

    List<JobCount> counts();
}
```

```java
package com.mamaput.mamaput.jobs;

import java.sql.Timestamp;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgJobsStore implements JobsStore {

    private static final RowMapper<Job> JOB_MAPPER = (rs, rowNum) -> new Job(
            rs.getLong("id"),
            rs.getString("kind"),
            rs.getString("payload"),
            rs.getInt("attempts"));

    private static final RowMapper<JobCount> COUNT_MAPPER = (rs, rowNum) -> new JobCount(
            rs.getString("kind"), rs.getString("status"), rs.getLong("count"));

    private final NamedParameterJdbcTemplate jdbc;

    public PgJobsStore(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public boolean enqueue(String kind, String payloadJson, String dedupeKey, long delaySeconds) {
        List<Long> inserted = jdbc.query(
                "INSERT INTO jobs (kind, payload, dedupe_key, available_at) "
                        + "VALUES (:kind, CAST(:payload AS jsonb), :dedupeKey, "
                        + "now() + make_interval(secs => :delaySeconds)) "
                        + "ON CONFLICT (dedupe_key) WHERE dedupe_key IS NOT NULL DO NOTHING "
                        + "RETURNING id",
                Map.of("kind", kind, "payload", payloadJson, "dedupeKey", dedupeKey,
                        "delaySeconds", delaySeconds),
                Long.class);
        return !inserted.isEmpty();
    }

    @Override
    public List<Job> claimDue(List<String> kinds, int limit, int leaseSeconds) {
        return jdbc.query(
                "UPDATE jobs "
                        + "SET status = 'running', attempts = attempts + 1, "
                        + "lease_expires_at = now() + make_interval(secs => :leaseSeconds) "
                        + "WHERE id IN ("
                        + "  SELECT id FROM jobs "
                        + "  WHERE kind IN (:kinds) "
                        + "  AND ((status = 'queued' AND available_at <= now()) "
                        + "       OR (status = 'running' AND lease_expires_at < now())) "
                        + "  ORDER BY available_at LIMIT :limit FOR UPDATE SKIP LOCKED"
                        + ") RETURNING *",
                Map.of("kinds", kinds, "limit", limit, "leaseSeconds", leaseSeconds),
                JOB_MAPPER);
    }

    @Override
    public void complete(long id) {
        jdbc.update(
                "UPDATE jobs SET status = 'done', finished_at = now(), lease_expires_at = NULL "
                        + "WHERE id = :id AND status = 'running'",
                Map.of("id", id));
    }

    @Override
    public void fail(long id, String error, OffsetDateTime nextAttemptAt, boolean giveUp) {
        if (giveUp) {
            jdbc.update(
                    "UPDATE jobs SET status = 'failed', last_error = :error, lease_expires_at = NULL "
                            + "WHERE id = :id",
                    Map.of("id", id, "error", error));
        } else {
            jdbc.update(
                    "UPDATE jobs SET status = 'queued', last_error = :error, lease_expires_at = NULL, "
                            + "available_at = :next WHERE id = :id",
                    Map.of("id", id, "error", error,
                            "next", Timestamp.from(nextAttemptAt.toInstant())));
        }
    }

    @Override
    public void heartbeat(long id, int leaseSeconds) {
        jdbc.update(
                "UPDATE jobs SET lease_expires_at = now() + make_interval(secs => :leaseSeconds) "
                        + "WHERE id = :id AND status = 'running'",
                Map.of("id", id, "leaseSeconds", leaseSeconds));
    }

    @Override
    public List<JobCount> counts() {
        return jdbc.query(
                "SELECT kind, status, count(*) AS count FROM jobs GROUP BY kind, status "
                        + "ORDER BY kind, status",
                Map.of(), COUNT_MAPPER);
    }
}
```

Read the claim with Payments and Webhooks 3's `claimDue` in mind: same `SKIP LOCKED` subquery, same lease push-forward, now over a list of kinds — named-parameter collection expansion (`kind IN (:kinds)`) is what lets one claim query serve every kind — and including *expired running* jobs, so a dead worker's job becomes claimable without anyone sweeping it by hand. The lease *is* the sweep for running jobs; part 2's sweeper covers the different gap, work never enqueued at all. `enqueue` returns whether *this* call inserted, which callers mostly ignore: dedupe means "queue it again" is always safe to attempt.

Then the door the rest of the app knocks on — `jobs/Jobs.java`, one method per job kind, the payments service's `PaymentProvider` shape pointed inward:

```java
package com.mamaput.mamaput.jobs;

import java.util.UUID;

public interface Jobs {

    void sendReceipt(long paymentId);

    void deliverWebhook(UUID deliveryId);

    void processPhoto(long dishId, String fileName);
}
```

```java
package com.mamaput.mamaput.jobs;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.Map;
import java.util.UUID;
import org.springframework.stereotype.Component;

@Component
public class PgJobs implements Jobs {

    private final JobsStore store;
    private final ObjectMapper objectMapper;

    public PgJobs(JobsStore store, ObjectMapper objectMapper) {
        this.store = store;
        this.objectMapper = objectMapper;
    }

    private String payload(Map<String, Object> values) {
        try {
            return objectMapper.writeValueAsString(values);
        } catch (JsonProcessingException ex) {
            throw new IllegalStateException("job payload unserialisable", ex);
        }
    }

    @Override
    public void sendReceipt(long paymentId) {
        store.enqueue("send_receipt", payload(Map.of("payment_id", paymentId)),
                "receipt-" + paymentId, 0);
    }

    @Override
    public void deliverWebhook(UUID deliveryId) {
        store.enqueue("deliver_webhook", payload(Map.of("delivery_id", deliveryId.toString())),
                "webhook-" + deliveryId, 0);
    }

    @Override
    public void processPhoto(long dishId, String fileName) {
        store.enqueue("process_photo",
                payload(Map.of("dish_id", dishId, "file_name", fileName)),
                "photo-" + fileName, 0);
    }
}
```

Two habits here that matter more than they look.

**Every job has a dedupe key we choose.** The partial unique index won't add a job whose key already exists. So if the payment webhook arrives twice and both try to queue Ada's receipt, the second enqueue does nothing. Same idea as the idempotency keys in Idempotency 1: a name for the work makes "add it again" harmless.

**The job data is tiny: ids, not objects.** `sendReceipt` carries `{"payment_id": 17}`, not Ada's email address and her order. Three reasons:

1. **Freshness.** The job might run a minute later, or (after retries) an hour later. Ada might have changed her email by then. The worker reads the current data from Postgres when it runs.
2. **Privacy.** Job data sits in the database (and may end up in logs when a job fails). An id there tells nobody anything. An email address and a phone number tell them a lot.
3. **Size.** A million small ids is fine; a million copies of order details isn't.

## Step 4: the receipt job, inside the payment transaction
<!-- bite: a17cdc38-9e3c-47cf-8548-25dab87addf2 -->

`PgPaymentsRepository.markSucceeded` from Payments and Webhooks 1 gains its second sentence. Its constructor gains the `JobsStore`, and inside its existing transaction — when the order flips to paid — the receipt job is inserted on the same transaction. In Spring the "same connection" is not a parameter to pass, as it was in the siblings' hand-held connections: every statement on this `JdbcTemplate` inside `transactions.execute` joins the thread-bound transaction automatically, which is the framework doing quietly what the siblings did by hand:

```java
    @Override
    public String markSucceeded(String reference) {
        return transactions.execute(status -> {
            List<Payment> paid = jdbc.query(
                    "UPDATE payments SET status = 'succeeded', settled_at = now() "
                            + "WHERE reference = :reference AND status = 'started' RETURNING *",
                    Map.of("reference", reference), ROW_MAPPER);
            if (paid.isEmpty()) {
                return "already-settled";
            }
            Payment payment = paid.get(0);
            int orders = jdbc.update(
                    "UPDATE orders SET paid_at = now() WHERE id = :orderId AND paid_at IS NULL",
                    Map.of("orderId", payment.orderId()));
            if (orders == 1) {
                jobsStore.enqueue("send_receipt",
                        "{\"payment_id\":" + payment.id() + "}",
                        "receipt-" + payment.id(), 0);
            }
            return orders == 1 ? "paid" : "order-was-already-paid";
        });
    }
```

Crash anywhere in that transaction and nothing is half-visible: no paid order without its receipt job, no receipt job for an unpaid payment. That is the Postgres-queue dividend from Step 2, spent deliberately. (The repository, not the service, reaches for the store here because the transaction lives in the repository — the same place the ledger will post when refunds arrive. The in-memory payments twin enqueues through the in-memory jobs store in its synchronized `markSucceeded`, same visible effect.)

The processor is a plain method, no queue vocabulary in it. `jobs/Processors.java` (one class holding every processor; the worker below dispatches by kind):

```java
package com.mamaput.mamaput.jobs;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.mamaput.mamaput.menu.MenuRepository;
import com.mamaput.mamaput.payments.PaymentsRepository;
import com.mamaput.mamaput.payments.ReceiptDetails;
import com.mamaput.mamaput.shared.Mailer;
import com.mamaput.mamaput.webhooks.Backoff;
import com.mamaput.mamaput.webhooks.WebhookDeliveries;
import com.mamaput.mamaput.webhooks.WebhookSender;
import java.nio.file.Path;
import java.time.Clock;
import java.time.OffsetDateTime;
import java.util.Random;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

@Component
public class Processors {

    private final PaymentsRepository payments;
    private final WebhookDeliveries deliveries;
    private final WebhookSender sender;
    private final JobsStore jobsStore;
    private final Mailer mailer;
    private final MenuRepository menu;
    private final ObjectMapper objectMapper;
    private final Path photosFolder;
    private final Random random = new Random();
    private final Clock clock;

    public Processors(PaymentsRepository payments, WebhookDeliveries deliveries,
                      WebhookSender sender, JobsStore jobsStore, Mailer mailer,
                      MenuRepository menu, ObjectMapper objectMapper,
                      @Value("${mama.put.photo-folder:uploads/photos}") String photosFolder,
                      Clock clock) {
        this.payments = payments;
        this.deliveries = deliveries;
        this.sender = sender;
        this.jobsStore = jobsStore;
        this.mailer = mailer;
        this.menu = menu;
        this.objectMapper = objectMapper;
        this.photosFolder = Path.of(photosFolder);
        this.clock = clock;
    }

    public String sendReceipt(Job job) throws Exception {
        long paymentId = objectMapper.readTree(job.payloadJson()).get("payment_id").asLong();
        var receipt = payments.receiptDetails(paymentId);
        if (receipt.isEmpty() || receipt.get().receiptSentAt() != null) {
            return "skipped";                    // gone, or already sent
        }
        ReceiptDetails details = receipt.get();
        mailer.send(details.email(),
                "Mama Put receipt for order " + details.orderId(),
                "Thank you, " + details.name() + "! We received ₦"
                        + (details.amountKobo() / 100) + " for order " + details.orderId() + ".");
        payments.markReceiptSent(paymentId);
        return "sent";
    }
    // deliverWebhook and processPhoto follow below, under Steps 4 and 6.
}
```

(`receiptDetails` joins payments, orders and users to get what the email needs — `payments/ReceiptDetails.java`: `record ReceiptDetails(long paymentId, long orderId, String email, String name, int amountKobo, OffsetDateTime receiptSentAt)` — and `markReceiptSent` sets the new column; both join `PaymentsRepository` in this same change, PostgreSQL and twin alike. The `Mailer` is a one-method interface in `shared/`; the console implementation prints the email in development, and production swaps in whichever email service Mama picks — injected like every other dependency. Nine collaborators is a long constructor, and it is the honest signal that this class is the worker's tool-belt, built once per composition root, exactly as the siblings' `Deps` dataclass was.)

Now the question you must ask of **every** job: *what if it runs twice?*

Jobs run at-least-once: a worker can send the email and crash before marking the job done, and the lease expires and another worker runs it again. Ada gets two receipts.

Can we stop that completely? Not here: we can't send an email and write to Postgres as one atomic step. So we choose which way to be wrong:

1. **Mark sent, then send**: a crash in between means Ada gets **no** receipt.
2. **Send, then mark sent** (what we do): a crash in between means Ada gets **two**.

For a receipt, two is far better than none, so we send first. The `receiptSentAt` check at the top still stops every *normal* repeat (the dedupe key already stopped most of them). For money, opposite choices apply — the guarded `UPDATE` in Payments and Webhooks 2 made "twice" impossible there, and refunds will choose mark-before-send on purpose when they arrive. Every job deserves this question, and the answer depends on what "twice" costs.

The webhook delivery processor keeps Payments and Webhooks 3's division of labour, pinned in that lesson: the *delivery row* owns attempts and backoff, the *job* is just a wakeup:

```java
    public String deliverWebhook(Job job) throws Exception {
        JsonNode payload = objectMapper.readTree(job.payloadJson());
        UUID deliveryId = UUID.fromString(payload.get("delivery_id").asText());
        var found = deliveries.findById(deliveryId);
        if (found.isEmpty() || found.get().deliveredAt() != null) {
            return "skipped";
        }
        var delivery = found.get();
        try {
            sender.send(delivery);
        } catch (Exception ex) {
            // delivery.attempts() already counts this claim (claimDue increments it).
            int attempts = delivery.attempts();
            boolean giveUp = attempts >= WebhookSender.MAX_ATTEMPTS;
            long wait = Backoff.delaySeconds(attempts, random.nextDouble());
            java.time.OffsetDateTime next = giveUp ? null
                    : OffsetDateTime.now(clock).plusSeconds(wait);
            deliveries.markFailed(delivery.id(), ex.getClass().getSimpleName() + ": " + ex.getMessage(), next);
            if (!giveUp) {
                jobsStore.enqueue("deliver_webhook", job.payloadJson(), null, wait);
            }
            return giveUp ? "gave-up" : "retry-scheduled";
        }
        deliveries.markDelivered(delivery.id());
        return "sent";
    }
```

Note the processor returns outcomes instead of raising for delivery failures: the delivery row *is* the retry state from Payments and Webhooks 3, so the job layer doesn't keep a second, competing attempt counter. (For jobs where the job row itself is the state — receipts, refunds — the worker's retry is the mechanism, next step.) One wrinkle to see honestly: the retry wakeup above is enqueued with a **null dedupe key**, deliberately. The delivery row's `next_attempt_at` is the state; the wakeup is a fresh timer each time and must not be swallowed by the previous wakeup's key still sitting in the table. Keyless jobs are always new — the partial index's other half, doing its job.

## Worked example 1: the receipt, inside the transaction, crashing
<!-- bite: ad66fb88-385f-42a5-9934-1e2fcc85438c -->

Settle payment 17 (₦3,000, order 42) and walk the transaction:

| Statement | Effect |
|---|---|
| `UPDATE payments … WHERE status='started' RETURNING *` | 1 row: payment 17, order 42 |
| `UPDATE orders SET paid_at… WHERE paid_at IS NULL` | 1 row |
| `enqueue send_receipt`, key `receipt-17`, same transaction | 1 job row |
| Commit | all three visible together |

Now crash the process after the second statement, before commit — or make the enqueue raise (drop the `jobs` table permission, in a scratch). The transaction rolls back as one: payment back to `started`, `paid_at` back to null, no job row. There is no interleaving of these statements, in any crash, that leaves a paid order without its receipt job or a receipt job for an unpaid payment — that sentence is the whole reason the queue lives in Postgres, and it is worth more than it costs in polling queries.

## Seeing the receipt inside the transaction
<!-- bite: dfb4d9fd-1215-42a5-9934-1e2fcc85438c -->

The dividend, in one picture: the job and the effect it describes commit together or not at all.

![Payment, paid_at and receipt job in one transaction: settling flips the payment with the conditional update, sets paid_at, then enqueues send_receipt on the same transaction with dedupe key receipt payment id, so a crash anywhere rolls all of it back and a paid order without its receipt job cannot exist.](../../../images/sb7-receipt-tx.svg)

## Step 5: the worker program — a profile, not a second jar
<!-- bite: 25fafda6-e110-44c8-a355-5aa917f2a035 -->

The worker is a **second program**, in the only sense that matters operationally: its own process, its own composition root, its own lifetime — but the same jar and the same code, selected by a Spring profile. `WorkerLoop` exists only under `@Profile("worker")`, so the web copies never claim a job, and a worker copy never opens a port for requests it does not serve (it still boots the web layer; the honest cost of the profile shape, stated rather than hidden — a dedicated worker entry point class is the named upgrade when the services part of the course splits the app apart). Why separate at all? Because the two pull in different directions: the web server must answer every request quickly; a worker resizing photos hogs the CPU. Separate, you can run three web copies and one worker, or one web copy and five workers at lunchtime, and a crashing photo job can never take the website down with it.

`jobs/WorkerLoop.java` — a `@Scheduled` poll (the same waking mechanism as the sender's in part 3, now pointed at the general queue), a thread pool, a semaphore per kind, and a heartbeat per running job:

```java
package com.mamaput.mamaput.jobs;

import jakarta.annotation.PreDestroy;
import java.lang.System.Logger;
import java.lang.System.Logger.Level;
import java.time.Clock;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.ScheduledFuture;
import java.util.concurrent.Semaphore;
import java.util.concurrent.TimeUnit;
import org.springframework.context.annotation.Profile;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component
@Profile("worker")
public class WorkerLoop {

    static final Map<String, Integer> CONCURRENCY = Map.of(
            "send_receipt", 5,
            "deliver_webhook", 10,
            "process_photo", 1);
    static final int MAX_JOB_ATTEMPTS = 5;
    static final int LEASE_SECONDS = 60;
    static final int HEARTBEAT_SECONDS = 20;

    private static final Logger LOGGER = System.getLogger(WorkerLoop.class.getName());

    private final JobsStore store;
    private final Processors processors;
    private final Clock clock;
    private final ExecutorService executor = Executors.newFixedThreadPool(10);
    private final ScheduledExecutorService heartbeats = Executors.newScheduledThreadPool(2);
    private final Map<String, Semaphore> semaphores;

    private volatile boolean stopping;

    public WorkerLoop(JobsStore store, Processors processors, Clock clock) {
        this.store = store;
        this.processors = processors;
        this.clock = clock;
        this.semaphores = CONCURRENCY.entrySet().stream()
                .collect(java.util.stream.Collectors.toMap(
                        Map.Entry::getKey, e -> new Semaphore(e.getValue())));
    }

    /** Job-layer retry: 10 x 2^attempts seconds, capped at 300. Attempts is runs-so-far. */
    static long retryDelaySeconds(int attempts) {
        return Math.min(10L << attempts, 300L);
    }

    @Scheduled(fixedDelay = 500)
    public void poll() {
        if (stopping) {
            return;
        }
        for (Job job : store.claimDue(List.copyOf(CONCURRENCY.keySet()), 20, LEASE_SECONDS)) {
            executor.submit(() -> runOne(job));
        }
    }

    private void runOne(Job job) {
        Semaphore semaphore = semaphores.get(job.kind());
        boolean acquired = false;
        ScheduledFuture<?> beat = null;
        try {
            semaphore.acquire();
            acquired = true;
            beat = heartbeats.scheduleAtFixedRate(
                    () -> store.heartbeat(job.id(), LEASE_SECONDS),
                    HEARTBEAT_SECONDS, HEARTBEAT_SECONDS, TimeUnit.SECONDS);
            String outcome = switch (job.kind()) {
                case "send_receipt" -> processors.sendReceipt(job);
                case "deliver_webhook" -> processors.deliverWebhook(job);
                case "process_photo" -> processors.processPhoto(job);
                default -> throw new IllegalStateException("unknown job kind: " + job.kind());
            };
            store.complete(job.id());
            LOGGER.log(Level.INFO, "job {0} ({1}): {2}", job.id(), job.kind(), outcome);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            store.fail(job.id(), "interrupted", OffsetDateTime.now(clock), false);
        } catch (Exception ex) {
            boolean giveUp = job.attempts() >= MAX_JOB_ATTEMPTS;
            OffsetDateTime next = giveUp ? null
                    : OffsetDateTime.now(clock).plusSeconds(retryDelaySeconds(job.attempts()));
            store.fail(job.id(), ex.getClass().getSimpleName() + ": " + ex.getMessage(), next, giveUp);
            LOGGER.log(Level.WARNING, "job {0} ({1}) {2}, attempts={3}, error={4}",
                    job.id(), job.kind(), giveUp ? "failed for good" : "failed, will retry",
                    job.attempts(), ex.getClass().getSimpleName());
        } finally {
            if (beat != null) {
                beat.cancel(false);
            }
            if (acquired) {
                semaphore.release();
            }
        }
    }

    @PreDestroy
    public void stop() {
        stopping = true;
        executor.shutdown();
        try {
            if (!executor.awaitTermination(30, TimeUnit.SECONDS)) {
                executor.shutdownNow();
            }
        } catch (InterruptedException ex) {
            executor.shutdownNow();
            Thread.currentThread().interrupt();
        }
        heartbeats.shutdownNow();
    }
}
```

Concurrency is chosen per kind: emails and webhooks mostly *wait* on the network, so 5–10 at once is useful; photos are CPU work, one at a time is right on a small server. Two photo jobs at once just take twice as long each. The heartbeat is what makes a long photo job safe: without it, a job running past its 60-second lease would look dead and be claimed again mid-thumbnail; with it, the lease keeps moving while the work honestly continues. The heartbeat tasks die with the process, and the lease they were renewing simply expires — which is the recovery story anyway.

Things to notice:

1. **Shutdown is polite by construction.** `@PreDestroy stop()` runs when the Spring context closes: the poll claims nothing new (`stopping` first), `executor.shutdown()` plus a 30-second await drains in-flight jobs, and only then does the process let go of the pool behind the `JdbcTemplate`. A deploy's SIGTERM mid-photo lets that one finish instead of stranding it — and even if it didn't, the lease would expire and another worker would redo it. (Exactly when Boot closes the context on SIGTERM, and whether the drain finishes inside the platform's grace period, heads this batch's live-check list; part 2 teaches the rest of the shutdown story.)
2. **Processors raise, the loop decides.** A processor that raises is a job failure: `runOne` records it, backs off (20 s, 40 s, 80 s, 160 s, capped at 300), and gives up after five attempts with a log line a person can find. A processor that *returns* an outcome string (like `deliverWebhook`'s `"retry-scheduled"`) is a job that handled its own failure — the delivery row owns that retry state, deliberately, from Payments and Webhooks 3.
3. **The web app's sender loop from Payments and Webhooks 3 retires.** Webhook sending now happens only through `deliver_webhook` jobs in this worker; delete `WebhookSender.tick()` and its `@Scheduled` import (the `send` method and `runOnce`'s bookkeeping survive inside the processor above, with `send` unchanged). One queue, one worker shape, three job kinds — that was the point of this lesson. The wakeup enqueue joins the ready branch alongside the delivery row, so `OrdersService` gains the `Jobs` door by constructor injection:

```java
        if ("ready".equals(status)) {
            UUID deliveryId = deliveries.enqueue("okada-riders", deliveryUrl, "order.ready", Map.of(
                    "orderId", updated.id(),
                    "readyAt", OffsetDateTime.now(clock).toString(),
                    "quantity", updated.quantity(),
                    "dishId", updated.dishId()));
            jobs.deliverWebhook(deliveryId);
        }
```

Run the two programs in two terminals (the worker needs the real database profile too — an in-memory jobs store in a worker process would be a pad only that process can read):

```bash
./mvnw spring-boot:run -Dspring-boot.run.profiles=postgres          # terminal 1: the web app
./mvnw spring-boot:run -Dspring-boot.run.profiles=postgres,worker   # terminal 2: the worker
```

## Worked example 2: two workers, one pad, and a job that keeps failing
<!-- bite: 53f3d514-5af0-4f94-904e-28a210f2cf75 -->

Six `send_receipt` jobs sit due. Worker A polls and claims 4 (its limit); worker B polls a breath later and claims the remaining 2 — while A is still inside its claim transaction, B's `SKIP LOCKED` subquery simply does not see A's rows. Disjoint batches, no double-send, no waiting: the batch diagram script models the count (4 + 2 = 6 claimed, 0 overlap), and the scratch run of this exact claim SQL against a real database observed the same split, 4 held by one session and 2 handed to the second.

Then one of A's jobs — a receipt whose mailbox keeps refusing — fails. The claim already counted it, so the delays run: attempt 1 fails → wait $10 \times 2^1$ = **20 s**; attempt 2 → **40 s**; attempt 3 → **80 s**; attempt 4 → **160 s**; attempt 5 fails → `failed`, terminal, with the last error on the row. Five runs, four waits, one visible corpse — and a fifth run's processor never touches Ada's inbox, because the loop, not the processor, owns the giving-up.

## Seeing the two programs
<!-- bite: f93ec66c-ce86-490e-b0a6-500c4521ed68 -->

How the web app, the queue table and the worker fit together.

![Two programs and one Postgres queue: the web app answers fast and writes jobs rows, the worker profile claims due jobs with SKIP LOCKED under per-kind limits and a heartbeat lease, reads fresh data by id, and retries a failed job after 20, 40, 80 and 160 seconds before failing it for good at five attempts.](../../../images/sb7-two-programs.svg)

## Step 6: photo processing, the CPU job
<!-- bite: c3ed8ce1-aa5a-4dab-97be-3aa025c4d894 -->

The third processor earns the separate worker: `processPhoto` makes a thumbnail with the JDK's `ImageIO` — no new dependency (`java.desktop` ships with the JDK this subject already pins), drawn down to at most 512 × 512:

```java
    public String processPhoto(Job job) throws Exception {
        JsonNode payload = objectMapper.readTree(job.payloadJson());
        long dishId = payload.get("dish_id").asLong();
        String fileName = payload.get("file_name").asText();

        java.awt.image.BufferedImage image = javax.imageio.ImageIO.read(photosFolder.resolve(fileName).toFile());
        if (image == null) {
            throw new IllegalStateException("unreadable photo: " + fileName);
        }
        double scale = Math.min(1.0, 512.0 / Math.max(image.getWidth(), image.getHeight()));
        int width = Math.max(1, (int) Math.round(image.getWidth() * scale));
        int height = Math.max(1, (int) Math.round(image.getHeight() * scale));
        java.awt.image.BufferedImage thumb =
                new java.awt.image.BufferedImage(width, height, java.awt.image.BufferedImage.TYPE_INT_RGB);
        java.awt.Graphics2D graphics = thumb.createGraphics();
        graphics.drawImage(image, 0, 0, width, height, null);
        graphics.dispose();

        int dot = fileName.lastIndexOf('.');
        String thumbName = (dot > 0 ? fileName.substring(0, dot) : fileName) + "-thumb.png";
        javax.imageio.ImageIO.write(thumb, "png", photosFolder.resolve(thumbName).toFile());
        menu.setThumbnail(dishId, thumbName);
        return "done";
    }
```

The upload route from Security 2 enqueues it after saving (its dedupe key is `photo-<file_name>`, hyper-specific per upload, so a replayed enqueue can never collide with a different photo) — `MenuService.setPhoto` gains the `Jobs` door by constructor injection and enqueues after the store write, the menu service's existing policy-and-size checks unchanged:

```java
        String fileName = photoStorage.save(data);
        Dish saved = menuRepository.setPhoto(dishId, fileName)
                .orElseThrow(() -> new DishNotFoundException(dishId));
        jobs.processPhoto(dishId, fileName);
        return saved;
```

Until the job runs, the dish shows the original — the processor is an improvement, not a gate, which is exactly the "needs it now? No" test from Step 1. (`Dish` gains the nullable `thumbnail` as its last component in this same change, both mappers reading the V013 column; the menu views do not grow a thumbnail field in this lesson — presenting it is a viewer's question for later, and the column is the worker's stamp.)

## The Java in this lesson
<!-- bite: 6e096329-1987-49d7-a0c4-ffb8ac90d63b -->

1. **`ON CONFLICT (dedupe_key) WHERE dedupe_key IS NOT NULL DO NOTHING`**: The partial unique index must be named in the conflict target with its predicate, or Postgres cannot infer it. Keyless jobs (the delivery retry wakeups) never conflict — many `NULL`s are allowed by the index.
2. **`kind IN (:kinds)` with a `List` parameter**: `NamedParameterJdbcTemplate` expands a collection-valued named parameter into the `IN` list, so one claim query serves every kind the worker handles.
3. **`@Profile("worker")` on the loop component**: The same jar runs as web app or as worker by profile, and the loser program's components simply do not exist in the other's context — Spring's composition-root swap doing the second-program job.
4. **`Semaphore` per kind**: Caps each kind's concurrency without a queue per kind. A claimed photo job waits for the photo semaphore inside its thread; the claim is already held, heartbeat running, so waiting is safe.
5. **`scheduleAtFixedRate` heartbeat, cancelled in `finally`**: The lease renews only while the job honestly runs; a cancelled heartbeat on a finished job is the difference between "keepalive" and "zombie renewal".
6. **`@PreDestroy` drain**: Context close runs `stop()`: no new claims, in-flight jobs awaited up to 30 seconds, then forced. The lease remains the backstop for a SIGKILL, exactly as the siblings' signal-drain shape taught.

## Your project so far
<!-- bite: b4f5fb05-0a38-4461-b36d-c2e6eaa45cba -->

```text
mama-put/
├── src/main/resources/db/migration/
│   └── V013__jobs.sql                    ← NEW: jobs; payments.receipt_sent_at; dishes.thumbnail
├── src/main/java/com/mamaput/mamaput/
│   ├── shared/
│   │   └── Mailer.java                   ← NEW: one-method mail door (+ console dev impl)
│   ├── menu/
│   │   ├── Dish.java                     ← + nullable thumbnail (last component)
│   │   └── MenuService.java              ← setPhoto also enqueues process_photo
│   ├── orders/
│   │   └── OrdersService.java            ← ready also enqueues the deliver_webhook wakeup
│   ├── payments/
│   │   ├── ReceiptDetails.java           ← NEW: join row for the receipt mail
│   │   ├── PaymentsRepository.java       ← + receiptDetails, markReceiptSent
│   │   └── PgPaymentsRepository.java     ← markSucceeded enqueues send_receipt in its tx
│   ├── webhooks/
│   │   └── WebhookSender.java            ← tick() retired; send() now called by the processor
│   └── jobs/
│       ├── Job.java                      ← NEW: id, kind, payload json, attempts
│       ├── JobsStore.java                ← NEW: enqueue/claim/complete/fail/heartbeat/counts
│       ├── PgJobsStore.java              ← NEW @Profile("postgres"): SKIP LOCKED claims
│       ├── InMemoryJobsStore.java        ← NEW @Profile("!postgres"): synchronized twin
│       ├── Jobs.java · PgJobs.java       ← NEW: the one door (sendReceipt/deliver/processPhoto)
│       ├── Processors.java               ← NEW: sendReceipt, deliverWebhook, processPhoto
│       └── WorkerLoop.java               ← NEW @Profile("worker"): poll, caps, heartbeat, drain
```

Only the new and changed files are shown. No new route this lesson, so the pin stays at 42.

## Common pitfalls
<!-- bite: bc8fbd18-a1e5-410a-be72-cf14cb243038 -->

1. **Stuffing objects into payloads.** Carry ids and read fresh data in the processor; a queued email address is stale data and a privacy leak in one.
2. **Forgetting the dedupe key.** "Enqueue again" must be harmless, because crashes and sweeps make it happen. Name the work. (The one deliberate exception is a retry wakeup whose row owns the state — and even there, the null key is a decision, stated in Step 4, not an oversight.)
3. **Doing the enqueue in a second transaction.** The receipt job's whole value is sharing `markSucceeded`'s transaction; enqueued afterwards, the crash gap is back.
4. **One global concurrency number.** Ten email jobs and ten photo jobs are different loads. Cap per kind.
5. **Long leases instead of heartbeats — or neither.** A fixed lease alone makes long honest jobs look dead; no lease at all strands a killed worker's jobs forever. Lease plus heartbeat is the pair.
6. **Two retry owners.** If the job layer and the delivery row both count attempts for one webhook, give-up becomes whichever counter shouts first. The row owns it; the job returns an outcome.

## Check your understanding
<!-- bite: ec433ba5-f062-4122-b3f7-6480c5fe832c -->

Try each one before you open the answer.

1. <!-- q: open id="49538fb3" -->
   The receipt job is enqueued inside `markSucceeded`'s transaction, but the webhook wakeup job is enqueued after the delivery row, in its own query. Why the difference, and what covers the second one's gap?

   <details><summary>Answer</summary>

   The receipt job describes the very payment being committed, so sharing the transaction removes its crash gap entirely. The wakeup describes a delivery row from a different write; a crash between them still loses the wakeup, and the sweeper in the next lesson — checking Postgres truth every 10 minutes — re-queues it under the same dedupe key.

   </details>

2. <!-- q: mcq id="ecf655f2" -->
   A worker sends Ada's receipt email, then is killed before marking the job done. What happens?

   - [x] The lease expires, another worker re-runs the job, and Ada may get a second receipt — chosen deliberately over losing the first
   - [ ] The email is guaranteed exactly-once
   - [ ] The job is lost forever
   - [ ] Postgres rolls the email back

   <details><summary>Answer</summary>

   Email cannot commit atomically with Postgres, so at-least-once is the ceiling. Send-then-mark chooses a possible duplicate receipt over a possible missing one; the `receiptSentAt` check stops every repeat that isn't a crash.

   </details>

3. <!-- q: exact id="1329a9f3" answer="80" -->
   A job fails on its third run, so its row now reads attempts = 3. The worker retries with $\min(10 \times 2^{attempts}, 300)$ seconds. How many seconds until the retry?

   <details><summary>Answer</summary>

   80 seconds: $10 \times 2^3 = 80$. The sequence by runs-so-far is 20, 40, 80, 160, then the 300 cap — and the fifth failure is terminal instead of retried.

   </details>

4. <!-- q: open id="d7bf672f" -->
   Why heartbeat a lease instead of just making leases long enough for the longest job?

   <details><summary>Answer</summary>

   A long fixed lease delays recovery from a genuinely dead worker by that whole window, and the longest job keeps growing. A heartbeat separates the two cases: alive workers keep renewing, dead ones stop, and their jobs become claimable within one ordinary lease.

   </details>

5. <!-- q: mcq id="a003cf2a" -->
   Why is the worker a separate program (the `worker` profile in its own terminal) rather than a thread in the web app?

   - [x] It has its own composition root and lifetime: CPU work never delays a request, it scales independently of the web copies, and a crashing photo job cannot take the website down
   - [ ] Spring forbids background threads in web apps
   - [ ] Profiles are required for `@Scheduled` methods
   - [ ] Threads cannot use the connection pool

   <details><summary>Answer</summary>

   The web app must answer fast and the worker must finish jobs; coupled, a photo job delays customers and a deploy restarts both. Separate processes scale and die independently, and the profile is this subject's honest spelling of "second program, same jar".

   </details>

6. <!-- q: mcq id="befb57c2" -->
   The deliveries processor returns `"retry-scheduled"` instead of raising when Okada Riders is down. Why doesn't the worker's own retry also fire?

   - [x] Two retry owners would compete: the delivery row's backoff (Payments and Webhooks 3) and the job row's attempts; returning an outcome marks the job done and leaves exactly one retry state — the delivery's
   - [ ] The worker ignores all exceptions from processors
   - [ ] The delivery row is deleted on failure
   - [ ] Backoff only applies to jobs, never deliveries

   <details><summary>Answer</summary>

   Returning an outcome is the processor handling its own failure deliberately: it records the delivery's backoff and enqueues a delayed wakeup. The worker's retry machinery stays for jobs whose row is the state — receipts and photos.

   </details>

## Practice
<!-- bite: b0c85442-28d0-4930-9714-a52c7ccf2d4e -->

1. Enqueue `send_receipt` for a settled payment by hand, watch the worker terminal claim it, print the console mail, and mark `receipt_sent_at`. Run the processor again directly: it returns `"skipped"`.
2. Break the mailer (raise in `send`), run the worker, and watch the job retry at 20, 40 seconds… then fix the mailer and watch it complete. Use a scratch claim with `attempts` set high to see the give-up at five.

**Done when** a paid payment's receipt job exists in the same commit as `paid_at`, the worker sends and marks it exactly once across two runs, a failing job retries with growing gaps and gives up loudly at five attempts, and the web app's sender tick is gone.

## Before moving on
<!-- bite: 2bf8f816-bd7b-4897-be18-38307a649028 -->

Jobs are written down in Postgres, claimed with leases and heartbeats, deduped by name, and run by a second program that stops politely. The receipt rides inside the payment transaction.

What remains: work that should happen later or on a timetable, the enqueues a crash can still lose between two writes, watching the queues before they surprise you, and testing processors without a worker at all.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/042-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]]. Delayed jobs, a planner tick, the sweeper, polite shutdown in depth, queue counts, and processor tests.

## Related
<!-- bite: a505c8eb-2133-42ba-8f95-93ab51517489 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/040-payments-and-webhooks-3|Previous: Payments and Webhooks 3]]
- [[backend/frameworks/spring-boot/04-who-can-do-what/035-idempotency-2|Idempotency 2]] — dedupe keys and conditional updates, the queue's two load-bearing ideas

## About this lesson
<!-- bite: a222f51a-f2a7-4dcb-8a67-72d70237c0e9 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1: Queues and a Worker]]. Written from that lesson in Spring idiom (the Postgres queue of the Flask and FastAPI siblings chosen aloud over an in-process `@Async` memory queue — lost on restart, the lesson's own test — and over an external broker, named as the scale-out revisit behind the same store interface; the worker as a second program spelled as a `@Profile("worker")` component claiming on a `@Scheduled` poll, decided aloud against the siblings' separate entry-point files; the receipt enqueued inside `markSucceeded`'s `TransactionTemplate`, where Spring's thread-bound transaction participation replaces the siblings' hand-passed connection; per-kind semaphores, heartbeat leases and a `@PreDestroy` drain), against the post-Payments-3 state (pin 42, unchanged), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the dedupe insert, disjoint two-session `SKIP LOCKED` claims (4 held by one session, 2 handed to the second, 0 overlap), retry delays (20, 40, 80, 160, 300 cap) and pin arithmetic were modelled in the batch diagram script and exercised on a labelled scratch `postgres:16-alpine` (`scripts/diagrams/spring_batch7.py`) — but no Maven resolution, no profile boot, no `@Scheduled`/`@PreDestroy` lifecycle behaviour, no `ImageIO` run and no HTTP answer was observed, there being no Spring jars locally and no network installs; named-collection expansion in `IN (:kinds)`, `make_interval` binding, profile activation from the command line, and SIGTERM-to-context-close timing head this batch's live-check list. Lessons pin `postgres:17`.
- **Level:** Advanced. Lesson 41, part 1 of 3 on background jobs, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers what belongs in a job, the Postgres-queue decision argued against in-process and broker alternatives, the store and one door into it with dedupe keys and tiny id payloads, the receipt job inside the payment transaction with send-then-mark chosen aloud, the delivery row retaining retry ownership under a wakeup job, and the worker as a second program by profile with leases, heartbeats and a draining stop.
