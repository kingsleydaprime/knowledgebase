---
id: 1a31a270-406d-4f08-a580-cec4dfdc90ba
---

# Payments and Webhooks 2: Receiving Paystack's Webhook

[[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|Payments and Webhooks 1]] started the checkout and built `settle` so the news counts once — but the news itself hasn't arrived yet. How does Paystack's webhook prove it really came from Paystack, byte for byte, before we believe a word of it? And what stops the same good news, arriving three times at once, counting three times?

## Before you start
<!-- bite: fd28ea3c-3b2e-4318-83e0-bcfdf07c3bb1 -->

You should have:

1. Finished [[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|Payments and Webhooks 1]], so a test-mode checkout link comes back, `settle` exists, and `cargo test` passes.

After this lesson you will be able to:

1. Check Paystack's HMAC signature on the exact body bytes, in constant time, before parsing anything.
2. Answer duplicates and unhandled events safely: work first, record second, 200 to what we don't handle.
3. Back the webhook up with our own verify call through the same `settle`, and let only paid orders get cooked.

## What checking a webhook is
<!-- bite: 2a75dcc4-8009-4708-8f8b-cb9b3c1224fc -->

**Checking a webhook means proving, on the exact bytes that arrived, that it came from the sender and was not changed on the way — before reading any of it.** The signature covers bytes, not meanings: `{"event":"charge.success"}` and the same JSON with a space are different bytes with different signatures. So the handler keeps the body untouched, checks the stamp, and only then reads it.

This is part 2 of 3 on payments and webhooks. Here the route receives Paystack's news: signature first, duplicates skipped, the verify call as backup, and paid before cooked. [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Payments and Webhooks 3]] turns around and sends our own signed webhooks to Okada Riders.

## Where we stopped
<!-- bite: 5ae32a6b-533a-4ae2-889e-f20a60a26f0d -->

Ada has the checkout link, and in test mode she has paid. Paystack now wants to POST its news to a URL on our server — a route that does not exist yet, with no login on it, because the signature is its protection. And the redirect back to `/payment-done` is still tempting, and still proves nothing.

## Terms used in this lesson
<!-- bite: 0b49db2b-c4a0-482a-b2cc-58a1cc1048ee -->

1. **Signature**: This is a code worked out from the webhook's exact body and a secret only the sender and we know. If the code matches, the webhook really came from the sender and wasn't changed on the way.
2. **HMAC**: This stands for **hash-based message authentication code**. It's the recipe for that code: mix the secret and the message, then hash them. Without the secret, nobody can make a matching code.
3. **At-least-once delivery**: This means the sender promises every webhook arrives *at least* once, and sometimes more than once. Receivers must cope with duplicates.
4. **Verify call**: This is an API call *we* make to Paystack, asking "what really happened to payment `mp-42-...`?". It's our backup when we haven't heard a webhook.

(Payment provider, checkout, reference, webhook and HTTP client are [[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|Payments and Webhooks 1]]' Terms.)

## Step 5: receiving the webhook
<!-- bite: acbe006c-9aca-481f-9d23-c6b60a3fbc52 -->

When the payment succeeds, Paystack sends a POST to the webhook URL you set in its dashboard (Settings → API Keys & Webhooks). The body looks like this, trimmed:

```json
{
  "event": "charge.success",
  "data": {
    "id": 4099260516,
    "reference": "mp-11-0782ADB6E985A44A7B19963E",
    "amount": 300000,
    "currency": "NGN",
    "status": "success"
  }
}
```

And one header that matters: `x-paystack-signature`. Paystack works it out as the **HMAC SHA-512** of the exact body bytes, using your secret key, written as hex. We work out the same thing. If they match, only someone with our secret key could have made this request, and that's Paystack.

### The exact bytes, in Axum

You can't check a signature on JSON that's been read and written again. `{"event":"charge.success"}` and `{"event": "charge.success"}` mean the same thing, but they're different bytes, with different signatures. The check needs the bytes exactly as they arrived.

So the handler doesn't take `Json<T>`. `Json` reads the body, turns it into a struct and throws the bytes away. It takes **`Bytes`**, an extractor that reads the whole body and hands it over untouched. The handler checks the signature on those bytes, and only then reads them as JSON itself.

A body is a stream that can be read only once, so in Axum only the **last** argument of a handler may take it ([[backend/frameworks/axum/02-the-core-backend/003-routing-and-extractors|Routing and Extractors]]). `HeaderMap` and `State` read only the request's head, so they go first and `body: Bytes` goes last. Express has to mount a special raw parser before its JSON parser for this; in Axum, choosing the extractor is the whole job.

### Its own place

The webhook needs the opposite of most of our protections. It has no login: the signature is its protection. It isn't part of our API versions either: `/v1` and `/v2` describe *our* shapes, and this route receives Paystack's. So it lives at `/webhooks/paystack`, outside both.

In net/http this route needed a separate middleware chain, because its rate limit ran on every request. Ours never did: [[backend/frameworks/axum/04-who-can-do-what/034-security-1|Security 1]] put the limiter on the password routes only, and logins are extractors, not layers. So the webhook simply leaves out what it doesn't need. It only has to raise one limit. Paystack's events carry more than a webhook of ours ever will, and [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2]]' 16 KB body limit is too small. `DefaultBodyLimit` works by leaving a note on the request, and the layer nearest the handler writes last, so the **innermost limit wins**.

