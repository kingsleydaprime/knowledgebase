---
id: 537079fe-f6fb-4753-9356-5219f518c735
---

# Payments and Webhooks 1: Starting a Checkout

**A webhook is an HTTP request that another system sends to your server when something happens on its side.**

## Before you start
<!-- bite: ac331154-e08d-4c3b-ad97-94bb5f8e9976 -->

You should have the tested, idempotent orders from [[backend/frameworks/spring-boot/04-who-can-do-what/037-testing-2|Testing 2]], with prices still stored as whole naira — so payments convert to kobo at the Paystack boundary instead, exactly once.

After this lesson you will be able to:

1. Explain why a payment can't be finished inside one request, and why the redirect back to your site can't be trusted.
2. Wrap Paystack in one small client over Spring's synchronous `RestClient` — built as a bean in a configuration class, injected, with explicit timeouts and checked responses.
3. Start a Paystack checkout with a reference we control and an amount in kobo taken from our own order row — and make a double-tapped Pay return the same checkout instead of a second payment.

## What a webhook is
<!-- bite: 5c5d757c-df51-42d2-aaa3-353a0697ae48 -->

Orders are tested and safe to retry, but nobody pays for them. So how does an API take money, when the paying happens on someone else's website, in someone else's time? Instead of you asking "has Ada paid yet?" every few seconds, the payment company calls you and says "Ada just paid". Payments are where you meet webhooks first, because a payment finishes on someone else's website, in someone else's time, and the only reliable way to hear about it is for them to tell you.

This is part 1 of 3. Here we plan the payment, build the payments table, and start a checkout. Part 2 receives Paystack's webhook and marks the order paid exactly once; part 3 sends our own webhooks to a delivery partner.

## Where we stopped
<!-- bite: 1820d495-99f6-46d1-ab44-cc2448fda5d4 -->

Right now, placing an order writes a row and takes the portions. Nobody pays. Ada could order twenty plates of jollof and walk away.

Mama wants it simple: you order, you pay, and only then does the kitchen cook. And when the food is ready, the okada riders from **Okada Riders** (the delivery company Mama works with) should hear about it straight away, without anyone phoning them.

So this lesson has two directions:

1. **Webhooks coming in**: Paystack telling us "this payment succeeded".
2. **Webhooks going out**: us telling Okada Riders "order 42 is ready for pickup".

## Think of it like this
<!-- bite: a028547c-0c9b-439e-8a5c-d4250a0f3d7e -->

Ada buys a plate, but she pays at the bank across the road, not at Mama's table. Mama can't see the bank.

Ada comes back and says "I've paid, see?" and waves a paper. Should Mama believe the paper? Anyone can write on paper.

So Mama and the bank agree on a better way. When someone pays, the bank sends its own messenger to Mama, with a note sealed with a stamp only the bank has. Mama checks the stamp, and then she believes it. If the messenger comes twice with the same note, she doesn't cook twice.

The messenger is the webhook. The stamp is the signature. Ada's paper is the redirect back to our website, and we never trust it by itself.

**Where the picture stops working.** A real messenger knows when he has delivered the note. A webhook doesn't always: the request can be lost, or our server can be down. So the bank keeps sending the same note until Mama says "got it", and Mama must be ready to receive the same note many times.

## Terms used in payments and webhooks
<!-- bite: 3c6ecca4-c6a6-4c36-9d40-df15a8e8595c -->

1. **Payment provider**: This is the company that takes the card or bank transfer and moves the money, here **Paystack**. We never touch card numbers ourselves; the customer types them on Paystack's page.
2. **Checkout**: This is Paystack's payment page. We ask Paystack to start one, and it gives us a link to send the customer to.
3. **Reference**: This is a unique name we give each payment attempt, like `mp-42-0c9e…`. It's how we and Paystack talk about the same payment.
4. **Verify call**: This is an API call we make to Paystack, asking "what really happened to payment `mp-42-…`?" It's our backup when we haven't heard a webhook.

## Step 1: why paying can't happen in one request
<!-- bite: 6a97fcc4-bab7-4b74-bf62-aa8ed92999d8 -->

Every request so far went: request in, work, answer out, done. A payment can't work like that, because the middle part happens somewhere we can't see:

1. Ada asks us to pay for order 42.
2. We ask Paystack to start a checkout. Paystack gives us a link.
3. We send Ada the link. Her app opens Paystack's page.
4. Ada types her card details, and maybe a one-time code from her bank. This could take ten seconds or ten minutes. She might give up.
5. Paystack sends Ada's browser back to our site.
6. Separately, Paystack sends us a webhook: `charge.success` for `mp-42-…`.

Step 5 is tempting. Ada's browser lands on `https://mamaput.example/payment-done?reference=mp-42-…`, so why not mark the order paid right there?

Because anyone can type that URL. Ada (or someone less honest than Ada) can visit it without paying a kobo. And the opposite also happens: Ada pays, closes the tab before the redirect, and never lands on step 5 at all. The redirect is just the browser, and the browser is the customer's.

So, the rule for the whole lesson: **an order becomes paid only when Paystack itself says so**: through a signed webhook, or through a verify call we make to Paystack ourselves.

## Step 2: the table
<!-- bite: e80d6def-57c9-4e06-8e64-f243264fbabc -->

