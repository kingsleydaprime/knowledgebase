---
id: 537079fe-f6fb-4753-9356-5219f518c735
---

# Payments and Webhooks 1: Starting a Checkout

**A webhook is an HTTP request that another system sends to your server when something happens on its side.**

## Before you start
<!-- bite: ac331154-e08d-4c3b-ad97-94bb5f8e9976 -->

You should have the orders and the tests from [[backend/frameworks/spring-boot/04-who-can-do-what/037-testing-2|Testing 2]].

After this lesson you will be able to:

1. Say why a payment can't be finished inside one request.
2. Call another company's API from Spring, with time limits and a clear answer when it fails.
3. Start a payment with a price that comes from your own database.
4. Work on payments without real money, with a small fake Paystack on your own computer.

## What a webhook is
<!-- bite: 5c5d757c-df51-42d2-aaa3-353a0697ae48 -->

When Ada pays with her card, she does it on the website of a payment company. We can't see that website. How do we find out that she paid?

We could ask the company every few seconds: "Has she paid? And now?" It's better the other way round. *They* call *us* when the money has come in. For once, our server isn't the one that asks. It's the one that gets told.

This is part 1 of 3. Today we send Ada to the payment page. In part 2 we receive the webhook. In part 3 we send webhooks ourselves.

## Where we stopped
<!-- bite: 1820d495-99f6-46d1-ab44-cc2448fda5d4 -->

Ada can place an order, and it takes the plates from the pot. But nobody pays. She could order twenty plates of jollof and never come.

Mama wants it like this: you order, you pay, and only then does she cook.

## Think of it like this
<!-- bite: a028547c-0c9b-439e-8a5c-d4250a0f3d7e -->

Ada buys a plate, but she pays at the bank across the road. Mama can't see the bank from her table.

Ada comes back, waves a piece of paper and says "I've paid!" Should Mama believe it? Anyone can write on a piece of paper.

So Mama makes a deal with the bank. When somebody pays, the bank sends its own messenger. He brings a note with a stamp that only the bank has. Mama checks the stamp, and then she cooks.

The messenger is the webhook. Ada's piece of paper is her browser coming back to our website. It's nice to see, but it proves nothing.

**Where the picture stops working.** A messenger who gets lost would tell the bank. A webhook can get lost without a sound. So the bank sends it again and again until Mama says "got it", and Mama may hear the same news twice.

## Terms used in payments and webhooks
<!-- bite: 3c6ecca4-c6a6-4c36-9d40-df15a8e8595c -->

1. **Payment company**: Takes the card or the bank transfer and moves the money. Ours is **Paystack**, which works in Nigeria. Ada types her card number on their page, so we never see it.
2. **Checkout**: The page where she pays. We ask Paystack for one, and get back a link.
3. **Reference**: Our own name for one try to pay, like `mp-42-0c9e…`. We and Paystack both use it to talk about the same payment.
4. **Kobo**: The small coin of the naira. ₦1 is 100 kobo. Paystack counts in kobo.

## Step 1: why one request isn't enough
<!-- bite: 6a97fcc4-bab7-4b74-bf62-aa8ed92999d8 -->

Here's everything that has to happen:

1. Ada taps **Pay**. Her app calls our API.
2. We ask Paystack for a checkout, and give her the link.
3. She types her card number on Paystack's page. Maybe the bank sends a code to her phone.
4. Paystack sends her browser back to our website.
5. Paystack tells our server what happened.

Step 3 takes as long as Ada takes: a minute, or ten. We can't keep a request open for that. So paying is several requests, and we need a place to remember where we are.

Step 4 can't be trusted. Ada could type that address herself. Or she pays, and her battery dies before she comes back. Only step 5 counts.

## Step 2: a table for payments
<!-- bite: e80d6def-57c9-4e06-8e64-f243264fbabc -->

`src/main/resources/db/migration/V011__payments.sql`:

```sql
CREATE TABLE payments (
  id          bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id    bigint      NOT NULL REFERENCES orders (id),
  reference   text        NOT NULL UNIQUE,
  amount_kobo integer     NOT NULL CHECK (amount_kobo > 0),
  status      text        NOT NULL DEFAULT 'started'
              CHECK (status IN ('started', 'succeeded', 'failed')),
  created_at  timestamptz NOT NULL DEFAULT now(),
  settled_at  timestamptz
);
CREATE INDEX payments_order_id_idx ON payments (order_id);

ALTER TABLE orders ADD COLUMN paid_at timestamptz;
```

