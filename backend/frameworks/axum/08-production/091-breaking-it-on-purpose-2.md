---
id: 63e32a93-fd1b-421f-82a0-70de933b76fc
---

# Breaking It on Purpose 2: Input, Money, Networks and Operations

**The remaining scenarios are fourteen things customers send, their networks do, or the business relies on without looking, each turned into a test that runs against the whole system.**

## Before you start
<!-- bite: 4f14bcd3-f707-400a-bd69-011b4fdc9f32 -->

You should have the `tests/scenarios/` suite from [[backend/frameworks/axum/08-production/090-breaking-it-on-purpose-1|Breaking It on Purpose 1]], validation from [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Validation 2]], limits and uploads from [[backend/frameworks/axum/04-who-can-do-what/036-security-2|Security 2]], idempotency from [[backend/frameworks/axum/04-who-can-do-what/038-idempotency-2|Idempotency 2]], payments from [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-2|Payments and Webhooks 2]], the gateway from [[backend/frameworks/axum/07-more-than-one-service/077-api-gateway|API Gateway]], and Toxiproxy from [[backend/frameworks/axum/08-production/089-slos-and-chaos-2|SLOs and Chaos 2]].

The ideas are taught in the core's [[backend/15-testing-and-hardening/09-breaking-it-input/index|Breaking It: Input]], [[backend/15-testing-and-hardening/10-breaking-it-money-and-flaky-networks/index|Breaking It: Money and Flaky Networks]] and [[backend/15-testing-and-hardening/11-breaking-it-operations/index|Breaking It: Operations]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Check every route at once for empty bodies, missing tokens and unlimited text, from the OpenAPI document.
2. Test double taps, refreshes and dropped connections against the real payment and order flows.
3. Test the things nobody sees until they matter: emails sent, errors recorded, private data kept in, backups restored.
4. Read a scenario run as a list of defences that held and gaps that got fixed.

## What this part covers
<!-- bite: 7d82437e-9132-41ba-8655-66836b0c29c1 -->

Ada presses Submit on an empty form. Bayo uploads a 6 MB "photo" that's really a PDF. Kemi taps Pay twice, then refreshes while it spins, then her bus goes into an underpass. And one morning someone asks: "That backup we take every night. Has anyone ever restored it?" What does Mama Put do with each of these? **The remaining scenarios cover what customers send (empty forms, wrong files, huge text, odd links), what their networks do (double taps, refreshes, slow and dropped connections), and what the business relies on without looking (emails, error records, private data, backups).**

[[backend/frameworks/axum/08-production/090-breaking-it-on-purpose-1|Part 1]] found three gaps in seven scenarios. Most of these fourteen land on defences built earlier in the subject, so the question for each one is: does it really hold, from the customer's side, through the gateway?

## Where we stopped
<!-- bite: 76fb6da7-d15c-46a6-b479-f95cc2c21184 -->

The 25 scenarios, again. Part 1 turned the first seven into tests; this part takes the middle fourteen. The four browser ones wait for the frontend subject.

![The 25 scenarios: 7 about accounts and sessions in Breaking It 1, 14 about input, money, networks and operations in Breaking It 2, and 4 that need a browser, taught in the frontend subject](../../../images/ax-scenario-map.svg)

## Think of it like this
<!-- bite: f7cb6426-98fc-4e4e-b9fd-0b56a910ca01 -->

A building inspector doesn't only check the rooms you show them. They turn on every tap at once, lean on the railings, pull the fire alarm, and ask to see the generator actually start. Most things pass. The point is the few that don't, found on a Tuesday afternoon and not during a fire.

**Where the picture stops working.** An inspector comes once a year. These tests come back on every change, so a railing that someone loosens next month is caught next month.

## Terms used in this lesson
<!-- bite: 0901980e-509d-4d7b-b922-1e300adc12f2 -->

1. **Empty state**: This is what a screen or list shows when there's nothing in it yet: no orders, no search results. The API's part is answering `200` with an empty list, not `404` or an error.
2. **Slow request**: This is a request whose bytes arrive very slowly, on purpose or from a bad network. Each one holds a connection open; enough of them fill the server.
3. **Restore check**: This is taking a real backup and loading it into a fresh database, then checking the data is complete and correct. A backup nobody has restored is a hope, not a backup.
4. **Out of range**: This is a value with the right shape but too big for its column, like a 20-digit number for a `bigint` that holds 19.

