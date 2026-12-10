---
id: e4e549c6-77f3-4c94-999e-5a3caa8b1f3e
---

# Input Validation 1: Schemas with zod

Our app is wired up cleanly inside, but it still believes every word a client sends. So how do we describe what good input looks like, so a program can check it? With a schema.

## Before you start
<!-- bite: b5931645-5d00-4534-9e02-b51574905126 -->

You should have the wired-up app from [[backend/frameworks/express/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]]: factories, `createApp(deps)` and `buildDeps()` in `server.ts`.

After this lesson you will be able to:

1. Describe the shape of good input with a zod schema.
2. Read what `safeParse` gives back: clean, typed data, or a list of every issue.
3. Get a TypeScript type from a schema, so the two can never drift apart.
4. Coerce text from the URL into a real boolean or number.

## What input validation is
<!-- bite: 0e7ac8c4-548a-4d3b-aa64-42b12526fcb2 -->

**Input validation means checking everything a client sends (the body, the path parameters and the query string) before your code uses it, and refusing the request if it's wrong.** Every form you've filled online that said "please enter a valid email" was doing a small part of this. The backend has to do it too, and more strictly, because anyone can send a request straight to your API without going through any form at all.

This is part 1 of 2. Here we write the **schemas**, the descriptions of good input, and try them on their own. In part 2 we plug them into every route.

## Where we stopped
<!-- bite: 60b11114-6781-4f55-8fb6-f05091c2bd84 -->

Back in [[backend/frameworks/express/02-the-core-backend/003-routing|Routing]] we left a hole on purpose. This request still works:

```bash
curl -X POST http://localhost:3000/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: jollof123" \
  -d '{"priceNaira": "free", "available": "maybe", "id": "999"}'
```

Predict what's on the menu afterwards, then run `curl http://localhost:3000/menu` and look.

There's a dish with no name, a price of `"free"`, and depending on how the repository copies fields, maybe a strange `id` too. Our code believed every word. Now imagine that dish reaching a database, a receipt, a Paystack payment for "free" naira. Wiring made the inside of the app clean. Validation guards the door.

## Think of it like this
<!-- bite: 237a906a-ee5a-48b4-8d99-1185a40555f3 -->

Mama Put has a rule at the counter: before an order goes to the kitchen, the helper reads it back. "One plate of jollof, two meat, no pepper. Is that right?" If the customer says "one plate of... something nice", the helper doesn't send that to the kitchen. She says "please, which food?" and waits for a proper order.

Validation is that helper. The kitchen (your services) only ever sees orders that make sense.

**Where the picture stops working.** The helper can ask follow-up questions. An API can't; it answers once. So when it refuses, it must say *everything* that's wrong in one go, not just the first problem, or the client has to try again and again.

## Terms used in validation
<!-- bite: 3eb36482-1495-4b89-8cd7-b9fec5872a3f -->

1. **Schema**: This is a description of what good input looks like: which fields, what type each one is, and any limits like "at least 1 character". We write schemas with a library called **zod**.
2. **Parsing**: This is checking a value against a schema and, if it passes, getting back a clean, typed copy. zod parses rather than just checks: it gives you back *new* data you can trust, not a yes or no.
3. **Coercion**: This is turning a value from one type into another on purpose, like the text `"true"` from a query string into the boolean `true`.
4. **Stripping**: This is dropping fields the schema doesn't mention. If a client sneaks in `"id": "999"`, it's removed before your code sees it.
5. **Issue**: This is one thing that's wrong with the input, like "name: required". A failed parse gives a list of issues.
6. **400 Bad Request**: This is the status for "your request is malformed; fix it before sending again".

## Why validate at the door, and only there
<!-- bite: 36d69550-eac9-4455-9089-ac511eb36942 -->

You could check fields inside the service, or inside the repository, or everywhere. Don't. Check **once, at the edge**, as the request comes in, and then trust the data everywhere inside.

That's the same idea as the helper at the counter. If the kitchen had to double-check every order too, nobody would cook. And because zod gives back a *typed* value, TypeScript carries the trust inward for you: once something is a `NewDish`, every function that receives it knows the name is text and the price is a whole number.

![Validation at the door: req.body arrives as unknown; validate() either throws a ValidationError, answered 400 with every issue, or returns a clean, trimmed, typed NewDish that menuService.add and the repository can trust](../../../images/ex-validation-door.svg)

This lesson writes the schemas in the yellow box. Part 2 writes `validate()` and the 400 answer.

## Installing zod and writing the first schema
<!-- bite: 9c0db726-23c0-4d7a-8ba3-13292a54d359 -->

```bash
npm install zod
```

Create `src/menu/menu.schemas.ts`:

```ts
import { z } from "zod";

export const NewDishSchema = z.object({
  name: z.string().trim().min(1, "Name is required").max(80),
  priceNaira: z.number().int().positive().max(100_000),
});
```

Read it like a sentence: "a new dish is an object with a `name`, which is text, with spaces trimmed off, at least 1 and at most 80 characters, and a `priceNaira`, which is a whole positive number no bigger than 100,000".

