---
id: 81e7c881-c550-4704-9451-28454dd52002
---

# Breaking It on Purpose 1: Accounts and Sessions

**Breaking it on purpose means writing down, in a customer's or attacker's words, the things that must not happen, "sign up with an email that's already registered", "guess a password fifty times", "open an expired reset link", "keep using a token after logout", and turning each into an automated test run against the real app, forever.**

## Before you start
<!-- bite: ba464401-a74b-4f4b-9fee-639eb717914c -->

You should have auth from [[backend/frameworks/flask/04-who-can-do-what/027-authentication-3|Authentication 3]] and [[backend/frameworks/flask/04-who-can-do-what/029-authorization-2|Authorization 2]], notifications' templates from [[backend/frameworks/flask/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4]], and Testing 1–2's plain test-client scripts.

After this lesson you will be able to:

1. Write customer-worded scenarios as tests against the factory-built app through `app.test_client()`, with a file-mail channel to read what was sent.
2. Add a password reset that can't be used to enumerate accounts, leak tokens through events, or survive its own reuse.
3. End sessions at once, logout, password change, deletion, with a token version checked in the current-user hook that already re-reads the user row every request.

## What breaking it on purpose means
<!-- bite: a8ee6aa6-b017-4b92-a812-3f10045a76e8 -->

Reviews check that code does what we meant. Scenarios check that it survives what customers actually do. So how do we write down the ways accounts and sessions get abused, and make the system prove itself against each one, forever? Reviews miss seams. Scenarios test seams: places where two correct-looking components meet and the combination is wrong. They are also the only tests that read like the incident report will.

This is part 1 of 2. Here: accounts and sessions, duplicate signups, password guessing, reset links, signed-out access, logout, deletion. Part 2 covers input, money, networks and backups.

## Where we stopped
<!-- bite: 2a6d8f28-9406-4aa1-ba84-f0a7286a3c67 -->

Authentication 1–3 and Authorization 1–2 built and unit-tested the rules: unique emails, argon2, refresh rotation, the policy table, ownership hiding. Testing 2 added a route-protection audit and contract tests. All of that is *our* view of the system. None of it has yet been attacked the way Ada's phone and a stranger's script will attack it, especially where services meet: the auth service, notifications' templates, the gateway, and the event stream.

## Think of it like this
<!-- bite: ba5e39cb-ce61-444d-bb79-fbadf92c4fd1 -->

Mama doesn't only recipe-check her jollof. Once a month she sends a friend in as a mystery customer who orders the wrong thing, asks for a refund, pays in exact change, tries to pay twice, and complains the rice is cold. The friend's report reads like a customer's Friday night, because it is one.

**Where the picture stops working.** A mystery customer visits once. Scenario tests visit every deploy, in parallel, with timestamps. The report that matters isn't "did it pass today" but "it has passed 400 times since March, including the week someone refactored the auth service".

## Terms used in this lesson
<!-- bite: 2b58adf8-1e03-42d0-af27-41de5a71bf7e -->

1. **Scenario**: This is a test written as a customer's story: setup through the real API, then an action a person or attacker would take, then assertions on status, bodies and side effects (emails sent, rows changed).
2. **Enumeration**: This is learning whether an account exists from how the system responds (different messages, different timings), free reconnaissance for attackers.
3. **Token version**: This is a per-user integer stamped into every access token; bumping it instantly revokes all outstanding tokens for that user, which a stateless JWT otherwise cannot do. In this subject the current-user hook already loads the user row per request, so the check costs no extra lookup.
4. **File mail channel**: This is a development email channel that appends each rendered message as a JSON line to a file, so tests can read what the system sent.

## Step 1: a home for the scenarios, Flask-shaped
<!-- bite: a2334a16-6013-470c-9d54-066f42d63be1 -->

