---
id: dca2774a-0026-4255-ba21-e60e75e1360b
---

# Errors and Structured Responses 1: One Shape, in Business Words

Every route now checks its input, but our app says "something went wrong" in five different ways. So how should every answer look, good or bad, and how does a service say what went wrong without knowing about HTTP?

## Before you start
<!-- bite: 03f4758a-ab9c-4e11-b748-eea2f0098e29 -->

You should have validation from [[backend/frameworks/express/02-the-core-backend/008-validation-2|Input Validation 2]]: zod schemas, the `validate` helper, and `ValidationError` answered as 400 in the error handler.

After this lesson you will be able to:

1. Design one response shape for success and one for errors, and say why you'd choose each field.
2. Replace "result objects" in services with error classes that say what went wrong in business words.
3. Keep HTTP status codes out of services entirely.

## What structured responses are
<!-- bite: 4ce4095d-f412-4294-8db6-1774f68786d5 -->

**A structured response means every answer your API gives, good or bad, has the same predictable shape, so a client can handle all of them with one piece of code.** Error handling is the part of that for bad answers: deciding what each problem is called, which status it gets, what the client is told, and what *only you* get to see in the logs.

This is part 1 of 2. Here we choose the two shapes and teach the services to throw errors in business words. In part 2 one error handler turns those errors into the shapes.

## Where we stopped
<!-- bite: 4251fac8-78bc-4c87-8211-93002dbe64c1 -->

Input Validation 2 ended with this list of how our app answers when something goes wrong:

| Situation | What the client gets now |
|---|---|
| bad input | `400 { error, issues }` |
| dish missing | `404 { error: "Dish not found" }` |
| dish finished | `422 { error: "dish-unavailable" }` |
| no route | `404 { error: "Not found" }` |
| our bug | `500 { error: "Something went wrong" }` |
| broken JSON body | Express's own HTML error page |

And success is a bare array here, a bare object there. Put yourself in the shoes of the person building Mama Put's phone app. For every request they must guess which shape is coming back. That's how bugs are born in the app, not in the API.

Then look inside `orders.routes.ts`:

```ts
const result = await ordersService.place(input.dishId, input.quantity);
if (!result.ok) {
  const status = result.reason === "dish-not-found" ? 404 : 422;
  res.status(status).json({ error: result.reason });
  return;
}
```

Every route that calls a service has to unpack a result and pick a status. Forget one `if`, and a failure is sent as success.

## Think of it like this
<!-- bite: a749703c-494b-46f7-9c1c-859b02ba2341 -->

When a customer's order can't be served, Mama's helpers used to each say it their own way. One says "e don finish". Another just shakes her head. Another writes "NO" on a paper. Customers got confused.

So Mama made a rule: every problem is told the same way. "Sorry, [what happened]. [What you can do]." And she keeps a notebook behind the counter where she writes the full story ("the gas finished at 2pm because the cylinder was faulty"), which the customer never needs to hear.

The same rule for the API: one polite shape for the client, the full details in your logs.

**Where the picture stops working.** Mama can see the customer's face and explain more if they look lost. An API can't, so the shape must carry enough for a program to decide what to do, like a code it can check, not just words for a human.

## Terms used in error handling
<!-- bite: 2edb7020-0cb0-40cb-935c-630cc751bd15 -->

1. **Response envelope**: This is a fixed outer shape that wraps every successful answer, like `{ "data": ... }`. The real content always sits in the same place, and there's room next to it for extras such as paging information (`meta`), which we need in Pagination, Filtering, Searching, Sorting and Field Selection 1.
2. **Problem details**: This is a standard shape for error answers, written down in an internet standard called RFC 9457. It has fields like `type`, `title`, `status` and `detail`, and its own content type, `application/problem+json`. Using a standard means clients and tools already know how to read it.
3. **Operational error**: This is a failure you expected could happen: bad input, a missing dish, a finished pot. It's part of normal life, and the client should be told clearly.
4. **Programmer error**: This is also called a **bug**. It's a failure you didn't expect: a typo, a `null` you forgot about, a database that's down. The client gets a plain 500 and an ID; you get the full details in the log.
5. **Stack trace**: This is the list of function calls that were running when an error happened. It's gold for you when debugging, and it must never reach a client, because it shows the inside of your code to anyone who asks.
6. **Request ID**: This is a unique label given to each request. Put it in the error answer and in your log, and when a customer says "it failed", you can find exactly what happened.