Flyway continues this subject's sequence (`V001`–`V009` already ran; V009 was Idempotency 1's keys and backstop). The next number is V010, for this lesson's table. `src/main/resources/db/migration/V010__payments.sql`:

```sql
CREATE TABLE payments (
  id          bigint  GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id    bigint  NOT NULL REFERENCES orders (id),
  reference   text    NOT NULL UNIQUE,
  amount_kobo integer NOT NULL CHECK (amount_kobo > 0),
  status      text    NOT NULL DEFAULT 'started'
              CHECK (status IN ('started', 'succeeded', 'failed')),
  created_at  timestamptz NOT NULL DEFAULT now(),
  settled_at  timestamptz
);
CREATE INDEX payments_order_id_idx ON payments (order_id);
ALTER TABLE orders ADD COLUMN paid_at timestamptz;
```

Why a separate `payments` table, instead of a `paid` column on the order? Because one order can have **several payment attempts**. Ada starts paying, her card is declined, she tries another card. Each attempt gets its own row and its own reference. The order is paid when one of them succeeds, and `orders.paid_at` records when.

`amount_kobo` is copied onto the payment when it starts. That's the amount we asked for, and part 2 checks Paystack collected exactly that.

The `Order` record gains the nullable column as its last component, and both row mappers (PostgreSQL and in-memory) read it, so the kitchen rule in part 2 and the already-paid check below can read it:

```java
public record Order(long id, long dishId, int quantity, int totalNaira, String status,
                    OffsetDateTime createdAt, Long customerId, OffsetDateTime paidAt) {
```

with `import java.time.OffsetDateTime;` where the record doesn't already carry it, and `"paidAt"` stamped `null` on every new in-memory order.

## Step 3: talking to Paystack — the client, decided out loud
<!-- bite: db42d5a0-200e-47fa-be4c-5fd9255367db -->

Every outside service gets one small file that knows how to talk to it, and the rest of the app talks to that file through a type we own. It's the same idea as the repositories: the orders service doesn't know about SQL, and the payments service won't know about Paystack's URLs.

Three honest ways to make the HTTP calls offer themselves, and the choice is this lesson's first decision:

1. **Spring's `RestClient`** (this subject's choice). Boot 3.5's synchronous client for servlet applications: `RestClient.Builder` is auto-configured by Boot, so the bean below is configuration, not plumbing. It blocks like every other call in this subject's request threads, its response handling is plain methods (`body(Class)`, exceptions on error statuses), and — the testable part — `MockRestServiceServer` can stand in for Paystack in tests, no socket and no network.
2. **The JDK's `HttpClient`**. It works, and it asks for no Spring wiring at all — which is exactly its cost here: no Boot-configured builder, timeouts set per request by hand, JSON written and read by hand around every call. Nothing about it is wrong; it just rebuilds, in our code, the small conveniences `RestClient` already has, and invents a second HTTP vocabulary beside the one every handler in this subject already speaks.
3. **`WebClient`**. The reactive client. It would pull a reactive stack (Reactor and its Netty transport) into a subject that is servlet and blocking from the first lesson to this one, and then ask us to block on its answers anyway at every call site. A reactive mismatch buys nothing here: there is no reactive chain to compose, only "call Paystack, get an answer, continue".

The sibling subjects made the matching choice in their own idioms — a synchronous `httpx` client in Flask, an async one in FastAPI, `fetch` in Express — judged here only on the shape: **one client, built once by the composition root, injected, with a timeout, never a static or a per-request client.** In Spring-land the composition root is a `@Configuration` class and the container owns the bean's lifetime, so there is no `atexit` or lifespan hook to remember: Boot closes the context at process end, and the client with it.

Timeouts are explicit, on the request factory: 5 seconds to connect, 10 to read. Without them, a hanging Paystack hangs Ada's request with it, and every request queued behind hers.

The beans, in `payments/PaystackConfig.java`:

```java
package com.mamaput.mamaput.payments;

import java.time.Duration;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.web.client.RestClient;

@Configuration
public class PaystackConfig {

    @Bean
    RestClient paystackRestClient(RestClient.Builder builder,
                                  @Value("${mama.put.paystack-secret-key:}") String secretKey) {
        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(Duration.ofSeconds(5));
        factory.setReadTimeout(Duration.ofSeconds(10));
        return builder
                .baseUrl("https://api.paystack.co")
                .defaultHeader(HttpHeaders.AUTHORIZATION, "Bearer " + secretKey)
                .defaultHeader(HttpHeaders.CONTENT_TYPE, MediaType.APPLICATION_JSON_VALUE)
                .requestFactory(factory)
                .build();
    }
}
```

with the settings beside the datasource lines in `application.properties`, the secret arriving from the environment and never committed:

```properties
mama.put.paystack-secret-key=${PAYSTACK_SECRET_KEY:}
mama.put.public-url=${PUBLIC_URL:http://localhost:8080}
```

(The `Duration` overloads of the timeout setters and the auto-configured `RestClient.Builder` bean are settings to assert on the pinned line — they head this batch's live-check list, and the shape above is this subject's honest spelling of it.)

