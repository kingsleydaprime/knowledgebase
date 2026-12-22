---
id: de836f87-6c17-4545-b619-f29b5bf4d1b1
---

# Breaking It on Purpose 2: Input, Money, Networks and Operations

**The remaining scenarios are fourteen things customers send, their networks do, or the business relies on without looking, each turned into a test that runs against the whole system.**

## Before you start
<!-- bite: aa37ac6b-fd1f-475c-9d7d-60eef419f7fa -->

You should have:

1. The `scenarios/` package from [[backend/frameworks/net-http/08-production/084-breaking-it-on-purpose-1|Breaking It on Purpose 1]].
2. Validation from [[backend/frameworks/net-http/02-the-core-backend/008-validation-2|Validation 2]], limits and uploads from [[backend/frameworks/net-http/04-who-can-do-what/032-security-2|Security 2]], and idempotency from [[backend/frameworks/net-http/04-who-can-do-what/034-idempotency-2|Idempotency 2]].
3. Payments from [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2]], the gateway from [[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]], and Toxiproxy from [[backend/frameworks/net-http/08-production/083-slos-and-chaos-2|SLOs and Chaos 2]].

The ideas are taught in the core's [[backend/15-testing-and-hardening/09-breaking-it-input/index|Breaking It: Input]], [[backend/15-testing-and-hardening/10-breaking-it-money-and-flaky-networks/index|Breaking It: Money and Flaky Networks]] and [[backend/15-testing-and-hardening/11-breaking-it-operations/index|Breaking It: Operations]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Check every route at once for empty bodies and unlimited text, from the OpenAPI document.
2. Test double taps, refreshes and dropped connections against the real payment and order flows.
3. Test the things nobody sees until they matter: emails sent, errors recorded, private data kept in, backups restored.
4. Read a scenario run as a list of defences that held and gaps that got fixed.

## What this part covers
<!-- bite: 545343a9-5747-47f1-8359-39326913d575 -->

Ada presses Submit on an empty form. Bayo uploads a 6 MB "photo" that's really a PDF. Kemi taps Pay twice, then refreshes while it spins, then her bus goes into an underpass. And one morning someone asks: "That backup we take every night. Has anyone ever restored it?" What does Mama Put do with each of these? **The remaining scenarios cover what customers send (empty forms, wrong files, huge text, odd links), what their networks do (double taps, refreshes, slow and dropped connections), and what the business relies on without looking (emails, error records, private data, backups).**

Part 1 found three gaps in seven scenarios. Most of these fourteen land on defences built earlier in the subject, so the question for each one is: does it really hold, from the customer's side, through the gateway?

## Where we stopped
<!-- bite: 5d9101e7-239a-42d2-bfdd-49e95f5a0347 -->

The 25 scenarios, again. Part 1 turned the first seven into tests; this part takes the middle fourteen. The four browser ones wait for the frontend subject.

![The 25 scenarios: 7 about accounts and sessions in Breaking It 1, 14 about input, money, networks and operations in Breaking It 2, and 4 that need a browser, taught in the frontend subject](../../../images/nh-scenario-map.svg)

## Think of it like this
<!-- bite: d4e57d9c-18fa-49e9-b761-4fd757bcfadb -->

A building inspector doesn't only check the rooms you show them. They turn on every tap at once, lean on the railings, pull the fire alarm, and ask to see the generator actually start. Most things pass. The point is the few that don't, found on a Tuesday afternoon and not during a fire.

**Where the picture stops working.** An inspector comes once a year. These tests come back on every change, so a railing that someone loosens next month is caught next month.

## Terms used in this lesson
<!-- bite: 49ac9105-f6e5-4404-ab1b-036115f88fad -->

