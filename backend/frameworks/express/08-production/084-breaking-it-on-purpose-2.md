---
id: c506d72d-8adc-4047-b815-19ada3753dbf
---

# Breaking It on Purpose 2: Input, Money, Networks and Operations

**The remaining scenarios are fourteen things customers send, their networks do, or the business relies on without looking, each turned into a test that runs against the whole system.**

## Before you start
<!-- bite: 3949c26e-359a-4613-ac22-cfeee5772f29 -->

You should have the `scenarios/` suite from [[backend/frameworks/express/08-production/083-breaking-it-on-purpose-1|Breaking It on Purpose 1]], validation from [[backend/frameworks/express/02-the-core-backend/008-validation-2|Validation 2]], limits and uploads from [[backend/frameworks/express/04-who-can-do-what/031-security-2|Security 2]], idempotency from [[backend/frameworks/express/04-who-can-do-what/033-idempotency-2|Idempotency 2]], payments from [[backend/frameworks/express/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]], the gateway from [[backend/frameworks/express/07-more-than-one-service/070-api-gateway|API Gateway]], and Toxiproxy from [[backend/frameworks/express/08-production/082-slos-and-chaos-2|SLOs and Chaos 2]].

The ideas are taught in the core's [[backend/15-testing-and-hardening/09-breaking-it-input/index|Breaking It: Input]], [[backend/15-testing-and-hardening/10-breaking-it-money-and-flaky-networks/index|Breaking It: Money and Flaky Networks]] and [[backend/15-testing-and-hardening/11-breaking-it-operations/index|Breaking It: Operations]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Check every route at once for empty bodies, missing tokens and unlimited text, from the OpenAPI document.
2. Test double taps, refreshes and dropped connections against the real payment and order flows.
3. Test the things nobody sees until they matter: emails sent, errors recorded, private data kept in, backups restored.
4. Read a scenario run as a list of defences that held and gaps that got fixed.

## What this part covers
<!-- bite: 0af44225-c871-499a-8e52-515b37e20fd6 -->

Ada presses Submit on an empty form. Bayo uploads a 6 MB "photo" that's really a PDF. Kemi taps Pay twice, then refreshes while it spins, then her bus goes into an underpass. And one morning someone asks: "That backup we take every night. Has anyone ever restored it?" What does Mama Put do with each of these? **The remaining scenarios cover what customers send (empty forms, wrong files, huge text, odd links), what their networks do (double taps, refreshes, slow and dropped connections), and what the business relies on without looking (emails, error records, private data, backups).**

Part 1 found three gaps in seven scenarios. Most of these fourteen land on defences built earlier in the subject, so the question for each one is: does it really hold, from the customer's side, through the gateway?

## Where we stopped
<!-- bite: 4eab8959-7a41-47cd-bfd2-de49b5f83e98 -->

The 25 scenarios, again. Part 1 turned the first seven into tests; this part takes the middle fourteen. The four browser ones wait for the frontend subject.

![The 25 scenarios: 7 about accounts and sessions in Breaking It 1, 14 about input, money, networks and operations in Breaking It 2, and 4 that need a browser, taught in the frontend subject](../../../images/ex-scenario-map.svg)

## Think of it like this
<!-- bite: a6563734-925d-4217-93cc-ed6f8ff1c64e -->

A building inspector doesn't only check the rooms you show them. They turn on every tap at once, lean on the railings, pull the fire alarm, and ask to see the generator actually start. Most things pass. The point is the few that don't, found on a Tuesday afternoon and not during a fire.

**Where the picture stops working.** An inspector comes once a year. These tests come back on every change, so a railing that someone loosens next month is caught next month.

## Terms used in this lesson
<!-- bite: d52e4602-15cb-4c9f-90d6-3f2ffa3c8689 -->

1. **Empty state**: This is what a screen or list shows when there's nothing in it yet: no orders, no search results. The API's part is answering `200` with an empty list, not `404` or an error.
2. **Slow request**: This is a request whose bytes arrive very slowly, on purpose or from a bad network. Each one holds a connection open; enough of them fill the server.
3. **Restore check**: This is taking a real backup and loading it into a fresh database, then checking the data is complete and correct. A backup nobody has restored is a hope, not a backup.
4. **Out of range**: This is a value with the right shape but too big for its column, like a 20-digit number for a `bigint` that holds 19.