First, one new kind of error. So far every error was the client's fault or a broken rule. Now there's a third case: Paystack is down, or slow, or answers nonsense. That's nobody's fault in the request, and the usual status is **502 Bad Gateway**. `ErrorKind` gains `UPSTREAM(502)` — the third new constant this subject has declared in the open, after Security's 429 and 413 — and `UpstreamException` speaks it, with a calm message and our code, never Paystack's text:

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class UpstreamException extends ApiException {

    public UpstreamException(String code) {
        super(ErrorKind.UPSTREAM, code, "We couldn't reach the payment service. Please try again.");
    }
}
```

The seam the rest of the app talks to — our own type, with Paystack's vocabulary kept inside the client:

```java
package com.mamaput.mamaput.payments;

public record SeenPayment(boolean succeeded, int amountKobo, String currency, Integer feesKobo) {
}
```

```java
package com.mamaput.mamaput.payments;

public interface PaymentProvider {

    String startCheckout(String email, int amountKobo, String reference, String callbackUrl);

    SeenPayment verify(String reference);
}
```

And the client itself. One funnel instinct, kept small: each method calls, checks the answer has the shape we need, and translates every transport or status failure into `UpstreamException` at this boundary, so no caller ever sees a Spring web-client exception type:

```java
package com.mamaput.mamaput.payments;

import java.util.Map;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.ResourceAccessException;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientResponseException;

@Component
public class PaystackClient implements PaymentProvider {

    private final RestClient restClient;

    public PaystackClient(RestClient paystackRestClient) {
        this.restClient = paystackRestClient;
    }

    record InitializeData(String authorizationUrl, String reference) {
    }

    record InitializeResponse(boolean status, InitializeData data) {
    }

    record VerifyData(String status, int amount, String currency, Integer fees) {
    }

    record VerifyResponse(boolean status, VerifyData data) {
    }

    @Override
    public String startCheckout(String email, int amountKobo, String reference, String callbackUrl) {
        try {
            InitializeResponse body = restClient.post()
                    .uri("/transaction/initialize")
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(Map.of("email", email, "amount", amountKobo,
                            "reference", reference, "callback_url", callbackUrl))
                    .retrieve()
                    .body(InitializeResponse.class);
            if (body == null || body.data() == null || body.data().authorizationUrl() == null) {
                throw new UpstreamException("payment-provider-bad-response");
            }
            return body.data().authorizationUrl();
        } catch (UpstreamException ex) {
            throw ex;
        } catch (ResourceAccessException | RestClientResponseException ex) {
            throw new UpstreamException("payment-provider-error");
        }
    }

    @Override
    public SeenPayment verify(String reference) {
        try {
            VerifyResponse body = restClient.get()
                    .uri("/transaction/verify/{reference}", reference)
                    .retrieve()
                    .body(VerifyResponse.class);
            if (body == null || body.data() == null) {
                throw new UpstreamException("payment-provider-bad-response");
            }
            return new SeenPayment(body.data().status().equals("success"),
                    body.data().amount(), body.data().currency(), body.data().fees());
        } catch (UpstreamException ex) {
            throw ex;
        } catch (ResourceAccessException | RestClientResponseException ex) {
            throw new UpstreamException("payment-provider-error");
        }
    }
}
```

Three habits in there, and they matter for every outside service, not just Paystack:

1. **A timeout on every call.** The config's factory gives up after 5 seconds connecting and 10 reading. Without it, if Paystack hangs, Ada's request hangs with it.
2. **Validate what comes back.** The nested records are the shape we accept. If Paystack ever changes its response, we get a clear `payment-provider-bad-response`, not a `NullPointerException` somewhere deep in our code.
3. **Don't pass their errors to our customers.** Paystack's error messages are written for us, not for Ada, and can mention things she shouldn't see. She gets a calm problem pointing at no internal detail. (And the secret itself never reaches a log line: the logger from Middleware prints method, path, status, duration and request ID, and this client logs nothing at all — Security 2's secret-free rule, kept by construction.)

`amount` is in kobo. Our stored prices are whole naira (`totalNaira`), so the conversion happens exactly once, here at the boundary in Step 4: an order totalling ₦3,000 is `300000`. Send `3000` and Ada is asked to pay ₦30.

Testing the client needs no Paystack and no network: `MockRestServiceServer` binds to the same `RestClient` bean and answers from a script:

```java
package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withStatus;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;

class PaystackClientTest {

    @Test
    void initializeReturnsTheCheckoutUrl() {
        RestClient restClient = RestClient.create("https://api.paystack.co");
        MockRestServiceServer server = MockRestServiceServer.createServer(restClient);
        server.expect(requestTo("https://api.paystack.co/transaction/initialize"))
                .andRespond(withSuccess(
                        "{\"status\":true,\"data\":{\"authorization_url\":\"https://checkout.paystack.com/abc\",\"reference\":\"mp-42-x\"}}",
                        MediaType.APPLICATION_JSON));

        String url = new PaystackClient(restClient)
                .startCheckout("ada@example.com", 300000, "mp-42-x", "http://localhost:8080/payment-done");

        assertEquals("https://checkout.paystack.com/abc", url);
        server.verify();
    }

