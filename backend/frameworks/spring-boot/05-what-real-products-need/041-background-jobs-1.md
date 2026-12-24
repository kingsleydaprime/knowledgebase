---
id: ed733cc0-88f5-4f20-aa59-7a0ee847784c
---

# Background Jobs and Queues 1: Queues and a Worker

**A background job is work that is written down now and done a little later by another program.**

## Before you start
<!-- bite: c3dd92bf-32a2-418e-b70b-8db8547341d1 -->

You should have the webhook sender from [[backend/frameworks/spring-boot/05-what-real-products-need/040-payments-and-webhooks-3|Payments and Webhooks 3]].

After this lesson you will be able to:

1. Decide which work belongs in a job.
2. Build a queue out of one PostgreSQL table.
3. Run a second program, a worker, that empties the queue.
4. Say what happens to a job when its worker is killed.

## What a background job is
<!-- bite: 0292ab59-c0d4-49ed-acc8-51262050ae99 -->

Ada has paid, and she should get a receipt by email. Sending an email can take two seconds, and sometimes it fails. Paystack's webhook is waiting for our quick 200, so we can't do it there.

In the last lesson we solved this for one kind of news: write it down, and send it later. Receipts need the same, and so will photos and reminders. So we build it once, for every kind of work.

This is part 1 of 3. Here we build the queue and the worker. Part 2 uses them for work that comes later, or every hour. Part 3 makes a daily timetable that never skips a day.

## Where we stopped
<!-- bite: 6aef8c7a-ab6c-421c-963e-41aaa506d53b -->

Webhooks have their own table with tries and times, and a sender that runs inside the app. Nobody sends receipts.

## Think of it like this
<!-- bite: d32fea26-ae91-46f2-b7b9-7dfcb2047a7c -->

Mama stands at the table and serves. When somebody orders a crate of drinks for a party, she doesn't run to the market. She writes it on a notepad, and serves the next guest.

Behind the kitchen there's a runner. He looks at the pad, takes the first line, and puts his mark next to it. When he's back, he crosses it out. On busy days there are two runners, and because of the marks they never go for the same crate.

The pad is the queue. A line is a job. The runner is the worker.

**Where the picture stops working.** If a runner falls ill on the way, somebody notices. If a program dies, nobody does. So our runners must renew their mark every few seconds. A mark that gets old means that the job is free again.

## Terms used in background jobs
<!-- bite: 4121af7f-d01e-45dd-a949-0e7a3644ee0a -->

1. **Queue**: The list of work that's waiting.
2. **Worker**: A program that takes jobs from the queue and does them.
3. **Handler**: The piece of code that knows how to do one kind of job.
4. **Heartbeat**: A sign of life. The worker says "I'm still on it" every 20 seconds.
5. **At least once**: A job is done once, or in rare cases twice. It's never forgotten.

## Step 1: what goes in a job?
<!-- bite: bc0487d6-8eb8-4c1e-8b55-fc38c4f479de -->

Ask two questions about each piece of work.

**Does the customer need the result right now?** Whether the plates are left: yes, so that stays in the request. The receipt: no.

**Can it be slow, or fail for reasons that aren't ours?** Emails and other companies' servers: yes. That's a job.

And something that's quick and always needed, like marking the order as paid, is not a job. It would only make things harder to follow.

## Step 2: why PostgreSQL?
<!-- bite: 1cc9d5bf-c143-405f-a626-460364f0765f -->

There are programs made only for queues, like RabbitMQ or Redis. Why don't we take one?

Because of the moment Ada pays. We want "the order is paid" and "a receipt must be sent" to be saved together, or not at all. If both are in the same database, that's one transaction. With a queue somewhere else, our app can crash between the two, and no receipt is ever sent.

It's also one program less to install, back up and watch.

The price: every worker asks the database for work once a second, and each job writes its row a few times. For a food shop, that's nothing. If you have thousands of jobs per second, look at the special programs again.

`V014__jobs.sql`:

```sql
CREATE TABLE jobs (
  id          bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  kind        text        NOT NULL,
  about       text        NOT NULL,
  status      text        NOT NULL DEFAULT 'waiting'
              CHECK (status IN ('waiting', 'running', 'done', 'failed')),
  attempts    integer     NOT NULL DEFAULT 0,
  run_at      timestamptz NOT NULL DEFAULT now(),
  last_error  text,
  created_at  timestamptz NOT NULL DEFAULT now(),
  finished_at timestamptz,
  UNIQUE (kind, about)
);
CREATE INDEX jobs_due_idx ON jobs (kind, run_at) WHERE status IN ('waiting', 'running');

ALTER TABLE payments ADD COLUMN receipt_sent_at timestamptz;

-- The webhooks that still wait move to the new queue. From now on it counts their tries.
INSERT INTO jobs (kind, about, attempts, run_at)
  SELECT 'send-webhook', id::text, attempts, next_attempt_at
  FROM webhook_deliveries WHERE next_attempt_at IS NOT NULL;
ALTER TABLE webhook_deliveries
  DROP COLUMN attempts, DROP COLUMN next_attempt_at, DROP COLUMN last_error;
```

`about` says what the job is for, like the id of a payment. And `UNIQUE (kind, about)` is our friend: one receipt per payment, however often somebody writes it down.

The last part moves the webhooks into the new queue. It takes over the ones that are still waiting, with their times and tries.

**Careful if you did this with a live app.** The old version still wants the columns that we drop here. You would stop the old one first, or drop them one release later.

## Step 3: the queue in Java
<!-- bite: defd8697-9f15-4b6b-a7c2-28e65d790591 -->

Everything goes into a new package, `jobs`.

`jobs/JobKind.java`:

```java
package com.mamaput.mamaput.jobs;

public enum JobKind {

    SEND_RECEIPT("send-receipt", 5, 5),
    SEND_WEBHOOK("send-webhook", 10, 15);

    private final String wire;
    private final int atOnce;
    private final int mostTries;

    JobKind(String wire, int atOnce, int mostTries) {
        this.wire = wire;
        this.atOnce = atOnce;
        this.mostTries = mostTries;
    }

    public String wire() {
        return wire;
    }

    /** How many of these one worker does at the same time. */
    public int atOnce() {
        return atOnce;
    }

    public int mostTries() {
        return mostTries;
    }
}
```

`jobs/Job.java`:

```java
package com.mamaput.mamaput.jobs;

/** about says which thing the job is for, like a payment's id. attempts counts this try too. */
public record Job(long id, JobKind kind, String about, int attempts) {
}
```

`jobs/JobsStore.java`:

```java
package com.mamaput.mamaput.jobs;

import java.time.Duration;
import java.util.List;

public interface JobsStore {

    /** How long a worker keeps a job to itself, unless it asks for more. */
    Duration LEASE = Duration.ofMinutes(1);

    /** False if this job was written down before. Then nothing changes. */
    boolean add(JobKind kind, String about, Duration delay);

    List<Job> claim(JobKind kind, int most);

    void done(Job job);

    /** Tries again after pause, or never again if pause is null. */
    void failed(Job job, String error, Duration pause);

    /** "I'm still busy with it": a new minute from now. */
    void extend(Job job);
}
```

`jobs/PgJobsStore.java`:

```java
package com.mamaput.mamaput.jobs;

import java.time.Duration;
import java.util.List;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgJobsStore implements JobsStore {

    /** Still ours? If another worker took the job over, it counted one more try. */
    private static final String OURS = " WHERE id = :id AND status = 'running' AND attempts = :attempts";

    private final NamedParameterJdbcTemplate jdbc;

    public PgJobsStore(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public boolean add(JobKind kind, String about, Duration delay) {
        return jdbc.update("""
                INSERT INTO jobs (kind, about, run_at) VALUES (:kind, :about, now() + make_interval(secs => :delay))
                ON CONFLICT (kind, about) DO NOTHING""",
                Map.of("kind", kind.wire(), "about", about, "delay", delay.toSeconds())) == 1;
    }

    @Override
    public List<Job> claim(JobKind kind, int most) {
        return jdbc.query("""
                UPDATE jobs
                SET status = 'running', attempts = attempts + 1, run_at = now() + make_interval(secs => :lease)
                WHERE id IN (
                    SELECT id FROM jobs
                    WHERE kind = :kind AND status IN ('waiting', 'running') AND run_at <= now()
                    ORDER BY run_at
                    LIMIT :most
                    FOR UPDATE SKIP LOCKED)
                RETURNING id, about, attempts""",
                Map.of("kind", kind.wire(), "most", most, "lease", LEASE.toSeconds()),
                (rs, rowNum) -> new Job(rs.getLong("id"), kind, rs.getString("about"), rs.getInt("attempts")));
    }

    @Override
    public void done(Job job) {
        jdbc.update("UPDATE jobs SET status = 'done', finished_at = now(), last_error = NULL" + OURS,
                Map.of("id", job.id(), "attempts", job.attempts()));
    }

    @Override
    public void failed(Job job, String error, Duration pause) {
        if (pause == null) {
            jdbc.update("UPDATE jobs SET status = 'failed', finished_at = now(), last_error = :error" + OURS,
                    Map.of("id", job.id(), "attempts", job.attempts(), "error", error));
        } else {
            jdbc.update("UPDATE jobs SET status = 'waiting', last_error = :error, "
                            + "run_at = now() + make_interval(secs => :pause)" + OURS,
                    Map.of("id", job.id(), "attempts", job.attempts(), "error", error, "pause", pause.toSeconds()));
        }
    }

    @Override
    public void extend(Job job) {
        jdbc.update("UPDATE jobs SET run_at = now() + make_interval(secs => :lease)" + OURS,
                Map.of("id", job.id(), "attempts", job.attempts(), "lease", LEASE.toSeconds()));
    }
}
```

`jobs/InMemoryJobsStore.java`, for the tests:

```java
package com.mamaput.mamaput.jobs;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryJobsStore implements JobsStore {

    private static class Row {
        Job job;
        String status = "waiting";
        Instant runAt;
    }

    private final List<Row> rows = new ArrayList<>();
    private final Clock clock;

    public InMemoryJobsStore(Clock clock) {
        this.clock = clock;
    }

    @Override
    public synchronized boolean add(JobKind kind, String about, Duration delay) {
        if (rows.stream().anyMatch(row -> row.job.kind() == kind && row.job.about().equals(about))) {
            return false;
        }
        Row row = new Row();
        row.job = new Job(rows.size() + 1, kind, about, 0);
        row.runAt = clock.instant().plus(delay);
        rows.add(row);
        return true;
    }

    @Override
    public synchronized List<Job> claim(JobKind kind, int most) {
        List<Job> claimed = new ArrayList<>();
        for (Row row : rows) {
            boolean open = row.status.equals("waiting") || row.status.equals("running");
            if (claimed.size() < most && open && row.job.kind() == kind && !row.runAt.isAfter(clock.instant())) {
                row.job = new Job(row.job.id(), kind, row.job.about(), row.job.attempts() + 1);
                row.status = "running";
                row.runAt = clock.instant().plus(LEASE);
                claimed.add(row.job);
            }
        }
        return claimed;
    }

    @Override
    public void done(Job job) {
        change(job, "done", Duration.ZERO);
    }

    @Override
    public void failed(Job job, String error, Duration pause) {
        change(job, pause == null ? "failed" : "waiting", pause == null ? Duration.ZERO : pause);
    }

    @Override
    public void extend(Job job) {
        change(job, "running", LEASE);
    }

    private synchronized void change(Job job, String status, Duration untilRun) {
        for (Row row : rows) {
            if (row.job.equals(job) && row.status.equals("running")) {   // equal only with the same attempts
                row.status = status;
                row.runAt = clock.instant().plus(untilRun);
            }
        }
    }

    /** For tests: waiting, running, done or failed. */
    synchronized String statusOf(long id) {
        return rows.get((int) id - 1).status;
    }
}
```

