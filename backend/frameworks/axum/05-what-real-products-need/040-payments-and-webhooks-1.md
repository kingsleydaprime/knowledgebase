---
id: a3f6630f-b315-4e4d-b009-3f2cbb3fcee0
---

# Payments and Webhooks 1: Starting a Checkout

Ada orders jollof, taps "Pay", and types her card details on Paystack's page. Then what? When does Mama's kitchen get to cook — when Ada *says* she paid, or when someone Mama trusts says so? And how does our server know that message really came from them, and hasn't been cooked up by Ada herself?

## Before you start
<!-- bite: 19428e14-e689-4a5d-8c3b-299f591c4629 -->

You should have:

1. Finished [[backend/frameworks/axum/04-who-can-do-what/038-testing-1|Testing 1]], so you have `TestApp` in `tests/common/` and `cargo test` passes.
2. A free Paystack account in **test mode**, with its test secret key (it starts `sk_test_`). Test mode moves no real money.

After this lesson you will be able to:

1. Explain why a payment can't be finished inside one request, and why the redirect back to your site proves nothing.
2. Call an outside API from Rust safely: one shared `reqwest::Client` with a timeout, answers checked before use, and a calm 502 for the customer.
3. Start a checkout for an amount read from our own database, and settle a payment exactly once however often the news arrives.

## What a webhook is
<!-- bite: cdda4bc2-b2e7-424c-b671-57c2c1ec5b97 -->

**A webhook is a signed message another system sends to a URL on our server, telling us something happened — here, that the money really arrived.** Your server never sees a card number, and it never believes the customer's word that they paid. It believes the payment company, and only after checking that the message really came from them. In Axum, the webhook route takes its body as plain `Bytes`, so the exact bytes the signature covers are there to check before anything reads them as JSON.

This is part 1 of 3 on payments and webhooks. Here: why paying spans requests, the tables, a Paystack client with a timeout under our own, and starting a checkout. [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-2|Payments and Webhooks 2]] receives Paystack's webhook and checks its signature; [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Payments and Webhooks 3]] sends our own signed webhooks to Okada Riders.

## What to install
<!-- bite: 2a16ac01-844a-4c1f-a278-a2ce2238f185 -->

```bash
cargo add reqwest --features json
cargo add hmac
```

1. **`reqwest`** is the usual HTTP **client** for Rust: the side that *makes* requests. It's built on hyper, the same engine under Axum, so it fits the Tokio runtime we already have. `json` lets it send a body made with `serde`. By default it speaks HTTPS with **rustls**, a TLS library written in Rust, so it needs nothing installed on your computer. The first build takes a minute longer while its cryptography compiles.
2. **`hmac`** makes and checks HMAC signatures ([[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-2|Payments and Webhooks 2]]). It works with any hash from the same family of crates, including the `sha2` we added in [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1]].

And four settings, in `.env`:

```text
PAYSTACK_SECRET_KEY=sk_test_...
PUBLIC_URL=http://localhost:8080
OKADA_WEBHOOK_URL=http://localhost:9090/hooks/mama-put
OKADA_WEBHOOK_SECRET=<another long random value, made with openssl rand -base64 32>
```

`PUBLIC_URL` is where customers' browsers reach us, and Paystack sends them back there. The Okada settings point at a pretend partner on your own laptop for now; step 10 makes one.

## Where we stopped
<!-- bite: 66e1a475-fe54-43f7-a86c-c42d705b9d4d -->

Right now, placing an order writes a row and takes the plates. Nobody pays. Ada could order twenty plates of jollof and walk away.

Mama wants it simple: you order, you pay, and only then does the kitchen cook. And when the food is ready, the riders from **Okada Riders** (the delivery company Mama works with) should hear about it straight away, without someone phoning them.

So this lesson has two directions:

1. **Webhooks coming in**: Paystack telling us "this payment succeeded".
2. **Webhooks going out**: us telling Okada Riders "order 42 is ready for pickup".

## Think of it like this
<!-- bite: 954330c1-4f20-481b-a66d-9f4eb1138517 -->

Ada buys a plate, but she pays at the bank across the road, not at Mama's table. Mama can't see the bank.

Ada comes back and says "I've paid, see?" and waves a paper. Should Mama believe the paper? Anyone can write on paper.

So Mama and the bank agree on a better way. When someone pays, the bank sends its own messenger to Mama, with a note sealed with a stamp only the bank has. Mama checks the stamp, and *then* she believes it. If the messenger comes twice with the same note, she doesn't cook twice.

The messenger is the webhook. The stamp is the signature. Ada's paper is the redirect back to our site, and we never trust it by itself.

**Where the picture stops working.** A real messenger knows when he has delivered the note. A webhook doesn't always: the request can be lost, or our server can be down. So the bank keeps sending the same note until Mama says "got it", and Mama must be ready to receive the same note many times.

## Terms used in this lesson
<!-- bite: fec30b1d-85ba-4a8a-8a55-4fdf14c48a88 -->