Every limit is there for a reason. `trim()` stops `"   "` counting as a name. `max(80)` stops someone sending a 10-megabyte name that fills your database. `int()` stops `1500.75` naira, which Mama can't give change for. `max(100_000)` catches a typo like `15000000` before a customer sees it.

Try it on its own, in a scratch file, before plugging it into Express:

```ts
import { NewDishSchema } from "./src/menu/menu.schemas.ts";

console.log(NewDishSchema.safeParse({ name: "  Ofada rice ", priceNaira: 2000, id: "999" }));
// { success: true, data: { name: "Ofada rice", priceNaira: 2000 } }

console.log(NewDishSchema.safeParse({ priceNaira: "free" }).error?.issues);
// [ { path: ["name"], message: "Invalid input: expected string, received undefined", ... },
//   { path: ["priceNaira"], message: "Invalid input: expected number, received string", ... } ]
```

Look closely at the first result. The name came back trimmed. And `id` is **gone**: `z.object` strips any field it doesn't know about. That stops a client from setting fields you never meant them to set, like an `id`, or later a `role: "admin"`. That kind of attack has a name, **mass assignment**, and stripping shuts it down for free.

The second result lists **both** problems at once. That's the helper saying everything that's wrong in one go.

## One schema, one type
<!-- bite: b2a2f166-3417-40a7-9111-f7c2a9c99707 -->

Here's a quiet win. Remember `NewDish` in `menu.types.ts`, written by hand in Structuring an Express App? Delete it, and get it from the schema instead:

```ts
// src/menu/menu.schemas.ts (continued)
export type NewDish = z.infer<typeof NewDishSchema>;
// { name: string; priceNaira: number }
```

Now there's one source of truth. Add a field to the schema and the type changes with it. They can never drift apart.

Point `menu.types.ts` at it so other files don't need to change their imports:

```ts
// src/menu/menu.types.ts
export type { NewDish, DishChanges } from "./menu.schemas.ts";
```

## The rest of the menu's schemas
<!-- bite: 7e43f103-8f03-4592-8286-950db3ab089b -->

```ts
// src/menu/menu.schemas.ts (continued)

export const DishChangesSchema = NewDishSchema.extend({
  available: z.boolean(),
})
  .partial()
  .refine((changes) => Object.keys(changes).length > 0, {
    message: "Send at least one field to change",
  });

export type DishChanges = z.infer<typeof DishChangesSchema>;

export const DishIdSchema = z.object({
  id: z.string().regex(/^\d+$/, "Dish id must be a number"),
});

export const ListMenuQuerySchema = z.object({
  available: z.stringbool().optional(),
});
```

1. **`DishChangesSchema`** reuses `NewDishSchema`, adds `available`, then makes every field optional with `.partial()`, because a PATCH can change any of them. The `.refine(...)` adds one rule zod can't express by itself: an empty `{}` changes nothing, so refuse it.
2. **`DishIdSchema`** checks the path parameter. `req.params.id` is always text, so we check that it's text made only of digits. `/menu/abc` is now a clear 400, not a mysterious "not found".
3. **`ListMenuQuerySchema`** checks the query string. `z.stringbool()` is coercion: it turns the text `"true"` or `"false"` (also `"1"`, `"0"`, `"yes"`, `"no"`) into a real boolean, and rejects anything else. Remember from Routing that everything in a URL is text. This is where it stops being text.

## The TypeScript in this lesson
<!-- bite: 08954f84-44ab-471a-9c69-832a0d4848f7 -->

1. **`import { z } from "zod"`**: zod puts everything in one object called `z`: `z.object`, `z.string`, `z.number` and so on. Calling them builds a schema.
2. **Chaining, like `z.string().trim().min(1).max(80)`**: Each call returns a new schema with one more rule added, so you can keep adding rules with dots. It reads left to right.
3. **`100_000`**: The underscore is only for your eyes. It's the number 100000, written so you can count the zeros.
4. **`/^\d+$/`**: This is a **regular expression**, a small pattern for matching text. `^` means "start", `\d+` means "one or more digits", `$` means "end". Together: "only digits, nothing else".
5. **`z.infer<typeof NewDishSchema>`**: `typeof NewDishSchema` is the type of the schema object. `z.infer<...>` reads that schema and gives you the TypeScript type of the data it accepts. One schema, one type.
6. **`export type { NewDish } from "./menu.schemas.ts"`**: This passes a type through from another file, so code importing from `menu.types.ts` keeps working.

## Your project so far
<!-- bite: 75367e5f-4163-409c-97c8-8ab7a75e29bf -->

```text
mama-put-api/
├── package.json                  ← now also depends on zod
├── package-lock.json
├── tsconfig.json
└── src/
    ├── server.ts
    ├── app.ts
    ├── menu/
    │   ├── menu.schemas.ts       ← NEW: NewDish, DishChanges, DishId and ListMenuQuery schemas, and their types
    │   ├── menu.types.ts         ← Dish and MenuRepository; NewDish and DishChanges now come from the schemas
    │   ├── menu.repository.ts
    │   ├── menu.service.ts
    │   └── menu.routes.ts        ← unchanged until part 2
    ├── orders/                   ← unchanged
    └── shared/                   ← unchanged
```