A job only carries an id, and not Ada's name and address. Say she corrects her email while the job waits. The worker looks it up when it does the work, and finds the new one.

## Step 4: the receipt, written down with the payment
<!-- bite: a17cdc38-9e3c-47cf-8548-25dab87addf2 -->

Give `PaymentsService` a `JobsStore` in its constructor. Then change the end of the transaction in `settle`:

```java
            if (!orders.markPaid(payment.orderId(), payment.amountKobo() / 100)) {
                return Outcome.NEEDS_A_PERSON;
            }
            jobs.add(JobKind.SEND_RECEIPT, String.valueOf(payment.id()), Duration.ZERO);
            return Outcome.PAID;
```

`Payment` gets a last field, `boolean receiptSent`. In `PgPaymentsRepository`:

```java
    private static final String COLUMNS = "id, order_id, reference, amount_kobo, status, "
            + "receipt_sent_at IS NOT NULL AS receipt_sent";
```

In `toPayment`, read it with `rs.getBoolean("receipt_sent")`. `PaymentsRepository` gets `findById` and `markReceiptSent`:

```java
    @Override
    public Optional<Payment> findById(long id) {
        return jdbc.query("SELECT " + COLUMNS + " FROM payments WHERE id = :id",
                Map.of("id", id), (rs, rowNum) -> toPayment(rs)).stream().findFirst();
    }

    @Override
    public void markReceiptSent(long id) {
        jdbc.update("UPDATE payments SET receipt_sent_at = now() WHERE id = :id", Map.of("id", id));
    }
```

Write the same two for the in-memory twin.

## Seeing the receipt job
<!-- bite: dfb4d9fd-1215-42a5-9934-1e2fcc85438c -->

![One transaction does three things: the payment becomes succeeded, the order gets paid_at, and the job send-receipt is written down. If any of them fails, none of them is saved. A second webhook finds the payment succeeded and adds nothing.](../../../images/sb7-receipt-tx.svg)

## Step 5: handlers
<!-- bite: ad66fb88-385f-42a5-9934-1e2fcc85438c -->

`jobs/JobHandler.java`:

```java
package com.mamaput.mamaput.jobs;

/** Knows how to do one kind of job. Every job may run twice, so ask what happens then. */
public interface JobHandler {

    JobKind kind();

    /** Throwing means: it didn't work, try again later. */
    void run(String about);
}
```

We don't have a real email service yet. `shared/Mailer.java`, and a version that only prints:

```java
package com.mamaput.mamaput.shared;

public interface Mailer {

    void send(String to, String subject, String text);
}
```

```java
package com.mamaput.mamaput.shared;

import org.springframework.stereotype.Component;

/** For your own computer: prints the email instead of sending it. */
@Component
public class ConsoleMailer implements Mailer {

    @Override
    public void send(String to, String subject, String text) {
        System.out.println("EMAIL to " + to + " | " + subject + " | " + text);
    }
}
```

It prints Ada's email address, so it's only for your own computer. In a real log, that would be a leak.

`payments/ReceiptJob.java`:

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersRepository;
import com.mamaput.mamaput.shared.Mailer;
import org.springframework.stereotype.Component;

@Component
public class ReceiptJob implements JobHandler {

    private final PaymentsRepository payments;
    private final OrdersRepository orders;
    private final UsersRepository users;
    private final Mailer mailer;

    public ReceiptJob(PaymentsRepository payments, OrdersRepository orders, UsersRepository users, Mailer mailer) {
        this.payments = payments;
        this.orders = orders;
        this.users = users;
        this.mailer = mailer;
    }

    @Override
    public JobKind kind() {
        return JobKind.SEND_RECEIPT;
    }

    @Override
    public void run(String paymentId) {
        Payment payment = payments.findById(Long.parseLong(paymentId)).orElseThrow();
        Order order = orders.findById(payment.orderId()).orElseThrow();
        if (payment.receiptSent() || order.customerId() == null) {
            return;
        }
        User customer = users.findById(order.customerId()).orElseThrow();
        mailer.send(customer.email(), "Your receipt for order " + order.id(),
                "Thank you, " + customer.name() + "! We got ₦" + "%,d".formatted(payment.amountKobo() / 100) + ".");
        payments.markReceiptSent(payment.id());   // only after sending: two receipts are better than none
    }
}
```

**Send first, or write "sent" first?** We can't do both in one step, because an email can't be rolled back. If we send first and die, Ada gets two receipts. If we write first and die, she gets none. Two is better.

The webhook sender becomes a handler too. Delete `WebhookSender` and its test. `webhooks/WebhookJob.java`:

```java
package com.mamaput.mamaput.webhooks;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.shared.Signatures;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

@Component
public class WebhookJob implements JobHandler {

    private final WebhookDeliveries deliveries;
    private final RestClient partner;
    private final Clock clock;
    private final String secret;

    public WebhookJob(WebhookDeliveries deliveries, RestClient partnerRestClient, Clock clock,
                      @Value("${mama.put.okada-secret}") String secret) {
        if (secret.isBlank()) {
            throw new IllegalStateException("OKADA_WEBHOOK_SECRET must be set");
        }
        this.deliveries = deliveries;
        this.partner = partnerRestClient;
        this.clock = clock;
        this.secret = secret;
    }

    @Override
    public JobKind kind() {
        return JobKind.SEND_WEBHOOK;
    }