Why isn't this just a column in `orders`? Because Ada may need more than one try. Her first card is refused, so she takes another. That's one order with two payments, and each has its own reference.

`paid_at` in `orders` answers the kitchen's question: may I cook this?

Every `Order` in Java now needs that column too. Add `OffsetDateTime paidAt` as the last field of the record `Order`. The compiler then shows you every place that builds one. In `PgOrdersRepository`, add `paid_at` to `COLUMNS`, and this line to `toOrder`:

```java
                rs.getObject("paid_at", OffsetDateTime.class));
```

A new order gets `null` there. Everywhere else, pass on `paidAt()` of the old one.

## Step 3: settings, and a bean that can call Paystack
<!-- bite: 25afd6cf-f8be-426f-8708-cc97419d3e84 -->

In `application.properties`:

```properties
mama.put.paystack-url=${PAYSTACK_URL:http://localhost:9090}
mama.put.paystack-secret=${PAYSTACK_SECRET_KEY:}
mama.put.website=${WEBSITE:https://mamaput.example}
```

Look at the first line. If you set nothing, the app talks to your own computer, and not to the real Paystack. That's on purpose. Forgetting a setting should never move real money.

The secret key is different. It has no default, and without it the app doesn't start. Tests need one as well, so put `mama.put.paystack-secret=only-for-tests` into the test settings from Testing 2.

`payments/PaystackConfig.java`:

```java
package com.mamaput.mamaput.payments;

import java.net.http.HttpClient;
import java.time.Duration;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.client.JdkClientHttpRequestFactory;
import org.springframework.web.client.RestClient;

@Configuration
public class PaystackConfig {

    @Bean
    public RestClient paystackRestClient(@Value("${mama.put.paystack-url}") String url,
                                         @Value("${mama.put.paystack-secret}") String secret) {
        if (secret.isBlank()) {
            throw new IllegalStateException("PAYSTACK_SECRET_KEY must be set");
        }
        var connection = new JdkClientHttpRequestFactory(
                HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(3)).build());
        connection.setReadTimeout(Duration.ofSeconds(10));
        return RestClient.builder()
                .baseUrl(url)
                .defaultHeader("Authorization", "Bearer " + secret)
                .requestFactory(connection)
                .build();
    }
}
```

`RestClient` is Spring's tool for calling other servers. The two time limits matter most. Without them, one slow answer from Paystack would hold our request for minutes, and a few hundred of those would hold everything.

## Step 4: the client
<!-- bite: db42d5a0-200e-47fa-be4c-5fd9255367db -->

The rest of our app shouldn't know about Paystack. It only knows this, `payments/PaymentProvider.java`:

```java
package com.mamaput.mamaput.payments;

/** The company that takes the money. Nobody else in the app knows which one it is. */
public interface PaymentProvider {

    /** Returns the address of the page where the customer pays. */
    String startCheckout(String email, int amountKobo, String reference);
}
```

`payments/PaystackClient.java` is the only class that knows their addresses and their JSON:

```java
package com.mamaput.mamaput.payments;

import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.Map;
import java.util.function.Supplier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

@Component
public class PaystackClient implements PaymentProvider {

    private static final Logger LOG = LoggerFactory.getLogger(PaystackClient.class);

    private final RestClient paystack;
    private final String website;

    public PaystackClient(RestClient paystackRestClient, @Value("${mama.put.website}") String website) {
        this.paystack = paystackRestClient;
        this.website = website;
    }

    // Paystack puts every answer into the same envelope: {"status": true, "message": "…", "data": {…}}
    record StartAnswer(StartData data) {
    }

    record StartData(@JsonProperty("authorization_url") String authorizationUrl) {
    }

    @Override
    public String startCheckout(String email, int amountKobo, String reference) {
        StartAnswer answer = ask(() -> paystack.post()
                .uri("/transaction/initialize")
                .contentType(MediaType.APPLICATION_JSON)
                .body(Map.of("email", email, "amount", amountKobo, "currency", "NGN",
                        "reference", reference, "callback_url", website + "/payment-done"))
                .retrieve()
                .body(StartAnswer.class));
        if (answer == null || answer.data() == null || answer.data().authorizationUrl() == null) {
            LOG.warn("Paystack started {} without a link", reference);
            throw new PaymentCompanyException();
        }
        return answer.data().authorizationUrl();
    }

    /** Too slow, not there, an error, or not JSON: for our customer it's all the same problem. */
    private static <T> T ask(Supplier<T> question) {
        try {
            return question.get();
        } catch (RestClientException ex) {
            LOG.warn("Paystack call failed: {}", ex.getClass().getSimpleName());   // not their text, and never the key
            throw new PaymentCompanyException();
        }
    }
}
```

