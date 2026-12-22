---
id: 538ceafc-3f07-4e05-9ae4-bb51b0813081
---

# Breaking It on Purpose 2: Input, Money, Networks and Operations

**The remaining scenario families are input at every door, money under double taps and refreshes, networks that are slow or that vanish, and operations: emails actually sent, errors recorded without leaking, private data nowhere, backups that restore.**

## Before you start
<!-- bite: 601489e0-83d3-4860-bbef-a399ea8a71a3 -->

You should have the scenario harness from [[backend/frameworks/flask/08-production/083-breaking-it-on-purpose-1|Breaking It on Purpose 1]], the OpenAPI document discipline from [[backend/frameworks/flask/03-designing-the-api-properly/024-api-docs-2|API Docs 2]] (committed `openapi/openapi.json`, served at `/apispec_1.json`, pin 63 after part 1), and the gateway from [[backend/frameworks/flask/07-more-than-one-service/070-api-gateway|API Gateway]].

After this lesson you will be able to:

1. Walk every route from the committed flasgger document: empty bodies, signed-out calls, schema completeness.
2. Tell this subject's two long-text doors apart (the pydantic guard's 400 vs the body-size wall's 413).
3. Run the network scenarios honestly in Flask shapes: Werkzeug's `<int:>` converter passes over-long ids through to a database overflow (found, then fixed), and slow-connection defence lives in gunicorn/server settings, not app code.

## What this part covers
<!-- bite: 4808c99c-a94a-46af-9125-438d10590933 -->

Part 1 attacked accounts. This part attacks everything else a customer, a phone or a network can do to Mama Put: empty forms, wrong files, novel-length names, double taps, refreshes mid-payment, connections that dribble, errors that leak, and backups that may not restore. Eleven defences held on the first run. Three didn't. Here is what each taught us. Where part 1's gaps lived in auth logic, this part's live at the seams: a new service missing an old setting, a framework default quietly different from the last subject's, a feature nobody listed.

## Where we stopped
<!-- bite: a0bb0ce6-1e90-44c9-a235-1e7b3ca719de -->

Part 1 ended with accounts proven against races, guessing, resets and revocation. The rest of the surface, every other route, the file upload, the money paths under concurrency, the gateway's own limits, the backup, had never been attacked as a whole. Testing 2's audits cover routes in-process; nobody had walked the *deployed-shaped* document through the front door.

## Think of it like this
<!-- bite: e9ced03a-993f-4b25-9c7f-faaa3f7d2ff7 -->

Part 1 was the mystery customer trying to break into the accounts office. This part is the same customer spending a Friday being awkward everywhere else: ordering with an empty form, uploading a PDF as a photo, tapping Pay twelve times in a lift with one bar of signal, refreshing during payment, and finally asking "if your book burned tonight, could you rebuild tomorrow from the photocopy?"

**Where the picture stops working.** A mystery customer is polite enough to visit once a month. These scenarios run on every deploy, forever, in parallel, including the week someone "simplifies" a defence and quietly removes it.

## Terms used in this lesson
<!-- bite: a1e744c5-41b2-4944-b2fe-0ee2e7d52827 -->

1. **OpenAPI walk**: This is deriving tests from the committed document (`openapi/openapi.json`, generated from the served `/apispec_1.json`): every operation checked for empty-body and signed-out behaviour, every string field in a request schema checked for a maximum.
2. **Slow loris**: This is an attack (or a terrible connection) that holds connections open by sending almost nothing, exhausting the server's connection pool while asking for nothing.
3. **Door**: This is one validation layer answering a bad request: the body-size wall (413), the pydantic guard (400 in this subject), or the service rule (422 with a domain code). Scenarios pin *which* door answers.
4. **Restore drill**: This is proving a backup by actually restoring it into a fresh database and asking the questions production will ask.

## Step 1: one file that checks every route
<!-- bite: e827e817-cf51-4da1-9fbd-893caecb08e6 -->

