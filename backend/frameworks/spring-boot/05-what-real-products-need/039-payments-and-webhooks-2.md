---
id: 5754f8f5-8550-40d2-941d-46c2a45df220
---

# Payments and Webhooks 2: Receiving Paystack's Webhook

**Receiving a webhook means exposing one route that another system calls when something happens on its side, verifying that the call really is from them, doing the work exactly once, and answering 200 fast enough that they stop retrying.**

## Before you start
<!-- bite: 1277c1be-063f-42ed-b506-b9f840f46853 -->

You should have the payments table, the `RestClient` Paystack client, `startCheckout` and `settle` from [[backend/frameworks/spring-boot/05-what-real-products-need/038-payments-and-webhooks-1|Payments and Webhooks 1: Starting a Checkout]], with `orders.paidAt` on the order record.

After this lesson you will be able to:

1. Receive Paystack's webhook in Spring: read the raw body bytes before any Jackson binding, check the HMAC-SHA512 signature in constant time, and answer 200 fast.
2. Settle a payment exactly once however many times the webhook — or a racing verify call — arrives, and say where this route sits in the filter chain and why.
3. Test webhooks on your own laptop through a tunnel or by signing one yourself, and stop the kitchen cooking unpaid orders.

## What receiving a webhook means
<!-- bite: ea52d6f8-1e39-4311-b99c-dee61d840aaf -->

Ada has paid on Paystack's page. So how does our server find out, how does it know the message really came from Paystack, and what if the message arrives three times? Payments are the first place you meet this, because the money moved somewhere you cannot see.

This is part 2 of 3. We receive Paystack's `charge.success`, check it, settle once, and add the verify-call backup. Part 3 sends our own webhooks out.

## Where we stopped
<!-- bite: c4c941d8-c403-4dc5-b281-6add02f06b32 -->

Part 1 left a customer at Paystack's page with a live checkout link. When she pays, nothing on our side changes — the order stays unpaid forever, unless Paystack tells us.

## Terms used in this lesson
<!-- bite: 24650596-5f79-4bd4-b138-3dc06d897920 -->

1. **Signature**: This is also called an **HMAC**. It is a hash of the exact request body, made with a secret only Paystack and we share. If the signature matches, the request really is from Paystack, byte for byte.
2. **Raw body**: This is the request body exactly as it arrived, before any parsing. Signatures are computed over raw bytes, so re-serialising parsed JSON (different whitespace, different key order) breaks them — the raw-body problem below.
3. **Event id**: This is Paystack's name for one charge: `data.id`, unique per transaction. Paired with the event name it is our dedupe key for "have we handled this exact webhook".

## Step 1: receiving the webhook — placement, argued again
<!-- bite: 08457c0f-fe59-4ed9-ba34-6d48ef59c20d -->

When the payment succeeds, Paystack sends a POST to the webhook URL you set in its dashboard (Settings → API Keys & Webhooks). The body looks like this, trimmed:

```json
{
  "event": "charge.success",
  "data": {
    "id": 4099260516,
    "reference": "mp-42-0c9e2b7e-3f4a-4d61-9a55-1d2b8e6f7a10",
    "amount": 300000,
    "currency": "NGN",
    "status": "success"
  }
}
```

And one header that matters: `x-paystack-signature`. Paystack computes it as the **HMAC SHA-512** of the exact body bytes, using your secret key, written as hex (128 hex characters). We compute the same thing. If they match, only someone with our secret key could have made this request, and that's Paystack.

**The raw body problem, Spring's version.**

Idempotency 2 solved the mirror problem: there, the decision lived in a filter *outside* MVC, so the filter read the input stream itself, fingerprinted the bytes, and re-served them through a cached-body wrapper for Jackson to bind. Here we need the same guarantee — verify over exact bytes before anything parses them — and three homes offer themselves:

1. **A filter, in the style of Idempotency 2's.** Workable, and wrong for a specific reason: a filter sits outside the `DispatcherServlet`, so its refusals never reach the one advice that builds every problem answer in this subject. The filter would own a second problem-writer (the `RateLimitFilter` pattern, which Security 1 accepted for a 429 it alone could answer) — and a signature 401 deserves the subject's one shape, code and request ID included, built by the advice like every other refusal. A filter here also needs a number in the chain contract for a job the controller does natively.
2. **A handler interceptor.** It runs inside MVC, before argument resolution, so it *could* read the stream and verify — and then Jackson's binding downstream would find the stream spent, unless a cached-body filter already wrapped the request. That is Idempotency 2's rejected split all over again: claim, capture and completion in two homes.
3. **The controller, binding the body as `byte[]` (this subject's choice).** A handler parameter of type `byte[]` is the framework's cached body: the servlet input stream is read once into exactly the bytes that arrived, and no JSON parser has run. We verify over that array first, and only then parse it ourselves with the `ObjectMapper`. The order of operations is the handler's own code, top to bottom, and refusals throw into the advice like the gate's do. (Whether the `byte[]` converter truly never parses on the pinned Boot line is a live-check item, stated in the About line — the contract this lesson promises is raw bytes in hand before any `readTree` call in our code.)

One placement note, stated plainly because the chain's numbers are a contract in this subject: **this route sits outside the auth and idempotency filters by design, and inside the others by the same design.** It carries no `@RequiresLogin` and no `@RequiresPermission`, so the gate interceptor passes it; `AuthenticateFilter` finds no token, stashes no `AuthUser`, and that is fine — Paystack sends no bearer token, and its signature is the credential, checked in the handler. `IdempotencyFilter` scopes itself to `POST /orders` and the payments route from part 1, so the webhook URI passes through untouched: Paystack sends no `Idempotency-Key`, and inventing one for it would claim keys nobody owns. The log, headers and general rate-limit filters (@Order 1–3) still apply to every webhook — a flood of unsigned bodies spends general-bucket tokens like any other flood, and each costs us one hash and a 401.

**Checking the signature.**

`shared/Signatures.java` — one small utility, used here for SHA-512 and again in part 3 for SHA-256:

```java
package com.mamaput.mamaput.shared;

import java.nio.charset.StandardCharsets;
import java.security.InvalidKeyException;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

public final class Signatures {

    private Signatures() {
    }

    public static String hmacHex(String algorithm, String secret, byte[] message) {
        try {
            Mac mac = Mac.getInstance(algorithm);
            mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), mac.getAlgorithm()));
            return HexFormat.of().formatHex(mac.doFinal(message));
        } catch (NoSuchAlgorithmException | InvalidKeyException ex) {
            throw new IllegalStateException(algorithm + " unavailable", ex);
        }
    }

    /** Constant-time comparison of two hex strings; garbage or a missing header is simply false. */
    public static boolean sameHex(String expected, String actual) {
        if (expected == null || actual == null) {
            return false;
        }
        try {
            byte[] x = HexFormat.of().parseHex(expected);
            byte[] y = HexFormat.of().parseHex(actual);
            return x.length > 0 && x.length == y.length && MessageDigest.isEqual(x, y);
        } catch (IllegalArgumentException ex) {
            return false;
        }
    }
}
```

Why not just `expected.equals(actual)`? Because `equals` on strings may stop comparing at the first difference, so a wrong signature that starts with the right characters takes a tiny bit longer to reject than one that's wrong from the first character. With enough attempts and careful timing, an attacker can use that difference to discover the right signature one character at a time. `MessageDigest.isEqual` compares every byte, so it takes the same time whatever the answer (for equal lengths — the length check first is what keeps the comparison honest, and `parseHex` on garbage like `"not hex!"` raises, caught above into a plain `false`).

**The webhook route.**

The dedupe shortcut needs its table first. Flyway's next number after V011 is V012, in the same per-lesson discipline Security 2 and Idempotency 1 set — one migration for the one thing this lesson adds: `src/main/resources/db/migration/V012__webhook_events_received.sql`:

```sql
CREATE TABLE webhook_events_received (
  provider   text NOT NULL,
  event_key  text NOT NULL,
  handled_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (provider, event_key)
);
```

`payments/ReceivedEvents.java`, with its PostgreSQL implementation on `NamedParameterJdbcTemplate` and a synchronized in-memory twin under `!postgres`, same pair shape as every store in this subject:

```java
package com.mamaput.mamaput.payments;

public interface ReceivedEvents {

    boolean has(String provider, String eventKey);

    void record(String provider, String eventKey);
}
```

```java
package com.mamaput.mamaput.payments;

import java.util.List;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgReceivedEvents implements ReceivedEvents {

    private final NamedParameterJdbcTemplate jdbc;

    public PgReceivedEvents(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public boolean has(String provider, String eventKey) {
        List<Map<String, Object>> rows = jdbc.queryForList(
                "SELECT 1 FROM webhook_events_received WHERE provider = :provider AND event_key = :eventKey",
                Map.of("provider", provider, "eventKey", eventKey));
        return !rows.isEmpty();
    }

    @Override
    public void record(String provider, String eventKey) {
        jdbc.update(
                "INSERT INTO webhook_events_received (provider, event_key) "
                        + "VALUES (:provider, :eventKey) ON CONFLICT DO NOTHING",
                Map.of("provider", provider, "eventKey", eventKey));
    }
}
```

Now the handler, `payments/PaystackWebhookController.java`. Read it top to bottom; the order is the security:

```java
package com.mamaput.mamaput.payments;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.mamaput.mamaput.shared.Signatures;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/webhooks/paystack")
public class PaystackWebhookController {

    record Charge(long id, String reference, int amount, String currency, String status) {
    }

    private final PaymentsService paymentsService;
    private final ReceivedEvents receivedEvents;
    private final ObjectMapper objectMapper;
    private final String secretKey;

    public PaystackWebhookController(PaymentsService paymentsService, ReceivedEvents receivedEvents,
                                     ObjectMapper objectMapper,
                                     @Value("${mama.put.paystack-secret-key:}") String secretKey) {
        this.paymentsService = paymentsService;
        this.receivedEvents = receivedEvents;
        this.objectMapper = objectMapper;
        this.secretKey = secretKey;
    }

    @PostMapping
    public ResponseEntity<Void> paystackWebhook(
            @RequestBody byte[] rawBody,
            @RequestHeader(value = "x-paystack-signature", required = false) String signature) {
        // 1. Is it really from Paystack? (exact raw bytes, before any parsing)
        String expected = Signatures.hmacHex("HmacSHA512", secretKey, rawBody);
        if (!Signatures.sameHex(expected, signature)) {
            throw new BadWebhookSignatureException();
        }

        // 2. Only now, parse it. (A signed but malformed body is our 400.)
        String event;
        Charge charge;
        try {
            JsonNode root = objectMapper.readTree(rawBody);
            JsonNode data = root.path("data");
            event = root.path("event").asText(null);
            charge = objectMapper.treeToValue(data, Charge.class);
            if (event == null || charge.reference() == null) {
                throw new BadWebhookBodyException();
            }
        } catch (JsonProcessingException ex) {
            throw new BadWebhookBodyException();
        }

        // 3. Events we don't handle: say "thanks", or Paystack keeps resending them.
        if (!"charge.success".equals(event)) {
            return ResponseEntity.ok().build();
        }
        String eventKey = event + ":" + charge.id();

        // 4. Seen it already? Then we're done.
        if (receivedEvents.has("paystack", eventKey)) {
            return ResponseEntity.ok().build();
        }

        // 5. Do the work (safe to repeat), THEN record it.
        paymentsService.settle(charge.reference(), new SeenPayment(
                "success".equals(charge.status()), charge.amount(), charge.currency(), null));
        receivedEvents.record("paystack", eventKey);
        return ResponseEntity.ok().build();
    }
}
```

with its two refusals in the established shape, both thrown into the one advice like the gate's: `BadWebhookSignatureException` (kind `UNAUTHENTICATED`, code `bad-webhook-signature`, "The webhook signature is not valid.") and `BadWebhookBodyException` (kind `INVALID`, code `bad-webhook-body`, "Unexpected webhook body.").

Read the order again, because each line earns its place:

1. **Signature first, before anything else.** Before parsing, before looking up anything. An unsigned request gets a 401 and costs us one hash.
2. **Parse only after.** We never run the parser on bytes from a stranger and trust the result. (A bad body that *is* signed by Paystack would be very strange; in this subject's door dialect it answers 400 `bad-webhook-body`, the same dialect malformed JSON answers everywhere else.)
3. **Answer 200 to events we don't care about.** Paystack sends other events too: transfers, refunds, subscriptions. If we answered 404, Paystack would think delivery failed and retry for days.
4. **Skip what we've handled.** Paystack's events don't carry their own event id, so we make a key from the event name and the charge's id, which is unique per transaction.
5. **Work first, record second.** This order is deliberate. If we recorded "handled" first and then crashed before `settle`, Paystack's retry would be skipped as "seen", and Ada's payment would be lost forever. Working first means the worst case is doing the work twice, and `settle` is built to be safe twice (the conditional `UPDATE` from part 1).

Which shows something important: the received-events table is a shortcut, not the real protection. The real protection is that `settle` is idempotent by itself. The table just saves us repeating work. Whenever you handle a webhook, ask "what if this exact one arrives twice, at the same time?", and make sure the answer is "nothing bad".

Two small spellings to notice. The bare ack is `ResponseEntity.ok().build()` — an empty 200, because the ack *is* the contract: fast, empty, unambiguous, and Paystack retries on anything but 2xx. And the handler declares no parsed body at all — no `@RequestBody Charge`, no DTO binding — deliberately: binding first would verify over bytes we invented, which is the whole trap.

**Answer fast.**

Paystack waits only a short time for our 200. If we're slow, it counts as failed and sends it again. Our handler does two quick queries, so we're fine. But if handling a payment ever means sending an email, a receipt PDF, and a notification, don't do it here. Record the payment, answer 200, and do the slow work afterwards, as a background job — that is the jobs arc two lessons on, left as plain words here so this lesson's order stays clean.

## Worked example 1: one signed charge.success, traced
<!-- bite: 56612c6c-f7d1-4eb8-bfb0-6bcdcf213c54 -->

Paystack posts the body from the top of this step, header `x-paystack-signature: <128 hex characters>`. Walk the handler:

| Step | Working | Result |
|---|---|---|
| Verify | HMAC-SHA512 of the exact bytes, secret from the environment, compared with `isEqual` | match — only Paystack could sign this |
| Parse | `readTree`, then the charge fields | event `charge.success`, amount 300000, currency `NGN` |
| Dedupe | `has("paystack", "charge.success:4099260516")` | false — never seen |
| Settle | amount and currency equal the row's; conditional flip wins | `"paid"`, `orders.paid_at` set |
| Record, ack | insert the event key; empty 200 | Paystack stops retrying |

Now change one byte of the body after Paystack signed it — say the amount becomes 30000. The recomputed HMAC differs in the first bytes it compares, `sameHex` is false, and the handler throws before any lookup: **401 `bad-webhook-signature`, zero database queries, zero parsing.** That ordering is the whole security story of this lesson in one row of the table.

## Seeing the webhook checked
<!-- bite: 08ab43e0-b238-4e97-9114-dd55a3ebc874 -->

Every check the handler makes, in order — first the exact-bytes signature, then the settle-once arbitration underneath it.

![Receiving Paystack webhook: the raw bytes are verified against the HMAC SHA512 signature in constant time before any parsing, only signed bytes are parsed, unhandled events are acked 200 fast, and a signature mismatch is refused 401 before any lookup happens.](../../../images/sb7-webhook-check.svg)

## Step 2: testing webhooks on your own laptop
<!-- bite: 93be1519-70ad-451b-a62c-8a26daa2a222 -->

Paystack's servers can't reach `http://localhost:8080`. That's your laptop, not the internet.

During development, use a **tunnel**: a small program that gives you a public HTTPS address and forwards everything it receives to your laptop. [[devops/02-networking-and-web/03-local-https-tunnels|Local HTTPS Tunnels]] shows how. Start one pointing at port 8080, copy its address, and in Paystack's dashboard (test mode) set the webhook URL to `https://<your-tunnel-address>/webhooks/paystack`. Pay with a test card, and watch the request arrive in your logs.

You can also send yourself a correctly signed webhook, which is handy for checking the signature code without any tunnel:

```bash
BODY='{"event":"charge.success","data":{"id":1,"reference":"mp-42-...","amount":300000,"currency":"NGN","status":"success"}}'
SIG=$(printf '%s' "$BODY" | openssl dgst -sha512 -hmac "$PAYSTACK_SECRET_KEY" | sed 's/^.* //')

curl -X POST http://127.0.0.1:8080/webhooks/paystack \
  -H "Content-Type: application/json" \
  -H "x-paystack-signature: $SIG" \
  --data "$BODY"
```

Use a real reference from part 1 instead of `mp-42-...`. Then try it with one character of `$BODY` changed after signing: you should get the 401.

**Honesty note, stated once:** no tunnel was started and no Paystack call was made while writing this lesson — there is no network here, and the tunnel run is on the live-check list. The curl above is printed as a method to run, not as a run that happened. What *was* verified while writing is the arithmetic underneath it: the HMAC-SHA512 vector over this exact body shape, the tampered-body mismatch, and the re-serialised-bytes mismatch, all computed with Python's `hmac` and `hashlib` in the batch diagram script.

## Step 3: the backup, verifying ourselves
<!-- bite: d8e157e4-755a-46c0-a47f-b90f85d06bd3 -->

Webhooks are reliable, not perfect. Our server might be down for the 72 hours Paystack keeps retrying (it happens, though rarely). Or a setting in the dashboard might be wrong. So we add a second path to the truth: asking Paystack directly.

`PaymentsService` gains `check`, and `PaymentsController` gains its route:

```java
    public PaymentStatusView check(AuthUser actor, String reference) {
        Payment payment = payments.findByReference(reference)
                .orElseThrow(() -> new PaymentNotFoundException(reference));
        orders.get(actor, payment.orderId());          // 404 unless it's the actor's order

        if (payment.status() == PaymentStatus.STARTED) {
            settle(reference, provider.verify(reference));
        }
        Payment latest = payments.findByReference(reference).orElseThrow();
        return new PaymentStatusView(latest.reference(), latest.status().wire());
    }
```

```java
    public record PaymentStatusView(String reference, String status) {
    }
```

```java
    @GetMapping("/payments/{reference}")
    @RequiresLogin
    public Envelope<PaymentStatusView> checkPayment(AuthUser currentUser,
                                                    @PathVariable String reference) {
        return new Envelope<>(paymentsService.check(currentUser, reference), null);
    }
```

(The handler carries its full path on the mapping, as the checkout handler does — `PaymentsController` has no class-level prefix. The shape that matters is login-gated, ownership-checked through `orders.get`, and settled through the same `settle`. `PaymentNotFoundException`: kind `NOT_FOUND`, code `payment-not-found`, "Payment <reference> was not found.")

The browser's visit is only a nudge to go and ask Paystack. The answer comes from `provider.verify`, using our secret key, from our server, and it goes through the same `settle` as the webhook. So whether the webhook or the verify call gets there first, the order is paid once, with the same checks. For payments still `started` after an hour, a scheduled job can run the same verify for each — that safety net is named here in plain words and built with the jobs, two lessons on.

The pin moves again, derived in the open: **40 + 2 = 42** — the webhook receiver and the verify route. The classification needs one honest sentence: the webhook carries no gate annotation, so the startup audit (Authentication 3, grown in Authorization 1) classifies it **public** — 13 public becomes **14** — with the comment that its credential is the signature, not a token, and its refusal is tested over HTTP, not by annotation. The verify route is login-gated with ownership inside the service: 6 login becomes **7**. Permission stays 21. The contract count moves in the same change:

```java
        assertEquals(42, countOperations(document));   // 40 + webhook receiver + verify route
```

(One knock-on, in your own tests rather than the app: any test that marks an order `ready` as staff without paying it first now answers 422 — the next step. Update the seed to pay through the fake provider first, and the expectations stand. The lesson text of Testing 2 stays as written for its stage; the test file evolves with the app, which is the point of having tests.)

## Step 4: only paid orders get cooked
<!-- bite: c248c574-2f69-4829-add3-d0520bf5d422 -->

Now Mama's rule: the kitchen doesn't cook unpaid orders. In `OrdersService.changeStatus`, before the change, the order is loaded and asked:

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
        return ordersRepository.updateStatus(orderId, status)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
    }
```

(`OrderNotPaidException`: kind `RULE_BROKEN`, code `order-not-paid`, "This order hasn't been paid for yet." The permission check still runs first, so a customer still hears 403 `not-allowed`, never this rule. And `OrdersService` already holds the `ordersRepository` field from Authorization 2 — no new wiring.)

## Worked example 2: the same webhook, three times, plus a forgery
<!-- bite: a8d0fa3b-eae2-40e9-91b7-089c3bfeddbe -->

The charge.success from Worked example 1 is delivered again, twice more (Paystack retries while our ack is in flight; a tunnel hiccup does the same), and then a stranger posts the same body with a guessed signature:

| Delivery | Signature | `has` check | `settle` | Answer |
|---|---|---|---|---|
| 1st | valid | false | flips `started`, sets `paid_at` | 200 |
| 2nd | valid | true | not called | 200 |
| 3rd | valid | true | not called | 200 |
| Forgery | invalid | never reached | never called | 401 |

Counts after all four: payments flipped **1** time, orders paid **1** time, received-events rows **1**. And delete the shortcut table mentally: deliveries 2 and 3 would call `settle`, whose conditional update finds the status already `succeeded` and changes nothing — the table is an optimisation, the conditional update is the guarantee. That is also why the verify call from Step 3 can race the webhook safely: both doors end in the same flip.

## Seeing settle once
<!-- bite: 700bc938-1422-480a-a318-aa264e4bf719 -->

The duplicate deliveries from the worked example, and the arbitration underneath the shortcut.

![Settling exactly once: the first caller flips the payment from started to succeeded with a conditional update and sets paid_at in the same transaction, while duplicate webhooks and a racing verify call find the status already succeeded, update nothing, and are acked 200 without counting the payment twice.](../../../images/sb7-settle-once.svg)

## The Java in this lesson
<!-- bite: 203b1846-5186-4e7b-bc6e-95a9a14de75b -->

1. **`@RequestBody byte[] rawBody`**: The handler binds the body as raw bytes — the framework's cached body, read once from the servlet stream, with no JSON parsing involved. That array is exactly what the signature covers and exactly what we later parse ourselves.
2. **`Mac.getInstance("HmacSHA512")` with `SecretKeySpec`**: The JDK's HMAC over the secret's UTF-8 bytes. Naming the charset matters: a secret read as bytes in one encoding and hashed in another verifies against nothing.
3. **`MessageDigest.isEqual(x, y)` on the decoded hex**: Constant-time comparison for equal lengths, after `HexFormat.parseHex` has refused garbage into a plain `false` — a missing header, a truncated signature and a forgery all take the same 401 door.
4. **`objectMapper.treeToValue(data, Charge.class)` after `readTree`**: Two-step parsing on purpose — the envelope first (we only act on one event name), the charge record second, both only after verification.
5. **`ResponseEntity.ok().build()`**: The empty 200 ack. No body, no envelope: Paystack is not our API client and reads nothing but the status.
6. **`orders.get(actor, payment.orderId())` reused inside `check`**: The ownership rule is not re-implemented for payments. One `get`, one 404 dialect, every door that touches an order.

## Your project so far
<!-- bite: 1a6042bd-71c9-4672-b133-006053313dbc -->

```text
mama-put/
├── src/main/resources/db/migration/
│   └── V012__webhook_events_received.sql  ← NEW: provider + event_key primary key
└── src/main/java/com/mamaput/mamaput/
    ├── shared/
    │   └── Signatures.java               ← NEW: hmacHex, sameHex (constant-time)
    ├── orders/
    │   └── OrdersService.java            ← changeStatus refuses ready for unpaid orders
    └── payments/
        ├── PaystackWebhookController.java ← NEW: raw bytes, verify, parse, settle once
        ├── ReceivedEvents.java            ← NEW: has/record over webhook_events_received
        ├── PgReceivedEvents.java          ← NEW @Profile("postgres")
        ├── InMemoryReceivedEvents.java    ← NEW @Profile("!postgres"): synchronized twin
        ├── PaymentsService.java           ← + check(): verify-call backup through settle
        ├── PaymentsController.java        ← + GET /payments/{reference} (pin 42)
        ├── BadWebhookSignatureException.java · BadWebhookBodyException.java ← NEW
        └── PaymentNotFoundException.java  ← NEW
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: 4676da38-a929-490e-9b21-c6526039be1c -->

1. **Verifying the signature over re-serialised JSON.** Whitespace and key order change the bytes and break every real webhook. Verify over the `byte[]` exactly as received.
2. **Parsing or binding before verifying.** Unsigned bytes from a stranger get one hash computation and a 401 — nothing more.
3. **Recording "handled" before doing the work.** A crash then loses the payment forever when the retry is skipped as "seen". Work first, record second; settle makes the repeat safe.
4. **Answering 404 to events you don't handle.** Paystack retries for days. Unknown events get a fast 200.
5. **Trusting the redirect (again).** The verify route exists precisely so the browser's visit is only a nudge toward asking Paystack ourselves.
6. **Putting the webhook behind the login gate.** Paystack sends no bearer token. The signature is the credential; `@RequiresLogin` here would refuse every real webhook with a 401 `login-required` and settle nothing.

## Check your understanding
<!-- bite: 5a77a9ae-0777-4ca2-bf12-f642d224b633 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9f156d50" -->
   Someone sends a webhook-shaped body with header `x-paystack-signature` computed over a re-serialised version of the same JSON (their copy has no spaces after colons; the bytes that arrived do). What happens?

   - [x] 401 `bad-webhook-signature`: the HMAC over the exact raw bytes doesn't match a signature made over different bytes
   - [ ] 200: the JSON is the same, so the signature must be
   - [ ] 200: signature checks are optional for small bodies
   - [ ] 400 validation_failed from the door

   <details><summary>Answer</summary>

   Signatures are over exact bytes. Re-serialised JSON is different bytes, so its HMAC differs — which is why the handler binds `byte[]` and never declares a parsed body.

   </details>

2. <!-- q: mcq id="b4da9c8f" -->
   The same `charge.success` webhook arrives twice, a minute apart. What happens on the second arrival?

   - [x] 200 immediately: the event key `charge.success:<charge id>` is already recorded (and even without the table, `settle`'s conditional UPDATE would no-op)
   - [ ] The order is marked paid a second time
   - [ ] 409 Conflict
   - [ ] 401, because the signature is stale

   <details><summary>Answer</summary>

   The received-events check short-circuits it. And beneath that shortcut, `markSucceeded`'s `WHERE status = 'started'` guarantees exactly-once even if the shortcut table were lost.

   </details>

3. <!-- q: open id="2db54073" -->
   Why compare signatures with `MessageDigest.isEqual` instead of `equals`?

   <details><summary>Answer</summary>

   `equals` can stop at the first differing character, leaking how much of a guessed signature is right through timing. `isEqual` compares every byte in constant time (for equal lengths), so rejection timing carries no prefix information.

   </details>

4. <!-- q: mcq id="930955ff" -->
   The handler records `handled` first, then crashes before `settle` runs. Paystack retries the webhook. What happens, and how does the lesson's order fix it?

   - [x] With record-first, the retry is skipped as seen and the payment is lost; work-first (settle, then record) makes the retry redo safe work instead
   - [ ] Nothing; Paystack stops retrying after one failure
   - [ ] The order is paid twice
   - [ ] The 401 signature check catches it

   <details><summary>Answer</summary>

   Record-first turns a crash into permanent loss. Work-first turns the same crash into a repeated `settle`, which the conditional UPDATE makes harmless — at-least-once delivery plus an idempotent handler.

   </details>

5. <!-- q: mcq id="e4bd7576" -->
   Paystack sends an event this app doesn't handle, correctly signed. What should the route answer?

   - [x] 200, quickly, having done nothing
   - [ ] 404, so Paystack stops sending it
   - [ ] 400 validation_failed
   - [ ] 401, because the event is unknown

   <details><summary>Answer</summary>

   A non-2xx answer makes Paystack retry the event for days. Acking unknown events with 200 is what "thanks, noted" means in webhook protocol.

   </details>

6. <!-- q: exact id="e00e05c2" answer="42" -->
   The pin was 40 after the checkout route. This lesson adds the webhook receiver (public by annotation, signature-gated) and the verify route (login-gated). What does the contract test assert now?

   <details><summary>Answer</summary>

   42 = 40 + 1 + 1, with the sets at 14 public + 7 login + 21 permission. The webhook is counted in the open, unlike the static photo serving Security 2 excluded as machinery — it is an operation we promise to Paystack.

   </details>

## Practice
<!-- bite: dfbf1dde-258e-421c-b127-208a5ac7c9cc -->

1. With a Paystack test key in the environment, pay for a real order through the tunnelled webhook URL and watch `payments.status` flip to `succeeded` and `orders.paid_at` set — without ever visiting the redirect.
2. Send yourself the signed curl from Step 2 twice, and once with one body character changed after signing.

**Done when** the tunnelled payment settles the order exactly once, the self-signed curl settles a second test payment, the tampered body gets 401 `bad-webhook-signature`, a signed malformed body gets 400 `bad-webhook-body`, and marking an unpaid order ready answers 422 `order-not-paid`.

## Before moving on
<!-- bite: 6d6348f7-d30a-49f7-9e65-895db297c9cb -->

A customer can now pay and be believed: signature checked over exact bytes, amount and currency compared against what we asked, the order marked paid exactly once however many times the webhook or verify call arrives, and the kitchen refuses unpaid orders.

Now the other direction: when the kitchen marks an order ready, Okada Riders should hear about it at once — signed, timestamped, and retried until they ack.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/040-payments-and-webhooks-3|Payments and Webhooks 3: Sending Our Own Webhooks]]. Signed deliveries to Okada Riders with backoff and jitter, claimed safely by rival senders.

