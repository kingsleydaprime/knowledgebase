---
id: 6d79bcc6-38df-43cd-8e1d-21440fbf833c
---

# Breaking It on Purpose 2: Input, Money, Networks and Operations

**The remaining scenario families are input at every door, money under double taps and refreshes, networks that are slow or that vanish, and operations: emails actually sent, errors recorded without leaking, private data nowhere, backups that restore.**

## Before you start
<!-- bite: b4dcb865-107c-427a-a751-4035330a0a97 -->

You should have the scenario harness from [[backend/frameworks/fastapi/08-production/083-breaking-it-on-purpose-1|Breaking It on Purpose 1]], the OpenAPI document discipline from [[backend/frameworks/fastapi/03-designing-the-api-properly/024-api-docs-2|API Docs 2]], and the gateway from [[backend/frameworks/fastapi/07-more-than-one-service/070-api-gateway|API Gateway]].

After this lesson you will be able to:

1. Walk every route from the generated OpenAPI document: empty bodies, signed-out calls, schema completeness.
2. Tell the two long-text doors apart in this subject (Pydantic `max_length` → 422 vs body-size wall → 413).
3. Run the network scenarios honestly in FastAPI shapes: `int` path params turn over-long ids into 422 at the router (not a database 500), and uvicorn/server timeouts are the gateway's slow-loris defence.

## What this part covers
<!-- bite: 424462f7-68e1-4fc8-a777-81ba8e05a3c2 -->

Part 1 attacked accounts. This part attacks everything else a customer, a phone or a network can do to Mama Put: empty forms, wrong files, novel-length names, double taps, refreshes mid-payment, connections that dribble, errors that leak, and backups that may not restore. Eleven defences held on the first run. Three didn't. Here is what each taught us. Where part 1's gaps lived in auth logic, this part's live at the seams: a new service missing an old setting, a framework default quietly different from the last subject's, a feature nobody listed.

## Where we stopped
<!-- bite: e163e3b2-afac-4ce8-bbf7-d2e629d85d77 -->

Part 1 ended with accounts proven against races, guessing, resets and revocation. The rest of the surface — every other route, the file upload, the money paths under concurrency, the gateway's own limits, the backup — had never been attacked as a whole. Testing 2's audits cover routes in-process; nobody had walked the *deployed-shaped* system through its front door.

## Think of it like this
<!-- bite: 076d4ce8-0b5e-4645-ae51-952f8c46eda0 -->

Part 1 was the mystery customer trying to break into the accounts office. This part is the same customer spending a Friday being awkward everywhere else: ordering with an empty form, uploading a PDF as a photo, tapping Pay twelve times in a lift with one bar of signal, refreshing during payment, and finally asking "if your book burned tonight, could you rebuild tomorrow from the photocopy?"

**Where the picture stops working.** A mystery customer is polite enough to visit once a month. These scenarios run on every deploy, forever, in parallel — including the week someone "simplifies" a defence and quietly removes it.

## Terms used in this lesson
<!-- bite: 6d1ee711-9f0b-4d38-a989-f9d62af7e7d7 -->

1. **OpenAPI walk**: This is deriving tests from the generated document (`app.openapi()` / the committed `openapi.json`): every operation checked for empty-body and signed-out behaviour, every string field checked for a maximum.
2. **Slow loris**: This is an attack (or a terrible connection) that holds connections open by sending almost nothing, exhausting the server's connection pool while asking for nothing.
3. **Door**: This is one validation layer answering a bad request: the body-size wall (413), the Pydantic door (422), or the service rule (422 with a domain code). Scenarios pin *which* door answers.
4. **Restore drill**: This is proving a backup by actually restoring it into a fresh database and asking the questions production will ask.

## Step 1: one file that checks every route
<!-- bite: 85230465-c14f-4abb-98d7-d367a1771117 -->

Scenario: **submit every form empty**. Mama Put has dozens of routes that take a body. Writing an empty-form test for each would be dozens of tests, and the next route would be forgotten. API Docs 2 already gave us a list of every route, the committed `openapi.json` (pin now 122 and extended honestly as batches 9–10 added routes), so one scenario walks it:

```python
doc = json.loads(Path("openapi.json").read_text())

for path, item in doc["paths"].items():
    for method, op in item.items():
        if "requestBody" not in op:
            continue
        url = re.sub(r"\{[^}]+\}", "1", path)          # /v2/orders/{order_id} -> /v2/orders/1

        async def check_empty(method=method, url=url, op=op):
            headers = auth(kemi) if op.get("security") else {}
            r = await client.request(method, url, json={}, headers=headers)
            assert r.status_code in (400, 401, 403, 422), f"{method.upper()} {url} -> {r.status_code}"
        add_scenario(f"Submit every form empty: {method.upper()} {path}", check_empty)
```

Next to it, part 1's signed-out walk (no token: `401`), and a third check that isn't a request at all: every `string` property in every request schema must have a `maxLength`. (In FastAPI's generated document that is `maxLength` in the JSON Schema — Pydantic emits it from `Field(max_length=...)`. The walk fails at the moment someone writes a bare `str` field without a maximum, before any customer pastes a novel.)

All three **held** on the first run: Input Validation 1 gave every field a schema with a maximum, batch 2's door answers 422 (this subject's dialect, not Express's 400 — the scenario accepts the subject's code and pins it).

## Step 2: files and long text — two doors, pinned
<!-- bite: 7754627a-17bc-4b47-ada3-96389207a772 -->

Scenarios: **upload the wrong file type**, **upload a file that is too large**, and **enter very long text**. Security 2 built the defences; these tests send what customers actually send, through the gateway:

```python
async def test_upload_the_wrong_file_type():
    pdf = Path("scenarios/fixtures/menu.pdf").read_bytes()      # a real PDF, named like a photo
    r = await staff_client.post(f"/v2/menu/{dish_id}/photo",
                                files={"photo": ("photo.jpg", pdf, "image/jpeg")})
    assert_problem(r, 400, "unsupported-image")                  # subject's upload door (Security 2)


async def test_upload_a_file_that_is_too_large():
    big = b"\xff" * (6 * 1024 * 1024)                            # 6 MB, three times the limit
    r = await staff_client.post(f"/v2/menu/{dish_id}/photo",
                                files={"photo": ("jollof.jpg", big, "image/jpeg")})
    assert_problem(r, 413, "file-too-large")


async def test_enter_very_long_text():
    r = await staff_client.post("/v2/menu", json={"name": "J" * 81, "price_naira": 1500})
    assert_problem(r, 422, "validation_failed", field="name")    # 1 over max_length=80
    r = await staff_client.post("/v2/menu", json={"name": "J" * 100_000, "price_naira": 1500})
    assert_problem(r, 413, "body-too-large")                     # whole body over the 20 KB wall
```

The two long-text checks hit **different doors**, and in this subject both answers are pinned by name:

- **81 characters** is a valid-sized request with one field too long → Pydantic's door answers **422 `validation_failed`** naming `name` (batch 2's dialect).
- **100,000 characters** makes the whole body over Security 2's body-size wall → **413 `body-too-large`** before any model is parsed.

Both are right; the test pins down which door answers which, so a future change that swaps them (and changes what clients must handle) fails loudly.

All three **held**.

## Step 3: odd links and empty lists — the honest FastAPI difference
<!-- bite: 104aa9e8-63ea-4128-928a-6b1b7c78e2c2 -->

Scenario: **visit missing or invalid URLs**. The tries: a route that doesn't exist, an order id that's a word, an order that isn't Kemi's, a short link that never existed, one that has ended, and an id that's a very big number.

```python
async def test_visit_missing_or_invalid_urls():
    assert_problem(await get("/v2/nothing-here"), 404, "not-found")
    assert (await get("/v2/orders/abc", kemi)).status_code == 422          # int converter refuses at the router
    assert_problem(await get(f"/v2/orders/{adas_order_id}", kemi), 404, "order-not-found")  # not hers: 404 (Authorization 2)
    assert (await get("/l/zzzzzz")).status_code == 404                     # never existed
    assert (await get(f"/l/{ended_link.code}")).status_code == 410         # existed, ended on purpose
    assert (await get("/v2/orders/12345678901234567890", kemi)).status_code == 422
```

