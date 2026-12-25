---
id: 7de615d6-faf0-4330-aafe-c5d8fe58b4d4
---

# Breaking It on Purpose 1: Accounts and Sessions

**Breaking it on purpose means doing, deliberately and in a test, the strange things real people do: tapping twice, guessing, coming back tomorrow, pressing Back after logging out.**

## Before you start
<!-- bite: dc378158-3139-4f17-9d53-4ec6f2a11010 -->

You should have authentication from [[backend/frameworks/express/04-who-can-do-what/027-authentication-3|Authentication 3]], the login limit from [[backend/frameworks/express/04-who-can-do-what/030-security-1|Security 1]], the HTTP tests from [[backend/frameworks/express/04-who-can-do-what/035-testing-2|Testing 2]], the committed OpenAPI document from [[backend/frameworks/express/03-designing-the-api-properly/024-api-docs-2|API Docs 2]], and the notification platform from [[backend/frameworks/express/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4]].

The ideas are taught in the core's [[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index|Breaking It: Accounts 1]] and [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index|Breaking It: Accounts 2]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Turn a list of "strange things users do" into a suite of tests that run against the whole system.
2. Limit password guessing per account, without telling anyone which emails have accounts.
3. Build password reset links that are capped, replaced, short-lived, used once, and never stored or sent as events.
4. Make logout, a password change and account deletion end access at once, not 15 minutes later.

## What breaking it on purpose means
<!-- bite: cc52077a-6f47-4d08-ac7e-e21d18362120 -->

Ada signs up twice on a slow bus, once as `Ada@gmail.com` and once as `ada@gmail.com`. Bayo forgets his password, asks for three reset links, and clicks the first one tomorrow. Kemi logs out on the shop tablet, and the next person presses Back. Mama Put has been tested the way its builders use it. What happens when customers use it the way customers do? **Each one either finds a defence that holds, which the test then keeps holding, or a gap, which gets fixed before a customer finds it.**

At the start of this subject you listed 25 things to test, in your own words. Four of them need a real browser (a small phone, keyboard only, images off, other browsers); those are taught in the frontend subject's [[frontend/07-practices/05-the-four-ui-checks-1|The Four UI Checks 1]]. The other 21 are the server's job, and these two lessons make each one a test.

## Where we stopped
<!-- bite: 89d8918b-de80-4c3d-b5a0-a098fd3bfdb4 -->

The chaos experiments tested the machinery: slow databases, hanging caches. These lessons test the **people** side. Here's where the 25 scenarios go:

![The 25 scenarios: 7 about accounts and sessions in Breaking It 1, 14 about input, money, networks and operations in Breaking It 2, and 4 that need a browser, taught in the frontend subject](../../../images/ex-scenario-map.svg)

Going through this lesson's seven before writing a line shows three gaps: Mama Put **has no password reset** at all, logging out **doesn't end the access token** (it keeps working for up to 15 minutes), and there's **no way to delete an account**.

## Think of it like this
<!-- bite: 63a50a04-8298-45b2-8ee3-cf0fdc7ebdee -->

A new security guard at a bank is trained on what should happen. A good trainer also sends in an actor who tries the side door, says "I'm Mr Okafor, I forgot my card", and comes back after closing time. Not to embarrass the guard, but so the first person to try it isn't a real thief.

Each scenario in this lesson is that actor, written as a test, and it comes back every time the code changes.

**Where the picture stops working.** An actor tries each trick once. A test can try it ten times at the same instant, which is how the double-signup bug is actually found.

## Terms used in this lesson
<!-- bite: d67822ee-6cd6-46a7-b6cf-649faafa2015 -->

1. **Scenario test**: This is a test that does one strange real-world thing against the running system, through the gateway, and checks the outcome a customer would see.
2. **Account enumeration**: This is finding out which emails have accounts, from differences in answers or timings. It turns a list of emails into a list of targets.
3. **Reset token**: This is the random secret in a password reset link. Whoever holds it can set the password, so it's treated like a password.
4. **Token version**: This is a number on each user that goes up whenever all their sessions should end. Access tokens carry the number they were made with.
5. **Anonymise**: This means removing everything that identifies a person from a record, while keeping the record (an order, a ledger entry) for the business.

## Step 1: a home for the scenarios
<!-- bite: 62f2988d-09a1-4f5a-802f-ad12587ced7d -->