1. **Payment provider**: This is the company that takes the card or bank transfer and moves the money, here **Paystack**. We never touch card numbers ourselves; the customer types them on Paystack's page.
2. **Checkout**: This is Paystack's payment page. We ask Paystack to start one, and it gives us a link to send the customer to.
3. **Reference**: This is a unique name *we* give each payment attempt, like `mp-42-0782ADB6...`. It's how we and Paystack talk about the same payment.
4. **Webhook**: This is an HTTP POST another system sends to a URL on our server when something happens. Paystack sends one called `charge.success` when a payment succeeds.
5. **HTTP client**: This is code that sends requests to other servers, the opposite of everything we've built so far. Ours is `reqwest`.

(Signature, HMAC, at-least-once delivery and the verify call are [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-2|Payments and Webhooks 2]]' Terms; backoff and jitter are [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Payments and Webhooks 3]]'.)

## Step 1: why paying can't happen in one request
<!-- bite: df6a74da-80d7-46e9-9b0c-953a421bb158 -->

Every request so far went: request in, work, answer out, done. A payment can't work like that, because the middle part happens somewhere we can't see:

1. Ada asks us to pay for order 42.
2. We ask Paystack to start a checkout. Paystack gives us a link.
3. We send Ada the link. Her app opens Paystack's page.
4. Ada types her card details, and maybe a one-time code from her bank. This could take ten seconds or ten minutes. She might give up.
5. Paystack sends Ada's browser back to our site.
6. Separately, Paystack sends **us** a webhook: `charge.success` for `mp-42-...`.

Step 5 is tempting. Ada's browser lands on `https://mamaput.example/payment-done?reference=mp-42-...`, so why not mark the order paid right there?

Because anyone can type that URL. Ada (or someone less honest than Ada) can visit it without paying a kobo. And the opposite also happens: Ada pays, closes the tab before the redirect, and never lands on step 5 at all. The redirect is just the browser, and the browser is the customer's.

So, the rule for the whole lesson: **an order becomes paid only when Paystack itself says so**, through a signed webhook or through a verify call we make to Paystack ourselves.

## Step 2: the tables
<!-- bite: a0bc0f5c-13ba-4e7a-93e1-3fc1b4feb3ff -->

`migrations/0010_payments.sql`:

```sql
-- One row per attempt to pay. A declined card and a second try are two rows, for one order.
CREATE TABLE payments (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id    bigint NOT NULL REFERENCES orders (id),
  reference   text   NOT NULL UNIQUE,
  amount_kobo bigint NOT NULL CHECK (amount_kobo > 0),   -- what we asked for, copied from the order
  status      text   NOT NULL DEFAULT 'started'
              CHECK (status IN ('started', 'succeeded', 'failed')),
  created_at  timestamptz NOT NULL DEFAULT now(),
  settled_at  timestamptz
);

CREATE INDEX payments_order_id_idx ON payments (order_id);

-- When the order was paid, online or in cash. NULL: not yet.
ALTER TABLE orders ADD COLUMN paid_at timestamptz;
```

Why a separate `payments` table, instead of a `paid` column on the order? Because one order can have **several payment attempts**. Ada starts paying, her card is declined, she tries another card. Each attempt gets its own row and its own reference. The order is paid when one of them succeeds, and `orders.paid_at` records when.

`amount_kobo` is copied onto the payment when it starts. That's the amount we *asked* for, and later we'll check Paystack collected exactly that.

`migrations/0011_webhooks.sql`:

```sql
-- Webhooks we've received and finished handling.
CREATE TABLE webhook_events_received (
  provider   text NOT NULL,
  event_key  text NOT NULL,
  handled_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (provider, event_key)
);

-- Webhooks we send, and how far each has got.
CREATE TABLE webhook_deliveries (
  id              uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  url             text        NOT NULL,
  event_type      text        NOT NULL,
  payload         jsonb       NOT NULL,
  attempts        integer     NOT NULL DEFAULT 0,
  next_attempt_at timestamptz NOT NULL DEFAULT now(),
  delivered_at    timestamptz,
  last_error      text,
  created_at      timestamptz NOT NULL DEFAULT now()
);

-- Only the ones still waiting: it stays small however many have been delivered.
CREATE INDEX webhook_deliveries_due_idx
  ON webhook_deliveries (next_attempt_at)
  WHERE delivered_at IS NULL;
```

The first table is for webhooks coming in, the second for webhooks going out. The index is **partial**: it holds only the rows still waiting to be sent, so it stays small however many thousands have been delivered. `gen_random_uuid()` is built into Postgres since version 13.

```bash
sqlx migrate run
```

The code needs to know whether an order is paid, but not when, so `Order` in `src/orders/model.rs` gains one field:

```rust
    /// Paid for, online or in cash. Only paid orders get cooked.
    pub paid: bool,
```

and every query in `src/orders/store.rs` that returns an order adds one column to its list:

```rust
paid_at IS NOT NULL AS "paid!"
```

