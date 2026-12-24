---
id: 6690faf8-561a-4690-8787-a7e7aef535ad
---

# Payments and Webhooks 3: Sending Our Own Webhooks

**A sender writes the news down first, and then tries to deliver it until the other side says thanks.**

## Before you start
<!-- bite: fb20d659-fc3d-4398-981e-6ad9840b9919 -->

You should have the webhook route and `Signatures` from [[backend/frameworks/spring-boot/05-what-real-products-need/039-payments-and-webhooks-2|Payments and Webhooks 2]].

After this lesson you will be able to:

1. Send news to another company without making your own users wait.
2. Try again with longer and longer breaks, and know when to stop.
3. Let several copies of the app send, without sending anything twice at the same time.
4. Sign your webhooks, so the other side can trust them.

## What sending a webhook means
<!-- bite: fea02d9f-9499-47b9-aa25-4a2ead9392f1 -->

When Tunde marks an order as `ready`, the company **Okada Riders** should send a motorbike. So now we're the messenger, and they're Mama at her table.

The simple way is to call them right there, while Tunde's tap is being handled. But then Tunde waits for them. If their server is down, his tap fails, even though the food *is* ready. And if we just ignore the error, no motorbike ever comes.

So we do it in two steps. First we write the news into our own database, which is quick. Then something in the background delivers it, and keeps trying.

## Where we stopped
<!-- bite: 33bf3437-3e3c-47d5-ab49-c3ce881727a5 -->

An order can be paid, and the kitchen can mark it as `ready`. Nobody outside hears about it.

## Terms used in this lesson
<!-- bite: a3843719-08f5-4742-8691-3e42414e77f9 -->

1. **Delivery**: One piece of news for one receiver, with everything we know about sending it.
2. **Backoff**: Waiting longer after each failure.
3. **Lease**: "This one is mine for a minute." If I don't come back in time, somebody else may take it.
4. **Outbox**: The table with news that must go out. We save the news together with the change it tells about.

## Step 1: write it down first
<!-- bite: 240e5bc6-f326-4289-83c5-6805e811e823 -->

`V013__webhook_deliveries.sql`:

```sql
CREATE TABLE webhook_deliveries (
  id              uuid        PRIMARY KEY,
  url             text        NOT NULL,
  body            text        NOT NULL,
  attempts        integer     NOT NULL DEFAULT 0,
  next_attempt_at timestamptz DEFAULT now(),
  delivered_at    timestamptz,
  last_error      text,
  created_at      timestamptz NOT NULL DEFAULT now()
);
-- Only the ones still to be sent, so this stays small. NULL means: no more tries.
CREATE INDEX webhook_deliveries_due_idx ON webhook_deliveries (next_attempt_at) WHERE next_attempt_at IS NOT NULL;
```

`webhooks/Delivery.java`, and what we do with them, `webhooks/WebhookDeliveries.java`:

```java
package com.mamaput.mamaput.webhooks;

import java.util.UUID;

/** One webhook to send. attempts counts this try too. */
public record Delivery(UUID id, String url, String body, int attempts) {
}
```

```java
package com.mamaput.mamaput.webhooks;

import java.time.Duration;
import java.util.Optional;
import java.util.UUID;

public interface WebhookDeliveries {

    /** How long a sender keeps a delivery to itself. After that, somebody else may take it. */
    Duration LEASE = Duration.ofMinutes(1);

    void add(UUID id, String url, String body);

    /** Takes the delivery that has waited longest, and counts the try. Empty if nothing is due. */
    Optional<Delivery> claimNext();

    void delivered(UUID id);

    /** Tries again after wait, or never again if wait is null. */
    void failed(UUID id, String error, Duration wait);
}
```

`webhooks/PartnerWebhooks.java` builds the message:

```java
package com.mamaput.mamaput.webhooks;

import java.time.Clock;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

/** Writes down what our partners should hear. WebhookSender sends it. */
@Component
public class PartnerWebhooks {

    record Event(UUID id, String event, String createdAt, OrderReady data) {
    }

    record OrderReady(long orderId, int plates) {
    }

    private final WebhookDeliveries deliveries;
    private final ObjectMapper objectMapper;
    private final Clock clock;
    private final String okadaUrl;

    public PartnerWebhooks(WebhookDeliveries deliveries, ObjectMapper objectMapper, Clock clock,
                           @Value("${mama.put.okada-url}") String okadaUrl) {
        this.deliveries = deliveries;
        this.objectMapper = objectMapper;
        this.clock = clock;
        this.okadaUrl = okadaUrl;
    }

    /** Call this inside the transaction that makes the order ready. */
    public void orderReady(long orderId, int plates) {
        UUID id = UUID.randomUUID();
        Event event = new Event(id, "order.ready", clock.instant().toString(), new OrderReady(orderId, plates));
        deliveries.add(id, okadaUrl, objectMapper.writeValueAsString(event));
    }
}
```

