---
id: 383fe95e-d1b7-424e-b8ac-ced991608209
---

# Error Handling: One Way Out for Every Failure

**Error handling is how a backend deals with things going wrong while it runs and what it tells the client when they do; done well, every failure leaves through one handler, the client gets a stable code, a safe message and a trace id, and the log gets everything else under that same id.**

## What error handling is
<!-- bite: bca13612-55f0-4363-9334-f73c03d19f21 -->

[[backend/03-api-engineering/02-rest-resources-2/index|REST Resources 2]] chose the *shape* of an error, `application/problem+json`, and the right status for each kind. This lesson is about the *path*: how an error gets from wherever it happened, deep in a service or a database call, to that response, without every route doing it differently.

Three kinds of thing go wrong. **Expected failures**: the order doesn't exist, the wallet is short. **Failing dependencies**: the database doesn't answer, the SMS provider is down. **Bugs**: code you didn't think through. Each needs a different answer, and all of them should go out through one place.

## Before you start
<!-- bite: bfd9344f-2dde-44f8-96ef-cd0e8fcd9a9e -->

You should have finished [[backend/08-cross-cutting/03-configuration-and-secrets/index|Configuration and Secrets]], and [[backend/03-api-engineering/02-rest-resources-2/index|REST Resources 2]] for the problem shape and status codes.

After this lesson you will be able to:

1. Send every error through one central handler instead of a `try/catch` per route.
2. Give errors stable codes that clients can rely on.
3. Turn a slow or failed dependency into a 503 with `Retry-After`.
4. Keep the details of a bug out of the response and in the log, joined by a trace id.

## Where we stopped
<!-- bite: b57a8a45-834e-459e-a4a1-2c052c0cb156 -->

`api/` has REST Resources 2's `safe` wrapper, which turns a crash into a plain 500. Today `api/errors.ts` replaces it with a handler that knows the app's own errors, puts deadlines on dependencies, and connects each response to its log line.

## Think of it like this
<!-- bite: 76c2b12c-f6ff-473a-bf4d-1f9e3ab2a388 -->

When something goes wrong at Mama Put, every waiter used to explain it their own way. One said "no", one shouted the chef's exact words, and one showed the customer the broken gas pipe.

Now every problem goes to the front desk. The desk tells the customer one clear thing ("we're out of egusi", or "the kitchen is slow, try again in five minutes"), and hands them a ticket number. The full story, with the gas pipe and the chef's words, goes in the manager's book under the same number. If the customer comes back angry, the number finds the story.

**Where the picture stops working.** The front desk knows which problems are normal. Code has to be told: an error the app didn't create on purpose is treated as a bug, and the customer only hears "something went wrong on our side".

## Terms used in this lesson
<!-- bite: 3bce5c45-fd71-4ebf-a796-df97dad0ce49 -->

1. **Central error handler**: This is the one function every route runs inside, which turns any error into a response.
2. **Error code**: This is a short name for an error, such as `INSUFFICIENT_FUNDS`, that never changes, so clients can check for it.
3. **Trace id**: This is a random id given to each request, sent to the client and written in every log line about that request.
4. **Dependency**: This is something the API calls to do its work: the database, a payment provider, another service.
5. **Timeout, or deadline**: This is the longest you'll wait for a dependency before treating it as failed.

## One way out
<!-- bite: d8fb5a0c-6b61-4c50-b6fe-67526c201c1c -->

The alternative is a `try/catch` in every route. With twenty routes written by different people on different days, you get twenty error shapes, and one of them sends the stack trace.

```text
route throws  →  handle()  →  pick status and body  →  log with the trace id
```

Routes just throw. Only `handle` decides what the client sees, so there's one place to get it right.

![Three routes each with their own try/catch give three error shapes, one of them a raw stack trace; the same routes inside handle() give one shape with code, title and traceId](../../images/bx-one-way-out.svg)

## Step 1: errors.ts
<!-- bite: b9f148a8-00b8-4528-bed7-9522da493e00 -->

Create `api/errors.ts`:

```ts
import type http from "node:http";
import { randomUUID } from "node:crypto";

// An error the app expects: a stable code clients can branch on, a status, and a message safe to show anyone.
export class AppError extends Error {
  code: string;
  status: number;
  headers: Record<string, string>;
  constructor(code: string, status: number, message: string, headers: Record<string, string> = {}, cause?: unknown) {
    super(message, { cause });
    this.code = code;
    this.status = status;
    this.headers = headers;
  }
}
export const notFound = (what: string) => new AppError("NOT_FOUND", 404, `No such ${what}`);
export const conflict = (code: string, message: string) => new AppError(code, 409, message);
export const unavailable = (dependency: string, cause?: unknown) =>
  new AppError("TEMPORARILY_UNAVAILABLE", 503, `We can't reach ${dependency} right now; please try again shortly`, { "Retry-After": "5" }, cause);

// Call something the API depends on with a deadline. Slow or failed, the caller gets a 503 with Retry-After,
// not a request that hangs until the client gives up, and the original error is kept as the cause for the log.
export async function call<T>(dependency: string, ms: number, work: () => Promise<T>): Promise<T> {
  let timer: ReturnType<typeof setTimeout> | undefined;
  const deadline = new Promise<never>((_, reject) => {
    timer = setTimeout(() => reject(new Error(`${dependency} took longer than ${ms} ms`)), ms);
  });
  try {
    return await Promise.race([work(), deadline]);
  } catch (e) {
    throw unavailable(dependency, e);
  } finally {
    clearTimeout(timer);
  }
}

export type Route = (req: http.IncomingMessage) => Promise<{ status: number; body: unknown }>;
export type Log = (entry: Record<string, unknown>) => void;

