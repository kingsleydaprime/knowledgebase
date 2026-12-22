---
id: 3f0a49c9-92f8-4a6f-922a-7ebefae47634
---

# Payments and Webhooks 3: Sending Our Own Webhooks

**Sending a webhook means being the Paystack for someone else: when something happens on our side, we POST a signed message to a URL they gave us, and keep trying until they say 2xx.**

## Before you start
<!-- bite: 68a134e6-8eb5-479e-915d-ed89a0c43417 -->

You should have Paystack webhooks received and checked from [[backend/frameworks/express/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]], and the `webhook_deliveries` table from its migration.

After this lesson you will be able to:

1. Send your **own** signed webhooks to a delivery partner, with a timestamp and an event id.
2. Retry failed deliveries with growing backoff and jitter, and give up cleanly.
3. Test incoming and outgoing webhooks without Paystack or the partner running.

## What sending a webhook means
<!-- bite: 0afc0b23-61c5-40c0-96b4-cd8ac0f02d34 -->

Paystack tells us when Ada pays. Now we have news of our own: order 42 is ready for pickup. So how do we tell Okada Riders in a way they can trust, and what if their server is down?

This is part 3 of 3. We build the sender, sign every message so it can't be forged or replayed, retry with backoff, and test the whole flow.

## Where we stopped
<!-- bite: cb77aa86-b18e-409b-bbc1-23aadf1b0b4d -->

Part 2 marks orders paid from Paystack's webhooks, and only paid orders get cooked. When the kitchen marks one ready, nobody outside hears about it; someone still has to phone the okada riders.

## Step 1: sending our own webhooks
<!-- bite: fc52240b-0725-4426-9732-47680de60198 -->

Now the other direction. When the kitchen marks order 42 ready, Okada Riders should hear about it at once. They've given us a URL, `https://okada-riders.example/hooks/mama-put`, and we've agreed on a shared secret.

Sending a webhook is more than one `fetch`. Everything we needed from Paystack, Okada Riders needs from us:

1. **A signature**, so they know it's really from us.
2. **A timestamp in the signature**, so nobody can record one of our webhooks and replay it next week.
3. **An event id**, so they can ignore duplicates.
4. **Retries**, because their server will sometimes be down, and they're relying on at-least-once delivery.

### Writing it down first

When the order becomes ready, we don't call Okada Riders right there. We write the webhook into `webhook_deliveries` and move on. A separate sender picks it up.

`src/webhooks/deliveries.ts`:

```ts
import type pg from "pg";

export function createDeliveries(pool: pg.Pool) {
  return {
    async enqueue(url: string, eventType: string, data: object) {
      await pool.query(
        `INSERT INTO webhook_deliveries (url, event_type, payload)
         VALUES ($1, $2, $3)`,
        [url, eventType, JSON.stringify(data)],
      );
    },
    // ...claimDue, markDelivered, markFailed: below
  };
}
```

and in the orders service, after a successful change to `ready`:

```ts
await deliveries.enqueue(deliveryWebhookUrl, "order.ready", {
  orderId: order.id,
  readyAt: new Date().toISOString(),
  quantity: order.quantity,
  dishId: order.dishId,
});
```

Why write it down instead of sending at once? Three reasons. The cook's tap on "ready" doesn't wait for Okada Riders' server. If their server is down, the webhook isn't lost; it's sitting in a table. And a restart of our app loses nothing, because the queue is in Postgres, not in memory.

Notice what's **not** in the payload: Ada's name, email or phone. The rider needs to know an order is ready at Mama's; they don't need her details until a delivery is booked, and then through Okada Riders' own system. Send another company only what it needs. Everything you send, you can't take back.

(One honest gap: the status change and the `enqueue` are two separate queries. If the app crashed exactly between them, the order would be ready and the webhook never written. Putting both in one transaction fixes it, and doing that properly, for events between services, is the **outbox** in [[backend/frameworks/express/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2]].)

### The sender

