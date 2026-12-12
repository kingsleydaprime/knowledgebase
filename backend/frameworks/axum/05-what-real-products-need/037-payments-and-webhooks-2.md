---
id: 1a31a270-406d-4f08-a580-cec4dfdc90ba
---

# Payments and Webhooks 2: Receiving Paystack's Webhook

**This lesson carries on from [[backend/frameworks/axum/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1: Starting a Checkout]].**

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

A body is a stream that can be read only once, so in Axum only the **last** argument of a handler may take it (lesson 2). `HeaderMap` and `State` read only the request's head, so they go first and `body: Bytes` goes last. Express has to mount a special raw parser before its JSON parser for this; in Axum, choosing the extractor is the whole job.

### Its own place

The webhook needs the opposite of most of our protections. It has no login: the signature is its protection. It isn't part of our API versions either: `/v1` and `/v2` describe *our* shapes, and this route receives Paystack's. So it lives at `/webhooks/paystack`, outside both.

In net/http this route needed a separate middleware chain, because its rate limit ran on every request. Ours never did: lesson 14 put the limiter on the password routes only, and logins are extractors, not layers. So the webhook simply leaves out what it doesn't need. It only has to raise one limit. Paystack's events carry more than a webhook of ours ever will, and lesson 6's 16 KB body limit is too small. `DefaultBodyLimit` works by leaving a note on the request, and the layer nearest the handler writes last, so the **innermost limit wins**.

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

Why not compare the two hex strings with `==`? Because `==` stops at the first different character. A wrong signature that starts with the right three characters takes a tiny bit longer to refuse than one that's wrong from the first. With enough tries and careful timing, an attacker can use that difference to find the right signature one character at a time. `verify_slice` always compares every byte, so it takes the same time whatever the answer. It's lesson 3's `ct_eq` for the staff key, built into the HMAC.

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

This route doesn't use lesson 15's idempotency middleware either. That needs a logged-in customer and a key they chose. Paystack has neither; the charge's id is its natural key, and `settle` is safe to repeat anyway.

`seen_event` and `record_event` are two small queries in the store: `SELECT EXISTS (...)`, and an `INSERT ... ON CONFLICT DO NOTHING`.

### Answer fast

Paystack waits only a short time for our 200. If we're slow, it counts as failed and comes again. Our handler runs a few quick queries, so we're fine. But if handling a payment ever means sending an email, a receipt and a notification, don't do it here. Record the payment, answer 200, and do the slow work afterwards. That's exactly what lesson 18 is for.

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

Someone else's payment is the same `payment-not-found` as no payment at all: lesson 13's rule, so references can't be probed.

For payments still `started` after an hour, a scheduled job can run the same verify for each. That's the safety net under the safety net, and it's one of the jobs in lesson 18.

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

The `self.events.ready(...)` line is for step 9. The kitchen screen in lesson 20 will show only paid orders, but the rule lives here, in the service, where no screen can skip it.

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

with `.route("/orders/{id}/paid-in-cash", post(paid_in_cash::<V>))` in the order router, and a new permission, `OrderMarkPaid`, for staff. Because the guard is `V::Kitchen<OrderMarkPaid>` (lesson 13's generic associated type), v1's kitchen marks cash with the staff key and v2's with a staff login, from one handler. `OrderService::mark_paid` is a guarded `UPDATE ... WHERE id = $1 AND paid_at IS NULL`, so marking it twice is a 409 `order-already-paid`, not a second payment.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3: Sending Our Own Webhooks]].

## About this lesson
<!-- bite: 212ddee1-2445-4d62-a25a-fe297cb66bc0 -->

Part 2 of 3 of the old lesson *Payments and Webhooks*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3: Sending Our Own Webhooks]] until it is brought to the standard.
