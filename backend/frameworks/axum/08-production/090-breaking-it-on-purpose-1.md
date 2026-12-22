---
id: 11bd63ea-9a45-4718-a42e-7beecfb69b76
---

# Breaking It on Purpose 1: Accounts and Sessions

**Breaking it on purpose means doing, deliberately and in a test, the strange things real people do: tapping twice, guessing, coming back tomorrow, pressing Back after logging out.**

## Before you start
<!-- bite: 41cdba52-6476-448f-af11-50d811f2a36d -->

You should have authentication from [[backend/frameworks/axum/04-who-can-do-what/032-authentication-3|Authentication 3]], the login limit from [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]], the HTTP tests from [[backend/frameworks/axum/04-who-can-do-what/040-testing-2|Testing 2]], the generated OpenAPI document from [[backend/frameworks/axum/03-designing-the-api-properly/029-api-docs-2|API Docs 2]], and the notifications service from [[backend/frameworks/axum/07-more-than-one-service/071-splitting-out-a-microservice-4|Splitting Out a Microservice 4]].

The ideas are taught in the core's [[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index|Breaking It: Accounts 1]] and [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index|Breaking It: Accounts 2]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Turn a list of "strange things users do" into a suite of tests that run against the whole system.
2. Limit password guessing per account, without telling anyone which emails have accounts.
3. Build password reset links that are capped, replaced, short-lived, used once, and never stored or sent as events.
4. Make logout, a password change and account deletion end access at once, not 15 minutes later.

## What breaking it on purpose means
<!-- bite: a53179c9-ab68-40d2-af54-a6e437471e4d -->

Ada signs up twice on a slow bus, once as `Ada@gmail.com` and once as `ada@gmail.com`. Bayo forgets his password, asks for three reset links, and clicks the first one tomorrow. Kemi logs out on the shop tablet, and the next person presses Back. Mama Put has been tested the way its builders use it. What happens when customers use it the way customers do? **Each one either finds a defence that holds, which the test then keeps holding, or a gap, which gets fixed before a customer finds it.**

At the start of this subject you listed 25 things to test, in your own words. Four of them need a real browser (a small phone, keyboard only, images off, other browsers); those are taught in the frontend subject's [[frontend/07-practices/05-the-four-ui-checks-1|The Four UI Checks 1]]. The other 21 are the server's job, and these two lessons make each one a test.

## Where we stopped
<!-- bite: e6db06e4-a5e0-459a-a677-1935db0119cf -->

The chaos experiments tested the machinery: slow databases, hanging caches. These lessons test the **people** side. Here's where the 25 scenarios go:

![The 25 scenarios: 7 about accounts and sessions in Breaking It 1, 14 about input, money, networks and operations in Breaking It 2, and 4 that need a browser, taught in the frontend subject](../../../images/ax-scenario-map.svg)

Going through this lesson's seven before writing a line shows three gaps: Mama Put **has no password reset** at all, logging out **doesn't end the access token** (it keeps working for up to 15 minutes), and there's **no way to delete an account**.

## Think of it like this
<!-- bite: d800a7e8-6a10-4fa8-b24f-480be21c2f19 -->

A new security guard at a bank is trained on what should happen. A good trainer also sends in an actor who tries the side door, says "I'm Mr Okafor, I forgot my card", and comes back after closing time. Not to embarrass the guard, but so the first person to try it isn't a real thief.

Each scenario in this lesson is that actor, written as a test, and it comes back every time the code changes.

**Where the picture stops working.** An actor tries each trick once. A test can try it ten times at the same instant, which is how the double-signup bug is actually found.

## Terms used in this lesson
<!-- bite: afcccf3a-e158-448d-a484-5534eae8cf35 -->

1. **Scenario test**: This is a test that does one strange real-world thing against the running system, through the gateway, and checks the outcome a customer would see.
2. **Account enumeration**: This is finding out which emails have accounts, from differences in answers or timings. It turns a list of emails into a list of targets.
3. **Reset token**: This is the random secret in a password reset link. Whoever holds it can set the password, so it's treated like a password.
4. **Token version**: This is a number on each user that goes up whenever all their sessions should end. Access tokens carry the number they were made with.
5. **Anonymise**: This means removing everything that identifies a person from a record, while keeping the record (an order, a ledger entry) for the business.

