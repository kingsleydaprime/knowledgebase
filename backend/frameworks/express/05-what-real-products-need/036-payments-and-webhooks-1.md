---
id: 63b60362-91cb-4260-86a3-9ad737b40698
---

# Payments and Webhooks 1: Starting a Checkout

**A webhook is an HTTP request that another system sends to *your* server when something happens on its side.**

## Before you start
<!-- bite: 086edf79-6311-4b66-beb8-a457976e4f9d -->

You should have tested, idempotent orders from [[backend/frameworks/express/04-who-can-do-what/035-testing-2|Testing 2]], with money in kobo (from the practice in [[backend/frameworks/express/03-designing-the-api-properly/022-versioning-2|Versioning 2]]).

After this lesson you will be able to:

1. Explain why a payment can't be finished inside one request, and why the redirect back to your site can't be trusted.
2. Wrap an outside service like Paystack in one small file, with timeouts and checked responses.
3. Start a Paystack checkout from Express, with an amount in kobo and a reference you control.

## What a webhook is
<!-- bite: 0bd2be45-d265-4315-b4df-19edcd106cff -->

Orders are tested and safe to retry, but nobody pays for them. So how does an API take money, when the paying happens on someone else's website, in someone else's time? **Instead of you asking "has Ada paid yet?" every few seconds, the payment company calls you and says "Ada just paid".** Payments are where you meet webhooks first, because a payment finishes on someone else's website, in someone else's time, and the only reliable way to hear about it is for them to tell you.

This is part 1 of 3. Here we plan the payment, build the tables and the Paystack client, and start a checkout. Part 2 receives Paystack's webhook and marks the order paid exactly once; part 3 sends our own webhooks to a delivery partner.

## Where we stopped
<!-- bite: 16748712-d97c-454c-9de5-043f1bb78dc7 -->

Right now, placing an order writes a row and takes the portions. Nobody pays. Ada could order twenty plates of jollof and walk away.

Mama wants it simple: you order, you pay, and only then does the kitchen cook. And when the food is ready, the okada riders from **Okada Riders** (the delivery company Mama works with) should hear about it straight away, without someone phoning them.

So this lesson has two directions:

1. **Webhooks coming in**: Paystack telling us "this payment succeeded".
2. **Webhooks going out**: us telling Okada Riders "order 42 is ready for pickup".

## Think of it like this
<!-- bite: a6b716af-e2d5-4d9a-a59f-03a16d851c7a -->

Ada buys a plate, but she pays at the bank across the road, not at Mama's table. Mama can't see the bank.

Ada comes back and says "I've paid, see?" and waves a paper. Should Mama believe the paper? Anyone can write on paper.

So Mama and the bank agree on a better way. When someone pays, the bank sends its own messenger to Mama, with a note sealed with a stamp only the bank has. Mama checks the stamp, and *then* she believes it. If the messenger comes twice with the same note, she doesn't cook twice.

The messenger is the webhook. The stamp is the signature. Ada's paper is the redirect back to our website, and we never trust it by itself.

**Where the picture stops working.** A real messenger knows when he has delivered the note. A webhook doesn't always: the request can be lost, or our server can be down. So the bank keeps sending the same note until Mama says "got it", and Mama must be ready to receive the same note many times.

## Terms used in payments and webhooks
<!-- bite: 65a3da5b-c9ed-418d-bb1e-b468050af33f -->

1. **Payment provider**: This is the company that takes the card or bank transfer and moves the money, here **Paystack**. We never touch card numbers ourselves; the customer types them on Paystack's page.
2. **Checkout**: This is Paystack's payment page. We ask Paystack to start one, and it gives us a link to send the customer to.
3. **Reference**: This is a unique name *we* give each payment attempt, like `mp-42-0c9e…`. It's how we and Paystack talk about the same payment.
4. **Verify call**: This is an API call *we* make to Paystack, asking "what really happened to payment `mp-42-…`?". It's our backup when we haven't heard a webhook.

## Step 1: why paying can't happen in one request
<!-- bite: 8b00f80d-67de-4486-8ada-9f0d51c46b03 -->

Every request so far went: request in, work, answer out, done. A payment can't work like that, because the middle part happens somewhere we can't see:

1. Ada asks us to pay for order 42.
2. We ask Paystack to start a checkout. Paystack gives us a link.
3. We send Ada the link. Her app opens Paystack's page.
4. Ada types her card details, and maybe a one-time code from her bank. This could take ten seconds or ten minutes. She might give up.
5. Paystack sends Ada's browser back to our site.
6. Separately, Paystack sends **us** a webhook: `charge.success` for `mp-42-…`.

