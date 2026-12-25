---
id: ea9456ba-8cdf-4c6e-a2c3-921315f2f468
---

# Breaking It on Purpose 1: Accounts and Sessions

**Breaking it on purpose means doing, deliberately and in a test, the strange things real people do: tapping twice, guessing, coming back tomorrow, pressing Back after logging out.**

## Before you start
<!-- bite: c681023a-88d7-4154-8425-6289ec1d30d5 -->

You should have:

1. Authentication from [[backend/frameworks/net-http/04-who-can-do-what/028-authentication-3|Authentication 3]], the login limit from [[backend/frameworks/net-http/04-who-can-do-what/031-security-1|Security 1]], and the HTTP tests from [[backend/frameworks/net-http/04-who-can-do-what/036-testing-2|Testing 2]].
2. The committed OpenAPI document from [[backend/frameworks/net-http/03-designing-the-api-properly/025-api-docs-2|API Docs with OpenAPI 2]], and the notifications service from [[backend/frameworks/net-http/07-more-than-one-service/065-splitting-out-a-microservice-4|Splitting Out a Microservice 4]].

The ideas are taught in the core's [[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index|Breaking It: Accounts 1]] and [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index|Breaking It: Accounts 2]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Turn a list of "strange things users do" into a suite of tests that run against the whole system.
2. See the per-email password-guessing limit already built in Security 1 hold — trickle, timing and all.
3. Build password reset links that are capped, replaced, short-lived, used once, and never stored or sent as events.
4. Make logout, a password reset and account deletion end access at once, not 15 minutes later.

## What breaking it on purpose means
<!-- bite: 3e9cb507-6a97-4132-8238-c74fb5407614 -->

Ada signs up twice on a slow bus, once as `Ada@gmail.com` and once as `ada@gmail.com`. Bayo forgets his password, asks for three reset links, and clicks the first one tomorrow. Kemi logs out on the shop tablet, and the next person presses Back. Mama Put has been tested the way its builders use it. What happens when customers use it the way customers do? **Each one either finds a defence that holds, which the test then keeps holding, or a gap, which gets fixed before a customer finds it.**

At the start of this subject you listed 25 things to test, in your own words. Four of them need a real browser (a small phone, keyboard only, images off, other browsers); those are taught in the frontend subject's [[frontend/07-practices/05-the-four-ui-checks-1|The Four UI Checks 1]]. The other 21 are the server's job, and these two lessons make each one a test.

## Where we stopped
<!-- bite: 69cdc6e6-ac7a-4243-b408-f255ccd7e95a -->

The chaos experiments tested the machinery: slow databases, hanging caches. These lessons test the **people** side. Here's where the 25 scenarios go:

![The 25 scenarios: 7 about accounts and sessions in Breaking It 1, 14 about input, money, networks and operations in Breaking It 2, and 4 that need a browser, taught in the frontend subject](../../../images/nh-scenario-map.svg)

Going through this lesson's seven before writing a line shows three gaps: Mama Put **has no password reset** at all, logging out **doesn't end the access token** (it keeps working for up to 15 minutes), and there's **no way to delete an account**. (The guessing scenario, you'll see in step 3, is already defended — Security 1 built that limit before these scenarios were written down.)

## Think of it like this
<!-- bite: 1a3f2fea-ae32-4a6b-a220-f8b814123ab3 -->

A new security guard at a bank is trained on what should happen. A good trainer also sends in an actor who tries the side door, says "I'm Mr Okafor, I forgot my card", and comes back after closing time. Not to embarrass the guard, but so the first person to try it isn't a real thief.

Each scenario in this lesson is that actor, written as a test, and it comes back every time the code changes.

**Where the picture stops working.** An actor tries each trick once. A test can try it ten times at the same instant, which is how the double-signup bug is actually found.

## Terms used in this lesson
<!-- bite: 053dd389-60ab-42ce-bd46-57514ae00509 -->

1. **Scenario test**: This is a test that does one strange real-world thing against the running system, through the gateway, and checks the outcome a customer would see.
2. **Account enumeration**: This is finding out which emails have accounts, from differences in answers or timings. It turns a list of emails into a list of targets.
3. **Reset token**: This is the random secret in a password reset link. Whoever holds it can set the password, so it's treated like a password.
4. **Token version**: This is a number on each user that goes up whenever all their sessions should end. Access tokens carry the number they were made with.
5. **Anonymise**: This means removing everything that identifies a person from a record, while keeping the record (an order, a ledger entry) for the business.