`IS NOT NULL` turns the time into a yes or no in SQL. The `!` tells sqlx the answer is never `NULL`, so the type is `bool`, not `Option<bool>`. Because the queries are checked against the database ([[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]), forgetting the column in any one of them is a compile error: `Order` has a field the query doesn't fill.

`OrderV2` gains `paid: bool` too, so the app can show "paid". Adding a field isn't a breaking change ([[backend/frameworks/axum/03-designing-the-api-properly/024-versioning-1|Versioning 1]]): old clients ignore it. `OrderV1` stays exactly as it was.

## Step 3: talking to Paystack
<!-- bite: 8c96bcfd-492e-4c0a-9b7e-ea2de4990ff5 -->

Every outside service gets one file that knows how to talk to it, and the rest of the app talks to it through a trait we own. It's [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]] again: the order service doesn't know about SQL, and the payment service won't know about Paystack's URLs.

There's also a new kind of failure. So far every error was the *client's* fault (a 4xx) or ours (a 500). Now there's a third case: Paystack is down, or slow, or answers nonsense. That's nobody's fault in the request. The usual status is **502 Bad Gateway**: "I'm a gateway to another service, and it let me down".

`src/payments/provider.rs`:

```rust
use async_trait::async_trait;

use super::model::Seen;
use crate::money::Kobo;

/// A payment company, as this module needs it. Paystack in real life; a fake in tests.
#[async_trait]
pub trait Provider: Send + Sync {
    /// Starts a checkout and returns the link to send the customer to.
    async fn start_checkout(&self, email: &str, amount: Kobo, reference: &str, callback_url: &str) -> Result<String, ProviderError>;
    /// Asks what really happened to a payment.
    async fn verify(&self, reference: &str) -> Result<Seen, ProviderError>;
}

/// The payment company let us down. Nobody's fault in the request, so it's a 502, never a 500.
#[derive(Debug, thiserror::Error)]
pub enum ProviderError {
    #[error("couldn't reach the payment company: {0}")]
    Unreachable(String),
    #[error("the payment company answered {0}")]
    Refused(u16),
    #[error("the payment company's answer made no sense: {0}")]
    BadResponse(String),
}
```

The trait is what the payment service uses. Paystack is one thing that can stand behind it; in tests, a fake will (step 11). That's the reason it's a trait at all: payments have a second implementation from day one.

Now Paystack itself, `src/payments/paystack.rs`:

```rust
//! Paystack's API: the only file that knows its URLs and its JSON.

use async_trait::async_trait;
use reqwest::{Client, Response, Url};
use serde::{Deserialize, de::DeserializeOwned};
use serde_json::json;

use super::{
    model::Seen,
    provider::{Provider, ProviderError},
};
use crate::money::Kobo;

/// The biggest answer we'll read from Paystack. Its answers are a few kilobytes.
const MAX_ANSWER: usize = 1024 * 1024;

pub struct Paystack {
    base_url: Url,
    secret_key: String,
    client: Client,
}

impl Paystack {
    /// Talks to `base_url`: `https://api.paystack.co` in real life, a pretend Paystack in tests.
    /// `client` must have a timeout: `main` builds it.
    pub fn new(base_url: Url, secret_key: &str, client: Client) -> Self {
        Paystack { base_url, secret_key: secret_key.to_owned(), client }
    }

    /// The base URL with `segments` added, each one escaped: a `/` or `?` in a reference can't change the address.
    fn url(&self, segments: &[&str]) -> Url {
        let mut url = self.base_url.clone();
        url.path_segments_mut().expect("an http(s) URL has a path").pop_if_empty().extend(segments);
        url
    }

    /// Reads Paystack's answer, checking it the way we check what clients send us.
    async fn answer<T: DeserializeOwned>(response: Result<Response, reqwest::Error>) -> Result<T, ProviderError> {
        let mut response = response.map_err(|e| ProviderError::Unreachable(e.to_string()))?;
        if !response.status().is_success() {
            return Err(ProviderError::Refused(response.status().as_u16()));
        }
        let mut body = Vec::new();
        while let Some(chunk) = response.chunk().await.map_err(|e| ProviderError::Unreachable(e.to_string()))? {
            if body.len() + chunk.len() > MAX_ANSWER {
                return Err(ProviderError::BadResponse("answer too big".into()));
            }
            body.extend_from_slice(&chunk);
        }
        let answer: Answer<T> = serde_json::from_slice(&body).map_err(|e| ProviderError::BadResponse(e.to_string()))?;
        match answer {
            Answer { status: true, data: Some(data) } => Ok(data),
            _ => Err(ProviderError::BadResponse("status false, or no data".into())),
        }
    }
}

/// Every Paystack answer: `{"status": true, "message": "...", "data": {...}}`.
#[derive(Deserialize)]
struct Answer<T> {
    status: bool,
    data: Option<T>,
}

#[derive(Deserialize)]
struct Initialized {
    authorization_url: String,
}

#[derive(Deserialize)]
struct Transaction {
    status: String, // "success", "failed", "abandoned", ...
    amount: i64,    // in kobo
    currency: String,
}

#[async_trait]
impl Provider for Paystack {
    async fn start_checkout(&self, email: &str, amount: Kobo, reference: &str, callback_url: &str) -> Result<String, ProviderError> {
        let body = json!({"email": email, "amount": amount.0, "reference": reference, "callback_url": callback_url});
        let sent = self.client.post(self.url(&["transaction", "initialize"])).bearer_auth(&self.secret_key).json(&body).send().await;
        let started: Initialized = Self::answer(sent).await?;
        if !started.authorization_url.starts_with("https://") {
            return Err(ProviderError::BadResponse("no https checkout link".into()));
        }
        Ok(started.authorization_url)
    }

