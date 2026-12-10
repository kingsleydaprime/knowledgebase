---
id: 78fd32ba-3cd4-4f6a-98c7-c5ce6e18ec30
---

# Input Validation 2: Checking Every Request

In part 1 we wrote schemas for the menu, but no route uses them yet. So how does every route check its input in one line, and what should the client hear when it's wrong?

## Before you start
<!-- bite: 4af88fe2-4f5a-48f8-826b-30184888c925 -->

You should have the schemas from [[backend/frameworks/express/02-the-core-backend/007-validation-1|Input Validation 1]]: `NewDishSchema`, `DishChangesSchema`, `DishIdSchema` and `ListMenuQuerySchema` in `src/menu/menu.schemas.ts`.

After this lesson you will be able to:

1. Check the body, path parameters and query string of a request, and answer 400 with a clear list of what's wrong.
2. Get a properly typed value out of validation, so the rest of your code can trust it.
3. Tell apart a validation problem (400) from a broken business rule (422).

## What checking a request means
<!-- bite: 9d5895ab-4172-478b-be03-e0de55d22330 -->

Checking a request means running each piece of it (the body, the path parameters, the query string) through its schema **before** the handler does anything else, and stopping with a 400 if any piece fails.

This is part 2 of 2 on validation. We write one small helper, `validate`, use it in every menu route, and then draw the line between a request that's badly formed and one that's fine but breaks a business rule.

## Where we stopped
<!-- bite: 9cdb2f8f-c5fb-450d-afa0-b29fcffb319a -->

Part 1 ended with schemas that protect nothing yet. This request still gets a dish with no name and a price of `"free"` onto the menu:

```bash
curl -X POST http://localhost:3000/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: jollof123" \
  -d '{"priceNaira": "free", "available": "maybe", "id": "999"}'
```

By the end of this lesson it gets a 400 that names both problems, and nothing reaches the service.

## A small `validate` helper
<!-- bite: 9b4c9276-e6f3-42f3-b3a4-f9cea26e8f85 -->

We'll check input in many routes, and every time a check fails the answer is the same: 400 with the list of issues. So write it once.

`src/shared/validate.ts`:

```ts
import type { z } from "zod";

export type InputIssue = { in: "body" | "params" | "query"; path: string; message: string };

export class ValidationError extends Error {
  issues: InputIssue[];

  constructor(issues: InputIssue[]) {
    super("The request is not valid");
    this.name = "ValidationError";
    this.issues = issues;
  }
}

export function validate<S extends z.ZodType>(
  schema: S,
  value: unknown,
  where: InputIssue["in"],
): z.infer<S> {
  const result = schema.safeParse(value);
  if (!result.success) {
    throw new ValidationError(
      result.error.issues.map((issue) => ({
        in: where,
        path: issue.path.map(String).join("."),
        message: issue.message,
      })),
    );
  }
  return result.data;
}
```

It does one thing: parse, and either give back the clean typed value or **throw** a `ValidationError` that carries every issue and says where it was (`body`, `params` or `query`).

Why throw instead of answering 400 right there? Because `validate` is called from inside handlers, and throwing lets us answer in one place. Remember from [[backend/frameworks/express/02-the-core-backend/005-structuring-an-express-app|Structuring an Express App]]: in Express 5, anything a handler throws goes to your error handler. So we teach the error handler about this one kind of error:

```ts
// src/shared/error-handler.ts
import type { Request, Response, NextFunction } from "express";
import { ValidationError } from "./validate.ts";

export function errorHandler(err: Error, req: Request, res: Response, next: NextFunction) {
  if (err instanceof ValidationError) {
    res.status(400).json({ error: err.message, issues: err.issues });
    return;
  }
  console.error(err);
  res.status(500).json({ error: "Something went wrong" });
}
```

## Using it in the menu routes
<!-- bite: e483287d-5938-4421-8589-d228bfdcb666 -->