    @Test
    void aProviderErrorBecomesAnUpstreamError() {
        RestClient restClient = RestClient.create("https://api.paystack.co");
        MockRestServiceServer server = MockRestServiceServer.createServer(restClient);
        server.expect(requestTo("https://api.paystack.co/transaction/initialize"))
                .andRespond(withStatus(HttpStatus.INTERNAL_SERVER_ERROR));

        PaystackClient client = new PaystackClient(restClient);
        assertThrows(UpstreamException.class, () -> client.startCheckout(
                "ada@example.com", 300000, "mp-42-x", "http://localhost:8080/payment-done"));
        server.verify();
    }
}
```

(`createServer` against a built `RestClient`, and the matchers' exact names, are on the live-check list; the test's job is fixed either way: the client speaks JSON to the right URL and turns a 500 into our 502 problem, with no socket opened. Card data never appears in any of this — the customer types it on Paystack's own page, and our payloads carry email, amount, reference and callback only.)

## Step 4: starting a checkout
<!-- bite: beb6cc5d-0d2e-4c9c-a8a7-64a35659cde5 -->

The customer flow is a new route: "pay for this order". It creates a payment attempt, asks Paystack for a checkout link, and gives the link back.

The payment record and its status vocabulary, in `payments/Payment.java` and `payments/PaymentStatus.java` (the wire strings are the table's, the enum is ours):

```java
package com.mamaput.mamaput.payments;

public enum PaymentStatus {

    STARTED("started"), SUCCEEDED("succeeded"), FAILED("failed");

    private final String wire;

    PaymentStatus(String wire) {
        this.wire = wire;
    }

    public String wire() {
        return wire;
    }

    public static PaymentStatus of(String wire) {
        for (PaymentStatus status : values()) {
            if (status.wire.equals(wire)) {
                return status;
            }
        }
        throw new IllegalArgumentException("unknown payment status: " + wire);
    }
}
```

```java
package com.mamaput.mamaput.payments;

import java.time.OffsetDateTime;

public record Payment(long id, long orderId, String reference, int amountKobo,
                      PaymentStatus status, OffsetDateTime settledAt) {
}
```

The repository behind the usual interface pair — PostgreSQL on `NamedParameterJdbcTemplate`, an in-memory twin for the no-database profile — with `markSucceeded` as the method that matters:

```java
package com.mamaput.mamaput.payments;

import java.util.Optional;

public interface PaymentsRepository {

    Payment create(long orderId, String reference, int amountKobo);

    Optional<Payment> findByReference(String reference);

    boolean markFailed(String reference);

    /** "paid", "already-settled" or "order-was-already-paid" — see the walk-through. */
    String markSucceeded(String reference);
}
```

```java
package com.mamaput.mamaput.payments;

import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.support.TransactionTemplate;

@Repository
@Profile("postgres")
public class PgPaymentsRepository implements PaymentsRepository {

    private static final RowMapper<Payment> ROW_MAPPER = (rs, rowNum) -> new Payment(
            rs.getLong("id"),
            rs.getLong("order_id"),
            rs.getString("reference"),
            rs.getInt("amount_kobo"),
            PaymentStatus.of(rs.getString("status")),
            rs.getObject("settled_at", java.time.OffsetDateTime.class));

    private final NamedParameterJdbcTemplate jdbc;
    private final TransactionTemplate transactions;

    public PgPaymentsRepository(NamedParameterJdbcTemplate jdbc, TransactionTemplate transactions) {
        this.jdbc = jdbc;
        this.transactions = transactions;
    }

    @Override
    public Payment create(long orderId, String reference, int amountKobo) {
        return jdbc.queryForObject(
                "INSERT INTO payments (order_id, reference, amount_kobo) "
                        + "VALUES (:orderId, :reference, :amountKobo) RETURNING *",
                Map.of("orderId", orderId, "reference", reference, "amountKobo", amountKobo),
                ROW_MAPPER);
    }

    @Override
    public Optional<Payment> findByReference(String reference) {
        List<Payment> found = jdbc.query(
                "SELECT * FROM payments WHERE reference = :reference",
                Map.of("reference", reference), ROW_MAPPER);
        return found.isEmpty() ? Optional.empty() : Optional.of(found.get(0));
    }

    @Override
    public boolean markFailed(String reference) {
        return jdbc.update(
                "UPDATE payments SET status = 'failed', settled_at = now() "
                        + "WHERE reference = :reference AND status = 'started'",
                Map.of("reference", reference)) == 1;
    }