And our own error, `payments/PaymentCompanyException.java`:

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class PaymentCompanyException extends ApiException {

    public PaymentCompanyException() {
        super(ErrorKind.BAD_GATEWAY, "payment-company-problem",
                "We couldn't reach the payment company. Please try again in a moment.");
    }
}
```

`BAD_GATEWAY(502)` is new in the enum `ErrorKind`. 502 says: "I'm fine, but somebody behind me isn't."

## Step 4: reading the client
<!-- bite: 356562f1-9198-4a1d-ae85-d0e75d36fc51 -->

Everything that can go wrong ends up in one place, `ask`. Paystack is too slow, or not there, or answers 500, or sends something that isn't JSON: Spring throws a `RestClientException` for each of these. Ada can't do anything about the difference, so she gets one clear answer.

We log only the *name* of the error. The full text could hold parts of the request, and logs are read by many people.

Then there's the `if`. An answer can be perfect JSON and still have no link in it. Never pass on something from outside without looking at it.

**We don't try again by ourselves.** It's tempting, but Ada is waiting, and three tries of 10 seconds are half a minute. She can tap again.

## Step 5: starting a payment
<!-- bite: beb6cc5d-0d2e-4c9c-a8a7-64a35659cde5 -->

First the row in Java, `payments/Payment.java`:

```java
package com.mamaput.mamaput.payments;

/** One try to pay for one order. An order can have several. */
public record Payment(long id, long orderId, String reference, int amountKobo, String status) {
}
```

The repository has one method for now, `payments/PaymentsRepository.java`:

```java
package com.mamaput.mamaput.payments;

public interface PaymentsRepository {

    Payment create(long orderId, String reference, int amountKobo);
}
```

```java
package com.mamaput.mamaput.payments;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgPaymentsRepository implements PaymentsRepository {

    private static final String COLUMNS = "id, order_id, reference, amount_kobo, status";

    private final NamedParameterJdbcTemplate jdbc;

    public PgPaymentsRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    private static Payment toPayment(ResultSet rs) throws SQLException {
        return new Payment(rs.getLong("id"), rs.getLong("order_id"), rs.getString("reference"),
                rs.getInt("amount_kobo"), rs.getString("status"));
    }

    @Override
    public Payment create(long orderId, String reference, int amountKobo) {
        return jdbc.queryForObject(
                "INSERT INTO payments (order_id, reference, amount_kobo) "
                        + "VALUES (:orderId, :reference, :amountKobo) RETURNING " + COLUMNS,
                Map.of("orderId", orderId, "reference", reference, "amountKobo", amountKobo),
                (rs, rowNum) -> toPayment(rs));
    }
}
```

```java
package com.mamaput.mamaput.payments;

import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryPaymentsRepository implements PaymentsRepository {

    private final Map<String, Payment> byReference = new LinkedHashMap<>();
    private long nextId = 1;

    @Override
    public synchronized Payment create(long orderId, String reference, int amountKobo) {
        Payment payment = new Payment(nextId++, orderId, reference, amountKobo, "started");
        byReference.put(reference, payment);
        return payment;
    }
}
```

`orders/OrderAlreadyPaidException.java`:

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class OrderAlreadyPaidException extends ApiException {

    public OrderAlreadyPaidException() {
        super(ErrorKind.CONFLICT, "order-already-paid", "This order is already paid.");
    }
}
```

What we send back, `payments/CheckoutStarted.java`:

```java
package com.mamaput.mamaput.payments;

public record CheckoutStarted(String reference, String checkoutUrl) {
}
```

And the work itself, `payments/PaymentsService.java`:

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrderAlreadyPaidException;
import com.mamaput.mamaput.orders.OrdersService;
import java.util.UUID;
import org.springframework.stereotype.Service;

@Service
public class PaymentsService {

    private final PaymentsRepository payments;
    private final OrdersService orders;
    private final UsersRepository users;
    private final PaymentProvider provider;

