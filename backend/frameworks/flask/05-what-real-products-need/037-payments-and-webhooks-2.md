---
id: 629527f6-8fef-4f40-b488-fe9cf18b0047
---

# Payments and Webhooks 2: Receiving Paystack's Webhook

**Receiving a webhook means exposing one route that another system calls when something happens on its side, verifying that the call really is from them, doing the work exactly once, and answering 200 fast enough that they stop retrying.**

## Before you start
<!-- bite: f6465772-3cfa-4986-a8fc-f02ee9c8d580 -->

You should have the payments table, the Paystack client and `settle` from [[backend/frameworks/flask/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1: Starting a Checkout]], with `orders.paid_at` in the order dicts.

After this lesson you will be able to:

1. Receive Paystack's webhooks in Flask: read the raw body with `request.get_data()` before any parsing, check the signature, and mark an order paid exactly once, however many times the webhook arrives.
2. Test webhooks on your own laptop through a tunnel, or by signing one yourself.
3. Check a payment yourself as a backup, through Paystack's verify call, and stop the kitchen cooking unpaid orders.

## What receiving a webhook means
<!-- bite: 9a032b9c-f8c4-44aa-a19c-256be12d10b8 -->

Ada has paid on Paystack's page. So how does our server find out, how does it know the message really came from Paystack, and what if the message arrives three times? Payments are the first place you meet this, because the money moved somewhere you cannot see.

This is part 2 of 3. We receive Paystack's `charge.success`, check it, settle once, and add the verify-call backup. Part 3 sends our own webhooks out.

## Where we stopped
<!-- bite: ae25c60e-2244-46ab-9598-199c4bb6633b -->

Part 1 left a customer at Paystack's page with a live checkout link. When she pays, nothing on our side changes — the order stays unpaid forever, unless Paystack tells us.

## Terms used in this lesson
<!-- bite: 2e6b4e22-aafe-4efb-a8c7-f5a13fd213b3 -->

1. **Signature**: This is also called an **HMAC**. It is a hash of the exact request body, made with a secret only Paystack and we share. If the signature matches, the request really is from Paystack, byte for byte.
2. **Raw body**: This is the request body exactly as it arrived, before any parsing. Signatures are computed over raw bytes, so re-serialising parsed JSON (different whitespace, different key order) breaks them — the raw-body problem below.
3. **Event id**: This is Paystack's name for one charge: `data.id`, unique per transaction. Paired with the event name it is our dedupe key for "have we handled this exact webhook".

## Step 1: receiving the webhook
<!-- bite: 18a24314-a1a6-4771-90fa-0f6113d744b1 -->

When the payment succeeds, Paystack sends a POST to the webhook URL you set in its dashboard (Settings → API Keys & Webhooks). The body looks like this, trimmed:

```json
{
  "event": "charge.success",
  "data": {
    "id": 4099260516,
    "reference": "mp-42-0c9e2b7e-3f4a-4d61-9a55-1d2b8e6f7a10",
    "amount": 300000,
    "currency": "NGN",
    "status": "success"
  }
}
```

And one header that matters: `x-paystack-signature`. Paystack computes it as the **HMAC SHA-512** of the exact body bytes, using your secret key, written as hex. We compute the same thing. If they match, only someone with our secret key could have made this request, and that's Paystack.

### The raw body problem — Flask's version

Here's the catch, and it is the mirror image of Idempotency 2's. There, the decision lived *outside* Flask at the WSGI layer, so we read `environ["wsgi.input"]` ourselves and replayed the bytes into a fresh stream for the view. Here the route is a plain Flask view, and Flask is on our side: `request.get_data()` reads the body and **caches** it, so we can verify the exact bytes first and still parse afterwards from the same cache. The one rule is order: call `get_data()` before anything calls `get_json()`. This route declares no parsed body at all — no `parse_body`, no `request.get_json()` — so nothing consumes the stream before the signature check. The handler does the order of operations by hand:

1. Read raw bytes (`request.get_data()` — cached by Werkzeug, safe to call again).
2. Verify HMAC-SHA512 over those exact bytes.
3. Only then `json.loads` and validate with Pydantic models.