    async fn verify(&self, reference: &str) -> Result<Seen, ProviderError> {
        let sent = self.client.get(self.url(&["transaction", "verify", reference])).bearer_auth(&self.secret_key).send().await;
        let found: Transaction = Self::answer(sent).await?;
        Ok(Seen { succeeded: found.status == "success", amount: Kobo(found.amount), currency: found.currency })
    }
}
```

Four habits in there. They matter for every outside service, not just Paystack:

1. **A timeout on every call.** `main` builds the client with `.timeout(Duration::from_secs(8))` (step 4). **A `reqwest::Client` has no timeout unless you give it one**, so if Paystack hangs, Ada's request hangs with it, until our own 10-second layer from [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]] gives up with a bare 408. Eight seconds is under that, so a slow Paystack gets *our* clear 502 first. And never use `reqwest::get(...)` for outside calls: it's a shortcut that makes a new client each time, with no timeout. [[backend/frameworks/axum/07-more-than-one-service/073-calling-services-safely-1|Calling Other Services Safely 1]] goes much further with this.
2. **Giving up when Ada does.** If Ada closes the app, hyper drops her request's future, and everything it was awaiting stops with it, our call to Paystack included. In Rust a future does nothing unless something polls it, so cancelling is just dropping. Go needs a `context` passed to every call for this; Rust gets it for free.
3. **Check what comes *back*.** We validate what clients send us ([[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2]]). An outside service's answer is input too. `answer` reads it in pieces with `chunk()`, refusing more than 1 MB, so a broken or hostile server can't fill our memory. Then serde checks its shape, `status: true` and `data` must be there, and a checkout link must be `https://`. If Paystack ever changes its answers, we get a clear `BadResponse`, not an empty link quietly sent to Ada.
4. **The base URL is a setting.** In production it's `https://api.paystack.co`; in a test it's a pretend Paystack on a local port (step 11), so the real code runs against it. `url()` adds the path with `path_segments_mut`, which escapes each piece. A reference with a `/` or `?` in it can't change which address we call.

`amount` is sent as `amount.0`, in kobo. That's why we moved to kobo in [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-2|Listing 2]]: ₦3,000 is `300000`. Send `3000` and Ada is asked to pay ₦30. `Kobo` makes the unit part of the type, so `.0` is the one, visible place it becomes a plain number.

## Step 4: starting a checkout
<!-- bite: d3525c52-912a-4e2b-a14b-a44100b5d719 -->

The customer's side is a new route: "pay for this order". It creates a payment attempt, asks Paystack for a checkout link, and gives the link back.

First the types, `src/payments/model.rs`:

```rust
use serde::Serialize;
use utoipa::ToSchema;

use crate::money::Kobo;

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, sqlx::Type, ToSchema)]
#[serde(rename_all = "lowercase")]
#[sqlx(type_name = "text", rename_all = "lowercase")]
pub enum PaymentStatus {
    Started,
    Succeeded,
    Failed,
}

/// One attempt to pay for an order.
#[derive(Clone, Debug)]
pub struct Payment {
    pub order_id: i64,
    /// Our name for this attempt, shared with Paystack: `mp-42-9F3A…`.
    pub reference: String,
    /// What we asked for. A success for any other amount doesn't count.
    pub amount: Kobo,
    pub status: PaymentStatus,
}

/// A checkout that's been started: where to send the customer.
#[derive(Clone, Debug)]
pub struct Checkout {
    pub reference: String,
    pub checkout_url: String,
}

/// What the payment company says happened to a payment.
#[derive(Clone, Debug, PartialEq)]
pub struct Seen {
    pub succeeded: bool,
    pub amount: Kobo,
    pub currency: String,
}

/// What settling a payment did. None of these is an error: each is a clear answer.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Outcome {
    /// This news paid the order.
    Paid,
    /// We'd already settled this payment: nothing to do.
    AlreadySettled,
    /// The payment succeeded, but another payment had already paid the order. Someone must refund one.
    OrderWasAlreadyPaid,
    /// A payment we never started.
    Unknown,
    Failed,
    /// The wrong amount or currency. Never believed; a person must look.
    Mismatch,
}
```

The service needs the order service (to check Ada may pay for this order), the users (for her email), a store and a provider. `src/payments/service.rs`:

```rust
use std::sync::Arc;

use super::{
    model::{Checkout, Outcome, Payment, PaymentStatus, Seen},
    provider::{Provider, ProviderError},
    store::PgPaymentStore,
};
use crate::{
    auth::{Action, Identity, PgAuthStore, allows},
    db::StoreError,
    orders::{OrderError, OrderService},
};

#[derive(Debug, thiserror::Error)]
pub enum PaymentError {
    #[error("there's no such payment")]
    NotFound,
    #[error("this order is already paid")]
    AlreadyPaid,
    #[error(transparent)]
    Order(#[from] OrderError),
    #[error(transparent)]
    Provider(#[from] ProviderError),
    #[error(transparent)]
    Store(#[from] StoreError),
}

#[derive(Clone)]
pub struct PaymentService {
    store: PgPaymentStore,
    orders: OrderService,
    users: PgAuthStore,
    provider: Arc<dyn Provider>,
    /// Where customers' browsers reach us. Paystack sends them back here.
    public_url: Arc<str>,
}

impl PaymentService {
    pub fn new(store: PgPaymentStore, orders: OrderService, users: PgAuthStore, provider: Arc<dyn Provider>, public_url: &str) -> Self {
        PaymentService { store, orders, users, provider, public_url: public_url.into() }
    }

    /// Starts paying for an order: a new attempt, with its own reference, and a checkout link.
    pub async fn start_checkout(&self, who: Identity, order_id: i64) -> Result<Checkout, PaymentError> {
        let order = self.orders.get(order_id, who).await?; // 404 unless they may see it
        if !allows(who, Action::OrderPay, order.customer_id) {
            return Err(OrderError::NotFound(order_id).into());
        }
        if order.paid {
            return Err(PaymentError::AlreadyPaid);
        }
        // The account was deleted after the token was made: as good as no order.
        let user = self.users.find(who.user_id).await?.ok_or(OrderError::NotFound(order_id))?;

        let reference = format!("mp-{}-{}", order.id, random_text());
        self.store.create(order.id, &reference, order.total).await?;
        let callback = format!("{}/payment-done", self.public_url);
        let checkout_url = self.provider.start_checkout(&user.email, order.total, &reference, &callback).await?;
        Ok(Checkout { reference, checkout_url })
    }
```