```ts
// src/menu/menu.routes.ts
import express from "express";
import type { Request, Response, NextFunction } from "express";
import type { MenuService } from "./menu.service.ts";
import { validate } from "../shared/validate.ts";
import {
  NewDishSchema,
  DishChangesSchema,
  DishIdSchema,
  ListMenuQuerySchema,
} from "./menu.schemas.ts";

export function createMenuRouter(deps: { menuService: MenuService; kitchenOnly: express.RequestHandler }) {
  const { menuService, kitchenOnly } = deps;
  const router = express.Router();

  async function loadDish(req: Request, res: Response, next: NextFunction) {
    const { id } = validate(DishIdSchema, req.params, "params");
    const dish = await menuService.get(id);
    if (!dish) {
      res.status(404).json({ error: "Dish not found" });
      return;
    }
    res.locals.dish = dish;
    next();
  }

  router.get("/", async (req, res) => {
    const query = validate(ListMenuQuerySchema, req.query, "query");
    res.json(await menuService.list(query.available === true));
  });

  router.get("/:id", loadDish, (req, res) => {
    res.json(res.locals.dish);
  });

  router.post("/", kitchenOnly, async (req, res) => {
    const input = validate(NewDishSchema, req.body, "body");
    const dish = await menuService.add(input);
    res.status(201).location(`/menu/${dish.id}`).json(dish);
  });

  router.patch("/:id", kitchenOnly, loadDish, async (req, res) => {
    const changes = validate(DishChangesSchema, req.body, "body");
    res.json(await menuService.change(res.locals.dish.id, changes));
  });

  router.delete("/:id", kitchenOnly, loadDish, async (req, res) => {
    await menuService.remove(res.locals.dish.id);
    res.sendStatus(204);
  });

  return router;
}
```

Look at the POST handler. Hover over `input` in your editor: it's `{ name: string; priceNaira: number }`. Not `any`. Not whatever the client typed. After that one line, the handler is holding clean, trimmed, typed data, and so is the service it passes it to.

(`kitchenOnly` now arrives through `deps`, which is the practice from Wiring Dependencies done for you. `server.ts` builds it with `createKitchenOnly(staffKey)` and passes it in.)

Now send the bad request from the start of the lesson again:

```bash
curl -s -X POST http://localhost:3000/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: jollof123" \
  -d '{"priceNaira": "free", "available": "maybe", "id": "999"}'
```

```json
{
  "error": "The request is not valid",
  "issues": [
    { "in": "body", "path": "name", "message": "Invalid input: expected string, received undefined" },
    { "in": "body", "path": "priceNaira", "message": "Invalid input: expected number, received string" }
  ]
}
```

400, both problems listed, and nothing reached the service. `available` and `id` were simply dropped. (The exact wording of zod's messages can change between versions. The shape won't.)

And forgetting the body entirely? In Express 5, `req.body` is `undefined` when no JSON body was sent, so zod answers "expected object, received undefined". One clear 400 instead of a crash.

## Validation is not business rules
<!-- bite: 9fe0f9da-9c56-45a1-9f6b-1ef5b50c2fa1 -->

Now the orders. Here's the schema:

```ts
// src/orders/orders.schemas.ts
import { z } from "zod";

export const PlaceOrderSchema = z.object({
  dishId: z.string().regex(/^\d+$/, "dishId must be a number"),
  quantity: z.number().int().positive(),
});
```

Notice what's **not** there: "no more than 20 plates". That rule lives in `orders.service.ts`, and it should stay there. Why?

1. **Validation asks: is this a sensible request?** Is `quantity` a whole number? Is `dishId` there? Anyone could answer that by looking at the request alone.
2. **Business rules ask: can we do this, right now?** Is the dish available? Is 20 plates our limit? Answering needs knowledge of the business, and sometimes the database.

Rules change for business reasons. When Mama says "for owambe season, 50 plates", that's one line in the service, not a hunt through schemas. And the rule still holds if orders ever come from somewhere other than this route, like a background job or the GraphQL API in [[backend/frameworks/express/06-other-ways-to-talk/051-graphql-1|GraphQL 1]].

That's also why the answers differ:

| Problem | Example | Status |
|---|---|---|
| Malformed input | `quantity: "two"` | 400 Bad Request |
| Breaks a business rule | 25 plates, or a finished dish | 422 Unprocessable Content |
| Thing doesn't exist | dish 999 | 404 Not Found |

A client reading 400 knows "my code sent garbage, fix the code". A client reading 422 knows "the request was fine, but the answer is no, show the user why".

## Seeing which status
<!-- bite: b872f05c-cfad-4500-8211-afcfda3531c7 -->