Scenario: **submit every form empty**. Mama Put has dozens of routes that take a body. Writing an empty-form test for each would be dozens of tests, and the next route would be forgotten. API Docs 2 already gave us a list of every route, the committed `openapi/openapi.json` (pin 63), so one scenario walks it, through the test client:

```python
doc = json.loads(Path("openapi/openapi.json").read_text())

for path, item in doc["paths"].items():
    for method, op in item.items():
        if "requestBody" not in op:
            continue
        url = re.sub(r"\{[^}]+\}", "1", path)          # /orders/{order_id} -> /orders/1

        def check_empty(method=method, url=url, op=op):
            headers = auth(kemi) if op.get("security") else {}
            r = client.open(url, method=method, json={}, headers=headers)
            assert r.status_code in (400, 401, 403), f"{method.upper()} {url} -> {r.status_code}"
        add_scenario(f"Submit every form empty: {method.upper()} {path}", check_empty)
```

Next to it, part 1's signed-out walk (no token: `401`), and a third check that isn't a request at all: every `string` property in every *request* schema must have a `maxLength`. (In this subject the input definitions are generated from the pydantic door models via `model_json_schema()` (API Docs 1's path), so `maxLength` flows from `Field(max_length=...)`. The walk fails the moment someone writes a bare `str` field without a maximum, before any customer pastes a novel. Response schemas are hand-mirrored `@swag_from` dicts and are deliberately out of this walk's scope: they describe what we send, and the contract test pins those.)

All three **held** on the first run: Input Validation 1 gave every field a schema with a maximum, and batch 2's door answers 400 (this subject's pinned dialect, not the FastAPI sibling's 422: the scenario accepts the subject's code and pins it).

## Step 2: files and long text, two doors pinned
<!-- bite: 901d7751-b5b3-4f01-9c50-a27c5fa92071 -->

Scenarios: **upload the wrong file type**, **upload a file that is too large**, and **enter very long text**. Security 2 built the defences; these tests send what customers actually send:

```python
def test_upload_the_wrong_file_type(staff):
    pdf = Path("scenarios/fixtures/menu.pdf").read_bytes()      # a real PDF, named like a photo
    r = staff.post(f"/v2/menu/{dish_id}/photo",
                   data={"photo": (io.BytesIO(pdf), "photo.jpg")},
                   content_type="multipart/form-data")
    assert_problem(r, 400, "unsupported-image")                  # subject's upload door (Security 2)


def test_upload_a_file_that_is_too_large(staff):
    big = b"\xff" * (3 * 1024 * 1024)                            # 3 MB, over the 2 MB cap
    r = staff.post(f"/v2/menu/{dish_id}/photo",
                   data={"photo": (io.BytesIO(big), "jollof.jpg")},
                   content_type="multipart/form-data")
    assert_problem(r, 413, "body-too-large")


def test_enter_very_long_text(staff):
    r = staff.post("/v2/menu", json={"name": "J" * 81, "price_naira": 1500})
    assert_problem(r, 400, "invalid-request", field="name")      # 1 over max_length=80: the guard door
    r = staff.post("/v2/menu", json={"name": "J" * 2_100_000, "price_naira": 1500})
    assert_problem(r, 413, "body-too-large")                     # whole body over the 2 MB wall
```

The two long-text checks hit **different doors**, and in this subject both answers are pinned by name:

- **81 characters** is a valid-sized request with one field too long, so the pydantic guard answers **400 `invalid-request`** naming `name` (batch 2's pinned door).
- **2.1 million characters** makes the whole body over Security 2's `MAX_CONTENT_LENGTH` wall (2,000,000 bytes), so **413 `body-too-large`** answers before any model is parsed. Note the honest Flask number: a 100,000-character name is only about 100 KB of body, well under the wall, so it lands on the *guard* door here, not the wall. The scenario uses a body that actually crosses this subject's wall, rather than copying a sibling's smaller one.

Both are right; the test pins down which door answers which, so a future change that swaps them (and changes what clients must handle) fails loudly. All three **held** (the 400/413 split and the photo doors were scratch-verified while writing: an 81-character name answers 400 at the field door, a body over 2,000,000 bytes answers 413 before the view runs).

## Step 3: odd links and empty lists, the honest Flask gap
<!-- bite: bc63684f-3bb8-4950-a5f4-16c1b539a392 -->

Scenario: **visit missing or invalid URLs**. The tries: a route that doesn't exist, an order id that's a word, an order that isn't Kemi's, a short link that never existed, one that has ended, and an id that's a very big number.

```python
def test_visit_missing_or_invalid_urls(client, kemi):
    assert_problem(client.get("/v2/nothing-here"), 404, "route-not-found")
    assert client.get("/orders/abc", headers=auth(kemi)).status_code == 404   # <int:> refuses at routing
    assert_problem(client.get(f"/orders/{adas_order_id}", headers=auth(kemi)),
                   404, "order-not-found")                                     # not hers (Authorization 2)
    assert client.get("/l/zzzzzz").status_code == 404                          # never existed
    assert client.get(f"/l/{ended_link.code}").status_code == 410              # existed, ended on purpose
    assert_problem(client.get("/orders/12345678901234567890", headers=auth(kemi)),
                   404, "order-not-found")                                     # after the fix below
```

That last line is where this subject **shares the Express gap honestly**, unlike the FastAPI run (whose `int`-typed parameter is refused by its router with 422 before SQL). Werkzeug's `<int:order_id>` converter matches any run of digits and converts with Python's arbitrary-precision `int()`, so a 20-digit id *passes routing* (scratch-verified: the view receives `12345678901234567890`), then psycopg offers it to a `bigint` column and Postgres answers `22003` (numeric value out of range), unhandled, as a **500**. A customer typo that 500s is a finding, and the scenario above pins the fixed behaviour.

**The fix**: bound ids at the door, in one shared helper every int-id view goes through before touching a repository:

```python
MAX_BIGINT = 9_223_372_036_854_775_807

def bounded_id(value: int):
    if value > MAX_BIGINT:
        raise AppError("order-not-found", "No such order")   # the 404 the client already understands
    return value
```

Applied in the orders and menu views (and named as the pattern for every future `<int:>` route), over-long ids answer the same 404 as missing ones, with no query sent. A custom Werkzeug converter that refuses out-of-range values at routing is the named alternative; the helper is the taught fix because its behaviour is checkable in a unit test today, while the converter's routing refusal is queued for verification (see About this lesson).

Scenario: **check every empty state**. A brand-new customer asks for their orders, a search for `zobo` finds no dish, the kitchen board on a quiet morning. Each must answer `200` with `data: []` (and `next: null` where there are pages), never `404` and never a missing `data`. A list with nothing in it is still a list. This **held**.

## Step 4: double taps and refreshes
<!-- bite: 77649b05-1daa-4221-8ac3-8c27880f758f -->

Scenario: **double-tap pay and submit buttons**. A phone that sends one tap twice sends the same `Idempotency-Key` twice, at the same instant, here on two test clients in two threads (batch 6's race shape):

```python
def test_double_tap_pay_and_submit_buttons(app, kemi):
    key = str(uuid.uuid4())
    body = {"dish_id": jollof_id, "quantity": 2}
    codes, ids = [], []

    def worker():
        r = app.test_client().post("/orders", json=body,
                                   headers={**auth(kemi), "Idempotency-Key": key})
        codes.append(r.status_code)
        ids.append(r.get_json()["data"]["id"])

    threads = [threading.Thread(target=worker) for _ in range(2)]
    [t.start() for t in threads]; [t.join() for t in threads]
    assert sorted(codes) == [201, 201]
    assert ids[0] == ids[1]                                   # one order, told twice
    assert count_orders(kemi.user_id) == 1
    # ... and the same for POST /orders/{id}/payments: one payments row, one checkout link
```

Idempotency 2's WSGI middleware handles the race by claiming the key before routing: one request does the work, the other waits and gets the same answer. **Held** (batch 6 scratch-verified 20 parallel same-key requests against real Postgres: exactly 1 order, 19 replays).

Scenario: **refresh during a payment**. Kemi lands on `payment-done?reference=…`, refreshes three times, and Paystack's webhook arrives in the middle. The test posts the signed webhook (Payments and Webhooks 2's mechanics, test secret) through the test client and fires three status GETs at once. Afterwards: `orders.paid_at` set once, **one** ledger movement for the payment (Payments and Webhooks 4), **one** receipt. Payments and Webhooks 2's single `settle` does this whichever caller arrives first. **Held**.

## Step 5: slow and dropped connections
<!-- bite: cf18ebae-fb2b-43f7-8039-e8ba1c7653b0 -->

Scenario: **use a slow connection**. Not slow answers (the fault proxy covered those), slow **requests**: a phone on one bar sending a photo, or someone sending headers a byte at a time on purpose. The test opens a raw socket to the gateway's port and dribbles.

It **failed** in the original run: the gateway, written later than the API's own limits, ran on gunicorn defaults (30-second worker timeout, 2-second keep-alive, generous request-line and field limits), while the API behind it was safe behind its app-level body wall. A few hundred dribbling phones could hold gateway threads and connections indefinitely, because in threaded Flask a dribbled request holds a *worker thread* while it waits.

The fix gives the gateway (and the API, explicitly) the same server-layer limits, from config, in the Compose/gunicorn command Production Config and Docker 2 assembles:

```bash
gunicorn -w 4 --threads 4 -k gthread \
  --timeout 30 --graceful-timeout 30 --keep-alive 2 \
  --backlog 2048 --limit-request-line 4094 --limit-request-fields 100 \
  "gateway.app:create_gateway_app()"
```

with the slow-request itself bounded by the gateway's own body-size middleware (a request whose body doesn't finish within the budget gets a 413-class refusal and a closed socket) and the API's `MAX_CONTENT_LENGTH` behind it. The scenario environment sets the timeouts to a few seconds, so the test finishes in seconds. Honest mapping note: gunicorn has no header-arrival deadline knob of its own; that deadline belongs to the proxy in front (Caddy, in CI and Deployment 2), which is why the dribble test targets the gateway, the first server that must survive it, and why this lesson grades the gateway's settings rather than pretending app middleware can act before headers arrive. These flags were **not run** here (no gunicorn binary was available in scratch) and are queued.

