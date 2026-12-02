---
id: c4dafeed-69a6-4beb-be22-f7dcd525f1e3
---

# Breaking It: Money and Flaky Networks

**Payments meet the worst of real networks: a customer taps Pay twice, refreshes while it spins, or loses signal after the card was charged; an idempotency key makes every repeat of one payment get the first one's answer, and the server must finish what it started even if the customer has gone.**

## What goes wrong with payments
<!-- bite: 621037ae-22bb-460b-8fdf-ebede53dd4fd -->

On a phone on a Lagos bus, "Pay ₦30" spins for three seconds. The customer taps it again. Or refreshes. Or the bus goes into an underpass and the connection drops just after the card was charged. Every one of those is normal, and each can charge twice or take money for an order that says unpaid.

The fix is an **idempotency key**: the app makes one random key when the checkout screen opens and sends it with every attempt to pay for that checkout, the first tap, the second tap, the refresh. The server claims the key in the database before charging. A repeat with the same key doesn't charge; it waits for the first attempt and gives the same answer. That's the same idea as [[backend/12-microservices/07-sagas-2/index|Sagas 2]]'s idempotent steps, applied to the request a customer makes.

The other half is the network itself: a server that stops work when the customer disconnects, and one that lets a client hold a connection open forever by sending its request a byte at a time. This lesson tests all four.

## Before you start
<!-- bite: 134cc6f4-a825-4824-ab83-50d034fdadf2 -->

You should have finished [[backend/15-testing-and-hardening/09-breaking-it-input/index|Breaking It: Input]], and idempotency from [[backend/15-testing-and-hardening/01-backend-best-practices/index|Backend Best Practices]].

After this lesson you will be able to:

1. Make a payment endpoint idempotent with a key the client sends.
2. Answer a repeat that arrives while the first attempt is still running.
3. Explain why a server must not abandon a payment when the client disconnects.
4. Set server timeouts so slow clients can't hold connections open.

## Where we stopped
<!-- bite: 7b0ea9b8-a80d-445d-9c87-d0c916774626 -->

Inputs are checked. Today `pay.sql` adds orders and a `payments` table keyed by idempotency key, and `pay.ts` has a stand-in card provider that takes 200 ms a charge and a payment endpoint with two switches: `idempotent` and `stopOnDisconnect`.

## Think of it like this
<!-- bite: b0192847-fe57-4a0a-bee5-9090c8d623fb -->

A customer hands the cashier ₦30, and while the cashier counts, she gets nervous and hands over another ₦30. Without a rule, the cashier takes both. With the rule, every order has a ticket number; the cashier writes "ticket 2: being paid" before taking any money, and when the same ticket comes again, says "already being paid, one moment" and hands back the receipt from the first payment.

Another customer pays and then runs for her bus before the receipt is printed. A careless cashier tears up the order because "she left", but keeps the money. A careful one finishes the order, so when she comes back, it's there and paid.

**Where the picture stops working.** The cashier can see the customer. A server only sees a connection, which can drop for many reasons, including the customer's phone switching from Wi-Fi to data.

## Terms used in this lesson
<!-- bite: 6fbf2825-fc80-4b6b-8a01-644d7b7a548b -->

1. **Idempotency key**: This is a random key a client sends with a request, the same on every retry, so the server can tell a repeat from a new request.
2. **Double submission**: This is the same request sent twice by a double tap, a refresh or an automatic retry.
3. **Client disconnect**: This is the connection closing before the server answers, while the server's work may already be under way.
4. **Slowloris**: This is an attack, or a very bad connection, that sends a request very slowly to hold a server connection open.
5. **`headersTimeout` and `requestTimeout`**: These are how long Node's HTTP server waits for a request's headers, and for the whole request, before closing the connection.

## Step 1: tables
<!-- bite: 7e459971-f882-49d2-b5e5-1e10bf6458b0 -->

Create `pay.sql`:

```sql
CREATE TABLE orders (id bigint PRIMARY KEY, total_kobo int NOT NULL, status text NOT NULL DEFAULT 'unpaid');
-- One row per payment attempt the customer meant once. The key comes from the app, made once per checkout,
-- and sent again on every retry, refresh or double tap.
CREATE TABLE payments (
  idempotency_key text PRIMARY KEY,
  order_id        bigint NOT NULL REFERENCES orders,
  status          text NOT NULL,          -- 'charging', then 'paid' or 'failed'
  charge_id       text
);
INSERT INTO orders VALUES (1, 3000), (2, 3000), (3, 3000), (4, 3000);
```

**Done when** `pay.sql` exists.

## Step 2: the payment endpoint
<!-- bite: e952a44f-4e28-44ca-8364-5e9efde8816e -->

Create `pay.ts`:

```ts
import { randomUUID } from "node:crypto";
import { createServer } from "node:http";
import type pg from "pg";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// A stand-in card provider: each charge takes `ms` and is recorded. Real providers also accept an
// idempotency key; this one doesn't, so the server's own key is all that stands between a double tap and
// a double charge.
export function fakeProvider(ms: number) {
  const charges: { order: number; amount: number }[] = [];
  return { charges, async charge(order: number, amount: number) { await sleep(ms); charges.push({ order, amount }); return randomUUID(); } };
}
type Provider = ReturnType<typeof fakeProvider>;

// POST /orders/:id/pay. With `idempotent`, the Idempotency-Key header is claimed in the payments table
// before charging; a repeat with the same key gets the first attempt's result instead of a new charge.
// With `stopOnDisconnect`, the server gives up and rolls the order back if the customer's connection drops,
// which is the mistake: the charge may already have happened.
export function payApi(db: pg.Pool, provider: Provider, o: { idempotent: boolean; stopOnDisconnect: boolean }) {
  // Close connections whose headers or body arrive too slowly, so a slow or hostile client can't hold them
  // open. Node checks these every connectionsCheckingInterval (30 seconds unless set).
  const timeouts = { headersTimeout: 2_000, requestTimeout: 10_000, connectionsCheckingInterval: 500 };
  return createServer(timeouts, async (req, res) => {
    const send = (status: number, body: object) => { if (!res.destroyed) { res.statusCode = status; res.end(JSON.stringify(body)); } };
    const id = Number(req.url!.match(/^\/orders\/(\d+)\/pay$/)?.[1]);
    const { rows: [order] } = await db.query("SELECT * FROM orders WHERE id = $1", [id]);
    if (!order) return send(404, {});
    let gone = false;
    res.on("close", () => { if (!res.writableEnded) gone = true; });

    if (!o.idempotent) {
      if (order.status === "paid") return send(200, { status: "paid" });
      await provider.charge(id, order.total_kobo);
      if (o.stopOnDisconnect && gone) return;                 // "they left, so forget it": but the money's gone
      await db.query("UPDATE orders SET status = 'paid' WHERE id = $1", [id]);
      return send(200, { status: "paid" });
    }

    const key = String(req.headers["idempotency-key"] ?? "");
    if (!key) return send(400, { error: "Idempotency-Key header required" });
    const claimed = await db.query(
      "INSERT INTO payments (idempotency_key, order_id, status) VALUES ($1, $2, 'charging') ON CONFLICT DO NOTHING", [key, id]);
    if (claimed.rowCount === 0) {
      // A repeat: wait for the first attempt to finish, then give the same answer.
      for (let i = 0; i < 100; i++) {
        const { rows: [p] } = await db.query("SELECT status FROM payments WHERE idempotency_key = $1", [key]);
        if (p.status !== "charging") return send(200, { status: p.status, repeat: true });
        await sleep(50);
      }
      return send(409, { status: "charging", repeat: true });
    }
    const charge = await provider.charge(id, order.total_kobo);   // carries on even if the customer has gone
    await db.query("UPDATE payments SET status = 'paid', charge_id = $2 WHERE idempotency_key = $1", [key, charge]);
    await db.query("UPDATE orders SET status = 'paid' WHERE id = $1", [id]);
    send(200, { status: "paid" });
  });
}
```