Here is the order Mama Put's code checks things for `POST /orders`, and the status each failure gets. The door checks the shape; everything after it is the service.

![Choosing the status for POST /orders in the order the code checks: malformed input is 400 at the door; in the service more than 20 plates is 422 too-many-plates, a dish that does not exist is 404, a finished dish is 422 dish-unavailable; otherwise 201 Created](../../../images/ex-status-choice.svg)

## The TypeScript in this lesson
<!-- bite: f53559ce-cbd0-4c6c-9a97-3018b2cbeacb -->

1. **`class ValidationError extends Error`**: A **class** is a blueprint for making objects. `extends Error` means a `ValidationError` *is* an `Error`, with everything an error has (a message, a stack trace) plus our own `issues` field. `constructor` runs when you write `new ValidationError(...)`, and `super(...)` hands the message to `Error`'s own constructor.
2. **`err instanceof ValidationError`**: This checks whether an object was made from that class. It's how the error handler tells our validation errors apart from everything else.
3. **`function validate<S extends z.ZodType>(schema: S, ...): z.infer<S>`**: The `<S ...>` makes this a **generic** function: it works for any schema, and `S` stands for whichever schema you pass. `extends z.ZodType` says "S must be a zod schema". The return type `z.infer<S>` then means "the type that *this* schema describes". That's why `validate(NewDishSchema, ...)` gives back a `NewDish`, and `validate(DishIdSchema, ...)` gives back `{ id: string }`, from one function.
4. **`value: unknown`**: `unknown` means "this could be anything, and you must check before using it". It's the safe opposite of `any`. Request input is exactly that: unknown until validated.

## The TypeScript in this lesson, continued
<!-- bite: 79664d41-9b7e-466e-b10e-921a917c792b -->

The rest of the TypeScript this lesson used.

5. **`InputIssue["in"]`**: This picks out the type of one field of another type. `InputIssue["in"]` is `"body" | "params" | "query"`, so we don't have to write it twice.
6. **`issue.path.map(String).join(".")`**: `path` is a list like `["items", 0, "quantity"]`. `map(String)` turns each part into text, and `join(".")` glues them with dots: `"items.0.quantity"`.
7. **`express.RequestHandler`**: The type of any middleware or handler. We use it for `kitchenOnly` in `deps`, because the router only needs to know "this is middleware".

## Your project so far
<!-- bite: f3219465-94b0-4a9c-8622-0b8a425d71cc -->

```text
mama-put-api/
├── package.json                  ← now also depends on zod
├── package-lock.json
├── tsconfig.json
└── src/
    ├── server.ts                 ← buildDeps(), now also builds kitchenOnly
    ├── app.ts
    ├── menu/
    │   ├── menu.schemas.ts       ← NEW: NewDish, DishChanges, DishId and ListMenuQuery schemas, and their types
    │   ├── menu.types.ts         ← Dish and MenuRepository; NewDish and DishChanges now come from the schemas
    │   ├── menu.repository.ts
    │   ├── menu.service.ts
    │   └── menu.routes.ts        ← every route validates its params, query or body first
    ├── orders/
    │   ├── orders.schemas.ts     ← NEW: PlaceOrderSchema (shape only; the 20-plate rule stays in the service)
    │   ├── orders.types.ts
    │   ├── orders.repository.ts
    │   ├── orders.service.ts
    │   ├── orders.service.test.ts
    │   └── orders.routes.ts      ← validates before calling the service
    └── shared/
        ├── validate.ts           ← NEW: validate() and ValidationError
        ├── log-requests.ts
        ├── kitchen-only.ts
        ├── not-found.ts
        └── error-handler.ts      ← now answers 400 for ValidationError
```

## Common mistakes
<!-- bite: ee685f6e-ce1d-4485-8cc6-9876ffe63fd2 -->

1. **Validating in the service as well as at the door.** Pick the door. Inside, trust the types.
2. **Using the raw `req.body` after validating.** The clean data is what `validate` *returned*. `req.body` still has the untrimmed name and the sneaky `id`.
3. **Stopping at the first problem.** zod collects all issues; make sure your 400 sends all of them.
4. **Putting business rules in schemas.** Shape at the door, rules in the service.

