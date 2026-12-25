---
id: 5754f8f5-8550-40d2-941d-46c2a45df220
---

# Payments and Webhooks 2: Receiving Paystack's Webhook

**Before you believe a webhook, check its signature, and then make sure that hearing the same news twice changes nothing.**

## Before you start
<!-- bite: 1277c1be-063f-42ed-b506-b9f840f46853 -->

You should have the checkout and the fake Paystack from [[backend/frameworks/spring-boot/05-what-real-products-need/038-payments-and-webhooks-1|Payments and Webhooks 1]].

After this lesson you will be able to:

1. Check that a webhook really comes from Paystack.
2. Count a payment exactly once, even if the news comes twenty times.
3. Find out about a payment when the webhook got lost.
4. Decide what to do with money that doesn't fit the order.

## What receiving a webhook means
<!-- bite: ea52d6f8-1e39-4311-b99c-dee61d840aaf -->

A webhook is just a `POST` to our server. The address isn't a secret, so anybody can send one and write "Ada paid" into it.

So the messenger needs his stamp. Paystack makes it from the message and our secret key. We make the same stamp ourselves and compare. If they're equal, the message is real, and nobody changed it on the way.

The second problem is that real news comes more than once. If our answer gets lost, Paystack sends it again. That's good for us, as long as the second time does nothing.

## Where we stopped
<!-- bite: c4c941d8-c403-4dc5-b281-6add02f06b32 -->

Ada can open the payment page and pay. The fake Paystack knows it. Our `payments` row still says `started`, and `paid_at` is empty.

## Terms used in this lesson
<!-- bite: 24650596-5f79-4bd4-b138-3dc06d897920 -->

1. **HMAC**: A way to make a short code from a message and a secret. Change one letter of the message, and the code is completely different. Without the secret, nobody can make the right one.
2. **Raw body**: The bytes exactly as they arrived, before anybody turned them into objects.
3. **Settle**: To finish a payment: we know what happened, and we've written it down.
4. **At least once**: The promise of most senders. You'll get the news once, or maybe more often.

## Step 1: making and comparing the stamp
<!-- bite: 08457c0f-fe59-4ed9-ba34-6d48ef59c20d -->

`shared/Signatures.java`:

```java
package com.mamaput.mamaput.shared;

import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.util.HexFormat;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

public final class Signatures {

    private Signatures() {
    }

    /** algorithm is "HmacSHA256" or "HmacSHA512". */
    public static String sign(String algorithm, String secret, byte[] message) {
        try {
            Mac mac = Mac.getInstance(algorithm);
            mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), algorithm));
            return HexFormat.of().formatHex(mac.doFinal(message));
        } catch (GeneralSecurityException ex) {
            throw new IllegalStateException(ex);   // every Java has both
        }
    }

    /** Takes equally long whether the first letter is wrong or the last one. */
    public static boolean same(String expected, String given) {
        return given != null && MessageDigest.isEqual(
                expected.getBytes(StandardCharsets.UTF_8), given.getBytes(StandardCharsets.UTF_8));
    }
}
```

Why not simply `equals`? It stops at the first letter that's different. So a guess with a right first letter takes a tiny bit longer to refuse. Somebody very patient could measure that, and find the signature letter by letter. `MessageDigest.isEqual` looks at everything, always.

## Step 2: money is counted in one place
<!-- bite: d8e157e4-755a-46c0-a47f-b90f85d06bd3 -->

Soon we'll hear about payments in two ways: Paystack tells us, or we ask. Both must do the same thing. So there's one method, `settle`, and nothing else in the app may mark an order as paid.

What we heard, `payments/SeenPayment.java`:

```java
package com.mamaput.mamaput.payments;

/** What the payment company says about a payment. status is their word, like "success" or "abandoned". */
public record SeenPayment(String status, int amountKobo, String currency) {
}
```

What came of it, `payments/Outcome.java`:

```java
package com.mamaput.mamaput.payments;

public enum Outcome {
    /** The order is paid now. */
    PAID,
    /** We knew already. */
    ALREADY_COUNTED,
    /** The money came, but it doesn't pay for this order. Somebody must look, and maybe give it back. */
    NEEDS_A_PERSON,
    /** The card was refused. The customer may still try another one. */
    FAILED,
    /** Nothing has happened yet. */
    WAITING,
    /** We never started this payment. */
    UNKNOWN
}
```

The repository learns three things. Add to `PaymentsRepository`:

```java
    Optional<Payment> findByReference(String reference);

    /** True only for the first caller. A payment that failed before can still succeed. */
    boolean markSucceeded(String reference);

    void markFailed(String reference);
```