The end of `src/payments/webhook.rs` shows the handler; the start is the route and the types:

```rust
//! `POST /webhooks/paystack`: Paystack telling us what happened to a payment.

use std::sync::Arc;

use axum::{
    Router,
    body::Bytes,
    extract::{DefaultBodyLimit, FromRef, State},
    http::{HeaderMap, StatusCode},
    routing::post,
};
use serde::Deserialize;

use super::{model::Seen, service::PaymentService};
use crate::{
    http::ApiError,
    money::Kobo,
    signing::{HmacSha512, verify_hex},
};

/// The key Paystack signs webhooks with: our secret key. Cheap to clone; never printed.
#[derive(Clone)]
pub struct WebhookSecret(Arc<str>);

impl WebhookSecret {
    pub fn new(secret: &str) -> Self {
        WebhookSecret(secret.into())
    }
}

/// Outside `/v1` and `/v2`: our versions describe our shapes, and this is Paystack's.
pub fn webhook_router<S>() -> Router<S>
where
    S: Clone + Send + Sync + 'static,
    PaymentService: FromRef<S>,
    WebhookSecret: FromRef<S>,
{
    // Paystack's events can be bigger than anything our clients send. The innermost limit wins.
    Router::new().route("/webhooks/paystack", post(paystack).layer(DefaultBodyLimit::max(100 * 1024)))
}

/// What Paystack sends. `event` says which kind; `data`'s shape depends on it, so it waits as plain JSON.
#[derive(Deserialize)]
struct Event {
    event: String,
    #[serde(default)]
    data: serde_json::Value,
}

#[derive(Deserialize)]
struct Charge {
    id: i64,
    reference: String,
    amount: i64,
    currency: String,
    status: String,
}
```

and in `src/lib.rs`, next to the other routes:

```rust
        .merge(payments::webhook_router())
```

### Checking the signature

`src/signing.rs`, since our own webhooks will need signatures too:

```rust
//! HMAC signatures, for webhooks in both directions: checking Paystack's, and making our own.

use hmac::{Hmac, KeyInit, Mac};
use sha2::{Sha256, Sha512};

/// What Paystack signs its webhooks with.
pub type HmacSha512 = Hmac<Sha512>;
/// What we sign ours with.
pub type HmacSha256 = Hmac<Sha256>;

/// The HMAC of `message` with `secret`, as hex. `M` picks the hash: `HmacSha256` or `HmacSha512`.
pub fn sign_hex<M: Mac + KeyInit>(secret: &[u8], message: &[u8]) -> String {
    let mut mac = M::new_from_slice(secret).expect("HMAC takes a key of any length");
    mac.update(message);
    hex::encode(mac.finalize().into_bytes())
}

/// Is `signature` (hex) the HMAC of `message` with `secret`? Compared in constant time.
/// A signature that's empty, not hex, or the wrong length never matches.
pub fn verify_hex<M: Mac + KeyInit>(secret: &[u8], message: &[u8], signature: &[u8]) -> bool {
    let Ok(signature) = hex::decode(signature) else {
        return false;
    };
    let mut mac = M::new_from_slice(secret).expect("HMAC takes a key of any length");
    mac.update(message);
    mac.verify_slice(&signature).is_ok()
}
```