The schemas exist, but no route uses them yet. Part 2 does that.

## Common mistakes
<!-- bite: 8fe184c3-1f83-4b30-9df8-83fe4f45e198 -->

1. **`z.number()` on a query parameter.** Query values are always text, so it always fails. Use coercion (`z.coerce.number()`, `z.stringbool()`).
2. **No limits on text.** A schema with `z.string()` and no `max` lets someone post a novel. Every text field gets a maximum.
3. **Trusting the frontend's checks.** The frontend checks are for a nice experience. Anyone can skip them with `curl`. The backend checks are the real ones.

## Check your understanding
<!-- bite: 36395894-c321-4d9e-b0e6-b04095c5b9dd -->

Try each one before you open the answer.

1. <!-- q: mcq id="da854a78" -->
   A schema is `z.object({ name: z.string().trim().min(1), priceNaira: z.number().int().positive() })`. A client sends `{ "name": " Suya ", "priceNaira": 800, "available": false }`. What does `safeParse(...).data` hold?

   - [x] `{ name: "Suya", priceNaira: 800 }`
   - [ ] `{ name: " Suya ", priceNaira: 800, available: false }`
   - [ ] `{ name: "Suya", priceNaira: 800, available: false }`
   - [ ] Nothing: the parse fails because of `available`

   <details><summary>Answer</summary>

   The name is trimmed, and `available` is stripped because the schema doesn't mention it. Stripping unknown fields is what stops mass assignment.

   </details>

2. <!-- q: mcq id="1c4df29d" -->
   A query schema is used on `GET /menu?available=true`. Why must it use `z.stringbool()` and not `z.boolean()`?

   - [x] Query values are always text, so `z.boolean()` would reject the text `"true"`
   - [ ] `z.boolean()` doesn't exist in zod 4
   - [ ] `z.stringbool()` is faster
   - [ ] Express turns query values into booleans already

   <details><summary>Answer</summary>

   Everything in a URL is text. `z.stringbool()` coerces `"true"` or `"false"` into a real boolean and rejects anything else.

   </details>

3. <!-- q: exact id="0b55ecf9" answer="2" accept="two" -->
   The schema `z.object({ name: z.string(), priceNaira: z.number() })` parses `{ "priceNaira": "free" }`. How many issues are in the failed result?

   <details><summary>Answer</summary>

   Two: `name` is missing and `priceNaira` is text. zod reports every problem at once, not just the first.

   </details>

4. <!-- q: gap id="ae042999" answers="infer" -->
   To get a TypeScript type from a zod schema with no second copy to keep in step, write `type NewDish = z.___<typeof NewDishSchema>`.

   <details><summary>Answer</summary>

   `z.infer`. One schema, one type: change the schema and the type follows.

   </details>

5. <!-- q: open id="7bac6d3a" -->
   Why does every text field in a schema get a `max(...)`, such as `max(80)` on a dish name?

   <details><summary>Answer</summary>

   Without a limit, anyone can post a name megabytes long that fills the database and slows every page that shows it. A maximum costs nothing and closes that door.

   </details>

## Practice
<!-- bite: 94536e57-2925-42b4-a3c0-e351aa6706de -->

1. Add `maxPrice` to `ListMenuQuerySchema`: an optional whole positive number. Query values are text, so use `z.coerce.number().int().positive().optional()`.
2. In a scratch file, `safeParse` these four queries and print the results: `{}`, `{ available: "true" }`, `{ maxPrice: "2000" }`, `{ maxPrice: "cheap" }`.

**Done when** the first three succeed (with `maxPrice` as the *number* 2000 in the third), and the fourth fails with one issue at the path `maxPrice`.

## Before moving on
<!-- bite: e18dd817-31d9-4ee8-b8ad-8a34d2b8ae48 -->

You can describe good input as a schema, read what `safeParse` gives back, and turn URL text into real types on purpose.

But a schema in a file protects nothing. The bad request from the start of this lesson still gets through, because no route calls the schemas yet.

**Next:** [[backend/frameworks/express/02-the-core-backend/008-validation-2|Input Validation 2: Checking Every Request]]. A small `validate` helper, a 400 that lists every problem, and the line between bad input and a broken business rule.

## Related
<!-- bite: d3bdc4d1-ef0f-4a1a-818e-5a72948d4e33 -->

- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]]: the idea in any framework
- [[backend/frameworks/express/02-the-core-backend/006-wiring-dependencies|Previous: Wiring Dependencies]]

## About this lesson
<!-- bite: 4e67f964-3d5e-40b8-952a-077ce320aae6 -->

**Level:** Intermediate. Lesson 07, part 1 of 2 on input validation, in [[backend/frameworks/express/index|Express]]. Covers zod schemas, parsing versus checking, stripping unknown fields (mass assignment), coercion for query and path values, and types inferred from schemas. Written against zod 4. Split from the single "Input Validation" lesson on 2026-12-09.
