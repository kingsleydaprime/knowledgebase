---
id: 75dd18e8-b769-4092-9da5-ad6103ff870e
---

# API Docs with OpenAPI 1: Schemas That Describe Themselves

**API documentation tells the people who use your API what it can do: every route, what to send, what comes back, and what each error means.**

## Before you start
<!-- bite: 9ac25ed8-5aa7-45a1-ba4d-485d2ec6d6ac -->

You should have v1 and v2 running side by side from [[backend/frameworks/express/03-designing-the-api-properly/022-versioning-2|Versioning 2]], including its first practice task, which stores prices in kobo (`priceKobo`). The code below uses it.

After this lesson you will be able to:

1. Say what an OpenAPI document holds, and which parts can be generated.
2. Attach descriptions and examples to zod schemas with `.meta()`.
3. Give each version a response schema that types its presenter, and turn any schema into JSON Schema.

## What API docs and OpenAPI are
<!-- bite: c8df7ddb-8fef-4cb7-964f-34bc8f861f80 -->

The phone team keeps asking on WhatsApp what v2 looks like. Every answer already exists, in our zod schemas. So how do we turn those schemas into documentation that can never fall out of date? **OpenAPI is the standard file format for that description, so tools can read it too: they can draw a docs website, let you try requests in the browser, and even write client code for you.** If you've ever used a "Try it out" button on a developer website, or seen a page with every endpoint listed in green and blue boxes, that was almost certainly drawn from an OpenAPI file.

This is part 1 of 2. Here the schemas learn to describe themselves and zod turns them into JSON Schema. Part 2 builds the whole document, serves it, and keeps it honest.

## Where we stopped
<!-- bite: bdcc8c05-e9d3-40c8-ac6f-c6d94b5a0ec0 -->

Versioning 2 ended with the phone app team asking us on WhatsApp what v2 looks like. Count what they'd have to know, just for the menu:

1. Six routes, in two versions.
2. Eight query parameters on `GET /menu`, each with its own type, default and maximum.
3. Two body shapes for creating a dish.
4. The `{ data, meta }` envelope and the problem shape for errors.
5. Which routes need `X-Staff-Key`.
6. Every error `code` they might want to check.

All of that exists already, just scattered across `*.schemas.ts`, `*.versions.ts` and `*.routes.ts`. The danger with docs written by hand isn't writing them. It's that the code changes on Tuesday and the docs still say Monday's thing, and someone builds on Monday's thing.

## Think of it like this
<!-- bite: 75b81a06-3391-4b59-bbb9-9009a6b44162 -->

Mama Put's new menu card is printed from her notebook. When she adds ofada rice to the notebook, the next card printed has ofada rice on it. She never writes the card by hand, so the card is never wrong.

OpenAPI is the card. Our zod schemas are the notebook. We'll print the card from the notebook.

**Where the picture stops working.** A schema says what the data *looks like*, but not what a route is *for*, or when to use it. So we still write a short sentence per route by hand. Only the shapes are printed automatically.

## Terms used in API docs
<!-- bite: e279d216-37f6-4ff6-906d-048045003754 -->

1. **OpenAPI**: This is a standard way to describe an HTTP API in one JSON or YAML document. It was once called **Swagger**, and you'll still hear that name.
2. **JSON Schema**: This is a standard way to describe the shape of JSON data: "an object with a `name` that's a string of at most 80 characters". OpenAPI uses it for every body and parameter. zod can write JSON Schema for us.

## Step 1: let the schemas describe themselves
<!-- bite: fafa850a-9c08-4e25-b949-14b2bd4f613c -->

zod schemas can carry a description and examples, which go straight into the docs. In `menu.schemas.ts`:

```ts
export const NewDishSchema = z.object({
  name: z.string().trim().min(1).max(80).meta({
    description: "What the customer sees on the menu.",
    examples: ["Jollof rice"],
  }),
  priceNaira: z.number().int().positive().max(100_000).meta({
    description: "Price of one plate, in whole naira.",
    examples: [1500],
  }),
  portionsLeft: z.number().int().min(0).max(500).meta({
    description: "How many plates the kitchen has cooked and not yet sold.",
    examples: [40],
  }),
});
```

`.meta()` changes nothing about validation. It's only extra information for anything that reads the schema.