## Step 1: choose the shapes
<!-- bite: 7d14b13d-b5f6-4cad-967d-a53aeed9cdd2 -->

**Success** always looks like this:

```json
{ "data": { "id": "1", "name": "Jollof rice", "priceNaira": 1500, "available": true } }
```

and lists look like this, with room for extras:

```json
{ "data": [ { "id": "1", "...": "..." } ], "meta": { "count": 2 } }
```

**Errors** follow problem details:

```json
{
  "type": "https://mamaput.example/problems/dish-unavailable",
  "title": "Dish unavailable",
  "status": 422,
  "detail": "Pounded yam and egusi is finished for today.",
  "code": "dish-unavailable",
  "requestId": "6f1c2e3a-0b4d-4c8e-9a7f-2d5e6b8c1a90"
}
```

1. `type` is a link that names the kind of problem. It doesn't have to be a real page, but it can be one later, with docs.
2. `title` is short and the same for every problem of that kind.
3. `status` repeats the HTTP status, so the body makes sense on its own (in a log, say).
4. `detail` is the human explanation for *this* case.
5. `code` is our own extra field, a short word a program can check with `if (problem.code === "dish-unavailable")`. The standard allows extra fields like this.
6. `requestId` is our other extra, so support can find the log line.

Validation errors add one more field, `errors`, with the list of issues from Input Validation 2.

Is an envelope the only right way? No. Many good APIs send bare objects for success and only use a standard shape for errors. We choose the envelope because it gives us a fixed place for `meta` when we paginate, and because "it's always in `data`" is one less thing for the app developer to remember. Whichever you choose, the rule is the same: **choose once, and never mix**.

## Seeing the two shapes
<!-- bite: c20dbfc8-2a81-4066-b16a-d4604619ba0b -->

Both shapes side by side. The client always checks the status first, then reads `data` on success or the problem's `code` on failure.

![One shape for every answer: success is { data, meta } and every error is a problem details object (application/problem+json) with type, title, status, detail, code and requestId, plus errors for a 400; the phone app checks the status, then reads data or problem.code](../../../images/ex-envelope.svg)

## Step 2: one error class, in business words
<!-- bite: a6d3a0d2-1dff-4a9d-aa74-bd09969ccfb8 -->

`src/shared/errors.ts`:

```ts
export type ErrorKind =
  | "invalid"          // the request is malformed
  | "unauthenticated"  // we don't know who you are
  | "forbidden"        // we know who you are, and the answer is no
  | "not_found"        // the thing doesn't exist
  | "conflict"         // it clashes with the current state
  | "rule_broken";     // it breaks a business rule

export class AppError extends Error {
  kind: ErrorKind;
  code: string;
  details?: unknown;

  constructor(kind: ErrorKind, code: string, message: string, details?: unknown) {
    super(message);
    this.name = "AppError";
    this.kind = kind;
    this.code = code;
    this.details = details;
  }
}

export const notFound = (what: string, id: string) =>
  new AppError("not_found", `${what.toLowerCase()}-not-found`, `${what} ${id} was not found.`);

export const ruleBroken = (code: string, message: string) =>
  new AppError("rule_broken", code, message);

export const conflict = (code: string, message: string) =>
  new AppError("conflict", code, message);
```

Notice what's missing: **status codes**. A service will throw `ruleBroken("dish-unavailable", ...)`, which is business language. It has no idea that this means 422 over HTTP. The error handler does that translation, in one place. This keeps the rule from [[backend/frameworks/express/02-the-core-backend/005-structuring-an-express-app|Structuring an Express App]]: services don't know about HTTP.

And `ValidationError` from Input Validation 2 becomes just one more kind of `AppError`:

```ts
// src/shared/validate.ts
import { AppError } from "./errors.ts";

export class ValidationError extends AppError {
  constructor(issues: InputIssue[]) {
    super("invalid", "invalid-request", "The request is not valid.", issues);
    this.name = "ValidationError";
  }
}
```

## Seeing kinds become statuses
<!-- bite: 12bb5450-bdb0-40da-adf6-35a35e1a9a5c -->

Services throw a **kind**; only the error handler (part 2) turns it into a status. Here is the whole table.

![Services throw error kinds in business words; the error handler looks up STATUS by kind: invalid 400, unauthenticated 401, forbidden 403, not_found 404, conflict 409, rule_broken 422](../../../images/ex-error-kinds.svg)

