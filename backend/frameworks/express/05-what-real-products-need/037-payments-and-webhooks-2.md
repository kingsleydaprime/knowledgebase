---
id: 0ed9a3a4-919f-4d88-9d2a-c541b7898bea
---

# Payments and Webhooks 2: Receiving Paystack's Webhook

**Receiving a webhook means giving another company a URL on your server that it POSTs to when something happens, and treating each request as a claim to check, not a fact: is it really from them, have we seen it before, and does it match what we asked for?**

## Before you start
<!-- bite: e6fb9bdb-00c2-4d3e-bc16-e7b847d41ab9 -->

You should have the payments table, the Paystack client and `startCheckout` from [[backend/frameworks/express/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]].

After this lesson you will be able to:

1. Receive Paystack's webhooks: read the raw body, check the signature, and mark an order paid exactly once, however many times the webhook arrives.
2. Test webhooks on your own laptop through a tunnel.
3. Check a payment yourself as a backup, through Paystack's verify call, and stop the kitchen cooking unpaid orders.

## What receiving a webhook means
<!-- bite: 3d3d3bea-1968-460c-8338-69a4bb7223a2 -->

Ada has paid on Paystack's page. So how does our server find out, how does it know the message really came from Paystack, and what if the message arrives three times?

This is part 2 of 3. We receive and check Paystack's webhook, test it locally, add our own verify call as a backup, and make the kitchen wait for payment.

## Where we stopped
<!-- bite: 1dc6d00e-227b-42e4-aaed-7a6ad22712e4 -->

Part 1 starts a checkout and records a `started` payment. When Paystack finishes the payment, it has no way to tell us yet, so the order stays unpaid forever.

## Terms used in this lesson
<!-- bite: 5a4886c9-77f1-4f7a-8bcf-6efb07f622bc -->

1. **Webhook**: This is an HTTP POST another system sends to a URL on our server when something happens. Paystack sends one called `charge.success` when a payment succeeds.
2. **Signature**: This is a code computed from the webhook's exact body and a secret only the sender and we know. If the code matches, the webhook really came from the sender and wasn't changed on the way.
3. **HMAC**: This is the recipe for that code: mix the secret and the message, then hash them. Without the secret, nobody can make a matching code.
4. **Raw body**: This is the request body exactly as the bytes arrived, before any JSON parsing. A signature is computed over those exact bytes.
5. **At-least-once delivery**: This means the sender promises every webhook arrives *at least* once, and sometimes more than once. Receivers must cope with duplicates.

## Step 1: receiving the webhook
<!-- bite: 544790f5-bc84-4c41-bb50-3eb5789facaa -->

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

### The raw body problem

Here's the catch, and it's specific to how Express works. `app.use(express.json())` runs for every request. It reads the body bytes, parses them into an object, and throws the bytes away. By the time our route runs, `req.body` is an object.

Can't we just `JSON.stringify(req.body)` to get the bytes back? No. Paystack might send `{"event": "charge.success"}` with a space; `JSON.stringify` gives `{"event":"charge.success"}` with none. Different bytes, different signature, and every real webhook fails. The signature must be checked on the bytes **exactly as they arrived**.

So the webhook route reads the body itself, with `express.raw`, and it must be mounted **before** `express.json()` in `app.ts`:

```ts
// src/app.ts
app.use(helmet());
app.use(requestId);
app.use("/webhooks/paystack", createPaystackWebhookRouter(deps));  // ← before express.json
app.use(generalLimit);
app.use(express.json({ limit: "20kb" }));
// ...the versioned API, docs, notFound, errorHandler
```

Middleware runs in order (Middleware). When a webhook arrives, our router handles it and answers, and the request never reaches `express.json()`. Every other request walks past the webhook router, because the path doesn't match.

Notice it also sits above `generalLimit`. Paystack sends from a few addresses. On a busy lunch hour, hundreds of payments' webhooks from those same few addresses would hit our per-address limit, and we'd start refusing Paystack. The signature check is what protects this route instead.

It also lives outside `/v1` and `/v2`. Our API versions describe *our* shapes; this route receives Paystack's shape, which we don't control.

### Checking the signature

`src/shared/signatures.ts`:

```ts
import { createHmac, timingSafeEqual } from "node:crypto";

export function hmacHex(algorithm: "sha256" | "sha512", secret: string, message: Buffer | string) {
  return createHmac(algorithm, secret).update(message).digest("hex");
}

export function sameHex(a: string, b: string) {
  const x = Buffer.from(a, "hex");
  const y = Buffer.from(b, "hex");
  return x.length > 0 && x.length === y.length && timingSafeEqual(x, y);
}
```

Why not just `a === b`? Because `===` stops at the first different character. A wrong signature that starts with the right three characters takes a tiny bit longer to reject than one that's wrong from the first. With enough attempts and careful timing, an attacker can use that difference to discover the right signature one character at a time. `timingSafeEqual` always compares every byte, so it takes the same time whatever the answer. It throws if the two lengths differ, hence the length check first. And `Buffer.from("not hex!", "hex")` gives an empty buffer, hence `x.length > 0`.

### The webhook router

`src/payments/paystack.webhook.ts`:

```ts
import express from "express";
import { z } from "zod";
import { AppError } from "../shared/errors.ts";
import { hmacHex, sameHex } from "../shared/signatures.ts";
import type { PaymentsService } from "./payments.service.ts";
import type { ReceivedEvents } from "./received-events.ts";

const Envelope = z.object({ event: z.string(), data: z.looseObject({}) });

const Charge = z.object({
  id: z.number(),
  reference: z.string(),
  amount: z.number().int(),
  currency: z.string(),
  status: z.string(),
});

export function createPaystackWebhookRouter(deps: {
  paystackSecretKey: string;
  paymentsService: PaymentsService;
  receivedEvents: ReceivedEvents;
}) {
  const router = express.Router();

  router.post("/", express.raw({ type: "application/json", limit: "100kb" }), async (req, res) => {
    // 1. Is it really from Paystack?
    const signature = req.get("x-paystack-signature") ?? "";
    const raw: unknown = req.body;
    if (!Buffer.isBuffer(raw) || !sameHex(hmacHex("sha512", deps.paystackSecretKey, raw), signature)) {
      throw new AppError("unauthenticated", "bad-webhook-signature", "The webhook signature is not valid.");
    }

    // 2. Only now, parse it.
    const parsed = Envelope.safeParse(JSON.parse(raw.toString("utf8")));
    if (!parsed.success) throw new AppError("invalid", "bad-webhook-body", "Unexpected webhook body.");
    const { event, data } = parsed.data;

    // 3. Events we don't handle: say "thanks", or Paystack keeps resending them.
    if (event !== "charge.success") return res.sendStatus(200);

    const charge = Charge.parse(data);
    const eventKey = `${event}:${charge.id}`;

    // 4. Seen it already? Then we're done.
    if (await deps.receivedEvents.has("paystack", eventKey)) return res.sendStatus(200);

    // 5. Do the work (safe to repeat), THEN record it.
    await deps.paymentsService.settle(charge.reference, {
      succeeded: charge.status === "success",
      amountKobo: charge.amount,
      currency: charge.currency,
    });
    await deps.receivedEvents.record("paystack", eventKey);

    res.sendStatus(200);
  });

  return router;
}
```

Read it top to bottom; the order is the security.

1. **Signature first, before anything else.** Before parsing, before looking up anything. An unsigned request gets a 401 and costs us one hash. `Buffer.isBuffer(raw)` guards against a request with a different `Content-Type`: `express.raw` only reads `application/json`, so anything else leaves `req.body` empty, and that fails too.
2. **Parse only after.** We never run `JSON.parse` on bytes from a stranger. (A bad body that *is* signed by Paystack would be very strange; we answer 400 and it shows in our logs.)
3. **Answer 200 to events we don't care about.** Paystack sends other events too: transfers, refunds, subscriptions. If we answered 404, Paystack would think delivery failed and retry for days.
4. **Skip what we've handled.** Paystack's events don't carry their own event id, so we make a key from the event name and the charge's id, which is unique per transaction.
5. **Work first, record second.** This order is deliberate. If we recorded "handled" first and then crashed before `settle`, Paystack's retry would be skipped as "seen", and Ada's payment would be lost forever. Working first means the worst case is doing the work twice, and `settle` is built to be safe twice (the conditional `UPDATE` from step 4).

