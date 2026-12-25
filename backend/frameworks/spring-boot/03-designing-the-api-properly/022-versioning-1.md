---
id: 3d97767e-58a5-417d-961f-10c79804ee7b
---

# Versioning 1: Breaking Changes and Presenters

**API versioning is how you change the shape of your API without breaking the apps that already use it: you keep the old version running for old clients, offer the new one beside it, and retire the old one on a date you announce.**

## Before you start
<!-- bite: 3f8d64a8-b918-478e-8ce2-e684bb951231 -->

You should have the list endpoints from [[backend/frameworks/spring-boot/03-designing-the-api-properly/019-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2]], answering in the `{ data, meta }` envelope.

After this lesson you will be able to:

1. Tell a breaking change from a safe one.
2. Name the four ways a client can say which version it wants, and what each costs.
3. Show one `Dish` two ways, with a typed presenter record per version over one shared service.

## What API versioning is
<!-- bite: 34664b48-d12c-4563-8bef-9f14f4a89a00 -->

The phone team wants prices in kobo, as `{ amount, currency }`. But last month's app, still on thousands of phones, reads `priceNaira`. So how do you change an API's shape without breaking the apps already using it? You have seen this from the other side every time an app said "please update to keep using this". Somewhere behind it, a backend was serving two versions while people moved over.

This is part 1 of 2. Here we decide when a new version is needed, choose how clients ask for one, and write the presenters that show each version. Part 2 runs v1 and v2 side by side and retires v1 properly.

## Where we stopped
<!-- bite: ccae6574-f2b9-4feb-85cf-e69f1a6e4715 -->

Indexes and Query Plans 2 ended with a happy problem. Paystack, which we use for payments in later lessons, counts money in **kobo** (₦1 = 100 kobo), and the phone app team wants prices like this:

```json
{ "price": { "amount": 150000, "currency": "NGN" } }
```

instead of today's:

```json
{ "priceNaira": 1500 }
```

It is a better shape. It can carry kobo, so ₦1,499.50 becomes possible, and the currency is written down instead of assumed. But thousands of customers still have last month's app on their phones, and that app reads `priceNaira`. People do not update apps quickly. Some never do. Ship the new shape on the same URL, and every one of those phones shows "₦undefined".

## Think of it like this
<!-- bite: 42a30450-dc8d-4e7c-9f66-cd38850171a5 -->

Mama Put prints a menu card. One day she changes the layout: prices move to the right, dishes are grouped differently. If she just swapped every card overnight, the regular customers who order by pointing at "the third thing on the left" would get the wrong food.

So she keeps the old cards on the left side of the counter and puts the new cards on the right. She tells everyone: "the old cards go away at the end of June". By July, everyone has moved over, and she throws the old cards away.

**Where the picture stops working.** Mama can see who is still using the old card. An API has to *measure* it, by logging which version each request used, or it will never know when it is safe to switch the old one off. Part 2 counts v1 callers from this subject's access-log lines.

## Terms used in versioning
<!-- bite: caa884ec-1d4c-4541-89da-415d63906da6 -->

1. **Breaking change**: This is a change that makes a correctly written old client stop working. Renaming `priceNaira` is breaking.
2. **Non-breaking change**: This is also called a **backward-compatible change**. It is a change old clients do not notice, like adding a new optional field.
3. **Version**: This is a named, frozen shape of the API. Inside one version, you only ever make non-breaking changes.
4. **Presenter**: This is a small translation at the edge that turns our internal data (a `Dish`) into one version's public shape. Different versions, different presenters, same data underneath.
5. **Tolerant reader**: This is a client that ignores fields it does not know about. Clients written this way make adding fields safe.

## Step 1: what counts as breaking
<!-- bite: a69582f6-b3d9-4a56-9c55-1b8795885fc5 -->

Before choosing *how* to version, know *when* you need to. Most changes do not need a new version at all.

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
5. Changing status codes, error codes, or the response envelope — clients depend on those too.
6. Changing what a filter or sort means.