It needs a `Clock`, and so will others, so make it a bean. `shared/ClockConfig.java`:

```java
package com.mamaput.mamaput.shared;

import java.time.Clock;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class ClockConfig {

    @Bean
    public Clock clock() {
        return Clock.systemUTC();
    }
}
```

Our settings again:

```properties
mama.put.okada-url=${OKADA_URL:http://localhost:9091/hooks/mama-put}
mama.put.okada-secret=${OKADA_WEBHOOK_SECRET:}
mama.put.webhook-pause=${WEBHOOK_PAUSE:5s}
```

The tests get `mama.put.okada-secret=only-for-tests` and `mama.put.webhook-pause=1h`, so nothing is sent behind their back.

## Step 2: ready, and written down, or neither
<!-- bite: 9ed5fe62-f76d-4a57-b690-046ae066c4ad -->

Say we first save `ready`, and then the delivery. If the app crashes in between, the food gets cold and nobody comes. So both go into one transaction. `OrdersService` gets a `PartnerWebhooks` in its constructor, and `changeStatus` becomes:

```java
        return transactions.inTransaction(() -> {
            Order order = ordersRepository.findByIdForUpdate(orderId)
                    .orElseThrow(() -> new OrderNotFoundException(orderId));
            if (order.status().equals(status)) {
                return order;   // a second tap: nothing changes, and nobody hears it twice
            }
            if (!"pending".equals(status) && order.paidAt() == null) {
                throw new OrderNotPaidException();   // no money, no food
            }
            if ("ready".equals(status)) {
                partnerWebhooks.orderReady(orderId, order.quantity());
            }
            return ordersRepository.updateStatus(orderId, status).orElseThrow();
        });
```

`findByIdForUpdate` locks the order. So if Tunde taps twice, the second tap waits for the first one, then sees `ready` already, and does nothing.

`OrdersServiceTest` and `OrderOwnershipTest` build the service by hand. Give them `null` as the last argument. They don't test this part.

## Step 3: how long to wait
<!-- bite: 9146cf2c-b4dc-445f-adf4-1417ab987fd3 -->

`shared/Backoff.java`:

```java
package com.mamaput.mamaput.shared;

import java.time.Duration;

/** How long to wait before the next try: 30 seconds, then twice as long each time, but never over 6 hours. */
public final class Backoff {

    private static final long FIRST = 30;
    private static final long MOST = 6 * 60 * 60;

    private Backoff() {
    }

    /** failures is 1 after the first failure. luck is a random number from 0 up to 1, and adds up to a fifth. */
    public static Duration pause(int failures, double luck) {
        long seconds = FIRST;
        for (int i = 1; i < failures && seconds < MOST; i++) {
            seconds = Math.min(seconds * 2, MOST);
        }
        return Duration.ofSeconds(seconds + (long) (seconds * 0.2 * luck));
    }
}
```

Without the luck, the waits are:

| After failure | 1 | 2 | 3 | 4 | 5 | … | 10 | 11 to 14 |
|---|---|---|---|---|---|---|---|---|
| We wait | 30 s | 1 min | 2 min | 4 min | 8 min | … | about 4 h 16 min | 6 h |

After the 15th failure we give up. All waits together are about 32 and a half hours. That's enough for their server to be down for a night, and for somebody to fix it in the morning.

Why the luck? Say Okada was down for an hour, and 500 deliveries failed. Without luck, all 500 come back in the same second and knock them over again. A little chance spreads them out.

## Seeing the waits
<!-- bite: e7ffbefb-1689-4d69-bdd8-85304b56db04 -->

![The waits between tries double from 30 seconds: 30 s, 1 min, 2 min, 4 min and so on, up to 6 hours. Luck adds up to a fifth. After the fifteenth failure the sender stops, about 32 and a half hours after the first try.](../../../images/sb7-backoff.svg)