`src/webhooks/sender.ts`:

```ts
import { randomInt } from "node:crypto";
import { hmacHex } from "../shared/signatures.ts";
import type { Deliveries, Delivery } from "./deliveries.ts";

const MAX_ATTEMPTS = 15;

function backoffSeconds(attempts: number) {
  const base = Math.min(30 * 2 ** (attempts - 1), 6 * 60 * 60);   // 30 s, 1 min, 2 min, ... up to 6 h
  return base + randomInt(0, Math.ceil(base / 5));                // plus up to 20% jitter
}

export function createWebhookSender(deps: { deliveries: Deliveries; secret: string; log: (m: string, d: object) => void }) {
  async function send(delivery: Delivery) {
    const timestamp = Math.floor(Date.now() / 1000);
    const body = JSON.stringify({
      id: delivery.id,
      type: delivery.eventType,
      createdAt: delivery.createdAt,
      data: delivery.payload,
    });
    const signature = hmacHex("sha256", deps.secret, `${timestamp}.${body}`);

    const res = await fetch(delivery.url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "MamaPut-Event-Id": delivery.id,
        "MamaPut-Signature": `t=${timestamp},v1=${signature}`,
      },
      body,
      redirect: "manual",
      signal: AbortSignal.timeout(5_000),
    });
    if (res.status < 200 || res.status >= 300) throw new Error(`answered ${res.status}`);
  }

  async function runOnce() {
    const due = await deps.deliveries.claimDue(10);
    for (const delivery of due) {
      try {
        await send(delivery);
        await deps.deliveries.markDelivered(delivery.id);
      } catch (err) {
        const message = err instanceof Error ? err.message : String(err);
        const giveUp = delivery.attempts >= MAX_ATTEMPTS;
        await deps.deliveries.markFailed(delivery.id, message, giveUp ? null : backoffSeconds(delivery.attempts));
        deps.log(giveUp ? "webhook delivery gave up" : "webhook delivery failed, will retry", {
          id: delivery.id,
          attempts: delivery.attempts,
          error: message,
        });
      }
    }
  }

  return {
    start(everyMs = 5_000) {
      const timer = setInterval(() => runOnce().catch((err) => deps.log("webhook sender crashed", { err })), everyMs);
      return () => clearInterval(timer);
    },
    runOnce,
  };
}
```

A lot of small decisions, each one learned the hard way by someone:

1. **What gets signed is `timestamp.body`**, not just the body. The receiver checks the timestamp is recent, so a webhook recorded today is useless next week, even though its signature is real.
2. **`MamaPut-Event-Id`** is the delivery's id, the same on every retry. That's what lets Okada Riders skip duplicates.
3. **Only 2xx counts.** A redirect, a 404, a 500: all failures. `redirect: "manual"` stops `fetch` from quietly following a redirect somewhere we didn't agree to send.
4. **A 5-second timeout.** A slow partner mustn't hold up the queue.
5. **Backoff that grows**: 30 seconds, then 1 minute, 2, 4, ... up to 6 hours between tries. If their server is down for an hour, hammering it every 5 seconds helps nobody, and may be part of why it's down.
6. **Jitter.** If 500 webhooks all failed at the same moment, without jitter they'd all retry at the same moment too, and knock the partner over again. A random extra spreads them out.
7. **Give up eventually**, and log it, so a person can look. Fifteen attempts, with the gaps capped at 6 hours, take about a day and a half.

### Claiming work safely

`claimDue` is where two copies of our app could trip over each other. Run two servers (we will, in Scaling Out 1), and both senders wake up every 5 seconds. Without care, both pick the same webhook and send it twice.

```ts
async claimDue(limit: number): Promise<Delivery[]> {
  const { rows } = await pool.query(
    `UPDATE webhook_deliveries
        SET attempts = attempts + 1,
            next_attempt_at = now() + interval '1 minute'
      WHERE id IN (
        SELECT id FROM webhook_deliveries
         WHERE delivered_at IS NULL AND next_attempt_at <= now()
         ORDER BY next_attempt_at
         LIMIT $1
         FOR UPDATE SKIP LOCKED
      )
     RETURNING *`,
    [limit],
  );
  return rows.map(toDelivery);
},
```