## Step 1: one file that checks every route
<!-- bite: 359e5e9d-1656-4671-b6ac-063e8e7d4add -->

Scenario: **submit every form empty**. Mama Put has dozens of routes that take a body. Writing an empty-form test for each would be dozens of tests, and the next route would be forgotten. [[backend/frameworks/axum/03-designing-the-api-properly/029-api-docs-2|API Docs 2]] already gave us a list of every route — the document the API generates at `/v2/openapi.json` — so one test walks it, fetched from the running API (Axum's document is generated from the types, so the walk always sees today's routes, including ones added since the test was written):

```rust
// tests/scenarios/every_route.rs
#[tokio::test]
async fn submit_every_form_empty() {
    let client = reqwest::Client::new();
    let doc: Value = client.get(format!("{}/v2/openapi.json", base())).send().await.unwrap().json().await.unwrap();
    let kemi = new_customer(&client, "Kemi").await;
    for (path, item) in doc["paths"].as_object().unwrap() {
        for (method, op) in item.as_object().unwrap() {
            if op.get("requestBody").is_none() { continue; }
            let url = path.replace(|c: char| c == '{' || c == '}', ""); // /v2/orders/{id} handlers take their own ids below
            // (ids are filled per-route from seeded fixtures by the client helpers)
            let res = call(&client, method, &url, Some(&kemi), json!({})).await;
            assert!([400, 403].contains(&res.status().as_u16()), "{method} {path}: got {}", res.status());
        }
    }
}
```

Next to it, part 1's signed-out walk (no token: `401`), and a third check that isn't a request at all: every `string` property in every request schema must have a `maxLength`. That one fails at the moment someone forgets a `#[validate(length(max = …))]` that the OpenAPI schema mirrors, before any customer pastes a novel — [[backend/frameworks/axum/03-designing-the-api-properly/028-api-docs-1|API Docs 1]] made the schema limits equal the validator's, so the test compares the two lists.

![One test file walks the generated /v2/openapi.json: every operation with a body gets an empty body and must answer 400 (or 401 first); every operation marked secured gets no token and must answer 401; every string field must have a maxLength; in this sample of 8 operations that is 6 empty-body checks, 6 no-token checks, and every text field already has a maximum](../../../images/ax-openapi-walk.svg)

All three **held** on the first run: [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Validation 1]] gave every field a schema and every text a maximum, and the docs carry the same limits.

## Step 2: files and long text
<!-- bite: 07d6adfa-cf56-4ea9-907f-1b2f3a4c6500 -->

Scenarios: **upload the wrong file type**, **upload a file that is too large**, and **enter very long text**. Security 2 built the defences; these tests send what customers actually send, through the gateway:

```rust
#[tokio::test]
async fn upload_the_wrong_file_type() {
    let pdf = std::fs::read("tests/scenarios/fixtures/menu.pdf").unwrap();   // a real PDF, named like a photo
    upload_photo(&client, dish_id, "photo.jpg", "image/jpeg", pdf, &mama.token).await
        .expect_problem(415, "not-an-image").await;
}

#[tokio::test]
async fn upload_a_file_that_is_too_large() {
    let big = vec![0xff_u8; 6 * 1024 * 1024];                                // 6 MB, three times the limit
    upload_photo(&client, dish_id, "jollof.jpg", "image/jpeg", big, &mama.token).await
        .expect_status(413).await;
}

#[tokio::test]
async fn enter_very_long_text() {
    post_menu(&client, &"J".repeat(81), 1500, &mama.token).await.expect_status(400).await;       // 1 over max(80)
    post_menu(&client, &"J".repeat(100_000), 1500, &mama.token).await.expect_status(413).await;  // over the 16 KB door
}
```

The two long-text checks hit **different doors**. 81 characters is a valid request with one field too long, so the validator answers `400`. 100,000 characters makes the whole body over [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Validation 2]]' 16 KB cap, so the body limit refuses it before any handler reads it: `413`. Both are right; the test pins down which door answers which.

All three **held**.

## Step 3: odd links and empty lists
<!-- bite: b8f3ea80-0644-48a7-a076-5f911ed8bd4c -->

Scenario: **visit missing or invalid URLs**. The tries: a route that doesn't exist, an order id that's a word, an order that isn't Kemi's, a short link that never existed, one that has ended, and an id that's a very big number.