Why not compare the two hex strings with `==`? Because `==` stops at the first different character. A wrong signature that starts with the right three characters takes a tiny bit longer to refuse than one that's wrong from the first. With enough tries and careful timing, an attacker can use that difference to find the right signature one character at a time. `verify_slice` always compares every byte, so it takes the same time whatever the answer. It's [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]]' `ct_eq` for the staff key, built into the HMAC.

`verify_slice` also refuses a signature of the wrong length, so an empty header can't "match" anything. And `hex::decode` refuses anything that isn't hex, so a strange header is a plain "no", never a panic.

`sign_hex` and `verify_hex` are **generic** over `M`, the kind of HMAC. `M: Mac + KeyInit` means "any type that can be made from a key and works as a MAC". `Hmac<Sha512>` is one, `Hmac<Sha256>` another, and the type aliases give them short names. The caller chooses with `::<>`: `verify_hex::<HmacSha512>(...)`. That's how the same two functions check Paystack's SHA-512 signatures and make our SHA-256 ones.

### The webhook handler

```rust
async fn paystack(
    State(payments): State<PaymentService>,
    State(secret): State<WebhookSecret>,
    headers: HeaderMap,
    body: Bytes,
) -> Result<StatusCode, ApiError> {
    // 1. Really from Paystack? Check the exact bytes that arrived, before anything else.
    let signature = headers.get("x-paystack-signature").map(|v| v.as_bytes()).unwrap_or_default();
    if !verify_hex::<HmacSha512>(secret.0.as_bytes(), &body, signature) {
        return Err(ApiError::new(
            StatusCode::UNAUTHORIZED,
            "bad-webhook-signature",
            "Signature not valid",
            "The webhook signature is not valid.",
        ));
    }

    // 2. Only now, read it.
    let bad_body = || ApiError::new(StatusCode::BAD_REQUEST, "bad-webhook-body", "Unexpected webhook", "Unexpected webhook body.");
    let event: Event = serde_json::from_slice(&body).map_err(|_| bad_body())?;
    // 3. An event we don't handle: say thanks anyway, or Paystack sends it again for days.
    if event.event != "charge.success" {
        return Ok(StatusCode::OK);
    }
    let charge: Charge = serde_json::from_value(event.data).map_err(|_| bad_body())?;
    let key = format!("charge.success:{}", charge.id);

    // 4. Handled it already? Then we're done.
    if payments.seen_event("paystack", &key).await? {
        return Ok(StatusCode::OK);
    }

    // 5. Do the work (it's safe twice), THEN record it.
    let seen = Seen { succeeded: charge.status == "success", amount: Kobo(charge.amount), currency: charge.currency };
    let outcome = payments.settle(&charge.reference, seen).await?;
    payments.record_event("paystack", &key).await?;
    tracing::info!(reference = charge.reference, ?outcome, "paystack webhook");
    Ok(StatusCode::OK)
}
```

Read it from top to bottom: the order is what keeps it safe.