## Step 1: a home for the scenarios
<!-- bite: 345b165d-0f3d-4de1-a119-72782d4b9d6c -->

A new folder, `scenarios/`, at the top of the module — a Go test package like any other, but one that runs against the **whole running system** through the gateway, like the load tests, with its own fresh database:

```go
// scenarios/client_test.go
package scenarios_test

var base = envOr("SCENARIO_BASE_URL", "http://localhost:8080")

func newCustomer(t *testing.T, name string) customer {
	t.Helper()
	email := fmt.Sprintf("%s-%s@mamaput.test", slug(name), rand.Text()[:8])
	password := "jollof-is-life-" + rand.Text()[:8]
	post(t, "/v2/auth/signup", nil, map[string]any{"email": email, "password": password, "name": name}, expected(201))
	body := post(t, "/v2/auth/login", nil, map[string]any{"email": email, "password": password}, expected(200))
	me := get(t, "/v2/auth/me", body.Data("accessToken").(string))
	return customer{email, password, int64(me.Data("id").(float64)), body.Data("accessToken").(string), body.Data("refreshToken").(string)}
}
```

(The `post`/`get` helpers and the JSON reading are written once, in `client_test.go`; everything else in this lesson uses them. Test-only files, so `go build ./...` never sees them, and `make test` doesn't run them — they need a running system. `go test ./scenarios/ -count=1 -v` does.)

Every test uses a new customer, so tests never depend on each other or on order. Every test is **named in your words** — a `t.Run` subtest name is what the report shows:

```go
func TestAccounts(t *testing.T) {
	t.Run("Sign up with an email that is already registered", func(t *testing.T) { ... })
}
```

To read the emails the system sends, the scenario environment gives notifications a `file` mailer (next to [[backend/frameworks/net-http/07-more-than-one-service/065-splitting-out-a-microservice-4|Splitting Out a Microservice 4]]' console mailer) that appends each message as one JSON line (`{"to":…,"subject":…,"text":…}`) to `$MESSAGES_FILE`, when that variable is set. `messagesTo(email)` reads the file back in the test.

## Step 2: signing up twice
<!-- bite: ca4fa38e-6901-4f19-a841-50e48b88d8aa -->

Scenario: **sign up with an email that is already registered**. The strange version is ten taps at once, in different cases:

```go
t.Run("Sign up with an email that is already registered", func(t *testing.T) {
	email := "bayo-" + rand.Text()[:8] + "@mamaput.test"
	statuses := make([]int, 10)
	var wg sync.WaitGroup
	for i := range 10 {
		wg.Add(1)
		go func() {
			defer wg.Done()
			e := email
			if i%2 == 1 {
				e = strings.ToUpper(e)
			}
			statuses[i] = postStatus("/v2/auth/signup", map[string]any{
				"email": e, "password": "a-long-password-1", "name": "Bayo"})
		}()
	}
	wg.Wait()
	sort.Ints(statuses)
	want := []int{201, 409, 409, 409, 409, 409, 409, 409, 409, 409}
	if !slices.Equal(statuses, want) {
		t.Fatalf("got %v, want %v", statuses, want)
	}
})
```

This one **passes** on the first run. [[backend/frameworks/net-http/04-who-can-do-what/026-authentication-1|Authentication 1]] put the unique index on `lower(email)`, and mapped Postgres's `23505` to the same `409 email-taken`, so ten racing signups make exactly one account. A passing scenario is still worth keeping: the day someone "simplifies" the index to plain `email`, this test fails.

## Step 3: guessing a password
<!-- bite: 24d9b42c-73f4-44d8-a4c3-6d135099ad69 -->

Scenario: **enter an incorrect password multiple times**. This one also **holds already**: [[backend/frameworks/net-http/04-who-can-do-what/031-security-1|Security 1]]' login limit keeps two token buckets — one per address, one per **email** — takes a token only on failure, and checks both before the password is ever looked at. Five wrong tries spend the burst; the sixth gets `429`, even with the right password; then one token every 3 minutes (about 480 guesses a day against one account, vs. the per-address-only limit's thousands per account).

The enumeration care is also already there: the bucket is keyed on the normalized email *before* any lookup, failures include "no such user" (the service checks a dummy hash so the timing matches), and the answer is the same either way. The scenario proves it from the outside:

```go
t.Run("Enter an incorrect password multiple times", func(t *testing.T) {
	ada := newCustomer(t, "Ada")
	for range 5 {
		post(t, "/v2/auth/login", nil, map[string]any{"email": ada.email, "password": "wrong"}, expected(401))
	}
	post(t, "/v2/auth/login", nil, map[string]any{"email": ada.email, "password": ada.password}, expected(429)) // even the right one, for now

	stranger := "nobody-" + rand.Text()[:8] + "@mamaput.test" // no account: same answers
	for range 5 {
		post(t, "/v2/auth/login", nil, map[string]any{"email": stranger, "password": "wrong"}, expected(401))
	}
	post(t, "/v2/auth/login", nil, map[string]any{"email": stranger, "password": "wrong"}, expected(429))
})
```

Two honest caveats, both worth a line in the findings. The buckets live **in this process's memory** (`httpx.Limiters`), so with three API copies behind the gateway each keeps its own: the per-email cap becomes three times the burst. (Caching 2's Redis limits are the fix when Scaling Out makes copies real.) And the reset in step 4 must clear the count, or Ada resets her password and still can't log in: `httpx.Limiters` gains one small method, `Forget(key string)`, which deletes the bucket, and the confirm handler calls it for the user's email. It does mean someone could lock Ada out for a few minutes on purpose. Two things keep that small: the refill (one token every 3 minutes), and a password reset still works and clears it.