and to `PgPaymentsRepository`:

```java
    @Override
    public Optional<Payment> findByReference(String reference) {
        return jdbc.query("SELECT " + COLUMNS + " FROM payments WHERE reference = :reference",
                Map.of("reference", reference), (rs, rowNum) -> toPayment(rs)).stream().findFirst();
    }

    @Override
    public boolean markSucceeded(String reference) {
        return jdbc.update("UPDATE payments SET status = 'succeeded', settled_at = now() "
                + "WHERE reference = :reference AND status <> 'succeeded'", Map.of("reference", reference)) == 1;
    }

    @Override
    public void markFailed(String reference) {
        jdbc.update("UPDATE payments SET status = 'failed' "
                + "WHERE reference = :reference AND status = 'started'", Map.of("reference", reference));
    }
```

The in-memory twin does the same with its map:

```java
    @Override
    public synchronized Optional<Payment> findByReference(String reference) {
        return Optional.ofNullable(byReference.get(reference));
    }

    @Override
    public synchronized boolean markSucceeded(String reference) {
        return change(reference, "succeeded", !byReference.get(reference).status().equals("succeeded"));
    }

    @Override
    public synchronized void markFailed(String reference) {
        change(reference, "failed", byReference.get(reference).status().equals("started"));
    }

    private boolean change(String reference, String status, boolean allowed) {
        if (allowed) {
            Payment old = byReference.get(reference);
            byReference.put(reference, new Payment(old.id(), old.orderId(), reference, old.amountKobo(), status));
        }
        return allowed;
    }
```

## Step 3: settle
<!-- bite: 56612c6c-f7d1-4eb8-bfb0-6bcdcf213c54 -->

In `PaymentsService`. The class gets a logger and one more thing from Spring, the `Transactions` helper from [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|lesson 17]]:

```java
    /** The only place where a payment is counted. It may be called as often as you like. */
    public Outcome settle(String reference, SeenPayment seen) {
        Payment payment = payments.findByReference(reference).orElse(null);
        if (payment == null) {
            LOG.warn("news about a payment we never started: {}", reference);
            return Outcome.UNKNOWN;
        }
        if ("failed".equals(seen.status())) {
            payments.markFailed(reference);
            return Outcome.FAILED;
        }
        if (!"success".equals(seen.status())) {
            return Outcome.WAITING;   // "abandoned", "ongoing", "pending": the customer isn't done
        }
        if (seen.amountKobo() != payment.amountKobo() || !"NGN".equals(seen.currency())) {
            LOG.error("WRONG AMOUNT for {}: we asked for {} kobo and {} {} came",
                    reference, payment.amountKobo(), seen.amountKobo(), seen.currency());
            return Outcome.NEEDS_A_PERSON;
        }
        Outcome outcome = transactions.inTransaction(() -> {
            if (!payments.markSucceeded(reference)) {
                return Outcome.ALREADY_COUNTED;
            }
            return orders.markPaid(payment.orderId(), payment.amountKobo() / 100)
                    ? Outcome.PAID : Outcome.NEEDS_A_PERSON;
        });
        if (outcome == Outcome.NEEDS_A_PERSON) {
            LOG.error("GIVE MONEY BACK for {}: order {} was paid before, or costs something else now",
                    reference, payment.orderId());
        }
        return outcome;
    }
```

`OrdersService` passes the last step on:

```java
    /** Not for a route: only a payment that we checked may call this. */
    public boolean markPaid(long orderId, int paidNaira) {
        return ordersRepository.markPaid(orderId, paidNaira);
    }
```

In `OrdersRepository`:

```java
    /** False if it was paid already, or if this isn't its price. */
    boolean markPaid(long orderId, int paidNaira);
```

and in `PgOrdersRepository`:

```java
    @Override
    public boolean markPaid(long orderId, int paidNaira) {
        return jdbc.update("UPDATE orders SET paid_at = now() "
                        + "WHERE id = :id AND paid_at IS NULL AND total_naira = :paidNaira",
                Map.of("id", orderId, "paidNaira", paidNaira)) == 1;
    }
```

In memory, look for the order in the list and replace it with a paid copy if the same two things are true.

## Seeing settle once
<!-- bite: 700bc938-1422-480a-a318-aa264e4bf719 -->

![The same news arrives twice. The first one changes the payment from started to succeeded and marks the order paid, both in one transaction. The second one finds the status succeeded already, changes no row, and stops.](../../../images/sb7-settle-once.svg)

## Step 3: why it's safe
<!-- bite: a8d0fa3b-eae2-40e9-91b7-089c3bfeddbe -->