1. **The signature first, before anything else.** Before reading the JSON, before looking anything up. An unsigned request gets a 401 and costs us one hash. The body is capped at 100 KB, because even checking a signature means reading the body, and a stranger could send gigabytes.
2. **Read it only after.** We never parse bytes from a stranger. `data` waits as a plain `serde_json::Value` until we know which event it is, and `from_value` then reads it as a `Charge`. (A neater idea, an enum with one variant per event and `#[serde(other)]` for the rest, doesn't work here: serde can't skip the `data` of an event it doesn't know. A test caught that, which is what tests are for.)
3. **Answer 200 to events we don't handle.** Paystack sends other events too: transfers, refunds, subscriptions. If we answered 404, Paystack would think delivery failed and send it again for days.
4. **Skip what we've handled.** Paystack's events don't carry an event ID of their own, so we make a key from the event's name and the charge's id, which is unique per payment.
5. **Work first, record second.** This order is on purpose. If we recorded "handled" first and then crashed before `settle`, Paystack's retry would be skipped as "seen", and Ada's payment would be lost for ever. Working first means the worst case is doing the work twice, and `settle` is built to be safe twice.

So the received-events table is a shortcut, not the real protection. The real protection is that `settle` is safe to repeat by itself; the table just saves repeating work. Whenever you handle a webhook, ask "what if this exact one arrives twice, at the same moment?", and make sure the answer is "nothing bad".

## Seeing the exact bytes checked
<!-- bite: 4d003f2c-b395-4ef4-81da-927c0823962a -->

The whole order of the handler in one picture. Change one character after signing and the signature refuses it; send the same signed body twice and the second is skipped after the 200.

![The webhook handler keeps the exact bytes (Bytes, never Json first), checks the HMAC-SHA512 signature on them, and only then reads the JSON: work first and record second, so a crash can repeat the work but never lose the payment, and duplicates are skipped afterwards](../../../images/ax-webhook-bytes.svg)

This route doesn't use [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-2|Idempotency 2]]' middleware either. That needs a logged-in customer and a key they chose. Paystack has neither; the charge's id is its natural key, and `settle` is safe to repeat anyway.

`seen_event` and `record_event` are two small queries in the store: `SELECT EXISTS (...)`, and an `INSERT ... ON CONFLICT DO NOTHING`.

### Answer fast

Paystack waits only a short time for our 200. If we're slow, it counts as failed and comes again. Our handler runs a few quick queries, so we're fine. But if handling a payment ever means sending an email, a receipt and a notification, don't do it here. Record the payment, answer 200, and do the slow work afterwards. That's exactly what [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Background Jobs 1]] is for.

## Step 6: testing webhooks on your own laptop
<!-- bite: a0ac3769-29bc-4ac1-a42f-5a6a175dde72 -->

Paystack's servers can't reach `http://localhost:8080`. That's your laptop, not the internet.

During development, use a **tunnel**: a small program that gives you a public HTTPS address and passes everything it receives to your laptop. [[devops/02-networking-and-web/03-local-https-tunnels|Local HTTPS Tunnels]] shows how. Start one pointing at port 8080, copy its address, and in Paystack's dashboard (test mode) set the webhook URL to `https://<your-tunnel-address>/webhooks/paystack`. Pay with a test card, and watch the request arrive in your logs.

You can also sign a webhook yourself, which checks the signature code without any tunnel:

```bash
BODY='{"event":"charge.success","data":{"id":4099260516,"reference":"mp-11-0782ADB6E985A44A7B19963E","amount":300000,"currency":"NGN","status":"success"}}'
SIG=$(printf '%s' "$BODY" | openssl dgst -sha512 -hmac "$PAYSTACK_SECRET_KEY" | sed 's/^.* //')

curl -si -X POST localhost:8080/webhooks/paystack \
  -H "Content-Type: application/json" -H "X-Paystack-Signature: $SIG" \
  --data "$BODY" | head -1
```

```text
HTTP/1.1 200 OK
```

`openssl dgst -sha512 -hmac` makes the same HMAC our Rust code makes, and `sed 's/^.* //'` keeps only the hex at the end of its output. Use your own reference from step 4, and that order's amount. The log shows what happened:

```text
INFO request{method=POST path="/webhooks/paystack" ...}: mama_put::payments::webhook: paystack webhook reference="mp-11-0782ADB6E985A44A7B19963E" outcome=Paid
```

Send it again and you get another 200, with no log line: it was skipped as already handled. Now change one character after signing, with `--data "${BODY/300000/30000}"`, which pretends the amount was ₦300:

```text
HTTP/1.1 401 Unauthorized
{"type":"https://mamaput.example/problems/bad-webhook-signature","title":"Signature not valid","status":401,"detail":"The webhook signature is not valid.","code":"bad-webhook-signature","requestId":"88fd5dc5-3d27-4294-8aa2-bc43bb9aab73"}
```

## Step 7: the backup, verifying ourselves
<!-- bite: fca62369-ed53-4389-8b75-27342675eb1f -->