A good habit: **add, don't change.** If you can give clients the new thing *next to* the old thing, you do not need a new version. Here we could add `price` alongside `priceNaira` in v1. Often that is the right call. We will do a real v2 anyway, because one day you will need it, and because v2 also lets new clients send kobo when they *create* dishes.

## Step 2: the four ways to say which version
<!-- bite: 88ca78cc-82c8-4dcf-8d05-db819058ed4c -->

| Way | Looks like | Good | Costs |
|---|---|---|---|
| **In the path** | `GET /v2/menu` | obvious, easy to test in a browser or `curl`, easy to route, cache and log | the URL changes; some say a version is not part of a resource's identity |
| **In a header** | `Api-Version: 2` | URLs stay clean | invisible in a browser, easy to forget; caches must be told it matters (`Vary`) |
| **By media type** | `Accept: application/vnd.mamaput.v2+json` | the most "correct" by HTTP's rules: same resource, different representation | awkward to type and test; few people know it |
| **By query parameter** | `GET /menu?api-version=2` | easy to add to any URL | mixes versioning with filters; easy to drop by accident |

There is a fifth style worth knowing: **dated versions**, like Stripe's `Stripe-Version: 2026-11-01`. Every breaking change gets a date, and each client is pinned to the date it signed up. It is powerful and a lot of work, best for big public APIs.

## Step 3: choosing the path
<!-- bite: 94e03911-fe27-444b-a09d-5564ab3788d7 -->

For Mama Put we choose **the path**. You can see it in every line of the log, test it with a plain `curl`, and caches can't mix the versions up. In Spring, that means **one controller class per version**: `MenuV1Controller` at `/v1/menu`, `MenuV2Controller` at `/v2/menu`, and the old `MenuController` still at `/menu` for last month's app. All three are thin, and all three call the same `MenuService`.

Two other ways, and why we don't use them:

1. **One controller at `/{version}/menu`, with an `if` inside.** Every method would have to ask which version it's in, and one class would hold both shapes.
2. **Spring's own API versioning.** Since Spring 7, a mapping can carry a version, as in `@GetMapping(path = "/menu", version = "2")`, and Spring picks the method from a header, a query parameter, the media type or the path. It's worth knowing for a big API. We do it by hand here, because two controllers are easy to follow and you'll see how each way really works.

Orders stay as they are. Their shape doesn't change between v1 and v2, so one `OrdersController` keeps serving `/orders`.

## Step 4: one service, two presenters
<!-- bite: 3c0c3ee1-44a5-4149-b26a-9052c9042763 -->

Here is the key idea: **versions differ at the edge, not inside.** v1 and v2 share the same `MenuService`, the same rules, the same repository and the same database. Only two things change per version: how a `Dish` is **shown** (the presenter) and how a request body is **read** (the input record).

Each presenter is a small record, one per version, with a static `of(Dish)` method. We could fill a map instead, like `pick` did, and the JSON would look the same. But a record *lists* its fields. Java checks that you filled them all, and in two lessons' time a tool will read that list and write our documentation from it. First the money shape, `menu/Money.java`, then the two views:

```java
package com.mamaput.mamaput.menu;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;

public record Money(
        @Min(1) @Max(10_000_000) int amount,
        @NotNull @Pattern(regexp = "NGN") String currency) {
}
```

```java
package com.mamaput.mamaput.menu;

public record DishV1View(
        long id, String name, int priceNaira, boolean available, int portionsLeft) {

    public static DishV1View of(Dish dish) {
        return new DishV1View(dish.id(), dish.name(), dish.priceNaira(),
                dish.available(), dish.portionsLeft());
    }
}
```

```java
package com.mamaput.mamaput.menu;

public record DishV2View(
        long id, String name, Money price, boolean available, int portionsLeft) {

    public static DishV2View of(Dish dish) {
        return new DishV2View(dish.id(), dish.name(),
                new Money(dish.priceNaira() * 100, "NGN"),
                dish.available(), dish.portionsLeft());
    }
}
```

The limits on `Money` are for input, when someone creates a dish. `amount` stops at 10,000,000 kobo because `NewDish` stops at 100,000 naira. Everything is a whole number, so `1500 * 100` is exactly `150000`.