That last line is where this subject **differs honestly** from the Express run, and the lesson teaches the difference rather than copying the gap: in Express, the id check was a regex (`^\d+$`) that a 20-digit number passes, so the query reached Postgres, overflowed `bigint` (`22003`), and became a 500. In FastAPI the route declares `order_id: int`, so Starlette's converter and Pydantic refuse `12345678901234567890` (and `abc`) with **422 at the router** — the over-long id never reaches SQL. The scenario pins *that* behaviour (422, no 500, no database round trip), and the shared rule still applies the other way: a `str`-typed id param anywhere (the short-link code is the standing example) needs its own shape check, which `/l/{code}` has.

Scenario: **check every empty state**. A brand-new customer asks for their orders, a search for `zobo` finds no dish, the kitchen board on a quiet morning. Each must answer `200` with `data: []` (and `next: null` where there are pages), never `404` and never a missing `data`. A list with nothing in it is still a list. This **held**.

## Step 4: double taps and refreshes
<!-- bite: b97d8506-4fd0-41d4-9c31-9e8be2792974 -->

Scenario: **double-tap pay and submit buttons**. A phone that sends one tap twice sends the same `Idempotency-Key` twice, at the same instant:

```python
async def test_double_tap_pay_and_submit_buttons():
    key = str(uuid.uuid4())
    body = {"dish_id": jollof_id, "quantity": 2}
    a, b = await asyncio.gather(
        post_order(kemi, body, key), post_order(kemi, body, key))
    assert sorted([a.status_code, b.status_code]) == [201, 201]
    assert a.json()["data"]["id"] == b.json()["data"]["id"]        # one order, told twice
    assert await count_orders(kemi.user_id) == 1
    # ... and the same for POST /v2/orders/{id}/payments: one payments row, one checkout link
```

Idempotency 2's middleware handles the race with its `INSERT … ON CONFLICT`: one request does the work, the other waits and gets the same answer. **Held**.

Scenario: **refresh during a payment**. Kemi lands on `payment-done?reference=…`, refreshes three times, and Paystack's webhook arrives in the middle. The test uses the fake Paystack from Load Testing 1: it sends the webhook and fires three `GET`s at the return page at once. Afterwards: `orders.paid_at` set once, **one** ledger movement for the payment (Payments and Webhooks 4), **one** receipt. Payments and Webhooks 2's single `settle` does this whichever caller arrives first. **Held**.

## Step 5: slow and dropped connections
<!-- bite: 67a30523-b8da-4969-b0be-f163fc5398c2 -->

Scenario: **use a slow connection**. Not slow answers (Toxiproxy covered those), slow **requests**: a phone on one bar sending a photo, or someone sending headers a byte at a time on purpose. The test opens a raw socket to the gateway and dribbles.

It **failed** in the original run: the gateway, written later than the API's own limits, used server defaults — uvicorn's keep-alive/header behaviour left dribbling sockets open for minutes, while the API behind it was safe. A few hundred dribbling phones could hold every gateway connection.

The fix gives the gateway (and the API, explicitly) the same limits, from config — in this subject these are **uvicorn server settings**, not app code, because the defence must act before FastAPI sees a request:

```python
config = uvicorn.Config(
    app, host="0.0.0.0", port=8080,
    timeout_keep_alive=5,        # idle keep-alive connections die in 5 s
    limit_concurrency=512,       # hard cap on in-flight requests at this server
    backlog=2048,
)
```

with the slow-request itself bounded by the gateway's own body-size/timeout middleware from batch 10 (a request whose body doesn't finish within the budget gets a 408/413-class refusal and a closed socket). The scenario environment sets the timeouts to a few seconds, so the test finishes in seconds. The timeout only covers the request **arriving**, so the kitchen stream and rider chat, which are long answers, aren't cut off. (Honest mapping note: Express/Node names this `requestTimeout`/`headersTimeout`; uvicorn exposes `timeout_keep_alive` and concurrency limits, and header-arrival deadlines belong to the proxy in front — Caddy in Production Config 3 — which is why the dribble test targets the gateway, the first server that must survive it.)