## Step 4: taking one, so that nobody else does
<!-- bite: 37dc9891-7dcd-4af2-8efa-6be2febd1e71 -->

When our app runs in two copies, both will look into this table. `webhooks/PgWebhookDeliveries.java`:

```java
package com.mamaput.mamaput.webhooks;

import java.time.Duration;
import java.util.HashMap;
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
    public Optional<Delivery> claimNext() {
        return jdbc.query("""
                UPDATE webhook_deliveries
                SET attempts = attempts + 1, next_attempt_at = now() + make_interval(secs => :lease)
                WHERE id = (
                    SELECT id FROM webhook_deliveries
                    WHERE next_attempt_at <= now()
                    ORDER BY next_attempt_at
                    LIMIT 1
                    FOR UPDATE SKIP LOCKED)
                RETURNING id, url, body, attempts""",
                Map.of("lease", LEASE.toSeconds()),
                (rs, rowNum) -> new Delivery(rs.getObject("id", UUID.class), rs.getString("url"),
                        rs.getString("body"), rs.getInt("attempts"))).stream().findFirst();
    }

    @Override
    public void delivered(UUID id) {
        jdbc.update("UPDATE webhook_deliveries SET delivered_at = now(), next_attempt_at = NULL WHERE id = :id",
                Map.of("id", id));
    }

    @Override
    public void failed(UUID id, String error, Duration wait) {
        Map<String, Object> params = new HashMap<>();   // Map.of refuses null
        params.put("id", id);
        params.put("error", error);
        params.put("seconds", wait == null ? null : wait.toSeconds());
        jdbc.update("""
                UPDATE webhook_deliveries
                SET last_error = :error, next_attempt_at = now() + make_interval(secs => CAST(:seconds AS integer))
                WHERE id = :id AND delivered_at IS NULL""", params);   // null seconds make it NULL: never again
    }
}
```

Look at `claimNext`. `FOR UPDATE` locks the row, and `SKIP LOCKED` says: "If somebody else holds it, don't wait. Take the next one." So two copies always get two different rows.

In the same step we move `next_attempt_at` one minute ahead. That's the lease. While we send, the row looks as if it weren't due. If we crash, the minute runs out and somebody else takes it.

So the lease must be longer than the longest try. One try takes 8 seconds at most, 3 to connect and 5 to answer. That's also why we take only *one* at a time. Take ten, and the last one waits behind nine slow ones. That could be over a minute, and then another copy sends it too.

The twin in memory, `webhooks/InMemoryWebhookDeliveries.java`:

```java
package com.mamaput.mamaput.webhooks;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryWebhookDeliveries implements WebhookDeliveries {

    private static class Row {
        UUID id;
        String url;
        String body;
        int attempts;
        Instant nextAttemptAt;   // null: no more tries
    }

    private final List<Row> rows = new ArrayList<>();
    private final Clock clock;

    public InMemoryWebhookDeliveries(Clock clock) {
        this.clock = clock;
    }

    @Override
    public synchronized void add(UUID id, String url, String body) {
        Row row = new Row();
        row.id = id;
        row.url = url;
        row.body = body;
        row.nextAttemptAt = clock.instant();
        rows.add(row);
    }

    @Override
    public synchronized Optional<Delivery> claimNext() {
        for (Row row : rows) {
            if (row.nextAttemptAt != null && !row.nextAttemptAt.isAfter(clock.instant())) {
                row.attempts++;
                row.nextAttemptAt = clock.instant().plus(LEASE);
                return Optional.of(new Delivery(row.id, row.url, row.body, row.attempts));
            }
        }
        return Optional.empty();
    }

    @Override
    public void delivered(UUID id) {
        setNext(id, null);
    }

    @Override
    public void failed(UUID id, String error, Duration wait) {
        setNext(id, wait);
    }

    private synchronized void setNext(UUID id, Duration wait) {
        for (Row row : rows) {
            if (row.id.equals(id)) {
                row.nextAttemptAt = wait == null ? null : clock.instant().plus(wait);
            }
        }
    }
}
```

## Step 5: the sender
<!-- bite: fc9ad446-1d35-4f5b-9c5a-0e0d4e0ab638 -->

`webhooks/WebhooksConfig.java`:

```java
package com.mamaput.mamaput.webhooks;

import java.net.http.HttpClient;
import java.time.Duration;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.client.JdkClientHttpRequestFactory;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.web.client.RestClient;

@Configuration
@EnableScheduling
public class WebhooksConfig {

    @Bean
    public RestClient partnerRestClient() {
        var connection = new JdkClientHttpRequestFactory(
                HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(3)).build());
        connection.setReadTimeout(Duration.ofSeconds(5));
        return RestClient.builder().requestFactory(connection).build();
    }
}
```

`webhooks/WebhookSender.java`:

```java
package com.mamaput.mamaput.webhooks;

import com.mamaput.mamaput.shared.Backoff;
import com.mamaput.mamaput.shared.Signatures;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Duration;
import java.util.Optional;
import java.util.concurrent.ThreadLocalRandom;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.MediaType;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.client.RestClientResponseException;

@Component
public class WebhookSender {

    static final int MOST_TRIES = 15;

    private static final Logger LOG = LoggerFactory.getLogger(WebhookSender.class);

    private final WebhookDeliveries deliveries;
    private final RestClient partner;
    private final Clock clock;
    private final String secret;

    public WebhookSender(WebhookDeliveries deliveries, RestClient partnerRestClient, Clock clock,
                         @Value("${mama.put.okada-secret}") String secret) {
        if (secret.isBlank()) {
            throw new IllegalStateException("OKADA_WEBHOOK_SECRET must be set");
        }
        this.deliveries = deliveries;
        this.partner = partnerRestClient;
        this.clock = clock;
        this.secret = secret;
    }

    @Scheduled(fixedDelayString = "${mama.put.webhook-pause}", initialDelayString = "${mama.put.webhook-pause}")
    public void sendAllDue() {
        Optional<Delivery> next = deliveries.claimNext();
        while (next.isPresent()) {
            sendOne(next.get());
            next = deliveries.claimNext();
        }
    }

    private void sendOne(Delivery delivery) {
        String error = send(delivery);
        if (error == null) {
            deliveries.delivered(delivery.id());
        } else if (delivery.attempts() >= MOST_TRIES) {
            LOG.error("webhook {} given up after {} tries: {}", delivery.id(), delivery.attempts(), error);
            deliveries.failed(delivery.id(), error, null);
        } else {
            Duration wait = Backoff.pause(delivery.attempts(), ThreadLocalRandom.current().nextDouble());
            LOG.warn("webhook {} failed ({}), again in {} s", delivery.id(), error, wait.toSeconds());
            deliveries.failed(delivery.id(), error, wait);
        }
    }

    /** Sends it once. Returns what went wrong, or null if they said thanks. */
    private String send(Delivery delivery) {
        long now = clock.instant().getEpochSecond();
        byte[] signed = (now + "." + delivery.body()).getBytes(StandardCharsets.UTF_8);
        try {
            HttpStatusCode status = partner.post()
                    .uri(delivery.url())
                    .contentType(MediaType.APPLICATION_JSON)
                    .header("MamaPut-Signature", "t=" + now + ",v1=" + Signatures.sign("HmacSHA256", secret, signed))
                    .body(delivery.body().getBytes(StandardCharsets.UTF_8))   // the same bytes that we signed
                    .retrieve()
                    .toBodilessEntity()
                    .getStatusCode();
            return status.is2xxSuccessful() ? null : "they answered " + status.value();   // a redirect is no thanks
        } catch (RestClientResponseException ex) {
            return "they answered " + ex.getStatusCode().value();
        } catch (RestClientException ex) {
            return "no answer";
        }
    }
}
```

`@Scheduled` with `fixedDelay` means: run it, and when it's finished, wait 5 seconds, then run it again. It never runs twice at the same time in one app.

Giving up doesn't delete anything. The row stays, with `next_attempt_at` empty and the last error in it. An `ERROR` line in the log tells a person.

## Seeing a delivery
<!-- bite: ae6246d5-ad7a-4514-9eea-db4e02a88927 -->

![Tunde marks order 42 as ready. The order and a row in webhook_deliveries are saved in one transaction, and his tap is answered. Every few seconds the sender takes one due row, signs it and sends it. If they answer 2xx it is delivered. If not, it gets a later time and is tried again.](../../../images/sb7-delivery-retry.svg)

## Step 6: what the other side has to do
<!-- bite: 34c2913d-a4ea-49e4-9525-730480b5f6a0 -->

We tell Okada's programmers three things:

1. **Check the signature.** The header looks like `MamaPut-Signature: t=1766588400,v1=9f3c…`. It's made from the time, a dot and the body.
2. **Refuse old messages.** Somebody could record a real message and send it again next week. The signature would be right. But the time is part of what we signed, so it can't be changed, and it's a week old. Five minutes is a good limit.
3. **Remember the `id`.** If their "thanks" gets lost, we send the same news again. Same `id`, so no second motorbike.

We make a new signature for each try, with a new time. Otherwise every late try would look like an old message.

## Step 7: Okada on your own computer
<!-- bite: ad973141-315d-43e1-9528-c2f9222a3b18 -->

A second toy, `tools/FakeOkada.java`. It does those three things, so it's also an example for them:

```java
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.HexFormat;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Plays Okada Riders on your own computer. Start it with: java tools/FakeOkada.java */
public class FakeOkada {

    static final int PORT = Integer.parseInt(System.getenv().getOrDefault("FAKE_OKADA_PORT", "9091"));
    static final String SECRET = System.getenv().getOrDefault("OKADA_WEBHOOK_SECRET", "demo-okada-secret");
    static final Set<String> SEEN = ConcurrentHashMap.newKeySet();
    static volatile String mood = "normal";   // or "broken", or "slow"

    public static void main(String[] args) throws IOException {
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", PORT), 0);
        server.createContext("/hooks/mama-put", FakeOkada::receive);
        server.createContext("/mood/", call -> {
            String path = call.getRequestURI().getPath();
            mood = path.substring("/mood/".length());
            answer(call, 200, "I'm " + mood + " now");
        });
        server.start();
        System.out.println("Fake Okada Riders listens on http://localhost:" + PORT);
    }

    static void receive(HttpExchange call) throws IOException {
        byte[] body = call.getRequestBody().readAllBytes();
        String header = call.getRequestHeaders().getFirst("MamaPut-Signature");
        if (mood.equals("slow")) {
            try {
                Thread.sleep(4000);   // Mama Put waits 5 seconds, so this is just in time
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
        }
        if (mood.equals("broken")) {
            answer(call, 500, "broken");
        } else if (!isFromMamaPut(body, header)) {
            answer(call, 401, "that's not from Mama Put");
        } else {
            String text = new String(body, StandardCharsets.UTF_8);
            String id = text.replaceAll(".*\"id\":\"([^\"]+)\".*", "$1");
            answer(call, 200, SEEN.add(id) ? "send a rider: " + text : "I know " + id + " already");
        }
    }

    static boolean isFromMamaPut(byte[] body, String header) {
        Matcher parts = Pattern.compile("t=(\\d{1,12}),v1=([0-9a-f]{64})").matcher(header == null ? "" : header);
        if (!parts.matches()) {
            return false;
        }
        long age = Instant.now().getEpochSecond() - Long.parseLong(parts.group(1));
        if (Math.abs(age) > 300) {
            return false;   // over 5 minutes old: maybe somebody recorded it, and plays it again
        }
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(SECRET.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
            mac.update((parts.group(1) + ".").getBytes(StandardCharsets.UTF_8));
            return MessageDigest.isEqual(mac.doFinal(body), HexFormat.of().parseHex(parts.group(2)));
        } catch (GeneralSecurityException ex) {
            throw new IllegalStateException(ex);
        }
    }

    static void answer(HttpExchange call, int status, String text) throws IOException {
        System.out.println(status + " " + text);
        byte[] bytes = (text + "\n").getBytes(StandardCharsets.UTF_8);
        call.sendResponseHeaders(status, bytes.length);
        call.getResponseBody().write(bytes);
        call.close();
    }
}
```

## Step 8: testing it
<!-- bite: 85a30f46-21d6-458b-ac12-691dbe4a5cb4 -->

`shared/BackoffTest.java`:

```java
package com.mamaput.mamaput.shared;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class BackoffTest {

    @Test
    void theWaitDoublesUpToSixHours() {
        assertEquals("[30, 60, 120, 240, 480, 960, 1920, 3840, 7680, 15360, 21600, 21600]",
                IntStream.rangeClosed(1, 12).mapToObj(n -> Backoff.pause(n, 0).toSeconds()).toList().toString());
        assertEquals(66, Backoff.pause(2, 0.5).toSeconds());   // 60, and half of a fifth on top
    }
}
```