One placement note: this blueprint lives **outside** every versioned mount, registered once in `create_app` at `/webhooks/paystack`. Our API versions describe *our* shapes; this route receives Paystack's shape, which we don't control. It also sits under the body-size limit from Security 2 (a Paystack payload is a few hundred bytes; the 2 MB wall is headroom here, not a constraint). And it is deliberately **not** in the idempotency middleware's scope: Paystack sends no `Idempotency-Key` and no bearer token, so the WSGI middleware passes it through untouched to the view's own signature gate.

It is also deliberately undocumented: no `@swag_from`, so flasgger does not put Paystack's shape in our served spec — the contract pin counts our promises, and this route promises Paystack nothing.

### Checking the signature

`app/shared/signatures.py`:

```python
import hashlib
import hmac


def hmac_hex(algorithm: str, secret: str, message: bytes) -> str:
    return hmac.new(secret.encode(), message, getattr(hashlib, algorithm)).hexdigest()


def same_hex(a: str, b: str) -> bool:
    try:
        x, y = bytes.fromhex(a), bytes.fromhex(b)
    except ValueError:
        return False
    return len(x) > 0 and len(x) == len(y) and hmac.compare_digest(x, y)
```

Why not just `a == b`? Because `==` on strings stops comparing at the first difference in CPython's implementation, so a wrong signature that starts with the right characters takes a tiny bit longer to reject than one that's wrong from the first character. With enough attempts and careful timing, an attacker can use that difference to discover the right signature one character at a time. `hmac.compare_digest` always compares every byte, so it takes the same time whatever the answer. The length check first is what `compare_digest` needs to stay safe, and `bytes.fromhex` on garbage like `"not hex!"` raises `ValueError`, caught above.

### The webhook route

`app/payments/paystack_webhook.py`:

```python
import hashlib
import hmac
import json

from flask import Blueprint, Response, request
from pydantic import BaseModel, ValidationError

from app.payments.paystack import SeenPayment
from app.shared.errors import AppError
from app.shared.signatures import same_hex


class _Charge(BaseModel):
    id: int
    reference: str
    amount: int
    currency: str
    status: str


class _Envelope(BaseModel):
    event: str
    data: dict


def create_paystack_webhook_blueprint(secret_key: str, payments_service, received_events):
    webhook_bp = Blueprint("paystack_webhooks", __name__, url_prefix="/webhooks/paystack")

    @webhook_bp.post("")
    def paystack_webhook():
        # 1. Is it really from Paystack? (exact raw bytes, before any parsing)
        raw = request.get_data()
        signature = request.headers.get("x-paystack-signature", "")
        expected = hmac.new(secret_key.encode(), raw, hashlib.sha512).hexdigest()
        if not same_hex(expected, signature):
            raise AppError("unauthenticated", "bad-webhook-signature", "The webhook signature is not valid.")

        # 2. Only now, parse it. (Our door dialect: a signed but malformed body is a 400.)
        try:
            envelope = _Envelope.model_validate(json.loads(raw))
        except (ValueError, ValidationError):
            raise AppError("invalid", "bad-webhook-body", "Unexpected webhook body.")
        event, data = envelope.event, envelope.data

        # 3. Events we don't handle: say "thanks", or Paystack keeps resending them.
        if event != "charge.success":
            return Response(status=200)

        charge = _Charge.model_validate(data)
        event_key = f"{event}:{charge.id}"

        # 4. Seen it already? Then we're done.
        if received_events.has("paystack", event_key):
            return Response(status=200)

        # 5. Do the work (safe to repeat), THEN record it.
        payments_service.settle(
            charge.reference,
            SeenPayment(
                succeeded=charge.status == "success",
                amount_kobo=charge.amount,
                currency=charge.currency,
            ),
        )
        received_events.record("paystack", event_key)
        return Response(status=200)

    return webhook_bp
```

Read it top to bottom; the order is the security.