**Twenty at once.** The `UPDATE` says `WHERE status <> 'succeeded'`. The database lets only one of them change the row. The others change nothing, get `false`, and stop.

Some apps also keep a table with the number of every event they've seen. You need that when your work isn't safe to repeat. Ours is, so we don't.

**A crash in the middle.** Payment and order change in one transaction, so it's both or neither. If it's neither, Paystack's next try does the work.

**Ada is still typing.** Paystack's word `abandoned` sounds like the end, but it only means that she hasn't paid *yet*. If we called that "failed for good", her money could come a minute later and nobody would count it. So everything we don't know means `WAITING`, and even a failed payment may still succeed.

**The money doesn't fit.** Ada opened two tabs and paid in both. Or she started to pay for 1 plate, and then changed the order to 5. We've got real money that doesn't match. The program shouldn't guess here, so it writes an `ERROR` line for a person. Giving the money back is a lesson of its own, [[backend/frameworks/spring-boot/05-what-real-products-need/044-payments-and-webhooks-4|Payments and Webhooks 4]].

## Step 4: the webhook's route
<!-- bite: b995145d-3ffe-4411-804b-b1b237b10563 -->

`payments/PaystackWebhookController.java`:

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.Signatures;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RestController;
import tools.jackson.core.JacksonException;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

@Tag(name = "Payments")
@RestController
public class PaystackWebhookController {

    record Charge(String reference, String status, int amount, String currency) {
    }

    private final PaymentsService paymentsService;
    private final ObjectMapper objectMapper;
    private final String secret;

    public PaystackWebhookController(PaymentsService paymentsService, ObjectMapper objectMapper,
                                     @Value("${mama.put.paystack-secret}") String secret) {
        this.paymentsService = paymentsService;
        this.objectMapper = objectMapper;
        this.secret = secret;
    }

    @Operation(summary = "Only for Paystack. Needs its signature, not a login.")
    @PostMapping("/webhooks/paystack")
    public void receive(@RequestBody byte[] body,
                        @RequestHeader(name = "x-paystack-signature", required = false) String signature) {
        // 1. Is it really from Paystack? Nothing else happens before we know.
        if (!Signatures.same(Signatures.sign("HmacSHA512", secret, body), signature)) {
            throw new BadSignatureException();
        }
        try {
            // 2. Only now do we read it. News we have no use for gets a 200 too, or Paystack sends it again.
            JsonNode event = objectMapper.readTree(body);
            if (!event.path("event").asString("").equals("charge.success")) {
                return;
            }
            // 3. Count the money.
            Charge charge = objectMapper.treeToValue(event.path("data"), Charge.class);
            if (charge == null || charge.reference() == null) {
                throw new BadWebhookException();
            }
            paymentsService.settle(charge.reference(),
                    new SeenPayment(charge.status(), charge.amount(), charge.currency()));
        } catch (JacksonException ex) {
            throw new BadWebhookException();
        }
    }
}
```

Its two errors:

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadSignatureException extends ApiException {

    public BadSignatureException() {
        super(ErrorKind.UNAUTHENTICATED, "bad-signature", "The signature is missing or wrong.");
    }
}
```

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadWebhookException extends ApiException {

    public BadWebhookException() {
        super(ErrorKind.INVALID, "bad-webhook", "We don't understand this webhook.");
    }
}
```

Paystack can't log in, so there's no `@RequiresLogin`. The signature does that job.

And one thing in `RateLimitFilter`. All of Paystack's news comes from a few addresses. On a busy evening our own limit would refuse it:

```java
    @Override
    protected boolean shouldNotFilter(HttpServletRequest request) {
        return request.getRequestURI().startsWith("/webhooks/");   // all of Paystack's news comes from a few addresses
    }
```

## Seeing the webhook checked
<!-- bite: 08ab43e0-b238-4e97-9114-dd55a3ebc874 -->

![A webhook arrives. First we make the signature ourselves from the raw bytes and compare. Wrong or missing: 401, and we stop. Right: we read the JSON. Not JSON: 400. Another kind of news: 200, and nothing else. charge.success: settle, then 200.](../../../images/sb7-webhook-check.svg)

**We ask for `byte[]`.** Elsewhere, Spring turns the JSON into an object for us. Here we need the bytes exactly as they came. If you read JSON and write it again, a space may be missing. To us it looks the same, but the signature is a different one.

**The check comes first.** Until the signature is right, we don't even read the message. Reading costs time and has its own risks, and strangers get neither.

**Unknown news gets a 200.** Paystack also sends news we have no use for. If we answered with an error, it would send the same news again and again. 200 means "I heard you", not "I did something".

Be quick, too. Paystack doesn't wait for long. We only change two rows here. Slow things, like sending an email, come in [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs 1]].

Paystack's newer documentation describes a second header, `Paystack-Signature`, with a time in it. It says to keep checking `x-paystack-signature` until your webhooks carry the new one. Look there before you go live.

## Step 5: when the messenger gets lost
<!-- bite: aed5d09e-84f0-400f-a52b-0071fd7b2086 -->

Our server may be down when the webhook comes. So we can also ask. Add to `PaymentProvider`:

```java
    /** Asks what really happened to this payment. */
    SeenPayment verify(String reference);