Webhooks are reliable, not perfect. Our server might be down for all the days Paystack keeps trying (it's rare, but it happens). Or a setting in the dashboard might be wrong. So there's a second path to the truth: asking Paystack directly.

When Ada lands back on our site, her app calls `GET /v2/payments/{reference}`, and the service does:

```rust
    /// A payment, for someone who may see its order. Still `started`? Ask Paystack ourselves first:
    /// the backup for a webhook that never came.
    pub async fn check(&self, who: Identity, reference: &str) -> Result<Payment, PaymentError> {
        let payment = self.store.find(reference).await?.ok_or(PaymentError::NotFound)?;
        // Someone else's payment is "no such payment", so references can't be probed.
        self.orders.get(payment.order_id, who).await.map_err(|e| match e {
            OrderError::NotFound(_) => PaymentError::NotFound,
            e => e.into(),
        })?;
        if payment.status != PaymentStatus::Started {
            return Ok(payment);
        }
        let seen = self.provider.verify(reference).await?;
        self.settle(reference, seen).await?;
        self.store.find(reference).await?.ok_or(PaymentError::NotFound)
    }
```

The browser's visit is only a *nudge* to go and ask Paystack. The answer comes from `verify`, made from our server with our secret key, and it goes through the same `settle` as the webhook. So whether the webhook or the verify call gets there first, the order is paid once, with the same checks.

```bash
curl -s localhost:8080/v2/payments/mp-12-8541E82DBE59839F159E7624 -H "Authorization: Bearer $TOKEN"
```

```json
{
    "data": {
        "reference": "mp-12-8541E82DBE59839F159E7624",
        "orderId": 12,
        "amount": {
            "amount": 300000,
            "currency": "NGN"
        },
        "status": "succeeded"
    }
}
```

Someone else's payment is the same `payment-not-found` as no payment at all: [[backend/frameworks/axum/04-who-can-do-what/033-authorization-2|Authorization 2]]' rule, so references can't be probed.

For payments still `started` after an hour, a scheduled job can run the same verify for each. That's the safety net under the safety net, and it's one of the jobs in [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Background Jobs 1]].

## Step 8: only paid orders get cooked
<!-- bite: f2ac69d7-580f-4b0f-8b70-634d53136905 -->

Now Mama's rule: the kitchen doesn't cook unpaid orders. In `src/orders/service.rs`, `set_status` now looks at the order first:

```rust
    /// Moves an order forward: pending → ready → collected. Never back, and never past pending unpaid.
    pub async fn set_status(&self, id: i64, to: Status) -> Result<Order, OrderError> {
        let order = self.store.find(id).await?.ok_or(OrderError::NotFound(id))?;
        // Checking first is safe here, unlike with plates: an order can't become unpaid again.
        if to != Status::Pending && !order.paid {
            return Err(OrderError::NotPaid);
        }
        let earlier: Vec<Status> = Status::ALL.into_iter().filter(|s| *s < to).collect();
        let Some(order) = self.store.set_status(id, to, &earlier).await? else {
            return Err(OrderError::BadStatusChange { from: order.status, to });
        };
        if to == Status::Ready {
            self.events.ready(&order).await?;
        }
        Ok(order)
    }
```

Checking first and changing after is the gap the guarded `UPDATE` exists to close, so why is it fine here? Because `paid` only ever goes one way. Two cooks can't both take the last plate, so plates needed one guarded statement. But an order can't become *unpaid* between the check and the change, so the check can't go stale in a way that matters. Always ask "can this change back in between?" before you choose.

The `self.events.ready(...)` line is for step 9. The kitchen screen in [[backend/frameworks/axum/05-what-real-products-need/052-real-time-1|Real-time Updates 1]] will show only paid orders, but the rule lives here, in the service, where no screen can skip it.

```text
{"type":"https://mamaput.example/problems/order-not-paid","title":"Not paid for yet","status":409,"detail":"this order hasn't been paid for yet","code":"order-not-paid", ...}
```

What about v1's orders, which have no customer and so can't start a checkout? And customers who simply pay at the counter? They pay in cash, and the kitchen records it:

```rust
/// For customers who pay at the counter: v1's, and anyone without a card.
async fn paid_in_cash<V: OrderVersion>(
    _kitchen: V::Kitchen<OrderMarkPaid>,
    State(orders): State<OrderService>,
    Path(id): Path<i64>,
) -> Result<Data<V::Order>, ApiError> {
    Ok(Data(orders.mark_paid(id).await?.into()))
}
```