1. **Empty state**: This is what a screen or list shows when there's nothing in it yet: no orders, no search results. The API's part is answering `200` with an empty list, not `404` or an error.
2. **Slow request**: This is a request whose bytes arrive very slowly, on purpose or from a bad network. Each one holds a connection open; enough of them fill the server.
3. **Restore check**: This is taking a real backup and loading it into a fresh database, then checking the data is complete and correct. A backup nobody has restored is a hope, not a backup.
4. **Out of range**: This is a value with the right shape but too big for its column, like a 20-digit number for a `bigint` that holds 19.

## Step 1: one file that checks every route
<!-- bite: 1a3482af-4e60-4181-b74f-6e5ec1147356 -->

Scenario: **submit every form empty**. Mama Put has dozens of routes that take a body. Writing an empty-form test for each would be dozens of tests, and the next route would be forgotten. [[backend/frameworks/net-http/03-designing-the-api-properly/025-api-docs-2|API Docs with OpenAPI 2]] already gave us a list of every route, `openapi/v2.yaml`, so one test walks it — with the same `kin-openapi` loader the contract test uses:

```go
// scenarios/every_route_test.go
func TestSubmitEveryFormEmpty(t *testing.T) {
	doc := loadSpec(t) // openapi3.NewLoader().LoadFromFile("../../openapi/v2.yaml")
	kemi := newCustomer(t, "Kemi")

	for path, item := range doc.Paths.Map() {
		for method, op := range item.Operations() {
			if op.RequestBody == nil {
				continue
			}
			t.Run("empty body: "+method+" "+path, func(t *testing.T) {
				url := path
				for _, name := range item.ParametersRefNames() { // every {id} becomes 1
					url = strings.Replace(url, "{"+name+"}", "1", 1)
				}
				token := ""
				if op.Security != nil {
					token = kemi.token
				}
				status := callStatus(t, method, url, token, map[string]any{})
				// 403 when Kemi may not use it at all; 401 first when the route is staff-only
				if status != 400 && status != 401 && status != 403 {
					t.Fatalf("empty body: got %d, want 400 (or 401/403 first)", status)
				}
			})
		}
	}
}
```

Next to it, part 1's signed-out walk (no token: `401`), and a third check that isn't a request at all: every string property in every request schema must have a `maxLength` — with one honest exception for Go's spec: a string with an `enum` (like `Currency: [NGN]`) is bounded by its values, so it needs no length. That one fails at the moment someone writes a schema field without a maximum, before any customer pastes a novel.

![One test file walks the committed openapi/v2.yaml: every operation with a body gets an empty body and must answer 400 (or 401 first); every operation marked secured gets no token and must answer 401; every string field must have a maxLength; in this sample of 8 operations that is 6 empty-body checks, 6 no-token checks, and every text field already has a maximum, from Input Validation 1](../../../images/nh-openapi-walk.svg)

All three **held** on the first run: [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Input Validation 1]] gave every field a schema with `validate:"max=…"`, and [[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-1|API Docs with OpenAPI 1]] carried each maximum into the spec as `maxLength`, side by side in the same file.

## Step 2: files and long text
<!-- bite: 7530acc5-225e-463e-8fbb-6cb11d293b8e -->

Scenarios: **upload the wrong file type**, **upload a file that is too large**, and **enter very long text**. Security 2 built the defences; these tests send what customers actually send, through the gateway:

```go
t.Run("Upload the wrong file type", func(t *testing.T) {
	pdf, _ := os.ReadFile("fixtures/menu.pdf") // a real PDF, named like a photo
	upload(t, "/v2/menu/"+itoa(dish.ID)+"/photo", "photo.jpg", pdf, mama.token,
		expectedProblem(400, "unsupported-image"))
})

t.Run("Upload a file that is too large", func(t *testing.T) {
	big := bytes.Repeat([]byte{0xff}, 6<<20) // 6 MB, three times the 2 MB limit
	upload(t, "/v2/menu/"+itoa(dish.ID)+"/photo", "jollof.jpg", big, mama.token,
		expectedProblem(413, "file-too-large"))
})

t.Run("Enter very long text", func(t *testing.T) {
	post(t, "/v2/menu", mama.token, map[string]any{"name": strings.Repeat("J", 81), "priceNaira": 1500}, expected(400)) // 1 over max=80
	post(t, "/v2/menu", mama.token, map[string]any{"name": strings.Repeat("J", 100_000), "priceNaira": 1500},
		expectedProblem(413, "body-too-large"))
})
```