    @Override
    public String markSucceeded(String reference) {
        return transactions.execute(status -> {
            List<Long> paid = jdbc.query(
                    "UPDATE payments SET status = 'succeeded', settled_at = now() "
                            + "WHERE reference = :reference AND status = 'started' RETURNING order_id",
                    Map.of("reference", reference), Long.class);
            if (paid.isEmpty()) {
                return "already-settled";
            }
            int orders = jdbc.update(
                    "UPDATE orders SET paid_at = now() WHERE id = :orderId AND paid_at IS NULL",
                    Map.of("orderId", paid.get(0)));
            return orders == 1 ? "paid" : "order-was-already-paid";
        });
    }
}
```

The same trick three times now: a conditional `UPDATE`. `WHERE status = 'started'` means only the **first** caller changes the row. If the webhook arrives twice at the same instant, Postgres locks the row for the first, and the second finds the status already `succeeded` and updates nothing. No double counting, without any "check, then update" race. The `TransactionTemplate` (Data with PostgreSQL 3's boundary, inside the repository job) makes sure the payment and the order change together, or not at all.

The in-memory twin (`@Profile("!postgres")`, a synchronized map keyed by reference) mirrors the same four methods for Testing 1's HTTP tests, and its `markSucceeded` flips the order through a new `OrdersRepository.markPaid(orderId)` — one guarded `UPDATE orders SET paid_at = now() WHERE id = :id AND paid_at IS NULL` in PostgreSQL returning whether this caller set it, the record replaced in the in-memory twin. The interface grows by that one method in this same change.

Now the service. `settle` is written here in full because part 2's webhook and verify call both end up in it, and it is safe to call many times:

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.orders.OrderAlreadyPaidException;
import com.mamaput.mamaput.orders.OrdersService;
import java.lang.System.Logger;
import java.lang.System.Logger.Level;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

@Service
public class PaymentsService {

    private static final Logger LOGGER = System.getLogger(PaymentsService.class.getName());

    private final PaymentsRepository payments;
    private final OrdersService orders;
    private final UsersRepository users;
    private final PaymentProvider provider;
    private final String publicUrl;

    public PaymentsService(PaymentsRepository payments, OrdersService orders, UsersRepository users,
                           PaymentProvider provider,
                           @Value("${mama.put.public-url:http://localhost:8080}") String publicUrl) {
        this.payments = payments;
        this.orders = orders;
        this.users = users;
        this.provider = provider;
        this.publicUrl = publicUrl;
    }

    public record CheckoutStarted(String reference, String checkoutUrl) {
    }

    public CheckoutStarted startCheckout(AuthUser actor, long orderId) {
        var order = orders.get(actor, orderId);          // 404, and already scoped, if it isn't Ada's
        if (order.paidAt() != null) {
            throw new OrderAlreadyPaidException();
        }
        var user = users.findById(actor.id())
                .orElseThrow(() -> new AccountMissingException());
        String reference = "mp-" + order.id() + "-" + UUID.randomUUID();
        int amountKobo = order.totalNaira() * 100;       // stored naira to kobo, at the boundary
        payments.create(order.id(), reference, amountKobo);
        String checkoutUrl = provider.startCheckout(
                user.email(), amountKobo, reference, publicUrl + "/payment-done");
        return new CheckoutStarted(reference, checkoutUrl);
    }

    // The ONE place that marks a payment as succeeded. Both the webhook and the
    // verify call end up here, and it is safe to call many times.
    public String settle(String reference, SeenPayment seen) {
        var found = payments.findByReference(reference);
        if (found.isEmpty()) {
            LOGGER.log(Level.WARNING, "payment for an unknown reference: {0}", reference);
            return "unknown";
        }
        Payment payment = found.get();
        if (!seen.succeeded()) {
            payments.markFailed(reference);
            return "failed";
        }
        if (!"NGN".equals(seen.currency()) || seen.amountKobo() != payment.amountKobo()) {
            LOGGER.log(Level.WARNING,
                    "PAYMENT AMOUNT MISMATCH {0}: expected {1}, got {2} {3}",
                    reference, payment.amountKobo(), seen.amountKobo(), seen.currency());
            return "mismatch";
        }
        String result = payments.markSucceeded(reference);
        if (result.equals("order-was-already-paid")) {
            LOGGER.log(Level.WARNING,
                    "order paid twice, refund needed: {0} order {1}", reference, payment.orderId());
        }
        return result;
    }
}
```

with the two refusals in the established shape — `OrderAlreadyPaidException` in `orders/` (kind `CONFLICT`, code `order-already-paid`, "This order is already paid.") and `AccountMissingException` in `payments/` (kind `CONFLICT`, code `account-missing`, "Your account no longer exists."). The hand-built service tests from Testing 1 grow their constructions in this same change: the orders service test's fakes are untouched, and a payments test builds `PaymentsService` with a fake `PaymentProvider` returning a fixed URL, which is the whole point of the seam.

Look at what `startCheckout` reuses. `orders.get(actor, orderId)` already hides other customers' orders as 404 (Authorization 2), so Bayo can't start paying for Ada's order. The amount comes from **our** database, never from the request: a client that sends `{ "amount": 100 }` has nowhere to put it.

The reference is `mp-` + the order id + a random UUID. Paystack only allows letters, digits, `-`, `.` and `=` in a reference, which is why it's dashes and not underscores. The order id makes it readable in Paystack's dashboard; the random part makes every attempt unique, so Ada's second try doesn't clash with her first.

Now `settle`, the most important function in this lesson. It checks three things before believing a "success":

1. **We know this reference.** A webhook for a payment we never started gets logged and ignored.
2. **The currency and amount are exactly what we asked for.** If someone found a way to pay ₦30 for a ₦3,000 order, this is where it stops. A mismatch is logged loudly, because it should never happen and someone must look.
3. **It hasn't already been counted.** That's inside `markSucceeded` above.

And at the end, one awkward case. Ada opens checkout in two tabs and pays in both. Both succeed at Paystack; she's paid twice. Our database can't undo that, so we log "refund needed" for now — an automatic refund path is later money work, deliberately not smuggled into this lesson. (Also noted honestly: `startCheckout` writes the `started` row before calling Paystack, so a checkout whose initialize call fails 502 leaves a `started` row behind. That is an expired attempt, not a charge — the reference was never handed to a customer — and part 3's hourly safety net will not chase rows younger than the check's window. Writing the row first is still right: the reference must exist before Paystack could ever mention it.)