A new folder, `scenarios/`, in this subject's established style from Testing 1: plain Python scripts with asserts, no pytest, driving the **factory-built app through `app.test_client()`** with fake services injected by `create_app(...)`. That is a deliberate, stated difference from the sibling subjects, who run scenarios against a live system through their gateway. Flask's whole testing story since batch 1 is the test client and factory injection (`create_app(menu_service=fake)` generalised), and it covers the seams that matter here (hooks, decorators, services, the fake-backed repositories, the file-mail channel) in-process, fast, with no ports to collide. What it does not cover, honestly: real sockets and the gateway's proxying. Those seams belong to the live checks queued in About this lesson, and API Gateway's own scratch walks already exercised the gateway factory; the scenarios below attack the app's logic, which is where accounts and sessions actually break.

```python
# scenarios/lib/client.py
import re
import uuid

BASE = "/v2"  # routes are unversioned in this subject where noted; helpers keep the real paths


def new_customer(client, name: str = "Ada") -> dict:
    email = f"ada-{uuid.uuid4()}@mamaput.test"
    password = "jollof-is-life-" + uuid.uuid4().hex[:8]
    r = client.post("/auth/signup", json={"email": email, "password": password, "name": name})
    assert r.status_code == 201, r.get_data(as_text=True)
    r = client.post("/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.get_data(as_text=True)
    tokens = r.get_json()["data"]
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {tokens['access_token']}"})
    return {
        "email": email, "password": password, "user_id": me.get_json()["data"]["id"],
        "token": tokens["access_token"], "refresh_token": tokens["refresh_token"],
    }
```

Every test uses a new customer, so tests never depend on each other or on order. Every scenario is **named in your words**, so the report reads like the list:

```python
def test_sign_up_with_an_email_that_is_already_registered(app):
    ...
```