`webhooks/WebhookSenderTest.java` moves the clock with its hands, so a day takes no time:

```java
package com.mamaput.mamaput.webhooks;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.content;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.header;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withStatus;

import com.mamaput.mamaput.shared.FakeClock;
import com.mamaput.mamaput.shared.Signatures;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;
import org.springframework.test.web.client.ExpectedCount;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;

class WebhookSenderTest {

    private static final String URL = "https://okada.test/hooks";
    private static final String BODY = "{\"event\":\"order.ready\"}";

    private final FakeClock clock = new FakeClock();
    private final InMemoryWebhookDeliveries deliveries = new InMemoryWebhookDeliveries(clock);
    private final RestClient.Builder builder = RestClient.builder();
    private final MockRestServiceServer okada = MockRestServiceServer.bindTo(builder).build();
    private final WebhookSender sender = new WebhookSender(deliveries, builder.build(), clock, "a-test-secret");

    @BeforeEach
    void oneWebhookWaits() {
        deliveries.add(UUID.randomUUID(), URL, BODY);
    }

    /** What Okada must see now: the same body, signed with this moment. */
    private void expectTry(HttpStatus answer) {
        long now = clock.instant().getEpochSecond();
        String seal = Signatures.sign("HmacSHA256", "a-test-secret", (now + "." + BODY).getBytes(StandardCharsets.UTF_8));
        okada.expect(requestTo(URL)).andExpect(content().string(BODY))
                .andExpect(header("MamaPut-Signature", "t=" + now + ",v1=" + seal))
                .andRespond(withStatus(answer));
    }

    @Test
    void triesAgainUntilTheySayThanks() {
        for (HttpStatus answer : new HttpStatus[]{HttpStatus.INTERNAL_SERVER_ERROR, HttpStatus.FOUND, HttpStatus.OK}) {
            okada.reset();
            expectTry(answer);
            sender.sendAllDue();
            sender.sendAllDue();   // nothing is due yet, so this sends nothing
            okada.verify();
            clock.forward(Duration.ofSeconds(72));   // the longest second wait: 60 and a fifth
        }
        clock.forward(Duration.ofDays(1));
        assertTrue(deliveries.claimNext().isEmpty());
    }

    @Test
    void givesUpAfterFifteenTries() {
        okada.expect(ExpectedCount.times(15), requestTo(URL)).andRespond(withStatus(HttpStatus.INTERNAL_SERVER_ERROR));
        for (int day = 0; day < 20; day++) {
            sender.sendAllDue();
            clock.forward(Duration.ofDays(1));
        }
        okada.verify();
    }

    @Test
    void aDeadSenderLosesItsClaimAfterAMinute() {
        assertEquals(1, deliveries.claimNext().orElseThrow().attempts());   // and then its computer dies
        assertTrue(deliveries.claimNext().isEmpty());
        clock.forward(WebhookDeliveries.LEASE);
        assertEquals(2, deliveries.claimNext().orElseThrow().attempts());
    }
}
```

And on the real database, `webhooks/OrderReadyWebhookTest.java`:

```java
package com.mamaput.mamaput.webhooks;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doThrow;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.stream.Stream;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;

@SpringBootTest
@ActiveProfiles("postgres")
class OrderReadyWebhookTest {

    @Autowired
    OrdersService orders;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    @MockitoSpyBean   // the real one, but a test can make it fail
    WebhookDeliveries deliveries;

    AuthUser cook;
    long dishId;
    Order order;

    @BeforeEach
    void aPaidOrder() {
        jdbc.update("DELETE FROM webhook_deliveries");   // other tests make orders ready too
        cook = testUsers.add(Role.STAFF);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Webhook test rice', 1000, 10) RETURNING id", Long.class);
        order = orders.place(cook, new PlaceOrder(dishId, 1), UUID.randomUUID().toString());
        orders.markPaid(order.id(), 1000);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM webhook_deliveries");
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    @Test
    void twoTapsWriteOneWebhook() {
        orders.changeStatus(cook, order.id(), "ready");
        orders.changeStatus(cook, order.id(), "ready");
        assertEquals(1, jdbc.queryForObject("SELECT count(*) FROM webhook_deliveries", Integer.class));
    }

    @Test
    void noWebhookMeansNotReady() {
        doThrow(new IllegalStateException("crash")).when(deliveries).add(any(), any(), any());
        assertThrows(IllegalStateException.class, () -> orders.changeStatus(cook, order.id(), "ready"));
        assertEquals("pending", orders.get(cook, order.id()).status());
    }

    @Test
    void fourSendersNeverTakeTheSameOne() throws Exception {
        for (int i = 0; i < 100; i++) {
            deliveries.add(UUID.randomUUID(), "https://okada.test", "{}");
        }
        List<Future<List<UUID>>> senders = new ArrayList<>();
        try (var threads = Executors.newFixedThreadPool(4)) {
            for (int i = 0; i < 4; i++) {
                senders.add(threads.submit(() -> Stream.generate(deliveries::claimNext)
                        .takeWhile(next -> next.isPresent()).map(next -> next.get().id()).toList()));
            }
        }
        List<UUID> taken = new ArrayList<>();
        for (Future<List<UUID>> sender : senders) {
            taken.addAll(sender.get());
        }
        assertEquals(100, taken.size());
        assertEquals(100, taken.stream().distinct().count());
    }
}
```