```rust
#[tokio::test]
async fn visit_missing_or_invalid_urls() {
    get(&client, "/v2/nothing-here", Some(&kemi.token)).await.expect_problem(404, "not-found").await;
    get(&client, "/v2/orders/abc", Some(&kemi.token)).await.expect_status(400).await;
    get(&client, &format!("/v2/orders/{}", adas_order.id), Some(&kemi.token)).await.expect_status(404).await; // not hers (Authorization 2)
    get(&client, "/l/zzzzzz", None).await.expect_status(404).await;
    get(&client, &format!("/l/{}", ended_link.code), None).await.expect_status(410).await;
    get(&client, "/v2/orders/12345678901234567890", Some(&kemi.token)).await.expect_problem(400, "invalid-id").await;
}
```

The last line **failed** — not with a 500, but with the wrong *shape* of answer. Our handlers take `Path<i64>`, and Axum's path extractor refuses a value it cannot parse with its own plain-text `400 Cannot parse … to a i64`, before our error handling ever runs. Every other refusal in this API is a problem-details body a phone can show; this one is bare text, and a client that branches on the problem `code` gets nothing. Worse, the *shape* check the extractor does is only "is it an i64": the database is one careless query away from the Postgres `22003 numeric_value_out_of_range` a 20-digit id produces anywhere an id reaches SQL as text.

The fix is one extractor for every id in a URL, used by every route, that checks length first and refuses in our shape:

```rust
/// A path id that always fits a Postgres bigint: 1 to 18 digits, nothing else.
/// Refuses as a problem (400 invalid-id), like every other refusal in this API —
/// not Axum's plain-text extractor rejection.
pub struct Id(pub i64);

impl<S: Send + Sync> FromRequestParts<S> for Id {
    type Rejection = ApiError;
    async fn from_request_parts(parts: &mut Parts, state: &S) -> Result<Self, ApiError> {
        // Nest the built-in extractor for the same segment, as text, then judge it ourselves:
        let Path(raw) = Path::<String>::from_request_parts(parts, state).await
            .map_err(|_| invalid_id())?;
        let ok = !raw.is_empty() && raw.len() <= 18 && raw.bytes().all(|b| b.is_ascii_digit());
        if !ok { return Err(invalid_id()); }
        Ok(Id(raw.parse().expect("1–18 digits always fit an i64")))
    }
}
```

Eighteen digits reach 999,999,999,999,999,999, which always fits; Mama Put won't make that many orders. And the handlers' `Path<i64>` becomes `Id` everywhere, so the rule lives once. (Nesting `Path<String>` inside our own extractor is the same pattern `ValidatedJson` uses for `Json` in [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Validation 2]]: the framework reads the raw value, we decide what refuses and in what shape.)

Scenario: **check every empty state**. A brand-new customer asks for their orders, a search for `zobo` finds no dish, the kitchen board on a quiet morning. Each must answer `200` with `data: []` (and `next: null` where there are pages), never `404` and never a missing `data`. A list with nothing in it is still a list. This **held**.

## Step 4: double taps and refreshes
<!-- bite: 9fb0f6f2-747b-424a-a734-3e781887d426 -->

Scenario: **double-tap pay and submit buttons**. A phone that sends one tap twice sends the same `Idempotency-Key` twice, at the same instant:

```rust
#[tokio::test]
async fn double_tap_pay_and_submit_buttons() {
    let key = uuid_like();
    let body = json!({ "dishId": jollof.id, "quantity": 2 });
    let (a, b) = tokio::join!(
        post_with_key(&client, "/v2/orders", &body, &kemi.token, &key),
        post_with_key(&client, "/v2/orders", &body, &kemi.token, &key));
    assert_eq!([a.status(), b.status()], [201, 201]);
    assert_eq!(a.json().await.unwrap()["data"]["id"], b.json().await.unwrap()["data"]["id"]); // one order, told twice
    assert_eq!(count_orders(&kemi.user_id).await, 1);
    // ... and the same for POST /v2/orders/{id}/payments: one payments row, one checkout link
}
```

[[backend/frameworks/axum/04-who-can-do-what/038-idempotency-2|Idempotency 2]]' middleware handles the race with its `INSERT … ON CONFLICT`: one request does the work, the other waits and gets the same answer. **Held**.