1. **Signature first, before anything else.** Before parsing, before looking up anything. An unsigned request gets a 401 and costs us one hash.
2. **Parse only after.** We never run `json.loads` on bytes from a stranger and trust the result. (A bad body that *is* signed by Paystack would be very strange; in this subject's door dialect it answers 400 `bad-webhook-body`, the same dialect the pydantic guard speaks, and it shows in our logs.)
3. **Answer 200 to events we don't care about.** Paystack sends other events too: transfers, refunds, subscriptions. If we answered 404, Paystack would think delivery failed and retry for days.
4. **Skip what we've handled.** Paystack's events don't carry their own event id, so we make a key from the event name and the charge's id, which is unique per transaction.
5. **Work first, record second.** This order is deliberate. If we recorded "handled" first and then crashed before `settle`, Paystack's retry would be skipped as "seen", and Ada's payment would be lost forever. Working first means the worst case is doing the work twice, and `settle` is built to be safe twice (the conditional `UPDATE` from part 1).

Which shows something important: the received-events table is a shortcut, not the real protection. The real protection is that `settle` is idempotent by itself. The table just saves us repeating work. Whenever you handle a webhook, ask "what if this exact one arrives twice, at the same time?", and make sure the answer is "nothing bad".

Two Flask spellings to notice in passing, because they bite everyone once: the bare ack is `Response(status=200)` — Flask's response constructor takes `status=`, not the `status_code=` some other frameworks use, and the wrong spelling is a `TypeError` turned into a 500 by the catch-all handler (which is exactly how it was caught while this lesson was verified). And the blueprint factory takes the secret and services as arguments, like every other factory in this subject: no globals, so tests inject a test secret and in-memory stores.

`app/payments/received_events.py` is two small queries:

```python
class PgReceivedEvents:
    def __init__(self, pool):
        self._pool = pool

    def has(self, provider: str, event_key: str) -> bool:
        with self._pool.connection() as conn:
            row = conn.execute(
                "SELECT 1 FROM webhook_events_received WHERE provider = %s AND event_key = %s",
                (provider, event_key),
            ).fetchone()
            return row is not None

    def record(self, provider: str, event_key: str) -> None:
        with self._pool.connection() as conn:
            conn.execute(
                "INSERT INTO webhook_events_received (provider, event_key) VALUES (%s, %s) "
                "ON CONFLICT DO NOTHING",
                (provider, event_key),
            )
            conn.commit()
```

### Answer fast

Paystack waits only a short time for our 200. If we're slow, it counts as failed and sends it again. Our handler does two quick queries, so we're fine. But if handling a payment ever means sending an email, a receipt PDF, and a notification, don't do it here. Record the payment, answer 200, and do the slow work afterwards, as a background job. That's [[backend/frameworks/flask/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]], two lessons on.

## Seeing the webhook checked
<!-- bite: bf68d73b-0113-403b-b6f0-d479420ebd48 -->

Every check the handler makes, in order — first the exact-bytes signature, then the settle-once arbitration underneath it.

![HMAC over exact bytes: Paystack signs the body exactly as sent with HMAC-SHA512 hex; re-serialising the parsed JSON would change whitespace and break every signature, so the Flask route checks request.get_data() bytes with compare_digest before parsing anything, and answers 401 bad-webhook-signature on mismatch](../../../images/fl-hmac-bytes.svg)

![Settling exactly once: the first conditional UPDATE where status is started changes the payment and sets paid_at in one transaction; a duplicate webhook or a racing verify call finds status already succeeded, updates nothing, and is acked 200 without doing the work twice](../../../images/fl-settle-once.svg)

## Step 2: testing webhooks on your own laptop
<!-- bite: 4b4fedfc-b030-44c9-85b5-b0da9be87632 -->

Paystack's servers can't reach `http://127.0.0.1:5000`. That's your laptop, not the internet.

During development, use a **tunnel**: a small program that gives you a public HTTPS address and forwards everything it receives to your laptop. [[devops/02-networking-and-web/03-local-https-tunnels|Local HTTPS Tunnels]] shows how. Start one pointing at port 5000, copy its address, and in Paystack's dashboard (test mode) set the webhook URL to `https://<your-tunnel-address>/webhooks/paystack`. Pay with a test card, and watch the request arrive in your logs.

You can also send yourself a correctly signed webhook, which is handy for checking the signature code without any tunnel:

```bash
BODY='{"event":"charge.success","data":{"id":1,"reference":"mp-42-...","amount":300000,"currency":"NGN","status":"success"}}'
SIG=$(printf '%s' "$BODY" | openssl dgst -sha512 -hmac "$PAYSTACK_SECRET_KEY" | sed 's/^.* //')

curl -X POST http://127.0.0.1:5000/webhooks/paystack \
  -H "Content-Type: application/json" \
  -H "x-paystack-signature: $SIG" \
  --data "$BODY"
```

Use a real reference from part 1 instead of `mp-42-...`. Then try it with one character of `$BODY` changed after signing: you should get the 401.

## Step 3: the backup, verifying ourselves
<!-- bite: b36fb383-2449-4024-94f1-76407b608a1a -->

Webhooks are reliable, not perfect. Our server might be down for the 72 hours Paystack keeps retrying (it happens, though rarely). Or a setting in the dashboard might be wrong. So we add a second path to the truth: asking Paystack directly.

When Ada lands back on our site, her app calls:

```python
@payments_bp.get("/payments/<reference>")
@login_required
def check_payment(reference):
    return ok(payments_service.check(g.current_user, reference))
```

and in the service:

```python
def check(self, actor, reference: str) -> dict:
    payment = self._payments.find_by_reference(reference)
    if payment is None:
        raise not_found("Payment", reference)
    self._orders.get(actor, payment.order_id)          # 404 unless it's actor's order

    if payment.status == "started":
        self.settle(reference, self._provider.verify(reference))
    latest = self._payments.find_by_reference(reference)
    return {"reference": latest.reference, "status": latest.status}
```

The browser's visit is only a *nudge* to go and ask Paystack. The answer comes from `provider.verify`, using our secret key, from our server, and it goes through the same `settle` as the webhook. So whether the webhook or the verify call gets there first, the order is paid once, with the same checks.

For payments still `started` after an hour, a scheduled job can run the same verify for each. That's the safety net under the safety net, and it's one of the jobs in [[backend/frameworks/flask/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2]].

This step adds the verify route: regenerate the spec and update the contract pin, 40 → **41**. The webhook route itself adds none — it has no `@swag_from`, deliberately, so Paystack's shape never enters our document. Count from the served `/apispec_1.json`, as every pin change in this subject has: paths with handler methods, flasgger's own routes excluded because they carry no spec definitions of ours.

One knock-on edit, in your own tests rather than the app: Testing 2's permissions table seeds an order and marks it `ready` as staff, which still works — but the row now answers 422 `order-not-paid`, because the kitchen rule below landed. Update the seed to pay the order first (start its checkout, then check the payment through the verify route with the fake provider), and the table goes green again with the same expectations. The lesson text of Testing 2 stays as it was written for its stage; the test file evolves with the app, which is the point of having tests.

## Step 4: only paid orders get cooked
<!-- bite: c330268a-4637-46e3-badc-fcb4c52f7773 -->

Now Mama's rule: the kitchen doesn't cook unpaid orders. In the orders service's `change_status`, before the change:

```python
if status == "ready" and not order.get("paid_at"):
    raise rule_broken("order-not-paid", "This order hasn't been paid for yet.")
```

(`Order.paid_at` arrived with part 1's migration; the in-memory order dict carries `"paid_at": None` until its `mark_paid` equivalent — called by the in-memory payments repository's `mark_succeeded` — flips it. The permission check in `change_status` still runs first, so a customer still hears 403 `not-allowed`, never this rule.) The kitchen screen in [[backend/frameworks/flask/05-what-real-products-need/048-real-time-1|Real-time Updates 1]] will show only paid orders, but the rule lives here, in the service, where no screen can skip it.

## The Python in this lesson
<!-- bite: 4ac7da73-6cae-49a2-bbf2-d6b146b9b684 -->

1. **`request.get_data()`**: Reads and caches the raw bytes. No parsed body is declared on this handler at all — deliberately: parsing first would verify over bytes we invented, which is the whole trap. At view level this is Flask-native (Werkzeug caches); contrast Idempotency 2, where outside Flask we had to read and replay `environ["wsgi.input"]` by hand.
2. **`hmac.new(key, msg, hashlib.sha512).hexdigest()`**: HMAC with SHA-512 over the exact bytes. `hmac.compare_digest` (in `same_hex`) does the timing-safe comparison on the decoded bytes.
3. **`json.loads(raw)` after verification**: Parsing happens only once the bytes are known authentic. `json.loads` also raises `ValueError` on garbage, which the except maps to our 400 problem instead of a 500.
4. **`Response(status=200)`**: A bare ack with no body. Paystack retries on anything but 2xx, so the ack *is* the contract: fast, empty, unambiguous. And it is `status=`, Flask's spelling — `status_code=` is a `TypeError` here.
5. **`ON CONFLICT DO NOTHING` in `record`**: Recording the same event twice from two webhook copies is harmless by construction, no error to handle upstream.

## Your project so far
<!-- bite: eae6a692-deda-4bc5-8361-c496412b5652 -->

```text
mama-put/
├── openapi.json                  ← regenerated: 41 operations (verify route; webhook undocumented by design)
└── app/
    ├── main.py                   ← webhook blueprint registered once, unversioned, outside the WSGI scope
    ├── orders/service.py         ← change_status refuses ready for unpaid orders
    ├── payments/
    │   ├── paystack_webhook.py   ← NEW: raw-body HMAC check, parse-after-verify, settle, record
    │   ├── received_events.py    ← NEW: has/record over webhook_events_received
    │   ├── service.py            ← gains check(): the verify-call backup through settle
    │   └── routes.py             ← GET /payments/<reference> behind login_required
    └── shared/
        └── signatures.py         ← NEW: hmac_hex, same_hex (compare_digest)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 2fab5ea9-c90b-42b2-969b-acfbedcea2fb -->

1. **Verifying the signature over re-serialised JSON.** Whitespace and key order change the bytes and break every real webhook. Verify over `request.get_data()` exactly as received.
2. **Parsing before verifying.** Unsigned bytes from a stranger get one hash computation and a 401 — nothing more.
3. **Recording "handled" before doing the work.** A crash then loses the payment forever when the retry is skipped as "seen". Work first, record second; settle makes the repeat safe.
4. **Answering 404 to events you don't handle.** Paystack retries for days. Unknown events get a fast 200.
5. **Trusting the redirect (again).** The verify route exists precisely so the browser's visit is only a nudge toward asking Paystack ourselves.
6. **Writing `Response(status_code=200)`.** Flask's constructor takes `status=`. The other spelling raises `TypeError`, which the catch-all turns into a 500 — Paystack then retries a webhook you actually handled, forever.

## Check your understanding
<!-- bite: 0f62e246-d6fd-41ff-ac33-4e1117ec2f5c -->

Try each one before you open the answer.

1. <!-- q: mcq id="e03d3392" -->
   Someone sends a webhook-shaped body with header `x-paystack-signature` computed over a *re-serialised* version of the same JSON (their copy has no spaces after colons; the bytes that arrived do). What happens?

   - [x] 401 `bad-webhook-signature`: the HMAC over the exact raw bytes doesn't match a signature made over different bytes
   - [ ] 200: the JSON is the same, so the signature must be
   - [ ] 200: signature checks are optional for small bodies
   - [ ] 400 validation_failed from the door

   <details><summary>Answer</summary>

   Signatures are over exact bytes. Re-serialised JSON is different bytes, so its HMAC differs — which is why the handler reads `request.get_data()` and never declares a parsed body.

   </details>

2. <!-- q: mcq id="97a65a0e" -->
   The same `charge.success` webhook arrives twice, a minute apart. What happens on the second arrival?

   - [x] 200 immediately: the event key `charge.success:<charge id>` is already recorded (and even without the table, `settle`'s conditional UPDATE would no-op)
   - [ ] The order is marked paid a second time
   - [ ] 409 Conflict
   - [ ] 401, because the signature is stale

   <details><summary>Answer</summary>

   The received-events check short-circuits it. And beneath that shortcut, `mark_succeeded`'s `WHERE status = 'started'` guarantees exactly-once even if the shortcut table were lost.

   </details>

3. <!-- q: open id="165da70a" -->
   Why compare signatures with `hmac.compare_digest` instead of `==`?

   <details><summary>Answer</summary>

   `==` can stop at the first differing character, leaking how much of a guessed signature is right through timing. `compare_digest` compares every byte in constant time (for equal lengths), so rejection timing carries no prefix information.

   </details>

4. <!-- q: mcq id="aa2ec614" -->
   The handler records `handled` first, then crashes before `settle` runs. Paystack retries the webhook. What happens, and how does the lesson's order fix it?

   - [x] With record-first, the retry is skipped as seen and the payment is lost; work-first (settle, then record) makes the retry redo safe work instead
   - [ ] Nothing; Paystack stops retrying after one failure
   - [ ] The order is paid twice
   - [ ] The 401 signature check catches it

   <details><summary>Answer</summary>

   Record-first turns a crash into permanent loss. Work-first turns the same crash into a repeated `settle`, which the conditional UPDATE makes harmless — at-least-once delivery plus an idempotent handler.

   </details>

5. <!-- q: mcq id="0fe99ca5" -->
   Paystack sends an event this app doesn't handle, correctly signed. What should the route answer?

   - [x] 200, quickly, having done nothing
   - [ ] 404, so Paystack stops sending it
   - [ ] 400 validation_failed
   - [ ] 401, because the event is unknown

   <details><summary>Answer</summary>

   A non-2xx answer makes Paystack retry the event for days. Acking unknown events with 200 is what "thanks, noted" means in webhook protocol.

   </details>

6. <!-- q: open id="5d16580b" -->
   A signed body arrives that is not valid JSON (Paystack's key was used, so this "shouldn't happen"). What does this subject answer, and why is the status not 422?

   <details><summary>Answer</summary>

   400 `bad-webhook-body`, in this subject's door dialect: malformed JSON is a 400 everywhere else in the Flask app (the pydantic guard's door), so a signed-but-malformed webhook speaks the same dialect instead of inventing a second one.

   </details>

## Practice
<!-- bite: 071a515e-3077-492d-b013-be71c02e0cf7 -->

1. With a Paystack test key in `.env`, pay for a real order through the tunnelled webhook URL and watch `payments.status` flip to `succeeded` and `orders.paid_at` set — without ever visiting the redirect.
2. Send yourself the signed curl from Step 2 twice, and once with one body character changed after signing.

**Done when** the tunnelled payment settles the order exactly once, the self-signed curl settles a second test payment, the tampered body gets 401 `bad-webhook-signature`, a signed malformed body gets 400 `bad-webhook-body`, and marking an unpaid order ready answers 422 `order-not-paid`.

## Before moving on
<!-- bite: 086d52d1-0d63-47d8-8d14-01ece2997bb3 -->

A customer can now pay and be believed: signature checked over exact bytes, amount and currency compared against what we asked, the order marked paid exactly once however many times the webhook or verify call arrives, and the kitchen refuses unpaid orders.

Now the other direction: when the kitchen marks an order ready, Okada Riders should hear about it at once — signed, timestamped, and retried until they ack.

**Next:** [[backend/frameworks/flask/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3: Sending Our Own Webhooks]]. Signed deliveries to Okada Riders with backoff and jitter, claimed safely by rival senders.

## Related
<!-- bite: d25caf2e-455e-4825-bddf-c9ee41263b0f -->

- [[backend/frameworks/flask/05-what-real-products-need/036-payments-and-webhooks-1|Previous: Payments and Webhooks 1]]
- [[backend/frameworks/flask/02-the-core-backend/010-errors-2|Errors 2]] — the 401 here is an `AppError`, answered by the same handler system, and the 400 malformed shape is door two

## About this lesson
<!-- bite: 07af8ca5-bb73-4c7e-8a7e-55321b462636 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]] in Flask idiom (`request.get_data()` at view level, contrasted with batch 6's WSGI-layer replay; `Response(status=200)` — the `status_code=` spelling was caught by scratch as a `TypeError` 500 and is taught as a named mistake), and not run as a whole. Verified in scratch while writing with the real Flask test client: signed settle, duplicate acked once, tampered 401, signed malformed 400 `bad-webhook-body`, unhandled event 200, amount mismatch leaves the payment `started`, unpaid `ready` is 422 and paid `ready` is 200. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official runs queued in LIVE-RUNS). Contract pin 40 → 41 (verify route; the webhook route is deliberately undocumented in flasgger, derived from the served spec).
- **Level:** Intermediate → Advanced. Lesson 37, part 2 of 3 on payments and webhooks, in [[backend/frameworks/flask/index|Flask]]. Covers reading the raw body with `request.get_data()` before parsing, HMAC-SHA512 signature checks with `compare_digest`, settling exactly once with a dedupe shortcut over a conditional UPDATE, testing webhooks by tunnel or self-signed curl, the verify-call backup, and refusing to cook unpaid orders.