Our presenters from Versioning 1 were plain functions, and plain functions can't describe themselves. So we give each version a **response schema** too, and type the presenter from it, so the two can't disagree. In `menu.versions.ts`:

```ts
export const DishV2Schema = z.object({
  id: z.string().meta({ examples: ["1"] }),
  name: z.string(),
  price: z.object({
    amount: z.number().int().meta({ description: "In kobo. 150000 is ₦1,500." }),
    currency: z.literal("NGN"),
  }),
  available: z.boolean(),
  portionsLeft: z.number().int(),
});

export type MenuVersion = {
  DishSchema: z.ZodType;
  presentDish(dish: Dish): Record<string, unknown>;
  NewDishBody: z.ZodType<NewDish>;
};

export const menuV2 = {
  DishSchema: DishV2Schema,
  presentDish: (dish: Dish): z.infer<typeof DishV2Schema> => ({
    id: dish.id,
    name: dish.name,
    price: { amount: dish.priceKobo, currency: "NGN" },
    available: dish.available,
    portionsLeft: dish.portionsLeft,
  }),
  NewDishBody: /* as in Versioning 1 */,
} satisfies MenuVersion;
```

Look at the presenter's return type, `z.infer<typeof DishV2Schema>`. If someone adds a field to the presenter but not the schema, or the other way round, TypeScript refuses to compile. The docs can't silently go stale, because the compiler checks them against the code. (`DishV1Schema` and `menuV1` follow the same pattern.)

## Step 2: zod writes JSON Schema
<!-- bite: 7efb65a5-170b-433b-9319-528dcc2b3636 -->

zod 4 has a built-in converter:

```ts
import { z } from "zod";
import { NewDishSchema } from "./src/menu/menu.schemas.ts";

console.log(JSON.stringify(z.toJSONSchema(NewDishSchema), null, 2));
```

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "properties": {
    "name": { "type": "string", "minLength": 1, "maxLength": 80,
              "description": "What the customer sees on the menu.", "examples": ["Jollof rice"] },
    "priceNaira": { "type": "integer", "exclusiveMinimum": 0, "maximum": 100000, "...": "..." },
    "portionsLeft": { "type": "integer", "minimum": 0, "maximum": 500, "...": "..." }
  },
  "required": ["name", "priceNaira", "portionsLeft"],
  "additionalProperties": false
}
```

Every rule you wrote for validation is there: the limits, the required fields, the descriptions. OpenAPI 3.1 uses exactly this flavour of JSON Schema, so it drops straight in.

One thing to know: some schemas look different going in and coming out. `ListMenuQuerySchema`'s `sort` goes in as text (`"priceNaira,-name"`) and comes out as a list. For docs about *requests*, we want the input side, and zod gives it with `{ io: "input" }`.

## Seeing where the docs come from
<!-- bite: d7f35822-8f5a-4605-9c79-6a40d9214409 -->

The whole path from schema to docs page. This lesson builds the first two boxes; part 2 builds the rest.

![Docs printed from the notebook: the zod schemas that validate requests carry .meta descriptions, z.toJSONSchema turns them into JSON Schema, buildOpenApi adds the hand-written summaries, errors and security, and Swagger UI draws the page at /docs](../../../images/ex-schema-to-docs.svg)

## The TypeScript in this lesson
<!-- bite: 28c87d96-fdc0-48c6-b69d-cbc0eb5889ff -->

1. **`.meta({ description, examples })`**: Attaches information to a schema for tools like docs generators. It never changes what passes or fails validation.
2. **`satisfies MenuVersion`**: Checks that the object fits the `MenuVersion` type, **without** losing the more exact types inside it. With `const menuV2: MenuVersion = ...`, TypeScript would forget that `presentDish` returns exactly a v2 dish. With `satisfies`, it checks and remembers.
3. **`(dish: Dish): z.infer<typeof DishV2Schema> => ({ ... })`**: An arrow function with its return type written after the brackets. TypeScript checks the object we build is exactly a v2 dish, no missing or extra fields.

## Your project so far
<!-- bite: 285b89fa-641d-4e37-a2fc-933aac9a9dd6 -->

```text
mama-put-api/
└── src/
    └── menu/
        ├── menu.schemas.ts       ← fields now carry .meta() descriptions and examples
        └── menu.versions.ts      ← DishV1Schema, DishV2Schema; presenters typed from them
