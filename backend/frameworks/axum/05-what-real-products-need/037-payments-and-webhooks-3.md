---
id: 7ecfad12-ea6a-4cfd-a888-3923d2a5c88d
---

# Payments and Webhooks 3: Sending Our Own Webhooks

**This lesson carries on from [[backend/frameworks/axum/05-what-real-products-need/036-payments-and-webhooks-2|Payments and Webhooks 2: Receiving Paystack's Webhook]].**

## Step 9: sending our own webhooks
<!-- bite: e3c31ce4-88b2-43e8-80ac-2a08ee68aaea -->

Now the other direction. When the kitchen marks order 42 ready, Okada Riders should hear about it at once. They've given us a URL, and we've agreed on a shared secret.

Sending a webhook is more than one POST. Everything we needed from Paystack, Okada Riders needs from us:

1. **A signature**, so they know it's really from us.
2. **A time inside the signature**, so nobody can record one of our webhooks and replay it next week.
3. **An event ID**, so they can ignore duplicates.
4. **Retries**, because their server will sometimes be down, and they're counting on at-least-once delivery.

### Writing it down first

When the order becomes ready, we don't call Okada Riders right there. We write the webhook into `webhook_deliveries` and carry on, and a separate sender picks it up.

The order service mustn't know about webhooks or Okada Riders, so it gets a trait, in `src/orders/service.rs`:

```rust
/// Whoever wants to hear when an order moves on. Orders only know this trait; `main` decides who listens.
#[async_trait]
pub trait OrderEvents: Send + Sync {
    async fn ready(&self, order: &Order) -> Result<(), StoreError>;
}
```

`OrderService` holds an `Arc<dyn OrderEvents>`, and `new` takes one: `OrderService::new(store, menu, events, clock)`. The order module says *what* it announces; `main` decides *who* hears. In `src/webhooks/okada.rs`:

```rust
use async_trait::async_trait;
use serde_json::json;

use super::Deliveries;
use crate::{
    clock::Clock,
    db::StoreError,
    orders::{Order, OrderEvents},
};

/// Okada Riders, the delivery company Mama works with. They hear when an order is ready, by webhook.
pub struct OkadaRiders {
    pub deliveries: Deliveries,
    pub url: String,
    pub clock: Clock,
}

#[async_trait]
impl OrderEvents for OkadaRiders {
    async fn ready(&self, order: &Order) -> Result<(), StoreError> {
        // Only what a rider needs. No name, no email, no phone: what we send, we can't take back.
        let data = json!({
            "orderId": order.id.to_string(),
            "dishId": order.dish_id.to_string(),
            "quantity": order.quantity,
            "readyAt": self.clock.now().to_string(),
        });
        self.deliveries.enqueue(&self.url, "order.ready", &data).await
    }
}
```

Notice what's **not** in the data: Ada's name, email or phone. The rider needs to know an order is ready at Mama's; they don't need her details until a delivery is booked, and then through Okada Riders' own system. Send another company only what it needs. Everything you send, you can't take back.

The queue, `src/webhooks/deliveries.rs`:

```rust
use std::time::Duration;

use serde::Serialize;
use serde_json::Value;
use sqlx::PgPool;

use crate::db::StoreError;

/// One webhook to send.
#[derive(Clone, Debug)]
pub struct Delivery {
    /// The same on every try, so the partner can skip duplicates.
    pub id: String,
    pub url: String,
    pub event_type: String,
    pub payload: Value,
    /// Tries so far, counting the one about to happen.
    pub attempts: i32,
}

/// The queue of webhooks to send, in PostgreSQL, so a restart loses none.
#[derive(Clone)]
pub struct Deliveries {
    pool: PgPool,
}

impl Deliveries {
    pub fn new(pool: PgPool) -> Self {
        Deliveries { pool }
    }

    pub async fn enqueue(&self, url: &str, event_type: &str, data: &impl Serialize) -> Result<(), StoreError> {
        let payload = serde_json::to_value(data).expect("event data is always JSON");
        sqlx::query!("INSERT INTO webhook_deliveries (url, event_type, payload) VALUES ($1, $2, $3)", url, event_type, payload)
            .execute(&self.pool)
            .await?;
        Ok(())
    }

    /// Takes up to `limit` webhooks that are due, for this sender alone, for one minute.
    pub async fn claim_due(&self, limit: i64) -> Result<Vec<Delivery>, StoreError> {
        let due = sqlx::query_as!(
            Delivery,
            r#"UPDATE webhook_deliveries
                  SET attempts = attempts + 1,
                      next_attempt_at = now() + interval '1 minute'
                WHERE id IN (
                      SELECT id FROM webhook_deliveries
                       WHERE delivered_at IS NULL AND next_attempt_at <= now()
                       ORDER BY next_attempt_at
                       LIMIT $1
                       FOR UPDATE SKIP LOCKED)
            RETURNING id::text AS "id!", url, event_type, payload, attempts"#,
            limit
        )
        .fetch_all(&self.pool)
        .await?;
        Ok(due)
    }

    pub async fn mark_delivered(&self, id: &str) -> Result<(), StoreError> {
        sqlx::query!("UPDATE webhook_deliveries SET delivered_at = now(), last_error = NULL WHERE id = $1::text::uuid", id)
            .execute(&self.pool)
            .await?;
        Ok(())
    }

    /// Tries again after `retry_in`, or never (`None`): it stays in the table for a person to see.
    pub async fn mark_failed(&self, id: &str, error: &str, retry_in: Option<Duration>) -> Result<(), StoreError> {
        sqlx::query!(
            "UPDATE webhook_deliveries
                SET last_error = $2,
                    next_attempt_at = CASE WHEN $3::float8 IS NULL THEN 'infinity' ELSE now() + $3 * interval '1 second' END
              WHERE id = $1::text::uuid",
            id,
            error,
            retry_in.map(|d| d.as_secs_f64())
        )
        .execute(&self.pool)
        .await?;
        Ok(())
    }
}
```

Why write it down instead of sending at once? Three reasons. The cook's tap on "ready" doesn't wait for Okada Riders' server. If their server is down, the webhook isn't lost; it's sitting in a table. And a restart of our app loses nothing, because the queue is in Postgres, not in memory.

The ids are `uuid`s, and the sqlx macros would want the `uuid` crate to read them. We never do anything with an id except pass it back, so `id::text AS "id!"` reads it as text, and `$1::text::uuid` turns it back. `payload` is `jsonb`, which sqlx reads as a `serde_json::Value`. (Postgres keeps `jsonb` keys in its own order, so `dishId` comes back before `orderId`. JSON doesn't care.)

(One honest gap: the status change and the `enqueue` are two separate queries. If the app crashed exactly between them, the order would be ready and the webhook never written. Putting both in one transaction fixes it, and doing that properly, for events between services, is the **outbox** in lesson 29.)

### The sender

`src/webhooks/sender.rs`:

```rust
use std::{sync::Arc, time::Duration};

use axum::http::header;
use reqwest::{Client, redirect};
use serde_json::json;

use super::deliveries::{Deliveries, Delivery};
use crate::{
    clock::Clock,
    db::StoreError,
    signing::{HmacSha256, sign_hex, verify_hex},
};

/// After this many tries, about a day and a half, we stop and leave it for a person.
const MAX_ATTEMPTS: i32 = 15;

/// Sends the webhooks that are due, a few at a time.
pub struct Sender {
    deliveries: Deliveries,
    secret: Arc<str>,
    client: Client,
    clock: Clock,
}

impl Sender {
    pub fn new(deliveries: Deliveries, secret: &str, clock: Clock) -> Result<Self, reqwest::Error> {
        let client = Client::builder()
            .timeout(Duration::from_secs(5)) // a slow partner mustn't hold up the queue
            .redirect(redirect::Policy::none()) // never follow them somewhere we didn't agree to send
            .build()?;
        Ok(Sender { deliveries, secret: secret.into(), client, clock })
    }

    async fn send(&self, delivery: &Delivery) -> Result<(), String> {
        let body = json!({"id": delivery.id, "type": delivery.event_type, "data": delivery.payload}).to_string();
        let sent_at = self.clock.now().as_second();
        // The time is inside what's signed, so a recorded webhook is useless later.
        let signature = sign_hex::<HmacSha256>(self.secret.as_bytes(), format!("{sent_at}.{body}").as_bytes());

        let response = self
            .client
            .post(&delivery.url)
            .header(header::CONTENT_TYPE, "application/json")
            .header("mamaput-event-id", &delivery.id)
            .header("mamaput-signature", format!("t={sent_at},v1={signature}"))
            .body(body)
            .send()
            .await
            .map_err(|e| e.to_string())?;
        if response.status().is_success() { Ok(()) } else { Err(format!("answered {}", response.status())) }
    }

    /// Sends every webhook that's due now, and says how many it tried. Tests call it directly.
    pub async fn run_once(&self) -> Result<usize, StoreError> {
        let due = self.deliveries.claim_due(10).await?;
        for delivery in &due {
            match self.send(delivery).await {
                Ok(()) => self.deliveries.mark_delivered(&delivery.id).await?,
                Err(error) => {
                    let retry_in = (delivery.attempts < MAX_ATTEMPTS).then(|| backoff(delivery.attempts));
                    self.deliveries.mark_failed(&delivery.id, &error, retry_in).await?;
                    tracing::warn!(id = delivery.id, attempts = delivery.attempts, giving_up = retry_in.is_none(), error, "webhook not delivered");
                }
            }
        }
        Ok(due.len())
    }

    /// Sends what's due every `every`, for as long as the program runs.
    pub async fn run(self, every: Duration) {
        let mut ticks = tokio::time::interval(every);
        loop {
            ticks.tick().await;
            if let Err(e) = self.run_once().await {
                tracing::error!(cause = %e, "webhook sender");
            }
        }
    }
}

/// 30 s, 1 min, 2, 4, ... up to 6 hours between tries, plus up to a fifth more, at random.
fn backoff(attempts: i32) -> Duration {
    let doublings = u32::try_from(attempts - 1).unwrap_or(0);
    let base = Duration::from_secs(30).saturating_mul(2u32.saturating_pow(doublings)).min(Duration::from_secs(6 * 60 * 60));
    let random = f64::from(getrandom::u32().unwrap_or(0)) / f64::from(u32::MAX); // 0.0 to 1.0
    base + base.mul_f64(random / 5.0)
}
```

A lot of small decisions, each one learned the hard way by someone:

1. **What's signed is `time.body`**, not just the body. The receiver checks the time is recent, so a webhook recorded today is useless next week, even though its signature is real.
2. **`mamaput-event-id`** is the delivery's id, the same on every retry. That's what lets Okada Riders skip duplicates.
3. **Only 2xx counts.** A redirect, a 404, a 500: all failures. reqwest follows redirects by itself, up to ten. `redirect::Policy::none()` stops that, so a 302 comes back to us as a 302, and counts as a failure.
4. **A 5-second timeout**, on a client of its own. A slow partner mustn't hold up the queue.
5. **Backoff that grows**: 30 seconds, then 1 minute, 2, 4, and so on, up to 6 hours between tries. If their server is down for an hour, knocking every 5 seconds helps nobody, and may be part of why it's down. In Rust, numbers that grow too big **panic** in a debug build, so `saturating_pow` and `saturating_mul` stop at the biggest value instead, and `.min` caps it at 6 hours.
6. **Jitter.** If 500 webhooks failed at the same moment, without jitter they'd all retry at the same moment too, and knock the partner over again. A random fifth extra spreads them out. `getrandom` is stronger randomness than jitter needs, but it's already in the project and it's cheap.
7. **Give up eventually**, and log it, so a person can look. Fifteen tries, with the gaps capped at 6 hours, take about a day and a half. A delivery we give up on gets `next_attempt_at = 'infinity'`, Postgres's "later than any date", so it's never picked again but stays in the table.
8. **`run` takes `self`, not `&self`.** It runs for as long as the program does, in a task of its own, and a task must own everything it uses.

### Claiming work safely

`claim_due` is where two copies of our app could trip over each other. Run two servers (we will, in lesson 38), and both senders wake up every 5 seconds. Without care, both pick the same webhook and send it twice. Two things in its SQL make that safe:

1. **`FOR UPDATE SKIP LOCKED`** locks the rows this sender picks, and tells any other sender looking at the same moment to *skip* locked rows instead of waiting for them. So two senders take different webhooks.
2. **Pushing `next_attempt_at` a minute forward** is a lease: "this is mine for a minute". If our server dies halfway through a send, the row isn't stuck for ever. A minute later it's due again, and someone else picks it up.

And yes: this is a small, hand-made job queue. In lesson 18 we hand jobs like this to a real queue, and having built one yourself, you'll know exactly what it does for you.

`main` starts it, beside the server:

```rust
    // Okada Riders' webhooks go out from here, beside the server, every 5 seconds.
    let sender = Sender::new(deliveries, &env("OKADA_WEBHOOK_SECRET")?, Clock::system())?;
    tokio::spawn(sender.run(Duration::from_secs(5)));
```

`tokio::spawn` starts `run` as its own task and carries on at once, so it ticks away while the server answers requests. When `main` returns, the runtime stops, and the task stops with it at its next `.await`. (Lesson 38 makes stopping tidier, so a delivery half sent is finished first.)

### What Okada Riders does with it

They'll ask "how do we check your signature?", so write it down for them. This is the check on *their* side. It lives in `sender.rs`, so our tests can check our webhooks exactly the way a partner would:

```rust
/// What Okada Riders runs to check a webhook is from us: the right signature, sent in the last 5 minutes.
/// It lives here so our tests can check our own webhooks the way a partner would.
pub fn is_from_mama_put(body: &[u8], header: &str, secret: &str, now: jiff::Timestamp) -> bool {
    let (mut sent_at, mut signature) = (None, None);
    for part in header.split(',') {
        match part.split_once('=') {
            Some(("t", value)) => sent_at = value.parse::<i64>().ok(),
            Some(("v1", value)) => signature = Some(value),
            _ => {}
        }
    }
    let (Some(sent_at), Some(signature)) = (sent_at, signature) else {
        return false;
    };
    if (now.as_second() - sent_at).abs() > 5 * 60 {
        return false; // older than 5 minutes: a replay
    }
    let mut message = format!("{sent_at}.").into_bytes();
    message.extend_from_slice(body);
    verify_hex::<HmacSha256>(secret.as_bytes(), &message, signature.as_bytes())
}
```

Then they check `mamaput-event-id` against the ids they've already seen, answer 200 quickly, and do their work. It's everything we did for Paystack, from the other side. Good webhook design is being the sender you'd want to receive from.

One more thing worth knowing. Here the URL comes from our own settings. Some products let *customers* type in their own webhook URL. Then you must check it doesn't point inside your own network, or someone sets their URL to `http://169.254.169.254/` or `http://localhost:5432` and makes your server attack itself. That's called **SSRF** (server-side request forgery), and lesson 14's rule applies: treat the URL as hostile input. Check the address *after* the name is looked up, because a friendly-looking name can point anywhere.

## Step 10: a pretend partner, for trying it
<!-- bite: f36db0aa-87b0-4ef9-ac3b-06e7e11be061 -->

To watch our webhooks arrive, run a tiny partner on your laptop. Rust has a place for small extra programs that use your library: the `examples/` folder. `examples/fake_okada.rs`:

```rust
//! A pretend Okada Riders, for watching our webhooks arrive. A toy for your own laptop: never ship it.
//!
//! cargo run --example fake_okada

use axum::{Router, body::Bytes, http::HeaderMap, routing::post};
use mama_put::webhooks::is_from_mama_put;

#[tokio::main]
async fn main() {
    dotenvy::dotenv().ok();
    let secret = std::env::var("OKADA_WEBHOOK_SECRET").expect("set OKADA_WEBHOOK_SECRET");
    let hook = move |headers: HeaderMap, body: Bytes| async move {
        let header = |name: &str| headers.get(name).and_then(|v| v.to_str().ok()).unwrap_or("").to_owned();
        let signed = is_from_mama_put(&body, &header("mamaput-signature"), &secret, jiff::Timestamp::now());
        println!("{} signed={signed}\n{}\n", header("mamaput-event-id"), String::from_utf8_lossy(&body));
    };
    let listener = tokio::net::TcpListener::bind("127.0.0.1:9090").await.unwrap();
    axum::serve(listener, Router::new().route("/hooks/mama-put", post(hook))).await.unwrap();
}
```

```bash
cargo run --example fake_okada
```

Run it from the project folder, where `.env` is. (It's a toy on your own machine, so the lesson 1 rule about timeouts doesn't apply. Never ship it.) Pay for an order, mark it ready as staff, and within 5 seconds the pretend partner prints:

```text
219fd91f-963f-41c4-9f93-685982a55104 signed=true
{"id":"219fd91f-963f-41c4-9f93-685982a55104","type":"order.ready","data":{"dishId":"5","orderId":"11","readyAt":"2026-11-22T19:51:43.693884125Z","quantity":1}}
```

Now stop it, mark another order ready, and look at the delivery:

```text
 attempts | delivered | retry_in_s |                              last_error
----------+-----------+------------+----------------------------------------------------------------------
        1 | f         |         29 | error sending request for url (http://localhost:9090/hooks/mama-put)
```

Start it again. Within a couple of minutes the retry arrives, with the same event id as the try that failed, and `signed=true`.

## Step 11: testing it
<!-- bite: 441d7d40-9339-491d-bac6-641ef4992bd5 -->

Lesson 16's harness covers all of this without Paystack or Okada Riders running.

**First, a test that broke.** `src/docs.rs` had its own test, from lesson 11, that built `AppState` by hand. The two new fields broke it, which is exactly what lesson 16's first practice warned about. It now lives in `tests/docs.rs` and uses `TestApp`, so the next new field changes one place. Another old test broke too: the order service test that empties its tables with `TRUNCATE orders, dishes`. Postgres refuses to empty `orders` while `payments` points at it; `TRUNCATE ... CASCADE` empties the tables that point at it as well.

**Paystack, for the client's own tests, is a real server on a local port.** The real `Paystack` type talks to it, so the code that builds requests and checks answers is tested too. At the end of `src/payments/paystack.rs`:

```rust
#[cfg(test)]
mod tests {
    use std::time::Duration;

    use axum::{Router, http::HeaderMap, routing::get};
    use tokio::net::TcpListener;

    use super::*;

    /// A pretend Paystack on a random local port, answering every request with `app`.
    async fn pretend_paystack(app: Router) -> Url {
        let listener = TcpListener::bind("127.0.0.1:0").await.unwrap();
        let address = listener.local_addr().unwrap();
        tokio::spawn(async move { axum::serve(listener, app).await.unwrap() });
        format!("http://{address}").parse().unwrap()
    }

    fn client(timeout: Duration) -> Client {
        Client::builder().timeout(timeout).build().unwrap()
    }

    #[tokio::test]
    async fn verify_reads_a_success() {
        let app = Router::new().route(
            "/transaction/verify/{reference}",
            get(|headers: HeaderMap| async move {
                if headers["authorization"] != "Bearer sk_test_x" {
                    return (axum::http::StatusCode::UNAUTHORIZED, String::new());
                }
                (axum::http::StatusCode::OK, r#"{"status":true,"data":{"status":"success","amount":300000,"currency":"NGN"}}"#.into())
            }),
        );
        let paystack = Paystack::new(pretend_paystack(app).await, "sk_test_x", client(Duration::from_secs(5)));

        let seen = paystack.verify("mp-1-ABC").await.unwrap();
        assert_eq!(seen, Seen { succeeded: true, amount: Kobo(300000), currency: "NGN".into() });
    }

    #[tokio::test]
    async fn verify_turns_every_letdown_into_a_provider_error() {
        let cases: [(&str, Router, Duration); 3] = [
            ("a 500", Router::new().fallback(|| async { axum::http::StatusCode::INTERNAL_SERVER_ERROR }), Duration::from_secs(5)),
            ("not JSON", Router::new().fallback(|| async { "<html>oops</html>" }), Duration::from_secs(5)),
            (
                "never answers",
                Router::new().fallback(|| async {
                    tokio::time::sleep(Duration::from_secs(10)).await;
                    "too late"
                }),
                Duration::from_millis(50),
            ),
        ];
        for (name, app, timeout) in cases {
            let paystack = Paystack::new(pretend_paystack(app).await, "sk_test_x", client(timeout));
            let got = paystack.verify("mp-1-ABC").await;
            let ok = match name {
                "a 500" => matches!(got, Err(ProviderError::Refused(500))),
                "not JSON" => matches!(got, Err(ProviderError::BadResponse(_))),
                _ => matches!(got, Err(ProviderError::Unreachable(_))),
            };
            assert!(ok, "{name}: got {got:?}");
        }
    }
}
```

`127.0.0.1:0` asks for any free port, so tests never fight over one. The pretend server runs in a spawned task and stops when the test ends. The "never answers" case gives the client a 50 ms timeout and makes the server sleep for 10 seconds, so the test proves a hanging Paystack becomes `Unreachable`, quickly.

**For the whole-app tests, the provider is a fake** that answers `verify` from a map. In `tests/common/mod.rs`:

```rust
/// A pretend Paystack: checkout links that go nowhere, and whatever answers a test sets for `verify`.
#[derive(Default)]
pub struct FakePaystack {
    pub answers: Mutex<HashMap<String, Seen>>,
}

#[async_trait::async_trait]
impl Provider for FakePaystack {
    async fn start_checkout(&self, _email: &str, _amount: Kobo, reference: &str, _callback: &str) -> Result<String, ProviderError> {
        Ok(format!("https://checkout.paystack.test/{reference}"))
    }

    async fn verify(&self, reference: &str) -> Result<Seen, ProviderError> {
        let answers = self.answers.lock().unwrap();
        answers.get(reference).cloned().ok_or(ProviderError::Refused(404))
    }
}
```

`TestApp` builds the real `PaymentService` with it, gives the app `WebhookSecret::new(PAYSTACK_SECRET)`, points Okada Riders at a URL nobody answers, and gains three helpers: `order` places one, `paystack_webhook` signs a body exactly as Paystack would, and `is_paid` asks the database. The signing one:

```rust
    /// Sends a webhook signed exactly as Paystack would sign it.
    pub fn paystack_webhook(&self, body: &str) -> Call<'_> {
        let signature = sign_hex::<HmacSha512>(PAYSTACK_SECRET.as_bytes(), body.as_bytes());
        self.post("/webhooks/paystack").header("x-paystack-signature", &signature).raw(body)
    }
```

`raw` sends a body exactly as given, as a string, so the bytes we signed are the bytes that arrive. `tests/payments.rs` has seven tests. The one that matters most:

```rust
#[sqlx::test]
async fn a_webhook_pays_once_however_often_it_arrives(pool: PgPool) {
    let app = TestApp::new(pool);
    let (_, order, reference) = ada_starts_paying(&app).await;
    let body = charge(&reference, 150000);

    // Paystack sends the same news three times at once.
    let replies = join_all((0..3).map(|_| app.paystack_webhook(&body).send())).await;
    assert!(replies.iter().all(|r| r.status == StatusCode::OK), "{replies:?}");

    assert!(app.is_paid(order).await);
    let settled = sqlx::query_scalar!(r#"SELECT count(*) AS "n!" FROM payments WHERE status = 'succeeded'"#).fetch_one(&app.pool).await.unwrap();
    assert_eq!(settled, 1);
}
```

And the others:

1. `a_checkout_is_for_our_amount_and_only_the_owner_starts_one`: the payment row asks for ₦1,500 in kobo, and Bayo gets 404 for Ada's order.
2. `the_webhook_and_the_verify_call_at_once_settle_once`: `settle` three times at once gives one `Paid` and two `AlreadySettled`.
3. `a_forged_webhook_changes_nothing`: no signature, an empty one, and a signed body changed on the way all get 401, and the order stays unpaid.
4. `the_wrong_amount_is_never_believed`: one kobo short gets 200 but no payment, and `transfer.success` gets 200 and changes nothing.
5. `without_a_webhook_we_ask_paystack_ourselves`: the fake says "success", `GET /v2/payments/{reference}` pays the order, and Bayo gets 404.
6. `only_paid_orders_get_cooked`: `ready` is 409 until the cook takes cash, and then one `order.ready` delivery is waiting, with nothing about Ada in it.

The permissions table from lesson 16 gets two rows: paying for Ada's order (nobody 401, Ada 201, the cook and the admin 404) and taking cash (nobody 401, Ada 403, the cook 200, and the admin 409, because by then it's paid).

**The sender is tested against a pretend Okada Riders**, in `tests/webhooks.rs`, which fails twice and then says 200, checking each signature with `is_from_mama_put`:

```rust
#[sqlx::test]
async fn a_webhook_is_retried_until_it_lands_with_the_same_id(pool: PgPool) {
    let (url, received) = okada_riders(2).await;
    let deliveries = Deliveries::new(pool.clone());
    deliveries.enqueue(&url, "order.ready", &json!({"orderId": "42"})).await.unwrap();
    let sender = Sender::new(deliveries, SECRET, Clock::system()).unwrap();

    for _ in 0..3 {
        assert_eq!(sender.run_once().await.unwrap(), 1, "one delivery was due");
        // Don't wait out the backoff: make it due again now.
        sqlx::query!("UPDATE webhook_deliveries SET next_attempt_at = now()").execute(&pool).await.unwrap();
    }
    assert_eq!(sender.run_once().await.unwrap(), 0, "delivered, so nothing is due");

    let row = sqlx::query!(r#"SELECT attempts, delivered_at IS NOT NULL AS "delivered!" FROM webhook_deliveries"#).fetch_one(&pool).await.unwrap();
    assert_eq!((row.attempts, row.delivered), (3, true));
    let received = received.lock().unwrap();
    assert_eq!(received.len(), 3, "two failures, then a success");
    assert!(received.iter().all(|(id, signed)| *id == received[0].0 && *signed), "same id, signed, every time: {received:?}");
}
```

`run_once` is public for exactly this: the test calls it three times instead of waiting for the timer, and moves `next_attempt_at` back between tries instead of waiting out the backoff. A second test checks `is_from_mama_put` refuses a correct signature that's 6 minutes old.

**A mutation check, as in lesson 16.** Take `AND status = 'started'` out of `mark_succeeded` and run the tests. The race test fails:

```text
assertion `left == right` failed: [Paid, OrderWasAlreadyPaid, OrderWasAlreadyPaid]
  left: (1, 0)
 right: (1, 2)
```

The order is still paid once, because of the `paid_at IS NULL` guard on the order. But without the guard on the payment, the two late callers each think a *second* payment arrived, and each logs "order paid twice, refund needed". Someone would refund Ada money she never paid twice. Put the guard back.

```bash
cargo test
```

54 tests, all passing.

## The Rust in this lesson
<!-- bite: b113fddb-e8b8-49c0-8d3d-8a07332f5aa4 -->

1. **`reqwest::Client::builder().timeout(...).build()?`**: Builds an HTTP client. It keeps a pool of connections, and cloning it is cheap, so make one and share it. A client has no timeout unless you set one.
2. **`client.post(url).bearer_auth(key).json(&body).send().await`**: A request built step by step, then sent. `json` turns any `Serialize` value into the body; `bearer_auth` adds `Authorization: Bearer ...`.
3. **`while let Some(chunk) = response.chunk().await?`**: Reads a response a piece at a time, so the code can stop once it has read too much. `while let` loops for as long as the pattern matches.
4. **`url.path_segments_mut()...extend(segments)`**: Adds pieces to a URL's path, escaping each one.
5. **`Bytes`, as an extractor**: The whole body, untouched. A body can be read once, so only a handler's last argument may take it.
6. **Generic functions with trait bounds**, `fn sign_hex<M: Mac + KeyInit>(...)`: One function for any type with those abilities. The caller picks the type with a **turbofish**, `sign_hex::<HmacSha256>(...)`, when Rust can't work it out alone.
7. **Type aliases**, `pub type HmacSha512 = Hmac<Sha512>;`: A short name for a longer type. They're the same type, not a new one.
8. **`mac.verify_slice(&tag)`**: Compares a MAC in constant time, and refuses a tag of the wrong length.
9. **`serde_json::Value`** and **`serde_json::from_value`**: Any JSON at all, kept to be read later into the type you choose once you know what it is. `#[serde(default)]` lets the field be missing.
10. **`#[async_trait]` traits as events**, `Arc<dyn OrderEvents>`: The order module announces; whoever `main` plugs in listens. The same tool as lesson 5's stores.
11. **`bool::then`**, `(attempts < MAX).then(|| backoff(attempts))`: `Some(...)` when true, `None` when false. The closure only runs when it's needed.
12. **`saturating_pow`, `saturating_mul`, `Duration::min`, `mul_f64`**: Arithmetic that stops at the biggest value instead of overflowing, and a `Duration` multiplied by a fraction.
13. **`u32::try_from(n).unwrap_or(0)`**: A careful conversion between number types: negative numbers don't fit in a `u32`, so they become 0.
14. **`tokio::spawn(future)`** and **`tokio::time::interval`**: Runs a future as its own task, beside the server. An interval ticks every period, and its first tick comes at once.
15. **`split_once('=')`** and **patterns with literals**, `Some(("t", value))`: Splits a string in two at the first `=`; the pattern matches only when the first half is exactly `"t"`.
16. **`let (Some(a), Some(b)) = (x, y) else { ... }`**: Two things that must both be there, checked in one line.
17. **`examples/`** and **`cargo run --example name`**: Small extra programs that use your library. They're built only when you ask.
18. **`TcpListener::bind("127.0.0.1:0")`**: Any free port, for a test server that never clashes with another test.

## Your project so far
<!-- bite: ead6af18-7173-4860-81ac-c3d7ded592b9 -->

```text
mama-put/
├── .env                          ← PAYSTACK_SECRET_KEY, PUBLIC_URL, OKADA_WEBHOOK_URL, OKADA_WEBHOOK_SECRET
├── Cargo.toml                    ← reqwest (json), hmac
├── migrations/
│   ├── 0008_payments.sql         ← NEW: payments (one row per attempt); orders.paid_at
│   └── 0009_webhooks.sql         ← NEW: webhook_events_received; webhook_deliveries (partial index)
├── examples/
│   └── fake_okada.rs             ← NEW: a pretend partner that prints and checks what it receives (never shipped)
├── src/
│   ├── main.rs                   ← Paystack client with an 8 s timeout, payments, Okada Riders, the sender task
│   ├── lib.rs                    ← payments in v2 behind idempotency; /webhooks/paystack outside the versions
│   ├── signing.rs                ← NEW: sign_hex, verify_hex, generic over the HMAC
│   ├── auth/policy.rs            ← OrderPay (owner only), OrderMarkPaid (staff)
│   ├── orders/
│   │   ├── model.rs              ← Order.paid
│   │   ├── store.rs              ← paid in every query; mark_paid
│   │   ├── service.rs            ← OrderEvents; set_status: not past pending unpaid; mark_paid
│   │   ├── handlers.rs           ← POST /orders/{id}/paid-in-cash; order-not-paid, order-already-paid
│   │   └── versions.rs           ← OrderV2.paid
│   ├── payments/                 ← NEW
│   │   ├── mod.rs                ← the front counter
│   │   ├── model.rs              ← Payment, Checkout, Seen, Outcome
│   │   ├── provider.rs           ← Provider trait, ProviderError (502)
│   │   ├── paystack.rs           ← start_checkout, verify: escaped URLs, capped and checked answers
│   │   ├── service.rs            ← start_checkout, settle (the one place), check (the verify backup)
│   │   ├── store.rs              ← mark_succeeded (guarded UPDATE in a transaction), received events
│   │   ├── handlers.rs           ← POST /v2/orders/{id}/payments, GET /v2/payments/{reference}
│   │   └── webhook.rs            ← POST /webhooks/paystack: Bytes, signature, read, skip, settle, record
│   └── webhooks/                 ← NEW
│       ├── mod.rs                ← the front counter
│       ├── deliveries.rs         ← enqueue, claim_due (SKIP LOCKED + lease), mark_delivered, mark_failed
│       ├── okada.rs              ← OkadaRiders: OrderEvents as an order.ready webhook, no customer details
│       └── sender.rs             ← signed time.body, event id, timeout, no redirects, backoff + jitter; is_from_mama_put
└── tests/
    ├── common/mod.rs             ← FakePaystack, paystack_webhook, raw bodies, order, is_paid
    ├── docs.rs                   ← NEW: lesson 11's docs test, moved here onto TestApp
    ├── payments.rs               ← NEW: 7 tests
    ├── permissions.rs            ← two more rows: paying, and taking cash
    └── webhooks.rs               ← NEW: retried until delivered with one id; old signatures refused
```

## Common mistakes
<!-- bite: 5d1ae4be-adfd-4c8b-a63d-3fc836971915 -->

1. **Marking an order paid from the redirect.** Anyone can visit that URL. Only a signed webhook or your own verify call counts.
2. **Taking the amount from the request.** Read it from your database.
3. **Taking the webhook body as `Json<T>`.** The bytes are gone before you can check them. Take `Bytes`, check, then parse.
4. **Comparing signatures with `==`.** Use `verify_slice`, which takes the same time whatever the answer.
5. **A `reqwest::Client` with no timeout, or `reqwest::get` for outside calls.** One hanging service hangs your requests. Set a timeout under your own.
6. **A new `Client` for every request.** It throws away the connection pool, and every call pays for a new TLS handshake. Make one and clone it.
7. **Recording a webhook as handled before handling it.** A crash in between loses it for ever. Work first, record second, and make the work safe to repeat.
8. **Answering 404 or 400 to events you don't handle.** The sender retries for days. Answer 200.
9. **Sending partners more than they need.** No customer details in a "ready" webhook.
10. **Retrying at a fixed interval, with no jitter.** You'll knock on a struggling partner's door, all at once, again and again.
11. **Following redirects when sending webhooks.** Stop them, and count them as failures.

## Check your understanding
<!-- bite: 26f5f3a6-aa8e-49d7-8185-44cfe6814321 -->

1. Why can't Mama Put mark an order paid when Ada's browser lands on `/payment-done`?
2. Paystack sends the same `charge.success` three times at once. Follow it through: what stops the order being counted three times?
3. Why does the webhook handler run `settle` *before* recording the event as received?
4. Why does the webhook handler take `Bytes` and not `Json<Event>`, and why must `body` be its last argument?
5. The net/http version gave webhooks their own middleware chain. Why doesn't the Axum version need one?
6. `set_status` checks `paid` first and changes the status after. Why is that safe here, when the last plate needed one guarded statement?
7. Why is the time inside our outgoing signature, and what does Okada Riders do with it?
8. Two copies of our app run the sender at the same moment. Why don't they send the same webhook twice?

<details>
<summary>Answers, after your attempt</summary>

1. Because the browser is the customer's: anyone can type that URL without paying, and a customer who closes the tab early never visits it. Only Paystack, through a signed webhook or our own verify call, can say a payment happened.
2. All three pass the signature check, and all three may find the event not yet recorded, so all three call `settle`. But `mark_succeeded`'s `UPDATE ... WHERE status = 'started'` changes the row for only one of them; the others find it already `succeeded` and get `AlreadySettled`. The order's `paid_at` is set once.
3. So a crash in between can't lose the payment. If we recorded first and crashed, Paystack's retry would be skipped as "already seen". Working first means the worst case is running `settle` twice, which is safe.
4. The signature covers the exact bytes, and `Json` throws them away once it has made the struct; JSON written again can differ byte by byte. `Bytes` hands them over untouched. A body can be read only once, so Axum lets only the last argument take it; `HeaderMap` and `State` read only the head, so they go first.
5. Because nothing we'd need to leave out runs on every request. The rate limit is only on the password routes, logins are extractors that a handler asks for, and idempotency is only on v2's order and payment routes. The webhook route just doesn't ask for them. All it changes is the body limit, and the innermost limit wins.
6. Because `paid` only ever goes from no to yes. Between the check and the change, an order can't become unpaid, so the check can't go stale in a way that matters. Plates can be taken by someone else in between, so they needed the check and the change in one statement.
7. So a recorded webhook can't be replayed later: the signature covers the time it was sent. Okada Riders refuses any webhook whose time is more than 5 minutes from their clock, even when the signature is right.
8. `FOR UPDATE SKIP LOCKED`: each sender locks the rows it claims, and the other skips locked rows instead of waiting for them. And the claim pushes `next_attempt_at` a minute forward, so even after the lock is released, nobody else picks it up until that lease runs out.

</details>

## Practice
<!-- bite: 2fa04d0e-fa26-42ec-a2e7-7e32345f0e3f -->

1. Add the payment routes to lesson 11's docs: `#[utoipa::path]` on empty functions for `POST /v2/orders/{id}/payments` (with a 502 problem response) and `GET /v2/payments/{reference}`, and `CheckoutV2` and `PaymentV2` in the schemas. The docs test's count goes from 16 to 18, and the test proves both are real routes.
2. Write a `#[sqlx::test]` for `PgPaymentStore` on its own: `mark_failed` changes only a `started` payment, and `record_event` twice is fine.
3. Add a test that a webhook to a partner answering `302` counts as a failure, not a delivery.
4. Add `Paystack::start_checkout` tests like the `verify` ones, including an answer whose `authorization_url` is `http://`.
5. Do a mutation check of your own: swap the order of `settle` and `record_event` in the webhook handler. Does any test fail? If not, write one that would. (Hint: make `settle` fail once.)

**Done when** a test-mode payment marks its order paid through the webhook (with a tunnel) or through `GET /v2/payments/{reference}` (without one); a forged webhook gets 401; the kitchen can't mark an unpaid order ready; `cargo run --example fake_okada` prints a signed `order.ready` event; and `cargo test` runs 54 tests and passes.

## Before moving on
<!-- bite: 98fd5d9d-40e7-4023-8408-ee10299bafb0 -->

Mama Put API now takes real money. Payments start from our own numbers, become "paid" only on Paystack's signed word or our own check, and count exactly once however many times the news arrives. And Okada Riders hears about every ready order, signed, timed and retried until they've got it.

But look at what the sender really is: a loop in our API process, reading a table every 5 seconds. It's fine for one kind of job. Mama now wants more: a receipt email after payment, a reminder if an order sits unpaid for 15 minutes, a sales summary every night, and those checks on payments left `started`. Each could be its own little loop, but then we'd be writing a job system by hand, badly. That's background jobs, the next lesson.

## Related
<!-- bite: 07d3c63a-fffd-4bd3-a78e-31613ea87975 -->

- [[backend/frameworks/axum/05-what-real-products-need/038-background-jobs-1|Next: Background Jobs and Queues]]
- [[devops/02-networking-and-web/03-local-https-tunnels|Local HTTPS Tunnels]] — receiving webhooks on your laptop
- [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|The same lesson in net/http]] — where webhooks need their own middleware chain
- [[backend/frameworks/axum/04-who-can-do-what/031-idempotency-1|Idempotency]] — why "safe to repeat" is the real protection

## About this lesson
<!-- bite: c7d3e011-f549-448c-b5c8-a49882f0e05f -->

**Level:** Advanced. Lesson 17 of the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, sqlx 0.9, reqwest 0.13 and hmac 0.13, against Paystack's test mode. Covers why payments span requests, a provider trait and a Paystack client with a timeout under the app's own, cancellation by dropping, capped and checked answers and escaped URLs, 502 for an outside service, one idempotent `settle` guarded in SQL, an owner-only payment permission, verifying HMAC-SHA512 webhook signatures on raw `Bytes` with `verify_slice`, why the webhook needs no separate middleware stack and the innermost body limit, the verify call as a backup, paid before cooked and cash at the counter, an `OrderEvents` trait, and signed outgoing webhooks from a Postgres queue with times, event IDs, `SKIP LOCKED` leases, saturating backoff, jitter and no redirects, a pretend partner in `examples/`, and tests with a pretend Paystack on a local port, a fake provider and a mutation check.

Split from the old lesson *Payments and Webhooks* on 2026-12-10 into 3 parts, without re-checking the content; this is part 3. Earlier parts: [[backend/frameworks/axum/05-what-real-products-need/035-payments-and-webhooks-1|Payments and Webhooks 1: Starting a Checkout]], [[backend/frameworks/axum/05-what-real-products-need/036-payments-and-webhooks-2|Payments and Webhooks 2: Receiving Paystack's Webhook]].