Look at what `start_checkout` reuses. `orders.get(order_id, who)` already hides other customers' orders as 404 ([[backend/frameworks/axum/04-who-can-do-what/033-authorization-2|Authorization 2]]). Staff can see every order, though, and staff shouldn't start a payment with *their* email on Ada's receipt, so there's one new row in the policy, `OrderPay`, which only the owner has:

```rust
        Action::OrderPay => owns, // only the customer pays online, with their own email on the receipt
```

To anyone else it's the same 404 as no order at all. And the amount comes from **our** database, `order.total`, never from the request. There's no request body at all, so a client that sends `{"amount": 100}` has nowhere to put it.

The reference is `mp-`, the order's id, and 24 random characters, at the end of the same file:

```rust
/// 24 capital letters and digits: what Paystack allows in a reference, and enough that nobody guesses one.
fn random_text() -> String {
    let mut bytes = [0u8; 12];
    getrandom::fill(&mut bytes).expect("the operating system gives random bytes");
    hex::encode_upper(bytes)
}
```

Twelve random bytes, written as hex in capitals, give 24 characters from `0`–`9` and `A`–`F`, which are all characters Paystack allows in a reference. The id makes it readable in Paystack's dashboard; the random part makes every attempt unique, so Ada's second try doesn't clash with her first.

`payments` uses `orders` and `auth`. Nothing in `orders` uses `payments`.

### Settling: the one place a payment becomes paid

```rust
    /// The ONE place a payment becomes succeeded. The webhook and the verify call both end here,
    /// and it's safe to call any number of times, at the same moment.
    pub async fn settle(&self, reference: &str, seen: Seen) -> Result<Outcome, PaymentError> {
        let Some(payment) = self.store.find(reference).await? else {
            tracing::warn!(reference, "payment news for a reference we never made");
            return Ok(Outcome::Unknown);
        };
        if !seen.succeeded {
            self.store.mark_failed(reference).await?;
            return Ok(Outcome::Failed);
        }
        if seen.currency != "NGN" || seen.amount != payment.amount {
            tracing::error!(reference, expected = payment.amount.0, got = seen.amount.0, currency = seen.currency, "PAYMENT AMOUNT MISMATCH");
            return Ok(Outcome::Mismatch);
        }
        let outcome = self.store.mark_succeeded(reference).await?;
        if outcome == Outcome::OrderWasAlreadyPaid {
            tracing::error!(reference, order_id = payment.order_id, "order paid twice, refund needed");
        }
        Ok(outcome)
    }
```

This is the most important function in the lesson. It checks three things before it believes a "success":

1. **We know this reference.** News about a payment we never started is logged and ignored.
2. **The currency and amount are exactly what we asked for.** If someone found a way to pay ₦30 for a ₦3,000 order, this is where it stops. A mismatch is logged at `error` level, because it should never happen and a person must look.
3. **It hasn't already been counted.** That's inside `mark_succeeded`, next.

And at the end, one awkward case. Ada opens checkout in two tabs and pays in both. Both succeed at Paystack, so she's paid twice. Our database can't undo that, so we log "refund needed", and someone refunds the second payment from the Paystack dashboard. (Doing refunds automatically is a good practice once [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Background Jobs 1]]' jobs exist; that is [[backend/frameworks/axum/05-what-real-products-need/046-payments-and-webhooks-4|Payments and Webhooks 4]].)

`settle` never returns an error for "unknown", "failed" or "mismatch". Those are answers, not failures: the news was received and understood. Only a real problem, like the database being down, is an error, and that's what makes Paystack try again later.

`src/payments/store.rs`, the method that matters:

```rust
    /// Marks the payment succeeded and its order paid, together. Only the first caller changes anything.
    pub async fn mark_succeeded(&self, reference: &str) -> Result<Outcome, StoreError> {
        let mut tx = self.pool.begin().await?;
        let order_id = sqlx::query_scalar!(
            "UPDATE payments SET status = 'succeeded', settled_at = now()
             WHERE reference = $1 AND status = 'started'
             RETURNING order_id",
            reference
        )
        .fetch_optional(&mut *tx)
        .await?;
        let Some(order_id) = order_id else {
            return Ok(Outcome::AlreadySettled); // someone settled it first; dropping `tx` ends it
        };
        let paid = sqlx::query!("UPDATE orders SET paid_at = now() WHERE id = $1 AND paid_at IS NULL", order_id)
            .execute(&mut *tx)
            .await?
            .rows_affected();
        tx.commit().await?;
        Ok(if paid == 1 { Outcome::Paid } else { Outcome::OrderWasAlreadyPaid })
    }
```