1. **The claim**: `INSERT … ON CONFLICT DO NOTHING` on the key, before charging. Exactly one request per key gets `rowCount` 1, so exactly one charges.
2. **A repeat** polls the payment row until it's no longer `charging`, then answers with its status. A real API might answer `409` straight away with "payment in progress"; waiting is kinder to a customer who refreshed.
3. **The charge isn't tied to the connection**: once started, the server finishes and records it, whether or not anyone is still listening.
4. **The timeouts** close connections whose headers take more than 2 seconds or whose whole request takes more than 10.

**Done when** `pay.ts` exists.

## Step 3: a double tap
<!-- bite: 5bf7eeac-e0bf-4e81-9911-838e21dac2d0 -->

Send two payments for one order at the same moment, without a key, then with the same key.

<details><summary>What you should see</summary>

Without a key: 2 charges. Both requests read the order as unpaid before either finished. With the key: 1 charge, and both requests answer "paid", the second marked as a repeat. Disabling the button after the first tap helps, and is worth doing, but it doesn't stop a refresh, a retry by the app, or a second tab, so the server has to be the one that refuses.

</details>

![A double tap on Pay: without a key both requests charge; with one key, the second finds the key claimed, waits for the first, and gets its answer](../../images/bt-double-tap.svg)

**Done when** the key cut it to one charge.

## Step 4: refreshing while paying
<!-- bite: c4186d46-0ce1-449f-944f-96e5df9704e4 -->

Start a payment, and 50 ms later, while the card is being charged, send the same key again.

<details><summary>What you should see</summary>