There's no new route, so there are still 42.

## Trying it
<!-- bite: a648b276-e25d-4a81-a639-ed0b8d89b798 -->

Three terminals now:

```bash
java tools/FakePaystack.java
java tools/FakeOkada.java
OKADA_WEBHOOK_SECRET=demo-okada-secret ./mvnw spring-boot:run -Dspring-boot.run.profiles=postgres
```

The app still needs its other secrets, as before. Pay for an order, and let the kitchen mark it as `ready`. Within five seconds, the rider's terminal says `send a rider`.

What we tried:

| What we did | What happened |
|---|---|
| tapped `ready` twice | one webhook |
| told Okada to answer 500, then tapped | the tap was answered at once; the next tries came 33 and 69 seconds later |
| made Okada well again | the third try was delivered |
| sent a delivered one again by hand | Okada said `I know … already`, and no second rider |
| stopped Okada | `no answer`, and it waits for its next try |
| a right signature that's 301 seconds old | 401 from Okada |

## The Java in this lesson
<!-- bite: f2840e38-b55f-47fe-8f21-a1566f761873 -->

1. **`@Scheduled(fixedDelayString = "…")`**: Runs a method again and again. It only works with `@EnableScheduling` somewhere. The `String` version can read a setting like `5s`.
2. **`Duration`**: A length of time. `Duration.ofMinutes(1)` is easier to read than `60000`.
3. **`Clock`**: Tells the time. Ask it instead of `Instant.now()`, and a test can give you a clock that it moves itself.
4. **`ThreadLocalRandom.current().nextDouble()`**: A random number from 0 up to 1.

## Your project so far
<!-- bite: 47ff9b00-cdda-4e6b-82be-187362aeb8cf -->

```text
mama-put/
├── tools/FakeOkada.java                      ← NEW
└── src/
    ├── main/java/com/mamaput/mamaput/
    │   ├── webhooks/                         ← NEW
    │   │   ├── PartnerWebhooks.java · WebhookSender.java · WebhooksConfig.java
    │   │   └── Delivery.java · WebhookDeliveries.java · Pg… · InMemory…
    │   ├── orders/OrdersService.java         ← status and news in one transaction
    │   └── shared/Backoff.java · ClockConfig.java   ← NEW
    ├── main/resources/db/migration/V013__webhook_deliveries.sql   ← NEW
    └── test/java/com/mamaput/mamaput/
        ├── shared/BackoffTest.java           ← NEW
        └── webhooks/WebhookSenderTest.java · OrderReadyWebhookTest.java   ← NEW
```

## Common pitfalls
<!-- bite: f58d3198-393c-4af7-ab75-b4b596fd906d -->

1. **Calling the partner inside the tap.** Their bad day becomes yours.
2. **Saving the status and the news separately.** One crash, and nobody comes for the food.
3. **A lease that's shorter than the work.** Then two senders do the same thing at once.
4. **Trying again at a steady pace.** A partner who's just getting up gets knocked down again.
5. **Trying for ever, or giving up silently.** Both hide a problem that a person should see.
6. **Following a stranger's address.** Our one address comes from our own settings. If partners could type in their own, somebody would enter `http://localhost:5432` and use our server to reach things inside.