## Step 1: a home for the scenarios
<!-- bite: d0db4a2a-5d41-44cc-b37d-162480a0015e -->

A new test binary, `tests/scenarios/`, with Cargo's own test runner. It runs against the **whole running system** through the gateway, like the load tests, with its own fresh database (the scenario Compose stack from Load Testing 1, pointed at a scratch database):

```rust
// tests/scenarios/client.rs
static NEXT: AtomicUsize = AtomicUsize::new(0);

pub fn base() -> String {
    std::env::var("SCENARIO_BASE_URL").unwrap_or_else(|_| "http://127.0.0.1:8080".into())
}

/// A fresh customer nobody else's test can touch, with a token pair from a real login.
pub async fn new_customer(client: &reqwest::Client, name: &str) -> Customer {
    let n = NEXT.fetch_add(1, Ordering::SeqCst);
    let email = format!("ada-{}-{n}@mamaput.test", std::process::id());
    let password = format!("jollof-is-life-{n}");
    signup(client, &email, &password, name).await.expect_status(201).await;
    let tokens = login(client, &email, &password).await.expect_status(200).await;
    let me = get(client, "/v2/auth/me", Some(&tokens.access_token)).await;
    Customer { email, password, user_id: me["data"]["id"].as_i64().unwrap(), ..tokens }
}
```

Every test uses a new customer, so tests never depend on each other or on order. Every test is **named in your words**, so the report reads like the list:

```rust
#[tokio::test]
async fn sign_up_with_an_email_that_is_already_registered() { /* ... */ }
```

To read the messages the system sends, the scenario environment gives notifications a `file` provider (next to Splitting Out a Microservice 4's console providers): when `PROVIDER_MODE=file`, its `Mailer` appends each message as one JSON line (`to`, `subject`, `text`) to `MESSAGES_FILE` instead of logging it. `messages_to(email)` in the test reads that file and filters by recipient, like the load tests read Prometheus: an observation point, not a back door (the file is the mailbox, and only the scenario stack is pointed at it).

## Step 2: signing up twice
<!-- bite: 1600273d-76c4-4f74-bcce-9bf389f497d8 -->

Scenario: **sign up with an email that is already registered**. The strange version is ten taps at once, in different cases:

```rust
#[tokio::test]
async fn sign_up_with_an_email_that_is_already_registered() {
    let client = reqwest::Client::new();
    let n = NEXT.fetch_add(1, Ordering::SeqCst);
    let email = format!("bayo-{}-{n}@mamaput.test", std::process::id());
    let tries = (0..10).map(|i| {
        let email = if i % 2 == 1 { email.to_uppercase() } else { email.clone() };
        signup(&client, &email, "a-long-password-1", "Bayo")
    });
    let mut statuses: Vec<u16> = futures::future::join_all(tries).await
        .into_iter().map(|r| r.status().as_u16()).collect();
    statuses.sort_unstable();
    assert_eq!(statuses, [201, 409, 409, 409, 409, 409, 409, 409, 409, 409]);
}
```

This one **passes** on the first run. [[backend/frameworks/axum/04-who-can-do-what/030-authentication-1|Authentication 1]] put the unique index on `lower(email)`, and mapped Postgres's `23505` to the same `409 email-taken`, so ten racing signups make exactly one account. A passing scenario is still worth keeping: the day someone "simplifies" the index to plain `email`, this test fails.

## Step 3: guessing a password
<!-- bite: c5d7ac5d-e888-4276-a6b4-f7dbeba1abf5 -->

Scenario: **enter an incorrect password multiple times**. [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]]' limit allows a burst of 10 failed logins per **address**, refilling one every 6 seconds. That stops one phone guessing. It doesn't stop a guesser using a thousand addresses against Ada's one account.

So a second limit is counted per **email**, in the auth service, in the Redis the cache already uses:

```rust
// in AuthService::log_in, before verifying anything:
let key = format!("login-fail:{}", email.to_lowercase());
let fails: i64 = redis_get(&self.cache, &key).await;
if fails >= 10 {
    return Err(AuthError::TooManyAttempts); // 429, "Too many attempts. Try again later or reset your password."
}
let user = self.store.find_by_email(email).await?;
let ok = password::verify(user.as_ref().map(|u| u.password_hash.as_str()).unwrap_or(DUMMY_HASH), password).await;
if !ok {
    redis_incr_expire(&self.cache, &key, 3600).await;   // counted for ANY email, account or not
    return Err(AuthError::InvalidCredentials);
}
redis_del(&self.cache, &key).await;
```