    @Override
    public void run(String deliveryId) {
        Delivery delivery = deliveries.findById(UUID.fromString(deliveryId)).orElseThrow();
        if (delivery.delivered()) {
            return;
        }
        long now = clock.instant().getEpochSecond();
        byte[] signed = (now + "." + delivery.body()).getBytes(StandardCharsets.UTF_8);
        HttpStatusCode status = partner.post()
                .uri(delivery.url())
                .contentType(MediaType.APPLICATION_JSON)
                .header("MamaPut-Signature", "t=" + now + ",v1=" + Signatures.sign("HmacSHA256", secret, signed))
                .body(delivery.body().getBytes(StandardCharsets.UTF_8))   // the same bytes that we signed
                .retrieve()
                .toBodilessEntity()   // throws on 4xx, on 5xx, and when nobody answers
                .getStatusCode();
        if (!status.is2xxSuccessful()) {
            throw new IllegalStateException("they answered " + status.value());   // a redirect is no thanks
        }
        deliveries.markDelivered(delivery.id());
    }
}
```

It's much shorter now. Waiting, trying again and giving up are the worker's business.

`Delivery` only holds the message now, and `WebhookDeliveries` only keeps it:

```java
package com.mamaput.mamaput.webhooks;

import java.util.UUID;

/** One webhook that a partner should get. */
public record Delivery(UUID id, String url, String body, boolean delivered) {
}
```

```java
package com.mamaput.mamaput.webhooks;

import java.util.Optional;
import java.util.UUID;

public interface WebhookDeliveries {

    void add(UUID id, String url, String body);

    Optional<Delivery> findById(UUID id);

    void markDelivered(UUID id);
}
```

```java
package com.mamaput.mamaput.webhooks;