```

In `PaystackClient`:

```java
    record VerifyAnswer(VerifyData data) {
    }

    record VerifyData(String status, int amount, String currency) {
    }

    @Override
    public SeenPayment verify(String reference) {
        VerifyAnswer answer = ask(() -> {
            try {
                return paystack.get()
                        .uri("/transaction/verify/{reference}", reference)
                        .retrieve()
                        .body(VerifyAnswer.class);
            } catch (HttpClientErrorException.NotFound | HttpClientErrorException.BadRequest ex) {
                return new VerifyAnswer(new VerifyData("unknown", 0, "NGN"));   // our call never reached them
            }
        });
        if (answer == null || answer.data() == null) {
            LOG.warn("Paystack said nothing about {}", reference);
            throw new PaymentCompanyException();
        }
        return new SeenPayment(answer.data().status(), answer.data().amount(), answer.data().currency());
    }
```

In `PaymentsService`:

```java
    /** Where is my payment? If we don't know yet, we ask the payment company. */
    public PaymentView check(AuthUser actor, String reference) {
        Payment payment = payments.findByReference(reference).orElseThrow(PaymentNotFoundException::new);
        try {
            orders.get(actor, payment.orderId());
        } catch (OrderNotFoundException ex) {
            throw new PaymentNotFoundException();   // the same answer as for a payment that doesn't exist
        }
        if (!payment.status().equals("succeeded")) {
            settle(reference, provider.verify(reference));
        }
        Payment now = payments.findByReference(reference).orElseThrow();
        return new PaymentView(now.reference(), now.orderId(), now.status());
    }
```

And the route, in `PaymentsController`:

```java
    @Operation(summary = "Is it paid? status is started, succeeded or failed.")
    @GetMapping("/payments/{reference}")
    @RequiresLogin
    public Envelope<PaymentView> check(AuthUser currentUser, @PathVariable String reference) {
        return new Envelope<>(paymentsService.check(currentUser, reference), null);
    }
```

It needs two small files:

```java
package com.mamaput.mamaput.payments;

public record PaymentView(String reference, long orderId, String status) {
}
```

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class PaymentNotFoundException extends ApiException {

    public PaymentNotFoundException() {
        super(ErrorKind.NOT_FOUND, "payment-not-found", "We don't know this payment.");
    }
}
```

When Ada's browser comes back from Paystack, the app calls this route. Usually the webhook was faster, and we don't have to ask anybody.

## Step 6: no money, no food
<!-- bite: c248c574-2f69-4829-add3-d0520bf5d422 -->

Now the rest of the app must care about `paid_at`. In `OrdersService.changeStatus`, before the status changes:

```java
        Order order = ordersRepository.findById(orderId).orElseThrow(() -> new OrderNotFoundException(orderId));
        if (!"pending".equals(status) && order.paidAt() == null) {
            throw new OrderNotPaidException();   // no money, no food
        }
```

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class OrderNotPaidException extends ApiException {

    public OrderNotPaidException() {
        super(ErrorKind.RULE_BROKEN, "order-not-paid", "This order hasn't been paid for yet.");
    }
}
```

And where a customer changes the quantity:

```java
                if (order.paidAt() != null) {
                    throw new OrderAlreadyPaidException();   // or she'd pay for one plate and get twenty
                }
```

Mama's summary of the day counted every order. Now it counts the money that came. In `PgOrdersRepository.summary`, `created_at` becomes `paid_at`:

```java
                        + "WHERE paid_at >= date_trunc('day', now() AT TIME ZONE 'Africa/Lagos') "
```

That query looks for `paid_at`, so it gets an index, `V012__paid_orders_index.sql`:

```sql
-- The kitchen's summary now adds up the orders paid today.
CREATE INDEX orders_paid_at_idx ON orders (paid_at) WHERE paid_at IS NOT NULL;
```

The in-memory summary needs the same change: skip orders where `paidAt()` is `null`, and compare its day.

## Step 7: the fake sends webhooks
<!-- bite: 93be1519-70ad-451b-a62c-8a26daa2a222 -->

With the real Paystack, you'd have to give your laptop a public address first, with a tool called a tunnel. Our fake lives on the same computer, so it can just call us.

Add these to `tools/FakePaystack.java`. First the settings and imports:

```java
    static final String SHOP = setting("SHOP_WEBHOOK_URL", "http://localhost:8080/webhooks/paystack");