The two long-text checks hit **different doors**. 81 characters is a valid request with one field too long, so the validator answers `400`. 100,000 characters makes the whole body over [[backend/frameworks/net-http/04-who-can-do-what/032-security-2|Security 2]]' 64 KB cap, so `Decode`'s `MaxBytesReader` refuses it before any of our code reads it, and the error comes back `413 body-too-large`. Both are right; the test pins down which door answers which.

All three **held**.

## Step 3: odd links and empty lists
<!-- bite: 898109a8-dcb5-44ea-89fe-661cb446354d -->

Scenario: **visit missing or invalid URLs**. The tries: a route that doesn't exist, an order id that's a word, an order that isn't Kemi's, a short link that never existed, one that has ended, and an id that's a very big number.

```go
t.Run("Visit missing or invalid URLs", func(t *testing.T) {
	get(t, "/v2/nothing-here", kemi.token, expectedProblem(404, "not-found"))
	get(t, "/v2/orders/abc", kemi.token, expected(400))
	get(t, "/v2/orders/"+itoa(adasOrder.ID), kemi.token, expected(404)) // not hers: 404, not 403 (Authorization 2)
	get(t, "/l/zzzzzz", "", expected(404))
	get(t, "/l/"+endedLink.Code, "", expected(410))
	get(t, "/v2/orders/12345678901234567890", kemi.token, expected(400))
	post(t, "/v2/orders/12345678901234567890/payments", kemi.token, nil, expected(400))
})
```

Most of it **held** — including the 20-digit id on `GET /v2/orders/{id}`, because every menu and order handler reads its id through `httpx.PathID` ([[backend/frameworks/net-http/02-the-core-backend/008-validation-2|Validation 2]]), which parses with `strconv.ParseInt` and answers `400` before the database is ever asked.

The last line **failed** with a `500`. The payments starter from [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]] reads `r.PathValue("id")` and passes the string straight to the service, which asks Postgres `WHERE id = $1`. A 20-digit string is all digits, so nothing refused it on the way in; Postgres then fails the cast with `22003 numeric_value_out_of_range` (a `bigint` holds at most `9223372036854775807`, 19 digits), which our error mapping has never heard of, so it's a 500. A harmless mistake, but every one of those pages someone at night.

The fix is the one the other handlers already use, in the one handler that skipped it:

```go
orderID, err := httpx.PathID(r, "id") // 400, before the service is called
if err != nil {
	return err
}
checkout, err := h.payments.StartCheckout(r.Context(), actor, orderID)
```

And a grep pinned down as a habit, not a hope: after the fix, every `r.PathValue("id")` outside `PathID` itself should be gone from `internal/` — a service method that takes an id string should only ever be called with a `PathID` result. (Belt and braces exists too: the store could map `22003` to a `400`, so the next handler that forgets fails safe instead of loud. One place, not two, is the lesson: fix the door everyone forgot, then make forgetting fail safe.)

Scenario: **check every empty state**. A brand-new customer asks for their orders, a search for `zobo` finds no dish, the kitchen board on a quiet morning. Each must answer `200` with `data: []` (and `next: null` where there are pages), never `404` and never a missing `data`. A list with nothing in it is still a list. This **held**.

## Step 4: double taps and refreshes
<!-- bite: 3ed9544f-5e48-47d1-b93d-673795896ebe -->

Scenario: **double-tap pay and submit buttons**. A phone that sends one tap twice sends the same `Idempotency-Key` twice, at the same instant:

```go
t.Run("Double-tap pay and submit buttons", func(t *testing.T) {
	key := rand.Text()
	body := map[string]any{"items": []any{map[string]any{"dishId": jollof.ID, "quantity": 2}}}
	a, b := postPair("/v2/orders", body, kemi.token, key) // two goroutines, one key
	if a.status != 201 || b.status != 201 || a.data("id") != b.data("id") {
		t.Fatalf("double tap: %d/%d, ids %v/%v", a.status, b.status, a.data("id"), b.data("id"))
	}
	if n := countOrders(t, kemi.id); n != 1 {
		t.Fatalf("double tap made %d orders", n)
	}
	// ... and the same for POST /v2/orders/{id}/payments
})
```

The submit half **held**: [[backend/frameworks/net-http/04-who-can-do-what/034-idempotency-2|Idempotency 2]]' middleware handles the race with its `INSERT … ON CONFLICT` claim: one request does the work, the other waits and replays the same answer. One order, told twice.

The pay half **failed**: two taps made **two** payments rows and two checkout links, because the payments route was never put behind the idempotency middleware — [[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency 1]] documented the header on `POST /v2/orders` only, and [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]]' `StartCheckout` happily creates a fresh payment (and a fresh Paystack checkout) per call. Nobody loses money — if a customer paid both links, `MarkSucceeded`'s second settle answers `OrderWasAlreadyPaid` and [[backend/frameworks/net-http/05-what-real-products-need/043-payments-and-webhooks-4|Payments and Webhooks 4]] refunds it — but "pay twice, refund later" is a gap, not a defence.

The fix is one line of wiring, and one line of spec: wrap the payments route in the same middleware the orders route uses (the store is keyed by customer and key, with the method, path and body fingerprinted, so a reused key on a different order still answers `422`), and document `Idempotency-Key` on `POST /v2/orders/{id}/payments` in `v2.yaml`. The phone app already generates a key per tap; it just has somewhere new to put it.

Scenario: **refresh during a payment**. Kemi lands on `payment-done?reference=…`, refreshes three times, and Paystack's webhook arrives in the middle. The test uses the fake Paystack from the load tests: it sends the webhook and fires three `GET`s at the return page at once. Afterwards: `orders.paid_at` set once, **one** ledger movement for the payment (Payments and Webhooks 4), **one** receipt. Payments and Webhooks 2's single `Settle` does this whichever caller arrives first — its guarded `UPDATE … WHERE status = 'started'` changes the row once, and the loser finds it already `succeeded`. **Held**.

## Step 5: slow and dropped connections
<!-- bite: 362ed65b-66b6-41d2-815d-2d98b7d7b3fb -->

Scenario: **use a slow connection**. Not slow answers (Toxiproxy covered those), slow **requests**: a phone on one bar sending a photo, or someone sending headers a byte at a time on purpose. The test opens a raw TCP connection to the gateway and dribbles:

```go
t.Run("Use a slow connection", func(t *testing.T) {
	conn, err := net.Dial("tcp", "localhost:8080")
	if err != nil {
		t.Fatal(err)
	}
	defer conn.Close()
	io.WriteString(conn, "POST /v2/menu HTTP/1.1\r\nHost: localhost\r\nContent-Length: 1000\r\n\r\n")
	start := time.Now()
	go func() { // one byte a second until the server hangs up
		for {
			if _, err := conn.Write([]byte("x")); err != nil {
				return
			}
			time.Sleep(time.Second)
		}
	}()
	buf := make([]byte, 1)
	conn.SetReadDeadline(time.Now().Add(10 * time.Second))
	_, err = conn.Read(buf) // EOF when the server closes; timeout if it never does
	if err != nil {
		if ne, ok := err.(net.Error); ok && ne.Timeout() {
			t.Fatalf("still open after %v", time.Since(start))
		}
	}
})
```