The careful part is that the count is kept for **any** email, whether or not it has an account. An attacker who sends 11 wrong guesses for `nobody@x.com` gets the same `429` as for Ada's real email, so the limit can't be used to find out which emails are customers — and the dummy-hash verify from [[backend/frameworks/axum/04-who-can-do-what/031-authentication-2|Authentication 2]] keeps the timings the same too.

It does mean someone could lock Ada out for an hour on purpose. Two things keep that small: the lock lasts an hour at most, and a password reset (step 4) still works and clears the count.

The scenario test runs with the per-address limit raised (the scenario environment's settings, written in `load/README.md`'s scenario section), so it can reach the per-account one:

```rust
#[tokio::test]
async fn enter_an_incorrect_password_multiple_times() {
    let client = reqwest::Client::new();
    let ada = new_customer(&client, "Ada").await;
    for _ in 0..10 { login(&client, &ada.email, "wrong").await.expect_status(401).await; }
    login(&client, &ada.email, &ada.password).await.expect_status(429).await; // even the right one, for now
    let stranger = format!("nobody-{}@mamaput.test", std::process::id());
    for _ in 0..10 { login(&client, &stranger, "wrong").await.expect_status(401).await; }
    login(&client, &stranger, "wrong").await.expect_status(429).await;        // same as a real account
}
```

## Step 4: password reset links
<!-- bite: ba90d088-1dd3-49a0-8fad-04651485733f -->

Scenarios: **ask for several password-reset links**, and **open an expired reset link**. First they need a reset. The rules, written before the code:

1. **Asking always gets the same answer**: `202`, "If an account exists for that email, we've sent a link." Whether or not it does.
2. **A link works once**, and **for 30 minutes**.
3. **A new link replaces older unused ones.** Only the newest works.
4. **At most 3 links an hour per account**; a fourth request gets the same `202` and sends nothing.
5. **Using a link ends every session** (step 8), and clears the login count from step 3.

![Ada asks for reset links at 12:00, 12:05, 12:10 and 12:15: the 12:00 link clicked at 12:12 is replaced; the 12:10 link works at 12:20 and has expired at 12:45; the fourth request in an hour gets the same answer but sends nothing](../../../images/ax-reset-rules.svg)

`migrations/0017h_password_resets.sql`:

```sql
CREATE TABLE password_resets (
  id          uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id     bigint      NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  token_hash  text        UNIQUE,                 -- set when the link is made, never the token itself
  expires_at  timestamptz NOT NULL,
  used_at     timestamptz,
  voided_at   timestamptz,                        -- replaced by a newer request
  created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX password_resets_user_idx ON password_resets (user_id, created_at);
```

**Asking** (`POST /v2/auth/password-reset`) does the same thing for every email: it queues a [[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-1|Background Jobs 1]] job with the email, and answers `202`. The job looks the email up. For no account, it stops. For an account, in one transaction: count this hour's requests (3 or more: stop), void the older unused rows, insert a new row expiring in 30 minutes, and write the event `password.reset-requested` with **the row's id and the customer's id only** to the outbox (a new `PasswordResetRequestedV1` in `contracts`). The route's own work is identical either way, so its timing gives nothing away.

## Step 5: why the token never travels in an event
<!-- bite: aedcfb60-67ee-4e61-ab5d-3b8bd62c2b32 -->

The obvious design puts the link in the event, and notifications sends it. Don't. [[backend/frameworks/axum/07-more-than-one-service/069-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]' outbox keeps events, [[backend/frameworks/axum/07-more-than-one-service/081-cqrs-2|CQRS 2]] keeps them **90 days** as history for replays, and JetStream keeps them in its stream for 7 days. A reset token in an event is a working password sitting in three places for three months.

So the token is made at the last possible moment, by the API, for the one service that needs it:

1. Notifications handles `password.reset-requested` like any event: it asks the API for the customer's email (its existing `GetContact` call), and calls a **new gRPC method**, `IssueResetLink(resetId)`, with a service token carrying a new scope, `accounts:issue-reset-link` (a constant in `contracts::service_token`, and a `RULES` entry for the method, the [[backend/frameworks/axum/07-more-than-one-service/076-calling-services-safely-3|Calling Other Services Safely 3]] pattern).
2. The API makes 32 random bytes (`getrandom`, base64url-encoded), stores only their SHA-256 hash in `token_hash`, and returns the link: `{public_url}/reset#token=…`. If the row is used, voided or expired, it returns `FAILED_PRECONDITION` and nothing is sent.
3. Notifications fills its message with the link and sends it. `sent_notifications` records the event id and kind, never the rendered body.

