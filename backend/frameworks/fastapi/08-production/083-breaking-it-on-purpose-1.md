---
id: 3e3a6c22-38d0-41bc-a4d3-a1bbc0e216ef
---

# Breaking It on Purpose 1: Accounts and Sessions

**Breaking it on purpose means writing down, in a customer's or attacker's words, the things that must not happen — "sign up with an email that's already registered", "guess a password fifty times", "open an expired reset link", "keep using a token after logout" — and turning each into an automated test run against the real system, forever.**

## Before you start
<!-- bite: 28b82c0b-25ed-4450-af9d-bc516b5039ba -->

You should have auth from [[backend/frameworks/fastapi/04-who-can-do-what/027-authentication-3|Authentication 3]] and [[backend/frameworks/fastapi/04-who-can-do-what/029-authorization-2|Authorization 2]], notifications' templates from [[backend/frameworks/fastapi/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4]], and Testing 1–2's plain async scripts.

After this lesson you will be able to:

1. Write customer-worded scenarios as tests against the running system (through the gateway), with a file-mail channel to read what was sent.
2. Add a password reset that can't be used to enumerate accounts, leak tokens through events, or survive its own reuse.
3. End sessions at once — logout, password change, deletion — with a token version checked in the `Depends` chain and at the gateway.

## What breaking it on purpose means
<!-- bite: 26a39a97-3411-4a36-8b13-e4049998027e -->

Reviews check that code does what we meant. Scenarios check that it survives what customers actually do. So how do we write down the ways accounts and sessions get abused — and make the system prove itself against each one, forever? Reviews miss seams. Scenarios test seams: places where two correct-looking components meet and the combination is wrong. They are also the only tests that read like the incident report will.

This is part 1 of 2. Here: accounts and sessions — duplicate signups, password guessing, reset links, signed-out access, logout, deletion. Part 2 covers input, money, networks and backups.

## Where we stopped
<!-- bite: 41888e01-6cd4-4df0-a65d-0f0cd82bf33d -->

Authentication 1–3 and Authorization 1–2 built and unit-tested the rules: unique emails, argon2, refresh rotation, the policy table, ownership hiding. Testing 2 added a route-protection audit and contract tests. All of that is *our* view of the system. None of it has yet been attacked the way Ada's phone and a stranger's script will attack it — especially where services meet: the auth service, notifications' templates, the gateway, and the event stream.

## Think of it like this
<!-- bite: 143f6c62-f257-4108-bcd9-d0933cc11c69 -->

Mama doesn't only recipe-check her jollof. Once a month she sends a friend in as a mystery customer who orders the wrong thing, asks for a refund, pays in exact change, tries to pay twice, and complains the rice is cold. The friend's report reads like a customer's Friday night, because it is one.

**Where the picture stops working.** A mystery customer visits once. Scenario tests visit every deploy, in parallel, with timestamps. The report that matters isn't "did it pass today" but "it has passed 400 times since March, including the week someone refactored the auth service".

## Terms used in this lesson
<!-- bite: cd2a7a98-339d-4177-922e-93a2539aae71 -->

1. **Scenario**: This is a test written as a customer's story — setup through the real API, then an action a person or attacker would take, then assertions on status, bodies and side effects (emails sent, rows changed).
2. **Enumeration**: This is learning whether an account exists from how the system responds (different messages, different timings) — free reconnaissance for attackers.
3. **Token version**: This is a per-user integer stamped into every access token; bumping it instantly revokes all outstanding tokens for that user, which a stateless JWT otherwise cannot do.
4. **File mail channel**: This is a development email channel that appends each rendered message as a JSON line to a file, so tests can read what the system sent.

## Step 1: a home for the scenarios
<!-- bite: 1df3a92b-bcdb-497a-b306-edaee07d7286 -->

A new workspace folder, `scenarios/`, in this subject's established style: plain async Python scripts (no pytest — Testing 1's choice, kept), run against the **whole running system** through the gateway, with its own fresh database (the `_test` naming guard from Testing 2 applies: refuse to run against anything not named `..._test`). No in-process app: the seam between gateway, API, notifications and Postgres is the thing under test.