The route, in `payments/PaymentsController.java`, registered once — this subject's orders were never versioned, so payments follows them, one mount, no legacy/v1/v2 triple:

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresLogin;
import com.mamaput.mamaput.shared.Envelope;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class PaymentsController {

    private final PaymentsService paymentsService;

    public PaymentsController(PaymentsService paymentsService) {
        this.paymentsService = paymentsService;
    }

    @PostMapping("/orders/{orderId}/payments")
    @RequiresLogin
    public ResponseEntity<Envelope<PaymentsService.CheckoutStarted>> startCheckout(
            AuthUser currentUser, @PathVariable long orderId) {
        var started = paymentsService.startCheckout(currentUser, orderId);
        return ResponseEntity.status(201)
                .header("Location", "/orders/" + orderId + "/payments/" + started.reference())
                .body(new Envelope<>(started, null));
    }
}
```

One step before it works end to end, and it is Idempotency 2's filter doing its job: a double-tapped "Pay" must return the same checkout link, not start a second payment, so the filter's scope widens by one pattern. The scope check at the top of `IdempotencyFilter.doFilterInternal` becomes:

```java
        if (!"POST".equals(request.getMethod())
                || !("/orders".equals(request.getRequestURI())
                        || request.getRequestURI().matches("/orders/\\d+/payments"))) {
            chain.doFilter(request, response);
            return;
        }
```

The rest of the filter — identity by the stashed `AuthUser` attribute, raw-byte fingerprint, release on any answer of 400 or more, replay with `Idempotent-Replayed` — is unchanged, and a checkout that 502s upstream releases its key, so the retry can try again. Note what the widening does not do: the webhook route in the next lesson is deliberately **not** in this scope, because Paystack sends no `Idempotency-Key` and no bearer token.

The pin moves with the route table, derived in the open: **39 + 1 (the checkout operation) = 40**, and the audit's login set grows by its mapping (13 public, 6 login, 21 permission now). The contract test's count moves in this same change, exactly as Security 2 moved it:

```java
        assertEquals(40, countOperations(document));   // 39 (Security 2) + 1 checkout operation
```

```bash
curl -X POST http://localhost:8080/orders/42/payments \
  -H "Authorization: Bearer $TOKEN" \
  -H "Idempotency-Key: pay-42-first-try"