    public PaymentsService(PaymentsRepository payments, OrdersService orders,
                           UsersRepository users, PaymentProvider provider) {
        this.payments = payments;
        this.orders = orders;
        this.users = users;
        this.provider = provider;
    }

    public CheckoutStarted startCheckout(AuthUser actor, long orderId) {
        Order order = orders.get(actor, orderId);   // 404 if it's somebody else's
        if (order.paidAt() != null) {
            throw new OrderAlreadyPaidException();
        }
        String email = users.findById(actor.id()).orElseThrow().email();
        String reference = "mp-" + orderId + "-" + UUID.randomUUID();
        int amountKobo = order.totalNaira() * 100;
        payments.create(orderId, reference, amountKobo);   // first our own note, then the call
        return new CheckoutStarted(reference, provider.startCheckout(email, amountKobo, reference));
    }
}
```

## Seeing a payment
<!-- bite: 01ff3c18-4bbc-4a05-9258-1ec3e9155fdf -->

![Starting a payment for order 42. The app saves a payments row, asks Paystack for a checkout with the amount in kobo, and gives the link to Ada. She pays on Paystack's page. Her browser comes back, which proves nothing. Then Paystack's webhook tells our server, and that is what counts.](../../../images/sb7-checkout.svg)

Three decisions in the service are worth a second look.

**The price comes from our order.** The app never sends us an amount. If it did, somebody would send 1 kobo.

**We write first and call second.** Say it were the other way round, and our app crashed in between. Then Paystack would have a payment that we know nothing about. This way, the worst case is a row that says `started`, and nobody ever pays it. That's harmless.

**The call isn't inside a transaction.** A transaction holds a database connection. Paystack may take 10 seconds, and we only have a few connections. Ten slow payments would then stop the whole shop.

Whoever may see an order may also pay for it. So Tunde from the kitchen can pay for Ada. Nobody has ever complained that somebody else paid.

## Step 6: the route, and the double tap
<!-- bite: a8d0d2cc-6aef-423c-b22d-d71bb1dc53ca -->

`payments/PaymentsController.java`:

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresLogin;
import com.mamaput.mamaput.shared.Envelope;
import com.mamaput.mamaput.shared.IdempotencyFilter;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.constraints.Pattern;
import org.springframework.http.ResponseEntity;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Payments")
@RestController
@Validated
public class PaymentsController {

    private final PaymentsService paymentsService;

    public PaymentsController(PaymentsService paymentsService) {
        this.paymentsService = paymentsService;
    }

    @Operation(summary = "Start paying for an order. Send the customer to checkoutUrl.")
    @PostMapping("/orders/{orderId}/payments")
    @RequiresLogin
    public ResponseEntity<Envelope<CheckoutStarted>> startCheckout(AuthUser currentUser,
            @PathVariable long orderId,
            @RequestHeader(IdempotencyFilter.KEY)
            @Pattern(regexp = "[A-Za-z0-9_-]{8,128}",
                    message = "Idempotency-Key must be 8 to 128 letters, digits, - or _") String idempotencyKey) {
        CheckoutStarted started = paymentsService.startCheckout(currentUser, orderId);
        return ResponseEntity.status(201).body(new Envelope<>(started, null));
    }
}
```

Ada taps **Pay** twice, because the page is slow. We don't want two payments for that. We already have a tool for it: the filter from [[backend/frameworks/spring-boot/04-who-can-do-what/035-idempotency-2|Idempotency 2]]. It only knows `/orders`, so teach it a second route. In `IdempotencyFilter`:

```java
    // The POSTs that must not happen twice: placing an order, and starting to pay for one.
    private static final Pattern ROUTES = Pattern.compile("/orders|/orders/\\d+/payments");
```

and in the big `if`, `!ROUTES.contains(...)` becomes:

```java
        if (key == null || !request.getMethod().equals("POST") || !ROUTES.matcher(request.getRequestURI()).matches()
```

`\\d+` means "one or more digits".

## Seeing the double tap
<!-- bite: 96e301a4-e156-4aab-a690-e5a3f757ce98 -->

![Two taps on Pay. The same key: the second tap gets the saved answer again, so there is one row in payments and one reference. A new key: a second row with its own reference, which is right when the first card was refused.](../../../images/sb7-checkout-retry.svg)

## Step 7: the tests
<!-- bite: de46b731-e84f-4295-a155-97d4214b7a90 -->