## Step 3: services throw instead of returning results
<!-- bite: fa5d4233-8d59-41bb-b7b8-56e08ca44659 -->

`orders.service.ts` gets shorter and clearer:

```ts
import { notFound, ruleBroken } from "../shared/errors.ts";

export function createOrdersService(deps: { ordersRepository: OrdersRepository; menuService: MenuService }) {
  const { ordersRepository, menuService } = deps;
  return {
    async place(dishId: string, quantity: number): Promise<Order> {
      if (quantity > 20) {
        throw ruleBroken("too-many-plates", "You can order at most 20 plates at once.");
      }
      const dish = await menuService.get(dishId);
      if (!dish) throw notFound("Dish", dishId);
      if (!dish.available) {
        throw ruleBroken("dish-unavailable", `${dish.name} is finished for today.`);
      }
      return ordersRepository.create({
        dishId,
        quantity,
        totalNaira: dish.priceNaira * quantity,
        status: "pending",
      });
    },

    async get(id: string): Promise<Order> {
      const order = await ordersRepository.findById(id);
      if (!order) throw notFound("Order", id);
      return order;
    },
  };
}
```

`place` now promises an `Order`, full stop. If it can't keep that promise, it throws. No `{ ok: false }` to unpack. And `get` throws `notFound` itself, so no route ever needs to write "if missing, 404" again. The same goes for `menuService.get`, which you'll change in the practice.

The route shrinks to its real job:

```ts
router.post("/", async (req, res) => {
  const input = validate(PlaceOrderSchema, req.body, "body");
  const order = await ordersService.place(input.dishId, input.quantity);
  res.status(201).location(`/orders/${order.id}`).json({ data: order });
});
```

No `if`. If anything goes wrong, the error flies straight to the error handler, because Express 5 catches errors thrown in async handlers. (In Express 4 it didn't, and this whole style needed a wrapper around every handler. One more reason we're on Express 5.)

Do you see what happened to `loadDish`? It was only there to say "find it or 404". Now `menuService.get` throws `notFound` by itself, so `loadDish` can go. `GET /menu/:id` becomes three lines:

```ts
router.get("/:id", async (req, res) => {
  const { id } = validate(DishIdSchema, req.params, "params");
  res.json({ data: await menuService.get(id) });
});
```

## The TypeScript in this lesson
<!-- bite: 400203af-4233-4405-9503-3a71b59289b6 -->

1. **A union type spread over several lines (`| "invalid" | "unauthenticated" ...`)**: The same union of exact words as `OrderStatus` in Structuring an Express App. Starting each line with `|` is just tidy formatting, and the `// comments` explain each word.
2. **`details?: unknown`**: The `?` makes a field **optional**: an `AppError` may or may not have details. Its type is `unknown`, because details can be anything (a list of issues today, something else tomorrow).
3. **`class ValidationError extends AppError`**: A class can extend another class you wrote, not just built-in ones. A `ValidationError` is an `AppError`, which is an `Error`. So `err instanceof AppError` is true for it, and the error handler needs no special case.
4. **`export const notFound = (what: string, id: string) => new AppError(...)`**: A small function that builds an error. Throwing `notFound("Dish", "9")` reads better than spelling out the whole `new AppError(...)` every time.
5. **`` `${what.toLowerCase()}-not-found` ``**: A template string with a method call inside: `"Dish"` becomes `"dish-not-found"`.

## Your project so far
<!-- bite: 1ef1f845-306d-4742-9516-3fdfc04ec8f2 -->

```text
mama-put-api/
└── src/
    ├── menu/
    │   ├── menu.service.ts       ← get() throws notFound instead of returning null (practice)
    │   └── menu.routes.ts        ← no more loadDish (practice)
    ├── orders/
    │   ├── orders.service.ts     ← place() returns an Order or throws; no result objects
    │   ├── orders.service.test.ts ← expects a thrown AppError (practice)
    │   └── orders.routes.ts      ← no status picking
    └── shared/
        ├── errors.ts             ← NEW: ErrorKind, AppError, notFound, ruleBroken, conflict
        └── validate.ts           ← ValidationError is now an AppError
```

Only the changed files are shown. The error handler is still the one from Input Validation 2, so for now a thrown `AppError` other than `ValidationError` comes out as a 500. Part 2 fixes that.

## Common mistakes
<!-- bite: 12c6d3ad-672c-4cee-a701-418f89c80fd4 -->