## Step 1: one file that checks every route
<!-- bite: 3a239302-f8fb-4f32-8396-307eefa1b7c7 -->

Scenario: **submit every form empty**. Mama Put has dozens of routes that take a body. Writing an empty-form test for each would be dozens of tests, and the next route would be forgotten. API Docs with OpenAPI 2 already gave us a list of every route, `openapi/v2.json`, so one test walks it:

```ts
// scenarios/every-route.test.ts
const doc = JSON.parse(await readFile(new URL("../../openapi/v2.json", import.meta.url), "utf8"));

for (const [path, item] of Object.entries(doc.paths)) {
  for (const [method, op] of Object.entries(item as Record<string, any>)) {
    const url = path.replace(/\{[^}]+\}/g, "1");             // /v2/orders/{id} → /v2/orders/1
    if (op.requestBody) {
      test(`Submit every form empty: ${method.toUpperCase()} ${path}`, async () => {
        const res = await call(method, url, {}, op.security ? kemi.token : undefined);
        assert.ok([400, 403].includes(res.status), `got ${res.status}`);   // 403 when Kemi may not use it at all
      });
    }
  }
}
```

Next to it, part 1's signed-out walk (no token: `401`), and a third check that isn't a request at all: every `string` property in every request schema must have a `maxLength`. That one fails at the moment someone writes `z.string()` without `.max(...)`, before any customer pastes a novel.

![One test file walks the committed openapi/v2.json: every operation with a body gets an empty body and must answer 400 (or 401 first); every operation marked secured gets no token and must answer 401; every string field must have a maxLength; in this sample of 8 operations that is 6 empty-body checks, 6 no-token checks, and every text field already has a maximum, from Input Validation 1](../../../images/ex-openapi-walk.svg)

All three **held** on the first run: Input Validation 1 gave every field a schema and every text a maximum.

## Step 2: files and long text
<!-- bite: 35fd180f-d54e-41ef-8a9b-7f296ac183f7 -->

Scenarios: **upload the wrong file type**, **upload a file that is too large**, and **enter very long text**. Security 2 built the defences; these tests send what customers actually send, through the gateway:

```ts
test("Upload the wrong file type", async () => {
  const pdf = await readFile(fixture("menu.pdf"));                 // a real PDF, named like a photo
  const res = await upload(`/v2/menu/${dish.id}/photo`, "photo.jpg", "image/jpeg", pdf, mama.token);
  await expectProblem(400, "unsupported-image")(res);
});

test("Upload a file that is too large", async () => {
  const big = Buffer.alloc(6 * 1024 * 1024, 0xff);                 // 6 MB, three times the limit
  await expectProblem(413, "file-too-large")(await upload(`/v2/menu/${dish.id}/photo`, "jollof.jpg", "image/jpeg", big, mama.token));
});

test("Enter very long text", async () => {
  await post("/v2/menu", { name: "J".repeat(81), priceNaira: 1500 }, mama.token).then(expectStatus(400));      // 1 over max(80)
  await post("/v2/menu", { name: "J".repeat(100_000), priceNaira: 1500 }, mama.token).then(expectProblem(413, "body-too-large"));
});
```

The two long-text checks hit **different doors**. 81 characters is a valid request with one field too long, so zod answers `400`. 100,000 characters makes the whole body over Security 2's `20kb`, so `express.json()` refuses it before any of our code reads it. Both are right; the test pins down which door answers which.

All three **held**.

## Step 3: odd links and empty lists
<!-- bite: 659cc978-f69d-4705-84b4-6d374499f29f -->

Scenario: **visit missing or invalid URLs**. The tries: a route that doesn't exist, an order id that's a word, an order that isn't Kemi's, a short link that never existed, one that has ended, and an id that's a very big number.

```ts
test("Visit missing or invalid URLs", async () => {
  await get("/v2/nothing-here").then(expectProblem(404, "not-found"));
  await get("/v2/orders/abc", kemi.token).then(expectStatus(400));
  await get(`/v2/orders/${adasOrder.id}`, kemi.token).then(expectStatus(404));       // not hers: 404, not 403 (Authorization 2)
  await get("/l/zzzzzz").then(expectStatus(404));
  await get(`/l/${endedLink.code}`).then(expectStatus(410));
  await get("/v2/orders/12345678901234567890", kemi.token).then(expectStatus(400));
});
```