It **failed**: the socket stayed open for minutes. [[backend/frameworks/net-http/04-who-can-do-what/032-security-2|Security 2]] set `ReadHeaderTimeout` and `ReadTimeout` on the API's `http.Server`, but the gateway, written later, started with plain `http.ListenAndServe` — the shortcut from [[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|Your First net/http Server]] whose timeouts are all zero, meaning none. (Step 4 of [[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]]' "no write deadline" for streams got read, somewhere in the gateway's `run`, as "no deadlines".) The API was safe behind a gateway that wasn't. A few hundred dribbling phones could hold every gateway connection — and while they hold them, `ReverseProxy` holds a goroutine and a backend connection slot each.

The fix gives the gateway a real `http.Server`, from its config (the scenario environment sets the timeouts to 5 s and 3 s, so the test finishes in seconds):

```go
srv := &http.Server{
	Addr:              cfg.Addr,
	Handler:           root,
	ReadHeaderTimeout: cfg.ReadHeaderTimeout, // 10 s in production: stop slowloris here
	ReadTimeout:       cfg.ReadTimeout,       // 30 s: the whole request arriving, body included
	IdleTimeout:       120 * time.Second,
	MaxHeaderBytes:    32 << 10,
	// No WriteTimeout, deliberately: the kitchen stream and the rider
	// chat are long answers. ReadTimeout covers the request arriving.
}
```

Scenario: **disconnect halfway through an action**. The test sends `POST /v2/orders` with a cancellable context, cancels it 20 ms later, then retries with the same key, as the app does when signal returns. There is exactly one order, and the retry gets it: Idempotency 2's save happens with `context.WithoutCancel`, so it survives the disconnect, and the order and its outbox event are one transaction ([[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]), so the server either finished or didn't; the key makes the retry safe either way. **Held**.

## Step 6: emails, errors and private data
<!-- bite: 39c9f2bb-1e67-4e6c-b9b2-8a69a66269a6 -->

Scenario: **check signup, payment and reset emails**. Using part 1's message file: sign up, pay, ask for a reset; expect three messages. The receipt and the reset arrived. The welcome **didn't**: Mama Put had never sent one. Nobody noticed because nobody missed it, but a signup with no email means a customer who mistyped their address finds out at their first receipt, after paying.

The fix follows the receipt's pattern: signup writes `customer.signed-up` (the user's id) to the outbox in its transaction; notifications plans a `welcome-email` send the same way it sends receipts — contact fetched fresh, `WasSent`, send, `Record` — with no marketing opt-in to consult, because there are no preference-gated templates in this service yet, and a welcome is not marketing anyway.

Scenario: **check that errors are recorded**. Cut Postgres with Toxiproxy from [[backend/frameworks/net-http/08-production/083-slos-and-chaos-2|SLOs and Chaos 2]] and ask for the menu. The answer must be a `5xx` problem with a request id and **nothing else**: no stack, no SQL, no table names. Then the scenario reads the API's log file and finds an `error` line with that same request id and the real cause. **Held**: [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]]' handler and [[backend/frameworks/net-http/08-production/076-observability-1|Observability 1]]' logs did their jobs.

Scenario: **make sure private data is never sent**. A new customer places an order, then the test calls every `GET` they may use and searches every answer, at any depth, for forbidden keys (`passwordHash`, `tokenHash`, `tokenVersion`, `email` of anyone else) and for Ada's email and phone number. It also searches the log file for the password Kemi signed up with. [[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-1|Versioning 1]]' presenters and Observability 1's `LogValue` redaction mean nothing leaks. **Held**.

## Step 7: restoring a backup
<!-- bite: a679ed10-24e3-4ca9-83e5-090ba4450efe -->

Scenario: **restore a backup**. This one isn't a request; it's a script, `scenarios/restore-check.sh`, run by a scheduled CI job every Monday:

```bash
docker compose exec -T postgres pg_dump -U mamaput_migrate -Fc mamaput > /tmp/mamaput.dump
docker run -d --name restore-test -e POSTGRES_PASSWORD=x postgres:17
pg_restore --no-owner -d "postgres://postgres:x@localhost:5433/restoredb" /tmp/mamaput.dump
go run ./scenarios/cmd/checkrestored "postgres://postgres:x@localhost:5433/restoredb"
```