1. **Status codes inside services.** Services throw kinds; the error handler picks statuses.
2. **Catching an error and doing nothing.** `try { ... } catch {}` hides bugs. Catch only when you can do something useful, otherwise let it reach the error handler.
3. **Mixing shapes.** One route that returns a bare array breaks every client that expects `{ data }`.

## Check your understanding
<!-- bite: 3d78dc0a-edb6-41b4-80e7-61e64a79000e -->

Try each one before you open the answer.

1. <!-- q: mcq id="7ba90462" -->
   Why doesn't an `AppError` store an HTTP status code?

   - [x] Services throw it, and services don't know about HTTP; the error handler picks the status
   - [ ] Status codes can't be stored on JavaScript errors
   - [ ] Every `AppError` is answered with 500
   - [ ] The client chooses the status

   <details><summary>Answer</summary>

   The kind says *what* went wrong. The same error could be thrown in a background job, where there's no status at all.

   </details>

2. <!-- q: exact id="f308f1c1" answer="409" -->
   An error handler maps kinds to statuses like this: invalid 400, unauthenticated 401, forbidden 403, not_found 404, conflict 409, rule_broken 422. A service throws `conflict("bad-status-change", ...)`. What status does the client get?

   <details><summary>Answer</summary>

   409 Conflict: the request clashes with the current state of the order.

   </details>

3. <!-- q: mcq id="8140ef11" -->
   A problem details body has `type`, `title`, `status`, `detail`, `code` and `requestId`. Which field is meant for a *program* to check with an `if`?

   - [x] `code`, such as `"dish-unavailable"`
   - [ ] `detail`
   - [ ] `title`
   - [ ] `requestId`

   <details><summary>Answer</summary>

   `detail` is words for a human and can change. `code` is a short, fixed word a client can branch on.

   </details>

4. <!-- q: open id="02093e7e" -->
   Before this lesson, every route unpacked `{ ok: false, reason }` from the service and picked a status. What's the risk in that, and how does throwing fix it?

   <details><summary>Answer</summary>

   Forget one `if` in one route and a failure is sent as a success. When the service throws, there's nothing to unpack: the error flies to the error handler on its own, and the route only handles the happy path.

   </details>

5. <!-- q: gap id="df3ead2a" answers="data" -->
   In Mama Put API, every successful answer puts its content in the same field of the envelope: `{ "___": ... }`.

   <details><summary>Answer</summary>

   `data`, with `meta` beside it for extras such as a count or paging.

   </details>

## Practice
<!-- bite: 7cffc53e-d841-4e3e-b428-01e6f39e5d39 -->

1. Make `menuService.get` throw `notFound("Dish", id)` instead of returning `null`, and remove `loadDish` from `menu.routes.ts`.
2. Update `orders.service.test.ts`: the "finished dish" test should now check that `place` **throws** an `AppError` with code `dish-unavailable`. Hint: `await assert.rejects(() => orders.place("9", 1), { code: "dish-unavailable" })`.
3. Add a test that ordering 21 plates throws with code `too-many-plates`.

**Done when** `node --test` passes, and `grep -rn "loadDish\|ok: false" src` finds nothing.

## Before moving on
<!-- bite: 8da0facd-6565-4c97-9e18-9e36209ee042 -->

Services now speak in business words: they return what they promised, or throw an `AppError` with a kind and a code. And we've chosen the two shapes every answer will take.

But nothing turns those errors into the shapes yet. A finished dish still comes out as a 500 from the old error handler, broken JSON still gets Express's HTML page, and nothing carries a request ID.

**Next:** [[backend/frameworks/express/02-the-core-backend/010-errors-2|Errors and Structured Responses 2: One Error Handler]]. A request ID on every request, one error handler with three doors, and `{ data }` on every success.

## Related
<!-- bite: 7e7b4670-6993-47b9-8b0f-e0c997fb394b -->

- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]]: the idea in any framework
- [[backend/frameworks/express/02-the-core-backend/008-validation-2|Previous: Input Validation 2]]

## About this lesson
<!-- bite: 26275530-7b17-4fc2-bce5-acf858e5bbfa -->

**Level:** Intermediate. Lesson 09, part 1 of 2 on errors, in [[backend/frameworks/express/index|Express]]. Covers the `{ data, meta }` envelope, problem details (RFC 9457) with a machine-readable `code`, an `AppError` with kinds instead of statuses, and services that throw instead of returning results. Split from the single "Errors and Structured Responses" lesson on 2026-12-09.