The first test needs no fake server. `MockRestServiceServer` sits inside the `RestClient` and answers for Paystack. `payments/PaystackClientTest.java`:

```java
package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.content;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withServerError;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.http.MediaType;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;

class PaystackClientTest {

    private final RestClient.Builder builder = RestClient.builder().baseUrl("https://paystack.test");
    private final MockRestServiceServer paystack = MockRestServiceServer.bindTo(builder).build();
    private final PaystackClient client = new PaystackClient(builder.build(), "https://mamaput.example");

    private String start() {
        return client.startCheckout("ada@example.com", 300_000, "mp-42-x");
    }

    @Test
    void sendsTheAmountAndReturnsTheLink() {
        paystack.expect(requestTo("https://paystack.test/transaction/initialize"))
                .andExpect(content().json("""
                        {"email": "ada@example.com", "amount": 300000, "reference": "mp-42-x"}"""))
                .andRespond(withSuccess("""
                        {"status": true, "data": {"authorization_url": "https://pay.test/abc"}}""",
                        MediaType.APPLICATION_JSON));
        assertEquals("https://pay.test/abc", start());
    }

    @ParameterizedTest
    @ValueSource(strings = {"{}", "{\"data\": {}}", "not JSON", ""})
    void aStrangeAnswerIsOurOwnError(String answer) {
        paystack.expect(requestTo("https://paystack.test/transaction/initialize"))
                .andRespond(withSuccess(answer, MediaType.APPLICATION_JSON));
        assertThrows(PaymentCompanyException.class, this::start);
    }

    @Test
    void theirErrorIsOurOwnError() {
        paystack.expect(requestTo("https://paystack.test/transaction/initialize")).andRespond(withServerError());
        assertThrows(PaymentCompanyException.class, this::start);
    }
}
```

The second one checks the price. Here the whole client is replaced. `payments/StartPaymentTest.java`:

```java
package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.anyInt;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

@SpringBootTest
class StartPaymentTest {

    @Autowired
    PaymentsService payments;

    @Autowired
    OrdersService orders;

    @Autowired
    TestUsers testUsers;

    @MockitoBean
    PaymentProvider provider;

    AuthUser ada;
    Order order;

    @BeforeEach
    void adaOrders() {
        ada = testUsers.add(Role.CUSTOMER);
        order = orders.place(ada, new PlaceOrder(1, 1), UUID.randomUUID().toString());
    }

    @Test
    void asksForOurPriceInKobo() {
        when(provider.startCheckout(anyString(), anyInt(), anyString())).thenReturn("https://pay.test/abc");
        CheckoutStarted started = payments.startCheckout(ada, order.id());
        assertEquals("https://pay.test/abc", started.checkoutUrl());
        assertTrue(started.reference().startsWith("mp-" + order.id() + "-"));
        verify(provider).startCheckout(anyString(), eq(order.totalNaira() * 100), eq(started.reference()));
    }

    @Test
    void nobodyPaysForAnotherCustomersOrder() {
        AuthUser bayo = testUsers.add(Role.CUSTOMER);
        assertThrows(OrderNotFoundException.class, () -> payments.startCheckout(bayo, order.id()));
        verifyNoInteractions(provider);
    }
}
```

`@MockitoBean` has a price. Spring keeps a started app for the next test class, but only if that class needs exactly the same one. Every new combination starts one more app, and each app opens 10 database connections right away. PostgreSQL allows 100, and our tests ran out of them. The error was `FATAL: sorry, too many clients already`. So let the tests open a connection only when they need it. Add this to the test settings:

```properties
spring.datasource.hikari.minimum-idle=0
```

There's one new route, so three older tests must hear about it:

1. **`RouteAuditTest`**: Add `"POST /orders/{orderId}/payments"` to the routes that need a login. There are 40 now.
2. **`OpenApiContractTest`**: 40 operations.
3. **`PermissionsTableTest`**: One more line in the table:

```text
            POST   /orders/{orderId}/payments  | 401    | in       | in    | in
```

## Trying it, with a Paystack of your own
<!-- bite: c3d428d5-e594-4c9d-980a-c02def3eca2e -->

Paystack gives every shop a test key, and with it you can try payments without real money. For this course we don't even need that. We write a tiny Paystack ourselves. It works without internet, and it can do something the real one can't: be slow or broken when we want it to.