```

```java
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.HexFormat;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
```

In `main`, one more address:

```java
        server.createContext("/transaction/verify/", FakePaystack::verify);
```

Three new methods:

```java
    static void verify(HttpExchange call) throws IOException {
        if (refused(call)) {
            return;
        }
        String reference = lastPart(call);
        Sale sale = SALES.get(reference);
        if (sale == null) {
            answer(call, 404, "application/json", "{\"status\":false,\"message\":\"Transaction reference not found\"}");
            return;
        }
        answer(call, 200, "application/json", "{\"status\":true,\"data\":" + json(reference, sale) + "}");
    }

    static String json(String reference, Sale sale) {
        return "{\"reference\":\"%s\",\"status\":\"%s\",\"amount\":%d,\"currency\":\"NGN\"}"
                .formatted(reference, sale.status(), sale.amount());
    }

    /** Tells the shop about it, signed with the key we share. The real Paystack tries again if this fails. */
    static void sendWebhook(String reference) {
        String body = "{\"event\":\"charge.success\",\"data\":" + json(reference, SALES.get(reference)) + "}";
        try {
            Mac mac = Mac.getInstance("HmacSHA512");
            mac.init(new SecretKeySpec(SECRET.getBytes(StandardCharsets.UTF_8), "HmacSHA512"));
            String signature = HexFormat.of().formatHex(mac.doFinal(body.getBytes(StandardCharsets.UTF_8)));
            HttpRequest request = HttpRequest.newBuilder(URI.create(SHOP))
                    .header("Content-Type", "application/json")
                    .header("x-paystack-signature", signature)
                    .POST(HttpRequest.BodyPublishers.ofString(body)).build();
            int status = HttpClient.newHttpClient().send(request, HttpResponse.BodyHandlers.discarding()).statusCode();
            System.out.println("webhook for " + reference + " -> the shop said " + status);
        } catch (Exception ex) {
            System.out.println("webhook for " + reference + " -> the shop didn't answer");
        }
    }
```

And in `pay`, just after the sale is saved with its new status:

```java
            if (good && !mood.equals("silent")) {
                sendWebhook(reference);
            }
```

The mood `silent` means that the money is taken and the webhook gets lost.

## Step 8: the tests
<!-- bite: af21f815-d874-4576-bf58-8a96f29ca2fe -->

`payments/SettleTest.java` runs on the real database, because that's where the race is decided:

```java
package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrderAlreadyPaidException;
import com.mamaput.mamaput.orders.OrderNotPaidException;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

/** One plate costs 1,000 naira here, so 100,000 kobo. */
@SpringBootTest
@ActiveProfiles("postgres")
class SettleTest {

    private static final SeenPayment PAID = new SeenPayment("success", 100_000, "NGN");

    @Autowired
    PaymentsService service;

    @Autowired
    PaymentsRepository payments;

    @Autowired
    OrdersService orders;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    AuthUser ada;
    long dishId;
    Order order;
    String reference;