Which shows something important: the received-events table is a shortcut, not the real protection. The real protection is that `settle` is idempotent by itself. The table just saves us repeating work. Whenever you handle a webhook, ask "what if this exact one arrives twice, at the same time?", and make sure the answer is "nothing bad".

`src/payments/received-events.ts` is two small queries:

```ts
export function createReceivedEvents(pool: pg.Pool) {
  return {
    async has(provider: string, eventKey: string) {
      const { rowCount } = await pool.query(
        "SELECT 1 FROM webhook_events_received WHERE provider = $1 AND event_key = $2",
        [provider, eventKey],
      );
      return rowCount === 1;
    },
    async record(provider: string, eventKey: string) {
      await pool.query(
        `INSERT INTO webhook_events_received (provider, event_key) VALUES ($1, $2)
         ON CONFLICT DO NOTHING`,
        [provider, eventKey],
      );
    },
  };
}

export type ReceivedEvents = ReturnType<typeof createReceivedEvents>;
```

### Answer fast

Paystack waits only a short time for our 200. If we're slow, it counts as failed and sends it again. Our handler does two quick queries, so we're fine. But if handling a payment ever means sending an email, a receipt PDF, and a notification, don't do it here. Record the payment, answer 200, and do the slow work afterwards. That's exactly what [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]] is for.

## Seeing the webhook checked
<!-- bite: 47260005-ea0a-4d3a-8616-f0570e0509a8 -->

Every check the handler makes, in order.

![Receiving a Paystack webhook: read the raw bytes with express.raw, check the HMAC-SHA512 signature against x-paystack-signature or answer 401, skip an event already recorded with a 200, otherwise settle the payment with the amount and currency checked and a conditional UPDATE where status is started, record the event after the work, and answer 200](../../../images/ex-webhook-in.svg)

## Step 2: testing webhooks on your own laptop
<!-- bite: 49391bef-bfce-4f06-8383-65451d2300e7 -->

Paystack's servers can't reach `http://localhost:3000`. That's your laptop, not the internet.

During development, use a **tunnel**: a small program that gives you a public HTTPS address and forwards everything it receives to your laptop. [[devops/02-networking-and-web/03-local-https-tunnels|Local HTTPS Tunnels]] shows how. Start one pointing at port 3000, copy its address, and in Paystack's dashboard (test mode) set the webhook URL to `https://<your-tunnel-address>/webhooks/paystack`. Pay with a test card, and watch the request arrive in your logs.

You can also send yourself a correctly signed webhook, which is handy for checking the signature code without any tunnel:

```bash
BODY='{"event":"charge.success","data":{"id":1,"reference":"mp-42-...","amount":300000,"currency":"NGN","status":"success"}}'
SIG=$(printf '%s' "$BODY" | openssl dgst -sha512 -hmac "$PAYSTACK_SECRET_KEY" | sed 's/^.* //')

curl -X POST http://localhost:3000/webhooks/paystack \
  -H "Content-Type: application/json" \
  -H "x-paystack-signature: $SIG" \
  --data "$BODY"
```

Use a real reference from step 4 instead of `mp-42-...`. Then try it with one character of `$BODY` changed after signing: you should get the 401.

## Step 3: the backup, verifying ourselves
<!-- bite: bb3c192f-deb7-432d-bddb-d5cded58c464 -->

Webhooks are reliable, not perfect. Our server might be down for the 72 hours Paystack keeps retrying (it happens, though rarely). Or a setting in the dashboard might be wrong. So we add a second path to the truth: asking Paystack directly.

When Ada lands back on our site, her app calls:

```ts
// src/payments/payments.routes.ts
router.get("/payments/:reference", requireUser, async (req, res) => {
  const { reference } = validate(ReferenceParams, req.params, "params");
  const payment = await paymentsService.check(req.user!, reference);
  res.json({ data: payment });
});
```

and in the service:

```ts
async check(actor: AuthUser, reference: string) {
  const payment = await payments.findByReference(reference);
  if (!payment) throw notFound("Payment", reference);
  await ordersService.get(actor, payment.orderId);       // 404 unless it's actor's order

  if (payment.status === "started") {
    await this.settle(reference, await provider.verify(reference));
  }
  const latest = await payments.findByReference(reference);
  return { reference, status: latest!.status };
},
```