One charge. The refresh waited until the first attempt finished and got `{ status: "paid", repeat: true }`. The customer sees "paid" instead of a second charge or an error. The key must be made once per checkout and kept by the app across a refresh (in the page's state or storage), or a refresh makes a new key and a new charge.

</details>

**Done when** the refresh got the first attempt's answer.

## Step 5: the connection drops
<!-- bite: 378b6fdf-4180-4298-96f3-b6cc94bc5b16 -->

Start a payment and abort it 50 ms later, after the charge started. Do it with the version that stops when the customer disconnects, and with the one that carries on.

<details><summary>What you should see</summary>

Stopping: 1 charge, and the order still `unpaid`. The money is taken and the order doesn't know, which is the worst outcome: an angry customer and a manual refund. Carrying on: 1 charge, the order `paid`, and when the customer comes back with the same key, they get "paid". Work that changes money or stock should finish once begun; only read-only work, like a slow search, is worth cancelling when the client leaves.

</details>

![The connection drops after the charge started: a server that stops leaves money taken and the order unpaid; one that carries on records the payment, and the customer's retry finds it paid](../../images/bt-disconnect.svg)

**Done when** carrying on left the order paid.

## Step 6: a connection that crawls
<!-- bite: d0b34799-2109-40b5-be61-31575c1da629 -->

Open a raw connection, send the start of a request, then one more header line every half second, and time how long until the server closes it.

<details><summary>What you should see</summary>

About 2 seconds: `headersTimeout`. Without it, a few hundred such connections can tie up a server's file descriptors and memory. Node's defaults (60 seconds for headers, 5 minutes for the request) are generous; set them to what your slowest real customer needs, and put a reverse proxy such as nginx in front, which also buffers slow uploads before they reach Node.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py breaking-it-money-and-flaky-networks/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** the slow connection was closed within about 2 seconds.

## Step 7: your turn
<!-- bite: cd3705fb-de8f-4103-8a72-1cdb102b703a -->

On your own, without the lab: the real card provider sometimes answers with a timeout, and the charge may or may not have happened. Extend `pay.ts`'s design so the order ends correct either way, and write the test that proves it.

<details><summary>What you should see</summary>

Pass the same idempotency key to the provider, which most real providers accept, so a repeated charge request returns the first one's result. On a timeout, leave the payment `charging` and don't answer "failed"; a job (from section 10) asks the provider for that key's result until it gets one, then marks the payment and order `paid` or `failed` and tells the customer. The repeat path in Step 2 then waits or answers "still processing". The test: make the fake provider charge and then time out, call pay, assert the order is `charging`, run the job, assert `paid` with exactly one charge; and the same with a provider that times out without charging, ending `failed` with none.

</details>

**Done when** both timeout cases end correct with at most one charge.

## Check your understanding
<!-- bite: 73c7194e-1bea-4bdd-9c0e-b8f940f40ad6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6fb6ec00" -->
   Where should the idempotency key for a checkout be created?

   - [ ] by the server, on each request
   - [x] by the app, once when the checkout starts, and sent with every attempt to pay for it
   - [ ] from the order id and the time
   - [ ] by the card provider

   <details><summary>Answer</summary>

   It must be the same for every repeat of one intended payment, and different for a genuinely new one. Only the client knows which is which.

   </details>

2. <!-- q: exact id="e4763bdc" answer="1" -->
   With this lesson's idempotent endpoint, a customer taps Pay three times and refreshes twice, all with the same key. How many charges are made?

   <details><summary>Answer</summary>

   1. The first request claims the key; the other four find it claimed and wait for its result.

   </details>

3. <!-- q: mcq id="0e7c7e2e" -->
   Why is disabling the Pay button after the first tap not enough?

   - [ ] it doesn't work on phones
   - [x] refreshes, a second tab, and automatic retries by the app or the network still send the request again
   - [ ] buttons can't be disabled
   - [ ] it makes the page slower

   <details><summary>Answer</summary>

   The button is a courtesy. Only the server sees every copy of the request, so only it can refuse the repeats.

   </details>

4. <!-- q: mcq id="0c58a584" -->
   The customer's connection drops after the server has asked the card provider to charge. What should the server do?

   - [ ] roll back the order, since the customer has gone
   - [x] finish: record the charge and mark the order paid, so a retry with the same key finds it
   - [ ] charge again when they reconnect
   - [ ] refund automatically

   <details><summary>Answer</summary>

   The charge can't be undone by leaving. Finishing keeps the order and the money in agreement.

   </details>

5. <!-- q: open id="541a7960" -->
   Support reports that some customers were charged twice last month, all on the same evening, when the payment page was slow. Describe how you'd confirm the cause from logs and data, and the changes in the app and the server.

   <details><summary>Answer</summary>

   Confirm: find orders with two charges at the provider (their dashboard, or charges in your payments table) and look at the request logs for those orders, by order id or the request ids from [[backend/14-production-engineering/01-observability-1/index|Observability 1]]: two `POST /pay` seconds apart from the same customer, during a period when the payment p99 was high, would show double taps or refreshes on a slow page. Server: require an idempotency key on `POST /pay`, claim it with a unique constraint before charging, return the first attempt's result for repeats, finish payments even when the client disconnects, and pass the key to the provider too. App: create the key once per checkout and keep it across refreshes, disable the button and show "processing" after the first tap, and retry with the same key, never a new one. Then refund the double charges and add a test like Step 3's to the suite.

   </details>

## Before moving on
<!-- bite: 0e613271-eb51-47aa-b974-87e79b7a93e1 -->

The last lesson of the section tests what nobody clicks: the emails that must go out, errors recorded without leaking, private data kept out of answers, and the backup you'll need one day. [[backend/15-testing-and-hardening/11-breaking-it-operations/index|Breaking It: Operations]].

## Related
<!-- bite: f66f1fdc-bba8-4763-b36b-782f7df3d46a -->

- [[backend/12-microservices/07-sagas-2/index|Sagas 2]]: idempotent steps.
- [[backend/15-testing-and-hardening/01-backend-best-practices/index|Backend Best Practices]]: idempotency as a habit.
- [[backend/14-production-engineering/05-chaos-testing/index|Chaos Testing]]: timeouts and retries between services.

## About this lesson
<!-- bite: de4bc295-0740-4c9c-b20e-63633a278bad -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 15.
- **Checked (once run):** the lab runs the payment API in the test process against a throwaway PostgreSQL with `pg` 8.23.1 and a stand-in provider (200 ms a charge), and asserts: two simultaneous payments for one order make 2 charges without a key and 1 with the same key, both answering paid; a repeat 50 ms into a payment makes no second charge and answers paid as a repeat; a connection aborted 50 ms in leaves 1 charge and an unpaid order when the server stops on disconnect, and 1 charge and a paid order when it carries on; a connection sending a header line every 500 ms is closed by the server between 1.5 and 4 seconds after it started. Step 7 is the learner's own and isn't in the lab.