```

```json
{
  "data": {
    "reference": "mp-42-0c9e2b7e-3f4a-4d61-9a55-1d2b8e6f7a10",
    "checkout_url": "https://checkout.paystack.com/abc123xyz"
  }
}
```

Open that link in a browser and you'll see Paystack's test checkout. Paystack's docs list the test cards that succeed or fail. Pay with a successful one. Paystack now wants to tell us about it, which brings us to the webhook.

## Worked example 1: starting order 42's checkout
<!-- bite: c3d428d5-e594-4c9d-980a-c02def3eca2e -->

Walk the numbers through, one operation at a time. Order 42 is Ada's, 2 plates at ₦1,500 each, so the stored row says `total_naira` is 3000.

| Step | Working | Result |
|---|---|---|
| Stored total | 2 plates × 1500 naira | **3000 naira** |
| Convert, once, at the boundary | 3000 × 100 | **300000 kobo** |
| Reference | `mp-` + 42 + `-` + a random UUID | `mp-42-0c9e…` |
| Row written | `payments.create(42, reference, 300000)` | one `started` row |
| Provider call | email, `amount` 300000, reference, callback URL | the checkout link |

Predict before the call: if we sent `3000` instead of `300000`, what would Ada be asked to pay? ₦30 — the conversion is the whole ballgame, which is why it lives in exactly one line of `startCheckout` and nowhere else in the app.

## Seeing a payment
<!-- bite: 01ff3c18-4bbc-4a05-9258-1ec3e9155fdf -->

The whole journey of one payment, numbered. This part builds steps 1 to 3; part 2 builds the webhook.

![Paying for order 42: the app records a payments row as started with our reference and the amount in kobo, asks Paystack through a synchronous RestClient with explicit timeouts for a checkout link and answers 201 with it, Ada pays on Paystack page seconds to minutes later, and the redirect back is never trusted while Paystack own signed webhook or our verify call is what settles the payment exactly once.](../../../images/sb7-checkout.svg)

## Worked example 2: the double-tapped Pay button
<!-- bite: a8d0d2cc-6aef-423c-b22d-d71bb1dc53ca -->

Ada taps "Pay" twice — or her phone retries after a tunnel, exactly the Idempotency 2 story, now with money behind it. Same `Idempotency-Key`, same bytes (this route reads no body at all, so the fingerprint is method, path and the empty body):

1. First tap: the filter claims `(Ada, pay-42-first-try)`, `startCheckout` writes the payment row, Paystack answers, the 201 with reference `mp-42-aaa` is stored.
2. Second tap, same key and bytes: the filter finds the finished claim and replays the stored 201 — same reference, same link, `Idempotent-Replayed: true`. `payments` still holds **one** row.
3. A genuinely new tap (Ada declined, taps again, new key): a second `started` row with a new reference `mp-42-bbb`. Two attempts, one order — the table's whole reason for existing.

And if the first tap's Paystack call fails 502? The filter releases the key (release on 400 or more, pinned in Idempotency 2), so the retry under the same key tries again instead of replaying the failure. The `started` row from the failed attempt stays as the record of the try.

## Seeing the double tap
<!-- bite: 96e301a4-e156-4aab-a690-e5a3f757ce98 -->

The same payment, tapped twice, settled once at the door.

![A double-tapped Pay button: the idempotency filter scope widens to the payments route, so the same key and same bytes replay the stored 201 with one payments row and one reference, while a genuinely new tap makes a second attempt row with a new reference.](../../../images/sb7-checkout-retry.svg)

## The Java in this lesson
<!-- bite: ae6676bc-25e7-47ec-bacc-5dea2f97f0d8 -->

1. **`RestClient.Builder` as a bean dependency**: Boot auto-configures the builder, and `builder.baseUrl(...).defaultHeader(...).requestFactory(...).build()` is the whole client configuration in one method. The builder is the seam tests replace.
2. **`SimpleClientHttpRequestFactory` with `Duration` timeouts**: Connect and read timeouts as two separate budgets on the factory every request from this client shares. (The `Duration` overloads are a live-check spelling on the pinned line.)
3. **`retrieve().body(InitializeResponse.class)`**: Synchronous binding to a nested record, with Jackson doing the JSON. A non-2xx status throws before `body(...)` returns, which is why the catch translates `RestClientResponseException` and `ResourceAccessException` — transport failure and HTTP failure, two exception families, one upstream answer.
4. **`"mp-" + order.id() + "-" + UUID.randomUUID()`**: Our reference, provider-legal characters only. The order id is for humans reading Paystack's dashboard; the UUID is what makes attempts collide-proof.
5. **`transactions.execute(status -> ...)` returning the conditional-update verdict**: The repository job's boundary is the lambda body, and the row-count answers ("paid" / "already-settled") come back out of the transaction as its result.
6. **`request.getRequestURI().matches("/orders/\\d+/payments")` in the filter scope**: The one widened pattern. Scope is still an allow-list of exact shapes — widening it to "all POSTs" would claim keys for routes that never asked.

## Your project so far
<!-- bite: 29659699-f15e-487f-83f0-ae9bc8e3fd0a -->

```text
mama-put/
├── src/main/resources/
│   ├── db/migration/
│   │   └── V010__payments.sql            ← NEW: payments; orders.paid_at
│   └── application.properties            ← + paystack secret (env), public-url
└── src/main/java/com/mamaput/mamaput/
    ├── shared/
    │   ├── ErrorKind.java                ← + UPSTREAM(502)
    │   └── IdempotencyFilter.java        ← scope widens to /orders/{id}/payments
    ├── orders/
    │   ├── Order.java                    ← + nullable paidAt (last component)
    │   ├── OrderAlreadyPaidException.java ← NEW: conflict order-already-paid
    │   └── OrdersRepository.java         ← + markPaid(orderId)
    └── payments/
        ├── Payment.java · PaymentStatus.java ← NEW: attempt record, status vocabulary
        ├── SeenPayment.java              ← NEW: what the provider says it saw
        ├── PaymentProvider.java          ← NEW: the seam services talk to
        ├── PaystackClient.java           ← NEW: RestClient calls, upstream translation
        ├── PaystackConfig.java           ← NEW: RestClient bean, timeouts, bearer secret
        ├── PaymentsRepository.java       ← NEW: create/find/markFailed/markSucceeded
        ├── PgPaymentsRepository.java     ← NEW @Profile("postgres"): conditional settle tx
        ├── InMemoryPaymentsRepository.java ← NEW @Profile("!postgres"): synchronized twin
        ├── PaymentsService.java          ← NEW: startCheckout, settle
        ├── AccountMissingException.java · UpstreamException.java ← NEW
        └── PaymentsController.java       ← NEW: POST /orders/{orderId}/payments (pin 40)
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: f8b606d7-4d66-41fc-a81f-e2f5439f2a29 -->

1. **Trusting the redirect.** Anyone can type `payment-done?reference=…`. The order becomes paid only through Paystack's signed webhook or our own verify call.
2. **A static or per-request HTTP client.** Its lifetime is invisible and tests can't swap it. Build the `RestClient` once as a bean in the configuration class, inject it, and let the container own it.
3. **No timeout.** A hanging Paystack hangs Ada's request and every request queued behind hers. Connect and read timeouts on the factory, always.
4. **Passing Paystack's error text to customers.** It was written for us. Ours is a calm problem pointing at no internal detail, 502 with our codes.
5. **Sending naira where kobo belongs.** The conversion happens once, at this boundary. Everywhere else the app speaks stored naira.
6. **Starting a second payment on a double tap.** The filter's scope must cover the payments route, and the service must refuse an already-paid order — the door and the rule, both.

## Check your understanding
<!-- bite: e55a45ea-24fd-4e78-bb07-b20edfbbed2a -->

Try each one before you open the answer.

1. <!-- q: open id="690c8376" -->
   Ada pays, then closes the tab before Paystack redirects her back. Is her order marked paid? How?

   <details><summary>Answer</summary>

   Yes. The redirect never happens, but Paystack still sends the `charge.success` webhook to our server, and that's what marks it paid. The redirect was never part of the truth.

   </details>