The input side, `menu/NewDishV2.java`, reads v2's shape and translates it into the same `NewDish` the service has always taken:

```java
package com.mamaput.mamaput.menu;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

@JsonIgnoreProperties(ignoreUnknown = true)
public record NewDishV2(
        @NotBlank @Size(max = 80) String name,
        @NotNull @Valid Money price,
        @Min(0) @Max(500) int portionsLeft) {

    public NewDish toNewDish() {
        if (price.amount() % 100 != 0) {
            throw new BadDishException("Amount is in kobo; whole naira only for now");
        }
        return new NewDish(name, price.amount() / 100, portionsLeft);
    }
}
```

The `@NotNull` on `price` matters: without it, a body with no `price` would reach `toNewDish` and crash with a `NullPointerException`, a 500. The refusal gets its own file, `menu/BadDishException.java`:

```java
package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadDishException extends ApiException {

    public BadDishException(String message) {
        super(ErrorKind.INVALID, "invalid-request", message);
    }
}
```

The service never learns that v2 exists. That is the whole trick: each version is a translator at the edge — a view record on the way out, an input record that converts on the way in.

Notice the limit in `toNewDish`. Our database still stores whole naira, so v2 can *show* kobo but only *accept* whole naira for now. The real fix is to store kobo, and part 2's Practice tries that. Changing the API first and the storage later is a normal, safe order.

## Seeing one dish, two ways
<!-- bite: 9ddbf528-593e-474c-8c9a-cc9e07bb4a20 -->

Here is jollof rice at ₦1,500 going out through both presenters.

![One service, two presenters: the same Dish record from MenuService is shown by v1 as priceNaira 1500 for the old app and by v2 as price amount 150000 with currency NGN for the new app, with versions differing only at the edge.](../../../images/sb4-presenters.svg)

## The Java in this lesson
<!-- bite: eef1bde4-78a4-4c2f-a628-228483e54807 -->

1. **A record per view, with a static `of` factory**: Add a field to the record, and `of` won't compile until you fill it.
2. **`@Valid` on a nested record component**: Without it, Java would check `NewDishV2`'s own rules and ignore the ones inside `Money`.
3. **Integer kobo arithmetic**: `priceNaira * 100` and `amount / 100` are exact for whole naira. The `% 100` check in `toNewDish` makes sure nothing is lost in the division.

## Your project so far
<!-- bite: fb46eb1d-b04d-488e-84db-b72f7e5a22c7 -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/menu/
    ├── Money.java               ← NEW: (amount, currency) shared by v2 view and input
    ├── DishV1View.java          ← NEW: v1 presenter record, of(Dish)
    ├── DishV2View.java          ← NEW: v2 presenter record, of(Dish)
    ├── NewDishV2.java           ← NEW: v2 create body, toNewDish() translation
    └── BadDishException.java    ← NEW: INVALID invalid-request (whole-naira refusal)
