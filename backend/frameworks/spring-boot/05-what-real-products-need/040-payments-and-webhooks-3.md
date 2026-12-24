---
id: 6690faf8-561a-4690-8787-a7e7aef535ad
---

# Payments and Webhooks 3: Sending Our Own Webhooks

**Sending a webhook means writing the event down first, then delivering it from a background loop that signs it, retries it with growing waits, and only marks it done when the receiver answers 2xx.**

## Before you start
<!-- bite: fb20d659-fc3d-4398-981e-6ad9840b9919 -->

You should have Paystack webhooks received and checked from [[backend/frameworks/spring-boot/05-what-real-products-need/039-payments-and-webhooks-2|Payments and Webhooks 2: Receiving Paystack's Webhook]].

After this lesson you will be able to:

1. Send our own signed webhooks to a delivery partner, with a timestamp and a stable event id, from a sender loop that claims work safely.
2. Retry failed deliveries with capped backoff plus jitter, and give up visibly after 15 attempts.
3. Test the sender both ways with fakes — a scripted partner and an in-memory delivery store — with no partner running.

## What sending a webhook means
<!-- bite: fea02d9f-9499-47b9-aa25-4a2ead9392f1 -->

Paystack tells us when Ada pays. Now we have news of our own: order 42 is ready for pickup. So how do we tell Okada Riders in a way they can trust, and what if their server is down? The receiver is another company's server; it will sometimes be down, slow, or gone. At-least-once delivery with an event id they can dedupe on is the whole contract.

This is part 3 of 3. We enqueue on `order.ready`, build the sender, claim work so two copies can't double-send, and test it with fakes. The jobs lessons that follow generalise this delivery into the app's job system — and here is the ordering, pinned now so it cannot drift later: **the delivery row owns attempts and backoff permanently; the general worker will own only the wakeup.** One retry owner per delivery, never two competing counters. Here the delivery gets its own loop so the mechanics are visible first.

## Where we stopped
<!-- bite: 33bf3437-3e3c-47d5-ab49-c3ce881727a5 -->

Payments and Webhooks 2 ended with orders paid but riders uninformed: Mama still phones Okada Riders when food is ready. They've given us a URL, `https://okada-riders.example/hooks/mama-put`, and we've agreed on a shared secret — one secret per subscriber, resolved by name, never stored beside the deliveries it signs.

## Step 1: writing it down first
<!-- bite: 240e5bc6-f326-4289-83c5-6805e811e823 -->

Sending a webhook is more than one `RestClient` call. Everything we needed from Paystack, Okada Riders needs from us:

1. **A signature**, so they know it's really from us.
2. **A timestamp in the signature**, so nobody can record one of our webhooks and replay it next week.
3. **An event id**, so they can ignore duplicates.
4. **Retries**, because their server will sometimes be down, and they're relying on at-least-once delivery.

When the order becomes ready, we don't call Okada Riders right there. We write the webhook into a deliveries table and move on. A separate sender picks it up.

Flyway's next number after V012 is V013: `src/main/resources/db/migration/V013__webhook_deliveries.sql`:

```sql
CREATE TABLE webhook_deliveries (
  id              uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  subscriber      text        NOT NULL,
  url             text        NOT NULL,
  event_type      text        NOT NULL,
  payload         jsonb       NOT NULL,
  attempts        integer     NOT NULL DEFAULT 0,
  next_attempt_at timestamptz NOT NULL DEFAULT now(),
  delivered_at    timestamptz,
  last_error      text,
  created_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX webhook_deliveries_due_idx
  ON webhook_deliveries (next_attempt_at)
  WHERE delivered_at IS NULL;
```

(The index has a `WHERE`, which makes it a **partial index**: it only holds rows that still need sending, so it stays small however many thousands have been delivered. The `subscriber` column is new in this subject against the siblings' single-partner tables: the secret is chosen by subscriber name at send time, so a second partner tomorrow is a second name and a second secret, not a schema change.)

The record and the store behind the usual pair — PostgreSQL on named binds, a synchronized in-memory twin driven by an injected `Clock` for tests:

```java
package com.mamaput.mamaput.webhooks;

import java.time.OffsetDateTime;
import java.util.UUID;

public record Delivery(UUID id, String subscriber, String url, String eventType,
                       String payloadJson, int attempts, OffsetDateTime nextAttemptAt,
                       OffsetDateTime deliveredAt, String lastError, OffsetDateTime createdAt) {
}
```

```java
package com.mamaput.mamaput.webhooks;

import java.time.OffsetDateTime;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;

public interface WebhookDeliveries {

    UUID enqueue(String subscriber, String url, String eventType, Map<String, Object> payload);

    Optional<Delivery> findById(UUID id);

    List<Delivery> claimDue(int limit);

    void markDelivered(UUID id);

    /** nextAttemptAt null parks the row far in the future: given up, kept for a person. */
    void markFailed(UUID id, String error, OffsetDateTime nextAttemptAt);

    List<UUID> undeliveredOlderThan(int minutes);
}
```

`claimDue` is where two copies of our app could trip over each other. Run two servers, and both sender loops wake every 5 seconds. Without care, both pick the same webhook and send it twice:

```java
package com.mamaput.mamaput.webhooks;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.sql.Timestamp;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgWebhookDeliveries implements WebhookDeliveries {

    static final OffsetDateTime PARKED_AT =
            OffsetDateTime.of(9999, 1, 1, 0, 0, 0, 0, ZoneOffset.UTC);

    private static final RowMapper<Delivery> ROW_MAPPER = (rs, rowNum) -> new Delivery(
            rs.getObject("id", UUID.class),
            rs.getString("subscriber"),
            rs.getString("url"),
            rs.getString("event_type"),
            rs.getString("payload"),
            rs.getInt("attempts"),
            rs.getObject("next_attempt_at", OffsetDateTime.class),
            rs.getObject("delivered_at", OffsetDateTime.class),
            rs.getString("last_error"),
            rs.getObject("created_at", OffsetDateTime.class));

    private final NamedParameterJdbcTemplate jdbc;
    private final ObjectMapper objectMapper;

    public PgWebhookDeliveries(NamedParameterJdbcTemplate jdbc, ObjectMapper objectMapper) {
        this.jdbc = jdbc;
        this.objectMapper = objectMapper;
    }

    @Override
    public UUID enqueue(String subscriber, String url, String eventType, Map<String, Object> payload) {
        try {
            return jdbc.queryForObject(
                    "INSERT INTO webhook_deliveries (subscriber, url, event_type, payload) "
                            + "VALUES (:subscriber, :url, :eventType, CAST(:payload AS jsonb)) RETURNING id",
                    Map.of("subscriber", subscriber, "url", url, "eventType", eventType,
                            "payload", objectMapper.writeValueAsString(payload)),
                    UUID.class);
        } catch (JsonProcessingException ex) {
            throw new IllegalStateException("webhook payload unserialisable", ex);
        }
    }

    @Override
    public Optional<Delivery> findById(UUID id) {
        List<Delivery> found = jdbc.query(
                "SELECT * FROM webhook_deliveries WHERE id = :id", Map.of("id", id), ROW_MAPPER);
        return found.isEmpty() ? Optional.empty() : Optional.of(found.get(0));
    }

    @Override
    public List<Delivery> claimDue(int limit) {
        return jdbc.query(
                "UPDATE webhook_deliveries "
                        + "SET attempts = attempts + 1, next_attempt_at = now() + interval '1 minute' "
                        + "WHERE id IN ("
                        + "  SELECT id FROM webhook_deliveries "
                        + "  WHERE delivered_at IS NULL AND next_attempt_at <= now() "
                        + "  ORDER BY next_attempt_at LIMIT :limit FOR UPDATE SKIP LOCKED"
                        + ") RETURNING *",
                Map.of("limit", limit), ROW_MAPPER);
    }

    @Override
    public void markDelivered(UUID id) {
        jdbc.update("UPDATE webhook_deliveries SET delivered_at = now() WHERE id = :id",
                Map.of("id", id));
    }

    @Override
    public void markFailed(UUID id, String error, OffsetDateTime nextAttemptAt) {
        jdbc.update(
                "UPDATE webhook_deliveries SET last_error = :error, next_attempt_at = :next "
                        + "WHERE id = :id",
                Map.of("id", id, "error", error, "next",
                        Timestamp.from(nextAttemptAt == null ? PARKED_AT.toInstant() : nextAttemptAt.toInstant())));
    }

    @Override
    public List<UUID> undeliveredOlderThan(int minutes) {
        return jdbc.queryForList(
                "SELECT id FROM webhook_deliveries "
                        + "WHERE delivered_at IS NULL AND next_attempt_at < :parked "
                        + "AND created_at < now() - make_interval(mins => :minutes) "
                        + "ORDER BY created_at",
                Map.of("minutes", minutes, "parked", Timestamp.from(PARKED_AT.toInstant())),
                UUID.class);
    }
}
```

Two things make the claim safe:

1. **`FOR UPDATE SKIP LOCKED`** locks the rows this sender picks, and tells any other sender looking at the same moment to skip locked rows instead of waiting for them. So two senders take different webhooks.
2. **Pushing `next_attempt_at` a minute forward** is a lease: "this is mine for a minute". If our server dies mid-send, the row isn't stuck forever. A minute later it's due again and someone else picks it up.

Note `PARKED_AT`: a given-up delivery is never due again, but stays in the table with its last error for a person to see. The siblings had to dodge a Postgres `'infinity'` timestamp their drivers could not read back; this subject writes the largest ordinary date, `9999-01-01`, which JDBC reads back as an ordinary `OffsetDateTime`. (`payload` is read with `getString` — the column is `jsonb`, and the text form is what the sender signs and posts, byte for byte; the cast-through-text habit is Idempotency 1's.)

The producer is the orders service's ready branch — the same place the kitchen rule landed last lesson, now also writing the delivery down. `OrdersService` gains the deliveries store, a `Clock`, and the partner URL by constructor injection (the hand-built tests from Testing 1 grow those arguments, with the in-memory twin and `Clock.systemUTC()`):

```java
    public Order changeStatus(AuthUser actor, long orderId, String status) {
        if (!policy.can(actor, Action.ORDER_UPDATE_STATUS)) {
            throw new NotAllowedException();
        }
        if ("ready".equals(status)) {
            Order current = ordersRepository.findById(orderId)
                    .orElseThrow(() -> new OrderNotFoundException(orderId));
            if (current.paidAt() == null) {
                throw new OrderNotPaidException();
            }
        }
        Order updated = ordersRepository.updateStatus(orderId, status)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        if ("ready".equals(status)) {
            deliveries.enqueue("okada-riders", deliveryUrl, "order.ready", Map.of(
                    "orderId", updated.id(),
                    "readyAt", OffsetDateTime.now(clock).toString(),
                    "quantity", updated.quantity(),
                    "dishId", updated.dishId()));
        }
        return updated;
    }
```

with `deliveryUrl` bound from `mama.put.okada-webhook-url` (default `https://okada-riders.example/hooks/mama-put`, environment-overridable like every other outside address in this subject).

Why write it down instead of sending at once? Three reasons. The cook's tap on "ready" doesn't wait for Okada Riders' server. If their server is down, the webhook isn't lost; it's sitting in a table. And a restart of our app loses nothing, because the queue is in Postgres, not in memory.

Notice what's **not** in the payload: Ada's name, email or phone. The rider needs to know an order is ready at Mama's; they don't need her details until a delivery is booked, and then through Okada Riders' own system. Send another company only what it needs. Everything you send, you can't take back.

(One honest gap, named plainly: the status change and the `enqueue` are two separate queries. If the app crashed exactly between them, the order would be ready and the webhook never written. The jobs arc's sweeper — two lessons on, in plain words — closes this gap for deliveries by re-checking Postgres truth, and doing it properly in one transaction is the outbox pattern for the services part of the course. Here, the gap is stated, not hidden.)

## Step 2: claiming work safely is the sender's front door
<!-- bite: 9ed5fe62-f76d-4a57-b690-046ae066c4ad -->

Already built above, in `claimDue` — repeated here as the sender's contract, because everything in Step 3 leans on it: due rows only (`delivered_at IS NULL AND next_attempt_at <= now()`), oldest first, locked against rival senders, leased one minute forward, `attempts` incremented at claim time so a crash mid-send still counts as an attempt. The retry arithmetic in the next step reads that incremented count, which is why "attempts" in every table below means "this claim included".

## Step 3: the sender loop — `@Scheduled` wakes it, the table owns the retry
<!-- bite: fc9ad446-1d35-4f5b-9c5a-0e0d4e0ab638 -->

Spring's honest version of a background loop is a `@Scheduled` method on a component — `@EnableScheduling` has been on the application class since the setup lessons, so no new wiring is needed, and no thread is started by hand. The tick does almost nothing: it calls `runOnce`, which claims and sends. Tests never start the scheduler; they call `runOnce` (or `send`) directly, which is why the loop body and the one-shot are separate methods — the same separation the siblings made with their loop threads.

The pure half first, because it is the part tests can hold exactly. `webhooks/Backoff.java` — no clock, no randomness inside; the caller supplies the uniform draw, so the schedule is a function a test can pin:

```java
package com.mamaput.mamaput.webhooks;

public final class Backoff {

    private Backoff() {
    }

    /** Wait after failed attempt n (1-based), before jitter: 30 s doubling, capped at 6 hours. */
    public static long baseSeconds(int attempts) {
        long base = 30;
        for (int i = 1; i < attempts; i++) {
            base = Math.min(base * 2, 6 * 3600);
        }
        return base;
    }

    /** Base plus up to 20 percent jitter. jitterUniform is drawn from [0, 1). */
    public static long delaySeconds(int attempts, double jitterUniform) {
        long base = baseSeconds(attempts);
        return base + (long) (base * 0.2 * jitterUniform);
    }
}
```

Now the sender. Its `RestClient` is a second bean of that type — which is why the constructor says `@Qualifier`: two beans of one type is exactly where name-based injection earns its explicit spelling:

```java
package com.mamaput.mamaput.webhooks;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.mamaput.mamaput.shared.Signatures;
import java.lang.System.Logger;
import java.lang.System.Logger.Level;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.OffsetDateTime;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Random;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

@Component
public class WebhookSender {

    public static final int MAX_ATTEMPTS = 15;

    private static final Logger LOGGER = System.getLogger(WebhookSender.class.getName());

    private final WebhookDeliveries deliveries;
    private final RestClient restClient;
    private final ObjectMapper objectMapper;
    private final Clock clock;
    private final String okadaSecret;
    private final Random random = new Random();

    public WebhookSender(WebhookDeliveries deliveries,
                         @Qualifier("partnerRestClient") RestClient partnerRestClient,
                         ObjectMapper objectMapper, Clock clock,
                         @Value("${mama.put.webhook-secret.okada-riders:}") String okadaSecret) {
        this.deliveries = deliveries;
        this.restClient = partnerRestClient;
        this.objectMapper = objectMapper;
        this.clock = clock;
        this.okadaSecret = okadaSecret;
    }

    private String secretFor(String subscriber) {
        return switch (subscriber) {
            case "okada-riders" -> okadaSecret;
            default -> throw new IllegalStateException("unknown webhook subscriber: " + subscriber);
        };
    }

    public void send(Delivery delivery) throws Exception {
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("id", delivery.id().toString());
        envelope.put("type", delivery.eventType());
        envelope.put("createdAt", delivery.createdAt().toString());
        envelope.put("data", objectMapper.readTree(delivery.payloadJson()));
        String body = objectMapper.writeValueAsString(envelope);

        long timestamp = clock.instant().getEpochSecond();
        String signature = Signatures.hmacHex("HmacSHA256", secretFor(delivery.subscriber()),
                (timestamp + "." + body).getBytes(StandardCharsets.UTF_8));

        var response = restClient.post()
                .uri(delivery.url())
                .contentType(MediaType.APPLICATION_JSON)
                .header("MamaPut-Event-Id", delivery.id().toString())
                .header("MamaPut-Signature", "t=" + timestamp + ",v1=" + signature)
                .body(body)
                .retrieve()
                .toBodilessEntity();
        if (!response.getStatusCode().is2xxSuccessful()) {
            throw new IllegalStateException("partner answered " + response.getStatusCode().value());
        }
    }

    public void runOnce() {
        for (Delivery delivery : deliveries.claimDue(10)) {
            try {
                send(delivery);
                deliveries.markDelivered(delivery.id());
            } catch (Exception ex) {
                boolean giveUp = delivery.attempts() >= MAX_ATTEMPTS;
                OffsetDateTime next = giveUp ? null
                        : OffsetDateTime.now(clock)
                                .plusSeconds(Backoff.delaySeconds(delivery.attempts(), random.nextDouble()));
                deliveries.markFailed(delivery.id(),
                        ex.getClass().getSimpleName() + ": " + ex.getMessage(), next);
                LOGGER.log(Level.WARNING, "webhook delivery {0} {1}, attempts={2}, error={3}",
                        delivery.id(), giveUp ? "gave up" : "failed, will retry",
                        delivery.attempts(), ex.getClass().getSimpleName());
            }
        }
    }

    @Scheduled(fixedDelay = 5000)
    public void tick() {
        try {
            runOnce();
        } catch (Exception ex) {
            LOGGER.log(Level.WARNING, "webhook sender crashed: {0}", ex.getClass().getSimpleName());
        }
    }
}
```

with its client bean in `webhooks/WebhooksConfig.java` — 5-second timeouts, no auth header (each delivery signs for itself), and the secret addressed by subscriber name in properties, from the environment:

```java
package com.mamaput.mamaput.webhooks;

import java.time.Duration;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.web.client.RestClient;

@Configuration
public class WebhooksConfig {

    @Bean
    RestClient partnerRestClient(RestClient.Builder builder) {
        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(Duration.ofSeconds(5));
        factory.setReadTimeout(Duration.ofSeconds(5));
        return builder.requestFactory(factory).build();
    }
}
```

```properties
mama.put.okada-webhook-url=${OKADA_WEBHOOK_URL:https://okada-riders.example/hooks/mama-put}
mama.put.webhook-secret.okada-riders=${OKADA_WEBHOOK_SECRET:}
```

One bean this subject has not needed until now: several components take a `java.time.Clock` (Security 1's bucket took one by constructor default; the sender, the planner and the stores take the bean). Boot supplies no `Clock` bean of its own, so the composition root states it once, in `shared/ClockConfig.java`:

```java
package com.mamaput.mamaput.shared;

import java.time.Clock;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class ClockConfig {

    @Bean
    Clock clock() {
        return Clock.systemUTC();
    }
}
```

Tests that need a held-still clock construct `MutableClock` directly and pass it in — the bean is production's one line, the seam is the constructor parameter.

A lot of small decisions, each one learned the hard way by someone:

1. **What gets signed is `timestamp.body`**, not just the body. The receiver checks the timestamp is recent, so a webhook recorded today is useless next week, even though its signature is real.
2. **`MamaPut-Event-Id`** is the delivery's id, the same on every retry. That's what lets Okada Riders skip duplicates.
3. **Only 2xx counts.** A redirect, a 404, a 500: all failures. The explicit `is2xxSuccessful()` check after `toBodilessEntity` is the honest spelling here — the client's default error handling already throws on 4xx and 5xx, and the check catches the 3xx a redirect-following factory might otherwise wave through. (Exactly which redirects this factory follows on the pinned line is a live-check item; the check makes the promise regardless.)
4. **A 5-second timeout** on the sender's own client. A slow partner mustn't hold up the queue.
5. **Backoff that grows**: 30 seconds, then 1 minute, 2, 4, … up to 6 hours between tries. If their server is down for an hour, hammering it every 5 seconds helps nobody, and may be part of why it's down.
6. **Jitter.** If 500 webhooks all failed at the same moment, without jitter they'd all retry at the same moment too, and knock the partner over again. A uniform draw up to 20 percent of the base wait spreads them out — and because the draw enters `Backoff.delaySeconds` as a parameter, the schedule itself stays a pure function a test can pin.
7. **Give up eventually**, and log it, so a person can look. Fifteen attempts, with the gaps capped at 6 hours: the base waits alone sum to 138,690 seconds, about a day and a half.
8. **No payload, no secret, in any log line.** The sender's log carries the delivery id, attempts and the exception's simple name — never the body, never the signature, never the secret. Security 2's rule, at the sender.

And the ordering pinned at the top of this lesson, now visible in code: this loop wakes every 5 seconds, claims, sends once, and records the outcome **on the delivery row**. When the general worker arrives, it will claim a wakeup job and call this same `send` — one attempt, recorded on the delivery row as here — and the `@Scheduled` tick above retires. The retry state never moves house.

**What Okada Riders does with it.**

They'll ask "how do we check your signature?", so write it down for them. This is roughly the code on *their* side, and it's a good way to check your own design:

```java
package com.mamaput.mamaput.webhooks;

import com.mamaput.mamaput.shared.Signatures;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.Map;
import java.util.stream.Collectors;
import java.util.Arrays;

public final class ReceiverCheck {

    private ReceiverCheck() {
    }

    public static boolean isFromMamaPut(byte[] rawBody, String header, String secret, Instant now) {
        Map<String, String> parts = Arrays.stream(header.split(","))
                .map(part -> part.split("=", 2))
                .collect(Collectors.toMap(part -> part[0], part -> part[1]));
        long timestamp;
        try {
            timestamp = Long.parseLong(parts.get("t"));
        } catch (RuntimeException ex) {
            return false;
        }
        if (Math.abs(now.getEpochSecond() - timestamp) > 5 * 60) {
            return false;   // older than 5 minutes: replay
        }
        String signed = timestamp + ".";
        byte[] message = (signed.getBytes(StandardCharsets.UTF_8));
        byte[] full = new byte[message.length + rawBody.length];
        System.arraycopy(message, 0, full, 0, message.length);
        System.arraycopy(rawBody, 0, full, message.length, rawBody.length);
        String expected = Signatures.hmacHex("HmacSHA256", secret, full);
        return Signatures.sameHex(expected, parts.getOrDefault("v1", ""));
    }
}
```

Then they check `MamaPut-Event-Id` against the ids they've already seen, answer 200 quickly, and do their work. It's everything we did for Paystack, from the other side. Good webhook design is just being the sender you'd want to receive from.

One more thing worth knowing. Here the URL comes from our own config. Some products let customers type in their own webhook URL. Then you must check it doesn't point inside your own network, or someone sets their URL to `http://169.254.169.254/` or `http://localhost:5432` and makes your server attack itself. That's called **SSRF** (server-side request forgery), and the Security lessons' ideas apply: treat the URL as hostile input.

## Worked example 1: the backoff schedule, with jitter pinned
<!-- bite: 9146cf2c-b4dc-445f-adf4-1417ab987fd3 -->

Feed `Backoff.delaySeconds(n, 0.5)` — jitter draw exactly one half, the midpoint — for the first five failed attempts, one operation at a time:

| Failed attempt $n$ | Base: doubling from 30 | Jitter: base × 0.2 × 0.5 | Wait |
|---|---|---|---|
| 1 | 30 | 30 × 0.2 × 0.5 = 3 | **33 s** |
| 2 | 60 | 60 × 0.2 × 0.5 = 6 | **66 s** |
| 3 | 120 | 120 × 0.2 × 0.5 = 12 | **132 s** |
| 4 | 240 | 240 × 0.2 × 0.5 = 24 | **264 s** |
| 5 | 480 | 480 × 0.2 × 0.5 = 48 | **528 s** |

The cap arrives at attempt 11: the base would be 30 × $2^{10}$ = 30,720 s, already past 21,600 s (6 hours), so attempts 11 to 15 all wait 6 hours plus up to 20 percent jitter — then the row parks at year 9999. In production the draw is `random.nextDouble()`, so real waits land anywhere in $[base, base \times 1.2)$; the batch diagram script asserts exactly that band for a seeded draw across all fifteen attempts, and asserts this table's midpoint row for row.

## Seeing the retry schedule
<!-- bite: e7ffbefb-1689-4d69-bdd8-85304b56db04 -->

What happens to one `order.ready` webhook, including when Okada Riders is down.

![The retry schedule for one webhook delivery: waits double from 30 seconds and are capped at 6 hours, each wait gains up to 20 percent jitter from a uniform draw, and after 15 failed attempts the delivery is parked far in the future with its last error kept for a person.](../../../images/sb7-backoff.svg)

## Worked example 2: down for an hour, then up
<!-- bite: 34c2913d-a4ea-49e4-9525-730480b5f6a0 -->

Okada Riders' server answers 500 for the first two sends of delivery `d-1`, then 200. The kitchen's tap already answered seconds ago; nothing the customer sees waits on any of this.

| Tick | Claim | Send | Row afterwards |
|---|---|---|---|
| t=0 | claims `d-1`, attempts becomes 1, lease to t+60 | signed `t.body`, event id `d-1` → 500 | `next_attempt_at` ≈ t+30 s plus jitter, last error kept |
| t≈35 s | claims again, attempts 2 | same event id, fresh timestamp → 500 | wait ≈ 60 s plus jitter |
| t≈100 s | claims again, attempts 3 | same event id → 200 | `delivered_at` set; never claimed again |

Three sends, one successful delivery, one event id throughout — which is what lets the partner dedupe if our ack-after-success moment is the one that gets lost. And had all fifteen failed, the row would sit parked at 9999-01-01 with fifteen attempts and the last error, findable by anyone who goes looking, claimed by no sender and no sweeper.

## Seeing a delivery retried
<!-- bite: ae6246d5-ad7a-4514-9eea-db4e02a88927 -->

What happens to one `order.ready` webhook, including when Okada Riders is down.

![Sending order.ready to Okada Riders: the ready branch writes a webhook_deliveries row first, the sender claims due rows with SKIP LOCKED and a one minute lease, signs timestamp.body with HMAC SHA256 and posts with a stable event id, a 2xx marks it delivered and anything else schedules the next try with backoff and jitter.](../../../images/sb7-delivery-retry.svg)

## Step 4: testing it
<!-- bite: 85a30f46-21d6-458b-ac12-691dbe4a5cb4 -->

Testing 1 and 2's tools cover all of this without Okada Riders running. The partner is a `MockRestServiceServer` bound to the sender's client, answering from a script; the store is the in-memory twin; the clock is Testing 1's `MutableClock`, so timestamps and retry times are exact. (One graduation, stated plainly: Testing 1 printed `MutableClock` nested inside `TokenBucketTest`, package-private to `shared/` — this test lives in `webhooks/`, so the class moves to its own public file, `shared/MutableClock.java`, unchanged inside. A test utility used from two packages stops being a nested class.)

```java
package com.mamaput.mamaput.webhooks;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.header;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withStatus;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.mamaput.mamaput.shared.MutableClock;
import com.mamaput.mamaput.shared.Signatures;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;

class WebhookSenderTest {

    @Test
    void aFailureSchedulesTheSameEventIdForRetry() throws Exception {
        MutableClock clock = new MutableClock(Instant.parse("2026-12-15T10:00:00Z"));
        InMemoryWebhookDeliveries deliveries = new InMemoryWebhookDeliveries(clock, new ObjectMapper());
        UUID id = deliveries.enqueue("okada-riders", "https://okada-riders.example/hooks/mama-put",
                "order.ready", Map.of("orderId", 42));

        RestClient restClient = RestClient.create();
        MockRestServiceServer server = MockRestServiceServer.createServer(restClient);
        String url = "https://okada-riders.example/hooks/mama-put";
        server.expect(requestTo(url))
                .andExpect(header("MamaPut-Event-Id", id.toString()))
                .andRespond(withStatus(HttpStatus.INTERNAL_SERVER_ERROR));

        WebhookSender sender = new WebhookSender(deliveries, restClient, new ObjectMapper(), clock, "test-secret");
        sender.runOnce();

        Delivery afterFailure = deliveries.findById(id).orElseThrow();
        assertEquals(1, afterFailure.attempts());
        long waitSeconds = afterFailure.nextAttemptAt().toEpochSecond() - clock.instant().getEpochSecond();
        assertTrue(waitSeconds >= 30 && waitSeconds <= 36, "wait was " + waitSeconds);

        clock.advanceSeconds(60);
        server.expect(requestTo(url))
                .andExpect(header("MamaPut-Event-Id", id.toString()))
                .andRespond(withSuccess("", org.springframework.http.MediaType.APPLICATION_JSON));
        sender.runOnce();
        assertTrue(deliveries.findById(id).orElseThrow().deliveredAt() != null);
        server.verify();
    }
}
```

Then assert what a receiver would assert: the `MamaPut-Signature` recomputes over `t.body` from the captured request, and the `MamaPut-Event-Id` is identical across both attempts. Signing bugs — the classic being signing a parsed map instead of the exact body string sent — fail here, in milliseconds, with no partner anywhere. (The in-memory twin's `claimDue` honours the same lease and due rules against the fake clock, which is what makes the 60-second advance above deterministic; the real `SKIP LOCKED` claim gets its integration outing against a real database in the jobs lessons' database tests.)

## The Java in this lesson
<!-- bite: f2840e38-b55f-47fe-8f21-a1566f761873 -->

1. **`@Scheduled(fixedDelay = 5000)` on `tick()`**: Boot's scheduler wakes the method 5 seconds after the previous run ends. `fixedDelay`, not `fixedRate` — a slow send delays the next tick rather than stacking overlapping ones up. Whether the tick really waits out a long `runOnce` is a live-check item; the separation into `tick`/`runOnce` is what makes it testable either way.
2. **`@Qualifier("partnerRestClient")`**: Two `RestClient` beans now exist (Paystack's and the partner's), so the sender names the one it wants. Type-only injection would be ambiguous at startup — the qualifier is the honest spelling.
3. **`switch (subscriber)` for the secret**: One secret per subscriber name, held in properties from the environment. An unknown name fails the send loudly instead of signing with the wrong partner's secret.
4. **`objectMapper.writeValueAsString(envelope)` signed, then posted as that string**: What we sign is exactly what we send, because the same `String` goes to both `hmacHex` and `.body(body)`.
5. **`Backoff.delaySeconds(attempts, random.nextDouble())`**: The pure schedule (unit-testable to the second, Worked example 1) with the randomness pushed to the caller — the Clock seam's cousin.
6. **`OffsetDateTime.of(9999, 1, 1, ...)` as the parked time**: A largest-ordinary-date give-up marker that reads back cleanly through JDBC, excluded from every due query by the `next_attempt_at < :parked` guard in the sweeper's query.

## Your project so far
<!-- bite: 47ff9b00-cdda-4e6b-82be-187362aeb8cf -->

```text
mama-put/
├── src/main/resources/
│   ├── db/migration/
│   │   └── V013__webhook_deliveries.sql   ← NEW: deliveries, subscriber, due index
│   └── application.properties             ← + okada url, per-subscriber webhook secret (env)
└── src/main/java/com/mamaput/mamaput/
    ├── orders/
    │   └── OrdersService.java             ← ready also enqueues the delivery row (ids only)
    └── webhooks/
        ├── Delivery.java                  ← NEW: one delivery row as a record
        ├── WebhookDeliveries.java         ← NEW: enqueue/find/claimDue/mark_*/undeliveredOlderThan
        ├── PgWebhookDeliveries.java       ← NEW @Profile("postgres"): SKIP LOCKED claim, lease
        ├── InMemoryWebhookDeliveries.java ← NEW @Profile("!postgres"): synchronized, Clock-driven
        ├── Backoff.java                   ← NEW: pure capped schedule plus jitter draw
        ├── WebhookSender.java             ← NEW: sign t.body, 2xx only, @Scheduled tick, give up at 15
        ├── WebhooksConfig.java            ← NEW: partner RestClient bean (5 s timeouts)
        └── ReceiverCheck.java             ← NEW: the partner-side check, written down for them
```

Only the new and changed files are shown. No new route this lesson, so the pin stays at 42, derived in Payments and Webhooks 2.

## Common pitfalls
<!-- bite: f58d3198-393c-4af7-ab75-b4b596fd906d -->

1. **Sending inline in the status-change request.** The cook's tap waits on the partner's server, and a down partner loses the notification. Write the row first; let the sender knock.
2. **Sending personal data to the partner.** Name, email and phone stay ours. The payload carries ids and quantities only.
3. **Signing a parsed object instead of the exact string sent.** Sign the `String` you post. The captured-request test exists to catch precisely this.
4. **Counting a redirect as delivered.** A 3xx is not their acceptance. Only 2xx marks delivered, checked explicitly.
5. **Retrying in lockstep.** Backoff without jitter makes a recovering partner get hit by every queued webhook at the same second.
6. **Two retry owners for one delivery.** If a later wakeup mechanism keeps its own attempt counter beside the delivery row's, the two drift apart and the give-up moment becomes a coin flip. One owner: the row.

## Check your understanding
<!-- bite: 2ffe0ab0-c13a-4270-83ca-071a22f210f4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="55acaa49" -->
   Two copies of our app both run the sender every 5 seconds. What stops both sending the same delivery?

   - [x] `claimDue` uses SKIP LOCKED and a lease, so each row is claimed by one sender
   - [ ] They take turns by clock minute
   - [ ] The scheduler is only enabled on one copy
   - [ ] Postgres serialises the whole table

   <details><summary>Answer</summary>

   `claimDue` takes due rows with `FOR UPDATE SKIP LOCKED` and gives each a one-minute lease (`next_attempt_at` pushed forward), so each row goes to one sender and a dead sender's row becomes due again.

   </details>

2. <!-- q: exact id="0bc48fd4" answer="480" -->
   The backoff base is $30 \times 2^{n-1}$ seconds, capped at 6 hours, plus jitter. Ignoring jitter, how many seconds does the sender wait after the 5th failed attempt?

   <details><summary>Answer</summary>

   480 seconds (8 minutes): 30, 60, 120, 240, 480 — doubling from 30 seconds, before the cap matters.

   </details>

3. <!-- q: open id="c5b558e6" -->
   Why is the signature over `timestamp.body` instead of just the body?

   <details><summary>Answer</summary>

   The timestamp inside the signed text lets the receiver reject old messages: a recorded webhook replayed next week has a real signature but a stale time, and the 5-minute freshness check refuses it.

   </details>

4. <!-- q: mcq id="1ad75d42" -->
   Okada Riders' server is down for an hour. What does our sender do during that hour, and what does the kitchen experience?

   - [x] Nothing visible: deliveries wait in the table, retrying with growing gaps, while the kitchen's "ready" tap already answered
   - [ ] The ready request fails after 5 seconds
   - [ ] Every 5 seconds it hammers their server again
   - [ ] The deliveries are dropped and re-sent manually

   <details><summary>Answer</summary>

   Write-first is the whole point: the tap answered, the rows wait, and the gaps grow 30 seconds, 1, 2, 4 minutes… up to 6 hours with jitter, so a recovering partner isn't knocked over by a synchronized retry storm.

   </details>

5. <!-- q: open id="963a4dea" -->
   Why does the sender separate `tick()` from `runOnce()`, and why does the `@Scheduled` annotation live on the thin method?

   <details><summary>Answer</summary>

   The scheduler owns waking; `runOnce` owns the work. Tests call `runOnce` directly with fakes and a fake clock — no scheduler, no sleeping — while production gets the 5-second wakeup from the annotation. If the tick carried the logic, every test would need the scheduler running to reach it.

   </details>

6. <!-- q: mcq id="61decfc9" -->
   Fifteen attempts have failed. What is true of the delivery row now?

   - [x] It stays in the table with `next_attempt_at` at 9999-01-01 and the last error recorded, for a person to see
   - [ ] It is deleted
   - [ ] Its `delivered_at` is set anyway
   - [ ] It retries hourly forever

   <details><summary>Answer</summary>

   Give-up is a visible terminal state, not a cleanup: the row keeps its attempts and `last_error`, parked at the far-future date so no sender — and no sweeper — ever picks it again, while a human finds it in the table.

   </details>

## Practice
<!-- bite: 9972d14a-ab29-4b77-a1f3-2b6ba8703aff -->

1. Point the sender at a local fake partner (the `MockRestServiceServer` in a test, or a tiny route on another port) that fails twice and then succeeds. Watch exactly one successful delivery, with the same `MamaPut-Event-Id` all three times.
2. Kill the app mid-claim (stop the process between claim and send) and confirm the delivery becomes due again after its lease minute and is sent by the next sender, once.

**Done when** a fake partner that fails twice then succeeds gets exactly one successful delivery with a stable event id and a recomputable signature, the retry gaps match the backoff schedule plus at most 20% jitter, and a given-up row shows its last error at `9999-01-01`.

## Before moving on
<!-- bite: 87a771ee-9d62-4341-bab0-2f123389793a -->

Paystack can tell us, and we can tell Okada Riders: signed both ways, retried politely, written down first.

But look at what we built by hand along the way: a table of work to do, a loop that wakes up every 5 seconds, retries with backoff, a lease so two servers don't collide. That's a job queue, and we'll need many more: receipts by email, the hourly check on unsettled payments, resizing dish photos, refunds. Writing a little queue for each would be a mess. So we build the general one — in the database we already have.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs and Queues 1: Queues and a Worker]]. What belongs in a job, a Postgres queue with dedupe keys and leases, the receipt inside the payment transaction, and the worker as a second profile of the same app.

## Related
<!-- bite: f7ffe113-dc83-4dd3-9c65-71be3ad89ef7 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/039-payments-and-webhooks-2|Previous: Payments and Webhooks 2]]
- [[backend/frameworks/spring-boot/04-who-can-do-what/035-idempotency-2|Idempotency 2]] — the lease-and-claim shape, and at-least-once thinking

## About this lesson
<!-- bite: a82c42fa-f02a-42cb-82a5-cacabf7e740a -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3: Sending Our Own Webhooks]]. Written from that lesson in Spring idiom (the sender loop as a `@Scheduled` tick over a `runOnce` one-shot — `@EnableScheduling` has been on the application class since the setup lessons — claiming with `SKIP LOCKED` and a one-minute lease on `NamedParameterJdbcTemplate`; a per-subscriber secret resolved by name from the environment, where the siblings' single-partner tables carry one shared secret in config; the pure `Backoff` schedule with the jitter draw as a parameter; `9999-01-01` parking through JDBC; and the ordering pinned in-lesson: the delivery row owns attempts and backoff permanently, the general worker in the next lessons owns only the wakeup), against the post-Payments-2 state (pin 42, unchanged — a sender adds no operations), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the HMAC-SHA256 construction, the backoff bases and cap, the seeded-jitter band, the midpoint schedule (33, 66, 132, 264, 528), the give-up sum (138,690 seconds of base waits) and the claim SQL were modelled in the batch diagram script and exercised on a labelled scratch `postgres:16-alpine` (`scripts/diagrams/spring_batch7.py`) — but no Maven resolution, no `@Scheduled` firing, no `MockRestServiceServer` capture and no partner call was observed, there being no Spring jars locally and no network installs; `fixedDelay` semantics under a long `runOnce`, redirect handling of the simple request factory, and the qualifier injection head this batch's live-check list. Lessons pin `postgres:17`.
- **Level:** Intermediate → Advanced. Lesson 40, part 3 of 3 on payments and webhooks, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers writing deliveries down first, signing `timestamp.body` with a stable event id and a per-subscriber secret, claiming due work with SKIP LOCKED and a lease, capped backoff with jitter and a visible give-up, the receiver's side of the check, SSRF awareness for partner URLs, and testing the sender with a scripted fake partner.