Make the folder `tools` next to `src`, and save this as `tools/FakePaystack.java`. It's a toy, so you may copy it without studying every line:

```java
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** A toy Paystack for your own computer. No money, no internet. Start it with: java tools/FakePaystack.java */
public class FakePaystack {

    record Sale(String email, int amount, String status) {
    }

    static final int PORT = Integer.parseInt(setting("FAKE_PAYSTACK_PORT", "9090"));
    static final String SECRET = setting("PAYSTACK_SECRET_KEY", "demo-paystack-secret");
    static final Map<String, Sale> SALES = new ConcurrentHashMap<>();
    static volatile String mood = "normal";   // or "slow", or "broken"

    public static void main(String[] args) throws IOException {
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", PORT), 0);
        server.setExecutor(Executors.newVirtualThreadPerTaskExecutor());
        server.createContext("/transaction/initialize", FakePaystack::initialize);
        server.createContext("/pay/", FakePaystack::pay);
        server.createContext("/mood/", call -> {
            mood = lastPart(call);
            answer(call, 200, "text/plain", "I'm " + mood + " now\n");
        });
        server.start();
        System.out.println("Fake Paystack listens on http://localhost:" + PORT);
    }

    static void initialize(HttpExchange call) throws IOException {
        if (refused(call)) {
            return;
        }
        String body = new String(call.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);
        String reference = field(body, "reference");
        Sale sale = new Sale(field(body, "email"), Integer.parseInt(field(body, "amount")), "abandoned");
        if (SALES.putIfAbsent(reference, sale) != null) {
            answer(call, 400, "application/json", "{\"status\":false,\"message\":\"Duplicate Transaction Reference\"}");
            return;
        }
        answer(call, 200, "application/json", """
                {"status":true,"message":"Authorization URL created","data":{
                "authorization_url":"http://localhost:%d/pay/%s","reference":"%s"}}""".formatted(PORT, reference, reference));
    }

    /** GET shows the page. POST is the customer pressing a button: ?card=good or ?card=bad. */
    static void pay(HttpExchange call) throws IOException {
        String reference = lastPart(call);
        Sale sale = SALES.get(reference);
        if (sale == null) {
            answer(call, 404, "text/plain", "I don't know this payment\n");
            return;
        }
        if (call.getRequestMethod().equals("POST")) {
            boolean good = "card=good".equals(call.getRequestURI().getQuery());
            SALES.put(reference, new Sale(sale.email(), sale.amount(), good ? "success" : "failed"));
            answer(call, 200, "text/html", "<h1>Card " + (good ? "accepted" : "declined") + "</h1>\n");
            return;
        }
        answer(call, 200, "text/html", """
                <h1>Fake Paystack: no real money</h1>
                <p>%s pays %.2f naira</p>
                <form method="post" action="?card=good"><button>Pay with a good card</button></form>
                <form method="post" action="?card=bad"><button>Pay with a bad card</button></form>
                """.formatted(sale.email(), sale.amount() / 100.0));
    }

    /** True if we already answered: the key is wrong, or we're in a bad mood. */
    static boolean refused(HttpExchange call) throws IOException {
        if (mood.equals("slow")) {
            try {
                Thread.sleep(30_000);
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
        }
        if (mood.equals("broken")) {
            answer(call, 500, "text/html", "<h1>Something broke at our side</h1>");
            return true;
        }
        if (!("Bearer " + SECRET).equals(call.getRequestHeaders().getFirst("Authorization"))) {
            answer(call, 401, "application/json", "{\"status\":false,\"message\":\"Invalid key\"}");
            return true;
        }
        return false;
    }

    /** Good enough for a toy: finds "name":"value" or "name":123. A real program uses a JSON library. */
    static String field(String json, String name) {
        Matcher found = Pattern.compile("\"" + name + "\"\\s*:\\s*\"?([^\",}]*)").matcher(json);
        return found.find() ? found.group(1) : "";
    }

    static String lastPart(HttpExchange call) {
        String path = call.getRequestURI().getPath();
        return path.substring(path.lastIndexOf('/') + 1);
    }

    static void answer(HttpExchange call, int status, String type, String text) throws IOException {
        byte[] bytes = text.getBytes(StandardCharsets.UTF_8);
        call.getResponseHeaders().set("Content-Type", type + "; charset=utf-8");
        call.sendResponseHeaders(status, bytes.length);
        call.getResponseBody().write(bytes);
        call.close();
        System.out.println(call.getRequestMethod() + " " + call.getRequestURI() + " -> " + status);
    }

    static String setting(String name, String otherwise) {
        String value = System.getenv(name);
        return value == null || value.isBlank() ? otherwise : value;
    }
}
```