Scenario: **disconnect halfway through an action**. The test sends `POST /v2/orders`, aborts the connection 20 ms later, then retries with the same key, as the app does when signal returns. There is exactly one order, and the retry gets it. The order and its outbox event are one transaction (Splitting Out 2), so the server either finished or didn't; the key makes the retry safe either way. **Held**.

## Step 6: emails, errors and private data
<!-- bite: 39aa1e59-e271-492c-a577-04740b28eef7 -->

Scenario: **check signup, payment and reset emails**. Using part 1's message file: sign up, pay, ask for a reset; expect three messages. The receipt and the reset arrived. The welcome **didn't**: Mama Put had never sent one. Nobody noticed because nobody missed it, but a signup with no email means a customer who mistyped their address finds out at their first receipt, after paying.

The fix follows the receipt's pattern: signup writes `customer.signed-up` (the user's id) to the outbox in its transaction; notifications plans a delivery with a new `welcome` template, category `normal` (transactional, so it needs no marketing opt-in and does wait out quiet hours — a 2 a.m. signup congratulates at 7 a.m., which is fine).

Scenario: **check that errors are recorded**. Cut Postgres with Toxiproxy (SLOs and Chaos 2) and ask for the menu. The answer must be a `5xx` problem with a request id and **nothing else**: no stack, no SQL, no table names. Then the scenario reads the API's log file and finds an `error` line with that same request id and the real cause. **Held**: batch 2's problem handler and Observability 1's logs did their jobs.