    @BeforeEach
    void adaStartsToPay() {
        ada = testUsers.add(Role.CUSTOMER);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Settle test rice', 1000, 10) RETURNING id", Long.class);
        order = orders.place(ada, new PlaceOrder(dishId, 1), UUID.randomUUID().toString());
        reference = newPayment();
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM payments WHERE order_id = ?", order.id());
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private String newPayment() {
        return payments.create(order.id(), "mp-" + UUID.randomUUID(), 100_000).reference();
    }

    private Order orderNow() {
        return orders.get(ada, order.id());
    }

    @Test
    void theSameNewsTwentyTimesCountsOnce() throws Exception {
        List<Future<Outcome>> answers = new ArrayList<>();
        try (var threads = Executors.newFixedThreadPool(20)) {
            for (int i = 0; i < 20; i++) {
                answers.add(threads.submit(() -> service.settle(reference, PAID)));
            }
        }
        List<Outcome> outcomes = new ArrayList<>();
        for (Future<Outcome> answer : answers) {
            outcomes.add(answer.get());
        }
        assertEquals(1, Collections.frequency(outcomes, Outcome.PAID));
        assertEquals(19, Collections.frequency(outcomes, Outcome.ALREADY_COUNTED));
        assertNotNull(orderNow().paidAt());
    }

    @Test
    void onlyTheRightAmountInNairaCounts() {
        assertEquals(Outcome.NEEDS_A_PERSON, service.settle(reference, new SeenPayment("success", 1000, "NGN")));
        assertEquals(Outcome.NEEDS_A_PERSON, service.settle(reference, new SeenPayment("success", 100_000, "GHS")));
        assertEquals(Outcome.UNKNOWN, service.settle("mp-nobody", PAID));
        assertNull(orderNow().paidAt());
    }

    @Test
    void aCustomerWhoIsStillTypingCanStillPay() {
        assertEquals(Outcome.WAITING, service.settle(reference, new SeenPayment("ongoing", 100_000, "NGN")));
        assertEquals(Outcome.FAILED, service.settle(reference, new SeenPayment("failed", 100_000, "NGN")));
        assertEquals(Outcome.PAID, service.settle(reference, PAID));   // her second card worked
    }

    @Test
    void payingInTwoTabsNeedsAPerson() {
        String otherTab = newPayment();
        assertEquals(Outcome.PAID, service.settle(reference, PAID));
        assertEquals(Outcome.NEEDS_A_PERSON, service.settle(otherTab, PAID));
    }

    @Test
    void payingForOnePlateDoesNotBuyFive() {
        orders.changeQuantity(ada, order.id(), 5);   // after she opened the page for one plate
        assertEquals(Outcome.NEEDS_A_PERSON, service.settle(reference, PAID));
        assertNull(orderNow().paidAt());
    }

    @Test
    void aPaidOrderIsCookedAndStaysAsItIs() {
        AuthUser cook = testUsers.add(Role.STAFF);
        assertThrows(OrderNotPaidException.class, () -> orders.changeStatus(cook, order.id(), "ready"));
        service.settle(reference, PAID);
        assertThrows(OrderAlreadyPaidException.class, () -> orders.changeQuantity(ada, order.id(), 5));
        assertEquals("ready", orders.changeStatus(cook, order.id(), "ready").status());
    }
}
```

`payments/PaystackWebhookTest.java` looks only at the door:

```java
package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

import com.mamaput.mamaput.shared.Signatures;
import java.nio.charset.StandardCharsets;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class PaystackWebhookTest {

    private static final String PAID = """
            {"event": "charge.success", "data": {"reference": "mp-1-x", "status": "success",
             "amount": 300000, "currency": "NGN", "paid_with": "a field we don't know"}}""";

    @Autowired
    MockMvc mockMvc;

    @MockitoBean
    PaymentsService payments;

    @Value("${mama.put.paystack-secret}")
    String secret;

    private int send(String body, String signature) throws Exception {
        var request = post("/webhooks/paystack").contentType(MediaType.APPLICATION_JSON).content(body);
        if (signature != null) {
            request.header("x-paystack-signature", signature);
        }
        return mockMvc.perform(request).andReturn().getResponse().getStatus();
    }

    private String sign(String body) {
        return Signatures.sign("HmacSHA512", secret, body.getBytes(StandardCharsets.UTF_8));
    }

    @Test
    void signedNewsIsCounted() throws Exception {
        assertEquals(200, send(PAID, sign(PAID)));
        verify(payments).settle("mp-1-x", new SeenPayment("success", 300_000, "NGN"));
    }

    @Test
    void withoutTheRightSignatureNothingHappens() throws Exception {
        assertEquals(401, send(PAID, null));
        assertEquals(401, send(PAID, "not a signature"));
        assertEquals(401, send(PAID.replace("300000", "300001"), sign(PAID)));   // changed after signing
        assertEquals(401, send(PAID.replace(": ", ":"), sign(PAID)));   // the same meaning, but other bytes
        verify(payments, never()).settle(any(), any());
    }

    @Test
    void otherNewsIsThankedAndNonsenseIsNot() throws Exception {
        String other = """
                {"event": "transfer.success", "data": {"amount": "a different shape"}}""";
        assertEquals(200, send(other, sign(other)));
        String broken = """
                {"event": "charge.success", "data": {}}""";
        assertEquals(400, send(broken, sign(broken)));
        assertEquals(400, send("not JSON", sign("not JSON")));
        verify(payments, never()).settle(any(), any());
    }
}
```

Add two tests to `PaystackClientTest`:

```java
    @Test
    void saysWhatHappenedToAPayment() {
        paystack.expect(requestTo("https://paystack.test/transaction/verify/mp-42-x")).andRespond(withSuccess("""
                {"status": true, "data": {"status": "ongoing", "amount": 300000, "currency": "NGN"}}""",
                MediaType.APPLICATION_JSON));
        assertEquals(new SeenPayment("ongoing", 300_000, "NGN"), client.verify("mp-42-x"));
    }