If the send fails and the event is retried, the retry calls `IssueResetLink` again, which makes a new token and overwrites the hash. Only the link actually delivered works. The token after `#` is the **fragment**: browsers never send it to any server, so it can't end up in a proxy's or Caddy's logs.

**Using** the link (`POST /v2/auth/password-reset/confirm` with the token and the new password) runs in one transaction: find the row by hash, `FOR UPDATE`, unused, not voided, not expired. If not, answer `400 reset-link-invalid`, the same answer for every reason. If so: mark it used, set the new password hash (through the blocking pool, as always), end every session (step 8), and delete the login count.

## Step 6: the reset scenarios
<!-- bite: a598f241-b5f7-474f-8942-c4397080354a -->

```rust
#[tokio::test]
async fn ask_for_several_password_reset_links() {
    let client = reqwest::Client::new();
    let bayo = new_customer(&client, "Bayo").await;
    for _ in 0..4 { request_reset(&client, &bayo.email).await.expect_status(202).await; }
    let links = messages_to(&bayo.email, "password reset", 3).await;   // waits for delivery
    assert_eq!(links.len(), 3);                                          // the 4th sent nothing
    confirm_reset(&client, token_of(&links[0]), "new-password-123").await.expect_status(400); // replaced
    confirm_reset(&client, token_of(&links[2]), "new-password-123").await.expect_status(204);
    confirm_reset(&client, token_of(&links[2]), "another-password-1").await.expect_status(400); // used once
}

#[tokio::test]
async fn open_an_expired_reset_link() {
    let client = reqwest::Client::new();
    let ada = new_customer(&client, "Ada").await;
    request_reset(&client, &ada.email).await;
    let [link] = messages_to(&ada.email, "password reset", 1).await;
    expire_resets(&ada.user_id).await;   // straight in SQL, in the test's own scratch database
    confirm_reset(&client, token_of(link), "new-password-123").await.expect_status(400);
}
```

The expired test doesn't wait 30 minutes: it moves the row's expiry into the past with SQL. Arranging state directly is fine in a test; the thing being tested, the confirm route, runs exactly as it would for Ada.

## Step 7: sessions that end when they should
<!-- bite: a6938a1d-8f19-425c-9ae9-4492bb1a08c3 -->

Scenarios: **access protected pages while signed out**, **log out, then return using the back button**, and **confirm access is revoked after logout or account deletion**.

**Signed out.** One test walks the generated `/v2/openapi.json` from [[backend/frameworks/axum/03-designing-the-api-properly/029-api-docs-2|API Docs 2]] (fetched from the running API, since Axum's document is generated, not committed). Every operation marked with `security` is called with no token, and must answer `401`; every staff operation is called with a customer's token, and must answer `403`. When someone adds a route and forgets its `AuthUser` extractor, or documents it wrongly, this test names it. (Breaking It 2 adds empty-body and `maxLength` checks to the same walk.)

**The back button.** Pages are the frontend's job, but the API decides whether a phone or browser may keep a copy of a private answer. A small middleware on the v2 router adds `Cache-Control: no-store` to every response to a request carrying an `Authorization` header. The scenario checks the header on `/v2/auth/me` and `/v2/orders`.

**The token that outlives logout.** [[backend/frameworks/axum/04-who-can-do-what/031-authentication-2|Authentication 2]]' logout revokes the refresh tokens, but the access token is signed and checked without the database — the `AuthUser` extractor deliberately needs no database trip ([[backend/frameworks/axum/04-who-can-do-what/032-authentication-3|Authentication 3]]) — so it works until it expires, up to 15 minutes. Authorization 2 accepted that for role changes. For "log out", "I changed my password because someone has it", and "delete my account", 15 minutes is too long.

## Seeing a session end
<!-- bite: 1e4e2d62-976c-46b6-a540-d756053d119e -->

The token version, and what it changes about a copied token.

![Ada logs in at 11:58 and gets an access token with token version 3 that lives until 12:13; she logs out at 12:00, which bumps her version to 4; without a check the copied token works for 13 more minutes; with the version check it is refused at once, and a new login gets version 4](../../../images/ax-session-end.svg)

## Step 8: the token version
<!-- bite: 5a542ba7-bbef-40c1-8e4f-c4f28daa7fbc -->

`migrations/0017i_token_version.sql` adds `users.token_version integer NOT NULL DEFAULT 1` and `users.deleted_at timestamptz`. Then:

1. **Access tokens carry it**: the `Claims` struct gains `tv: i32` (older tokens deserialize it as 0 by `#[serde(default)]`, which mismatches a user at 1 — so pre-upgrade access tokens are refused once, and their refresh works and mints the current version).
2. **Logout, a password reset, a password change, a role change and deletion** all bump it: `UPDATE users SET token_version = token_version + 1 … RETURNING token_version` in their transaction, and after commit, `SET tv:<userId> <new version> EX 900` in the cache Redis.
3. **The `AuthUser` extractor checks it**: after the signature verifies, read `tv:<userId>` from Redis; on a miss, read the user's row (the extractor's state has the stores) and cache it for 15 minutes. If the token's `tv` isn't the current one, answer `401 session-ended`.
4. **The gateway checks it too**, in `require_login`, with the same Redis read. On a miss it lets the request through, and the API's own check decides — the gateway is the early refusal, never the only lock.