The guarded `UPDATE`, for the fourth time in this subject. `WHERE status = 'started'` means only the **first** caller changes the row. If the webhook and the verify call arrive at the same instant, Postgres locks the row for one, and the other finds it already `succeeded` and changes nothing. There's no "check, then update" gap for two callers to slip through. The transaction makes the payment and the order change together, or not at all, and an early `return` drops `tx`, which rolls it back ([[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]).

## Seeing one payment settle once
<!-- bite: 5d1d00a0-3107-4431-9023-e3377209b78b -->

Two tabs pay for order 42; the same news can also arrive twice and by two doors. The guarded `UPDATE` is what makes exactly one of them count — and a second, different payment is still captured, which is how the "refund needed" log line above will know.

![One place, settle, decides when an order is paid: the guarded UPDATE changes a started payment once, so the same news twice settles once, a second payment for a paid order is captured but owes a refund, and the redirect to payment-done is never believed at all](../../../images/ax-checkout-settle.svg)

The rest of the store (`create`, `find`, `mark_failed` with the same `status = 'started'` guard, and the webhook bookkeeping in [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-2|Payments and Webhooks 2]]) is plain sqlx like [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]. `PgPaymentStore` has no trait, like the auth store in [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2]]: tests run it on a real database, and the provider is the part they fake.

### The routes

`src/payments/handlers.rs`:

```rust
use axum::{
    Router,
    extract::{FromRef, State},
    http::StatusCode,
    routing::{get, post},
};
use serde::Serialize;
use utoipa::ToSchema;

use super::{
    model::{Payment, PaymentStatus},
    provider::ProviderError,
    service::{PaymentError, PaymentService},
};
use crate::{
    auth::{AuthUser, Keys},
    http::{ApiError, Data, Path},
    money::Amount,
};

/// Paying for orders. v2 only: v1's orders have no customer, so they're paid at the counter.
pub fn router<S>() -> Router<S>
where
    S: Clone + Send + Sync + 'static,
    PaymentService: FromRef<S>,
    Keys: FromRef<S>,
{
    Router::new().route("/orders/{id}/payments", post(start)).route("/payments/{reference}", get(check))
}

#[derive(Serialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct CheckoutV2 {
    reference: String,
    /// Send the customer here to pay.
    checkout_url: String,
}

#[derive(Serialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct PaymentV2 {
    reference: String,
    order_id: i64,
    amount: Amount,
    status: PaymentStatus,
}

impl From<Payment> for PaymentV2 {
    fn from(p: Payment) -> Self {
        PaymentV2 { reference: p.reference, order_id: p.order_id, amount: p.amount.into(), status: p.status }
    }
}

impl From<PaymentError> for ApiError {
    fn from(err: PaymentError) -> Self {
        match err {
            PaymentError::NotFound => {
                ApiError::new(StatusCode::NOT_FOUND, "payment-not-found", "Payment not found", "There's no such payment.")
            }
            PaymentError::AlreadyPaid => {
                ApiError::new(StatusCode::CONFLICT, "order-already-paid", "Already paid", "This order is already paid.")
            }
            PaymentError::Order(e) => e.into(),
            PaymentError::Provider(e) => {
                // Paystack's words are for us, not for the customer: log them, answer calmly.
                tracing::warn!(cause = %e, "the payment provider let us down");
                let code = match e {
                    ProviderError::Unreachable(_) => "payment-provider-unreachable",
                    ProviderError::Refused(_) => "payment-provider-error",
                    ProviderError::BadResponse(_) => "payment-provider-bad-response",
                };
                ApiError::new(
                    StatusCode::BAD_GATEWAY,
                    code,
                    "Payment service unavailable",
                    "We couldn't reach the payment service. Please try again.",
                )
            }
            PaymentError::Store(e) => ApiError::internal(e),
        }
    }
}

async fn start(
    AuthUser(who): AuthUser,
    State(payments): State<PaymentService>,
    Path(order_id): Path<i64>,
) -> Result<(StatusCode, Data<CheckoutV2>), ApiError> {
    let checkout = payments.start_checkout(who, order_id).await?;
    Ok((StatusCode::CREATED, Data(CheckoutV2 { reference: checkout.reference, checkout_url: checkout.checkout_url })))
}

async fn check(
    AuthUser(who): AuthUser,
    State(payments): State<PaymentService>,
    Path(reference): Path<String>,
) -> Result<Data<PaymentV2>, ApiError> {
    Ok(Data(payments.check(who, &reference).await?.into()))
}
```

`From<PaymentError> for ApiError` is [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors 1]]' pattern: the service says what went wrong, and this one `match` decides what the client sees. An order error is passed on to the order module's own `From` with `e.into()`. A provider error is logged with Paystack's words, and Ada gets a calm sentence and one of three codes. Paystack's messages are written for us, not for her, and can mention things she shouldn't see.