It isn't part of our app. Maven doesn't build it, and it never goes to a real server. Java can run a single file directly:

```bash
java tools/FakePaystack.java
```

Leave it running in one terminal. In another one, start the app with the same key:

```bash
export PAYSTACK_SECRET_KEY=demo-paystack-secret
./mvnw spring-boot:run -Dspring-boot.run.profiles=postgres
```

Place an order for 2 plates as before. Then pay for it:

```bash
curl -i -X POST http://localhost:8080/orders/1/payments \
  -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: $(uuidgen)"
```

This is what came back the first time and the second time, when we sent the same key twice:

```text
HTTP/1.1 201
{"data":{"reference":"mp-1-c6dc64fc-f276-499e-95b3-5ac80dff0336","checkoutUrl":"http://localhost:9090/pay/mp-1-c6dc64fc-f276-499e-95b3-5ac80dff0336"}}

HTTP/1.1 201        Idempotent-Replayed: true
{"data":{"reference":"mp-1-c6dc64fc-f276-499e-95b3-5ac80dff0336","checkoutUrl":"http://localhost:9090/pay/mp-1-c6dc64fc-f276-499e-95b3-5ac80dff0336"}}
```

The same reference, and one row in `payments`. Here's what else we tried:

| What we did | What came back |
|---|---|
| a new key | 201, and a new reference |
| Bayo pays for Ada's order | 404 `order-not-found` |
| no key | 400 `missing-header` |
| the fake answers 500 | 502 `payment-company-problem` |
| the fake is slow | the same 502, after 10 seconds |
| the key of a failed try, once the fake is well again | 201 |
| the fake is switched off | 502 at once |

Open the `checkoutUrl` in your browser, and you see a page with two buttons and the right price: 3000.00 naira.

Pressing a button changes nothing in our app yet. The fake knows that Ada paid, and we don't. That's the next lesson.

## The Java in this lesson
<!-- bite: ae6676bc-25e7-47ec-bacc-5dea2f97f0d8 -->

1. **`Supplier<T>`**: A piece of work that gives back a `T`. We hand the call itself to `ask`, and `ask` runs it inside its `try`.
2. **`@JsonProperty("authorization_url")`**: Their JSON writes names with `_`, and Java doesn't. This connects the two.
3. **`300_000`**: The same number as `300000`. The line is only there for your eyes.
4. **`@Value` in a method of a `@Configuration` class**: Works as in a constructor. Spring fills in the setting.

## Your project so far
<!-- bite: 29659699-f15e-487f-83f0-ae9bc8e3fd0a -->

```text
mama-put/
├── tools/FakePaystack.java                   ← NEW: only for your computer
└── src/
    ├── main/java/com/mamaput/mamaput/
    │   ├── payments/                         ← NEW
    │   │   ├── PaymentsController.java · PaymentsService.java
    │   │   ├── PaymentProvider.java · PaystackClient.java · PaystackConfig.java
    │   │   ├── Payment.java · PaymentsRepository.java · Pg… · InMemory…
    │   │   └── CheckoutStarted.java · PaymentCompanyException.java
    │   ├── orders/Order.java                 ← + paidAt
    │   ├── orders/OrderAlreadyPaidException.java   ← NEW
    │   └── shared/IdempotencyFilter.java · ErrorKind.java
    ├── main/resources/db/migration/V011__payments.sql   ← NEW
    └── test/java/…/payments/
        └── PaystackClientTest.java · StartPaymentTest.java   ← NEW
```

## Common pitfalls
<!-- bite: f8b606d7-4d66-41fc-a81f-e2f5439f2a29 -->

1. **Taking the amount from the app.** Then the customer decides the price.
2. **Sending naira.** 3000 kobo is ₦30. Mama would sell two plates of jollof for the price of a sachet of water.
3. **No time limit.** It works for months, until Paystack has one bad evening, and your shop stops with it.
4. **Believing the browser when it comes back.** Anybody can open that address.
5. **The secret key in the code or in the log.** Whoever has it can act as your shop. Set it from outside, and never write it down in the project.

## Check your understanding
<!-- bite: e55a45ea-24fd-4e78-bb07-b20edfbbed2a -->