The browser's visit is only a *nudge* to go and ask Paystack. The answer comes from `provider.verify`, using our secret key, from our server, and it goes through the same `settle` as the webhook. So whether the webhook or the verify call gets there first, the order is paid once, with the same checks.

(`this.settle` works because `check` and `settle` are methods on the same returned object, and `check` is called as `paymentsService.check(...)`. If you find `this` confusing, pull `settle` out into a plain function above the `return`, and call it from both. That's what the finished code in the practice does.)

For payments still `started` after an hour, a scheduled job can run the same verify for each. That's the safety net under the safety net, and it's one of the jobs in Background Jobs and Queues 2.

## Step 4: only paid orders get cooked
<!-- bite: c529bf5f-48be-430a-94c9-1408fa911dc9 -->

Now Mama's rule: the kitchen doesn't cook unpaid orders. In the orders service's `updateStatus`, before the change:

```ts
if (status === "ready" && !order.paidAt) {
  throw ruleBroken("order-not-paid", "This order hasn't been paid for yet.");
}
```

(`Order` gains `paidAt: string | null`, read from `paid_at` in `toOrder`.) The kitchen screen in [[backend/frameworks/express/05-what-real-products-need/048-real-time-1|Real-time Updates 1]] will show only paid orders, but the rule lives here, in the service, where no screen can skip it.

## The TypeScript in this lesson
<!-- bite: 02c4f10d-ddc6-40e3-b941-0fa968c3f63e -->

1. **`const raw: unknown = req.body;` and `Buffer.isBuffer(raw)`**: `req.body` is typed `any`, which turns off checking. Putting it in an `unknown` variable forces us to prove what it is. After `Buffer.isBuffer(raw)` is true, TypeScript knows `raw` is a `Buffer`.
2. **`req.get("x-paystack-signature") ?? ""`**: `req.get` reads a header (ignoring upper or lower case), and gives `undefined` if it's missing. `?? ""` turns a missing header into an empty string, which then fails the comparison.
3. **`Buffer.from(a, "hex")`**: Turns hex text like `"a3f0"` into the bytes it represents. `raw.toString("utf8")` goes the other way, bytes to text.

## Your project so far
<!-- bite: 8f509edd-1186-4730-992c-c0671477eb38 -->

```text
mama-put-api/
├── migrations/
│   └── 014_webhooks.sql          ← NEW: webhook_events_received (and webhook_deliveries, for part 3)
├── test/integration/             ← + two webhooks at once settle one payment
└── src/
    ├── app.ts                    ← /webhooks/paystack mounted BEFORE express.json and the rate limit
    ├── payments/
    │   ├── payments.service.ts   ← settle (the one place that marks paid), check
    │   ├── payments.pg-repository.ts ← markSucceeded (conditional), markFailed
    │   ├── paystack.webhook.ts   ← NEW: raw body → signature → parse → skip seen → settle → record
    │   └── received-events.ts    ← NEW: has(), record()
    ├── orders/
    │   ├── orders.types.ts       ← Order gains paidAt
    │   └── orders.service.ts     ← "ready" needs paidAt
    └── shared/
        └── signatures.ts         ← NEW: hmacHex, sameHex (timing-safe)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 5e1597cc-0782-48ed-ae6c-52c504cb46e9 -->

1. **Checking the signature on `JSON.stringify(req.body)`.** The bytes differ from what was signed, so real webhooks fail, and someone "fixes" it by turning the check off. Use the raw body, and mount the route before `express.json()`.
2. **Comparing signatures with `===`.** Use `timingSafeEqual`, with a length check first.
3. **Answering 4xx or 5xx to events you don't handle.** The sender retries for days. Say 200 and ignore them.
4. **Recording "handled" before doing the work.** A crash in between loses the event for good. Work first (and make the work safe to repeat), record after.
5. **Slow work inside the webhook handler.** The sender times out and resends. Answer fast; queue the slow bits.

## Check your understanding
<!-- bite: b8875cab-56f4-4f3a-981c-be0c47db274d -->

Try each one before you open the answer.

1. <!-- q: open id="7b4dd0d5" -->
   Why must the Paystack webhook route come before `app.use(express.json())`?

   <details><summary>Answer</summary>

   `express.json()` reads and parses the body for every request that reaches it, and the original bytes are gone. The signature is computed over those exact bytes, so the webhook route must read them first, with `express.raw`.

   </details>

2. <!-- q: open id="947361a4" -->
   The webhook handler records the event *after* calling `settle`. What goes wrong if you swap them?

   <details><summary>Answer</summary>

   If the app crashes after recording but before `settle`, Paystack's retry is skipped as "already seen", and Ada's payment is never counted. Working first means a crash just leads to doing it again, which `settle` makes harmless.

   </details>

3. <!-- q: open id="89036fbf" -->
   Two copies of the same `charge.success` arrive at the same instant, on two different servers. Why is the order paid exactly once?

   <details><summary>Answer</summary>

   Both pass the signature check and may both get past `receivedEvents.has`. Both call `markSucceeded`, whose `UPDATE ... WHERE status = 'started'` locks the row: the first changes it to `succeeded` and sets `paid_at`; the second waits, finds the status changed, updates nothing, and returns `already-settled`.

   </details>

4. <!-- q: mcq id="8a5019a9" -->
   Paystack sends a webhook for an event type we don't handle, `transfer.success`. What should we answer?

   - [x] 200, and ignore it
   - [ ] 400 unknown event
   - [ ] 404
   - [ ] 500 so Paystack tries later

   <details><summary>Answer</summary>

   Paystack retries anything that isn't a success for days. Answer 200 and ignore events you don't handle.

   </details>

5. <!-- q: mcq id="2299d579" -->
   Why compare signatures with `timingSafeEqual` instead of `===`?

   - [x] `===` can leak, through its timing, how much of a forged signature was right
   - [ ] `===` can't compare long strings
   - [ ] `timingSafeEqual` is faster
   - [ ] `===` ignores capital letters

   <details><summary>Answer</summary>

   `===` stops at the first wrong character, so how long it takes leaks how many characters were right. A timing-safe compare takes the same time either way.

   </details>

## Practice
<!-- bite: 73c57e6b-315e-44fc-9e03-32e7766457fe -->

1. Pull `settle` out of the returned object into a plain function, so `check` calls it without `this`.
2. Run the full flow with a tunnel: start a checkout, pay with a Paystack test card, and watch the webhook arrive and the order become paid. Then use the `curl` from step 2 with a changed body.

**Done when** a test payment marks the order paid exactly once (check `paid_at` and the payment's `status`), the same webhook sent three times changes nothing more, a changed body gets 401, and the kitchen can't mark an unpaid order ready.

## Before moving on
<!-- bite: e48ef57f-7526-496f-9580-d923b6de2014 -->

Mama Put now takes real money: Paystack tells us with a signed webhook, we check every detail, and the order is paid exactly once, whatever arrives twice. If a webhook is ever lost, our own verify call catches it.

The other direction is still missing. When the food is ready, Okada Riders should hear about it at once, and they need to trust our message the way we trust Paystack's.

**Next:** [[backend/frameworks/express/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3: Sending Our Own Webhooks]]. Signed webhooks to a delivery partner, with a timestamp, an event id, and retries that survive their bad days.

## Related
<!-- bite: f3bd1e52-2b60-4b0f-a92c-901692fc2239 -->

- [[devops/02-networking-and-web/03-local-https-tunnels|Local HTTPS Tunnels]]: letting Paystack reach your laptop during development
- [[backend/frameworks/express/04-who-can-do-what/032-idempotency-1|Idempotency]]: the same "safe to repeat" idea, for requests from our own customers
- [[backend/frameworks/express/05-what-real-products-need/036-payments-and-webhooks-1|Previous: Payments and Webhooks 1]]

## About this lesson
<!-- bite: fc9e59df-b7f9-4fe6-a4b4-9049140b5a1e -->

**Level:** Intermediate → Advanced. Lesson 37, part 2 of 3 on payments and webhooks, in [[backend/frameworks/express/index|Express]]. Covers receiving webhooks with the raw body, HMAC signatures compared in constant time, at-least-once delivery and settling exactly once, checking amount and currency, testing through a tunnel, the verify call as a backup, and only cooking paid orders. Split from the single "Payments and Webhooks" lesson on 2026-12-09.