## Step 4: password reset links
<!-- bite: 6052856b-ef17-4e6a-9347-078ad09ef6d8 -->

Scenarios: **ask for several password-reset links**, and **open an expired reset link**. First they need a reset. The rules, written before the code:

1. **Asking always gets the same answer**: `202`, "If an account exists for that email, we've sent a link." Whether or not it does.
2. **A link works once**, and **for 30 minutes**.
3. **A new link replaces older unused ones.** Only the newest works.
4. **At most 3 links an hour per account**; a fourth request gets the same `202` and sends nothing.
5. **Using a link ends every session** (step 8), and clears the login count from step 3.

![Ada asks for reset links at 12:00, 12:05, 12:10 and 12:15: the 12:00 link clicked at 12:12 is replaced; the 12:10 link works at 12:20 and has expired at 12:45; the fourth request in an hour gets the same answer but sends nothing](../../../images/nh-reset-rules.svg)

`migrations/017h_password_resets.sql` (sitting after `017g` until the section's renumber):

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

**Asking** (`POST /v2/auth/password-reset`) does the same thing for every email: it enqueues a job ([[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]]) with the email, and answers `202`. The job looks the email up. For no account, it stops. For an account, in one transaction: count this hour's requests (3 or more: stop), void the older unused rows, insert a new row expiring in 30 minutes, and write the event `password.reset-requested` with **the row's id only** to the outbox. The route's own work is identical either way, so its timing gives nothing away.

## Step 5: why the token never travels in an event
<!-- bite: 88fa7531-97e9-4b74-a8fb-55ebecc71e7e -->

The obvious design puts the link in the event, and notifications sends it. Don't. [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]' outbox keeps events, [[backend/frameworks/net-http/07-more-than-one-service/075-cqrs-2|CQRS 2]] keeps them **90 days** as history for replays, and the JetStream stream keeps its own copy. A reset token in an event is a working password sitting in three places for three months.

So the token is made at the last possible moment, by the API, for the one service that needs it:

1. Notifications handles `password.reset-requested` like any event: `WasSent`, then send, then `Record` (Splitting Out 4's shape), with kind `password-reset-email`.
2. When it is about to send, it calls two API methods it already knows how to call: `GetContact` for the address, and a new gRPC method on the same `CustomersService`, `IssueResetLink(resetId)`, with a service token carrying a new scope, `accounts:issue-reset-link` ([[backend/frameworks/net-http/07-more-than-one-service/070-calling-services-safely-3|Calling Other Services Safely 3]]' rules map gains one line, and its completeness test covers the new method automatically).
3. The API makes 32 random bytes (`crypto/rand`, `base64.RawURLEncoding`), stores only their SHA-256 hex in `token_hash`, and returns the link: `https://mamaput.example/reset#token=…` (the host from `PUBLIC_URL`). If the row is used, voided or expired, it answers `FAILED_PRECONDITION` and nothing is sent.
4. Notifications fills its email text with the link and sends through its mailer. The `sent_notifications` row records the kind, never the link.

If the send fails and the event is retried, the retry calls `IssueResetLink` again, which makes a new token and overwrites the hash. Only the link actually delivered works. The token after `#` is the **fragment**: browsers never send it to any server, so it can't end up in a proxy's or Caddy's logs.

**Using** the link (`POST /v2/auth/password-reset/confirm` with the token and the new password) runs in one transaction: find the row by hash, `FOR UPDATE`, unused, not voided, not expired. If not, answer `400 reset-link-invalid`, the same answer for every reason. If so: mark it used, set the new password hash, end every session (step 8), and forget the login count (step 3).

## Step 6: the reset scenarios
<!-- bite: 88a476ae-dbc6-48c7-8622-08b6d1c32669 -->

```go
t.Run("Ask for several password-reset links", func(t *testing.T) {
	bayo := newCustomer(t, "Bayo")
	for range 4 {
		post(t, "/v2/auth/password-reset", nil, map[string]any{"email": bayo.email}, expected(202))
	}
	links := messagesTo(t, bayo.email, "reset", 3) // the file mailer, waited on for up to 5 s
	if len(links) != 3 {
		t.Fatalf("4th request sent a link too: %d arrived", len(links))
	}
	confirm(t, tokenOf(links[0]), "new-password-123", expectedProblem(400, "reset-link-invalid")) // replaced
	confirm(t, tokenOf(links[2]), "new-password-123", expected(204))
	confirm(t, tokenOf(links[2]), "another-password-1", expectedProblem(400, "reset-link-invalid")) // used once
})

t.Run("Open an expired reset link", func(t *testing.T) {
	ada := newCustomer(t, "Ada")
	post(t, "/v2/auth/password-reset", nil, map[string]any{"email": ada.email}, expected(202))
	link := messagesTo(t, ada.email, "reset", 1)[0]
	pool.Exec(ctx, `UPDATE password_resets SET expires_at = now() - interval '1 second' WHERE user_id = $1`, ada.id)
	confirm(t, tokenOf(link), "new-password-123", expectedProblem(400, "reset-link-invalid"))
})
```

The expired test doesn't wait 30 minutes: it moves the row's expiry into the past with SQL. Arranging state directly is fine in a test; the thing being tested, the confirm route, runs exactly as it would for Ada.

## Step 7: sessions that end when they should
<!-- bite: 033bd9af-2fa6-436f-831c-910068f66a1f -->

Scenarios: **access protected pages while signed out**, **log out, then return using the back button**, and **confirm access is revoked after logout or account deletion**.

**Signed out.** One test walks the committed `openapi/v2.yaml` from [[backend/frameworks/net-http/03-designing-the-api-properly/025-api-docs-2|API Docs with OpenAPI 2]], with the same `kin-openapi` loader its contract test uses. Every operation marked with `security` is called with no token, and must answer `401`. When someone adds a route and forgets `Authenticate`, or documents it wrongly, this test names it.

**The back button.** Pages are the frontend's job, but the API decides whether a phone or browser may keep a copy of a private answer. `Authenticate` adds `Cache-Control: no-store` to every response for a logged-in request (one line after a successful `Verify`, before `next.ServeHTTP`). The scenario checks the header on `/v2/auth/me` and `/v2/orders`.

**The token that outlives logout.** [[backend/frameworks/net-http/04-who-can-do-what/027-authentication-2|Authentication 2]]' logout revokes the refresh tokens, but the access token is signed and checked without the database, so it works until it expires, up to 15 minutes. [[backend/frameworks/net-http/04-who-can-do-what/030-authorization-2|Authorization 2]] accepted that for role changes. For "log out", "I reset my password because someone has it", and "delete my account", 15 minutes is too long.

## Seeing a session end
<!-- bite: 8957d611-4bd8-4e5a-b034-d5351bebddda -->

The token version, and what it changes about a copied token.

![Ada logs in at 11:58 and gets an access token with token version 3 that lives until 12:13; she logs out at 12:00, which bumps her version to 4; without a check the copied token works for 13 more minutes; with the version check it is refused at once, and a new login gets version 4](../../../images/nh-session-end.svg)

## Step 8: the token version
<!-- bite: af59e756-66a4-402a-a591-568ea60fd03c -->

`migrations/017i_token_version_and_deletion.sql` adds `users.token_version integer NOT NULL DEFAULT 1` and `users.deleted_at timestamptz`. Then:

1. **Access tokens carry it**: the claims struct gains `TV int \`json:"tv"\``, `Identity` gains the same field, and `Sign` stamps the version the user's row had at login.
2. **Logout, a password reset, a role change and deletion** all bump it (`UPDATE users SET token_version = token_version + 1 ... RETURNING token_version` inside their transaction), revoke the refresh tokens as they already do, and after commit set the cached copy: `SET tv:<userId> <new version> EX 900` in the cache Redis.
3. **`Authenticate` checks it**: a small interface, `Current(ctx, userID) (int, error)`, reads `tv:<userId>`; on a miss it reads the database and caches it for 15 minutes. If the token's `tv` isn't the current one, answer `401 session-ended`. (Tokens issued before this deploy have no `tv` claim and read as 0: they are refused, and the phone refreshes once and carries on. One forced refresh, not a logout.)
4. **The gateway checks it too**, in `requireLogin` ([[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]]), with the same Redis read. On a miss it lets the request through, and the API's own check, which can read the database, decides.

That's one Redis read per logged-in request: the price of being able to end a session at once. A signed token that needs no lookup can't be taken back; a token that can be taken back needs a lookup. Mama Put pays a fraction of a millisecond for it.

## Step 9: deleting an account
<!-- bite: 7a9d9bfd-95ac-4759-a56c-97388d63c1e7 -->

`DELETE /v2/auth/me`, with the current password in the body (so a phone left unlocked can't delete someone), in one transaction:

1. **Anonymise the user**: email becomes `deleted-<id>@deleted.invalid`, name `Deleted customer`, password hash `!` (which no password matches), `deleted_at = now()`.
2. **End everything**: revoke the refresh tokens, bump `token_version`, void any reset links.
3. **Keep the orders and the ledger.** [[backend/frameworks/net-http/05-what-real-products-need/043-payments-and-webhooks-4|Payments and Webhooks 4]]' ledger must still balance, and Paystack's records still name those payments. They keep the user id, which now points at nobody.
4. **Tell the others**: the outbox event `customer.deleted`, which notifications handles by deleting the customer's preference row. (Receipts for old orders afterwards find no contact and are skipped, as Splitting Out 4 already does for a deleted customer.)

Nigeria's data protection law gives customers the right to have their personal data erased; this is what that means for Mama Put. And because the email is replaced, the same person can sign up again later with a fresh account.

```go
t.Run("Confirm access is revoked after logout or account deletion", func(t *testing.T) {
	ada := newCustomer(t, "Ada")
	post(t, "/v2/auth/logout", ada.token, map[string]any{"refreshToken": ada.refreshToken}, expected(204))
	get(t, "/v2/auth/me", ada.token, expectedProblem(401, "session-ended"))

	bayo := newCustomer(t, "Bayo")
	del(t, "/v2/auth/me", bayo.token, map[string]any{"password": bayo.password}, expected(204))
	get(t, "/v2/orders", bayo.token, expectedProblem(401, "session-ended"))
	post(t, "/v2/auth/login", nil, map[string]any{"email": bayo.email, "password": bayo.password}, expected(401))
})
```

## The Go in this lesson
<!-- bite: b17b38df-fba6-4520-9031-4c9283e707f0 -->

1. **`t.Run` subtests and `rand.Text()`**: scenario names are the user's own words, and a fresh random email per customer keeps every test independent. `t.Helper()` puts failures on the caller's line, not inside the helper.
2. **`crypto/rand` + `base64.RawURLEncoding`**: 32 random bytes written with letters, digits, `-` and `_`, safe in a URL without escaping. For token hashing, Go's `crypto/sha256` and `encoding/hex` — the token itself is never stored.
3. **`user?.passwordHash ?? DUMMY_HASH`'s Go form**: the login service already verifies against a dummy PHC hash when the user doesn't exist, so both paths take the same time (Authentication 1).
4. **`atomic` isn't needed here, but `sync.WaitGroup` is**: the signup race test launches goroutines and waits for all ten answers before judging.
5. **The claims struct gains a field, old tokens read it as 0**: adding a JSON field to a struct is safe for encoding and for decoding; the version check is what makes the old tokens expire early, once.

## Your project so far
<!-- bite: 6793a723-524a-4582-97f1-88edf0f8a81f -->

```text
mama-put/
├── scenarios/                           ← NEW: the 21 server scenarios, named in your words
│   ├── README.md                        ← the environment and the settings it changes
│   ├── client_test.go                   ← newCustomer, request helpers, messagesTo from $MESSAGES_FILE
│   ├── accounts_test.go                 ← signups, guessing, reset links
│   └── sessions_test.go                 ← signed out, no-store, logout and deletion end access
├── proto/mamaput/customers/v1/          ← IssueResetLink added beside GetContact
├── internal/
│   ├── events/                          ← password.reset-requested (id only), customer.deleted
│   ├── auth/
│   │   ├── password_reset.go            ← NEW: ask (job), confirm, Forget on the login limiter
│   │   ├── tokens.go                    ← tv claim; Verify returns it
│   │   ├── middleware.go                ← Authenticate checks the version; no-store
│   │   └── me.go                        ← NEW: DELETE /v2/auth/me
│   ├── httpx/limiters.go                ← Forget(key)
│   ├── notifications/                   ← file mailer; reset + deleted handlers
│   └── jobs/                            ← password-reset job type
├── migrations/
│   ├── 017h_password_resets.sql         ← NEW
│   └── 017i_token_version_and_deletion.sql ← NEW
└── cmd/gateway/                         ← requireLogin checks tv:<userId> too
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 2380208a-2f83-4640-be97-458fca026e24 -->

1. **Different answers for real and unknown emails**, in words, status or time. Each difference tells an attacker who's a customer.
2. **Storing reset tokens, or sending them in events.** Store a hash; make the token at the last moment, for the one sender.
3. **Old reset links that still work.** A new request replaces them; using one ends them all.
4. **Calling logout done when the refresh token is gone.** The access token lives on unless something checks it.
5. **Deleting the orders with the account.** Money records stay, anonymised. Personal data goes.

## Check your understanding
<!-- bite: cf4cd62b-aa30-47c7-96a3-2dc20e0966cc -->

Try each one before you open the answer.

1. <!-- q: mcq id="9b58e243" -->
   Reset rules: at most 3 links an hour, a new one replaces older ones, each lives 30 minutes. Tunde asks at 09:00, 09:20 and 09:40. Which of these works?

   - [x] The 09:40 link, clicked at 10:05
   - [ ] The 09:00 link, clicked at 09:50
   - [ ] The 09:20 link, clicked at 09:45
   - [ ] The 09:40 link, clicked at 10:15

   <details><summary>Answer</summary>

   The 09:40 link at 10:05: it's the newest and 25 minutes old. The 09:00 and 09:20 links had been replaced by newer ones by the time they were clicked, and the 09:40 link at 10:15 is 35 minutes old, past its 30.

   </details>

2. <!-- q: open id="5ee4a2af" -->
   Why does `POST /v2/auth/password-reset` answer `202` with the same message whether or not the email has an account, and why does it hand the work to a job instead of looking the email up itself?

   <details><summary>Answer</summary>

   A different answer would tell anyone which emails are customers (account enumeration). Doing the lookup in the route would also make the answer slightly slower for real accounts (the transaction and the outbox write), and that timing would leak the same thing. Queuing a job makes the route's work identical for every email.

   </details>

3. <!-- q: mcq id="0fed590f" -->
   Chinedu's access token was made at 14:02 with `tv: 7` and expires at 14:17. At 14:05 he resets his password, so his version becomes 8. At 14:06 someone uses the old token. With Mama Put's check, what happens?

   - [x] `401 session-ended`, because the token says 7 and he's now at 8
   - [ ] It works until 14:17
   - [ ] It works until he logs in again
   - [ ] `403`, because the password changed

   <details><summary>Answer</summary>

   `401 session-ended`. The token's version doesn't match the current one. Without the check it would have worked until 14:17, 11 more minutes.

   </details>

4. <!-- q: open id="27fa36ad" -->
   Why must the reset token never be written into the `password.reset-requested` event?

   <details><summary>Answer</summary>

   Events are kept: in the outbox (90 days of history for replays), in the JetStream stream, and anywhere a consumer logs them. A token there is a working password stored in several places for months. The event carries only the reset row's id; the API makes the token when notifications is about to send, and stores only its hash.

   </details>

5. <!-- q: mcq id="9b625db9" -->
   An attacker sends 6 wrong passwords for `someone@x.com`, which has no account. Mama Put's per-email login bucket holds 5 tokens, refilling one every 3 minutes. What does the 6th attempt get?

   - [x] `429`, exactly as a real account would
   - [ ] `401`, because the account doesn't exist
   - [ ] `404 account not found`
   - [ ] Nothing: unknown emails aren't counted

   <details><summary>Answer</summary>

   `429`. The bucket is keyed on the normalized email before any lookup, and failures include unknown users, so the answers are the same and the limit can't be used to find out which emails are customers.

   </details>

## Practice
<!-- bite: b94d0dbc-d821-42da-a6c7-2cb8d2ec71fe -->

1. Create the `scenarios/` package, `newCustomer`, the request helpers and the file mailer.
2. Write the signup race and the guessing scenario. (The guessing one should pass against Security 1's limit with no new code except `Forget`.)
3. Build password reset: `017h`, the routes, the job, `IssueResetLink` with its scope. Then its two scenarios.
4. Add the token version (`017i`, the claim, the Redis check in the API and the gateway), `no-store`, `DELETE /v2/auth/me`, and the signed-out walk over `openapi/v2.yaml`.

**Done when** `go test ./scenarios/ -count=1` runs all seven account scenarios against the running system and they pass; reading the message file shows reset links only for real accounts, never more than 3 an hour; grepping the outbox, the stream and every log for a token from a delivered link finds nothing; and a token copied before logout gets `401 session-ended` straight after.

## Before moving on
<!-- bite: 4f915aa6-b841-4121-905e-f9b487564ef5 -->

Seven of your scenarios are now tests, and three gaps are closed: Mama Put has safe reset links, sessions that end the moment they should, and a way to leave for good. The tests run against the whole system, so they keep holding when code changes.

The other fourteen are about what customers send and what networks do to it: every form empty, a 20 MB "photo", a novel pasted into the name field, a double tap on Pay, a refresh mid-payment, a bus going into an underpass. And a few the business relies on without looking: receipts, error records, private data, backups.

**Next:** [[backend/frameworks/net-http/08-production/085-breaking-it-on-purpose-2|Breaking It on Purpose 2: Input, Money, Networks and Operations]]. The other fourteen, and one test file that checks every route at once.

## Related
<!-- bite: 65a8cd0c-eb10-4bff-87f4-9197b461a4e3 -->

- [[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index|Breaking It: Accounts 1]] in the core: signups, guesses and reset links in a lab
- [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index|Breaking It: Accounts 2]] in the core: sessions that should end
- [[backend/frameworks/net-http/08-production/083-slos-and-chaos-2|Previous: SLOs and Chaos 2]]
- [[backend/frameworks/express/08-production/083-breaking-it-on-purpose-1|The same lesson in Express]] — a `scenarios/` workspace, templates and quiet hours where Go has handlers and a file mailer

## About this lesson
<!-- bite: 4bcfdb4f-9a77-4ed5-b834-4c33a95f6360 -->

- **Not run yet:** written from the Express version in Go on 2026-12-12, not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 84, part 1 of 2 on breaking it on purpose, in [[backend/frameworks/net-http/index|net/http]]. Covers the 25 scenarios and where each is tested, a `scenarios/` Go test package against the running system, the signup race, a per-email failed-login bucket that already can't reveal accounts (with its in-memory caveat), password reset (rules, `password_resets`, a job so answers and timings match, tokens made by `IssueResetLink` only for the sender and stored hashed, the URL fragment), signed-out access checked from the OpenAPI document, `no-store`, a token version checked in the API and the gateway, and account deletion that anonymises and keeps the ledger. Migrations `017h`–`017i` sit after `017g` until the section's renumber. Written for Go 1.24 or later; not run yet.
- **History:** written on 2026-12-12 from [[backend/frameworks/express/08-production/083-breaking-it-on-purpose-1|Breaking It on Purpose 1 in Express]], with a Go test package for the Node scenario workspace and Security 1's existing per-email limit in place of a new Redis count.