The last line **failed** with a `500`. Input Validation 1's id check is `/^\d+$/`: "only digits", which `12345678901234567890` is. But a Postgres `bigint` holds at most `9223372036854775807`, 19 digits, so the query fails with `22003 numeric_value_out_of_range`, which our error handler has never heard of, so it's a 500. A harmless mistake, but every one of those pages someone at night.

The fix is one shared schema for every id in a URL, used by every route:

```ts
// api/src/shared/ids.ts
export const IdParam = z.object({
  id: z.string().regex(/^[1-9]\d{0,17}$/, "The id must be a whole number"),   // 1 to 18 digits: always fits a bigint
});
```

Eighteen digits reach 999,999,999,999,999,999, which always fits; Mama Put won't make that many orders. And `DishIdSchema`, `OrderIdSchema` and the rest become `IdParam`, so the rule lives once.

Scenario: **check every empty state**. A brand-new customer asks for their orders, a search for `zobo` finds no dish, the kitchen board on a quiet morning. Each must answer `200` with `data: []` (and `next: null` where there are pages), never `404` and never a missing `data`. A list with nothing in it is still a list. This **held**.

## Step 4: double taps and refreshes
<!-- bite: 36dfdc17-b2c7-464e-a562-335fddc92dc3 -->

Scenario: **double-tap pay and submit buttons**. A phone that sends one tap twice sends the same `Idempotency-Key` twice, at the same instant:

```ts
test("Double-tap pay and submit buttons", async () => {
  const key = crypto.randomUUID();
  const body = { items: [{ dishId: jollof.id, quantity: 2 }] };
  const [a, b] = await Promise.all([1, 2].map(() => post("/v2/orders", body, kemi.token, { "Idempotency-Key": key })));
  assert.deepEqual([a.status, b.status].sort(), [201, 201]);
  assert.equal((await a.json()).data.id, (await b.json()).data.id);              // one order, told twice
  assert.equal(await countOrders(kemi.userId), 1);
  // ... and the same for POST /v2/orders/:id/payments: one payments row, one checkout link
});
```

Idempotency 2's middleware handles the race with its `INSERT … ON CONFLICT`: one request does the work, the other waits and gets the same answer. **Held**.

Scenario: **refresh during a payment**. Kemi lands on `payment-done?reference=…`, refreshes three times, and Paystack's webhook arrives in the middle. The test uses the fake Paystack from the load tests: it sends the webhook and fires three `GET`s at the return page at once. Afterwards: `orders.paid_at` set once, **one** ledger movement for the payment (Payments and Webhooks 4), **one** receipt. Payments and Webhooks 2's single `settle` does this whichever caller arrives first. **Held**.

## Step 5: slow and dropped connections
<!-- bite: d4ace774-39b1-4491-95e6-e55b36ac93ec -->

Scenario: **use a slow connection**. Not slow answers (Toxiproxy covered those), slow **requests**: a phone on one bar sending a photo, or someone sending headers a byte at a time on purpose. The test opens a raw socket to the gateway and dribbles:

```ts
test("Use a slow connection", async () => {
  const socket = net.connect(8080, "localhost");
  socket.write("POST /v2/menu HTTP/1.1\r\nHost: localhost\r\nContent-Length: 1000\r\n\r\n");
  const closedAfter = await dribble(socket, { byteEvery: 1000 });    // one byte a second until the server hangs up
  assert.ok(closedAfter < 10_000, `still open after ${closedAfter} ms`);
});
```

It **failed**: the socket stayed open for minutes. Security 2 set `requestTimeout` and `headersTimeout` on the API, but the gateway, written later, used plain `app.listen()`, which keeps Node's defaults: **300 seconds** for a request to arrive. The API was safe behind a gateway that wasn't. A few hundred dribbling phones could hold every gateway connection.

The fix gives the gateway the same limits, from config:

```ts
// gateway/src/server.ts
const server = http.createServer({
  requestTimeout: config.requestTimeoutMs,       // 30_000 in production
  headersTimeout: config.headersTimeoutMs,       // 10_000
  connectionsCheckingInterval: 2_000,            // how often Node looks; the default is every 30 s
}, app);
server.listen(config.port);
```

The scenario environment sets the timeouts to 5 and 3 seconds, so the test finishes in seconds. `requestTimeout` only covers the request **arriving**, so the kitchen stream and rider chat, which are long answers, aren't cut off.

Scenario: **disconnect halfway through an action**. The test sends `POST /v2/orders`, aborts the connection 20 ms later with an `AbortController`, then retries with the same key, as the app does when signal returns. There is exactly one order, and the retry gets it. The order and its outbox event are one transaction (Splitting Out a Microservice 2), so the server either finished or didn't; the key makes the retry safe either way. **Held**.

## Step 6: emails, errors and private data
<!-- bite: e0cfdcac-3864-4cba-b9b6-6826add0785e -->

Scenario: **check signup, payment and reset emails**. Using part 1's message file: sign up, pay, ask for a reset; expect three messages. The receipt and the reset arrived. The welcome **didn't**: Mama Put had never sent one. Nobody noticed because nobody missed it, but a signup with no email means a customer who mistyped their address finds out at their first receipt, after paying.

The fix follows the receipt's pattern: signup writes `customer.signed-up` (the user's id) to the outbox in its transaction; notifications plans a delivery with a new `welcome` template, category `transactional`, so it needs no marketing opt-in.

Scenario: **check that errors are recorded**. Cut Postgres with Toxiproxy from SLOs and Chaos 2 and ask for the menu. The answer must be a `5xx` problem with a request id and **nothing else**: no stack, no SQL, no table names. Then the scenario reads the API's log file and finds an `error` line with that same request id and the real cause. **Held**: Errors and Structured Responses 2's handler and Observability 1's logs did their jobs.

Scenario: **make sure private data is never sent**. A new customer places an order, then the test calls every `GET` they may use and searches every answer, at any depth, for forbidden keys (`passwordHash`, `tokenHash`, `tokenVersion`, `email` of anyone else) and for Ada's email and phone number. It also searches the log file for the password Kemi signed up with. Versioning 1's presenters and Observability 1's redaction mean nothing leaks. **Held**.

## Step 7: restoring a backup
<!-- bite: f3bfa379-477a-42a5-997b-c21906e90eea -->

Scenario: **restore a backup**. This one isn't a request; it's a script, `scenarios/restore-check.sh`, run by a scheduled CI job every Monday:

```bash
docker compose exec -T postgres pg_dump -U backup -Fc mamaput > /tmp/mamaput.dump
docker run -d --name restore-test -e POSTGRES_PASSWORD=x postgres:17
pg_restore --no-owner -d "$RESTORE_URL" /tmp/mamaput.dump
node scenarios/check-restored.ts "$RESTORE_URL"
```

`check-restored.ts` asks the questions a real restore needs answered: does the migration runner find **nothing** to apply (the schema is whole)? Do the row counts match the live database's counts taken at dump time? Does every ledger movement still **balance** to zero (Payments and Webhooks 4)? Does every order point at a user that exists? **Held**, and now it keeps being checked, instead of being assumed.

## Seeing the results
<!-- bite: 5175032c-383c-4b07-8598-45aefedebe68 -->

The fourteen, on their first run:

![Breaking It 2's 14 scenarios on their first run: 11 defences held (empty forms, file type and size, long text, empty states, double taps, refresh mid-payment, disconnects, error records, private data, the backup restore) and 3 found a gap: a 20-digit id giving a 500, the gateway's default timeouts, and no signup email](../../../images/ex-scenario-results.svg)

Eleven held and three didn't. Together with part 1, that's 21 server scenarios, 6 gaps found and fixed, and 21 tests that keep the other 15 defences honest. Notice **where** this part's gaps were: an old check meeting a new limit, a new service missing an old setting, and a feature nobody had listed. Gaps live at the seams.

## The TypeScript in this lesson
<!-- bite: 4eaac05a-bc4a-437f-818b-78250282428a -->