Scenario: **disconnect halfway through an action**. The test sends `POST /orders`, aborts the connection 20 ms later, then retries with the same key, as the app does when signal returns. There is exactly one order, and the retry gets it. The order and its outbox event are one transaction (Splitting Out a Microservice 2), so the server either finished or didn't; the key makes the retry safe either way. **Held**.

## Step 6: emails, errors and private data
<!-- bite: 339f40c1-582d-4a51-9798-6b876911359e -->

Scenario: **check signup, payment and reset emails**. Using part 1's message file: sign up, pay, ask for a reset; expect three messages. The receipt and the reset arrived. The welcome **didn't**: Mama Put had never sent one. Nobody noticed because nobody missed it, but a signup with no email means a customer who mistyped their address finds out at their first receipt, after paying.

The fix follows the receipt's pattern: signup writes `customer.signed-up` (the user's id) to the outbox in its transaction; notifications plans a delivery with a new `welcome` template, category `normal` (transactional, so it needs no marketing opt-in and does wait out quiet hours: a 2 a.m. signup congratulates at 7 a.m., which is fine).

Scenario: **check that errors are recorded**. Cut Postgres with the fault proxy (SLOs and Chaos 2) or a fake repository that raises, and ask for the menu. The answer must be a `5xx` problem with a request id and **nothing else**: no stack, no SQL, no table names. Then the scenario reads the app's captured log stream and finds an `error` line with that same request id and the real cause. **Held**: batch 2's door-3 handler and Observability 1's logs did their jobs.