`checkrestored` asks the questions a real restore needs answered: does the migration runner find **nothing** to apply (the schema is whole — the dump carries the bookkeeping table)? Do the row counts match the live database's counts taken at dump time? Does every ledger movement still **balance** to zero (Payments and Webhooks 4: `SELECT movement_id FROM ledger_entries GROUP BY 1 HAVING sum(amount_kobo) <> 0` must be empty)? Does every order point at a user that exists? **Held**, and now it keeps being checked, instead of being assumed.

## Seeing the results
<!-- bite: fb1ab804-47fc-4b4b-8ce6-20c7bdcfed5d -->

The fourteen, on their first run:

![Breaking It 2's 14 scenarios on their first run: 10 defences held (empty forms, file type and size, long text, empty states, refresh mid-payment, disconnects, error records, private data, the backup restore) and 4 found a gap: a handler that bypassed PathID giving a 500 on a 20-digit id, the payments route outside the idempotency middleware, the gateway server's missing timeouts, and no signup email](../../../images/nh-scenario-results.svg)

Ten held and four didn't. Together with part 1, that's 21 server scenarios, 7 gaps found and fixed, and 21 tests that keep the other 14 defences honest. Notice **where** this part's gaps were: an old check meeting a new route, a new service missing an old setting, a route left outside a middleware, and a feature nobody had listed. Gaps live at the seams.

## The Go in this lesson
<!-- bite: 2e51ed8b-c94c-4f3d-8e34-11d44c3e7945 -->

1. **`doc.Paths.Map()` and `item.Operations()`**: `kin-openapi`'s loaded document, iterated without parsing YAML by hand. `op.Security != nil` is "this operation needs a token" in the spec's own words.
2. **`net.Dial` + a dribbling goroutine**: a raw TCP connection is the only honest way to test a slow *request*; an HTTP client would refuse to be that slow on purpose.
3. **`conn.SetReadDeadline`**: asking "did the server hang up yet?" without waiting forever for the answer.
4. **`context.WithTimeout` + cancel 20 ms in**: the disconnect scenario is one cancelled context; the retry is a second request with the same key.

## Your project so far
<!-- bite: 8dc56418-ffd0-4696-8b43-4c4c985d9018 -->

```text
mama-put/
├── scenarios/
│   ├── every_route_test.go              ← NEW: empty bodies from openapi/v2.yaml; maxLength walk
│   ├── input_test.go                    ← NEW: files, long text, odd links, empty states
│   ├── money_and_networks_test.go       ← NEW: double taps, refresh mid-payment, slow and dropped connections
│   ├── operations_test.go               ← NEW: emails, error records, private data
│   ├── restore-check.sh · cmd/checkrestored ← NEW: the weekly restore
│   └── fixtures/menu.pdf
├── .github/workflows/restore-check.yml  ← NEW: Mondays
├── internal/
│   ├── events/                          ← customer.signed-up
│   ├── payments/handlers.go             ← PathID on the payments route; route behind idempotency
│   ├── auth/                            ← signup writes customer.signed-up
│   └── notifications/                   ← welcome-email handler
└── cmd/gateway/
    └── main.go                          ← http.Server with timeouts (no WriteTimeout, deliberately)
```

Only the new and changed files are shown. `openapi/v2.yaml` also gains the `Idempotency-Key` header on the payments operation.

## Common mistakes
<!-- bite: 9233e024-e1f6-4cfb-b27f-3120049e9c26 -->