2. <!-- q: exact id="fc3dfdbc" answer="250000" accept="250,000" -->
   Bayo's order is 1 plate at ₦2,500. Paystack counts in kobo (₦1 = 100 kobo). What `amount` do we send when starting the checkout?

   <details><summary>Answer</summary>

   ₦2,500 = 250,000 kobo — our stored `totalNaira` (2500) converted once at the provider boundary: $2500 \times 100 = 250000$.

   </details>

3. <!-- q: mcq id="f92d867a" -->
   Why does each payment attempt get a reference we make, like `mp-42-0c9e…`, instead of using the order id?

   - [x] One order can have several payment attempts, and each needs its own name
   - [ ] Paystack refuses numbers
   - [ ] It hides the order id from Ada
   - [ ] It makes the amount harder to change

   <details><summary>Answer</summary>

   One order can have several attempts (a card declined, then a transfer). Our own unique reference names each attempt, and it's how we and Paystack talk about the same one.

   </details>

4. <!-- q: mcq id="1fe2e93a" -->
   Paystack takes 30 seconds to answer `initialize`. What should our Paystack client do?

   - [x] Give up at its read timeout and raise an upstream error, answered 502
   - [ ] Wait as long as it takes
   - [ ] Answer 201 and hope
   - [ ] Retry in a loop until it answers

   <details><summary>Answer</summary>

   A call to an outside service gets timeouts (5 seconds connect, 10 reading, on the request factory) and a clear error, here our `UPSTREAM` kind, answered 502.

   </details>

5. <!-- q: open id="5bae609e" -->
   Why does only `PaystackClient` know Paystack's URLs, with the rest of the app talking to a `PaymentProvider` interface?

   <details><summary>Answer</summary>

   So switching or faking the provider touches one file. Tests hand the service a fake provider, or bind a `MockRestServiceServer` to the real client, and the rest of the app never learns Paystack's details. It's the repository idea again, for an outside service — with the `RestClient` itself a bean, never static.

   </details>

6. <!-- q: exact id="70c47959" answer="40" -->
   The pin was 39 operations after Security 2. This lesson adds the checkout route on one unversioned mount, login-gated. What does the contract test assert now, and what happens to the counts?

   <details><summary>Answer</summary>

   40 = 39 + 1, with the login set growing 5 to 6 (13 public + 6 login + 21 permission), derived in the same change that adds the handler.

   </details>

## Practice
<!-- bite: 95ca26cf-7113-49a5-85d7-226de542e87a -->

1. Write the in-memory payments repository's four methods for this lesson, mirroring `PgPaymentsRepository` over a synchronized map, including the `markPaid` flip through the orders twin.
2. With a Paystack **test** secret key in the environment, start a checkout for one of your orders and open the link.

**Done when** `POST /orders/{orderId}/payments` returns a Paystack checkout link, the `payments` table has one `started` row with the amount in kobo, a second attempt for the same order makes a second row with a new reference, and a retried tap with the same `Idempotency-Key` returns the same reference.

## Before moving on
<!-- bite: bbc669ec-8f01-42a7-8339-452f26fe6037 -->

A customer can now start paying: a payment row with our own reference, a checkout link from Paystack, and an amount in kobo.

But when Ada finishes paying, nothing on our side changes. The order stays unpaid.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/039-payments-and-webhooks-2|Payments and Webhooks 2: Receiving Paystack's Webhook]]. Reading the raw body, checking the signature, and marking the order paid exactly once, however many times the webhook arrives.

## Related
<!-- bite: 5d104570-c58a-42bf-a52b-fbd19e8a2fd5 -->

- [[backend/frameworks/spring-boot/04-who-can-do-what/037-testing-2|Previous: Testing 2]]
- [[backend/frameworks/spring-boot/04-who-can-do-what/035-idempotency-2|Idempotency 2]] — the filter whose scope this lesson widens

## About this lesson
<!-- bite: 8f47be63-a629-495a-9f7b-ce68cc2cef76 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1: Starting a Checkout]]. Written from that lesson in Spring idiom (Spring's synchronous `RestClient` as a Boot-configured bean chosen aloud over the JDK `HttpClient` and over reactive `WebClient`, with factory timeouts and `MockRestServiceServer` tests; `UPSTREAM(502)` added to `ErrorKind`; `V010__payments` continuing the Flyway sequence after `V009`; `settle` written whole here as the one exactly-once door; the payments route widening Idempotency 2's filter scope by one pattern), against the post-Testing-2 state (pin 39 → 40, login set 5 → 6), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the kobo arithmetic, pin derivation and double-tap counts were modelled in the batch diagram script (`scripts/diagrams/spring_batch7.py`, asserted before drawing) — but no Maven resolution, no `RestClient` call, no `MockRestServiceServer` binding and no HTTP answer was observed, there being no Spring jars locally and no network installs; `RestClient.Builder` auto-configuration, the `Duration` timeout overloads, `createServer` against a built client and the matcher names head this batch's live-check list. Lessons pin `postgres:17`; the `V010` SQL was also run on a labelled scratch `postgres:16-alpine` (the official `postgres:17` run is queued live).
- **Level:** Intermediate → Advanced. Lesson 38, part 1 of 3 on payments and webhooks, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers why a payment spans several requests and why the redirect can't be trusted, payment attempts with our own references, a `RestClient` Paystack client with timeouts and checked responses chosen aloud over `HttpClient` and `WebClient`, and starting a checkout behind login and idempotency.
