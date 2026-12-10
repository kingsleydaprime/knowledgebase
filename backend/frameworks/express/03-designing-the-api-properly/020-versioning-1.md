---
id: a466f0aa-cc69-4949-bd65-2594530644bc
---

# Versioning 1: Breaking Changes and Presenters

The phone team wants prices in kobo, as `{ amount, currency }`. But last month's app, still on thousands of phones, reads `priceNaira`. So how do you change an API's shape without breaking the apps already using it?

## Before you start
<!-- bite: dc4ad1f7-34e8-426b-9c09-8514f9c192b7 -->

You should have the list endpoints from [[backend/frameworks/express/03-designing-the-api-properly/017-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2]], answering in the `{ data, meta }` shape.

After this lesson you will be able to:

1. Tell a breaking change from a safe one.
2. Name the four ways a client can say which version it wants, and what each costs.
3. Show one `Dish` two ways, with a presenter per version over one shared service.

## What API versioning is
<!-- bite: e98a5755-cfd9-46ba-8a11-76256677ee65 -->

**API versioning is how you change the shape of your API without breaking the apps that already use it: you keep the old version running for old clients, offer the new one beside it, and retire the old one on a date you announce.** You've seen this from the other side every time an app said "please update to keep using this". Somewhere behind it, a backend was serving two versions while people moved over.

This is part 1 of 2. Here we decide when a new version is needed, choose how clients ask for one, and write the presenters that show each version. Part 2 runs v1 and v2 side by side and retires v1 properly.

## Where we stopped
<!-- bite: 0ea710b0-c25e-4264-b407-07717b5f2312 -->

Pagination, Filtering, Searching, Sorting and Field Selection 2 ended with a happy problem. Paystack, which we use for payments in [[backend/frameworks/express/05-what-real-products-need/035-payments-and-webhooks-1|Payments and Webhooks 1]], counts money in **kobo** (₦1 = 100 kobo), and the phone app team wants prices like this:

```json
{ "price": { "amount": 150000, "currency": "NGN" } }
```

instead of today's:

```json
{ "priceNaira": 1500 }
```

It's a better shape. It can carry kobo, so ₦1,499.50 becomes possible, and the currency is written down instead of assumed. But thousands of customers still have last month's app on their phones, and that app reads `priceNaira`. People don't update apps quickly. Some never do. Ship the new shape on the same URL, and every one of those phones shows "₦undefined".

## Think of it like this
<!-- bite: 4c2f0eb7-a19e-4d17-99f0-0bb46531733e -->

Mama Put prints a menu card. One day she changes the layout: prices move to the right, dishes are grouped differently. If she just swapped every card overnight, the regular customers who order by pointing at "the third thing on the left" would get the wrong food.

So she keeps the old cards on the left side of the counter and puts the new cards on the right. She tells everyone: "the old cards go away at the end of June". By July, everyone has moved over, and she throws the old cards away.

**Where the picture stops working.** Mama can see who's still using the old card. An API has to *measure* it, by logging which version each request used, or it will never know when it's safe to switch the old one off.

## Terms used in versioning
<!-- bite: beaab3aa-3c07-4a9c-a76a-05d4c0dd4803 -->

1. **Breaking change**: This is a change that makes a correctly written old client stop working. Renaming `priceNaira` is breaking.
2. **Non-breaking change**: This is also called a **backward-compatible change**. It's a change old clients don't notice, like adding a new optional field.
3. **Version**: This is a named, frozen shape of the API. Inside one version, you only ever make non-breaking changes.
4. **Presenter**: This is a small function that turns our internal data (a `Dish`) into one version's public shape. Different versions, different presenters, same data underneath.
5. **Tolerant reader**: This is a client that ignores fields it doesn't know about. Clients written this way make adding fields safe.

## Step 1: what counts as breaking
<!-- bite: 978c79cc-335b-4e01-b89b-4681c46366ec -->

Before choosing *how* to version, know *when* you need to. Most changes don't need a new version at all.

**Safe, in the same version:**

1. Adding a new endpoint, like `GET /menu/specials`.
2. Adding a new **optional** field to a response, like `description`. (Tolerant readers ignore it.)
3. Adding a new **optional** query parameter or body field.
4. Making a validation rule looser, like allowing names up to 120 characters instead of 80.

**Breaking, needs a new version:**

1. Removing or renaming a field (`priceNaira` → `price`).
2. Changing a field's type or meaning (`price` in naira → `price` in kobo, even with the same name, and that one is the most dangerous, because nothing *looks* broken).
3. Making an optional input field required.
4. Making validation stricter, like names now at most 40 characters.
5. Changing status codes, error codes, or the response envelope.
6. Changing what a filter or sort means.