## Check your understanding
<!-- bite: 2ffe0ab0-c13a-4270-83ca-071a22f210f4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="55acaa49" -->
   Two copies of our app look for deliveries at the same moment. Why don't they send the same one?

   - [x] Each takes a row that nobody holds, and keeps it for a minute
   - [ ] They take turns, minute by minute
   - [ ] Only one copy may send
   - [ ] PostgreSQL lets only one program read at a time

   <details><summary>Answer</summary>

   `FOR UPDATE SKIP LOCKED` gives each of them a different row, and the lease hides the row from the others while it's being sent.

   </details>

2. <!-- q: exact id="0bc48fd4" answer="480" -->
   The first wait is 30 seconds, and each one is twice as long as the one before. Without luck, how many seconds do we wait after the 5th failure?

   <details><summary>Answer</summary>

   480, which is 8 minutes: 30, 60, 120, 240, 480.

   </details>

3. <!-- q: open id="c5b558e6" -->
   Why do we sign the time together with the body, and not just the body?

   <details><summary>Answer</summary>

   So that the receiver can refuse old messages. Somebody who recorded a real message can send it again, but can't change the time in it without breaking the signature.

   </details>

4. <!-- q: mcq id="1ad75d42" -->
   Okada's server is down for an hour. What does the kitchen notice?

   - [x] Nothing. The tap is answered as always, and the news waits in the table
   - [ ] The tap fails after 5 seconds
   - [ ] The tap takes an hour
   - [ ] The news is lost, and Tunde has to phone them

   <details><summary>Answer</summary>

   That's why we write it down first. The sender tries again with longer and longer breaks, and delivers it when they're back.

   </details>

5. <!-- q: open id="963a4dea" -->
   A friend changes the sender: it takes 20 deliveries at once, with the same lease of one minute. When does that go wrong?

   <details><summary>Answer</summary>

   When the partner is slow. If each one takes 5 seconds, the 13th is only sent after a minute. Its lease has run out by then, and another copy may already be sending it. Take one at a time, or make the lease fit the whole pile.

   </details>

6. <!-- q: mcq id="61decfc9" -->
   A delivery has failed 15 times. What's true now?

   - [x] The row is still there, with its last error, and nobody tries it again
   - [ ] It was deleted
   - [ ] It counts as delivered
   - [ ] It's tried once every hour, for ever

   <details><summary>Answer</summary>

   We stop trying, but we don't hide it. The row and the `ERROR` line are there for a person.

   </details>

## Practice
<!-- bite: 9972d14a-ab29-4b77-a1f3-2b6ba8703aff -->

1. Put Okada on `broken` and mark an order as `ready`. Watch the log, and write down the times between the tries. Do they fit the table?
2. Write an SQL query for all deliveries that were given up. Then write the `UPDATE` that sends them again, once Okada has fixed its server.
3. Start a second copy of the app with `SERVER_PORT=8082` on the same database. Mark a few orders as `ready`. Which copy sends what?

**Done when** a delivery survives a broken partner, two copies never send the same one together, and you can bring a given-up delivery back to life.

## Before moving on
<!-- bite: 87a771ee-9d62-4341-bab0-2f123389793a -->

The riders hear about every meal, and Tunde never waits for them.

We'd like to do more things this way: send a receipt, make photos smaller, check old payments. A table and a sender for each of them would be a lot of the same code. And all of it would run inside the app that should be answering customers.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs and Queues 1: Queues and a Worker]]. One table for all such work, and a second program that does it.

## Related
<!-- bite: f7ffe113-dc83-4dd3-9c65-71be3ad89ef7 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/039-payments-and-webhooks-2|Previous: Payments and Webhooks 2]]
- [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|Transactions and Isolation 2]]: locks and transactions
- [[backend/frameworks/spring-boot/04-who-can-do-what/034-idempotency-1|Idempotency 1]]: what Okada needs, seen from the other side

## About this lesson
<!-- bite: a82c42fa-f02a-42cb-82a5-cacabf7e740a -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All tests pass, and every line of the table under "Trying it" was done with the running app. Okada Riders is made up, and `tools/FakeOkada.java` plays its part. The long waits were only tested with a clock that the test moves. We broke it on purpose three times (status and news in two transactions, no giving up, waits without a top), and the tests noticed each one.
- **Level:** Advanced. Lesson 40, part 3 of 3 on payments and webhooks, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers writing news down in the same transaction, sending it in the background with growing waits, `SKIP LOCKED` with a lease, and signatures that include the time.