A new workspace, `scenarios/`, with Node's own test runner. It runs against the **whole running system** through the gateway, like the load tests, with its own fresh database:

```ts
// scenarios/lib/client.ts
export const BASE = process.env.SCENARIO_BASE_URL ?? "http://localhost:8080";

export async function newCustomer(name = "Ada") {
  const email = `ada-${crypto.randomUUID()}@mamaput.test`;
  const password = "jollof-is-life-" + crypto.randomUUID().slice(0, 8);
  await post("/v2/auth/signup", { email, password, name }).then(expectStatus(201));
  const { data } = await post("/v2/auth/login", { email, password }).then(expectStatus(200)).then((r) => r.json());
  const me = await get("/v2/auth/me", data.accessToken).then((r) => r.json());
  return { email, password, userId: me.data.id, token: data.accessToken, refreshToken: data.refreshToken };
}
```

Every test uses a new customer, so tests never depend on each other or on order. Every test is **named in your words**, so the report reads like the list:

```ts
test("Sign up with an email that is already registered", async () => { ... });
```

To read the emails the system sends, the scenario environment gives notifications a `file` email channel (next to Splitting Out a Microservice 4's console channels) that appends each rendered message as one JSON line to `MESSAGES_FILE`. `lastMessageTo(email)` reads it.

## Step 2: signing up twice
<!-- bite: c6e76345-b2a3-4f8c-b35f-e74dd809a5e0 -->

Scenario: **sign up with an email that is already registered**. The strange version is ten taps at once, in different cases:

```ts
test("Sign up with an email that is already registered", async () => {
  const email = `bayo-${crypto.randomUUID()}@mamaput.test`;
  const tries = Array.from({ length: 10 }, (_, i) =>
    post("/v2/auth/signup", { email: i % 2 ? email.toUpperCase() : email, password: "a-long-password-1", name: "Bayo" }));
  const statuses = (await Promise.all(tries)).map((r) => r.status).sort();
  assert.deepEqual(statuses, [201, 409, 409, 409, 409, 409, 409, 409, 409, 409]);
});
```

This one **passes** on the first run. Authentication 1 put the unique index on `lower(email)`, and mapped Postgres's `23505` to the same `409 email-taken`, so ten racing signups make exactly one account. A passing scenario is still worth keeping: the day someone "simplifies" the index to plain `email`, this test fails.

## Step 3: guessing a password
<!-- bite: d19decb5-26f2-4188-86f9-803595c8be3a -->

Scenario: **enter an incorrect password multiple times**. Security 1's limit allows 5 failed logins per **address** per 15 minutes. That stops one phone guessing. It doesn't stop a guesser using a thousand addresses against Ada's one account.

So a second limit is counted per **email**, in the auth service:

```ts
const key = `login-fail:${email.toLowerCase()}`;
const fails = Number(await redis.get(key) ?? 0);
if (fails >= 10) throw tooManyAttempts();                 // 429, "Too many attempts. Try again later or reset your password."

const user = await users.findByEmail(email);
const ok = await hasher.verify(user?.passwordHash ?? DUMMY_HASH, password);   // same time either way (Authentication 1)
if (!user || !ok) {
  await redis.multi().incr(key).expire(key, 60 * 60).exec();
  throw badLogin();                                       // 401, "The email or password is wrong."
}
await redis.del(key);
```

The careful part is that the count is kept for **any** email, whether or not it has an account. An attacker who sends 11 wrong guesses for `nobody@x.com` gets the same `429` as for Ada's real email, so the limit can't be used to find out which emails are customers.

It does mean someone could lock Ada out for an hour on purpose. Two things keep that small: the lock lasts an hour at most, and a password reset (step 4) still works and clears the count.

The scenario test runs with the per-address limit raised (the scenario environment's settings, written in `scenarios/README.md`), so it can reach the per-account one:

```ts
test("Enter an incorrect password multiple times", async () => {
  const ada = await newCustomer();
  for (let i = 0; i < 10; i++) await post("/v2/auth/login", { email: ada.email, password: "wrong" }).then(expectStatus(401));
  await post("/v2/auth/login", { email: ada.email, password: ada.password }).then(expectStatus(429));   // even the right one, for now
  const stranger = `nobody-${crypto.randomUUID()}@mamaput.test`;
  for (let i = 0; i < 10; i++) await post("/v2/auth/login", { email: stranger, password: "wrong" });
  await post("/v2/auth/login", { email: stranger, password: "wrong" }).then(expectStatus(429));        // same as a real account
});
```

## Step 4: password reset links
<!-- bite: 8a974bc2-79eb-4454-82f8-d8b67417d08d -->

Scenarios: **ask for several password-reset links**, and **open an expired reset link**. First they need a reset. The rules, written before the code:

1. **Asking always gets the same answer**: `202`, "If an account exists for that email, we've sent a link." Whether or not it does.
2. **A link works once**, and **for 30 minutes**.
3. **A new link replaces older unused ones.** Only the newest works.
4. **At most 3 links an hour per account**; a fourth request gets the same `202` and sends nothing.
5. **Using a link ends every session** (step 8), and clears the login count from step 3.

![Ada asks for reset links at 12:00, 12:05, 12:10 and 12:15: the 12:00 link clicked at 12:12 is replaced; the 12:10 link works at 12:20 and has expired at 12:45; the fourth request in an hour gets the same answer but sends nothing](../../../images/ex-reset-rules.svg)

`api/migrations/030_password_resets.sql`:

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

**Asking** (`POST /v2/auth/password-reset`) does the same thing for every email: it queues a job (Background Jobs and Queues 1) with the email, and answers `202`. The job looks the email up. For no account, it stops. For an account, in one transaction: count this hour's requests (3 or more: stop), void the older unused rows, insert a new row expiring in 30 minutes, and write the event `password.reset-requested` with **the row's id only** to the outbox. The route's own work is identical either way, so its timing gives nothing away.

## Step 5: why the token never travels in an event
<!-- bite: f8d06523-37be-45b6-9abe-c7f04c9f0ad4 -->

The obvious design puts the link in the event, and notifications sends it. Don't. Splitting Out a Microservice 2's outbox keeps events, CQRS 2 keeps them **90 days** as history for replays, and Redis Streams keeps them in its own memory. A reset token in an event is a working password sitting in three places for three months.

So the token is made at the last possible moment, by the API, for the one service that needs it:

1. Notifications handles `password.reset-requested` like any event: it plans a delivery with the template `password-reset` (category **urgent**, so Splitting Out a Microservice 4's quiet hours don't hold it until 07:00).
2. When the sender is about to send it, it calls a new gRPC method on the API, `IssueResetLink(resetId)`, with a service token carrying a new scope, `accounts:issue-reset-link` (Calling Other Services Safely 3).
3. The API makes 32 random bytes (`crypto.randomBytes(32).toString("base64url")`), stores only their SHA-256 hash in `token_hash`, and returns the link: `https://mamaput.example/reset#token=…`. If the row is used, voided or expired, it returns `FAILED_PRECONDITION` and nothing is sent.
4. The sender fills the blank and sends. The `deliveries` row records the template and version, never the rendered body.

If the send fails and is retried, the retry calls `IssueResetLink` again, which makes a new token and overwrites the hash. Only the link actually delivered works. The token after `#` is the **fragment**: browsers never send it to any server, so it can't end up in a proxy's or Caddy's logs.

**Using** the link (`POST /v2/auth/password-reset/confirm` with the token and the new password) runs in one transaction: find the row by hash, `FOR UPDATE`, unused, not voided, not expired. If not, answer `400 reset-link-invalid`, the same answer for every reason. If so: mark it used, set the new password hash, end every session (step 8), and delete the login count.

## Step 6: the reset scenarios
<!-- bite: f182e168-25cc-42d4-ae49-8c5fc45306f6 -->

```ts
test("Ask for several password-reset links", async () => {
  const bayo = await newCustomer("Bayo");
  for (let i = 0; i < 4; i++) await post("/v2/auth/password-reset", { email: bayo.email }).then(expectStatus(202));
  const links = await messagesTo(bayo.email, "password-reset", { wait: 3 });
  assert.equal(links.length, 3);                                              // the 4th sent nothing
  await confirm(tokenOf(links[0]), "new-password-123").then(expectProblem(400, "reset-link-invalid"));   // replaced
  await confirm(tokenOf(links[2]), "new-password-123").then(expectStatus(204));
  await confirm(tokenOf(links[2]), "another-password-1").then(expectProblem(400, "reset-link-invalid"));  // used once
});

test("Open an expired reset link", async () => {
  const ada = await newCustomer();
  await post("/v2/auth/password-reset", { email: ada.email });
  const [link] = await messagesTo(ada.email, "password-reset", { wait: 1 });
  await db.query("UPDATE password_resets SET expires_at = now() - interval '1 second' WHERE user_id = $1", [ada.userId]);
  await confirm(tokenOf(link), "new-password-123").then(expectProblem(400, "reset-link-invalid"));
});
```

The expired test doesn't wait 30 minutes: it moves the row's expiry into the past with SQL. Arranging state directly is fine in a test; the thing being tested, the confirm route, runs exactly as it would for Ada.

## Step 7: sessions that end when they should
<!-- bite: 6e9f2901-02ed-4bb4-8905-96f4169b6c18 -->

Scenarios: **access protected pages while signed out**, **log out, then return using the back button**, and **confirm access is revoked after logout or account deletion**.

**Signed out.** One test walks the committed `openapi/v2.json` from API Docs with OpenAPI 2. Every operation marked with `security` is called with no token, and must answer `401`; every staff operation is called with a customer's token, and must answer `403`. When someone adds a route and forgets `requireUser`, or documents it wrongly, this test names it.

**The back button.** Pages are the frontend's job, but the API decides whether a phone or browser may keep a copy of a private answer. A middleware after `authenticate` adds `Cache-Control: no-store` to every response for a logged-in request. The scenario checks the header on `/v2/auth/me` and `/v2/orders`.

**The token that outlives logout.** Authentication 2's logout revokes the refresh tokens, but the access token is signed and checked without the database, so it works until it expires, up to 15 minutes. Authorization 2 accepted that for role changes. For "log out", "I changed my password because someone has it", and "delete my account", 15 minutes is too long.

## Seeing a session end
<!-- bite: e9ce4ba5-a84b-4785-a8c3-7d6f3147c30c -->

The token version, and what it changes about a copied token.

![Ada logs in at 11:58 and gets an access token with token version 3 that lives until 12:13; she logs out at 12:00, which bumps her version to 4; without a check the copied token works for 13 more minutes; with the version check it is refused at once, and a new login gets version 4](../../../images/ex-session-end.svg)

## Step 8: the token version
<!-- bite: 016e1726-1180-49b4-9fdf-481a4ca01342 -->

`031_token_version_and_deletion.sql` adds `users.token_version integer NOT NULL DEFAULT 1` and `users.deleted_at timestamptz`. Then:

1. **Access tokens carry it**: `new SignJWT({ role: user.role, tv: user.tokenVersion })`.
2. **Logout, a password reset, a password change, a role change and deletion** all run `UPDATE users SET token_version = token_version + 1` in their transaction, and after commit set the cached copy: `SET tv:<userId> <new version> EX 900` in the queue Redis.
3. **`authenticate` checks it**: read `tv:<userId>` from Redis; on a miss, read the database and cache it for 15 minutes. If the token's `tv` isn't the current one, answer `401 session-ended`.
4. **The gateway checks it too**, in `requireLogin`, with the same Redis read. On a miss it lets the request through, and the API's own check (which can read the database) decides.

That's one Redis read per logged-in request: the price of being able to end a session at once. A signed token that needs no lookup can't be taken back; a token that can be taken back needs a lookup. Mama Put pays a fraction of a millisecond for it.

## Step 9: deleting an account
<!-- bite: 15928c0a-94b9-4f74-8490-5bb01daa57b5 -->

`DELETE /v2/me`, with the current password in the body (so a phone left unlocked can't delete someone), in one transaction:

1. **Anonymise the user**: email becomes `deleted-<id>@deleted.invalid`, name `Deleted customer`, password hash `!` (which no password matches), `deleted_at = now()`.
2. **End everything**: revoke the refresh tokens, bump `token_version`, void any reset links.
3. **Keep the orders and the ledger.** Payments and Webhooks 4's ledger must still balance, and Paystack's records still name those payments. They keep the user id, which now points at nobody.
4. **Tell the others**: the outbox event `customer.deleted`, which notifications handles by deleting the customer's contact preferences and planned messages.

Nigeria's data protection law gives customers the right to have their personal data erased; this is what that means for Mama Put. And because the email is replaced, the same person can sign up again later with a fresh account.

```ts
test("Confirm access is revoked after logout or account deletion", async () => {
  const ada = await newCustomer();
  await post("/v2/auth/logout", { refreshToken: ada.refreshToken }, ada.token).then(expectStatus(204));
  await get("/v2/auth/me", ada.token).then(expectProblem(401, "session-ended"));

  const bayo = await newCustomer("Bayo");
  await del("/v2/me", { password: bayo.password }, bayo.token).then(expectStatus(204));
  await get("/v2/orders", bayo.token).then(expectProblem(401, "session-ended"));
  await post("/v2/auth/login", { email: bayo.email, password: bayo.password }).then(expectStatus(401));
});
```

## The TypeScript in this lesson
<!-- bite: da5bacd4-13e9-4b37-9803-03ad3d1b7ce0 -->

1. **`Array.from({ length: 10 }, (_, i) => ...)`**: makes an array of 10 by calling the function with each index; `_` names the argument we don't use.
2. **`user?.passwordHash ?? DUMMY_HASH`**: if there's no user, check against a dummy hash anyway, so both paths take the same time.
3. **`.then(expectStatus(201))`**: `expectStatus` returns a function that checks the response and passes it on, so checks chain like the requests.
4. **`crypto.randomBytes(32).toString("base64url")`**: 32 random bytes written with letters, digits, `-` and `_`, safe in a URL without escaping.

## Your project so far
<!-- bite: 4175d0ff-a028-4992-9900-9556343be352 -->

```text
mama-put/
├── package.json                         ← workspaces: + scenarios
├── scenarios/                           ← NEW: the 21 server scenarios, named in your words
│   ├── README.md                        ← the environment and the settings it changes
│   ├── lib/client.ts · lib/messages.ts  ← newCustomer, expect helpers, messagesTo from MESSAGES_FILE
│   ├── accounts.test.ts                 ← signups, guessing, reset links
│   └── sessions.test.ts                 ← signed out, no-store, logout and deletion end access
├── proto/                               ← IssueResetLink
├── contracts/events.ts                  ← password.reset-requested (id only), customer.deleted
├── api/
│   ├── migrations/030_password_resets.sql · 031_token_version_and_deletion.sql   ← NEW
│   └── src/
│       ├── auth/                        ← per-email login count, reset routes and job, tv in tokens and checked
│       ├── me/me.routes.ts              ← NEW: DELETE /v2/me
│       └── grpc/                        ← IssueResetLink, scope accounts:issue-reset-link
├── gateway/src/login.ts                 ← checks tv:<userId> too
└── notifications/
    ├── migrations/006_password_reset_template.sql   ← NEW: urgent template
    └── src/                             ← file channel for scenarios; customer.deleted handler
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 1c99255c-bf62-4383-97b7-ff3093912bda -->

1. **Different answers for real and unknown emails**, in words, status or time. Each difference tells an attacker who's a customer.
2. **Storing reset tokens, or sending them in events.** Store a hash; make the token at the last moment, for the one sender.
3. **Old reset links that still work.** A new request replaces them; using one ends them all.
4. **Calling logout done when the refresh token is gone.** The access token lives on unless something checks it.
5. **Deleting the orders with the account.** Money records stay, anonymised. Personal data goes.

## Check your understanding
<!-- bite: adca3b0d-da80-4d46-963b-5382ec2e43e7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="25a91574" -->
   Reset rules: at most 3 links an hour, a new one replaces older ones, each lives 30 minutes. Tunde asks at 09:00, 09:20 and 09:40. Which of these works?

   - [x] The 09:40 link, clicked at 10:05
   - [ ] The 09:00 link, clicked at 09:50
   - [ ] The 09:20 link, clicked at 09:45
   - [ ] The 09:40 link, clicked at 10:15

   <details><summary>Answer</summary>

   The 09:40 link at 10:05: it's the newest and 25 minutes old. The 09:00 and 09:20 links had been replaced by newer ones by the time they were clicked, and the 09:40 link at 10:15 is 35 minutes old, past its 30.

   </details>

2. <!-- q: open id="cb386e1c" -->
   Why does `POST /v2/auth/password-reset` answer `202` with the same message whether or not the email has an account, and why does it hand the work to a job instead of looking the email up itself?

   <details><summary>Answer</summary>

   A different answer would tell anyone which emails are customers (account enumeration). Doing the lookup in the route would also make the answer slightly slower for real accounts (the transaction and the outbox write), and that timing would leak the same thing. Queuing a job makes the route's work identical for every email.

   </details>

3. <!-- q: mcq id="c690a151" -->
   Chinedu's access token was made at 14:02 with `tv: 7` and expires at 14:17. At 14:05 he changes his password, so his version becomes 8. At 14:06 someone uses the old token. With Mama Put's check, what happens?

   - [x] `401 session-ended`, because the token says 7 and he's now at 8
   - [ ] It works until 14:17
   - [ ] It works until he logs in again
   - [ ] `403`, because the password changed

   <details><summary>Answer</summary>

   `401 session-ended`. The token's version doesn't match the current one. Without the check it would have worked until 14:17, 11 more minutes.

   </details>

4. <!-- q: open id="b013be7d" -->
   Why must the reset token never be written into the `password.reset-requested` event?

   <details><summary>Answer</summary>

   Events are kept: in the outbox (90 days of history for replays), in Redis Streams, and anywhere a consumer logs them. A token there is a working password stored in several places for months. The event carries only the reset row's id; the API makes the token when notifications is about to send, and stores only its hash.

   </details>

5. <!-- q: mcq id="732fa152" -->
   An attacker sends 11 wrong passwords for `someone@x.com`, which has no account. With Mama Put's per-email limit of 10 failures an hour, what does the 11th attempt get?

   - [x] `429`, exactly as a real account would
   - [ ] `401`, because the account doesn't exist
   - [ ] `404 account not found`
   - [ ] Nothing: unknown emails aren't counted

   <details><summary>Answer</summary>

   `429`. The count is kept for any email, real or not, so the answers are the same and the limit can't be used to find out which emails are customers.

   </details>

## Practice
<!-- bite: 2853bdb5-8a23-4e3b-9988-5bd72c95b94d -->

1. Create the `scenarios/` workspace, `newCustomer`, the `expect` helpers and the `file` email channel.
2. Write the signup race and the guessing scenario, then the per-email count in the auth service.
3. Build password reset: `030`, the routes, the job, `IssueResetLink` with its scope, the urgent template. Then its two scenarios.
4. Add the token version (`031`, the claim, the Redis check in the API and the gateway), `no-store`, `DELETE /v2/me`, and the OpenAPI walk for signed-out access.

**Done when** `npm test -w scenarios` runs all seven account scenarios against the running system and they pass; reading the message file shows reset links only for real accounts, never more than 3 an hour; grepping the outbox, the stream and every log for a token from a delivered link finds nothing; and a token copied before logout gets `401 session-ended` straight after.

## Before moving on
<!-- bite: c6de16d8-f7c0-4224-87f5-6c91cbe19d9f -->

Seven of your scenarios are now tests, and three gaps are closed: Mama Put has safe reset links, sessions that end the moment they should, and a way to leave for good. The tests run against the whole system, so they keep holding when code changes.

The other fourteen are about what customers send and what networks do to it: every form empty, a 20 MB "photo", a novel pasted into the name field, a double tap on Pay, a refresh mid-payment, a bus going into an underpass. And a few the business relies on without looking: receipts, error records, private data, backups.

**Next:** [[backend/frameworks/express/08-production/084-breaking-it-on-purpose-2|Breaking It on Purpose 2: Input, Money, Networks and Operations]]. The other fourteen, and one test file that checks every route at once.

## Related
<!-- bite: 9d61d107-a1d2-4271-87af-4b1b852f6acf -->

- [[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index|Breaking It: Accounts 1]] in the core: signups, guesses and reset links in a lab
- [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index|Breaking It: Accounts 2]] in the core: sessions that should end
- [[backend/frameworks/express/08-production/082-slos-and-chaos-2|Previous: SLOs and Chaos 2]]

## About this lesson
<!-- bite: 498e4381-ae17-4f95-8f6a-bef1b3783e3d -->

**Level:** Advanced. Lesson 83, part 1 of 2 on breaking it on purpose, in [[backend/frameworks/express/index|Express]]. Covers the 25 scenarios and where each is tested, a `scenarios/` suite against the running system, the signup race, a per-email failed-login count that can't reveal accounts, password reset (rules, `password_resets`, a job so answers and timings match, tokens made by `IssueResetLink` only for the sender and stored hashed, the URL fragment), signed-out access checked from the OpenAPI document, `no-store`, a token version checked in the API and the gateway, and account deletion that anonymises and keeps the ledger. Added on 2026-12-10 as one of the missing Mama Put steps. Not run yet (see the subject's live-run list).