To read the emails the system sends, notifications gains a `file` email channel (next to Splitting Out a Microservice 4's console channels) that appends each rendered message as one JSON line to `MESSAGES_FILE`. `messages_to(email, kind)` reads it back. In the test-client shape the file channel runs in-process, so a scenario that triggers an email can read the file immediately after the sender's `run_once()` has drained, no polling loop needed.

## Step 2: signing up twice
<!-- bite: 0448ccf2-007c-4d26-90fc-f864afd1ccad -->

Scenario: **sign up with an email that is already registered**. The strange version is ten taps at once, in different cases, each on its own test client (test clients are not thread-safe to share; one per thread is the Testing 2 race shape):

```python
def test_sign_up_with_an_email_that_is_already_registered(app):
    email = f"bayo-{uuid.uuid4()}@mamaput.test"
    codes = []

    def worker(em):
        r = app.test_client().post("/auth/signup", json={
            "email": em, "password": "a-long-password-1", "name": "Bayo"})
        codes.append(r.status_code)

    threads = [threading.Thread(target=worker, args=(email.upper() if i % 2 else email,))
               for i in range(10)]
    for t in threads: t.start()
    for t in threads: t.join()
    assert sorted(codes) == [201] + [409] * 9
```

This one **passes** on the first run, and the mechanism was scratch-verified with a fake store shaped exactly like the real one (one winner, nine identical conflicts, case-insensitive): Authentication 1 put the unique index on `lower(email)`, and mapped Postgres's `23505` to the same `409 email-taken`, so ten racing signups make exactly one account. A passing scenario is still worth keeping: the day someone "simplifies" the index to plain `email`, this test fails by name.

## Step 3: guessing a password, the guard this subject already has
<!-- bite: fa92b3f5-e5d0-4f6f-95b8-ca36141d8e64 -->

Scenario: **enter an incorrect password multiple times**. Here Flask differs from a sibling honestly: Security 1 already built the per-email guard this scenario needs. `LoginGuard` in `app/shared/rate_limits.py` keeps one token bucket per attempted email (capacity 5, refilling 5 per 900 seconds), checked *before* verifying and recorded only *after* a failure, successes spending nothing. Guesses spread across a thousand addresses still burn the one account's bucket, and because the bucket is keyed by the attempted email whether or not an account exists, the limit itself can't be used to learn which emails are customers. Authentication 2's dummy-hash verify keeps the timing identical for unknown emails too.

So this step adds no counter. It adds the scenario that pins the guard's semantics, in-process where the guard is deterministic:

```python
def test_enter_an_incorrect_password_multiple_times(app):
    ada = new_customer(app.test_client())
    client = app.test_client()
    for _ in range(5):
        assert login(client, ada["email"], "wrong").status_code == 401
    assert login(client, ada["email"], ada["password"]).status_code == 429   # even the right one, for now

    stranger = f"nobody-{uuid.uuid4()}@mamaput.test"
    for _ in range(5):
        login(client, stranger, "wrong")
    assert login(client, stranger, "wrong").status_code == 429        # same as a real account
```

The honest caveats, stated in the code and the lesson. First, the lockout is itself a small denial of service against one account, bounded here by continuous refill (a fresh token every 900 ÷ 5 = 180 seconds), and a password reset (Step 4) still works and clears the bucket. Second, the guard's origin: `LoginGuard` began in-process per worker (Security 1 stated so plainly), and Caching with Redis 2 gave it the shared Redis store, so the five-failure rule now holds fleet-wide. The scenario runs against one factory app, where both shapes agree; the fleet-wide property belongs to the queued live checks. Step 4 adds the one missing verb to the guard, clearing a bucket on reset:

```python
    def clear(self, email: str) -> None:
        with self._lock:
            self._buckets.pop(email.lower(), None)   # + the Redis delete in the shared store
```

## Step 4: password reset links
<!-- bite: f5355adb-3cc6-493e-a2bb-bf0464b9a1cf -->

Scenarios: **ask for several password-reset links**, and **open an expired reset link**. First they need a reset. The rules, written before the code:

1. **Asking always gets the same answer**: `202`, "If an account exists for that email, we've sent a link." Whether or not it does.
2. **A link works once**, and **for 30 minutes**.
3. **A new link replaces older unused ones.** Only the newest works.
4. **At most 3 links an hour per account**; a fourth request gets the same `202` and sends nothing.
5. **Using a link ends every session** (Step 8), and clears the login bucket from Step 3.

`migrations/028_password_resets.sql` (the API sequence continues after `027_kitchen_board_v2.sql`):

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

**Asking** (`POST /auth/password-reset`, documented once on the auth blueprint) does the same thing for every email: it enqueues a job (Background Jobs 1's Postgres queue, dedupe key `pwreset-<sha256(email)[:16]>`) carrying only the email, and answers `202`. The job looks the email up. For no account, it stops. For an account, in one transaction: count this hour's requests (3 or more: stop), void the older unused rows, insert a new row expiring in 30 minutes, and write the event `password.reset-requested` with **the row's id only** to the outbox. The route's own work is identical either way, so its timing gives nothing away.

## Step 5: why the token never travels in an event
<!-- bite: 812f94b2-0f32-46a6-a098-51b1e42dce4e -->

The obvious design puts the link in the event, and notifications sends it. Don't. Splitting Out a Microservice 2's outbox keeps events, CQRS 2 keeps them **90 days** as history for replays, and Redis Streams keeps them in its own memory. A reset token in an event is a working password sitting in three places for three months.

So the token is made at the last possible moment, by the API, for the one service that needs it:

1. Notifications handles `password.reset-requested` like any event: it plans a delivery with the template `password-reset` (category **urgent**, so Splitting Out a Microservice 4's quiet hours don't hold it until 07:00).
2. When the sender is about to send it, it calls a new gRPC method on the API, `IssueResetLink(resetId)`, with a service token carrying a new scope, `accounts:issue-reset-link` (Calling Safely 3's machinery: `SERVICE_SCOPES` gains the method row, and its completeness test counts it). The `.proto` gains the rpc and the stubs are regenerated with gRPC 1's `protoc` step, exactly as there.
3. The API makes 32 random bytes (`secrets.token_urlsafe(32)`), stores only their SHA-256 hash in `token_hash`, and returns the link: `https://mamaput.example/reset#token=…`. If the row is used, voided or expired, it returns `FAILED_PRECONDITION` and nothing is sent.
4. The sender fills the blank and sends. The `deliveries` row records the template and version, never the rendered body.

If the send fails and is retried, the retry calls `IssueResetLink` again, which makes a new token and overwrites the hash. Only the link actually delivered works. The token after `#` is the **fragment**: browsers never send it to any server, so it cannot end up in a proxy's logs.

**Using** the link (`POST /auth/password-reset/confirm` with the token and the new password) runs in one transaction: find the row by hash, `FOR UPDATE`, unused, not voided, not expired. If not, answer `400 reset-link-invalid`, the same answer for every reason, in this subject's door dialect. If so: mark it used, set the new password hash, end every session (Step 8), clear the login bucket, and delete the guard entry.

The two routes and `DELETE /auth/me` (Step 9) are documented once each on the auth blueprint, which is mounted once, unversioned, like orders: the contract pin moves **60 → 63**, each new operation named here so the count is derived, not remembered.

## Step 6: the reset scenarios
<!-- bite: be6b1dde-fd26-4f07-94d0-875ea0611e3d -->

```python
def test_ask_for_several_password_reset_links(app):
    client = app.test_client()
    bayo = new_customer(client, "Bayo")
    for _ in range(4):
        assert client.post("/auth/password-reset", json={"email": bayo["email"]}).status_code == 202
    drain_jobs_and_deliveries(app)                       # worker run_once() + sender run_once()
    links = messages_to(bayo["email"], "password-reset")
    assert len(links) == 3                                              # the 4th sent nothing
    assert confirm(client, token_of(links[0]), "new-password-123").status_code == 400   # replaced
    assert confirm(client, token_of(links[2]), "new-password-123").status_code == 204
    assert confirm(client, token_of(links[2]), "another-password-1").status_code == 400  # used once


def test_open_an_expired_reset_link(app):
    client = app.test_client()
    ada = new_customer(client)
    client.post("/auth/password-reset", json={"email": ada["email"]})
    drain_jobs_and_deliveries(app)
    link = messages_to(ada["email"], "password-reset")[0]
    expire_reset_for(app, ada["user_id"])                # UPDATE ... expires_at = now() - interval '1 second'
    assert confirm(client, token_of(link), "new-password-123").status_code == 400
```

The expired test doesn't wait 30 minutes: it moves the row's expiry into the past with SQL against the test database. Arranging state directly is fine in a test; the thing being tested, the confirm route, runs exactly as it would for Ada.

## Seeing the reset rules
<!-- bite: 308a731a-4626-4b45-955e-544a2e8853a6 -->

Ada asks for links at 12:00, 12:05, 12:10, 12:15, and which ones work, when.

![Ada asks for reset links at twelve, twelve oh five, twelve ten and twelve fifteen: the twelve link clicked at twelve twelve is replaced, the twelve ten link works at twelve twenty and has expired by twelve forty five, the fourth request in the hour gets the same accepted answer but sends nothing, and the token is only minted at send time and never stored in an event.](../../../images/fl11a-reset-rules.svg)

## Step 7: sessions that end when they should
<!-- bite: 3f1ed245-ae31-4f3f-a0ea-62053492e94d -->

Scenarios: **access protected pages while signed out**, **log out, then return using the back button**, and **confirm access is revoked after logout or account deletion**.

**Signed out.** One scenario walks the served spec (`/apispec_1.json` through the test client, the document API Docs 2 commits as `openapi/openapi.json`, pin now 63 after Step 5): every operation marked with `security` is called with no token, and must answer `401`; every staff operation is called with a customer's token, and must answer `403`. When someone adds a route and forgets `@login_required`, or documents it wrongly, this test names it. (This is Testing 2's route-protection audit, extended from the url-map wraps chain to the document a client would actually read.)

**The back button.** Pages are the frontend's job, but the API decides whether a phone or browser may keep a copy of a private answer: `Cache-Control: no-store` on every response for a logged-in request (Caching with Redis 2's no-store after-hook, covering auth-peeked requests). The scenario checks the header on `/auth/me` and `/orders`.

**The token that outlives logout.** Authentication 2's logout revokes the refresh tokens, but the access token is signed and checked without the database, so it works until it expires, up to 15 minutes. Authorization 2 accepted that for role changes. For "log out", "I changed my password because someone has it", and "delete my account", 15 minutes is too long.

## Seeing a session end
<!-- bite: 5fa56b6e-c9eb-429d-aaa6-2c6dbe7b1672 -->

The token version, and what it changes about a copied token.

![Ada logs in and her access token version three lives fifteen minutes; she logs out two minutes later which bumps her version to four; without a version check the copied token would work thirteen more minutes, and with the check in the current-user hook it is refused at once while a new login gets version four.](../../../images/fl11a-session-end.svg)

## Step 8: the token version, checked where the row is already loaded
<!-- bite: eb26af4e-02b5-4c05-918d-77621ed72070 -->

`migrations/029_token_version.sql` adds `users.token_version integer NOT NULL DEFAULT 1` and `users.deleted_at timestamptz`. Then:

1. **Access tokens carry it**: the minting helper adds `"tv": user.token_version` (Authentication 2's PyJWT minting, one more claim).
2. **Logout, a password reset, a password change, a role change and deletion** all run `UPDATE users SET token_version = token_version + 1` inside their transaction.
3. **`load_current_user` checks it** (Authentication 3's before-request hook): the hook already loads the user row on every request to re-read the role, so comparing the token's `tv` claim against that row's `token_version` costs no extra query and no cache. Mismatch answers `401 session-ended`. The chain's shape doesn't change: one more check inside the hook that already loads the user.

A pinned Flask difference, stated aloud: the sibling subjects cache the version in Redis and check it at the gateway too, because their current-user loading is claim-based and wants a cheap revocation read. Ours is already database-fresh per request (the instant-demotement trade Authentication 3 chose), so the revocation check rides along for free, and the gateway's stateless peek (API Gateway) deliberately does **not** check it: a peeked request still reaches the API hook, which is authoritative. One lookup we already pay, zero new caches to keep coherent.

That's the price of being able to end a session at once here: one integer comparison inside a hook that runs anyway. A signed token that needs no lookup can't be taken back; a token that can be taken back needs a lookup. Mama Put already makes the lookup.

## Step 9: deleting an account
<!-- bite: 110472d2-4109-4c32-8dc4-8587f7660823 -->

`DELETE /auth/me`, with the current password in the body (so a phone left unlocked can't delete someone), in one transaction:

1. **Anonymise the user**: email becomes `deleted-<id>@deleted.invalid`, name `Deleted customer`, password hash `!` (which no password matches), `deleted_at = now()`.
2. **End everything**: revoke the refresh tokens, bump `token_version`, void any reset links.
3. **Keep the orders and the ledger.** Payments and Webhooks 4's ledger must still balance, and Paystack's records still name those payments. They keep the user id, which now points at nobody.
4. **Tell the others**: the outbox event `customer.deleted`, which notifications handles by deleting the customer's contact preferences and planned messages.

Nigeria's data protection law gives customers the right to have their personal data erased; this is what that means for Mama Put. And because the email is replaced, the same person can sign up again later with a fresh account.

```python
def test_confirm_access_is_revoked_after_logout_or_account_deletion(app):
    client = app.test_client()
    ada = new_customer(client)
    assert client.post("/auth/logout", json={"refresh_token": ada["refresh_token"]},
                       headers=auth(ada)).status_code == 204
    assert client.get("/auth/me", headers=auth(ada)).status_code == 401

    bayo = new_customer(client, "Bayo")
    assert client.delete("/auth/me", json={"password": bayo["password"]},
                         headers=auth(bayo)).status_code == 204
    assert client.get("/orders", headers=auth(bayo)).status_code == 401
    assert client.post("/auth/login", json={"email": bayo["email"], "password": bayo["password"]}).status_code == 401
```

## The Python in this lesson
<!-- bite: 1bcfaeb5-ff86-4578-a10a-5c2b9fded653 -->

1. **One test client per thread**: Flask test clients are not safe to share across threads; Testing 2's race shape (separate clients, one app) is the pattern, and the ten-signup race above is its direct reuse.
2. **Timing-uniform auth failures**: dummy-hash verify for unknown emails (Authentication 2's pattern) plus identical answers, and `LoginGuard` buckets keyed by attempted email either way. Enumeration defence is behavioural, tested by comparing real-account vs stranger lockout outcomes.
3. **Job-carried reset requests**: the route does identical work for every email (enqueue + 202); the job does the lookup. Timing and response shape both refuse to distinguish "exists" from "doesn't".
4. **`secrets.token_urlsafe(32)` + SHA-256 at rest**: the token exists in plaintext only in the delivered link; the database holds its hash, the event holds only the row id, `IssueResetLink` mints at send time (retry ⇒ new token overwrites hash, only the delivered link works).
5. **`tv` claim checked in the loading hook**: one integer comparison inside `load_current_user`, which already reads the row for role freshness, turns stateless tokens revocable at zero extra queries.

## Your project so far
<!-- bite: acb1744d-93c9-49a3-b497-7f8c6c643b24 -->

```text
mama-put/
├── scenarios/                          ← NEW: plain test-client scenario scripts (no pytest)
│   ├── lib/client.py                   ← new_customer, login/confirm helpers, messages_to
│   └── accounts_scenarios.py           ← signup race, guessing, resets, signed-out walk, logout, deletion
├── api/
│   ├── migrations/
│   │   ├── 028_password_resets.sql     ← NEW: resets (hash only, voided/used/expiry)
│   │   └── 029_token_version.sql       ← NEW: users.token_version, users.deleted_at
│   └── app/
│       ├── auth/service.py             ← reset request/confirm; tv bump on logout/reset/change/delete
│       ├── auth/current_user.py        ← load_current_user checks tv claim against the loaded row
│       └── grpc/accounts_server.py     ← NEW: IssueResetLink (scope accounts:issue-reset-link)
└── notifications/
    └── app/channels/file.py            ← NEW: file mail channel (scenario runs; JSON lines)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 338722bd-5d13-4e63-a808-7692144aa986 -->

1. **Scenarios against hand-built fixtures instead of the factory app.** The seams (hooks, decorators, services, channels) are the subject. Drive `create_app` through the test client, fresh customer per test.
2. **Enumeration by response or timing.** Same 202, same 401 body, dummy-hash verify, guard buckets for strangers too. Any difference is reconnaissance.
3. **Tokens in events.** Outbox retention (90 days) + stream retention makes an event-carried token a three-month password. Mint at send time, hash at rest, fragment in the URL.
4. **Stateless tokens that can't be revoked.** Logout/password-change/deletion need the `tv` bump + hook check; without it, "revoked" is a polite fiction for 15 minutes.
5. **Deleting rows instead of anonymising.** Orders and the ledger must survive account deletion; the user row becomes nobody, relationships intact.

## Check your understanding
<!-- bite: 68bc4bec-b263-4dbd-9327-33871ec948ef -->

Try each one before you open the answer.

1. <!-- q: exact id="2c64b39c" answer="9" -->
   Ten simultaneous signups with one email (mixed case): how many `409` responses must there be for the scenario to pass?

   <details><summary>Answer</summary>

   9 (1 × 201 + 9 × 409). The `lower(email)` unique index admits exactly one winner; the other nine map `23505` to `409 email-taken` identically, case included.

   </details>

2. <!-- q: open id="c8df05db" -->
   An attacker locks Ada out by failing 5 logins against her email. What bounds the damage in this subject, and what is the honest caveat?

   <details><summary>Answer</summary>

   Security 1's per-email bucket refills continuously (5 tokens per 900 s, a fresh one every 180 s), successes spend nothing, and a password reset still works and clears the bucket. The caveat, stated aloud: per-email lockout is itself a small denial of service against one account, accepted because the alternative (no per-account limit) is unlimited guessing against Ada from many addresses, which is worse.

   </details>

3. <!-- q: exact id="e49f0a9c" answer="3" -->
   Ada requests reset links four times within the hour. How many links are actually sent, and what does the contract pin become in this lesson?

   <details><summary>Answer</summary>

   3 links sent (the fourth request still answers 202 but the job's hourly count stops it), and the pin moves 60 → 63: password-reset request, reset confirm, and DELETE /auth/me, each documented once (plus no other new documented routes).

   </details>

4. <!-- q: open id="7829d295" -->
   Why is the reset token minted by `IssueResetLink` at send time instead of being put in the `password.reset-requested` event?

   <details><summary>Answer</summary>

   Events are retained: outbox history for 90 days of replays, plus the stream. A token in an event is a working password in three stores for three months. Minting at send time means the token exists only in the delivered link (hash at rest, fragment in URL), and a retry re-mints so only the delivered link works.

   </details>

5. <!-- q: exact id="0f657431" answer="13" -->
   Ada logs in at 11:58 (token lives 15 minutes), logs out at 12:00. Without a token-version check, her copied token works for how many more minutes? Why is the check nearly free in this subject?

   <details><summary>Answer</summary>

   13 minutes (until 12:13). Nearly free because `load_current_user` already loads the user row on every request to re-read the role (Authentication 3's trade), so comparing the `tv` claim against that row adds no query and no cache.

   </details>

## Practice
<!-- bite: dcacf41f-3ff6-4579-889f-d804f9cd5086 -->

1. Stand up the scenario folder (factory apps with fakes, file-mail channel), and write the seven account/session scenarios.
2. Implement migrations 028–029, the reset job + `IssueResetLink`, the guard `clear`, and the `tv` check in the current-user hook.

**Done when** the signup race yields exactly [201, 409×9]; the guessing scenario locks real and stranger emails identically at 429; three reset links arrive (fourth silent), older ones are replaced, used/expired ones refused; signed-out and wrong-role walks over the served spec pass; and after logout and after deletion the old token answers `401 session-ended` everywhere in the app.

## Before moving on
<!-- bite: 393ff93c-dded-4351-a34b-96f7655a84fe -->

Accounts now survive their own abuse cases as executable stories: ten racing signups make one account, guessing locks out stranger and customer alike, reset links can't be enumerated or replayed, and sessions actually end when they should.

Part 2 turns the same weapon on the rest of the surface: every route from the OpenAPI document, files and long text, double taps, slow connections, error hygiene, private data, and whether a backup can actually be restored.

**Next:** [[backend/frameworks/flask/08-production/084-breaking-it-on-purpose-2|Breaking It on Purpose 2: Input, Money, Networks and Operations]]. Every route checked from the OpenAPI document, double taps, slow connections, and a restored backup.

## Related
<!-- bite: f2df7791-a80f-4152-a5fa-ab062e2c375b -->

- [[backend/frameworks/flask/08-production/082-slos-and-chaos-2|Previous: SLOs and Chaos 2]]
- [[backend/frameworks/flask/04-who-can-do-what/027-authentication-3|Authentication 3]] — the login/refresh machinery these scenarios attack
- [[backend/frameworks/flask/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out 4]] — the templates and deliveries the reset email rides on

## About this lesson
<!-- bite: 6f04a9d5-a596-4605-8b30-c19a767fc042 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/083-breaking-it-on-purpose-1|Breaking It on Purpose 1]] in Flask idiom, and not run as a whole. Adaptations pinned: scenarios are the subject's plain test-client scripts against factory-built apps (Testing 1's style, one client per thread) rather than the siblings' live-through-gateway runs, with the gateway/socket seam honestly queued; the per-email guessing guard **already exists** here (Security 1's `LoginGuard`, 5 per 900 s, shared via Caching with Redis 2), so this lesson pins its semantics and adds only a `clear` on reset, instead of inventing a new counter; password reset is job-carried (identical 202 either way) with the token minted only at send time by a scoped `IssueResetLink` sync gRPC method, never in the event, hash-only at rest, fragment-carried; sessions end via a `tv` claim checked in Authentication 3's DB-loading hook at zero extra queries (the gateway peek deliberately does not check it). Migrations `028_password_resets.sql`, `029_token_version.sql` continue the API sequence; documented routes move the pin **60 → 63**. Verified in scratch while writing: the ten-thread mixed-case signup race against a fake store with the real index semantics (1 × 201, 9 × 409). Live risks queued: `.proto` regeneration for `IssueResetLink` and its scope-completeness row, file-channel drain timing in-process, `tv` coherence across the bump transaction, and the signed-out walk against the full 63-operation spec.
- **Level:** Advanced. Lesson 83, part 1 of 2 on breaking it on purpose, in [[backend/frameworks/flask/index|Flask]]. Covers scenarios as customer-worded tests through the test client, duplicate-signup races, the existing per-email guessing guard with enumeration honesty, job-carried password resets with send-time token minting, signed-out spec walks, token-version session revocation in the current-user hook, and anonymising account deletion.