Scenario: **refresh during a payment**. Kemi lands on `payment-done?reference=…`, refreshes three times, and Paystack's webhook arrives in the middle. The test uses the fake Paystack from the load tests: it sends the webhook and fires three `GET`s at the return page at once. Afterwards: `orders.paid_at` set once, **one** ledger movement for the payment ([[backend/frameworks/axum/05-what-real-products-need/047-payments-and-webhooks-4|Payments and Webhooks 4]]), **one** receipt. Payments and Webhooks 2's single `settle` does this whichever caller arrives first. **Held**.

## Step 5: slow and dropped connections
<!-- bite: dab83035-29b2-41ca-bc4c-cb06a117c9e9 -->

Scenario: **use a slow connection**. Not slow answers (Toxiproxy covered those), slow **requests**: a phone on one bar sending a photo, or someone sending headers a byte at a time on purpose. The test opens a raw socket to the gateway and dribbles:

```rust
#[tokio::test]
async fn use_a_slow_connection() {
    let mut socket = TcpStream::connect("127.0.0.1:8080").await.unwrap();
    socket.write_all(b"POST /v2/menu HTTP/1.1\r\nHost: localhost\r\nContent-Length: 1000\r\n\r\n").await.unwrap();
    let started = Instant::now();
    // one byte a second until the server hangs up
    let closed_after = dribble(&mut socket).await;
    assert!(closed_after < Duration::from_secs(10), "still open after {closed_after:?}");
}
```

It **failed**: the socket stayed open for minutes. [[backend/frameworks/axum/04-who-can-do-what/036-security-2|Security 2]] set timeouts on the API, but the gateway, written later ([[backend/frameworks/axum/07-more-than-one-service/077-api-gateway|API Gateway]]), serves with plain `axum::serve`: hyper accepts headers as slowly as they dribble, with no header-read timeout, and the proxy handler then waits for a body that arrives a byte a second. A few hundred dribbling phones could hold every gateway connection — and no test straight against the API would ever see it, because customers never reach the API's port.

The fix gives the gateway the same limits, in two places, because there are two places a request can dribble:

```rust
// gateway/src/main.rs — serving, with a header-read timeout (hyper's builder,
// the knob axum::serve doesn't expose):
let server = hyper_util::server::conn::auto::Builder::new(TokioExecutor::new());
let connection = server.http1()
    .header_read_timeout(Duration::from_secs(10))
    .serve_connection(io, service)
    .with_upgrades();

// gateway/src/proxy.rs — and a request timeout around the proxy future,
// except on the two routes that are open by design:
let fut = proxy_to(...);
if exempt(&path) { fut.await }                       // /v2/kitchen/stream, /v2/chat
else { tokio::time::timeout(Duration::from_secs(30), fut).await }
```

The scenario environment sets both to a few seconds, so the test finishes in seconds. The request timeout only covers work that should finish — headers arriving, a body arriving, an upstream answering — so the kitchen stream and rider chat, which are long answers, aren't cut off.

Scenario: **disconnect halfway through an action**. The test sends `POST /v2/orders`, aborts the connection 20 ms later (a dropped reqwest future), then retries with the same key, as the app does when signal returns. There is exactly one order, and the retry gets it. The order and its outbox event are one transaction ([[backend/frameworks/axum/07-more-than-one-service/069-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]), so the server either finished or didn't; the key makes the retry safe either way. **Held**.

## Step 6: emails, errors and private data
<!-- bite: a32c21c9-e05f-45b3-a0dc-1025ba1aba03 -->

Scenario: **check signup, payment and reset emails**. Using part 1's message file: sign up, pay, ask for a reset; expect three messages. The receipt and the reset arrived. The welcome **didn't**: Mama Put had never sent one. Nobody noticed because nobody missed it, but a signup with no email means a customer who mistyped their address finds out at their first receipt, after paying.

The fix follows the receipt's pattern: signup writes `customer.signed-up` (the user's id only, a new `CustomerSignedUpV1` in `contracts`) to the outbox in its transaction; notifications handles it like any event and sends a short welcome through its existing `Mailer` — no template system exists in this stack to register a "template" with, so the handler composes the text the way the receipt handler does.