1. **Writing one empty-form test per route.** The next route is forgotten. Walk the OpenAPI document and every route is covered, including tomorrow's.
2. **Testing through the API's port instead of the gateway's.** The slow-connection gap was in the gateway; a test straight to the API passes.
3. **Trusting `PathValue` because it parses.** Shape isn't size: `PathID` (which parses) everywhere, and a server-side `22003` mapping behind it.
4. **Calling a backup done when the dump file exists.** Restore it, regularly, and check the data inside.
5. **Deleting a passing scenario because "it never fails".** It never fails because the defence holds. The test is what keeps it holding.

## Check your understanding
<!-- bite: 9ee64ff4-8523-4a7c-8fe0-4a97c9a47bd2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ce6ec412" -->
   A customer asks for `/v2/orders/99999999999999999999` (20 nines), and then `POST`s the same id to `/v2/orders/99999999999999999999/payments`. A Postgres `bigint` holds at most `9223372036854775807`. What do they get, before the fixes?

   - [x] `400` for the GET (its handler uses `PathID`, which parses), but a `500` for the payments POST (its handler passed the raw string to Postgres, which refuses it with `22003`)
   - [ ] `400` for both, because the regex refuses non-ids
   - [ ] `404` for both, because there's no such order
   - [ ] `500` for both

   <details><summary>Answer</summary>

   Split at the seam. `PathID` uses `strconv.ParseInt`, so the GET is refused with `400` before any query. The payments handler skipped `PathID`, Postgres failed the cast with `22003`, and the error handler has never heard of that code, so it's a 500. One helper, used everywhere, plus a safe mapping behind it.

   </details>

2. <!-- q: mcq id="a8373a61" -->
   The JSON body limit is 64 KB and a dish name has `max=80`. Which answers do a 90-character name and a 100,000-character name get?

   - [x] 90 characters: `400`; 100,000 characters: `413`
   - [ ] Both `400`
   - [ ] Both `413`
   - [ ] 90 characters: `413`; 100,000 characters: `400`

   <details><summary>Answer</summary>

   The 90-character body is tiny, so it reaches the validator, which refuses one field: `400`. The 100,000-character body is over 64 KB, so `Decode`'s `MaxBytesReader` refuses the whole request before validation runs: `413 body-too-large`.

   </details>

3. <!-- q: open id="51b8ea56" -->
   The API had `ReadHeaderTimeout` and `ReadTimeout` set since Security 2, yet the slow-connection scenario held a connection open for minutes. Why, and why didn't a test straight against the API find it?

   <details><summary>Answer</summary>

   Customers reach the gateway, not the API, and the gateway used `http.ListenAndServe`, whose timeouts are all zero. The gateway doesn't read bodies, so it held the dribbling connection itself (a goroutine and a proxied slot each); the API never saw it. A test against the API's own port goes around the gateway, so it tests a door customers never use.

   </details>

4. <!-- q: mcq id="a468cbf4" -->
   Kemi's phone sends `POST /v2/orders` twice at the same instant with the same `Idempotency-Key`. With Idempotency 2's middleware, what's true afterwards?

   - [x] One order exists, and both requests got its id
   - [ ] Two orders exist, one is cancelled later
   - [ ] One order exists; the second request got `409`
   - [ ] One order exists; the second request got `500` from the unique index

   <details><summary>Answer</summary>

   One order, told twice. The middleware's claim (`INSERT … ON CONFLICT`) lets one request do the work; the other waits for it and replays the same answer, so the app sees the same `201` and order id both times. (The payments route needed the same middleware added — that was one of this part's gaps.)

   </details>

5. <!-- q: open id="13a324ce" -->
   The nightly `pg_dump` has run without errors for a year. Why does Mama Put still run a weekly restore check, and name two things it checks besides "the restore finished".

   <details><summary>Answer</summary>

   A dump that was never restored might be empty, missing tables, made by the wrong user, or unusable with the current Postgres, and you'd find out on the worst day. The check restores into a fresh database and asks, for example: the migration runner finds nothing to apply; the row counts match the live counts at dump time; every ledger movement balances to zero; every order points at a user that exists.

   </details>

## Practice
<!-- bite: 2a41fc09-3412-4b8d-b82c-86edc0814075 -->