A good habit: **add, don't change.** If you can give clients the new thing *next to* the old thing, you don't need a new version. Here we could add `price` alongside `priceNaira` in v1. Often that's the right call. We'll do a real v2 anyway, because one day you'll need it, and because v2 also lets new clients send kobo when they *create* dishes.

## Step 2: the four ways to say which version
<!-- bite: 733453d1-3fe8-4faa-b311-366239f33f95 -->

| Way | Looks like | Good | Costs |
|---|---|---|---|
| **In the path** | `GET /v2/menu` | obvious, easy to test in a browser or `curl`, easy to route, cache and log | the URL changes; some say a version isn't part of a resource's identity |
| **In a header** | `Api-Version: 2` | URLs stay clean | invisible in a browser, easy to forget; caches must be told it matters (`Vary`) |
| **By media type** | `Accept: application/vnd.mamaput.v2+json` | the most "correct" by HTTP's rules: same resource, different representation | awkward to type and test; few people know it |
| **By query parameter** | `GET /menu?api-version=2` | easy to add to any URL | mixes versioning with filters; easy to drop by accident |

There's a fifth style worth knowing: **dated versions**, like Stripe's `Stripe-Version: 2026-11-01`. Every breaking change gets a date, and each client is pinned to the date it signed up. It's powerful and a lot of work, best for big public APIs.

For Mama Put we choose **the path** for the main API. It's what most public APIs do, and anyone can see the version in a log line or a browser bar. But all four ride on the same idea underneath, so we'll build the header way too, and you'll see it's a small difference.

## Step 3: one service, two presenters
<!-- bite: 63673935-903f-45bb-9800-ea88c5f4c85f -->

Here's the key idea: **versions differ at the edge, not inside.** v1 and v2 share the same `menuService`, the same rules, the same repository and the same database. Only two things change per version:

1. How a `Dish` is **shown** (the presenter).
2. How a request body is **read** (the input schema).

`src/menu/menu.versions.ts`:

```ts
import { z } from "zod";
import type { Dish } from "./menu.types.ts";
import type { NewDish } from "./menu.schemas.ts";
import { NewDishSchema } from "./menu.schemas.ts";

export type MenuVersion = {
  presentDish(dish: Dish): Record<string, unknown>;
  NewDishBody: z.ZodType<NewDish>;
};

export const menuV1: MenuVersion = {
  presentDish: (dish) => ({
    id: dish.id,
    name: dish.name,
    priceNaira: dish.priceNaira,
    available: dish.available,
    portionsLeft: dish.portionsLeft,
  }),
  NewDishBody: NewDishSchema,
};

const MoneySchema = z.object({
  amount: z.number().int().positive().multipleOf(100, "Amount is in kobo; whole naira only for now"),
  currency: z.literal("NGN"),
});

export const menuV2: MenuVersion = {
  presentDish: (dish) => ({
    id: dish.id,
    name: dish.name,
    price: { amount: dish.priceNaira * 100, currency: "NGN" },
    available: dish.available,
    portionsLeft: dish.portionsLeft,
  }),
  NewDishBody: z
    .object({
      name: z.string().trim().min(1).max(80),
      price: MoneySchema,
      portionsLeft: z.number().int().min(0).max(500),
    })
    .transform((body) => ({
      name: body.name,
      priceNaira: body.price.amount / 100,
      portionsLeft: body.portionsLeft,
    })),
};
```

Look at v2's `NewDishBody`. It reads the v2 shape from the client, then **transforms** it into the same `NewDish` the service has always taken. The service never learns that v2 exists. That's the whole trick: each version is a translator at the door.