```python
# scenarios/lib/client.py
import os

import httpx

BASE = os.environ.get("SCENARIO_BASE_URL", "http://localhost:8080")


async def new_customer(name: str = "Ada") -> dict:
    email = f"ada-{uuid.uuid4()}@mamaput.test"
    password = "jollof-is-life-" + uuid.uuid4().hex[:8]
    async with httpx.AsyncClient(base_url=BASE) as client:
        r = await client.post("/v2/auth/signup", json={"email": email, "password": password, "name": name})
        assert r.status_code == 201, r.text
        r = await client.post("/v2/auth/login", json={"email": email, "password": password})
        assert r.status_code == 200, r.text
        tokens = r.json()["data"]
        me = await client.get("/v2/auth/me", headers={"Authorization": f"Bearer {tokens['access_token']}"})
    return {
        "email": email, "password": password, "user_id": me.json()["data"]["id"],
        "token": tokens["access_token"], "refresh_token": tokens["refresh_token"],
    }
```

Every test uses a new customer, so tests never depend on each other or on order. Every scenario is **named in your words**, so the report reads like the list:

```python
async def test_sign_up_with_an_email_that_is_already_registered():
    ...
```

To read the emails the system sends, notifications gains a `file` email channel (next to Splitting Out 4's console channels) that appends each rendered message as one JSON line to `MESSAGES_FILE`. `messages_to(email, kind)` reads it back. The subject's existing file-mail shape from the scenario slot is kept: one JSON line per rendered message, produced only in the scenario environment.

## Step 2: signing up twice
<!-- bite: 966c9a5d-4d1a-49b8-9750-2b1107f76428 -->

Scenario: **sign up with an email that is already registered**. The strange version is ten taps at once, in different cases:

```python
async def test_sign_up_with_an_email_that_is_already_registered():
    email = f"bayo-{uuid.uuid4()}@mamaput.test"
    async with httpx.AsyncClient(base_url=BASE) as client:
        responses = await asyncio.gather(*[
            client.post("/v2/auth/signup", json={
                "email": email.upper() if i % 2 else email,
                "password": "a-long-password-1", "name": "Bayo"})
            for i in range(10)
        ])
    assert sorted(r.status_code for r in responses) == [201] + [409] * 9
```

This one **passes** on the first run. Authentication 1 put the unique index on `lower(email)`, and mapped Postgres's `23505` to the same `409 email-taken`, so ten racing signups make exactly one account. A passing scenario is still worth keeping: the day someone "simplifies" the index to plain `email`, this test fails.

## Step 3: guessing a password — per-email limit, honestly scoped
<!-- bite: 88ff3fc9-570c-40b3-b407-9bbb66d36b1b -->

Scenario: **enter an incorrect password multiple times**. Security 1's per-address login guard (now Redis-backed, Caching with Redis 2) allows 5 failures per **address** per 15 minutes. That stops one phone guessing. It doesn't stop a guesser using a thousand addresses against Ada's one account.

So a second limit is counted per **email**, in the auth service (`login-fail:<email>` key in the limits Redis, one-hour TTL, counted for *every* attempted email whether or not an account exists — so the limit itself can't be used to learn which emails are customers):

```python
key = f"login-fail:{email.lower()}"
fails = int(await redis.get(key) or 0)
if fails >= 10:
    raise too_many_attempts()                      # 429 "Too many attempts…"

user = await users.find_by_email(email)
ok = await hasher.verify(user.password_hash if user else DUMMY_HASH, password)   # same time either way
if not user or not ok:
    async with redis.pipeline() as pipe:
        await pipe.incr(key); await pipe.expire(key, 3600)
    raise bad_login()                              # 401, same body either way
await redis.delete(key)
```

The honest caveat, stated in the code and the lesson: the per-email lockout lets an attacker lock Ada out for an hour on purpose. Two things keep that small: the lock lasts an hour at most, and a password reset (Step 4) still works and clears the count. And a second honest caveat specific to this subject's history: the per-address guard from Security 1/030 is **in-process in its original form** — under the gateway with multiple API copies (Scaling Out 1), per-address counts diverge per copy, which is precisely why the per-email count lives in Redis and why this lesson says so out loud rather than inheriting the single-copy assumption silently. (The Redis-backed limiter from Caching 2 is the per-address fix at the gateway; the scenario environment raises both so the per-account path is reachable.)

The scenario test (per-address limits raised in the scenario environment, written in `scenarios/README.md`):

```python
async def test_enter_an_incorrect_password_multiple_times():
    ada = await new_customer()
    for _ in range(10):
        assert (await login(ada["email"], "wrong")).status_code == 401
    assert (await login(ada["email"], ada["password"])).status_code == 429   # even the right one, for now

    stranger = f"nobody-{uuid.uuid4()}@mamaput.test"
    for _ in range(10):
        await login(stranger, "wrong")
    assert (await login(stranger, "wrong")).status_code == 429        # same as a real account
```

## Step 4: password reset links
<!-- bite: 1058eb46-09cb-4a09-8938-0d0997a79654 -->

Scenarios: **ask for several password-reset links**, and **open an expired reset link**. First they need a reset. The rules, written before the code:

1. **Asking always gets the same answer**: `202`, "If an account exists for that email, we've sent a link." Whether or not it does.
2. **A link works once**, and **for 30 minutes**.
3. **A new link replaces older unused ones.** Only the newest works.
4. **At most 3 links an hour per account**; a fourth request gets the same `202` and sends nothing.
5. **Using a link ends every session** (Step 8), and clears the login count from Step 3.

`api/migrations/026_password_resets.sql` (the API sequence continues after `025_event_history.sql`):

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

**Asking** (`POST /v2/auth/password-reset`) does the same thing for every email: it enqueues a job (Background Jobs 1's queue — the subject's job machinery, with dedupe key `pwreset-<email-hash>`) carrying only the email, and answers `202`. The job looks the email up. For no account, it stops. For an account, in one transaction: count this hour's requests (3 or more: stop), void the older unused rows, insert a new row expiring in 30 minutes, and write the event `password.reset-requested` with **the row's id only** to the outbox. The route's own work is identical either way, so its timing gives nothing away.

## Step 5: why the token never travels in an event
<!-- bite: 9344d9af-a54a-427b-9b55-a45696a13cfb -->

The obvious design puts the link in the event, and notifications sends it. Don't. Splitting Out a Microservice 2's outbox keeps events, CQRS 2 keeps them **90 days** as history for replays, and Redis Streams keeps them in its own memory. A reset token in an event is a working password sitting in three places for three months.

So the token is made at the last possible moment, by the API, for the one service that needs it:

1. Notifications handles `password.reset-requested` like any event: it plans a delivery with the template `password-reset` (category **urgent**, so Splitting Out 4's quiet hours don't hold it until 07:00).
2. When the sender is about to send it, it calls a new gRPC method on the API, `IssueResetLink(resetId)`, with a service token carrying a new scope, `accounts:issue-reset-link` (Calling Safely 3's machinery — the completeness test gains the new method's row).
3. The API makes 32 random bytes (`secrets.token_urlsafe(32)`), stores only their SHA-256 hash in `token_hash`, and returns the link: `https://mamaput.example/reset#token=…`. If the row is used, voided or expired, it returns `FAILED_PRECONDITION` and nothing is sent.
4. The sender fills the blank and sends. The `deliveries` row records the template and version, never the rendered body.

If the send fails and is retried, the retry calls `IssueResetLink` again, which makes a new token and overwrites the hash. Only the link actually delivered works. The token after `#` is the **fragment**: browsers never send it to any server, so it can't end up in a proxy's or Caddy's logs.

**Using** the link (`POST /v2/auth/password-reset/confirm` with the token and the new password) runs in one transaction: find the row by hash, `FOR UPDATE`, unused, not voided, not expired. If not, answer `400 reset-link-invalid`, the same answer for every reason. If so: mark it used, set the new password hash, end every session (Step 8), and delete the login count.

## Step 6: the reset scenarios
<!-- bite: f2aee579-633f-477b-b4ab-bee1c58194a5 -->

```python
async def test_ask_for_several_password_reset_links():
    bayo = await new_customer("Bayo")
    for _ in range(4):
        assert (await client.post("/v2/auth/password-reset", json={"email": bayo["email"]})).status_code == 202
    links = await messages_to(bayo["email"], "password-reset", wait=3)
    assert len(links) == 3                                              # the 4th sent nothing
    assert (await confirm(token_of(links[0]), "new-password-123")).status_code == 400   # replaced
    assert (await confirm(token_of(links[2]), "new-password-123")).status_code == 204
    assert (await confirm(token_of(links[2]), "another-password-1")).status_code == 400  # used once


async def test_open_an_expired_reset_link():
    ada = await new_customer()
    await client.post("/v2/auth/password-reset", json={"email": ada["email"]})
    link = (await messages_to(ada["email"], "password-reset", wait=1))[0]
    await db.execute("UPDATE password_resets SET expires_at = now() - interval '1 second' WHERE user_id = $1", ada["user_id"])
    assert (await confirm(token_of(link), "new-password-123")).status_code == 400
```

The expired test doesn't wait 30 minutes: it moves the row's expiry into the past with SQL. Arranging state directly is fine in a test; the thing being tested, the confirm route, runs exactly as it would for Ada.

## Seeing the reset rules
<!-- bite: 482c87e3-c9d7-4be8-a1c2-c1758ed12c52 -->

Ada asks for links at 12:00, 12:05, 12:10, 12:15 — and which ones work, when.

![Ada asks for reset links at 12:00, 12:05, 12:10 and 12:15: the 12:00 link clicked at 12:12 is replaced; the 12:10 link works at 12:20 and has expired at 12:45; the fourth request in an hour gets the same 202 answer but sends nothing; the token itself is only ever minted at send time by IssueResetLink, never stored in an event](../../../images/fa-reset-rules.svg)

## Step 7: sessions that end when they should
<!-- bite: 693eb651-33fb-47d0-ba3e-0707d2c6fe4d -->

Scenarios: **access protected pages while signed out**, **log out, then return using the back button**, and **confirm access is revoked after logout or account deletion**.

**Signed out.** One scenario walks the committed `openapi.json` from API Docs (batch 4's document, pin now 122 and extended honestly as routes were added in batches 9–10). Every operation marked with `security` is called with no token, and must answer `401`; every staff operation is called with a customer's token, and must answer `403`. When someone adds a route and forgets `require_user`, or documents it wrongly, this test names it. (This is Testing 2's route-protection audit, now run against the *deployed-shaped* document through the gateway — the seams between gateway, mounts and services are part of what's tested.)

**The back button.** Pages are the frontend's job, but the API decides whether a phone or browser may keep a copy of a private answer: `Cache-Control: no-store` on every response for a logged-in request (batch 8's no-store middleware, now covering auth-peeked requests). The scenario checks the header on `/v2/auth/me` and `/v2/orders`.

**The token that outlives logout.** Authentication 2's logout revokes the refresh tokens, but the access token is signed and checked without the database, so it works until it expires, up to 15 minutes. Authorization 2 accepted that for role changes. For "log out", "I changed my password because someone has it", and "delete my account", 15 minutes is too long.

## Seeing a session end
<!-- bite: cb851ca0-d4ec-429e-8fef-250b66c85359 -->

The token version, and what it changes about a copied token.

![Ada logs in at 11:58 and gets an access token with token version 3 that lives until 12:13; she logs out at 12:00, which bumps her version to 4; without a check the copied token works for 13 more minutes (15 - 2); with the version check it is refused at once, and a new login gets version 4](../../../images/fa-session-end.svg)

## Step 8: the token version
<!-- bite: 159a103a-f721-432c-a676-d9395e2e7f26 -->

`api/migrations/027_token_version.sql` adds `users.token_version integer NOT NULL DEFAULT 1` and `users.deleted_at timestamptz`. Then:

1. **Access tokens carry it**: `jwt.encode({..., "tv": user.token_version}, ...)` (batch 5's PyJWT minting, one more claim).
2. **Logout, a password reset, a password change, a role change and deletion** all run `UPDATE users SET token_version = token_version + 1` in their transaction, and after commit set the cached copy: `SET tv:<userId> <new version> EX 900` in the limits Redis.
3. **`current_user` checks it** (batch 5's `Depends` chain): read `tv:<userId>` from Redis; on a miss, read the database and cache it for 15 minutes. If the token's `tv` claim isn't the current one, answer `401 session-ended`. The chain's shape doesn't change — one more check inside the dependency that already loads the user.
4. **The gateway checks it too**, in its `require_login` dependency (batch 10), with the same Redis read. On a miss it lets the request through, and the API's own check (which can read the database) decides.

That's one Redis read per logged-in request: the price of being able to end a session at once. A signed token that needs no lookup can't be taken back; a token that can be taken back needs a lookup. Mama Put pays a fraction of a millisecond for it.

## Step 9: deleting an account
<!-- bite: 2a2f71f2-6dc5-4c21-b922-07b613114a83 -->

`DELETE /v2/me`, with the current password in the body (so a phone left unlocked can't delete someone), in one transaction:

1. **Anonymise the user**: email becomes `deleted-<id>@deleted.invalid`, name `Deleted customer`, password hash `!` (which no password matches), `deleted_at = now()`.
2. **End everything**: revoke the refresh tokens, bump `token_version`, void any reset links.
3. **Keep the orders and the ledger.** Payments and Webhooks 4's ledger must still balance, and Paystack's records still name those payments. They keep the user id, which now points at nobody.
4. **Tell the others**: the outbox event `customer.deleted`, which notifications handles by deleting the customer's contact preferences and planned messages.

Nigeria's data protection law gives customers the right to have their personal data erased; this is what that means for Mama Put. And because the email is replaced, the same person can sign up again later with a fresh account.

```python
async def test_confirm_access_is_revoked_after_logout_or_account_deletion():
    ada = await new_customer()
    assert (await client.post("/v2/auth/logout", json={"refresh_token": ada["refresh_token"]},
                              headers=auth(ada))).status_code == 204
    assert (await client.get("/v2/auth/me", headers=auth(ada))).status_code == 401

    bayo = await new_customer("Bayo")
    assert (await client.delete("/v2/me", json={"password": bayo["password"]},
                                headers=auth(bayo))).status_code == 204
    assert (await client.get("/v2/orders", headers=auth(bayo))).status_code == 401
    assert (await client.post("/v2/auth/login", json={"email": bayo["email"], "password": bayo["password"]})).status_code == 401
```

## The Python in this lesson
<!-- bite: 64948999-d525-4acc-ad32-df367ae70d25 -->

1. **`asyncio.gather` of ten signups**: the race is the test. One `201` and nine `409`s (the `lower(email)` unique index + `23505` mapping) is the only acceptable outcome.
2. **Timing-uniform auth failures**: dummy-hash verify for unknown emails (batch 5's pattern) plus identical answers — enumeration defence is behavioural, tested by comparing real-account vs stranger lockout outcomes.
3. **Job-carried reset requests**: the route does identical work for every email (enqueue + 202); the job does the lookup. Timing and response shape both refuse to distinguish "exists" from "doesn't".
4. **`secrets.token_urlsafe(32)` + SHA-256 at rest**: the token exists in plaintext only in the delivered link; the database holds its hash, the event holds only the row id, `IssueResetLink` mints at send time (retry ⇒ new token overwrites hash, only the delivered link works).
5. **`tv` claim + Redis-cached version**: one integer comparison inside the existing `current_user` dependency turns stateless tokens revocable, at one cached read per request.

## Your project so far
<!-- bite: d29601e4-2cab-4851-8457-b0360d4b2f66 -->

```text
mama-put/
├── scenarios/                          ← NEW: plain async scenario scripts (no pytest), fresh customer per test
│   ├── lib/client.py                   ← new_customer, login helpers
│   └── accounts_scenarios.py           ← signup race, guessing, resets, signed-out walk, logout, deletion
├── api/
│   ├── migrations/
│   │   ├── 026_password_resets.sql     ← NEW: resets (hash only, voided/used/expiry)
│   │   └── 027_token_version.sql       ← NEW: users.token_version, users.deleted_at
│   └── app/
│       ├── auth/service.py             ← per-email fail counter; reset request/confirm; tv bump on logout/reset/change/delete
│       ├── auth/depends.py             ← current_user checks tv claim vs Redis-cached version
│       └── grpc/accounts_server.py     ← NEW: IssueResetLink (scope accounts:issue-reset-link)
└── notifications/
    └── app/channels/file.py            ← NEW: file mail channel (scenario environment; JSON lines)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: b0c3c9de-269c-444c-ba96-4766a8fffdfe -->

1. **Scenarios against the in-process app.** The seams (gateway, mounts, notifications) are the subject. Run them against the running system, fresh data per test.
2. **Enumeration by response or timing.** Same 202, same 401 body, dummy-hash verify, per-email counting for strangers too. Any difference is reconnaissance.
3. **Tokens in events.** Outbox retention (90 days) + stream retention makes an event-carried token a three-month password. Mint at send time, hash at rest, fragment in the URL.
4. **Stateless tokens that can't be revoked.** Logout/password-change/deletion need the `tv` bump + check; without it, "revoked" is a polite fiction for 15 minutes.
5. **Deleting rows instead of anonymising.** Orders and the ledger must survive account deletion; the user row becomes nobody, relationships intact.

## Check your understanding
<!-- bite: 413ac542-41f4-4814-a756-510d4ba192cb -->

Try each one before you open the answer.

1. <!-- q: exact id="4c915622" answer="9" -->
   Ten simultaneous signups with one email (mixed case): how many `409` responses must there be for the scenario to pass?

   <details><summary>Answer</summary>

   9 (1 × 201 + 9 × 409). The `lower(email)` unique index admits exactly one winner; the other nine map `23505` → `409 email-taken` identically, case included.

   </details>

2. <!-- q: open id="979fc534" -->
   An attacker locks Ada out by failing 10 logins against her email from many addresses. What bounds the damage, and what is the honest caveat built into the design?

   <details><summary>Answer</summary>

   The lock lasts at most an hour (counter TTL), and a password reset still works and clears the count. The caveat, stated aloud: per-email lockout is itself a denial-of-service against one account — accepted because the alternative (no per-account limit) is unlimited guessing against Ada from many addresses, which is worse.

   </details>

3. <!-- q: exact id="3646aa40" answer="3" -->
   Ada requests reset links four times within the hour. How many links are actually sent?

   <details><summary>Answer</summary>

   3. The fourth request still answers 202 (enumeration-proof) but the job's hourly count stops it from sending — and each new link voids older unused ones, so only the newest works.

   </details>

4. <!-- q: open id="53f042b4" -->
   Why is the reset token minted by `IssueResetLink` at send time instead of being put in the `password.reset-requested` event?

   <details><summary>Answer</summary>

   Events are retained: outbox forever (90 days as history for replays), the stream in Redis memory. A token in an event is a working password in three stores for three months. Minting at send time means the token exists only in the delivered link (hash at rest, fragment in URL), and a retry re-mints so only the delivered link works.

   </details>

5. <!-- q: exact id="797f455a" answer="13" -->
   Ada logs in at 11:58 (token lives 15 minutes), logs out at 12:00. Without a token-version check, her copied token works for how many more minutes?

   <details><summary>Answer</summary>

   13 minutes (until 12:13). With the `tv` check — bumped to 4 at logout and compared in `current_user` (and the gateway) — the same copied token is refused at once with `401 session-ended`.

   </details>

## Practice
<!-- bite: b3fd6f5b-a4b1-442b-ab9d-a3c363f6ad7c -->

1. Stand up the scenario environment (fresh `_test` databases, file-mail channel, real gateway), and write the seven account/session scenarios.
2. Implement migrations 026–027, the reset job + `IssueResetLink`, the per-email counter, and the `tv` check in both `current_user` and the gateway.

**Done when** the signup race yields exactly [201, 409×9]; the guessing scenario locks real and stranger emails identically at 429; three reset links arrive (fourth silent), older ones are replaced, used/expired ones refused; signed-out and wrong-role walks over the committed OpenAPI document pass; and after logout and after deletion the old token answers `401 session-ended` everywhere including through the gateway.

## Before moving on
<!-- bite: 3e43df02-f038-4d14-af69-d767d620a9f7 -->

Accounts now survive their own abuse cases as executable stories: ten racing signups make one account, guessing locks out stranger and customer alike, reset links can't be enumerated or replayed, and sessions actually end when they should.

Part 2 turns the same weapon on the rest of the surface — every route from the OpenAPI document, files and long text, double taps, slow connections, error hygiene, private data, and whether a backup can actually be restored.

**Next:** [[backend/frameworks/fastapi/08-production/084-breaking-it-on-purpose-2|Breaking It on Purpose 2: Input, Money, Networks and Operations]]. Every route checked from the OpenAPI document, double taps, slow connections, and a restored backup.

## Related
<!-- bite: 4284173e-9c12-4c7c-b534-35f0e7eda172 -->

- [[backend/frameworks/fastapi/08-production/082-slos-and-chaos-2|Previous: SLOs and Chaos 2]]
- [[backend/frameworks/fastapi/04-who-can-do-what/027-authentication-3|Authentication 3]] — the login/refresh machinery these scenarios attack
- [[backend/frameworks/fastapi/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out 4]] — the templates and deliveries the reset email rides on

## About this lesson
<!-- bite: cc48c6f6-3eca-447f-aa29-56804281669a -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/083-breaking-it-on-purpose-1|Breaking It on Purpose 1]] in FastAPI/async-script idiom, and not run. Adaptations pinned: scenarios are the subject's plain async scripts (no pytest, Testing 1's style) run against the whole system through the gateway on guarded `_test` databases, with a file-mail channel in notifications (JSON-lines) for reading sent mail; the per-email login counter lives in the limits Redis and is counted for unknown emails too (enumeration-proof), with the single-copy caveat about batch 5/030's original in-process per-address guard stated aloud (the Redis-backed limiter is the multi-copy answer); password reset is job-carried (identical 202 either way) with the token minted only at send time by a scoped `IssueResetLink` gRPC method — never in the event, hash-only at rest, fragment-carried — because outbox/stream retention would otherwise keep a working password for 90 days; sessions end via a `tv` claim checked in batch 5's `current_user` `Depends` chain *and* the batch-10 gateway, cached in Redis with DB fallback. Migrations `026_password_resets.sql`, `027_token_version.sql` continue the API sequence. Live-check risks: scenario-environment database naming guards, file-channel flush/visibility timing for `messages_to`, `tv` cache coherence across the bump transaction, and gateway/API double-check consistency under the ES256 switch from batch 10.
- **Level:** Advanced. Lesson 83, part 1 of 2 on breaking it on purpose, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers scenarios as customer-worded tests against the running system, duplicate-signup races, per-email password-guessing limits with enumeration honesty, job-carried password resets with send-time token minting, signed-out OpenAPI walks, token-version session revocation in the Depends chain and gateway, and anonymising account deletion.