In `src/lib.rs`, the payment routes join v2, behind [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-2|Idempotency 2]]' middleware like the order routes:

```rust
    let idempotent = middleware::from_fn_with_state(state.idempotency.clone(), http::idempotent);
    let v2 = Router::new()
        .merge(menu::router::<_, version::V2>())
        .merge(orders::router::<_, version::V2>().route_layer(idempotent.clone()))
        .merge(payments::router().route_layer(idempotent))
```

`from_fn_with_state` returns a layer, and a layer can be cloned, so both routers share one. With it, a retried "Pay" tap gets the same checkout link back instead of starting a second payment. An empty body is fine: it fingerprints the same every time. `AppState` gains `payments: payments::PaymentService` and `paystack_secret` (step 5), and `main` builds them:

```rust
    // One client for Paystack, made once and shared: it keeps connections open. Never without a timeout,
    // and this one is under the app's own 10 seconds, so a slow Paystack gets our 502, not a bare 408.
    let paystack_key = env("PAYSTACK_SECRET_KEY")?;
    let client = reqwest::Client::builder().timeout(Duration::from_secs(8)).build()?;
    let paystack_url = std::env::var("PAYSTACK_BASE_URL").unwrap_or_else(|_| "https://api.paystack.co".into());
    let paystack = Paystack::new(paystack_url.parse()?, &paystack_key, client);
    let payments =
        PaymentService::new(PgPaymentStore::new(pool.clone()), orders.clone(), PgAuthStore::new(pool.clone()), Arc::new(paystack), &env("PUBLIC_URL")?);
```

**One `reqwest::Client`, made once.** A client keeps a pool of open connections, so the second call to Paystack skips the TLS handshake. It's cheap to clone (there's an `Arc` inside), so pass clones around; never build a new one per request.

```bash
curl -s -X POST localhost:8080/v2/orders/11/payments \
  -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: pay-11-first-try"
```

```json
{
    "data": {
        "reference": "mp-11-0782ADB6E985A44A7B19963E",
        "checkoutUrl": "https://checkout.paystack.com/0peioxfhpn"
    }
}
```

Send it again with the same key and the same answer comes back, with `idempotent-replayed: true`. Open the link in a browser and you'll see Paystack's test checkout; its docs list test cards that succeed and fail. Pay with one that succeeds. Now Paystack wants to tell us, which brings us to the webhook.

## The Rust in this lesson
<!-- bite: 77afc90f-8b77-4a1d-8643-2d16df17272e -->

1. **`reqwest::Client::builder().timeout(...).build()?`**: Builds an HTTP client. It keeps a pool of connections, and cloning it is cheap, so make one and share it. A client has no timeout unless you set one.
2. **`client.post(url).bearer_auth(key).json(&body).send().await`**: A request built step by step, then sent. `json` turns any `Serialize` value into the body; `bearer_auth` adds `Authorization: Bearer ...`.
3. **`while let Some(chunk) = response.chunk().await?`**: Reads a response a piece at a time, so the code can stop once it has read too much. `while let` loops for as long as the pattern matches.
4. **`url.path_segments_mut()...extend(segments)`**: Adds pieces to a URL's path, escaping each one.

(`Bytes` as an extractor, generic functions and `verify_slice` are [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-2|Payments and Webhooks 2]]' list; the sender's `bool::then`, saturating arithmetic and `tokio::spawn` are [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Payments and Webhooks 3]]'.)

## Your project so far
<!-- bite: bbe7187a-7b26-4f88-8d8d-178a6f80b770 -->

```text
mama-put/
├── .env                          ← PAYSTACK_SECRET_KEY, PUBLIC_URL, OKADA_WEBHOOK_URL, OKADA_WEBHOOK_SECRET
├── Cargo.toml                    ← reqwest (json), hmac
├── migrations/
│   ├── 0010_payments.sql         ← NEW: payments (one row per attempt); orders.paid_at
│   └── 0011_webhooks.sql         ← NEW: webhook_events_received; webhook_deliveries (partial index)
├── src/
│   ├── main.rs                   ← Paystack client with an 8 s timeout, the payments service
│   ├── lib.rs                    ← payments in v2 behind idempotency; paystack_secret in the state
│   ├── auth/policy.rs            ← OrderPay (owner only)
│   ├── orders/
│   │   ├── model.rs              ← Order.paid
│   │   ├── store.rs              ← paid in every query
│   │   └── versions.rs           ← OrderV2.paid
│   └── payments/                 ← NEW
│       ├── mod.rs                ← the front counter
│       ├── model.rs              ← Payment, Checkout, Seen, Outcome
│       ├── provider.rs           ← Provider trait, ProviderError (502)
│       ├── paystack.rs           ← start_checkout, verify: escaped URLs, capped and checked answers
│       ├── service.rs            ← start_checkout, settle (the one place)
│       ├── store.rs              ← mark_succeeded (guarded UPDATE in a transaction)
│       └── handlers.rs           ← POST /v2/orders/{id}/payments, GET /v2/payments/{reference}
```

Only the new or changed files are shown. The webhook route, the paid-before-cooked rule and our own sending are the next two parts' trees.

## Common mistakes
<!-- bite: 42975e37-b87d-43e9-a54f-56df02887a86 -->