    @Test
    void aPaymentTheyDoNotKnowIsNoError() {
        paystack.expect(requestTo("https://paystack.test/transaction/verify/mp-42-x")).andRespond(withResourceNotFound());
        assertEquals("unknown", client.verify("mp-42-x").status());
    }
```

Two new routes make 42, in `RouteAuditTest` and `OpenApiContractTest`. `GET /payments/{reference}` needs a login. `PermissionsTableTest` gets two lines. Look at the second one: a webhook without a signature is refused, whoever is logged in:

```text
            GET    /payments/{reference}       | 401    | in       | in    | in
            POST   /webhooks/paystack          | 401    | 401      | 401   | 401
```

## Trying it
<!-- bite: 0dd8eff7-23c5-4bea-8d39-c0d6c77b3eee -->

Restart the fake and the app, start a payment, open the page and press **Pay with a good card**. The fake prints `the shop said 200`. Now ask:

```bash
curl http://localhost:8080/payments/$REFERENCE -H "Authorization: Bearer $TOKEN"
```

This is what we tried, in this order:

| What we did | What happened |
|---|---|
| asked before paying | 200, `started` |
| the kitchen says `ready` for the unpaid order | 422 `order-not-paid` |
| pressed the bad card | `failed` |
| then the good card, on the same page | `succeeded`, and the order is paid |
| pressed the good card again | the shop said 200, and nothing changed |
| changed the paid order to 20 plates | 409 `order-already-paid` |
| paid for it again | 409 `order-already-paid` |
| our own webhook, signed with `openssl` | 200 |
| the same signature, but 300001 kobo in the body | 401 `bad-signature` |
| paid with the fake on `silent` | `started`, until we asked: `succeeded` |
| Bayo asks about Ada's payment | 404 `payment-not-found` |
| 800 webhooks quickly after each other | all 200, and the menu still answered |

## The Java in this lesson
<!-- bite: 203b1846-5186-4e7b-bc6e-95a9a14de75b -->

1. **`Mac`**: Java's class for HMAC. The name is short for "message authentication code".
2. **`JsonNode`** and **`path("event")`**: Reads JSON without a class for it. `path` never gives `null`. If the field isn't there, you get an empty node.
3. **`"success".equals(seen.status())`**: Written this way round, it also works if the status is `null`.
4. **`PaymentNotFoundException::new`**: A reference to the constructor. "If it's empty, make one of these and throw it."
5. **`A | B ex`** in a `catch`: One block for two kinds of exception.

## Your project so far
<!-- bite: 1a6042bd-71c9-4672-b133-006053313dbc -->

```text
mama-put/
├── tools/FakePaystack.java                   ← + verify, webhooks, "silent"
└── src/
    ├── main/java/com/mamaput/mamaput/
    │   ├── payments/
    │   │   ├── PaystackWebhookController.java   ← NEW
    │   │   ├── PaymentsService.java             ← + settle, check
    │   │   ├── SeenPayment · Outcome · PaymentView          ← NEW
    │   │   ├── BadSignature… · BadWebhook… · PaymentNotFoundException   ← NEW
    │   │   └── PaymentProvider · PaystackClient · PaymentsRepository …
    │   ├── orders/                           ← markPaid, OrderNotPaidException
    │   └── shared/Signatures.java            ← NEW
    ├── main/resources/db/migration/V012__paid_orders_index.sql   ← NEW
    └── test/java/…/payments/
        └── SettleTest.java · PaystackWebhookTest.java   ← NEW
```

## Common pitfalls
<!-- bite: 4676da38-a929-490e-9b21-c6526039be1c -->

1. **Letting Spring read the JSON first.** Then you check a signature against text that isn't quite what they sent.
2. **No check of the amount.** A real, signed webhook can still carry less money than the order costs.
3. **Treating "not yet" as "no".** The customer pays a minute later, and you've already closed the payment.
4. **Counting in two places.** One day somebody fixes a mistake in one of them.
5. **Answering an error to news you don't need.** Paystack keeps sending it.
6. **Only webhooks, and no way to ask.** One restart at the wrong moment, and a customer has paid and gets nothing.

## Check your understanding
<!-- bite: 5a77a9ae-0777-4ca2-bf12-f642d224b633 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9f156d50" -->
   A webhook arrives. Its JSON has the right values, but the signature was made from the same JSON without the spaces. What do we answer?

   - [x] 401, because the signature belongs to other bytes
   - [ ] 200, because the values are the same
   - [ ] 200, because small messages aren't checked
   - [ ] 400, because spaces aren't allowed

   <details><summary>Answer</summary>

   A signature is made from bytes, not from meaning. One space more, and it's a different message.

   </details>

2. <!-- q: mcq id="b4da9c8f" -->
   The same `charge.success` arrives twice, a minute apart. What happens the second time?

   - [x] We answer 200, and nothing changes
   - [ ] The order is marked paid a second time
   - [ ] We answer 409
   - [ ] We answer 401, because the signature is old

   <details><summary>Answer</summary>

   The payment says `succeeded` already, so the `UPDATE` changes no row. And 200 tells Paystack that it can stop.

   </details>

3. <!-- q: open id="2db54073" -->
   Why do we compare signatures with `MessageDigest.isEqual` and not with `equals`?

   <details><summary>Answer</summary>

   `equals` stops at the first difference, so a better guess takes slightly longer. That could tell an attacker how much is right. `isEqual` takes the same time for every wrong guess of the same length.

   </details>

4. <!-- q: open id="930955ff" -->
   Somebody changes `settle`: first it marks the payment `succeeded`, and then, in a second transaction, it marks the order paid. The app crashes in between. What happens when Paystack sends the webhook again?

   <details><summary>Answer</summary>

   The payment says `succeeded`, so we think that we know this news, and stop. The order stays unpaid for ever. In one transaction this can't happen: either both are saved, or the next webhook does both.

   </details>

5. <!-- q: mcq id="e4bd7576" -->
   Paystack sends news that our app has no use for. The signature is right. What do we answer?

   - [x] 200, and do nothing
   - [ ] 404
   - [ ] 400
   - [ ] 401

   <details><summary>Answer</summary>

   Anything but 200 means "please send it again", and we don't want that.

   </details>

6. <!-- q: open id="e00e05c2" -->
   Ada starts to pay for 1 plate. In another tab she changes the order to 5 plates. Then she pays for the 1 plate. What does our app do?

   <details><summary>Answer</summary>

   The payment is real, so it becomes `succeeded`. But the order costs more than that now, so `markPaid` says `false`, the order stays unpaid, and an `ERROR` line asks a person to give the money back.

   </details>

## Practice
<!-- bite: dfbf1dde-258e-421c-b127-208a5ac7c9cc -->

1. Send a webhook yourself. This makes the signature for a file with your message:

   ```bash
   openssl dgst -sha512 -hmac demo-paystack-secret message.json
   ```

   Use `curl --data-binary @message.json`, because plain `-d` takes the line ends out. Then change one digit in the file, and send it with the old signature.
2. Put the fake on `silent`, pay, and see that the order stays unpaid. Then ask for the payment.
3. Write a test for this: a payment `failed`, and after that the news `success` comes for it.

**Done when** your own signed message gets 200, the changed one gets 401, and a payment whose webhook was lost is counted as soon as you ask for it.

## Before moving on
<!-- bite: 6d6348f7-d30a-49f7-9e65-895db297c9cb -->

Money comes in, once and only once, and the kitchen only cooks what's paid.

One hole is left. If the webhook is lost *and* Ada never opens her app again, nobody asks. In [[backend/frameworks/spring-boot/05-what-real-products-need/042-background-jobs-2|Background Jobs 2]] our own server will ask, once an hour.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/040-payments-and-webhooks-3|Payments and Webhooks 3: Sending Our Own Webhooks]]. Now we're the messenger. The riders want to know when the food is ready.

## Related
<!-- bite: 5c52e994-50ac-47b0-b152-831425bc5a2b -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/038-payments-and-webhooks-1|Previous: Payments and Webhooks 1]]
- [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|Transactions and Isolation 2]]: the transaction that keeps payment and order together
- [[backend/frameworks/spring-boot/04-who-can-do-what/035-idempotency-2|Idempotency 2]]: the same idea, for requests from our own app

## About this lesson
<!-- bite: 85017677-1ef5-4f94-bba3-740dc80f1e5b -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All tests pass, and every line of the table under "Trying it" was done with the running app and the fake Paystack. **The real Paystack was never called.** Its header, its words for a payment's status and its way of trying again are the ones we found quoted from its documentation. The pages themselves didn't open for us, so read them before you go live. We broke it on purpose five times (no signature check, counting every time, no check of the amount, no check of the order's price, and "not yet" taken as "failed"), and the tests noticed each one.
- **Level:** Advanced. Part 2 of 3 on payments and webhooks, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers checking a webhook's signature over the raw bytes, counting a payment once, asking for a payment whose webhook got lost, and money that doesn't fit the order.