```

Only the changed files are shown.

## Common mistakes
<!-- bite: 949c04bc-caab-498e-8954-395ab2f304f9 -->

1. **Docs written by hand, separate from the code.** They're right on the day you write them and wrong a month later. Generate the shapes.

## Check your understanding
<!-- bite: 0c917d9d-63d2-4c4b-b0ad-33a819f9eb1f -->

Try each one before you open the answer.

1. <!-- q: open id="91a03e0a" -->
   You add `spiceLevel` to `DishV2Schema` but forget to add it to the v2 presenter. What happens?

   <details><summary>Answer</summary>

   TypeScript refuses to compile: the presenter's return type is `z.infer<typeof DishV2Schema>`, which now requires `spiceLevel`. The mistake is caught before anything runs.

   </details>

2. <!-- q: mcq id="d94c7ed6" -->
   What does `.meta({ description, examples })` change about validation?

   - [x] Nothing; it only adds information for tools that read the schema
   - [ ] It makes the field required
   - [ ] It checks the value against the examples
   - [ ] It turns off stripping of unknown fields

   <details><summary>Answer</summary>

   It only attaches information for tools such as docs generators.

   </details>

3. <!-- q: mcq id="008023a3" -->
   Why write `const menuV2 = { ... } satisfies MenuVersion` instead of `const menuV2: MenuVersion = { ... }`?

   - [x] It checks the type but keeps the exact types inside the object
   - [ ] It's faster at run time
   - [ ] It allows extra fields
   - [ ] It skips type checking

   <details><summary>Answer</summary>

   `satisfies` checks the object fits `MenuVersion` without forgetting the exact types inside it, so TypeScript still knows `presentDish` returns exactly a v2 dish.

   </details>

4. <!-- q: gap id="018cb4c4" answers="JSON|json" -->
   OpenAPI 3.1 describes every body and parameter with ___ Schema, which zod 4 can write for us with `z.toJSONSchema`.

   <details><summary>Answer</summary>

   JSON Schema.

   </details>

5. <!-- q: open id="842a57be" -->
   Why are docs written by hand, separately from the code, so often wrong?

   <details><summary>Answer</summary>

   They're right on the day they're written. Then the code changes and nobody remembers to change the docs, so clients build on something that no longer exists. Generating the shapes from the schemas removes that gap.

   </details>

## Practice
<!-- bite: edf37d58-a817-4acb-ab69-8a8db77c4516 -->

1. Add `.meta()` descriptions and examples to `PlaceOrderSchema` (`dishId`, `quantity`).
2. Print `z.toJSONSchema(PlaceOrderSchema)` in a scratch file.

**Done when** the printed JSON Schema shows your descriptions, the `quantity` limits, and `"required": ["dishId", "quantity"]`.

## Before moving on
<!-- bite: 07d448c1-c8bf-4670-bdf2-c62dc678dbe6 -->

The schemas now carry their own descriptions, each version's dish has a response schema that types its presenter, and zod can print any schema as JSON Schema.

But that's still just pieces. The phone team needs one document with every route, and a page to read it on.

**Next:** [[backend/frameworks/express/03-designing-the-api-properly/024-api-docs-2|API Docs with OpenAPI 2: Building, Serving and Checking the Document]]. The document assembled from these pieces, Swagger UI for both versions, and three habits that keep it honest.

## Related
<!-- bite: 575a7feb-21b9-442a-94b7-b56e84f13a74 -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]]: what makes an API easy to document in the first place
- [[backend/frameworks/express/03-designing-the-api-properly/022-versioning-2|Previous: Versioning 2]]

## About this lesson
<!-- bite: ff113bf9-2c8f-49b5-94cc-20c699fb8719 -->

**Level:** Intermediate. Lesson 23, part 1 of 2 on API docs, in [[backend/frameworks/express/index|Express]]. Covers what OpenAPI and JSON Schema are, `.meta()` on zod schemas, response schemas that type the presenters, `satisfies`, and `z.toJSONSchema`. Split from the single "API Docs with OpenAPI" lesson on 2026-12-09.