1. **Marking an order paid from the redirect.** Anyone can visit that URL. Only a signed webhook or your own verify call counts.
2. **Taking the amount from the request.** Read it from your database.
3. **A `reqwest::Client` with no timeout, or `reqwest::get` for outside calls.** One hanging service hangs your requests. Set a timeout under your own.
4. **A new `Client` for every request.** It throws away the connection pool, and every call pays for a new TLS handshake. Make one and clone it.

(Signature checks, recording order and unhandled events are [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-2|Payments and Webhooks 2]]'; partner payloads, jitter and redirects are [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Payments and Webhooks 3]]'.)

## Check your understanding
<!-- bite: b17f934d-08f5-4e1f-af89-ddc2843361ed -->

Try each one before you open the answer. (The signature, bytes and record-first questions are [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-2|Payments and Webhooks 2]]' quiz now.)

1. <!-- q: open id="73955d7b" -->
   Why can't Mama Put mark an order paid when Ada's browser lands on `/payment-done`?

   <details><summary>Answer</summary>

   Because the browser is the customer's: anyone can type that URL without paying, and a customer who closes the tab early never visits it. Only Paystack, through a signed webhook or our own verify call, can say a payment happened.

   </details>

2. <!-- q: mcq id="f0191f77" -->
   Ada's app calls `POST /v2/orders/11/payments` with a body saying `{"amount": 100}`. How much is she asked to pay?

   - [ ] 100 kobo, because that is what she sent
   - [x] Order 11's total from our database, because the route takes no body at all and the amount is never read from the request
   - [ ] Whatever Paystack decides to charge for the order

   <details><summary>Answer</summary>

   Order 11's total, from our database. There is no request body, so a client that sends an amount has nowhere to put it; `start_checkout` reads `order.total` and asks Paystack for exactly that.

   </details>

3. <!-- q: open id="2c1f2940" -->
   Paystack accepts the initialize call but never answers. What does Ada get, and why is it our 502 rather than the app's bare 408?

   <details><summary>Answer</summary>

   A calm 502, `payment-provider-unreachable`. Our `reqwest::Client` has an 8-second timeout, under the app's own 10-second layer from [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]], so the slow call fails as a provider error first — logged with Paystack's words, answered calmly because it is nobody's fault in the request.

   </details>

4. <!-- q: open id="a8f66635" -->
   Ada closes her app while `start_checkout` is still awaiting Paystack's answer. What happens to the call, and why does Rust need no argument or context object for it?

   <details><summary>Answer</summary>

   The call stops with it. Hyper drops the request's future, and a future does nothing unless something polls it, so cancelling is just dropping. Go needs a `context` passed to every call for this; Rust gets it for free.

   </details>

5. <!-- q: exact id="7fbbb380" answer="150000" -->
   Order 11's total is ₦1,500. How many kobo do we send Paystack for it?

   <details><summary>Answer</summary>

   150,000 kobo. `amount` is sent as `amount.0`, in kobo — send `1500` and Ada would be asked to pay ₦15.

   </details>

## Practice
<!-- bite: 867b17b3-a3e7-4c9a-bfad-02e72eccd89a -->

1. Write `start_checkout` tests like the `verify` ones in [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Payments and Webhooks 3]], including an answer whose `authorization_url` is `http://` (must become `BadResponse`, never a link sent to Ada).
2. A test for `answer()`: a `status: false` body and a body over 1 MB both become `BadResponse`, and a 500 becomes `Refused(500)`.

**Done when** a test-mode checkout link comes back for an order you own, a second tap with the same `Idempotency-Key` replays the same link, Bayo gets 404 for Ada's order, and `cargo test` passes.

## Before moving on
<!-- bite: 75072230-4c83-4ee1-9e27-c8f326aad319 -->

A checkout can be started, and `settle` can make a payment count exactly once. But nothing has told us yet whether Ada actually paid: the link going out proves nothing, and the redirect coming back proves nothing either. The news that counts has to come from Paystack itself, signed, on bytes we check before we read them.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-2|Payments and Webhooks 2]]. Receiving Paystack's webhook: the exact bytes, the signature, duplicates, the verify backup, and paid before cooked.

## Related
<!-- bite: 43d46cfb-4831-4847-b609-24d44ced004c -->

- [[backend/frameworks/axum/04-who-can-do-what/039-testing-2|Previous: Testing 2]]
- [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-2|Next: Payments and Webhooks 2]]
- [[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Idempotency 1]] — why "safe to repeat" is the real protection, and why the payment routes sit behind it

## About this lesson
<!-- bite: ea4c8e79-3d63-49b5-8cf1-c8ff8ca0a694 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What a webhook is" bite, picture, tagged quiz split from parts 2–3, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Advanced. Lesson 40, part 1 of 3 on payments and webhooks, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, sqlx 0.9, reqwest 0.13 and hmac 0.13, against Paystack's test mode. Covers why payments span requests, the payments and webhook tables, a provider trait and a Paystack client with an 8-second timeout under the app's own, cancellation by dropping, capped and checked answers and escaped URLs, a calm 502 for an outside service, starting a checkout for our own amount with an owner-only permission, and one idempotent `settle` guarded in SQL.
- **Written:** split from the old lesson *Payments and Webhooks* on 2026-12-10 into 3 parts; this is part 1. Brought to the standard on 2026-12-12.