with `.route("/orders/{id}/paid-in-cash", post(paid_in_cash::<V>))` in the order router, and a new permission, `OrderMarkPaid`, for staff. Because the guard is `V::Kitchen<OrderMarkPaid>` ([[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Authorization 1]]' generic associated type), v1's kitchen marks cash with the staff key and v2's with a staff login, from one handler. `OrderService::mark_paid` is a guarded `UPDATE ... WHERE id = $1 AND paid_at IS NULL`, so marking it twice is a 409 `order-already-paid`, not a second payment.

## The Rust in this lesson
<!-- bite: a099c4be-6894-46f9-9184-a2b6d7ade151 -->

1. **`Bytes`, as an extractor**: The whole body, untouched. A body can be read once, so only a handler's last argument may take it.
2. **Generic functions with trait bounds**, `fn sign_hex<M: Mac + KeyInit>(...)`: One function for any type with those abilities. The caller picks the type with a **turbofish**, `sign_hex::<HmacSha256>(...)`, when Rust can't work it out alone.
3. **Type aliases**, `pub type HmacSha512 = Hmac<Sha512>;`: A short name for a longer type. They're the same type, not a new one.
4. **`mac.verify_slice(&tag)`**: Compares a MAC in constant time, and refuses a tag of the wrong length.
5. **`serde_json::Value`** and **`serde_json::from_value`**: Any JSON at all, kept to be read later into the type you choose once you know what it is. `#[serde(default)]` lets the field be missing.

(The `reqwest` client builders are [[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|Payments and Webhooks 1]]' list; the sender's backoff arithmetic is [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Payments and Webhooks 3]]'.)

## Your project so far
<!-- bite: 79af378e-481a-4103-88ff-7f6ada4a85d1 -->

```text
mama-put/
├── src/
│   ├── lib.rs                    ← /webhooks/paystack, outside the versions
│   ├── signing.rs                ← NEW: sign_hex, verify_hex, generic over the HMAC
│   ├── auth/policy.rs            ← OrderMarkPaid (staff)
│   ├── orders/
│   │   ├── service.rs            ← set_status: not past pending unpaid; mark_paid
│   │   └── handlers.rs           ← POST /orders/{id}/paid-in-cash; order-not-paid, order-already-paid
│   └── payments/
│       ├── store.rs              ← received events: seen_event, record_event
│       └── webhook.rs            ← NEW: POST /webhooks/paystack: Bytes, signature, read, skip, settle, record
```

Only the new or changed files are shown. `settle` and the verify call it shares are [[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|Payments and Webhooks 1]]'s; sending our own webhooks is [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Payments and Webhooks 3]]' tree.

## Common mistakes
<!-- bite: 6f25cdfd-8980-40c0-a9d0-1521961468eb -->

1. **Taking the webhook body as `Json<T>`.** The bytes are gone before you can check them. Take `Bytes`, check, then parse.
2. **Comparing signatures with `==`.** Use `verify_slice`, which takes the same time whatever the answer.
3. **Recording a webhook as handled before handling it.** A crash in between loses it for ever. Work first, record second, and make the work safe to repeat.
4. **Answering 404 or 400 to events you don't handle.** The sender retries for days. Answer 200.

(Redirects, amounts and client timeouts are [[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|Payments and Webhooks 1]]'; partner payloads and redirects are [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Payments and Webhooks 3]]'.)

## Check your understanding
<!-- bite: a94bd0e0-86d4-43d0-9900-7d49408e87e3 -->

Try each one before you open the answer.

1. <!-- q: open id="f3967415" -->
   Paystack sends the same `charge.success` three times at once. Follow it through: what stops the order being counted three times?

   <details><summary>Answer</summary>

   All three pass the signature check, and all three may find the event not yet recorded, so all three call `settle`. But `mark_succeeded`'s `UPDATE ... WHERE status = 'started'` changes the row for only one of them; the others find it already `succeeded` and get `AlreadySettled`. The order's `paid_at` is set once.

   </details>

2. <!-- q: open id="72d88f2c" -->
   Why does the webhook handler run `settle` *before* recording the event as received?

   <details><summary>Answer</summary>

   So a crash in between can't lose the payment. If we recorded first and crashed, Paystack's retry would be skipped as "already seen". Working first means the worst case is running `settle` twice, which is safe.

   </details>

3. <!-- q: open id="a49c0559" -->
   Why does the webhook handler take `Bytes` and not `Json<Event>`, and why must `body` be its last argument?

   <details><summary>Answer</summary>

   The signature covers the exact bytes, and `Json` throws them away once it has made the struct; JSON written again can differ byte by byte. `Bytes` hands them over untouched. A body can be read only once, so Axum lets only the last argument take it; `HeaderMap` and `State` read only the head, so they go first.

   </details>

4. <!-- q: mcq id="42c09849" -->
   The net/http version gave webhooks their own middleware chain. Why doesn't the Axum version need one?

   - [ ] Axum routes can't take middleware, so the chain is built into the extractor
   - [x] Nothing that must be left out runs on every request: the rate limit is only on the password routes, logins are extractors a handler asks for, and idempotency is only on v2's POST routes — so the webhook route just doesn't ask for them, and the innermost body limit wins
   - [ ] The webhook sits under v2 behind `AuthUser`, so the usual chain applies

   <details><summary>Answer</summary>

   Because nothing we'd need to leave out runs on every request. The rate limit is only on the password routes, logins are extractors that a handler asks for, and idempotency is only on v2's order and payment routes. The webhook route just doesn't ask for them. All it changes is the body limit, and the innermost limit wins.

   </details>

5. <!-- q: open id="6942d4d5" -->
   `set_status` checks `paid` first and changes the status after. Why is that safe here, when the last plate needed one guarded statement?

   <details><summary>Answer</summary>

   Because `paid` only ever goes from no to yes. Between the check and the change, an order can't become unpaid, so the check can't go stale in a way that matters. Plates can be taken by someone else in between, so they needed the check and the change in one statement.

   </details>

## Practice
<!-- bite: 00793e39-7677-41bc-98bf-f62c13485427 -->

1. Write a `#[sqlx::test]` for `PgPaymentStore` on its own: `mark_failed` changes only a `started` payment, and `record_event` twice is fine.
2. Do a mutation check: swap the order of `settle` and `record_event` in the webhook handler. Does any test fail? If not, write one that would. (Hint: make `settle` fail once.)

**Done when** the signed webhook marks its order paid (through a tunnel, or by signing it yourself with `openssl`); sending it again gets a 200 and no second settle; one changed character after signing gets 401; `GET /v2/payments/{reference}` pays an order whose webhook never came; marking an unpaid order ready is 409 until cash is taken; and `cargo test` passes.

## Before moving on
<!-- bite: f99e5936-d4e8-4630-9472-50fe59c20484 -->

Paystack's news is believed, checked and counted once — and believed again by our own verify call when the news never comes. The kitchen cooks only paid orders. But this is only half of webhooks: everything we needed from Paystack, Okada Riders needs from us. When an order is ready, we owe them the same signed, timed, retryable message.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Payments and Webhooks 3]]. Sending our own webhooks: written down first, signed `time.body`, claimed safely by two senders, and tested against a pretend partner.

## Related
<!-- bite: c2f6006f-5a08-4b07-aab2-6dced9c71832 -->

- [[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|Previous: Payments and Webhooks 1]]
- [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Next: Payments and Webhooks 3]]
- [[devops/02-networking-and-web/03-local-https-tunnels|Local HTTPS Tunnels]] — receiving webhooks on your laptop

## About this lesson
<!-- bite: 212ddee1-2445-4d62-a25a-fe297cb66bc0 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What checking a webhook is" bite, picture, tagged quiz split from parts 1 and 3, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Advanced. Lesson 41, part 2 of 3 on payments and webhooks, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, sqlx 0.9, reqwest 0.13 and hmac 0.13, against Paystack's test mode. Covers receiving a webhook on raw `Bytes` outside the API versions, checking HMAC-SHA512 with `verify_slice` in constant time before parsing, generic `sign_hex`/`verify_hex` with type aliases, answering 200 to unhandled events, skipping duplicates with work first and record second, the innermost body limit, testing through a tunnel or with `openssl`, the verify call as a backup through the same `settle`, and paid before cooked with cash at the counter.
- **Written:** split from the old lesson *Payments and Webhooks* on 2026-12-10 into 3 parts; this is part 2. Brought to the standard on 2026-12-12.