Try each one before you open the answer.

1. <!-- q: open id="690c8376" -->
   Ada pays, and then her battery dies before Paystack sends her back to our website. Can we still find out that she paid?

   <details><summary>Answer</summary>

   Yes. Paystack also tells our server directly, with a webhook. Her browser was never needed for that.

   </details>

2. <!-- q: exact id="fc3dfdbc" answer="250000" accept="250,000" -->
   Bayo's order is 1 plate for ₦2,500. Which `amount` do we send to Paystack?

   <details><summary>Answer</summary>

   250000. Paystack counts in kobo, and $2500 \times 100 = 250000$.

   </details>

3. <!-- q: mcq id="f92d867a" -->
   Why does each payment get its own reference, instead of just using the order's number?

   - [x] One order can have several tries to pay, and each needs its own name
   - [ ] Paystack refuses numbers
   - [ ] It hides the order's number from Ada
   - [ ] It makes the amount harder to change

   <details><summary>Answer</summary>

   Her first card may be refused, and then she tries another one. Those are two payments for one order.

   </details>

4. <!-- q: mcq id="1fe2e93a" -->
   Paystack needs 30 seconds to answer. What does our app do?

   - [x] It stops waiting after 10 seconds and answers 502
   - [ ] It waits for as long as it takes
   - [ ] It answers 201 and hopes
   - [ ] It asks again and again until there's an answer

   <details><summary>Answer</summary>

   Every call to somebody else's server needs a time limit. 502 says that the problem is behind us, and Ada can try again.

   </details>

5. <!-- q: open id="5bae609e" -->
   Why does only `PaystackClient` know Paystack's addresses, while everybody else uses the interface `PaymentProvider`?

   <details><summary>Answer</summary>

   If Mama changes to another company, we write one new class and the rest stays. And a test can put something else in its place, so it never calls anybody.

   </details>

6. <!-- q: open id="70c47959" -->
   Our app crashes right after `payments.create(...)`, before it calls Paystack. What's left behind, and is it a problem?

   <details><summary>Answer</summary>

   A row that says `started`, for a payment that nobody can make, because there's no page for it. That's harmless. Ada taps again and gets a new one. The other order, first the call and then the row, could leave a real payment that we know nothing about.

   </details>

## Practice
<!-- bite: 95ca26cf-7113-49a5-85d7-226de542e87a -->

1. Tell the fake to be slow with `curl -X POST http://localhost:9090/mood/slow`, and start a payment. How long does it take? Then do it with `broken`, and with the fake stopped.
2. Stop the app and start it without `PAYSTACK_SECRET_KEY`. What does it say?
3. Mama sells drinks for ₦0.50 one day. What would have to change? Look at what our tables count in.

**Done when** you've opened the payment page of your own order, you know what Ada sees when Paystack is slow, broken or gone, and the same `Idempotency-Key` gives you the same reference.

## Before moving on
<!-- bite: bbc669ec-8f01-42a7-8339-452f26fe6037 -->

Ada can get to the payment page now. But when she has paid, our order still says "not paid".

There's one more loose end. Her order took two plates from the pot, whether she pays or not. For now those plates are simply gone. We'll give them back in a later lesson, when we cancel orders that nobody paid for.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/039-payments-and-webhooks-2|Payments and Webhooks 2: Receiving Paystack's Webhook]]. The messenger with the stamp comes to our door.

## Related
<!-- bite: 5d104570-c58a-42bf-a52b-fbd19e8a2fd5 -->

- [[backend/frameworks/spring-boot/04-who-can-do-what/037-testing-2|Previous: Testing 2]]
- [[backend/frameworks/spring-boot/04-who-can-do-what/035-idempotency-2|Idempotency 2]]: the filter that catches the double tap

## About this lesson
<!-- bite: 8f47be63-a629-495a-9f7b-ce68cc2cef76 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All tests pass, and everything under "Trying it" was sent to the running app. **No call went to the real Paystack, and no real key was used.** The fake answers in the shape we know from Paystack's documentation, but only a try with a real test key can show that they fit. We broke it on purpose twice (naira instead of kobo, and no look at Paystack's answer), and the tests noticed both.
- **Level:** Advanced. Lesson 38, part 1 of 3 on payments and webhooks, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers why a payment takes several requests, a client for another company's API with time limits, our own references, and starting a checkout that a double tap can't repeat.