1. **`Object.entries(doc.paths)`**: gives `[key, value]` pairs for every path in the document, so two loops reach every operation.
2. **`path.replace(/\{[^}]+\}/g, "1")`**: replaces every `{name}` in a path with `1`; `[^}]+` means "one or more characters that aren't `}`".
3. **`` test(`... ${method.toUpperCase()} ${path}`, ...) ``**: a test made inside a loop, with a name that says which route failed.
4. **`http.createServer({ ... }, app)`**: an Express app is a function Node's server can call, so you build the server yourself when you need options `app.listen()` can't set.

## Your project so far
<!-- bite: 2e9be5b3-b729-4c9a-a0d5-2a50abf29e87 -->

```text
mama-put/
├── scenarios/
│   ├── every-route.test.ts              ← NEW: empty bodies, no tokens, maxLength, from openapi/v2.json
│   ├── input.test.ts                    ← NEW: files, long text, odd links, empty states
│   ├── money-and-networks.test.ts       ← NEW: double taps, refresh mid-payment, slow and dropped connections
│   ├── operations.test.ts               ← NEW: emails, error records, private data
│   ├── restore-check.sh · check-restored.ts   ← NEW: the weekly restore
│   └── fixtures/menu.pdf
├── .github/workflows/restore-check.yml  ← NEW: Mondays
├── contracts/events.ts                  ← customer.signed-up
├── api/src/
│   ├── shared/ids.ts                    ← NEW: IdParam, 1 to 18 digits
│   └── auth/                            ← signup writes customer.signed-up
├── gateway/src/server.ts                ← createServer with request and header timeouts
└── notifications/migrations/007_welcome_template.sql   ← NEW
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 02394f65-305d-428b-a72c-4b11e613332f -->

1. **Writing one empty-form test per route.** The next route is forgotten. Walk the OpenAPI document and every route is covered, including tomorrow's.
2. **Testing through the API's port instead of the gateway's.** The slow-connection gap was in the gateway; a test straight to the API passes.
3. **"Only digits" as an id check.** Shape isn't size. Limit the length so the database can always hold it.
4. **Calling a backup done when the dump file exists.** Restore it, regularly, and check the data inside.
5. **Deleting a passing scenario because "it never fails".** It never fails because the defence holds. The test is what keeps it holding.

## Check your understanding
<!-- bite: 64ece8a5-de3a-417a-a117-bd76294553c6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4b34a7c1" -->
   A route checks its id with `/^\d+$/` and looks it up in a Postgres `bigint` column, which holds at most `9223372036854775807`. A request asks for `/v2/dishes/99999999999999999999` (20 nines). What does the customer get?

   - [x] A 500, because the database refuses a number that big and the error handler doesn't know that error
   - [ ] A 400, because the regex refuses it
   - [ ] A 404, because there's no such dish
   - [ ] The dish with the biggest id

   <details><summary>Answer</summary>

   A 500. The regex only checks the shape (all digits), so it passes. Postgres then fails with `22003 numeric_value_out_of_range`, which isn't an `AppError` or a parser error, so it's treated as a bug. Limiting the id to 18 digits makes it a `400` before the database is asked.

   </details>

2. <!-- q: mcq id="7b60b4d6" -->
   The body limit is `20kb` and a dish name has `max(80)`. Which answers do a 90-character name and a 50,000-character name get?

   - [x] 90 characters: `400`; 50,000 characters: `413`
   - [ ] Both `400`
   - [ ] Both `413`
   - [ ] 90 characters: `413`; 50,000 characters: `400`

   <details><summary>Answer</summary>

   The 90-character body is tiny, so it reaches zod, which refuses one field: `400`. The 50,000-character body is over 20 KB, so `express.json()` refuses the whole request before zod runs: `413 body-too-large`.

   </details>

3. <!-- q: open id="51535542" -->
   The API had `requestTimeout` set since Security 2, yet the slow-connection scenario held a connection open for minutes. Why, and why didn't a test straight against the API find it?

   <details><summary>Answer</summary>

   Customers reach the gateway, not the API, and the gateway used `app.listen()` with Node's default of 300 seconds for a request to arrive. The gateway doesn't read bodies, so it held the dribbling connection itself; the API never saw it. A test against the API's own port goes around the gateway, so it tests a door customers never use.

   </details>

4. <!-- q: mcq id="a89ebb1b" -->
   Kemi's phone sends `POST /v2/orders` twice at the same instant with the same `Idempotency-Key`. With Idempotency 2's middleware, what's true afterwards?

   - [x] One order exists, and both requests got its id
   - [ ] Two orders exist, one is cancelled later
   - [ ] One order exists; the second request got `409`
   - [ ] One order exists; the second request got `500` from the unique index

   <details><summary>Answer</summary>

   One order, told twice. The middleware's `INSERT … ON CONFLICT` lets one request do the work; the other waits for it and replays the same answer, so the app sees the same `201` and order id both times.

   </details>

5. <!-- q: open id="2b9b1926" -->
   The nightly `pg_dump` has run without errors for a year. Why does Mama Put still run a weekly restore check, and name two things it checks besides "the restore finished".

   <details><summary>Answer</summary>

   A dump that was never restored might be empty, missing tables, made by the wrong user, or unusable with the current Postgres, and you'd find out on the worst day. The check restores into a fresh database and asks, for example: the migration runner finds nothing to apply; the row counts match the live counts at dump time; every ledger movement balances to zero; every order points at a user that exists.

   </details>

## Practice
<!-- bite: 4bdea046-0c3b-40ac-b67c-4adc64c87528 -->

1. Write `every-route.test.ts`: empty bodies, no tokens and `maxLength`, all from `openapi/v2.json`.
2. Write the input scenarios. Watch the 20-digit id fail, then add `IdParam` and use it in every route.
3. Write the money and network scenarios. Watch the slow connection fail, then give the gateway its timeouts.
4. Write the operations scenarios. Watch the signup email fail, then add `customer.signed-up` and the `welcome` template.
5. Write `restore-check.sh` and `check-restored.ts`, and the Monday CI job.

**Done when** `npm test -w scenarios` runs all 21 server scenarios (part 1's seven and this part's fourteen) against the running system through the gateway and they pass; reverting any one of the six fixes from the two parts makes exactly its scenario fail; and the restore check passes against a dump of your local database.

## Before moving on
<!-- bite: e6fee12f-122f-49c4-8ed3-90b545ea5997 -->

Your 25 scenarios now have a home each: 21 run as tests on every change, and 4 wait for a browser. Six gaps are closed, and the fifteen defences that held are now checked instead of trusted.

The system is now tested, measured and broken on purpose, but it still runs from `npm run dev` on your laptop. The gateway's timeout gap was a setting nobody checked at start-up. What does it take to make every setting checked, every service healthy-or-honest, and every shutdown polite?

**Next:** [[backend/frameworks/express/08-production/085-production-config-and-docker-1|Production Config and Docker 1: Config, Health and Shutdown]]. Every setting checked at start-up, health checks, polite shutdowns, and a database user that can't drop tables.

## Related
<!-- bite: 566c0583-1db9-499e-8c1e-5cbfb0420651 -->

- [[backend/15-testing-and-hardening/09-breaking-it-input/index|Breaking It: Input]] in the core: forms, files and links
- [[backend/15-testing-and-hardening/10-breaking-it-money-and-flaky-networks/index|Breaking It: Money and Flaky Networks]] in the core: double taps, refreshes and dropped signals
- [[backend/15-testing-and-hardening/11-breaking-it-operations/index|Breaking It: Operations]] in the core: emails, errors, private data and backups
- [[backend/frameworks/express/08-production/083-breaking-it-on-purpose-1|Previous: Breaking It on Purpose 1]]

## About this lesson
<!-- bite: 3a7320ce-ceed-4820-a206-dc859caf833f -->

**Level:** Advanced. Lesson 84, part 2 of 2 on breaking it on purpose, in [[backend/frameworks/express/index|Express]]. Covers 14 scenarios as tests through the gateway: one OpenAPI walk for empty bodies, missing tokens and `maxLength`; wrong file types, oversized files and long text at two different doors; odd links and an out-of-range id (fixed with one `IdParam`); empty states; double taps and refreshes mid-payment; a slow-request test that found the gateway on Node's 300-second default (fixed with `http.createServer` timeouts); dropped connections; the missing welcome email (fixed with `customer.signed-up`); error records; private data in answers and logs; and a weekly restore check. Added on 2026-12-10 as one of the missing Mama Put steps. Not run yet (see the subject's live-run list).
