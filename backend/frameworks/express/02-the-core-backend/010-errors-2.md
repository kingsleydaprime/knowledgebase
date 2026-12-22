---
id: 1d9b00c8-805f-48c6-84ac-fb65d62a8a44
---

# Errors and Structured Responses 2: One Error Handler

**An error handler is the one middleware at the very end of the chain, with four arguments `(err, req, res, next)`, that every thrown error reaches.**

## Before you start
<!-- bite: 1a9bd9b7-ad89-41c3-affd-61cd2bbc03ee -->

You should have `src/shared/errors.ts` from [[backend/frameworks/express/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]: `AppError` with its kinds, and services that throw it.

After this lesson you will be able to:

1. Give every request an ID that appears in its response and in your logs.
2. Write one error handler that turns every kind of failure into the right status and shape.
3. Make sure an unexpected crash never shows a stack trace to the client, while you can still find it in your logs.
4. Wrap every success in the `{ data }` envelope.

## What an error handler is
<!-- bite: 0e20bf72-a8cc-4a3a-a0d0-b94e69170a34 -->

In part 1 the services learnt to throw errors in business words. So who turns a thrown `dish-unavailable` into a 422 with the right shape, and what happens to the errors we never expected? An error handler decides the status and shape of every failure, so no route has to.

This is part 2 of 2 on errors. We add a request ID, write the handler as three doors, put every success in its envelope, and then try every door with `curl`.

## Where we stopped
<!-- bite: 5bb647a3-a778-424e-8a04-0f00a0fb72e4 -->

The services throw `AppError`s, but the error handler is still the small one from Input Validation 2. It knows `ValidationError` and nothing else, so right now:

1. A finished dish (`rule_broken`) comes out as a 500, as if it were our bug.
2. Broken JSON gets Express's own HTML error page.
3. No answer carries a request ID, so a customer's "it failed" can't be matched to a log line.

## Step 1: a request ID for every request
<!-- bite: 04765b5a-e4ce-4be9-a974-a7b18db978e6 -->

Before the error handler, one small middleware. `src/shared/request-id.ts`:

```ts
import { randomUUID } from "node:crypto";
import type { Request, Response, NextFunction } from "express";

export function requestId(req: Request, res: Response, next: NextFunction) {
  const id = randomUUID();
  res.locals.requestId = id;
  res.setHeader("X-Request-Id", id);
  next();
}
```

Every response now carries an `X-Request-Id` header. Put it first in `createApp`, before the logger, and make the logger print it too. [[backend/frameworks/express/08-production/075-observability-1|Observability 1]] takes this further, passing the same ID from service to service.

## Step 2: one error handler for everything
<!-- bite: ecbad8b6-0eec-4b2a-8038-fc0bd587bff8 -->

`src/shared/error-handler.ts`:

```ts
import type { Request, Response, NextFunction } from "express";
import { AppError } from "./errors.ts";
import type { ErrorKind } from "./errors.ts";

const STATUS: Record<ErrorKind, number> = {
  invalid: 400,
  unauthenticated: 401,
  forbidden: 403,
  not_found: 404,
  conflict: 409,
  rule_broken: 422,
};

const PROBLEMS = "https://mamaput.example/problems/";

function sendProblem(
  res: Response,
  status: number,
  code: string,
  title: string,
  detail: string,
  extra: Record<string, unknown> = {},
) {
  res
    .status(status)
    .type("application/problem+json")
    .json({ type: PROBLEMS + code, title, status, detail, code, requestId: res.locals.requestId, ...extra });
}

export function errorHandler(err: unknown, req: Request, res: Response, next: NextFunction) {
  if (res.headersSent) {
    next(err);
    return;
  }

  // 1. Our own errors: we know exactly what they mean.
  if (err instanceof AppError) {
    const extra = err.details === undefined ? {} : { errors: err.details };
    sendProblem(res, STATUS[err.kind], err.code, titleFor(err.code), err.message, extra);
    return;
  }

  // 2. Errors Express's body parser raises for bad JSON or a body that's too big.
  if (isBodyParserError(err)) {
    const tooBig = err.type === "entity.too.large";
    sendProblem(
      res,
      tooBig ? 413 : 400,
      tooBig ? "body-too-large" : "malformed-json",
      tooBig ? "Body too large" : "Malformed JSON",
      tooBig ? "The request body is larger than this API accepts." : "The request body is not valid JSON.",
    );
    return;
  }

  // 3. Anything else is a bug. Log everything; tell the client nothing.
  console.error({ requestId: res.locals.requestId, method: req.method, url: req.originalUrl, err });
  sendProblem(res, 500, "internal-error", "Internal error", "Something went wrong on our side. Quote the request ID if you contact us.");
}

function titleFor(code: string) {
  const words = code.replace(/-/g, " ");
  return words.charAt(0).toUpperCase() + words.slice(1);
}

function isBodyParserError(err: unknown): err is { type: string } {
  return typeof err === "object" && err !== null && "type" in err &&
    (err.type === "entity.parse.failed" || err.type === "entity.too.large");
}
```

## Step 2: reading the three doors
<!-- bite: 25f166ed-6393-4d2b-b715-68d4419c3abb -->

The handler is long, so here it is as a picture first. Every error enters at the top and leaves through exactly one door.

![The error handler's doors in order: if headers were already sent, next(err) lets Express close the connection; an AppError becomes a problem with STATUS for its kind, its code and detail; a body parser error becomes 400 malformed-json or 413 body-too-large; anything else is logged in full and answered 500 with only the request ID](../../../images/ex-error-doors.svg)

Read it as three doors, in order:

1. **Our own `AppError`s.** We look up the status from the kind, and send the code, message and any details (like validation issues) in the problem shape.
2. **Body parser errors.** If a client sends `{"name": "Jollof"` (missing `}`), `express.json()` fails before any route runs. Until now Express answered that with an HTML page. Now it's a proper 400 problem. A body over the size limit is 413, which matters in [[backend/frameworks/express/04-who-can-do-what/031-security-2|Security 2]].
3. **Everything else is a bug.** We log the whole thing (the error with its stack trace, the request ID, the method and URL) and the client gets a polite 500 with only the request ID. They can't see your code; you can find the exact log line.

And the `res.headersSent` check at the top? If a response had already started going out when the error happened, we can't change its status any more. Handing the error to Express's own handler with `next(err)` closes the connection properly.

The catch-all 404 joins in, using the same shape:

```ts
// src/shared/not-found.ts
import type { Request, Response, NextFunction } from "express";
import { AppError } from "./errors.ts";

export function notFoundRoute(req: Request, res: Response, next: NextFunction) {
  next(new AppError("not_found", "route-not-found", `There is no ${req.method} ${req.path} here.`));
}
```

It doesn't answer by itself; it creates an `AppError` and passes it on with `next(err)`. Everything goes through one door.

## Step 3: success in the envelope
<!-- bite: c269be1a-e0e9-4b53-b740-c7feacc28aa0 -->

Go through the routes and wrap every success in `{ data }`:

```ts
router.get("/", async (req, res) => {
  const query = validate(ListMenuQuerySchema, req.query, "query");
  const dishes = await menuService.list(query.available === true);
  res.json({ data: dishes, meta: { count: dishes.length } });
});
```

`204 No Content` answers stay empty, because "no content" means exactly that.

## Trying every door
<!-- bite: 67f7dabd-5fe2-4a15-a0e4-bb6a1f40d2f3 -->

```bash
curl -s http://localhost:3000/menu/2
# {"data":{"id":"2","name":"Beans and plantain","priceNaira":1200,"available":true}}

curl -s http://localhost:3000/menu/999
# {"type":".../problems/dish-not-found","title":"Dish not found","status":404,
#  "detail":"Dish 999 was not found.","code":"dish-not-found","requestId":"..."}

curl -s -X POST http://localhost:3000/orders -H "Content-Type: application/json" \
  -d '{"dishId":"3","quantity":1}'
# 422 dish-unavailable: "Pounded yam and egusi is finished for today."

curl -s -X POST http://localhost:3000/orders -H "Content-Type: application/json" \
  -d '{"dishId":"1","quantity":1'
# 400 malformed-json

curl -s http://localhost:3000/suya
# 404 route-not-found: "There is no GET /suya here."
```

Now break something on purpose: in `menu.service.ts`, make `list` do `throw new Error("oops")`. Predict what the client sees and what your terminal shows. Then check: the client gets a 500 problem with a request ID, and your terminal shows the full error with its stack, under the same ID. Put the code back afterwards.

## The TypeScript in this lesson
<!-- bite: ea05ac09-ab04-4d36-af43-265d58e24ff1 -->

1. **`Record<ErrorKind, number>`**: A `Record<K, V>` is an object whose keys are `K` and whose values are `V`. Because the keys are exactly the `ErrorKind` words, TypeScript makes us give a status for **every** kind. Add a new kind later and forget its status, and the code won't type-check. That's a mistake caught before it ships.
2. **`err: unknown` in the error handler**: Anything can be thrown in JavaScript, even a string or a number, so we don't pretend it's an `Error`. We check what it is before using it.
3. **`function isBodyParserError(err: unknown): err is { type: string }`**: The return type `err is { type: string }` makes this a **type guard**. When it returns true, TypeScript knows that inside the `if`, `err` has a `type` field. That's how `err.type` is allowed in door 2.
4. **`"type" in err`**: `in` checks whether an object has a field with that name.

## The TypeScript in this lesson, continued
<!-- bite: ebc597c2-5062-45c8-9283-e4a22f0f4855 -->

The rest of the TypeScript this lesson used.

5. **`...extra`**: Spread again: copy any extra fields (like `errors`) into the problem object.
6. **`code.replace(/-/g, " ")`**: Replace every `-` with a space. The `g` after the pattern means "every one, not just the first".
7. **`import { randomUUID } from "node:crypto"`**: Node's built-in way to make a random, practically unique ID.

## Your project so far
<!-- bite: 7b9b1c04-cb75-4594-8858-ee7c63b94759 -->

```text
mama-put-api/
├── package.json
├── package-lock.json
├── tsconfig.json
└── src/
    ├── server.ts
    ├── app.ts                    ← requestId first; notFoundRoute and errorHandler last
    ├── menu/
    │   ├── menu.schemas.ts
    │   ├── menu.types.ts
    │   ├── menu.repository.ts
    │   ├── menu.service.ts       ← get() throws notFound instead of returning null
    │   └── menu.routes.ts        ← every success is { data }
    ├── orders/
    │   ├── orders.schemas.ts
    │   ├── orders.types.ts
    │   ├── orders.repository.ts
    │   ├── orders.service.ts     ← place() returns an Order or throws; no result objects
    │   ├── orders.service.test.ts ← expects a thrown AppError (part 1)
    │   └── orders.routes.ts      ← no status picking; every success is { data }
    └── shared/
        ├── errors.ts             ← NEW: ErrorKind, AppError, notFound, ruleBroken, conflict
        ├── request-id.ts         ← NEW: an ID on every request and response
        ├── validate.ts           ← ValidationError is now an AppError
        ├── log-requests.ts       ← now prints the request ID
        ├── kitchen-only.ts       ← should throw AppError("unauthenticated", ...) (see practice)
        ├── not-found.ts          ← notFoundRoute: passes an AppError on
        └── error-handler.ts      ← three doors: AppError, body parser, bugs
```

## Common mistakes
<!-- bite: d950309b-b11f-4fe6-a8bf-673739d46b43 -->

1. **Sending `err.message` for unknown errors.** A database error message can contain table names or even data. Unknown errors get a generic message; the real one goes to the log.
2. **Sending the stack trace "just in development".** It always leaks to production one day. Keep it in the log.
3. **Using 500 for the client's mistakes.** 500 means "our fault". Bad input is 400, a missing thing is 404.
4. **Returning 200 with `{ "error": ... }` in the body.** Clients, proxies and monitoring all read the status. An error must have an error status.

## Check your understanding
<!-- bite: 5b724471-fb92-4461-8783-ecac55f686a7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="02fdf02d" -->
   A service throws `ruleBroken("shop-closed", "Mama Put is closed. We open at 7am.")`. The error handler maps `rule_broken` to 422 and sends problem details. What does the client get?

   - [x] 422, `application/problem+json`, with `code: "shop-closed"` and that sentence as `detail`
   - [ ] 500 with "Something went wrong on our side"
   - [ ] 400 with the issues list
   - [ ] 200 with `{ "error": "shop-closed" }`

   <details><summary>Answer</summary>

   Door 1: it's an `AppError`, so the status comes from its kind and the body carries its code and message.

   </details>

2. <!-- q: open id="3a06a66e" -->
   The database is down, and `menuRepository.list()` throws a connection error. What does the client see, and what do you see?

   <details><summary>Answer</summary>

   It isn't an `AppError` or a body parser error, so it goes through door 3. The client sees a 500 problem, "Something went wrong on our side", and a request ID. You see the full connection error, its stack trace, the method and URL in your log, under that same ID.

   </details>

3. <!-- q: exact id="787c0659" answer="413" -->
   A client sends a JSON body bigger than `express.json()` allows. What status does Mama Put's error handler answer with?

   <details><summary>Answer</summary>

   413, with code `body-too-large`: door 2 handles body parser errors, and `entity.too.large` means the body was over the limit.

   </details>

4. <!-- q: mcq id="ca679b58" -->
   Why does `notFoundRoute` call `next(new AppError(...))` instead of answering 404 itself?

   - [x] So "no such route" goes through the same error handler and gets the same shape as every other error
   - [ ] Because middleware can't answer with 404
   - [ ] So Express can try the routes again
   - [ ] Because it has only three parameters

   <details><summary>Answer</summary>

   One door, one shape. Every failure, including an unknown route, is answered by the error handler.

   </details>

5. <!-- q: open id="99c5fe08" -->
   Why must the handler never send `err.message` to the client for an error it doesn't recognise?

   <details><summary>Answer</summary>

   An unknown error's message can hold table names, file paths or even data, which shows the inside of your system to anyone who asks. Unknown errors get a generic message; the real one goes to the log.

   </details>

## Practice
<!-- bite: a20aeb87-818d-479b-90cb-2dd09951b8d3 -->

1. Make `kitchenOnly` throw `new AppError("unauthenticated", "staff-key-required", "Kitchen staff only.")` instead of answering 401 itself.
2. Make `PATCH /orders/:id/status` throw `conflict("bad-status-change", ...)` when the order would go backwards (collected → pending).

**Done when** every error you can trigger with `curl` (bad input, missing dish, missing order, finished dish, too many plates, bad status change, no staff key, broken JSON, unknown route) answers with the problem shape and the right status, every success has `data`, and `node --test` passes.

## Before moving on
<!-- bite: 0f8e37ef-52d3-4396-abe9-43e37e4787d2 -->

Mama Put API now speaks one language. Every success is `{ data }`, every failure is a problem with a status, a code and a request ID, and bugs stay in your logs.

But all our data still lives in arrays that vanish on every restart. Mama added ofada rice yesterday, the app restarted, and it's gone. Customers' orders, gone. And two customers can both "buy" the last plate of jollof at the same time, because nothing stops them. A real backend needs a real database.

**Next:** [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL]]. The menu and orders move into Postgres, and a transaction makes sure the last plate goes to one customer.

## Related
<!-- bite: c678341d-96e4-458d-8075-2361866070e8 -->

- [[backend/frameworks/express/02-the-core-backend/009-errors-1|Previous: Errors and Structured Responses 1]]
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] — the idea in any framework
- [[backend/frameworks/node/02-the-core-backend/011-error-handling|Error Handling in Node.js]] — the errors Express never sees (process-level)

## About this lesson
<!-- bite: b597f451-f806-4fac-b062-b2a7bdda8ab5 -->

**Level:** Intermediate. Lesson 10, part 2 of 2 on errors, in [[backend/frameworks/express/index|Express]]. Covers request IDs, one error handler with three doors (our errors, body parser errors, bugs), a catch-all 404 that goes through the same door, and the `{ data }` envelope on every success. Split from the single "Errors and Structured Responses" lesson on 2026-12-09.