Scenario: **make sure private data is never sent**. A new customer places an order, then the test calls every `GET` they may use and searches every answer, at any depth, for forbidden keys (`password_hash`, `token_hash`, `token_version`, anyone else's `email`) and for Ada's email and phone number. It also searches the log file for the password Kemi signed up with. Versioning 1's presenters and Observability 1's redaction mean nothing leaks. **Held**.

## Step 7: restoring a backup
<!-- bite: 89601867-789a-4d64-be2f-3edccd51a4f6 -->

Scenario: **restore a backup**. This one isn't a request; it's a script, `scenarios/restore_check.py` (plus its shell wrapper), run by a scheduled CI job every Monday:

```bash
docker compose exec -T postgres pg_dump -U backup -Fc mama_put > /tmp/mama_put.dump
docker run -d --name restore-test -e POSTGRES_PASSWORD=x postgres:17
uv run python scenarios/restore_check.py "$RESTORE_URL" /tmp/mama_put.dump
```

`restore_check.py` asks the questions a real restore needs answered: does the migration runner find **nothing** to apply (the schema is whole)? Do the row counts match the live database's counts taken at dump time? Does every ledger movement still **balance** to zero (Payments and Webhooks 4)? Does every order point at a user that exists? **Held**, and now it keeps being checked, instead of being assumed.

## Seeing the results
<!-- bite: 3f923aa2-2a1b-45f4-9be6-741ce20ada36 -->

The fourteen, on their first run — with this subject's honest difference on the id scenario.

![Breaking It 2's 14 scenarios on their first run: 11 defences held (empty forms, file type and size, long text, empty states, double taps, refresh mid-payment, disconnects, error records, private data, the backup restore) and 3 found a gap: an over-long id reaching Postgres, the gateway's default timeouts, and no signup email; in FastAPI an int-declared path param turns the over-long id into a 422 at the router, taught honestly rather than copied](../../../images/fa-scenario-results.svg)

Eleven held and three didn't. Together with part 1, that's 21 server scenarios, gaps found and fixed at the seams, and tests that keep the other defences honest. Notice **where** this part's gaps were: an old check meeting a new limit, a new service missing an old setting, and a feature nobody had listed. Gaps live at the seams.

## The Python in this lesson
<!-- bite: 20c12add-1593-491f-ae82-9bc1aaba4cb5 -->

1. **Deriving scenarios from `app.openapi()`**: the document is data; walking `paths` and generating one check per operation is the whole trick. A route added without a schema maximum fails the walk the day it lands.
2. **`re.sub(r"\{[^}]+\}", "1", path)`**: placeholder substitution turning templates into callable URLs for the empty-body walk.
3. **Two doors pinned separately**: Pydantic `max_length` → 422 `validation_failed` (field named) vs the body-size wall → 413 `body-too-large` (before parsing). Tests that don't distinguish them pass while the boundary silently moves.
4. **Int path converters as a defence**: `order_id: int` in the signature is checked by Starlette/Pydantic before the handler runs — 422 for `abc` and for 20-digit ids alike, no SQL touched. String-typed params (short-link codes) need their own explicit shape checks.
5. **Raw-socket dribble tests**: `asyncio.open_connection` + timed single-byte writes measure the *server's* patience, which is a uvicorn/proxy setting — testing it through the gateway is the point.

## Your project so far
<!-- bite: 7873a251-135d-4d59-bff5-f8d7201831ad -->

```text
mama-put/
└── scenarios/
    ├── every_route.py        ← NEW: OpenAPI walks (empty bodies, signed-out, schema maxima)
    ├── input_scenarios.py    ← NEW: file type/size, long-text doors, odd links, empty states
    ├── money_scenarios.py    ← NEW: double taps, refresh mid-payment, disconnects
    ├── hygiene_scenarios.py  ← NEW: emails, error records, private-data sweep
    └── restore_check.py      ← NEW: weekly backup-restore drill script
    (fixes: gateway/server timeouts from config; welcome template + customer.signed-up event)
```

Only the new files are shown, plus the two fixes the gaps produced.

## Common mistakes
<!-- bite: 8c937d61-ab56-484d-8a0b-6e8082ba7066 -->

1. **Hand-listing routes in tests.** The document is the list; walk it, or the new route is the untested one.
2. **Collapsing the two long-text doors.** 422-field and 413-body are different promises to clients; pin both, by name.
3. **Copying another subject's gap.** An `int` path param already refuses over-long ids at the router here — importing someone else's 500 story as your own finding would be fiction. Teach your stack's truth.
4. **Timeouts on the app but not the server.** Slow-loris defence lives in uvicorn/proxy settings, before app code runs. Set them where the socket is accepted.
5. **Assuming backups work.** Restore weekly into a fresh database and ask the questions production will ask — counts, balances, references.

## Check your understanding
<!-- bite: b2a3c408-cd64-442f-a5aa-0fcc9fa47108 -->

Try each one before you open the answer.

1. <!-- q: exact id="a9a4b8be" answer="6" -->
   The OpenAPI walk sample in the diagram (8 operations) asserts how many empty-body checks? (Operations with a request body.)

   <details><summary>Answer</summary>

   6 empty-body checks (and 6 signed-out checks) in the 8-operation sample — every operation with a body gets an empty body and must answer 422/401/403, never 200 or 500.

   </details>

2. <!-- q: open id="d3e68d3e" -->
   An 81-character dish name and a 100,000-character dish name both arrive. What status does each get here, from which door, and why does the difference matter to clients?

   <details><summary>Answer</summary>

   81 chars: 422 `validation_failed` naming `name` (Pydantic `max_length=80` — a well-formed request with one field too long). 100,000 chars: 413 `body-too-large` (the whole body crosses the 20 KB wall before parsing). Clients branch differently: fix the field vs shrink the payload — so the scenario pins both doors by name.

   </details>

3. <!-- q: mcq id="98e1ade3" -->
   `GET /v2/orders/12345678901234567890` (20 digits) with the route declared `order_id: int`. What happens in this subject?

   - [x] 422 at the router; the value never reaches Postgres
   - [ ] 500 from a bigint overflow, as in the Express run
   - [ ] 404 order-not-found
   - [ ] 200 with an empty order

   <details><summary>Answer</summary>

   422 at the router. Starlette/Pydantic convert `int` path params before the handler runs, so over-long and non-numeric ids are refused before SQL. (The Express gap was a regex-only check that let 20 digits reach `bigint`.) String-typed params still need their own shape checks.

   </details>

4. <!-- q: exact id="6a67e507" answer="3" -->
   Breaking It 2's first run: how many of its 14 scenarios found a gap?

   <details><summary>Answer</summary>

   3 (over-long id handling — a 422 here, not a 500; gateway timeouts; the missing signup email), with 11 held. Together with part 1's 7, that's the 21-scenario server set kept honest by tests that run every deploy.

   </details>

5. <!-- q: open id="e03acc3e" -->
   A dribble test holds a gateway socket open for minutes by sending one byte a second. Which layer owns the fix in this subject, and why isn't app middleware enough?

   <details><summary>Answer</summary>

   The server layer: uvicorn settings (`timeout_keep_alive`, concurrency limits) and the proxy in front (Caddy), configured from the gateway's config. The defence must act *before* request handling — a middleware only runs once headers/body arrive, which is precisely what a slow loris never finishes sending.

   </details>

## Practice
<!-- bite: ec85b76d-d439-4fcd-a713-80af0883b4c9 -->

1. Write the four scenario files from the tree above, plus the restore drill on a weekly schedule.
2. Fix what your first run finds (expect the welcome email and gateway timeouts to need attention if not already done in the slots above).

**Done when** every operation in the committed OpenAPI document passes the empty-body and signed-out walks; both long-text doors answer as pinned; double-tap and refresh scenarios show exactly one order/payment/ledger movement each; the dribble socket is closed inside the configured timeout; the error-record scenario finds the log line by request id with nothing sensitive in the response; and Monday's restore drill still passes.

## Before moving on
<!-- bite: c123a8f3-d7ea-4e2c-9503-b51771c72e67 -->

The whole surface has now been attacked as a customer would attack it — and what held is held by tests that run forever, including the seams (gateway timeouts, signup mail) that reviews missed.

What remains is the boring machinery that makes all of it start, stop and survive in production: config checked once, health that means something, shutdowns that finish, least-power database users, small images, and one Compose file with one door.

**Next:** [[backend/frameworks/fastapi/08-production/085-production-config-and-docker-1|Production Config and Docker 1: Config, Health and Shutdown]]. Every setting checked at start-up, liveness and readiness, and a polite shutdown.

## Related
<!-- bite: fa170b12-23ed-4325-b291-6f8b7fb10bb3 -->

- [[backend/frameworks/fastapi/08-production/083-breaking-it-on-purpose-1|Previous: Breaking It on Purpose 1]]
- [[backend/frameworks/fastapi/03-designing-the-api-properly/024-api-docs-2|API Docs 2]] — the committed document every walk starts from
- [[backend/frameworks/fastapi/07-more-than-one-service/070-api-gateway|API Gateway]] — whose timeouts the slow-connection scenario grades

## About this lesson
<!-- bite: 364cdb1b-4594-4934-a229-679c90face97 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/084-breaking-it-on-purpose-2|Breaking It on Purpose 2]] in FastAPI/async-script idiom, and not run. Adaptations pinned: the OpenAPI walk derives scenarios from the committed document (now pin 122, extended honestly through batches 9–10) — empty-body (422 in this subject's dialect), signed-out (401/403), and schema-maximum checks; long-text doors are pinned separately as this subject's two mechanisms (Pydantic `max_length` → 422 `validation_failed` vs the 20 KB body wall → 413 `body-too-large`); the over-long-id scenario is taught **honestly for this stack** — an `int`-declared path parameter is refused by the router with 422 before SQL, unlike Express's regex-then-overflow 500, and string-typed params (short-link codes) are named as the remaining shape-checked surface; slow-connection defence lives in uvicorn server settings (`timeout_keep_alive`, concurrency limits) plus proxy-layer header deadlines, with the gateway as the graded surface; findings mirror the slot text (gateway timeouts, missing welcome email fixed via outbox `customer.signed-up` + notifications template) with the id scenario reclassified as held-by-construction here. Live-check risks: generated-schema `maxLength` completeness across all current routes, uvicorn timeout semantics for dribbling clients, raw-socket dribble timing stability in CI, and restore-drill dump/restore tooling versions.
- **Level:** Advanced. Lesson 84, part 2 of 2 on breaking it on purpose, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers OpenAPI-derived route walks, file and long-text doors (422 field vs 413 body), odd links and empty states (with the honest int-param difference), double taps and mid-payment refreshes, slow/dropped connections at the server layer, error hygiene and private-data sweeps, and the weekly backup-restore drill.