## Related
<!-- bite: 5c52e994-50ac-47b0-b152-831425bc5a2b -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/038-payments-and-webhooks-1|Previous: Payments and Webhooks 1]]
- [[backend/frameworks/spring-boot/04-who-can-do-what/035-idempotency-2|Idempotency 2]] — the cached-body filter whose placement this lesson argues again

## About this lesson
<!-- bite: 85017677-1ef5-4f94-bba3-740dc80f1e5b -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2: Receiving Paystack's Webhook]]. Written from that lesson in Spring idiom (the raw body bound as `byte[]` in the controller — a second cached-body placement argued aloud against a filter home, which would own a second problem shape outside the advice, and against an interceptor home, which is Idempotency 2's rejected split; the webhook route outside `AuthenticateFilter`'s stashing and `IdempotencyFilter`'s scope by design, still inside the general rate limit; `MessageDigest.isEqual` over decoded hex; `V012__webhook_events_received`; the verify route through the same `settle`; the kitchen's paid-only rule in `changeStatus`), against the post-Payments-1 state (pin 40 → 42 = 14 public + 7 login + 21 permission, the webhook counted as the public-by-annotation, signature-gated operation it is), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the HMAC-SHA512 vector, tamper and re-serialise refusals, settle-once counts (1 flip, 1 paid order, 1 received row over three deliveries plus a forgery) and pin arithmetic were modelled in the batch diagram script (`scripts/diagrams/spring_batch7.py`, asserted before drawing) — but no Maven resolution, no `byte[]` binding behaviour, no tunnel, no Paystack call and no HTTP answer was observed, there being no Spring jars locally and no network installs and no tunnel started by instruction; the `byte[]` converter's refusal to parse, the `x-paystack-signature` header reaching the handler under that exact name, and `treeToValue` behaviour on the pinned line head this batch's live-check list. Lessons pin `postgres:17`; the `V012` SQL was also run on a labelled scratch `postgres:16-alpine`. The tunnel steps are printed as a method, not a run that happened.
- **Level:** Intermediate → Advanced. Lesson 39, part 2 of 3 on payments and webhooks, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers receiving webhooks with the raw body as `byte[]`, HMAC-SHA512 signatures compared in constant time, settling exactly once with a dedupe shortcut over a conditional UPDATE, testing through a tunnel (labelled not-run-here) or a self-signed curl, the verify-call backup, and refusing to cook unpaid orders.