```

Only the new files are shown. No route uses them yet; part 2 gives each version its own controller.

## Common mistakes
<!-- bite: 928d226b-3042-43e8-83e7-212e89f25e06 -->

1. **Versioning for every change.** Adding a field is not breaking. Save new versions for real breaks, and prefer "add, don't change".
2. **Copying the whole app per version.** Two copies of every service means every bug fix twice. Versions differ at the edge: presenters and input records.
3. **Changing the meaning of a field without renaming it.** `price` silently switching from naira to kobo makes every old client charge 100 times too much. Change the name, or change the version.
4. **Presenting into maps when the docs generator needs types.** The JSON looks right, but the documentation only says "an object". A record lists its fields for everyone.

## Check your understanding
<!-- bite: b9656b1f-d459-452f-98ae-df6da40d6ba7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0e8efa4997f7" -->
   Which of these changes needs a new version? Choose all that apply.

   - [x] Making `portionsLeft` required when creating a dish
   - [x] Changing the error code `dish-unavailable` to `dish-finished`
   - [ ] Adding an optional `description` to dishes
   - [ ] Adding a new route, `GET /menu/specials`

   <details><summary>Answer</summary>

   Making an optional field required breaks old clients that do not send it; changing an error code breaks any client checking for the old one. The other two are additions old clients do not notice.

   </details>

2. <!-- q: open id="06f3b196a4bf" -->
   Why does `MenuService` know nothing about v1 and v2?

   <details><summary>Answer</summary>

   Versions only change how data is shown and read at the edge. The rules (what a dish is, who can order what) are the same in every version, so they live once, in the service. Two copies would mean every bug fixed twice.

   </details>

3. <!-- q: exact id="635657f38e6c" answer="125000" accept="125,000" -->
   A dish costs ₦1,250. v2 shows prices in kobo (₦1 = 100 kobo). What is `price.amount` in the v2 response?

   <details><summary>Answer</summary>

   1,250 × 100 = 125000 — integer multiplication, exact.

   </details>

4. <!-- q: mcq id="ebb256999276" -->
   `price` silently changes from naira to kobo but keeps its name. What do old clients do?

   - [x] Show and charge prices 100 times too high, with no error
   - [ ] Crash with "field not found"
   - [ ] Get a 400 from the API
   - [ ] Keep working, because the name did not change

   <details><summary>Answer</summary>

   Nothing *looks* broken, which is what makes it the most dangerous change: every old client now reads a number 100 times too big.

   </details>

5. <!-- q: gap id="0fe95c036466" answers="reader" -->
   A client written to ignore fields it does not recognise is called a tolerant ___. It is what makes adding fields safe.

   <details><summary>Answer</summary>

   A tolerant reader.

   </details>

6. <!-- q: mcq id="9ca4f7f80c64" -->
   Why did this lesson choose typed view records over map presenters?

   - [x] A record lists its fields, so Java checks them and the documentation tool can read them
   - [ ] Records serialise faster than maps
   - [ ] Jackson cannot serialise maps
   - [ ] Maps cannot hold nested money objects

   <details><summary>Answer</summary>

   The JSON would be the same either way. But a map doesn't say which fields it holds, so neither Java nor the documentation tool can help you.

   </details>

## Practice
<!-- bite: 88d5b6dc-2c81-4446-92fc-b8af533c9b0c -->

1. Classify each change as breaking or safe, and write one line why: (a) `limit`'s maximum goes from 100 to 50; (b) a new optional `spiceLevel` field on dishes; (c) `GET /orders` starts returning newest first instead of oldest first; (d) names may now be up to 120 characters instead of 80.
2. In a small `main` method, pass one dish through `DishV1View.of` and `DishV2View.of` and print both records.

**Done when** you have marked (a) and (c) breaking and (b) and (d) safe, and the two printed shapes match the picture above for your dish.

## Before moving on
<!-- bite: 9b14dc42-f6c2-4fa6-9881-558d702999c6 -->

You can tell when a change breaks clients, you know the four ways to ask for a version, we chose the path, and one `Dish` can now be shown two ways.

But nothing serves v2 yet, and nothing tells v1's users it is going away.

**Next:** [[backend/frameworks/spring-boot/03-designing-the-api-properly/023-versioning-2|Versioning 2: Running Two Versions and Retiring One]]. A controller per version, the header way, and deprecating v1 with headers, a sunset date and a 410.

## Related
<!-- bite: 438da991-6183-4781-a1f0-cd27720cacd5 -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]]: designing an API that needs fewer versions
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/021-indexes-and-query-plans-2|Previous: Indexes and Query Plans 2]]

## About this lesson
<!-- bite: 85857d1f-0903-47a4-8305-61987bc70a75 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. This lesson's five files were compiled and the app still answered as before. [[backend/frameworks/spring-boot/03-designing-the-api-properly/023-versioning-2|Lesson 023]] puts them to work: there, jollof showed as `1500` in v1 and `150000` kobo in v2, and v2 refused 90,050 kobo, another currency, and a missing price, each with a 400. Not run: the practice tasks, and Spring's own API versioning.
- **Level:** Intermediate. Part 1 of 2 on versioning, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers breaking versus non-breaking changes, path, header, media-type, query and dated versioning, one controller per version, and typed presenter records per version over one shared service.