That's one Redis read per logged-in request: the price of being able to end a session at once. A signed token that needs no lookup can't be taken back; a token that can be taken back needs a lookup. Mama Put pays a fraction of a millisecond for it.

## Step 9: deleting an account
<!-- bite: f1e7a27e-b3e9-40b1-a17d-165ccd7d4a34 -->

`DELETE /v2/me`, with the current password in the body (so a phone left unlocked can't delete someone), in one transaction:

1. **Anonymise the user**: email becomes `deleted-<id>@deleted.invalid`, name `Deleted customer`, password hash `!` (which no password matches), phone cleared, `deleted_at = now()`.
2. **End everything**: revoke the refresh tokens, bump `token_version`, void any reset links.
3. **Keep the orders and the ledger.** [[backend/frameworks/axum/05-what-real-products-need/047-payments-and-webhooks-4|Payments and Webhooks 4]]' ledger must still balance, and Paystack's records still name those payments. They keep the user id, which now points at nobody.
4. **Tell the others**: the outbox event `customer.deleted` (a new `CustomerDeletedV1` in `contracts`), which notifications handles by deleting the customer's preferences row.

Nigeria's data protection law gives customers the right to have their personal data erased; this is what that means for Mama Put. And because the email is replaced, the same person can sign up again later with a fresh account.

```rust
#[tokio::test]
async fn confirm_access_is_revoked_after_logout_or_account_deletion() {
    let client = reqwest::Client::new();
    let ada = new_customer(&client, "Ada").await;
    logout(&client, &ada).await.expect_status(204).await;
    get(&client, "/v2/auth/me", Some(&ada.access_token)).await.expect_problem(401, "session-ended").await;

    let bayo = new_customer(&client, "Bayo").await;
    delete_me(&client, &bayo, &bayo.password).await.expect_status(204).await;
    get(&client, "/v2/orders", Some(&bayo.access_token)).await.expect_problem(401, "session-ended").await;
    login(&client, &bayo.email, &bayo.password).await.expect_status(401).await;
}
```

## The Rust in this lesson
<!-- bite: 0ad01157-3924-4d06-a809-e0aa519465ce -->

1. **`futures::future::join_all` of request futures**: the ten signups are ten futures created first and driven together, so they truly race; awaiting them one by one in a loop would serialize the "race" and prove nothing.
2. **Integration tests as a folder**, `tests/scenarios/main.rs` with `mod client; mod accounts;`: each module is a group of `#[tokio::test]`s in one test binary, sharing the helpers without a library crate of their own.
3. **`getrandom` for token bytes + `base64` URL_SAFE_NO_PAD**: 32 random bytes written with letters, digits, `-` and `_`, safe in a URL fragment without escaping — the same encoding the JWKS route uses for `x`/`y`.
4. **`#[serde(default)]` on a new claim**: a token minted before `tv` existed deserializes with `0` instead of failing to parse, and then fails the version check cleanly as `session-ended` rather than as a malformed token.
5. **A `match` arm for `PoolTimedOut`-style mapping** belongs in the store, but the same shape appears here: `find_by_hash` returns the row, and the confirm handler decides used/voided/expired in one place, answering one code for all three.

## Your project so far
<!-- bite: fd129ed7-277e-4795-98a4-d2521780a501 -->

```text
mama-put/
├── tests/scenarios/                     ← NEW: the server scenarios, named in your words
│   ├── main.rs · client.rs              ← new_customer, expect helpers, messages_to from MESSAGES_FILE
│   ├── accounts.rs                      ← signups, guessing, reset links
│   └── sessions.rs                      ← signed out, no-store, logout and deletion end access
├── proto/mamaput/customers/v1/          ← IssueResetLink added to CustomersService
├── contracts/
│   ├── events.rs                        ← PasswordResetRequestedV1, CustomerDeletedV1 (ids only)
│   └── service_token.rs                 ← ISSUE_RESET_LINK scope
├── migrations/
│   ├── 0017h_password_resets.sql        ← NEW
│   └── 0017i_token_version.sql          ← NEW: users.token_version, users.deleted_at
├── src/
│   ├── auth/                            ← per-email login count, reset routes and job, tv in tokens and checked
│   ├── me.rs                            ← NEW: DELETE /v2/me
│   └── grpc/                            ← IssueResetLink handler (scope accounts:issue-reset-link)
├── gateway/src/login.rs                 ← checks tv:<userId> too (miss lets through; the API decides)
└── notifications/src/
    ├── providers.rs                     ← file provider for scenarios (PROVIDER_MODE=file)
    └── handlers.rs                      ← password-reset (asks GetContact + IssueResetLink), customer.deleted
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 41c0b5aa-6e9f-4bbe-ae6b-9ff63e8b1003 -->

1. **Different answers for real and unknown emails**, in words, status or time. Each difference tells an attacker who's a customer.
2. **Storing reset tokens, or sending them in events.** Store a hash; make the token at the last moment, for the one sender.
3. **Old reset links that still work.** A new request replaces them; using one ends them all.
4. **Calling logout done when the refresh token is gone.** The access token lives on unless something checks it.
5. **Deleting the orders with the account.** Money records stay, anonymised. Personal data goes.

## Check your understanding
<!-- bite: b1e27225-99b0-46d8-9422-75b90b72f914 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6e2a5128" -->
   Reset rules: at most 3 links an hour, a new one replaces older ones, each lives 30 minutes. Tunde asks at 09:00, 09:20 and 09:40. Which of these works?

   - [x] The 09:40 link, clicked at 10:05
   - [ ] The 09:00 link, clicked at 09:50
   - [ ] The 09:20 link, clicked at 09:45
   - [ ] The 09:40 link, clicked at 10:15

   <details><summary>Answer</summary>

   The 09:40 link at 10:05: it's the newest and 25 minutes old. The 09:00 and 09:20 links had been replaced by newer ones by the time they were clicked, and the 09:40 link at 10:15 is 35 minutes old, past its 30.

   </details>

2. <!-- q: open id="98526a17" -->
   Why does `POST /v2/auth/password-reset` answer `202` with the same message whether or not the email has an account, and why does it hand the work to a job instead of looking the email up itself?

   <details><summary>Answer</summary>

   A different answer would tell anyone which emails are customers (account enumeration). Doing the lookup in the route would also make the answer slightly slower for real accounts (the transaction and the outbox write), and that timing would leak the same thing. Queuing a job makes the route's work identical for every email.

   </details>

3. <!-- q: mcq id="220f3ce9" -->
   Chinedu's access token was made at 14:02 with `tv: 7` and expires at 14:17. At 14:05 he changes his password, so his version becomes 8. At 14:06 someone uses the old token. With Mama Put's check, what happens?

   - [x] `401 session-ended`, because the token says 7 and he's now at 8
   - [ ] It works until 14:17
   - [ ] It works until he logs in again
   - [ ] `403`, because the password changed

   <details><summary>Answer</summary>

   `401 session-ended`. The token's version doesn't match the current one. Without the check it would have worked until 14:17, 11 more minutes.

   </details>

4. <!-- q: open id="177d5d24" -->
   Why must the reset token never be written into the `password.reset-requested` event?

   <details><summary>Answer</summary>

   Events are kept: in the outbox (90 days of history for replays), in JetStream for 7 days, and anywhere a consumer logs them. A token there is a working password stored in several places for months. The event carries only the reset row's id; the API makes the token when notifications is about to send, and stores only its hash.

   </details>

5. <!-- q: mcq id="70b4a2b1" -->
   An attacker sends 11 wrong passwords for `someone@x.com`, which has no account. With Mama Put's per-email limit of 10 failures an hour, what does the 11th attempt get?

   - [x] `429`, exactly as a real account would
   - [ ] `401`, because the account doesn't exist
   - [ ] `404 account not found`
   - [ ] Nothing: unknown emails aren't counted

   <details><summary>Answer</summary>

   `429`. The count is kept for any email, real or not, so the answers are the same and the limit can't be used to find out which emails are customers.

   </details>

## Practice
<!-- bite: ab4435fb-a575-4dc5-8464-a2b20b4ed1db -->

1. Create `tests/scenarios/` with `new_customer`, the expect helpers and the notifications `file` provider.
2. Write the signup race and the guessing scenario, then the per-email count in the auth service.
3. Build password reset: `0017h`, the routes, the job, `IssueResetLink` with its scope. Then its two scenarios.
4. Add the token version (`0017i`, the claim, the check in the `AuthUser` extractor and the gateway), `no-store`, `DELETE /v2/me`, and the OpenAPI walk for signed-out access.

**Done when** `cargo test --test scenarios` runs all seven account scenarios against the running system and they pass; reading the message file shows reset links only for real accounts, never more than 3 an hour; grepping the outbox, the stream and every log for a token from a delivered link finds nothing; and a token copied before logout gets `401 session-ended` straight after.

## Before moving on
<!-- bite: 387b3d60-3698-4ad5-bbd7-7d2d92752dd0 -->

Seven of your scenarios are now tests, and three gaps are closed: Mama Put has safe reset links, sessions that end the moment they should, and a way to leave for good. The tests run against the whole system, so they keep holding when code changes.

The other fourteen are about what customers send and what networks do to it: every form empty, a 20 MB "photo", a novel pasted into the name field, a double tap on Pay, a refresh mid-payment, a bus going into an underpass. And a few the business relies on without looking: receipts, error records, private data, backups.

**Next:** [[backend/frameworks/axum/08-production/091-breaking-it-on-purpose-2|Breaking It on Purpose 2: Input, Money, Networks and Operations]]. The other fourteen, and one test file that checks every route at once.

## Related
<!-- bite: 85771cf1-0028-4cd0-9384-835d06ffbcce -->

- [[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index|Breaking It: Accounts 1]] in the core: signups, guesses and reset links in a lab
- [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index|Breaking It: Accounts 2]] in the core: sessions that should end
- [[backend/frameworks/axum/08-production/089-slos-and-chaos-2|Previous: SLOs and Chaos 2]]

## About this lesson
<!-- bite: 8e7a4f40-93c1-41ad-a573-7c905aebee47 -->

- **Not run yet:** written from the [[backend/frameworks/express/08-production/083-breaking-it-on-purpose-1|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/08-production/089-slos-and-chaos-2|SLOs and Chaos 2]] (scenarios are a Rust integration-test folder driving the gateway with reqwest, not a Node workspace; messages are read from notifications' new `file` provider; the signed-out walk fetches the generated `/v2/openapi.json` instead of a committed file; the per-email login count lives in the auth service over the existing cache Redis, beside Security 1's per-address limiter which it complements; reset tokens are made by `IssueResetLink` on the existing CustomersService with a new service-token scope, stored hashed, and delivered in the URL fragment; the token-version check sits in the `AuthUser` extractor with a Redis read and a database fallback, and also in the gateway), without running the code. Migrations `0017h`/`0017i` sit after `0017g` until the subject's migrations are renumbered together. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 90, part 1 of 2 on breaking it on purpose, in [[backend/frameworks/axum/index|Axum]]. Covers the 25 scenarios and where each is tested, a `tests/scenarios/` suite against the running system, the signup race, a per-email failed-login count that can't reveal accounts, password reset (rules, `password_resets`, a job so answers and timings match, tokens made by `IssueResetLink` only for the sender and stored hashed, the URL fragment), signed-out access checked from the OpenAPI document, `no-store`, a token version checked in the API and the gateway, and account deletion that anonymises and keeps the ledger. Not run yet.