// Every route runs inside this, and it's the only place an error becomes a response. The client gets a code,
// a safe message and a trace id; the log gets the same trace id with everything else.
export function handle(route: Route, log: Log): http.RequestListener {
  return async (req, res) => {
    const traceId = randomUUID().replaceAll("-", "");
    try {
      const { status, body } = await route(req);
      res.writeHead(status, { "Content-Type": "application/json", "X-Trace-Id": traceId }).end(JSON.stringify(body));
    } catch (e) {
      const err = e instanceof AppError ? e : new AppError("INTERNAL", 500, "Something went wrong on our side", {}, e);
      log({
        level: err.status >= 500 ? "error" : "info", traceId, method: req.method, url: req.url, status: err.status, code: err.code,
        error: err.cause instanceof Error ? err.cause.stack : err.stack,
      });
      if (res.headersSent) return void res.destroy();
      res.writeHead(err.status, { "Content-Type": "application/problem+json", "X-Trace-Id": traceId, ...err.headers }).end(JSON.stringify({
        type: `https://mamaput.example/problems/${err.code.toLowerCase().replaceAll("_", "-")}`,
        title: err.message, status: err.status, code: err.code, traceId,
      }));
    }
  };
}
```

1. **`AppError`** is an error the app throws on purpose: a code, a status, a message safe for anyone to read, and any headers.
2. **`call`** wraps every dependency: a deadline, and any failure becomes a 503, keeping the original error as its `cause`.
3. **`handle`** gives each request a trace id, runs the route, and on any error logs everything and sends only the safe parts.
4. **Anything that isn't an `AppError`** is a bug, so the client gets a 500 with a generic message.

**Done when** `api/errors.ts` exists.

## Step 2: expected failures
<!-- bite: 01a2bcb7-9a20-4866-acdc-14e3a60749d6 -->

Run a server whose routes throw `notFound("order")` for `/orders/99` and `conflict("INSUFFICIENT_FUNDS", …)` for `/orders/1/pay`, and whose `/boom` route has a bug. Request all three.

<details><summary>What you should see</summary>

404 `NOT_FOUND` "No such order"; 409 `INSUFFICIENT_FUNDS` "Your wallet has ₦500 and this order is ₦3,000"; 500 `INTERNAL` "Something went wrong on our side". All three have the same fields, `type`, `title`, `status`, `code`, `traceId`, and the trace id in the body matches the `X-Trace-Id` header. The three hand-written handlers from before gave three different shapes, one of them plain text.

</details>

**Done when** all three errors had the same shape.

## Stable error codes
<!-- bite: b3bc53c5-26d8-40bb-87bc-c874ecb4a668 -->

The phone app branches on `code`: on `INSUFFICIENT_FUNDS` it opens the "top up your wallet" screen. **The code never changes.** The `title` is for people, so you may reword it or translate it to Yoruba whenever you like. A client that checks your wording breaks when you fix a typo, and some client always does.

## Expected failures aren't exceptions
<!-- bite: 7a83155c-fc7d-4021-ba7f-0245b9693225 -->

"Not found" and "not enough money" are normal. Inside the service, return them as values (`Order | undefined`, a `Result`), the way the parser returned errors, so the code that calls it has to deal with them. Throw an `AppError` only at the edge of the route, to turn the value into a response. Throwing for ordinary outcomes is slow, fills the log with noise, and invites a `catch` that swallows real bugs too.

Go and Rust build this into the language with errors as values: [[languages/02-go/05-errors|Go's errors]], Rust's `Result`.

## Errors from dependencies
<!-- bite: 6e33e0a0-0bb1-4b0f-acd0-8d90d1a4fb2d -->

When the database is down, what does the client get? Not a 500 by default. Tell them apart:

1. **The dependency is slow or unreachable**: 503 Service Unavailable, with `Retry-After`, so the client waits and tries again.
2. **It refused because you called it wrongly**: 500, because that's your bug.
3. **You can answer from slightly old data**: 200 with the cached answer, which is often the best of all.

Never pass a dependency's own error through. A client should never see the payment provider's error object from your API.

## Step 3: a database that doesn't answer
<!-- bite: b27154e9-b2e1-4119-831e-7fb6830000e5 -->

`/menu` calls a database that never replies, with a 300 ms deadline.

<details><summary>What you should see</summary>

503 `TEMPORARILY_UNAVAILABLE` with `Retry-After: 5`, after about 300 ms. Without the deadline, the request waits until the client gives up, and meanwhile it holds a connection; a few hundred of those and the API can't serve anything, even routes that don't need the database. Deadlines and the circuit breaker in [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries 1]] keep one slow dependency from taking down everything.

</details>

**Done when** `/menu` answered 503 in under a second.

## What the client sees and what you log
<!-- bite: 803da457-9e46-4345-8fdd-baea6226d1a6 -->

The most important rule in this lesson:

```text
client:  a stable code, a safe message, a trace id
log:     the error, its stack trace, the request, the trace id
```

Never send a stack trace, a database error or a file path to a client: each tells an attacker what you run and where. Never let a framework's debug error page reach production. And **log the error object, not just its message**: a message without the stack says what went wrong but not where.

## Step 4: a bug
<!-- bite: 56e6ceb9-f947-4dd2-87ac-31d271452123 -->

Request `/boom`, whose route fails with "connect ECONNREFUSED 10.0.0.5:5432 (pool mamaput_rw)". Compare the response with the log line that has the same trace id.

<details><summary>What you should see</summary>

The response is the generic 500 with a trace id, and contains neither `ECONNREFUSED` nor the address `10.0.0.5`. The log line has level `error`, the same trace id, the method and path, and the full error with its stack trace. When a customer reports "it said something went wrong, reference 3f9c…", that id leads straight to this line.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py error-handling/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** the response had no address in it and the log had the stack.

## Which status, and the two that leak
<!-- bite: b29a0c25-82e7-49eb-9353-62f5657d106f -->

REST Resources 2 has the full list. Two choices are about security, not just accuracy:

1. **401 or 403.** 401 means "I don't know who you are", so the client signs in. 403 means "I know who you are, and no". Send 401 for a permission problem and the app loops back to the sign-in screen forever.
2. **403 or 404.** Answering 403 for someone else's order confirms that order exists, which lets anyone count your orders by trying ids. For things that are private, answer 404 for "doesn't exist" and "isn't yours" alike.

## Your turn
<!-- bite: e43da819-4c48-4222-b2f1-44a50253ea46 -->

On your own, without the lab: Mama Put's `POST /orders/:id/pay` calls the payment provider. Its answer can be: paid; card declined; the provider says your API key is wrong; or no answer in 10 seconds. Decide the status, code and message for each, and what goes in the log.

<details><summary>What you should see</summary>

Paid: 200 with the order. Card declined: 402 Payment Required (or 409), code `CARD_DECLINED`, "Your card was declined; try another card", logged at `info`, since it's normal. Wrong API key: 500 `INTERNAL`, because it's your configuration, not the customer's fault; log the provider's error at `error` and alert, as every payment will fail. No answer in 10 seconds: 503 `TEMPORARILY_UNAVAILABLE` with `Retry-After`, but careful: the charge may have happened, so the retry must use the same idempotency key ([[backend/03-api-engineering/09-idempotency-and-retries-2/index|Idempotency and Retries 2]]), and a job should ask the provider for the payment's state later. None of the responses include the provider's own error object.

</details>

**Done when** your timeout case says how to avoid charging twice.

## Check your understanding
<!-- bite: f3fb1af8-cb21-469d-9224-5138d20cc0a2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="299bcacb" -->
   Why send every error through one central handler?

   - [ ] it's faster than try/catch
   - [x] every response has the same shape, and only one place decides what details a client may see
   - [ ] frameworks require it
   - [ ] so routes never throw

   <details><summary>Answer</summary>

   Routes still throw. They just never decide what the client sees, so they can't each get it wrong in their own way.

   </details>

2. <!-- q: mcq id="fa84bab1" -->
   The database doesn't answer within its deadline. Which response fits?

   - [ ] 500 with the database's error
   - [ ] 404
   - [x] 503 with `Retry-After`
   - [ ] 200 with an empty list

   <details><summary>Answer</summary>

   It's temporary and not the client's fault, so tell them when to try again. An empty list would be a lie: the menu isn't empty.

   </details>

3. <!-- q: mcq id="fb5bbe55" -->
   The phone app shows a "top up" screen when payment fails for lack of money. What should it check?

   - [ ] that the title contains "Insufficient"
   - [ ] that the status is 409
   - [x] that `code` is `INSUFFICIENT_FUNDS`
   - [ ] the length of the message

   <details><summary>Answer</summary>

   409 is used for several conflicts, and the title may be reworded or translated. The code is the promise.

   </details>

4. <!-- q: exact id="ba393803" answer="404" -->
   Ada asks for `/orders/512`, which exists but belongs to Bola. What status should a careful API answer?

   <details><summary>Answer</summary>

   404, the same as for an order that doesn't exist, so nobody can tell which order ids are real.

   </details>

5. <!-- q: open id="25bd4495" -->
   A customer emails: "the app said something went wrong at about 2 p.m." Explain how the trace id would have helped, and what you'd need in place for it to work.

   <details><summary>Answer</summary>

   With a trace id shown in the app ("reference 3f9c…"), support could search the logs for that one id and find the exact request: the route, the time, the error and its stack. Without it, you're searching every error around 2 p.m. and guessing which was theirs. It needs: an id made for every request, sent in the response body and the `X-Trace-Id` header, written in every log line for that request, shown by the app on its error screen, and logs kept somewhere searchable for long enough.

   </details>

## Before moving on
<!-- bite: 81e8d685-dd19-440a-8b47-4b413f37627b -->

Errors now leave cleanly, without leaking. The next lessons protect the customers' browsers: [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS 1]] adds the response headers that switch off whole kinds of attack.

## Related
<!-- bite: f85c7882-033a-42b5-b00a-3bd227eef1b0 -->

- [[backend/03-api-engineering/02-rest-resources-2/index|REST Resources 2]]: the problem shape and the status codes.
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries 1]]: timeouts, retries and circuit breakers.
- [[backend/14-production-engineering/01-observability-1/index|Observability 1]]: structured logs and finding a request by its id.
- [[backend/15-testing-and-hardening/11-breaking-it-operations/index|Breaking It: Operations]]: testing that error pages show only an id.

## About this lesson
<!-- bite: 9af2983b-6e05-4dec-a0cd-cf11c3a3a141 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 08.
- **Checked (once run):** the lab starts a server inside `handle` and asserts: `/orders/99`, `/orders/1/pay` and `/boom` answer 404, 409 and 500 with one set of fields and a trace id matching the header, where the three hand-written handlers give three shapes; `/menu`, calling a database that never answers with a 300 ms deadline, answers 503 with `Retry-After: 5` in under 1.5 seconds; `/boom`'s response has no `ECONNREFUSED` or `10.0.0.5`, and its log line, found by trace id, is level `error` with the message and stack.
- **History:** rewritten to the course standard on 2026-12-01 from the August 2026 note "Error Handling"; the status-code table now lives in REST Resources 2.