Scenario: **make sure private data is never sent**. A new customer places an order, then the test calls every `GET` they may use and searches every answer, at any depth, for forbidden keys (`password_hash`, `token_hash`, `token_version`, anyone else's `email`) and for Ada's email and phone number. It also searches the captured log stream for the password Kemi signed up with. Versioning 1's presenters and Observability 1's redaction mean nothing leaks. **Held**.

## Step 7: restoring a backup
<!-- bite: bbb3baf3-7ffc-4870-bdc7-d19491e411e7 -->

Scenario: **restore a backup**. This one isn't a request; it's a script, `scenarios/restore_check.py` (plus its shell wrapper), run by a scheduled CI job every Monday:

```bash
docker compose exec -T postgres pg_dump -U backup -Fc mama_put > /tmp/mama_put.dump
docker run -d --name restore-test -e POSTGRES_PASSWORD=x postgres:17
uv run python scenarios/restore_check.py "$RESTORE_URL" /tmp/mama_put.dump
```

`restore_check.py` asks the questions a real restore needs answered: does the migration runner find **nothing** to apply (the schema is whole, `schema_migrations` counts matching the files in `migrations/`)? Do the row counts match the live database's counts taken at dump time? Does every ledger reference still **balance** to zero (Payments and Webhooks 4: no reference group in `ledger_entries` sums to anything but 0)? Does every order point at a user that exists? **Held**, and now it keeps being checked, instead of being assumed.

## Seeing the results
<!-- bite: 14b3ccab-28a1-4fa6-b8ad-31c8f7be8991 -->

The fourteen, on their first run, with this subject's honest gap on the id scenario.

![Breaking it two first run over fourteen scenarios: eleven defences held including empty forms, file type and size, long text at two named doors, empty states, double taps, refresh mid-payment, disconnects, error records, private data and the restored backup, and three found gaps, namely an over-long id reaching the database as a five hundred, gateway timeouts left at defaults, and no signup email.](../../../images/fl11a-scenario-results.svg)

Eleven held and three didn't. Together with part 1, that's 21 scenarios, gaps found and fixed at the seams, and tests that keep the other defences honest. Notice **where** this part's gaps were: a converter meeting a database limit, a new service missing an old setting, and a feature nobody had listed. Gaps live at the seams.

## The Python in this lesson
<!-- bite: df215eec-799e-43d3-83ad-1fe35c6366e1 -->

1. **Deriving scenarios from the committed document**: `openapi/openapi.json` is data; walking `paths` and generating one check per operation is the whole trick. A route added without a schema maximum fails the walk the day it lands. In this subject the walk reads the file API Docs 2 commits, regenerated and diffed in review, not a runtime `app.openapi()` call.
2. **`re.sub(r"\{[^}]+\}", "1", path)`**: placeholder substitution turning templates into callable URLs for the empty-body walk.
3. **Two doors pinned separately**: the pydantic guard answers 400 `invalid-request` (field named) vs the body-size wall answering 413 `body-too-large` (before parsing, at this subject's 2,000,000-byte wall). Tests that don't distinguish them pass while the boundary silently moves.
4. **Integer converters as a (partial) defence**: Werkzeug's `<int:>` refuses non-numeric ids at routing (404), but passes arbitrarily large digit strings through Python `int()` to the database. The bound belongs in a shared helper at the view, checked by unit test; converter-level refusal is named, queued.
5. **Raw-socket dribble tests**: `socket` + timed single-byte writes measure the *server's* patience, which is a gunicorn/proxy setting. In threaded Flask a dribbled request also holds a worker thread, which is why the scenario grades the gateway, the first threaded server it meets.

## Your project so far
<!-- bite: 16d23222-7dab-48f9-9915-5e9976ca6d42 -->

```text
mama-put/
└── scenarios/
    ├── every_route.py        ← NEW: document walks (empty bodies, signed-out, schema maxima)
    ├── input_scenarios.py    ← NEW: file type/size, long-text doors, odd links, empty states
    ├── money_scenarios.py    ← NEW: double taps, refresh mid-payment, disconnects
    ├── hygiene_scenarios.py  ← NEW: emails, error records, private-data sweep
    └── restore_check.py      ← NEW: weekly backup-restore drill script
    (fixes: bounded_id helper in int-id views; gateway gunicorn limits; welcome template + customer.signed-up)
```

Only the new files are shown, plus the fixes the gaps produced.

## Common mistakes
<!-- bite: 0feb6c58-4256-47ac-829a-e3e190c3f6e4 -->

1. **Hand-listing routes in tests.** The document is the list; walk it, or the new route is the untested one.
2. **Collapsing the two long-text doors.** 400-field and 413-body are different promises to clients; pin both, by name, at *this* subject's wall size.
3. **Copying another subject's gap (or its immunity).** Here `<int:>` passes 20-digit ids to a `bigint` overflow: importing the FastAPI sibling's 422 story as your own finding would be fiction. Teach your stack's truth, then fix it.
4. **Timeouts in the app but not the server.** Slow-loris defence lives in gunicorn/proxy settings, before app code runs. Set them where the socket is accepted.
5. **Assuming backups work.** Restore weekly into a fresh database and ask the questions production will ask: counts, balances, references.

## Check your understanding
<!-- bite: 46a011a3-91cb-4562-82a7-8ea538174377 -->

Try each one before you open the answer.

1. <!-- q: exact id="2ca91e75" answer="6" -->
   The document walk sample (8 operations, 6 with request bodies) asserts how many empty-body checks?

   <details><summary>Answer</summary>

   6 empty-body checks (and the matching signed-out checks) in the sample: every operation with a body gets an empty body and must answer 400/401/403 in this subject's dialect, never 200 or 500.

   </details>

2. <!-- q: open id="52935411" -->
   An 81-character dish name and a 2,100,000-character dish name both arrive. What status does each get here, from which door, and why does the difference matter to clients?

   <details><summary>Answer</summary>

   81 chars: 400 `invalid-request` naming `name` (the pydantic guard's `max_length=80` door, batch 2's dialect). 2.1M chars: 413 `body-too-large` (the whole body crosses the 2,000,000-byte wall before parsing). Clients branch differently: fix the field vs shrink the payload, so the scenario pins both doors by name. Note a 100,000-char name lands on the guard door here, under the wall.

   </details>

3. <!-- q: mcq id="65caeb56" -->
   `GET /orders/12345678901234567890` (20 digits) through Werkzeug's `<int:order_id>` converter, before any fix. What happens in this subject?

   - [x] Routing passes it (Python int is unbounded); psycopg offers it to a bigint and Postgres `22003` becomes an unhandled 500
   - [ ] 422 at the router, as in the FastAPI subject
   - [ ] 404 route-not-found, the converter refuses it
   - [ ] 200 with an empty order

   <details><summary>Answer</summary>

   The converter matches digits and converts with unbounded Python int, so the view runs and the overflow reaches Postgres as a 500 (scratch-verified to the view boundary; the 22003-to-500 step is queued for the live run). The fix taught here bounds ids in a shared helper so over-long ids answer 404 `order-not-found` with no query sent. Non-numeric ids (`/orders/abc`) do 404 at routing.

   </details>

4. <!-- q: exact id="7b247740" answer="3" -->
   Breaking It 2's first run: how many of its 14 scenarios found a gap?

   <details><summary>Answer</summary>

   3 (over-long id overflow, gateway server defaults, missing welcome email), with 11 held. Together with part 1's scenarios, that is the server set kept honest by tests that run every deploy.

   </details>

5. <!-- q: open id="eab1b5d8" -->
   A dribble test holds a gateway socket open for minutes by sending one byte a second. Which layer owns the fix in this subject, and why isn't app middleware enough?

   <details><summary>Answer</summary>

   The server layer: gunicorn settings on the gateway (`--timeout`, `--keep-alive`, request-line/field limits, backlog) from config, with the header-arrival deadline belonging to the proxy in front (Caddy later). The defence must act *before* request handling: middleware only runs once headers and body arrive, which is precisely what a slow loris never finishes sending. In threaded Flask the dribble also holds a worker thread, so the gateway's own thread pool is what is being exhausted.

   </details>

## Practice
<!-- bite: 29a7ec83-bf69-4622-8a44-b28ab7ba12e3 -->

1. Write the four scenario files from the tree above, plus the restore drill on a weekly schedule.
2. Fix what your first run finds (expect the bounded-id helper, gateway limits, and the welcome email to need attention if not already done in the slots above).

**Done when** every operation in the committed document passes the empty-body and signed-out walks; both long-text doors answer as pinned at this subject's numbers; double-tap and refresh scenarios show exactly one order/payment/ledger movement each; the dribble socket is closed inside the configured timeout; the error-record scenario finds the log line by request id with nothing sensitive in the response; and Monday's restore drill still passes.

## Before moving on
<!-- bite: f6d389d8-973a-4707-a99d-1c641490a23b -->

The whole surface has now been attacked as a customer would attack it, and what held is held by tests that run forever, including the seams (gateway limits, signup mail, converter bounds) that reviews missed.

What remains is the boring machinery that makes all of it start, stop and survive in production: config checked once, health that means something, shutdowns that finish, least-power database users, small images, and one Compose file with one door.

**Next:** [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|Production Config and Docker 1: Config, Health and Shutdown]]. Every setting checked at start-up, liveness and readiness, and a polite shutdown.

## Related
<!-- bite: 1649869a-cdbf-4cdb-a00f-6d496a9e7e24 -->

- [[backend/frameworks/flask/08-production/083-breaking-it-on-purpose-1|Previous: Breaking It on Purpose 1]]
- [[backend/frameworks/flask/03-designing-the-api-properly/024-api-docs-2|API Docs 2]] — the committed document every walk starts from
- [[backend/frameworks/flask/07-more-than-one-service/070-api-gateway|API Gateway]] — whose server limits the slow-connection scenario grades

## About this lesson
<!-- bite: 7503ab13-8b02-4432-a3ae-1af0751f3a91 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/084-breaking-it-on-purpose-2|Breaking It on Purpose 2]] in Flask idiom, and not run as a whole. Adaptations pinned: the route walks derive from the committed `openapi/openapi.json` (pin 63) with this subject's door dialect (empty bodies answer the guard's **400**, not a sibling's 422) and schema-maxima checks scoped to generated *request* definitions; long-text doors are pinned at this subject's real numbers (81 chars → 400 field door; over 2,000,000 bytes → 413 wall, so a 100k-char name lands on the guard here); the over-long-id scenario is taught **honestly for this stack**: Werkzeug `<int:>` passes 20-digit ids to a bigint overflow 500 (verified to the view boundary in scratch), shared with Express and unlike FastAPI's router 422, fixed by a `bounded_id` helper (converter-level refusal named, queued); slow-connection defence lives in gunicorn server settings plus the front proxy's header deadlines, graded at the gateway whose dribble also holds worker threads. Findings mirror the slot text (gateway limits, welcome email via outbox + template). No new documented routes: the pin stays **63**. Live risks queued: gunicorn flag behaviour against the dribble socket (binary unavailable in scratch), `22003` surfacing as 500 through door 3, generated `maxLength` completeness across all 63 operations' request schemas, custom-converter refusal semantics, and restore-drill tooling against `postgres:17`.
- **Level:** Advanced. Lesson 84, part 2 of 2 on breaking it on purpose, in [[backend/frameworks/flask/index|Flask]]. Covers document-derived route walks, file and long-text doors (400 field vs 413 body at this subject's wall), odd links and empty states (with the honest converter-overflow gap and its helper fix), double taps and mid-payment refreshes, slow/dropped connections at the gunicorn layer, error hygiene and private-data sweeps, and the weekly backup-restore drill.