## Check your understanding
<!-- bite: 70253183-9237-4e0c-8742-57097762c504 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e6b38b8a" -->
   Mama Put limits an order to 20 plates. A customer orders 30 plates of jollof. Which file refuses it, and with which status?

   - [x] `orders.service.ts`, with 422
   - [ ] The schema at the door, with 400
   - [ ] The schema at the door, with 422
   - [ ] `orders.service.ts`, with 400

   <details><summary>Answer</summary>

   30 is a sensible, whole, positive number, so it passes validation. The 20-plate limit is a business rule, so the service refuses it with 422.

   </details>

2. <!-- q: exact id="8196b68c" answer="400" -->
   The same order arrives with `"quantity": -3`. What status does the client get?

   <details><summary>Answer</summary>

   400. A negative quantity isn't a sensible request at all, so the schema (`z.number().int().positive()`) refuses it at the door.

   </details>

3. <!-- q: mcq id="d586ee03" -->
   Both `any` and `unknown` can hold any value. What's the difference?

   - [x] `unknown` makes you check what the value is before using it; `any` turns checking off
   - [ ] `any` is checked when the code runs; `unknown` isn't
   - [ ] `unknown` can't hold objects
   - [ ] There's no difference; `unknown` is just newer

   <details><summary>Answer</summary>

   Request input should be `unknown` until validated, so TypeScript won't let you use it carelessly.

   </details>

4. <!-- q: open id="127be200" -->
   After `const input = validate(NewDishSchema, req.body, "body")`, a handler passes `req.body` to the service instead of `input`. What goes wrong?

   <details><summary>Answer</summary>

   The clean data is what `validate` *returned*. `req.body` still has the untrimmed name and any sneaky extra fields such as `id`, so the stripping and trimming were for nothing.

   </details>

5. <!-- q: open id="e0aaace3" -->
   Why does `validate` throw a `ValidationError` instead of answering 400 itself?

   <details><summary>Answer</summary>

   So the answer is written in one place. In Express 5 anything a handler throws reaches the error handler, which turns a `ValidationError` into one 400 shape for every route.

   </details>

## Practice
<!-- bite: 2f3e5bc6-ea06-4af3-bd59-fcee1c3c891c -->

1. Validate the orders routes: the body of `POST /orders`, the `:id` of `GET /orders/:id`, and the body of `PATCH /orders/:id/status`, where `status` must be one of `"ready"` or `"collected"` (hint: `z.enum([...])`).
2. Add an optional `note` to orders, text up to 200 characters, like "no pepper, please".
3. Use the `maxPrice` you added to `ListMenuQuerySchema` in part 1: make `GET /menu?maxPrice=2000` list only dishes at or below that price.

**Done when** each of these gets a 400 listing every problem: `quantity: "two"`, `status: "cooking"`, a 201-character note, `maxPrice=cheap`; and a valid order with a note still gets 201.

## Before moving on
<!-- bite: ee79e573-819f-45eb-9230-e808a24289cd -->

Nothing gets past the door now without matching a schema, and what gets through is typed all the way down.

But look at the error answers in our app. `ValidationError` gives `{ error, issues }`. `loadDish` gives `{ error: "Dish not found" }`. The orders route turns service reasons into `{ error: "dish-unavailable" }`. A crash gives `{ error: "Something went wrong" }`. And successful answers are bare arrays and objects. Four kinds of failure, four ways of saying it, and a client has to know them all.

**Next:** [[backend/frameworks/express/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]. Every response, good or bad, gets one shape, and the "turn this problem into a status" code moves into one place.

## Related
<!-- bite: 2d8b649d-1a82-4ad5-8957-ff4c1196c04a -->

- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] — the idea in any framework
- [[backend/frameworks/express/02-the-core-backend/007-validation-1|Previous: Input Validation 1]]

## About this lesson
<!-- bite: d3f95cf0-c9b5-4d85-b74d-5179ed38fafa -->

**Level:** Intermediate. Lesson 08, part 2 of 2 on input validation, in [[backend/frameworks/express/index|Express]]. Covers a generic `validate` helper with a `ValidationError`, validating params, query and body in every menu route, and the line between validation (400) and business rules (422). Written against zod 4. Split from the single "Input Validation" lesson on 2026-12-09.