import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgWebhookDeliveries implements WebhookDeliveries {

    private final NamedParameterJdbcTemplate jdbc;

    public PgWebhookDeliveries(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public void add(UUID id, String url, String body) {
        jdbc.update("INSERT INTO webhook_deliveries (id, url, body) VALUES (:id, :url, :body)",
                Map.of("id", id, "url", url, "body", body));
    }

    @Override
    public Optional<Delivery> findById(UUID id) {
        return jdbc.query("SELECT url, body, delivered_at IS NOT NULL AS delivered FROM webhook_deliveries WHERE id = :id",
                Map.of("id", id),
                (rs, rowNum) -> new Delivery(id, rs.getString("url"), rs.getString("body"), rs.getBoolean("delivered")))
                .stream().findFirst();
    }

    @Override
    public void markDelivered(UUID id) {
        jdbc.update("UPDATE webhook_deliveries SET delivered_at = now() WHERE id = :id", Map.of("id", id));
    }
}
```

```java
package com.mamaput.mamaput.webhooks;

import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryWebhookDeliveries implements WebhookDeliveries {

    private final Map<UUID, Delivery> deliveries = new ConcurrentHashMap<>();

    @Override
    public void add(UUID id, String url, String body) {
        deliveries.put(id, new Delivery(id, url, body, false));
    }

    @Override
    public Optional<Delivery> findById(UUID id) {
        return Optional.ofNullable(deliveries.get(id));
    }

    @Override
    public void markDelivered(UUID id) {
        deliveries.computeIfPresent(id, (same, old) -> new Delivery(id, old.url(), old.body(), true));
    }
}
```

`PartnerWebhooks` gets a `JobsStore` too. After `deliveries.add(...)`, it writes the job down:

```java
        jobs.add(JobKind.SEND_WEBHOOK, id.toString(), Duration.ZERO);
```

Take `@EnableScheduling` out of `WebhooksConfig`. The app that serves customers doesn't need a timer any more. In the settings, `webhook-pause` goes, and this one comes:

```properties
mama.put.job-pause=${JOB_PAUSE:1s}
```

## Step 6: the worker
<!-- bite: 25fafda6-e110-44c8-a355-5aa917f2a035 -->

The worker is the same jar, started with one more profile. That way it knows all our classes, and we only build one thing.

`application-worker.properties`. It must not use port 8080, because the app has it. And nobody from outside should talk to it:

```properties
server.port=${WORKER_PORT:8081}
server.address=127.0.0.1
```

`jobs/WorkerConfig.java` switches the timers on, but only here:

```java
package com.mamaput.mamaput.jobs;

import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.scheduling.annotation.EnableScheduling;

@Configuration
@Profile("worker")
@EnableScheduling
public class WorkerConfig {
}
```

`jobs/Worker.java`:

```java
package com.mamaput.mamaput.jobs;

import com.mamaput.mamaput.shared.Backoff;
import jakarta.annotation.PreDestroy;
import java.time.Duration;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Semaphore;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.TimeUnit;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Profile;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component
@Profile("worker")
public class Worker {

    private static final Logger LOG = LoggerFactory.getLogger(Worker.class);

    private final JobsStore store;
    private final List<JobHandler> handlers;
    private final Map<JobKind, Semaphore> places = new EnumMap<>(JobKind.class);
    private final Set<Job> inHand = ConcurrentHashMap.newKeySet();
    private final ExecutorService threads = Executors.newVirtualThreadPerTaskExecutor();
    private volatile boolean stopping;

    public Worker(JobsStore store, List<JobHandler> handlers) {
        this.store = store;
        this.handlers = handlers;
        handlers.forEach(handler -> places.put(handler.kind(), new Semaphore(handler.kind().atOnce())));
    }

    /** Once a second: take as many jobs as we have free places, and not one more. */
    @Scheduled(fixedDelayString = "${mama.put.job-pause}")
    public void takeJobs() {
        for (JobHandler handler : handlers) {
            Semaphore free = places.get(handler.kind());
            int room = stopping ? 0 : free.drainPermits();
            int taken = 0;
            try {
                for (Job job : room == 0 ? List.<Job>of() : store.claim(handler.kind(), room)) {
                    taken++;
                    inHand.add(job);
                    threads.submit(() -> {
                        try {
                            run(handler, job);
                        } finally {
                            inHand.remove(job);
                            free.release();
                        }
                    });
                }
            } finally {
                free.release(room - taken);   // the places we didn't need
            }
        }
    }

    void run(JobHandler handler, Job job) {
        String name = job.kind().wire() + " " + job.about();
        try {
            if (job.attempts() > job.kind().mostTries()) {
                throw new IllegalStateException("the worker died every time");
            }
            handler.run(job.about());
            store.done(job);
            LOG.info("{}: done", name);
        } catch (Exception ex) {
            boolean giveUp = job.attempts() >= job.kind().mostTries();
            Duration pause = giveUp ? null
                    : Backoff.pause(job.attempts(), ThreadLocalRandom.current().nextDouble());
            store.failed(job, ex.toString(), pause);
            if (giveUp) {
                LOG.error("{}: GIVEN UP after {} tries, {}", name, job.attempts(), ex.getClass().getSimpleName());
            } else {
                LOG.warn("{}: failed, {}, again in {} s", name, ex.getClass().getSimpleName(), pause.toSeconds());
            }
        }
    }

    @Scheduled(fixedRate = 20_000)
    public void keepOurJobs() {
        inHand.forEach(store::extend);
    }

    /** Spring calls this when the program is asked to stop: no new jobs, and half a minute to finish the old ones. */
    @PreDestroy
    public void stop() throws InterruptedException {
        stopping = true;
        threads.shutdown();
        LOG.info("stopping, {} jobs in hand", inHand.size());
        if (!threads.awaitTermination(30, TimeUnit.SECONDS)) {
            LOG.warn("not finished in time: {}", inHand);
        }
    }
}
```

## Step 6: reading the worker
<!-- bite: 53f3d514-5af0-4f94-904e-28a210f2cf75 -->

**Places.** A `Semaphore` is a bowl with tokens. Each kind has its own bowl: five for receipts, ten for webhooks. No token, no job. So a slow partner can fill the webhook places, and receipts still go out.

**Only what fits.** `drainPermits` takes all free tokens, and we ask for exactly that many jobs. If we took more, they'd wait in our hand while their minute runs out, and another worker would do them a second time.

**Heartbeat.** `keepOurJobs` runs every 20 seconds and gives each job in hand a new minute. So a job may take an hour, and still nobody steals it. When the worker dies, the heartbeats stop, and a minute later the job is free.

**A job that kills.** Some jobs are so bad that the whole program dies. Then nobody writes "failed". But the try was counted when we took it. When it comes back too often, the worker gives up without touching it.

**Stopping.** When you press Ctrl+C or put a new version live, Spring calls `stop`. The worker takes nothing new, and has half a minute to finish what it holds.

**Whose job is it?** In `PgJobsStore` there's a text called `OURS`: `status = 'running' AND attempts = :attempts`.

Imagine worker A takes a job, as try number 1. Then A's computer hangs for two minutes. The lease runs out, and worker B takes the job as try number 2. Now A wakes up and says "done!" But B is still in the middle of it.

With `OURS`, A's message changes nothing, because the row says 2 and A says 1. Only the worker with the latest number may speak about a job.

## Seeing the two programs
<!-- bite: f93ec66c-ce86-490e-b0a6-500c4521ed68 -->

![Two programs share one PostgreSQL. The app answers customers and writes jobs. The worker takes jobs that are due, does them, and marks them done. It renews its lease every 20 seconds. If it dies, the lease runs out after a minute and another worker takes the job.](../../../images/sb7-two-programs.svg)

## Step 7: the tests
<!-- bite: 70175f8e-19d4-4121-bbbd-e7eee764d0ce -->

`shared/FakeClock.java` in the test folder, a clock that we move ourselves:

```java
package com.mamaput.mamaput.shared;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;

/** A clock that stands still until a test moves it. */
public class FakeClock extends Clock {

    private Instant now = Instant.parse("2026-01-01T12:00:00Z");

    public void forward(Duration time) {
        now = now.plus(time);
    }

    @Override
    public Instant instant() {
        return now;
    }

    @Override
    public ZoneId getZone() {
        return ZoneOffset.UTC;
    }

    @Override
    public Clock withZone(ZoneId zone) {
        return this;
    }
}
```

The worker with the store in memory, `jobs/WorkerTest.java`:

```java
package com.mamaput.mamaput.jobs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.shared.FakeClock;
import java.time.Duration;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Consumer;
import org.junit.jupiter.api.Test;

class WorkerTest {

    private static final JobKind KIND = JobKind.SEND_RECEIPT;   // five at once, five tries

    private final FakeClock clock = new FakeClock();
    private final InMemoryJobsStore store = new InMemoryJobsStore(clock);

    private static JobHandler handler(Consumer<String> work) {
        return new JobHandler() {
            @Override
            public JobKind kind() {
                return KIND;
            }

            @Override
            public void run(String about) {
                work.accept(about);
            }
        };
    }

    @Test
    void aJobThatNeverWorksIsTriedFiveTimes() {
        AtomicInteger tries = new AtomicInteger();
        JobHandler broken = handler(about -> {
            tries.incrementAndGet();
            throw new IllegalStateException("no mail today");
        });
        Worker worker = new Worker(store, List.of(broken));
        store.add(KIND, "17", Duration.ZERO);
        for (int hour = 0; hour < 10; hour++) {
            store.claim(KIND, 1).forEach(job -> worker.run(broken, job));
            assertTrue(store.claim(KIND, 1).isEmpty());   // it has to wait first
            clock.forward(Duration.ofHours(1));
        }
        assertEquals(5, tries.get());
        assertEquals("failed", store.statusOf(1));
    }

    @Test
    void aJobThatKillsTheWorkerIsGivenUpToo() {
        store.add(KIND, "17", Duration.ZERO);
        for (int i = 0; i < 5; i++) {
            assertEquals(1, store.claim(KIND, 1).size());   // and then the computer goes dark
            clock.forward(JobsStore.LEASE);
        }
        JobHandler never = handler(about -> {
            throw new AssertionError("it must not run a sixth time");
        });
        store.claim(KIND, 1).forEach(job -> new Worker(store, List.of(never)).run(never, job));
        assertEquals("failed", store.statusOf(1));
    }

    @Test
    void takesOnlyWhatItCanDoNowAndFinishesItBeforeStopping() throws Exception {
        CountDownLatch started = new CountDownLatch(5);
        CountDownLatch goOn = new CountDownLatch(1);
        Worker worker = new Worker(store, List.of(handler(about -> {
            started.countDown();
            try {
                goOn.await();
            } catch (InterruptedException ex) {
                throw new IllegalStateException(ex);
            }
        })));
        for (int i = 0; i < 8; i++) {
            store.add(KIND, "payment " + i, Duration.ZERO);
        }
        worker.takeJobs();
        worker.takeJobs();   // all five places are full
        started.await();
        assertEquals(3, store.claim(KIND, 100).size());   // the others are free for another worker
        Thread stopping = Thread.ofVirtual().start(() -> {
            try {
                worker.stop();
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
        });
        goOn.countDown();
        stopping.join();
        for (int id = 1; id <= 5; id++) {
            assertEquals("done", store.statusOf(id));
        }
    }
}
```

The queue on the real database, `jobs/JobsStoreTest.java`:

```java
package com.mamaput.mamaput.jobs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.stream.Stream;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

@SpringBootTest
@ActiveProfiles("postgres")
class JobsStoreTest {

    private static final JobKind KIND = JobKind.SEND_RECEIPT;

    @Autowired
    JobsStore store;

    @Autowired
    JdbcTemplate jdbc;

    @BeforeEach
    void emptyQueue() {
        jdbc.update("DELETE FROM jobs");
    }

    private Job claimOne() {
        List<Job> jobs = store.claim(KIND, 1);
        assertEquals(1, jobs.size());
        return jobs.get(0);
    }

    private String status() {
        return jdbc.queryForObject("SELECT status FROM jobs", String.class);
    }

    @Test
    void theSameJobIsWrittenDownOnce() {
        assertTrue(store.add(KIND, "17", Duration.ZERO));
        assertFalse(store.add(KIND, "17", Duration.ZERO));
        store.done(claimOne());
        assertFalse(store.add(KIND, "17", Duration.ZERO));   // not even after it's done
        assertTrue(store.claim(KIND, 1).isEmpty());
    }

    @Test
    void aSlowWorkerCannotSpoilTheJobOfTheNextOne() {
        store.add(KIND, "17", Duration.ZERO);
        Job slow = claimOne();
        assertTrue(store.claim(KIND, 1).isEmpty());
        jdbc.update("UPDATE jobs SET run_at = now()");   // its minute is over
        Job next = claimOne();
        assertEquals(2, next.attempts());
        store.done(slow);
        store.failed(slow, "too late", null);
        assertEquals("running", status());
        store.done(next);
        assertEquals("done", status());
    }

    @Test
    void aBusyWorkerKeepsItsJob() {
        store.add(KIND, "17", Duration.ZERO);
        Job job = claimOne();
        jdbc.update("UPDATE jobs SET run_at = now()");
        store.extend(job);
        assertTrue(store.claim(KIND, 1).isEmpty());
    }

    @Test
    void fourWorkersNeverTakeTheSameJob() throws Exception {
        for (int i = 0; i < 100; i++) {
            store.add(KIND, "payment " + i, Duration.ZERO);
        }
        List<Future<List<Long>>> workers = new ArrayList<>();
        try (var threads = Executors.newFixedThreadPool(4)) {
            for (int i = 0; i < 4; i++) {
                workers.add(threads.submit(() -> Stream.generate(() -> store.claim(KIND, 3))
                        .takeWhile(jobs -> !jobs.isEmpty()).flatMap(List::stream).map(Job::id).toList()));
            }
        }
        List<Long> taken = new ArrayList<>();
        for (Future<List<Long>> worker : workers) {
            taken.addAll(worker.get());
        }
        assertEquals(100, taken.size());
        assertEquals(100, taken.stream().distinct().count());
    }
}
```

Payment and receipt together, `payments/ReceiptTest.java`:

```java
package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.contains;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.jobs.JobsStore;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import com.mamaput.mamaput.shared.Mailer;
import java.util.UUID;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;

@SpringBootTest
@ActiveProfiles("postgres")
class ReceiptTest {

    private static final SeenPayment PAID = new SeenPayment("success", 200_000, "NGN");

    @Autowired
    PaymentsService service;

    @Autowired
    PaymentsRepository payments;

    @Autowired
    OrdersService orders;

    @Autowired
    ReceiptJob receiptJob;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    @MockitoBean
    Mailer mailer;

    @MockitoSpyBean
    JobsStore jobs;

    AuthUser ada;
    long dishId;
    Order order;
    Payment payment;

    @BeforeEach
    void adaStartsToPay() {
        ada = testUsers.add(Role.CUSTOMER);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Receipt test rice', 1000, 10) RETURNING id", Long.class);
        order = orders.place(ada, new PlaceOrder(dishId, 2), UUID.randomUUID().toString());
        payment = payments.create(order.id(), "mp-" + UUID.randomUUID(), 200_000);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM payments WHERE order_id = ?", order.id());
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private int receiptJobs() {
        return jdbc.queryForObject("SELECT count(*) FROM jobs WHERE kind = 'send-receipt' AND about = ?",
                Integer.class, String.valueOf(payment.id()));
    }

    @Test
    void threeWebhooksMakeOneReceipt() {
        for (int i = 0; i < 3; i++) {
            service.settle(payment.reference(), PAID);
        }
        assertEquals(1, receiptJobs());
        receiptJob.run(String.valueOf(payment.id()));
        receiptJob.run(String.valueOf(payment.id()));
        verify(mailer, times(1)).send(anyString(), anyString(), contains("₦2,000"));
    }

    @Test
    void paidAndReceiptComeTogetherOrNotAtAll() {
        doThrow(new IllegalStateException("crash")).when(jobs).add(any(), any(), any());
        assertThrows(IllegalStateException.class, () -> service.settle(payment.reference(), PAID));
        assertNull(orders.get(ada, order.id()).paidAt());
        assertEquals("started", payments.findById(payment.id()).orElseThrow().status());
    }

    @Test
    void noMailMeansNotSent() {
        service.settle(payment.reference(), PAID);
        doThrow(new IllegalStateException("mail is down")).when(mailer).send(any(), any(), any());
        assertThrows(IllegalStateException.class, () -> receiptJob.run(String.valueOf(payment.id())));
        assertEquals(false, payments.findById(payment.id()).orElseThrow().receiptSent());
    }
}
```

And the webhook handler, `webhooks/WebhookJobTest.java`:

```java
package com.mamaput.mamaput.webhooks;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.content;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.header;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withStatus;

import com.mamaput.mamaput.shared.FakeClock;
import com.mamaput.mamaput.shared.Signatures;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;

class WebhookJobTest {

    private static final String URL = "https://okada.test/hooks";
    private static final String BODY = "{\"event\":\"order.ready\"}";

    private final FakeClock clock = new FakeClock();
    private final InMemoryWebhookDeliveries deliveries = new InMemoryWebhookDeliveries();
    private final RestClient.Builder builder = RestClient.builder();
    private final MockRestServiceServer okada = MockRestServiceServer.bindTo(builder).build();
    private final WebhookJob job = new WebhookJob(deliveries, builder.build(), clock, "a-test-secret");

    /** What Okada must see now: the same body, signed with this moment. */
    private void expectOneTry(HttpStatus answer) {
        okada.reset();
        long now = clock.instant().getEpochSecond();
        String seal = Signatures.sign("HmacSHA256", "a-test-secret", (now + "." + BODY).getBytes(StandardCharsets.UTF_8));
        okada.expect(requestTo(URL)).andExpect(content().string(BODY))
                .andExpect(header("MamaPut-Signature", "t=" + now + ",v1=" + seal))
                .andRespond(withStatus(answer));
    }

    @Test
    void onlyAThankYouCounts() {
        UUID id = UUID.randomUUID();
        deliveries.add(id, URL, BODY);
        for (HttpStatus answer : new HttpStatus[]{HttpStatus.INTERNAL_SERVER_ERROR, HttpStatus.FOUND}) {
            expectOneTry(answer);
            assertThrows(RuntimeException.class, () -> job.run(id.toString()));
            assertFalse(deliveries.findById(id).orElseThrow().delivered());
        }
        expectOneTry(HttpStatus.OK);
        job.run(id.toString());
        job.run(id.toString());   // a job may run twice, but only one request was allowed
        okada.verify();
        assertTrue(deliveries.findById(id).orElseThrow().delivered());
    }
}
```

`OrderReadyWebhookTest` loses `fourSendersNeverTakeTheSameOne`, because `JobsStoreTest` does that now. Its other test counts the jobs too:

```java
        assertEquals(1, jdbc.queryForObject("SELECT count(*) FROM jobs JOIN webhook_deliveries d ON d.id::text = about "
                + "WHERE kind = 'send-webhook'", Integer.class));
```

Take `webhook-pause` out of the test settings. There are still 42 routes.

## Trying it
<!-- bite: 9dbac7a7-23f0-43c1-937e-7cac8ced6fc0 -->

Start the fakes and the app as before. Then the worker, in one more terminal, with the same secrets:

```bash
./mvnw spring-boot:run -Dspring-boot.run.profiles=postgres,worker
```

Pay for an order. The worker's terminal shows:

```text
EMAIL to ada@example.com | Your receipt for order 1 | Thank you, Ada! We got ₦3,000.
… INFO … com.mamaput.mamaput.jobs.Worker : send-receipt 1: done
```

What we tried:

| What we did | What happened |
|---|---|
| four payments and one webhook, with no worker | five jobs, all `waiting` |
| then started the worker | all five `done`, each on its first try |
| asked it to stop while Okada took 4 seconds to answer | `stopping, 1 jobs in hand`, then `done`. It took 3.5 seconds |
| killed it with `kill -9` in the middle of a webhook | the job said `running` |
| then started another worker | after 63 seconds it did the job, as try 2. Okada said `I know … already` |

Look at the last line. The first worker had sent the webhook, but couldn't write it down. So it went out twice, and the `id` saved us from a second motorbike. That's "at least once" in real life.

## The Java in this lesson
<!-- bite: 6e096329-1987-49d7-a0c4-ffb8ac90d63b -->

1. **`Semaphore`**: Counts free places. `release()` puts one back.
2. **`volatile`**: One thread changes `stopping`, and all the others see it at once.
3. **`Executors.newVirtualThreadPerTaskExecutor()`**: Every job gets its own light thread.
4. **`@Profile("worker")`**: This class only exists if the program was started with that profile.
5. **`List<JobHandler>` in a constructor**: Spring gives us every handler there is. A new kind of job needs no change in `Worker`.
6. **An `enum` with values**: Each `JobKind` carries its name for the database and its two limits.

## Your project so far
<!-- bite: b4f5fb05-0a38-4461-b36d-c2e6eaa45cba -->

```text
mama-put/src/
├── main/
│   ├── java/com/mamaput/mamaput/
│   │   ├── jobs/                             ← NEW
│   │   │   ├── JobKind.java · Job.java · JobHandler.java
│   │   │   ├── JobsStore.java · PgJobsStore.java · InMemoryJobsStore.java
│   │   │   └── Worker.java · WorkerConfig.java
│   │   ├── payments/ReceiptJob.java          ← NEW
│   │   ├── webhooks/WebhookJob.java          ← instead of WebhookSender
│   │   └── shared/Mailer.java · ConsoleMailer.java   ← NEW
│   └── resources/
│       ├── application-worker.properties     ← NEW
│       └── db/migration/V014__jobs.sql       ← NEW
└── test/java/com/mamaput/mamaput/
    ├── jobs/WorkerTest.java · JobsStoreTest.java     ← NEW
    ├── payments/ReceiptTest.java · webhooks/WebhookJobTest.java   ← NEW
    └── shared/FakeClock.java                 ← NEW
```

## Common pitfalls
<!-- bite: bc8fbd18-a1e5-410a-be72-cf14cb243038 -->

1. **Writing the job down after the transaction.** One crash in between, and it never existed.
2. **Putting the whole order into the job.** By the time it runs, it's old.
3. **Thinking that every job runs once.** Ask of each handler: what if it runs twice?
4. **Taking more jobs than you can do.** They get old in your hand.
5. **Forgetting to start the worker.** Everything looks fine, and no email ever goes out. In part 2 we'll make that visible.
6. **Starting the worker without the `postgres` profile.** Then it has a queue of its own in memory, and that one is always empty.

## Check your understanding
<!-- bite: ec433ba5-f062-4122-b3f7-6480c5fe832c -->

Try each one before you open the answer.

1. <!-- q: open id="49538fb3" -->
   Why do we write the receipt job down inside the same transaction that marks the order as paid?

   <details><summary>Answer</summary>

   So there's never one without the other. If the app crashes, either both are saved, or neither is, and then Paystack's next webhook does both.

   </details>

2. <!-- q: mcq id="ecf655f2" -->
   A worker sends Ada's receipt and is killed before it can mark that. What happens?

   - [x] Another worker does the job again, and Ada may get two receipts
   - [ ] Nothing, every job runs exactly once
   - [ ] The receipt is lost
   - [ ] PostgreSQL takes the email back

   <details><summary>Answer</summary>

   An email can't be taken back, and the database can't know that it went out. We chose two over none.

   </details>

3. <!-- q: exact id="1329a9f3" answer="60" -->
   A worker is killed right after it took a job. How many seconds does it take at most until another worker may take it?

   <details><summary>Answer</summary>

   60. The lease is one minute, and a dead worker can't renew it.

   </details>

4. <!-- q: open id="d7bf672f" -->
   Why do we use a heartbeat, instead of simply giving each job a lease of one hour?

   <details><summary>Answer</summary>

   With one hour, the jobs of a dead worker would wait for up to an hour. With the heartbeat, a living worker keeps its job as long as it likes, and a dead one loses it after a minute.

   </details>

5. <!-- q: mcq id="a003cf2a" -->
   Why is the worker its own program, and not a part of the app that serves customers?

   - [x] Heavy or broken jobs can't slow down or stop the shop, and we can start more workers when we need them
   - [ ] Spring doesn't allow threads in a web app
   - [ ] `@Scheduled` only works in a second program
   - [ ] Two programs can't share a database

   <details><summary>Answer</summary>

   If a job eats all the memory, only the worker dies. Customers can still order.

   </details>

6. <!-- q: open id="befb57c2" -->
   Worker A hangs for two minutes in the middle of a job. Worker B takes the job over. Then A wakes up and calls `done(job)`. What happens in the database?

   <details><summary>Answer</summary>

   Nothing. A's job says try 1, and the row says try 2, so the `UPDATE` finds no row. Only B can finish it.

   </details>

## Practice
<!-- bite: b0c85442-28d0-4930-9714-a52c7ccf2d4e -->

1. Pay for two orders without a worker, and look into the table `jobs`. Then start a worker, and look again.
2. Put Okada on `slow`, mark an order as `ready`, and kill the worker with `kill -9` while it waits. Start a new one, and take the time until the job is done.
3. Add a kind of job that greets every new customer by email. Where do you write it down, so that nobody is forgotten? What happens if it runs twice?

**Done when** jobs wait patiently without a worker, a killed worker's job is done by the next one, and every new customer gets a greeting.

## Before moving on
<!-- bite: 2bf8f816-bd7b-4897-be18-38307a649028 -->

One table and one worker now do all the slow work, and a new kind of job is one small class.

So far every job starts because somebody did something. But who asks about payments whose webhook got lost? Nobody taps a button for that.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/042-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]]. Jobs for later, jobs for every hour, and a page that shows what's stuck.

## Related
<!-- bite: a505c8eb-2133-42ba-8f95-93ab51517489 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/040-payments-and-webhooks-3|Previous: Payments and Webhooks 3]]
- [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|Transactions and Isolation 2]]: why both are saved or neither

## About this lesson
<!-- bite: a222f51a-f2a7-4dcb-8a67-72d70237c0e9 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All tests pass. The app and the worker ran as two programs, and every line of the table under "Trying it" comes from that. The move of old webhooks into the new table was tried with one that was waiting and one that was delivered. No real email was sent. We broke it on purpose five times (a slow worker may finish another's job, no `SKIP LOCKED`, taking too many jobs, a killer job that comes back for ever, the receipt outside the transaction), and the tests noticed each one.
- **Level:** Advanced. Lesson 41, part 1 of 3 on background jobs, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers what belongs in a job, a queue in PostgreSQL, a worker as a second program, leases with a heartbeat, and stopping politely.