(Notice the honest limit in `multipleOf(100)`. Our database still stores whole naira, so v2 can *show* kobo but only *accept* whole naira for now. The real fix is a migration that stores kobo, `price_kobo`, and after it both presenters read from that. That's the practice task. Versioning the API first, and the storage second, is a normal and safe order.)

## Seeing one dish, two ways
<!-- bite: c9835107-806f-44d5-b565-1386d6378ae3 -->

Here is jollof rice at ₦1,500 going out through both presenters.

![One service, two presenters: the same Dish from menuService is shown by v1 as priceNaira 1500 for last month's app and by v2 as price amount 150000 kobo with currency NGN for the new app](../../../images/ex-presenters.svg)

## The TypeScript in this lesson
<!-- bite: 0ce21f22-5776-494e-9d7c-0b8d208578b1 -->

1. **`z.ZodType<NewDish>`**: The type of "any zod schema whose *output* is a `NewDish`". v1's plain schema qualifies, and so does v2's schema with a `transform` at the end, because what comes out is a `NewDish`. That's how two very different input shapes can share one field in `MenuVersion`.
2. **`const menuV1: MenuVersion = { ... }`**: Writing the type after the name makes TypeScript check the object has everything `MenuVersion` needs, and nothing of the wrong type.
3. **`Record<string, unknown>`**: "an object with any text keys and values we won't make promises about". The presenter's output is just JSON to send, so this is honest.
4. **`z.literal("NGN")`**: A schema that accepts exactly that one value and nothing else.

## Your project so far
<!-- bite: 5a7a1fec-77c3-4bf7-adf1-3e10314a3c89 -->

```text
mama-put-api/
└── src/
    └── menu/
        └── menu.versions.ts      ← NEW: MenuVersion, menuV1, menuV2 (presenters and input schemas)
```

Only the new file is shown. No route uses it yet; part 2 gives each version its own router.

## Common mistakes
<!-- bite: 1220f6f5-ed43-4e30-bfa5-bf57d455872d -->

1. **Versioning for every change.** Adding a field isn't breaking. Save new versions for real breaks, and prefer "add, don't change".
2. **Copying the whole app per version.** Two copies of every service means every bug fix twice. Versions differ at the edge: presenters and input schemas.
3. **Changing the meaning of a field without renaming it.** `price` silently switching from naira to kobo makes every old client charge 100 times too much. Change the name, or change the version.

## Check your understanding
<!-- bite: a5ee638c-194e-493d-95f7-52b1a5dde4e5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d2960585" -->
   Which of these changes needs a new version? Choose all that apply.

   - [x] Making `portionsLeft` required when creating a dish
   - [x] Changing the error code `dish-unavailable` to `dish-finished`
   - [ ] Adding an optional `description` to dishes
   - [ ] Adding a new route, `GET /menu/specials`

   <details><summary>Answer</summary>

   Making an optional field required breaks old clients that don't send it; changing an error code breaks any client checking for the old one. The other two are additions old clients don't notice.

   </details>

2. <!-- q: open id="e9af0b51" -->
   Why does `menuService` know nothing about v1 and v2?

   <details><summary>Answer</summary>

   Versions only change how data is shown and read at the edge. The rules (what a dish is, who can order what) are the same in every version, so they live once, in the service. Two copies would mean every bug fixed twice.

   </details>

3. <!-- q: exact id="694e7fca" answer="125000" accept="125,000" -->
   A dish costs ₦1,250. v2 shows prices in kobo (₦1 = 100 kobo). What is `price.amount` in the v2 response?

   <details><summary>Answer</summary>

   1,250 × 100 = 125000.

   </details>

4. <!-- q: mcq id="4c0a6d19" -->
   `price` silently changes from naira to kobo but keeps its name. What do old clients do?

   - [x] Show and charge prices 100 times too high, with no error
   - [ ] Crash with "field not found"
   - [ ] Get a 400 from the API
   - [ ] Keep working, because the name didn't change

   <details><summary>Answer</summary>

   Nothing *looks* broken, which is what makes it the most dangerous change: every old client now reads a number 100 times too big.

   </details>

5. <!-- q: gap id="460b52b1" answers="reader" -->
   A client written to ignore fields it doesn't recognise is called a tolerant ___. It's what makes adding fields safe.

   <details><summary>Answer</summary>

   A tolerant reader.

   </details>

## Practice
<!-- bite: 38a8cfc9-4c0c-4b86-bacf-10c0bed8b4a6 -->

1. Classify each change as breaking or safe, and write one line why: (a) `limit`\'s maximum goes from 100 to 50; (b) a new optional `spiceLevel` field on dishes; (c) `GET /orders` starts returning newest first instead of oldest first; (d) names may now be up to 120 characters instead of 80.
2. In a scratch file, pass one dish to `menuV1.presentDish` and `menuV2.presentDish` and print both.

**Done when** you've marked (a) and (c) breaking and (b) and (d) safe, and the two printed shapes match the picture above for your dish.

## Before moving on
<!-- bite: b2c9bcf4-57fd-41c1-b6b5-742fd1799289 -->

You can tell when a change breaks clients, you know the four ways to ask for a version, and one `Dish` can now be shown two ways.

But nothing serves v2 yet, and nothing tells v1's users it's going away.

**Next:** [[backend/frameworks/express/03-designing-the-api-properly/021-versioning-2|Versioning 2: Running Two Versions and Retiring One]]. A router per version, the header way, and deprecating v1 with headers, a sunset date and a 410.

## Related
<!-- bite: 3f52570b-0809-4c8b-b476-b365d3c20306 -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]]: designing an API that needs fewer versions
- [[backend/frameworks/express/03-designing-the-api-properly/019-indexes-and-query-plans-2|Previous: Indexes and Query Plans 2]]

## About this lesson
<!-- bite: af961de5-3697-4596-bc3a-6290aa5145c7 -->

**Level:** Intermediate. Lesson 20, part 1 of 2 on versioning, in [[backend/frameworks/express/index|Express]]. Covers breaking versus non-breaking changes, path, header, media-type, query and dated versioning, and presenters and input schemas per version over one shared service. Split from the single "Versioning" lesson on 2026-12-09.