Two things make this safe:

1. **`FOR UPDATE SKIP LOCKED`** locks the rows this sender picks, and tells any other sender looking at the same moment to *skip* locked rows instead of waiting for them. So two senders take different webhooks.
2. **Pushing `next_attempt_at` a minute forward** is a lease: "this is mine for a minute". If our server dies mid-send, the row isn't stuck forever. A minute later it's due again and someone else picks it up.

`markDelivered` sets `delivered_at = now()`. `markFailed` saves `last_error` and sets `next_attempt_at = now() + backoff`, or, when giving up, sets it to a far future date (`'infinity'` in Postgres) so it's never picked again but stays in the table for a person to see.

And yes: this is a small, hand-made job queue. In [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]] we hand this job to BullMQ, and having built one yourself, you'll know exactly what it does for you.

Start it in `server.ts`, next to `listen`:

```ts
const stopSender = createWebhookSender({ deliveries, secret: deliveryWebhookSecret, log }).start();
```

### What Okada Riders does with it

They'll ask "how do we check your signature?", so write it down for them. This is roughly the code on *their* side, and it's a good way to check your own design:

```ts
function isFromMamaPut(rawBody: Buffer, header: string, secret: string) {
  const parts = Object.fromEntries(header.split(",").map((part) => part.split("=", 2)));
  const timestamp = Number(parts.t);
  if (!Number.isInteger(timestamp)) return false;
  if (Math.abs(Date.now() / 1000 - timestamp) > 5 * 60) return false;   // older than 5 minutes: replay

  const expected = hmacHex("sha256", secret, `${timestamp}.${rawBody.toString("utf8")}`);
  return sameHex(expected, parts.v1 ?? "");
}
```

Then they check `MamaPut-Event-Id` against the ids they've already seen, answer 200 quickly, and do their work. It's everything we did for Paystack, from the other side. Good webhook design is just being the sender you'd want to receive from.

One more thing worth knowing. Here the URL comes from our own config. Some products let *customers* type in their own webhook URL. Then you must check it doesn't point inside your own network, or someone sets their URL to `http://169.254.169.254/` or `http://localhost:5432` and makes your server attack itself. That's called **SSRF** (server-side request forgery), and [[backend/frameworks/express/04-who-can-do-what/031-security-2|Security 2]]'s ideas apply: treat the URL as hostile input.

## Seeing a delivery retried
<!-- bite: 5079e4a3-aa47-4c87-8b7d-f736cad0a04a -->

What happens to one `order.ready` webhook, including when Okada Riders is down.

![Sending order.ready to Okada Riders: the kitchen marks order 42 ready and a webhook_deliveries row is queued; every 5 seconds the sender claims due rows, signs timestamp.body with HMAC-SHA256 and POSTs; a 2xx marks it delivered, anything else waits 30 seconds then 1, 2, 4 up to 64 minutes plus jitter, capped at 6 hours, and gives up after 15 attempts](../../../images/ex-webhook-out.svg)

## Step 2: testing it
<!-- bite: e1d8b5a3-bfca-4192-8660-dde6ec13f238 -->

Testing 1 and 2's tools cover all of this without Paystack or Okada Riders running.

**The provider is a fake.** `buildTestApp` gets a `PaymentProvider` that answers from memory:

```ts
export function createFakeProvider() {
  const results = new Map<string, { succeeded: boolean; amountKobo: number; currency: string }>();
  return {
    results,
    async startCheckout({ reference }: { reference: string }) {
      return { checkoutUrl: `https://checkout.test/${reference}` };
    },
    async verify(reference: string) {
      return results.get(reference) ?? { succeeded: false, amountKobo: 0, currency: "NGN" };
    },
  } satisfies PaymentProvider & { results: unknown };
}
```

**Webhooks are signed in the test,** with the test secret, exactly as Paystack would:

```ts
it("marks the order paid once, however many times the webhook arrives", async () => {
  const { app, login, seed, secrets } = await buildTestApp();
  const { token } = await login();
  const order = await seed.anOrderFor(token);
  const checkout = await request(app)
    .post(`/v2/orders/${order.id}/payments`)
    .set("Authorization", `Bearer ${token}`)
    .set("Idempotency-Key", "test-pay-0001");

  const body = JSON.stringify({
    event: "charge.success",
    data: { id: 7, reference: checkout.body.data.reference, amount: order.totalKobo, currency: "NGN", status: "success" },
  });
  const signature = hmacHex("sha512", secrets.paystack, body);
  const deliver = () =>
    request(app).post("/webhooks/paystack")
      .set("Content-Type", "application/json")
      .set("x-paystack-signature", signature)
      .send(body);

  const results = await Promise.all([deliver(), deliver(), deliver()]);
  assert.deepEqual(results.map((r) => r.status), [200, 200, 200]);

  const after = await request(app).get(`/v2/orders/${order.id}`).set("Authorization", `Bearer ${token}`);
  assert.ok(after.body.data.paidAt);
});
```

Note `.send(body)` with a **string**. supertest sends a string exactly as given, so the bytes we signed are the bytes that arrive. Send an object and supertest would serialise it itself, maybe differently.

And the tests that matter just as much:

1. A wrong signature gives 401, and the order stays unpaid.
2. One changed character in a signed body gives 401.
3. An amount one kobo short is logged as a mismatch, and the order stays unpaid.
4. An event we don't handle (`transfer.success`) gets 200 and changes nothing.
5. Marking an unpaid order `ready` gives 422 `order-not-paid`.
6. For the sender: a fake partner server that fails twice and then succeeds gets exactly one successful delivery, with the same `MamaPut-Event-Id` all three times. (Call `runOnce` directly in the test instead of waiting for the timer. That's why it's returned.)

The double-payment race (two webhooks at the same instant) belongs in the Postgres integration tests, like the last-plate race in Testing 2, because only a real database shows it.

## The TypeScript in this lesson
<!-- bite: 2b268704-af38-450d-ad2c-4f256cf14605 -->

1. **`2 ** (attempts - 1)`**: `**` is "to the power of". `2 ** 3` is 8.
2. **`err instanceof Error ? err.message : String(err)`**: In a `catch`, `err` is `unknown`, because JavaScript lets you throw anything, even a number. This gets a message whatever was thrown.
3. **`Object.fromEntries(header.split(",").map((part) => part.split("=", 2)))`**: Turns `"t=1700000000,v1=ab12"` into `{ t: "1700000000", v1: "ab12" }`. `split(",")` makes the pieces, each piece splits on the first `=` into a pair, and `fromEntries` builds an object from the pairs.
4. **`satisfies PaymentProvider & { results: unknown }`**: Checks the fake has everything a `PaymentProvider` needs, *plus* `results`, while keeping its real type, so tests can still reach `fake.results`. `&` combines two types into one that has both.
5. **`return () => clearInterval(timer)`**: `start` returns a function that stops the timer. Returning a "stop" function is a common way to let the caller undo what you started, without exposing the timer itself.

## Your project so far
<!-- bite: e6401f60-5b28-4e1e-8292-e6ef71c9e63d -->

```text
mama-put-api/
├── .env · .env.example           ← NEW settings: PAYSTACK_SECRET_KEY, PUBLIC_URL,
│                                    DELIVERY_WEBHOOK_URL, DELIVERY_WEBHOOK_SECRET
├── .env.test · .gitignore · package.json · tsconfig.json
├── migrations/
│   ├── 001 … 012
│   ├── 013_payments.sql          ← NEW: payments (one row per attempt), orders.paid_at
│   └── 014_webhooks.sql          ← NEW: webhook_events_received, webhook_deliveries
├── uploads/photos/ · openapi/    (POST /orders/{id}/payments and GET /payments/{reference} documented)
├── test/integration/             ← + two webhooks at once settle one payment
└── src/
    ├── server.ts                 ← builds Paystack, the payments service; starts the webhook sender
    ├── app.ts                    ← /webhooks/paystack mounted BEFORE express.json and the rate limit
    ├── api.ts                    ← mounts the payments routes in each version
    ├── payments/
    │   ├── payments.types.ts     ← NEW: PaymentProvider, Payment, PaymentStatus
    │   ├── paystack.ts           ← NEW: the only file that knows Paystack's URLs; timeouts, checked responses
    │   ├── payments.service.ts   ← NEW: startCheckout, settle (the one place that marks paid), check
    │   ├── payments.pg-repository.ts ← NEW: create, findByReference, markSucceeded (conditional), markFailed
    │   ├── payments.routes.ts    ← NEW: POST /orders/:id/payments, GET /payments/:reference
    │   ├── paystack.webhook.ts   ← NEW: raw body → signature → parse → skip seen → settle → record
    │   ├── received-events.ts    ← NEW: has(), record()
    │   └── *.test.ts             ← NEW: signed webhooks, wrong signatures, mismatches, the fake provider
    ├── webhooks/
    │   ├── deliveries.ts         ← NEW: enqueue, claimDue (SKIP LOCKED + lease), markDelivered, markFailed
    │   ├── sender.ts             ← NEW: sign t.body, 2xx only, backoff with jitter, give up after 15
    │   └── sender.test.ts        ← NEW: a fake partner that fails twice
    ├── orders/
    │   ├── orders.types.ts       ← Order gains paidAt
    │   └── orders.service.ts     ← "ready" needs paidAt; enqueues order.ready
    ├── shared/
    │   ├── errors.ts             ← NEW kind: upstream (502)
    │   ├── signatures.ts         ← NEW: hmacHex, sameHex (timing-safe)
    │   └── idempotent.ts · idempotency.store.ts · validate.ts · error-handler.ts · ...
    └── auth/ · admin/ · menu/ · docs/ · db/ · types/ · test-support/