Step 5 is tempting. Ada's browser lands on `https://mamaput.example/payment-done?reference=mp-42-…`, so why not mark the order paid right there?

Because anyone can type that URL. Ada (or someone less honest than Ada) can visit it without paying a kobo. And the opposite also happens: Ada pays, closes the tab before the redirect, and never lands on step 5 at all. The redirect is just the browser, and the browser is the customer's.

So, the rule for the whole lesson: **an order becomes paid only when Paystack itself says so**: through a signed webhook, or through a verify call we make to Paystack ourselves.

## Seeing a payment
<!-- bite: a9a0f6e6-a047-4124-83ca-fd0c8c26d58c -->

The whole journey of one payment, numbered. This part builds steps 1 to 3; part 2 builds the webhook.

![Paying for order 42: the app asks Mama Put API to start a payment, which records reference mp-42 as started with the amount in kobo and asks Paystack for a checkout link; Ada pays on Paystack's page; the redirect back is only a hint anyone can visit, while the signed webhook charge.success, or our own verify call, is what sets paid_at exactly once](../../../images/ex-payment-flow.svg)

## Step 2: the tables
<!-- bite: 37fe285f-fb76-4b7f-b270-71bb7fd09512 -->

`migrations/013_payments.sql`:

```sql
CREATE TABLE payments (
  id           bigint  GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id     bigint  NOT NULL REFERENCES orders (id),
  reference    text    NOT NULL UNIQUE,
  amount_kobo  integer NOT NULL CHECK (amount_kobo > 0),
  status       text    NOT NULL DEFAULT 'started'
               CHECK (status IN ('started', 'succeeded', 'failed')),
  created_at   timestamptz NOT NULL DEFAULT now(),
  settled_at   timestamptz
);

CREATE INDEX payments_order_id_idx ON payments (order_id);

ALTER TABLE orders ADD COLUMN paid_at timestamptz;
```

Why a separate `payments` table, instead of a `paid` column on the order? Because one order can have **several payment attempts**. Ada starts paying, her card is declined, she tries another card. Each attempt gets its own row and its own reference. The order is paid when one of them succeeds, and `orders.paid_at` records when.

`amount_kobo` is copied onto the payment when it starts. That's the amount we *asked* for, and later we'll check Paystack collected exactly that.

`migrations/014_webhooks.sql`:

```sql
-- Webhooks we've received and finished handling.
CREATE TABLE webhook_events_received (
  provider     text NOT NULL,
  event_key    text NOT NULL,
  handled_at   timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (provider, event_key)
);

-- Webhooks we send, and how far each has got.
CREATE TABLE webhook_deliveries (
  id              uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  url             text        NOT NULL,
  event_type      text        NOT NULL,
  payload         jsonb       NOT NULL,
  attempts        integer     NOT NULL DEFAULT 0,
  next_attempt_at timestamptz NOT NULL DEFAULT now(),
  delivered_at    timestamptz,
  last_error      text,
  created_at      timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX webhook_deliveries_due_idx
  ON webhook_deliveries (next_attempt_at)
  WHERE delivered_at IS NULL;
```

The first table is for webhooks coming in, the second for webhooks going out. We'll fill each in its own step. (The index has a `WHERE`, which makes it a **partial index**: it only holds rows that still need sending, so it stays small however many thousands have been delivered.)

Run `npm run migrate`.

## Step 3: talking to Paystack
<!-- bite: 21ec5efc-f045-4678-9d23-8e5b6e092488 -->

Every outside service gets one small file that knows how to talk to it, and the rest of the app talks to that file through a type we own. It's the same idea as the repositories: the orders service doesn't know about SQL, and the payments service won't know about Paystack's URLs.

`src/payments/payments.types.ts`:

```ts
export type PaymentProvider = {
  startCheckout(input: {
    email: string;
    amountKobo: number;
    reference: string;
    callbackUrl: string;
  }): Promise<{ checkoutUrl: string }>;

  verify(reference: string): Promise<{
    succeeded: boolean;
    amountKobo: number;
    currency: string;
  }>;
};

export type PaymentStatus = "started" | "succeeded" | "failed";

export type Payment = {
  id: string;
  orderId: string;
  reference: string;
  amountKobo: number;
  status: PaymentStatus;
};
```

Before writing the Paystack file, one new kind of error. So far every error was the *client's* fault (400s) or a broken rule. Now there's a third case: Paystack is down, or slow, or answers nonsense. That's nobody's fault in the request, and the usual status is **502 Bad Gateway**: "I'm a gateway to another service, and it let me down". In `src/shared/errors.ts`, add one more kind:

```ts
export type ErrorKind =
  | "invalid"
  | "unauthenticated"
  | "forbidden"
  | "not_found"
  | "conflict"
  | "rule_broken"
  | "upstream";       // a service we depend on failed
```

and in the error handler's table, `upstream: 502`. TypeScript won't compile until you add it, thanks to `Record<ErrorKind, number>` from [[backend/frameworks/express/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]].

Now `src/payments/paystack.ts`:

```ts
import { z } from "zod";
import { AppError } from "../shared/errors.ts";
import type { PaymentProvider } from "./payments.types.ts";

const BASE_URL = "https://api.paystack.co";

const InitializeResponse = z.object({
  status: z.literal(true),
  data: z.object({ authorization_url: z.url(), reference: z.string() }),
});

const VerifyResponse = z.object({
  status: z.literal(true),
  data: z.object({
    status: z.string(),          // "success", "failed", "abandoned", ...
    amount: z.number().int(),    // in kobo
    currency: z.string(),
  }),
});

const upstream = (code: string) =>
  new AppError("upstream", code, "We couldn't reach the payment service. Please try again.");

export function createPaystack(secretKey: string): PaymentProvider {
  async function call<T>(path: string, schema: z.ZodType<T>, init: RequestInit = {}): Promise<T> {
    let res: Response;
    try {
      res = await fetch(`${BASE_URL}${path}`, {
        ...init,
        headers: {
          Authorization: `Bearer ${secretKey}`,
          "Content-Type": "application/json",
        },
        signal: AbortSignal.timeout(10_000),
      });
    } catch {
      throw upstream("payment-provider-unreachable");
    }
    if (!res.ok) throw upstream("payment-provider-error");

    const parsed = schema.safeParse(await res.json().catch(() => null));
    if (!parsed.success) throw upstream("payment-provider-bad-response");
    return parsed.data;
  }

  return {
    async startCheckout({ email, amountKobo, reference, callbackUrl }) {
      const body = await call("/transaction/initialize", InitializeResponse, {
        method: "POST",
        body: JSON.stringify({ email, amount: amountKobo, reference, callback_url: callbackUrl }),
      });
      return { checkoutUrl: body.data.authorization_url };
    },

    async verify(reference) {
      const body = await call(`/transaction/verify/${encodeURIComponent(reference)}`, VerifyResponse);
      return {
        succeeded: body.data.status === "success",
        amountKobo: body.data.amount,
        currency: body.data.currency,
      };
    },
  };
}
```

Three habits in there, and they matter for every outside service, not just Paystack:

1. **A timeout on every call.** `AbortSignal.timeout(10_000)` gives up after 10 seconds. Without it, if Paystack hangs, Ada's request hangs with it, and so does every request behind hers. [[backend/frameworks/express/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1]] goes much further with this.
2. **Validate what comes *back*.** We validate what clients send us (Input Validation 1 and 2). An outside service's answer is input too. If Paystack ever changes its response, we get a clear `payment-provider-bad-response`, not `Cannot read properties of undefined` somewhere deep in our code.
3. **Don't pass their errors to our customers.** Paystack's error messages are written for us, not for Ada, and can mention things she shouldn't see. She gets a calm "please try again"; the details go in our logs.

`amount` is in kobo. That's why we moved to kobo in Versioning 1: ₦3,000 is `300000`. Send `3000` and Ada is asked to pay ₦30.

## Step 4: starting a checkout
<!-- bite: 228685c2-efea-46ac-a364-d42c8f9fcc4e -->

The customer flow is a new route: "pay for this order". It creates a payment attempt, asks Paystack for a checkout link, and gives the link back.

`src/payments/payments.service.ts`:

```ts
import { randomUUID } from "node:crypto";
import { conflict } from "../shared/errors.ts";
import type { AuthUser } from "../auth/auth.types.ts";
import type { OrdersService } from "../orders/orders.service.ts";
import type { UsersRepository } from "../auth/users.types.ts";
import type { PaymentsRepository } from "./payments.pg-repository.ts";
import type { PaymentProvider } from "./payments.types.ts";

export function createPaymentsService(deps: {
  payments: PaymentsRepository;
  ordersService: OrdersService;
  users: UsersRepository;
  provider: PaymentProvider;
  publicUrl: string;
  log: (message: string, details: object) => void;
}) {
  const { payments, ordersService, users, provider, publicUrl, log } = deps;

  return {
    async startCheckout(actor: AuthUser, orderId: string) {
      const order = await ordersService.get(actor, orderId);   // 404 if it isn't Ada's
      if (order.paidAt) throw conflict("order-already-paid", "This order is already paid.");

      const user = await users.findById(actor.id);
      if (!user) throw conflict("account-missing", "Your account no longer exists.");

      const reference = `mp-${order.id}-${randomUUID()}`;
      await payments.create({ orderId: order.id, reference, amountKobo: order.totalKobo });

      const { checkoutUrl } = await provider.startCheckout({
        email: user.email,
        amountKobo: order.totalKobo,
        reference,
        callbackUrl: `${publicUrl}/payment-done`,
      });
      return { reference, checkoutUrl };
    },

    // The ONE place that marks a payment as succeeded. Both the webhook and the
    // verify call end up here, and it's safe to call many times.
    async settle(reference: string, seen: { succeeded: boolean; amountKobo: number; currency: string }) {
      const payment = await payments.findByReference(reference);
      if (!payment) {
        log("payment for an unknown reference", { reference });
        return "unknown" as const;
      }
      if (!seen.succeeded) {
        await payments.markFailed(reference);
        return "failed" as const;
      }
      if (seen.currency !== "NGN" || seen.amountKobo !== payment.amountKobo) {
        log("PAYMENT AMOUNT MISMATCH", { reference, expected: payment.amountKobo, got: seen.amountKobo, currency: seen.currency });
        return "mismatch" as const;
      }
      const result = await payments.markSucceeded(reference);
      if (result === "order-was-already-paid") {
        log("order paid twice, refund needed", { reference, orderId: payment.orderId });
      }
      return result;
    },
  };
}

export type PaymentsService = ReturnType<typeof createPaymentsService>;
```

Look at what `startCheckout` reuses. `ordersService.get(actor, orderId)` already hides other customers' orders as 404 (Authorization 2), so Bayo can't start paying for Ada's order. The amount comes from **our** database, never from the request: a client that sends `{ "amount": 100 }` has nowhere to put it.

The reference is `mp-` + the order id + a random UUID. Paystack only allows letters, digits, `-`, `.` and `=` in a reference, which is why it's dashes and not underscores. The order id makes it readable in Paystack's dashboard; the random part makes every attempt unique, so Ada's second try doesn't clash with her first.

Now `settle`, the most important function in this lesson. It checks three things before believing a "success":

1. **We know this reference.** A webhook for a payment we never started gets logged and ignored.
2. **The currency and amount are exactly what we asked for.** If someone found a way to pay ₦30 for a ₦3,000 order, this is where it stops. A mismatch is logged loudly, because it should never happen and someone must look.
3. **It hasn't already been counted.** That's inside `markSucceeded`, next.

And at the end, one awkward case. Ada opens checkout in two tabs and pays in both. Both succeed at Paystack; she's paid twice. Our database can't undo that, so we log "refund needed" and someone refunds the second payment from the Paystack dashboard. ([[backend/frameworks/express/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]] turns that log line into an automatic refund.)

`src/payments/payments.pg-repository.ts`, the important method:

```ts
async markSucceeded(reference: string) {
  return inTransaction(pool, async (tx) => {
    const updated = await tx.query<{ order_id: string }>(
      `UPDATE payments SET status = 'succeeded', settled_at = now()
        WHERE reference = $1 AND status = 'started'
       RETURNING order_id`,
      [reference],
    );
    if (updated.rowCount === 0) return "already-settled" as const;

    const order = await tx.query(
      "UPDATE orders SET paid_at = now() WHERE id = $1 AND paid_at IS NULL",
      [updated.rows[0].order_id],
    );
    return order.rowCount === 1 ? ("paid" as const) : ("order-was-already-paid" as const);
  });
},
```

The same trick for the third time: a conditional `UPDATE`. `WHERE status = 'started'` means only the **first** caller changes the row. If the webhook arrives twice at the same instant, Postgres locks the row for the first, and the second finds the status already `succeeded` and updates nothing. No double counting, without any "check, then update" race. The transaction makes sure the payment and the order change together, or not at all.

The other methods (`create`, `findByReference`, `markFailed` with `WHERE status = 'started'`) are plain SQL like Data with PostgreSQL 2. Write them in the practice.

The route, in `src/payments/payments.routes.ts`:

```ts
router.post("/orders/:id/payments", requireUser, idempotent, async (req, res) => {
  const { id } = validate(IdParams, req.params, "params");
  const checkout = await paymentsService.startCheckout(req.user!, id);
  res.status(201).json({ data: checkout });
});
```

`idempotent` is Idempotency 2's middleware, so a retried "Pay" tap gets the same checkout link back instead of starting a second payment.

```bash
curl -X POST http://localhost:3000/v2/orders/42/payments \
  -H "Authorization: Bearer $TOKEN" \
  -H "Idempotency-Key: pay-42-first-try"
```

```json
{
  "data": {
    "reference": "mp-42-0c9e2b7e-3f4a-4d61-9a55-1d2b8e6f7a10",
    "checkoutUrl": "https://checkout.paystack.com/abc123xyz"
  }
}
```

Open that link in a browser and you'll see Paystack's test checkout. Paystack's docs list the test cards that succeed or fail. Pay with a successful one. Paystack now wants to tell us about it, which brings us to the webhook.

## The TypeScript in this lesson
<!-- bite: 1027d5cc-a81a-411f-801b-eb5630a89efb -->

1. **`z.literal(true)`**: A schema that accepts only that exact value. `status: z.literal(true)` means "Paystack must say `status: true`", so a `false` response fails validation.
2. **`z.url()`**: In zod 4, the check for a valid URL is its own function at the top level, not `z.string().url()`.
3. **`z.looseObject({})`**: An object schema that keeps any fields it doesn't list, instead of dropping them. We need the webhook's `data` intact, because different events put different things in it, and we parse it properly once we know which event it is.
4. **`async function call<T>(path: string, schema: z.ZodType<T>, ...): Promise<T>`**: A generic function. `T` is whatever shape the schema describes, so passing `VerifyResponse` makes `call` return exactly that shape, fully typed, with no casting.
5. **`let res: Response;` then assigned inside `try`**: Declaring it before the `try` means it's still usable after. `Response` here is the built-in `fetch` response type, not Express's `Response`. They're different things with the same name, and this file never imports Express's.

## The TypeScript in this lesson, continued
<!-- bite: 329e83a1-d083-4718-b1a8-e1046922ccbc -->

The rest of the TypeScript this lesson used.

6. **`init: RequestInit = {}`**: `RequestInit` is the built-in type for `fetch`'s options (method, headers, body). `= {}` is a default, used when the caller passes nothing.
7. **`{ ...init, headers: {...} }`**: Copies everything from `init`, then sets `headers`. Later properties win, so our headers always replace any passed in.
8. **`await res.json().catch(() => null)`**: If the body isn't valid JSON, `json()` fails. `.catch(() => null)` turns that failure into `null`, which then fails our schema with a clear error.
9. **`AbortSignal.timeout(10_000)`**: Makes a signal that cancels the `fetch` after 10,000 milliseconds. The `_` in `10_000` is just for reading; it's the number 10000.
10. **`"unknown" as const`**: Makes the returned value the exact word `"unknown"`, not just `string`. So `settle` returns `"unknown" | "failed" | "mismatch" | "paid" | ...`, and code that checks the result gets help from the editor.

## Your project so far
<!-- bite: 1cccf47b-bf3f-48f9-8945-a5b9551aeabc -->

```text
mama-put-api/
├── .env · .env.example           ← NEW settings: PAYSTACK_SECRET_KEY, PUBLIC_URL
├── migrations/
│   └── 013_payments.sql          ← NEW: payments (one row per attempt), orders.paid_at
└── src/
    ├── api.ts                    ← mounts the payments routes in each version
    ├── payments/
    │   ├── payments.types.ts     ← NEW: PaymentProvider, Payment, PaymentStatus
    │   ├── paystack.ts           ← NEW: the only file that knows Paystack's URLs; timeouts, checked responses
    │   ├── payments.service.ts   ← NEW: startCheckout
    │   ├── payments.pg-repository.ts ← NEW: create, findByReference
    │   └── payments.routes.ts    ← NEW: POST /orders/:id/payments, GET /payments/:reference
    └── shared/
        └── errors.ts             ← NEW kind: upstream (502)
```

Only the new and changed files are shown. Nothing marks a payment paid yet; part 2 does.

## Common mistakes
<!-- bite: 0caee482-2a07-4a7f-b835-0896819c43b0 -->

1. **Marking the order paid on the redirect.** Anyone can visit `/payment-done?reference=...`. Only a signed webhook or your own verify call counts.
2. **Trusting the amount without checking it.** Compare the amount and the currency with what *you* asked for.
3. **Amounts in naira.** Paystack counts kobo. `3000` is ₦30.
4. **The live secret key in `.env.example`, a test, or a commit.** It can move money. Test keys while building, the live key only in production config, never in git. (Production Config and Docker 1 covers where secrets live.)

## Check your understanding
<!-- bite: 3b116494-1253-4f64-a0d4-a8ba246a1d69 -->

Try each one before you open the answer.

1. <!-- q: open id="f6f8d4c3" -->
   Ada pays, then closes the tab before Paystack redirects her back. Is her order marked paid? How?

   <details><summary>Answer</summary>

   Yes. The redirect never happens, but Paystack still sends the `charge.success` webhook to our server, and that's what marks it paid. The redirect was never part of the truth.

   </details>

2. <!-- q: exact id="3d5fbd8e" answer="300000" accept="300,000" -->
   Ada's order is 2 plates at ₦1,500. Paystack counts in kobo (₦1 = 100 kobo). What `amount` do we send when starting the checkout?

   <details><summary>Answer</summary>

   2 × 1,500 = ₦3,000 = 300,000 kobo.

   </details>

3. <!-- q: mcq id="1743fc52" -->
   Why does each payment attempt get a reference *we* make, like `mp-42-0c9e…`, instead of using the order id?

   - [x] One order can have several payment attempts, and each needs its own name
   - [ ] Paystack refuses numbers
   - [ ] It hides the order id from Ada
   - [ ] It makes the amount harder to change

   <details><summary>Answer</summary>

   One order can have several attempts (a card declined, then a transfer). Our own unique reference names each attempt, and it's how we and Paystack talk about the same one.

   </details>

4. <!-- q: mcq id="5836d9b3" -->
   Paystack takes 30 seconds to answer `initialize`. What should our Paystack client do?

   - [x] Give up at its timeout and throw an upstream error, answered 502
   - [ ] Wait as long as it takes
   - [ ] Answer 201 and hope
   - [ ] Retry in a loop until it answers

   <details><summary>Answer</summary>

   A call to an outside service gets a timeout (`AbortSignal.timeout`) and a clear error, here our `upstream` kind, answered 502.

   </details>

5. <!-- q: open id="8fbeac43" -->
   Why does only `paystack.ts` know Paystack's URLs, with the rest of the app talking to a `PaymentProvider` type?

   <details><summary>Answer</summary>

   So switching or faking the provider touches one file. Tests hand the service a fake provider, and the rest of the app never learns Paystack's details. It's the repository idea again, for an outside service.

   </details>

## Practice
<!-- bite: d063e24c-e554-4a96-bd07-a93970dcc56f -->

1. Write the rest of `payments.pg-repository.ts` for this part: `create` and `findByReference`, with a `toPayment` that turns a row into a `Payment`.
2. With a Paystack **test** secret key in `.env`, start a checkout for one of your orders and open the link.

**Done when** `POST /v2/orders/:id/payments` returns a Paystack checkout link, the `payments` table has one `started` row with the amount in kobo, and a second attempt for the same order makes a second row with a new reference.

## Before moving on
<!-- bite: 1d924da7-cd2e-4fea-b152-9f7b0ff20ee7 -->

A customer can now start paying: a payment row with our own reference, a checkout link from Paystack, and an amount in kobo.

But when Ada finishes paying, nothing on our side changes. The order stays unpaid.

**Next:** [[backend/frameworks/express/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2: Receiving Paystack's Webhook]]. Reading the raw body, checking the signature, and marking the order paid exactly once, however many times the webhook arrives.

## Related
<!-- bite: 8b254428-1538-4f5a-9231-76d987421094 -->

- [[backend/frameworks/express/04-who-can-do-what/031-security-2|Security]]: why the secret key must never reach the browser
- [[backend/frameworks/express/04-who-can-do-what/035-testing-2|Previous: Testing 2]]

## About this lesson
<!-- bite: c345a552-633b-4819-9e50-16329121149c -->

**Level:** Intermediate → Advanced. Lesson 36, part 1 of 3 on payments and webhooks, in [[backend/frameworks/express/index|Express]]. Covers why a payment spans several requests and why the redirect can't be trusted, payment attempts with our own references, a Paystack client with timeouts and checked responses, and starting a checkout. Split from the single "Payments and Webhooks" lesson on 2026-12-09.