1. Write `every_route_test.go`: empty bodies from `openapi/v2.yaml`, and the `maxLength` walk (enum strings exempt).
2. Write the input scenarios. Watch the payments 20-digit id fail, then put `PathID` in that handler (and grep for other `PathValue("id")` uses).
3. Write the money and network scenarios. Watch the double-tap pay and the slow connection fail, then wire the payments route into the idempotency middleware and give the gateway its server timeouts.
4. Write the operations scenarios. Watch the signup email fail, then add `customer.signed-up` and the welcome handler.
5. Write `restore-check.sh` and `checkrestored`, and the Monday CI job.

**Done when** `go test ./scenarios/ -count=1` runs all 21 server scenarios (part 1's seven and this part's fourteen) against the running system through the gateway and they pass; reverting any one of the seven fixes from the two parts makes exactly its scenario fail; and the restore check passes against a dump of your local database.

## Before moving on
<!-- bite: f0727492-9f8d-4088-8140-bc19bcca460b -->

Your 25 scenarios now have a home each: 21 run as tests on every change, and 4 wait for a browser. Seven gaps are closed, and the fourteen defences that held are now checked instead of trusted.

The system is now tested, measured and broken on purpose, but it still runs from `go run` commands on your laptop, with a dozen environment variables per program that nobody checks until the first request. The gateway's timeout gap was a setting nobody wrote down at start-up. What does it take to make every setting checked, every service healthy-or-honest, and every shutdown polite?

**Next:** [[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1: Config, Health and Shutdown]]. Every setting checked at start-up, health checks, polite shutdowns, and a database user that can't drop tables.

## Related
<!-- bite: f3415274-da1b-47c2-8ce1-03dce82a84fd -->

- [[backend/15-testing-and-hardening/09-breaking-it-input/index|Breaking It: Input]] in the core: forms, files and links
- [[backend/15-testing-and-hardening/10-breaking-it-money-and-flaky-networks/index|Breaking It: Money and Flaky Networks]] in the core: double taps, refreshes and dropped signals
- [[backend/15-testing-and-hardening/11-breaking-it-operations/index|Breaking It: Operations]] in the core: emails, errors, private data and backups
- [[backend/frameworks/net-http/08-production/084-breaking-it-on-purpose-1|Previous: Breaking It on Purpose 1]]
- [[backend/frameworks/express/08-production/084-breaking-it-on-purpose-2|The same lesson in Express]] — the same fourteen, with zod's two doors where Go has the validator and `MaxBytesReader`

## About this lesson
<!-- bite: aa7d4017-e1b1-4026-91a1-1104da315e32 -->

- **Not run yet:** written from the Express version in Go on 2026-12-12, not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 85, part 2 of 2 on breaking it on purpose, in [[backend/frameworks/net-http/index|net/http]]. Covers 14 scenarios as tests through the gateway: one OpenAPI walk for empty bodies and `maxLength`; wrong file types, oversized files and long text at two different doors (validator `400` vs `MaxBytesReader` `413`); odd links and an out-of-range id (one handler bypassing `PathID`, fixed at the handler and backed by a safe `22003` mapping); empty states; double taps (submit held by idempotency, pay a gap until its route joined the same middleware) and refreshes mid-payment; a slow-request test that found the gateway on `http.ListenAndServe` with no timeouts (fixed with a real `http.Server`, `WriteTimeout` deliberately zero); dropped connections; the missing welcome email (fixed with `customer.signed-up`); error records; private data in answers and logs; and a weekly restore check. Added as one of the missing Mama Put steps; written for Go 1.24 or later. Not run yet.
- **History:** written on 2026-12-12 from [[backend/frameworks/express/08-production/084-breaking-it-on-purpose-2|Breaking It on Purpose 2 in Express]], with Go's `PathID`/`22003` seam and the payments route's missing idempotency as the first-run gaps, where Express had a regex id check and a held double-tap.