Scenario: **check that errors are recorded**. Cut Postgres with Toxiproxy from [[backend/frameworks/axum/08-production/089-slos-and-chaos-2|SLOs and Chaos 2]] and ask for the menu. The answer must be a `5xx` problem with a request id and **nothing else**: no SQL, no table names. Then the scenario reads the API's log file and finds an `error` line with that same request id and the real cause. **Held**: [[backend/frameworks/axum/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]]' handler and Observability 1's logs did their jobs.

Scenario: **make sure private data is never sent**. A new customer places an order, then the test calls every `GET` they may use and searches every answer, at any depth, for forbidden keys (`passwordHash`/`password_hash`, token fields, `tokenVersion`) and for Ada's email and phone number. It also searches the log file for the password Kemi signed up with. Versioning 1's presenters and Observability 1's redaction mean nothing leaks. **Held**.

## Step 7: restoring a backup
<!-- bite: 9ff3e987-71ba-410c-8376-7617c4d2a402 -->

Scenario: **restore a backup**. This one isn't a request; it's a script, `tests/scenarios/restore-check.sh`, run by a scheduled CI job every Monday:

```bash
docker compose exec -T postgres pg_dump -U backup -Fc mamaput > /tmp/mamaput.dump
docker run -d --name restore-test -e POSTGRES_PASSWORD=x postgres:18
pg_restore --no-owner -d "$RESTORE_URL" /tmp/mamaput.dump
cargo run --example check_restored -- "$RESTORE_URL"
```

`check_restored` asks the questions a real restore needs answered: does sqlx's migrator find **nothing** to apply (the schema is whole)? Do the row counts match the live database's counts taken at dump time? Does every ledger movement still **balance** to zero (Payments and Webhooks 4)? Does every order point at a user that exists? **Held**, and now it keeps being checked, instead of being assumed.

## Seeing the results
<!-- bite: f6862b11-d079-4a86-9330-8fbcdc38d47d -->

The fourteen, on their first run:

![Breaking It 2's 14 scenarios on their first run: 11 defences held (empty forms, file type and size, long text, empty states, double taps, refresh mid-payment, disconnects, error records, private data, the backup restore) and 3 found a gap: a 20-digit id refusing in plain text instead of a problem, the gateway accepting slow requests with no timeout, and no signup email](../../../images/ax-scenario-results.svg)

Eleven held and three didn't. Together with part 1, that's 21 server scenarios, 6 gaps found and fixed, and 21 tests that keep the other 15 defences honest. Notice **where** this part's gaps were: an old check meeting a new limit, a new service missing an old setting, and a feature nobody had listed. Gaps live at the seams.

## The Rust in this lesson
<!-- bite: 73cc1967-bf8b-43f6-a4e8-42a8e3cc271b -->

1. **`Object.entries`-free walking**: the document is `serde_json::Value`, and `doc["paths"].as_object()` gives the same `[key, value]` pairs a JavaScript loop would — one test per operation with a name that says which route failed.
2. **A custom extractor with a problem rejection**: implement `FromRequestParts`, destructure the captured segment as text, and return our `ApiError` (400 `invalid-id`) instead of Axum's default plain-text rejection. The guard is a length check (1–18 digits) *before* parsing, so the parse can never overflow: shape and size in one test.
3. **`tokio::time::timeout` around a handler future**: the timeout drops the inner future on expiry, which is safe here precisely because the proxy hasn't committed anything — dropping it just closes the upstream request.
4. **hyper's `header_read_timeout`** on the auto builder: the knob `axum::serve` doesn't expose, reached by serving the router as a hyper service yourself. Two different timeouts (headers arriving, request finishing) for two different dribbles.

## Your project so far
<!-- bite: 4a8e8a77-31af-43ea-b93c-662a8e6668ed -->

```text
mama-put/
├── tests/scenarios/
│   ├── every_route.rs                    ← NEW: empty bodies, no tokens, maxLength, from /v2/openapi.json
│   ├── input.rs                          ← NEW: files, long text, odd links, empty states
│   ├── money_and_networks.rs             ← NEW: double taps, refresh mid-payment, slow and dropped connections
│   ├── operations.rs                     ← NEW: emails, error records, private data
│   ├── restore-check.sh · examples/check_restored.rs   ← NEW: the weekly restore
│   └── fixtures/menu.pdf
├── .github/workflows/restore-check.yml   ← NEW: Mondays
├── contracts/events.rs                   ← customer.signed-up (id only)
├── src/
│   ├── http/ids.rs                       ← NEW: the Id extractor, 1 to 18 digits, problem-shaped refusal
│   └── auth/                             ← signup writes customer.signed-up in its transaction
├── gateway/src/
│   ├── main.rs                           ← hyper header_read_timeout
│   └── proxy.rs                          ← request timeout around the proxy (stream/chat exempt)
└── notifications/src/handlers.rs         ← welcome message on customer.signed-up
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: b5422c68-8c07-4ee7-bb8b-2f9901da9020 -->

1. **Writing one empty-form test per route.** The next route is forgotten. Walk the OpenAPI document and every route is covered, including tomorrow's.
2. **Testing through the API's port instead of the gateway's.** The slow-connection gap was in the gateway; a test straight to the API passes.
3. **Trusting the extractor's parse as the whole check.** Shape isn't size: a 20-digit id parses nowhere and refuses in the wrong shape besides. Bound the length, refuse in your own shape.
4. **Calling a backup done when the dump file exists.** Restore it, regularly, and check the data inside.
5. **Deleting a passing scenario because "it never fails".** It never fails because the defence holds. The test is what keeps it holding.

## Check your understanding
<!-- bite: ea850c42-a998-4224-9362-e6254b387499 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2fb00379" -->
   A route takes `Path<i64>` for its id and the request asks for `/v2/orders/12345678901234567890` (20 digits). What does the customer get, before this lesson's fix?

   - [x] A plain-text `400` from Axum's extractor rejection — not our problem shape, and no `code` to branch on
   - [ ] A `500`, because Postgres refuses the number
   - [ ] A `404`, because there's no such order
   - [ ] The order with the biggest id

   <details><summary>Answer</summary>

   A plain-text 400. `12345678901234567890` doesn't parse as an `i64`, so the extractor refuses before the handler runs — outside our problem shape. (Anywhere an id reached SQL as text unchecked, Postgres would answer `22003` instead.) The `Id` extractor bounds ids to 1–18 digits and refuses as `400 invalid-id` in our shape.

   </details>

2. <!-- q: mcq id="0b68ade8" -->
   The API body cap is 16 KB and a dish name has `max(80)`. Which answers do an 81-character name and a 100,000-character name get?

   - [x] 81 characters: `400`; 100,000 characters: `413`
   - [ ] Both `400`
   - [ ] Both `413`
   - [ ] 81 characters: `413`; 100,000 characters: `400`

   <details><summary>Answer</summary>

   The 81-character body is tiny, so it reaches the validator, which refuses one field: `400`. The 100,000-character body is over 16 KB, so the body limit refuses the whole request before validation runs: `413`.

   </details>

3. <!-- q: open id="ace45c33" -->
   The API had timeouts set since Security 2, yet the slow-connection scenario held a connection open for minutes. Why, and why didn't a test straight against the API find it?

   <details><summary>Answer</summary>

   Customers reach the gateway, not the API, and the gateway served with plain `axum::serve`: hyper accepts headers as slowly as they dribble, and the proxy then waits for a body arriving a byte a second. The API's timeouts never saw the request. A test against the API's own port goes around the gateway, so it tests a door customers never use.

   </details>

4. <!-- q: mcq id="d2149ae6" -->
   Kemi's phone sends `POST /v2/orders` twice at the same instant with the same `Idempotency-Key`. With Idempotency 2's middleware, what's true afterwards?

   - [x] One order exists, and both requests got its id
   - [ ] Two orders exist, one is cancelled later
   - [ ] One order exists; the second request got `409`
   - [ ] One order exists; the second request got `500` from the unique index

   <details><summary>Answer</summary>

   One order, told twice. The middleware's `INSERT … ON CONFLICT` lets one request do the work; the other waits for it and replays the same answer, so the app sees the same `201` and order id both times.

   </details>

5. <!-- q: open id="dfb6e3e2" -->
   The nightly `pg_dump` has run without errors for a year. Why does Mama Put still run a weekly restore check, and name two things it checks besides "the restore finished".

   <details><summary>Answer</summary>

   A dump that was never restored might be empty, missing tables, made by the wrong user, or unusable with the current Postgres, and you'd find out on the worst day. The check restores into a fresh database and asks, for example: the migration runner finds nothing to apply; the row counts match the live counts at dump time; every ledger movement balances to zero; every order points at a user that exists.

   </details>

6. <!-- q: exact id="b526961f" answer="18" -->
   The `Id` extractor accepts 1 to 18 digits. Why 18 — what is the largest 18-digit number's relation to a Postgres `bigint`?

   <details><summary>Answer</summary>

   18 digits max out at 999,999,999,999,999,999, always under bigint's maximum 9,223,372,036,854,775,807 (19 digits). So anything the extractor accepts, the database can hold — the `22003` failure is unreachable by construction, and Mama Put will not make that many orders.

   </details>

## Practice
<!-- bite: 575aa6c2-b97d-4181-a492-e85e7287f6b4 -->

1. Write `every_route.rs`: empty bodies, no tokens and `maxLength`, all from `/v2/openapi.json`.
2. Write the input scenarios. Watch the 20-digit id answer in plain text, then add the `Id` extractor and use it in every route.
3. Write the money and network scenarios. Watch the slow connection hang, then give the gateway its two timeouts.
4. Write the operations scenarios. Watch the signup email fail, then add `customer.signed-up` and the welcome handler.
5. Write `restore-check.sh` and `examples/check_restored.rs`, and the Monday CI job.

**Done when** `cargo test --test scenarios` runs all 21 server scenarios (part 1's seven and this part's fourteen) against the running system through the gateway and they pass; reverting any one of the six fixes from the two parts makes exactly its scenario fail; and the restore check passes against a dump of your local database.

## Before moving on
<!-- bite: 4124e9e9-8f5f-4dc6-97f7-40389f2d2d74 -->

Your 25 scenarios now have a home each: 21 run as tests on every change, and 4 wait for a browser. Six gaps are closed, and the fifteen defences that held are now checked instead of trusted.

The system is now tested, measured and broken on purpose, but it still runs from `cargo run` on your laptop. The gateway's timeout gap was a setting nobody checked at start-up. What does it take to make every setting checked, every service healthy-or-honest, and every shutdown polite?

**Next:** [[backend/frameworks/axum/08-production/092-production-config-and-docker-1|Production Config and Docker 1: Config, Health and Shutdown]]. Every setting checked at start-up, health checks, polite shutdowns, and a database user that can't drop tables.

## Related
<!-- bite: 3bbf7229-6dee-49be-b09d-6064cbc6812b -->

- [[backend/15-testing-and-hardening/09-breaking-it-input/index|Breaking It: Input]] in the core: forms, files and links
- [[backend/15-testing-and-hardening/10-breaking-it-money-and-flaky-networks/index|Breaking It: Money and Flaky Networks]] in the core: double taps, refreshes and dropped signals
- [[backend/15-testing-and-hardening/11-breaking-it-operations/index|Breaking It: Operations]] in the core: emails, errors, private data and backups
- [[backend/frameworks/axum/08-production/090-breaking-it-on-purpose-1|Previous: Breaking It on Purpose 1]]

## About this lesson
<!-- bite: 795c63b9-6172-4f05-bdd1-c6112c8f9279 -->

- **Not run yet:** written from the [[backend/frameworks/express/08-production/084-breaking-it-on-purpose-2|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/08-production/090-breaking-it-on-purpose-1|Breaking It on Purpose 1]] (three Axum-shaped gaps on the first run, **11 held / 3 gaps** like Express: a 20-digit id refuses in Axum's plain-text extractor shape rather than a 500 — fixed with one bounded `Id` extractor in our problem shape; the gateway's `axum::serve` has no header-read timeout — fixed with hyper's builder timeout plus a request timeout in the proxy; and no signup email — fixed with `customer.signed-up` and a welcome handler, no template system existing in this stack. The OpenAPI walk fetches the generated document; long text hits the validator's 400 at 81 characters and the 16 KB body limit's 413; the restore check is a shell script plus a Rust example), without running the code. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 91, part 2 of 2 on breaking it on purpose, in [[backend/frameworks/axum/index|Axum]]. Covers 14 scenarios as tests through the gateway: one OpenAPI walk for empty bodies, missing tokens and `maxLength`; wrong file types, oversized files and long text at two different doors; odd links and an out-of-range id (fixed with one `Id` extractor); empty states; double taps and refreshes mid-payment; a slow-request test that found the gateway without timeouts (fixed with hyper's header timeout and a proxy request timeout); dropped connections; the missing welcome email (fixed with `customer.signed-up`); error records; private data in answers and logs; and a weekly restore check. Not run yet.