```

## Common mistakes
<!-- bite: 14da8906-a6d0-4673-bf0b-5cf43f8744ba -->

1. **Your own webhooks with no timestamp, no event id, or no retries.** Every one of those is a support call from your partner later.

## Check your understanding
<!-- bite: fc5e305a-69c5-46e0-b8f0-bfb5a25c0504 -->

Try each one before you open the answer.

1. <!-- q: open id="7218c8dc" -->
   Why do we sign `timestamp.body` in our own webhooks instead of just the body?

   <details><summary>Answer</summary>

   So an old webhook can't be replayed. Someone who captures a real signed webhook could resend it unchanged and the signature would still be valid. With the timestamp inside the signature, the receiver rejects anything older than five minutes, and the timestamp can't be changed without breaking the signature.

   </details>

2. <!-- q: open id="116689d4" -->
   Okada Riders' server is down for two hours. What happens to the `order.ready` webhooks during that time, and after?

   <details><summary>Answer</summary>

   They wait in `webhook_deliveries`. Each failed attempt is retried after a growing gap (30 s, 1 min, 2, 4, 8, 16, 32, 64 minutes, plus jitter), so soon after their server comes back every webhook is delivered, each with its original event id. Nothing is lost, and nothing arrives in a flood.

   </details>

3. <!-- q: exact id="aedac401" answer="480" -->
   The backoff is `30 * 2 ** (attempts - 1)` seconds, capped at 6 hours. How many seconds does the sender wait after the 5th failed attempt?

   <details><summary>Answer</summary>

   30 × 2⁴ = 30 × 16 = 480 seconds (8 minutes).

   </details>

4. <!-- q: mcq id="872adb70" -->
   500 webhooks all fail at the same moment because the partner restarted. Why add jitter to the backoff?

   - [x] So the retries spread out instead of all hitting the partner at once
   - [ ] To make the order of delivery random on purpose
   - [ ] To hide our server's address
   - [ ] Jitter makes each retry faster

   <details><summary>Answer</summary>

   Without jitter all 500 would retry at the same instant and knock the partner over again. A random extra spreads them out.

   </details>

5. <!-- q: mcq id="ea75f303" -->
   Two copies of our app both run the sender every 5 seconds. What stops both sending the same delivery?

   - [x] claimDue uses SKIP LOCKED and a lease, so each row is claimed by one sender
   - [ ] Only one copy is allowed to run
   - [ ] The partner ignores duplicates
   - [ ] Redis locks them

   <details><summary>Answer</summary>

   `claimDue` takes due rows with `FOR UPDATE SKIP LOCKED` and gives each a lease, so a row claimed by one sender is skipped by the other.

   </details>

## Practice
<!-- bite: f0614753-eb8d-4610-92ae-19860b4888f5 -->

1. Write `deliveries.ts` in full: `toDelivery`, `markDelivered`, and `markFailed(id, error, retryInSeconds | null)`, where `null` means give up.
2. Add an admin-only route, `GET /v2/admin/webhook-deliveries?status=failed`, that lists deliveries that gave up, using Pagination, Filtering, Searching, Sorting and Field Selection 1's pagination, and `POST /v2/admin/webhook-deliveries/:id/retry`, which makes one due again.
3. Write the six tests listed in step 2.

**Done when** a Paystack test payment marks the order paid exactly once (check `paid_at` and the payment's `status` in the database), the same webhook sent three times changes nothing more, a wrong or missing signature gets 401, the kitchen can't mark an unpaid order ready, and stopping a fake partner server for a few minutes delays `order.ready` webhooks without losing any.

## Before moving on
<!-- bite: 344c16f5-ef4a-4b72-b1dd-2a82f32d03d7 -->

Mama Put now takes real money. The customer pays on Paystack's page, Paystack tells us with a signed webhook, we check every detail, and the order is paid exactly once, whatever arrives twice. When the food is ready, Okada Riders hears about it through our own signed webhooks, with retries that survive their bad days.

But look at what we built by hand along the way: a table of work to do, a loop that wakes up every 5 seconds, retries with backoff, a lease so two servers don't collide. That's a job queue, and we'll need many more: receipts by email, the hourly check on unsettled payments, resizing dish photos, refunds. Writing a little queue for each would be a mess. So we use a real one.

**Next:** [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]]. What belongs in a job, BullMQ on Redis, and a worker that runs as its own program.

## Related
<!-- bite: 10cbd8f2-29be-4c66-a4d1-a7f302417bbb -->

- [[backend/frameworks/express/05-what-real-products-need/037-payments-and-webhooks-2|Previous: Payments and Webhooks 2]]
- [[backend/frameworks/express/04-who-can-do-what/032-idempotency-1|Idempotency]] — the same "safe to repeat" idea, for requests coming from our own customers
- [[backend/frameworks/express/04-who-can-do-what/031-security-2|Security]] — why the secret key must never reach the browser, and treating URLs as hostile input
- [[devops/02-networking-and-web/03-local-https-tunnels|Local HTTPS Tunnels]] — letting Paystack reach your laptop during development
- [[backend/03-api-engineering/index|API Design]] — webhooks among the other ways systems talk

## About this lesson
<!-- bite: 79a9b590-b2b2-48dd-bac9-e66fca9a36f2 -->

**Level:** Intermediate → Advanced. Lesson 38, part 3 of 3 on payments and webhooks, in [[backend/frameworks/express/index|Express]]. Covers sending signed webhooks with a timestamp and event id, a delivery table claimed with `SKIP LOCKED` and a lease, backoff with jitter and giving up, and testing webhooks both ways with fakes. Split from the single "Payments and Webhooks" lesson on 2026-12-09.
