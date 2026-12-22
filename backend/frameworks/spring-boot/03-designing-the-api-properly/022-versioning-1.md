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
2. Name the four ways a client can say which version it wants, and what each costs — and choose Spring's mechanism out loud.
3. Show one `Dish` two ways, with a typed presenter record per version over one shared service.

## What API versioning is
<!-- bite: 34664b48-d12c-4563-8bef-9f14f4a89a00 -->

The phone team wants prices in kobo, as `{ amount, currency }`. But last month's app, still on thousands of phones, reads `priceNaira`. So how do you change an API's shape without breaking the apps already using it? You have seen this from the other side every time an app said "please update to keep using this". Somewhere behind it, a backend was serving two versions while people moved over.

This is part 1 of 2. Here we decide when a new version is needed, choose how clients ask for one (in Spring's idiom, with the operation-count consequence stated for the documentation lessons), and write the presenters that show each version. Part 2 runs v1 and v2 side by side and retires v1 properly.

## Where we stopped
<!-- bite: ccae6574-f2b9-4feb-85cf-e69f1a6e4715 -->

Indexes and Query Plans 2 ended with a happy problem. Paystack, which we use for payments in a later arc, counts money in **kobo** (₦1 = 100 kobo), and the phone app team wants prices like this:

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
5. Changing status codes, error codes, or the response envelope — Errors and Structured Responses 2's whole table is a client contract.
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

## Step 3: choosing the mechanism, out loud — and what it does to the count
<!-- bite: 94e03911-fe27-444b-a09d-5564ab3788d7 -->

For Mama Put we choose **the path**, as the sibling subjects do — and in Spring the choice has a concrete spelling this lesson pins now, because the documentation lessons will count operations from it:

1. **One controller class per mount.** `MenuController` keeps serving the legacy `/menu` paths as the v1 alias, and part 2 adds `MenuV1Controller` at `/v1/menu` and `MenuV2Controller` at `/v2/menu` — three thin classes over the one `MenuService`, each presenting through its own view records. Named and rejected: *one* controller whose mapping carries a version path variable (`/{version}/menu`) with a switch inside — the version would arrive as data, every handler would branch, `Location` headers and per-version field lists would tangle into one class, and the documentation would describe a variable segment where clients need to see the two literal mounts. Also rejected: copying the service or repository per version (every bug fixed twice).
2. **Not Spring's mapping-version attribute.** Recent Spring MVC offers version-aware mappings chosen by header, query parameter or media type. Named here so you know it exists; not chosen, because this subject's canon is the path — visible in every access-log line this app already prints (`GET /v1/menu/1 -> 200` from `LogRequestsFilter`, which part 2 counts to retire v1), testable with a bare `curl`, and needing no `Vary` education for caches. Whether that attribute's resolvers and its documentation interplay behave as they appear to is on this batch's live-check list; the path choice needs no such faith.
3. **Orders are not versioned in this arc.** Their shape does not break between v1 and v2 (the sibling Flask subject made the same cut, where Express mounted orders under both prefixes; stated so the divergence is a choice you can disagree with knowingly). One `OrdersController` keeps serving `/orders`.

**The counting consequence, pinned for API Docs 2:** springdoc-openapi (next lessons) enumerates *operations* — one method on one path. Three menu mounts times the menu's eight operations, plus orders' six, is the pin: **8 × 3 + 6 = 30**. Had we chosen one variable-segment controller, the same pin would read 8 + 6 = 14 with the versions hidden inside one path pattern — a number that describes neither mount. The derivation is printed in full in API Docs 2 and verified by counting this subject's own mappings; it is not borrowed from any sibling's count, FastAPI's included.

## Step 4: one service, two presenters — as typed records
<!-- bite: 3c0c3ee1-44a5-4149-b26a-9052c9042763 -->

Here is the key idea: **versions differ at the edge, not inside.** v1 and v2 share the same `MenuService`, the same rules, the same repository and the same database. Only two things change per version: how a `Dish` is **shown** (the presenter) and how a request body is **read** (the input record).

The presenter mechanism, chosen aloud for Spring: a **typed view record per version**, with a static `of(Dish)` factory. The rejected alternative is presenting into `LinkedHashMap`s, Listing 1's `pick()` style — workable, and the JSON would look the same, but then no type anywhere lists v2's fields: the documentation generator of the next lessons reads *types*, so a map presenter would be documented as a generic object, and a renamed field would drift silently. A record's component list *is* the field list — Jackson serialises it (Errors and Structured Responses 2 established records as JSON), the compiler checks the factory fills every component, and the docs lessons get a shape to describe. `menu/DishV1View.java` and `menu/DishV2View.java`, with the money shape shared as its own record in `menu/Money.java`:

```java
package com.mamaput.mamaput.menu;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.Pattern;

public record Money(
        @Min(1) @Max(10_000_000) int amount,
        @Pattern(regexp = "NGN") String currency) {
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

The bounds on `Money` are input bounds (the door for creating dishes, below); on the way out they describe a shape we ourselves produce. `amount` at most 10,000,000 because price itself tops out at 100,000 naira in `NewDish` — times 100, in integer arithmetic (`priceNaira` is an `int`, and `1500 * 100 = 150000` exactly; no floating point ever touches money here).

The input side, `menu/NewDishV2.java`, reads v2's shape and translates it into the same `NewDish` the service has always taken:

```java
package com.mamaput.mamaput.menu;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

@JsonIgnoreProperties(ignoreUnknown = true)
public record NewDishV2(
        @NotBlank @Size(max = 80) String name,
        @Valid Money price,
        @Min(0) @Max(500) int portionsLeft) {

    public NewDish toNewDish() {
        if (price.amount() % 100 != 0) {
            throw new BadDishException("Amount is in kobo; whole naira only for now");
        }
        return new NewDish(name, price.amount() / 100, portionsLeft);
    }
}

class BadDishException extends ApiException {

    BadDishException(String message) {
        super(ErrorKind.INVALID, "invalid-request", message);
    }
}
```

(`BadDishException` lives in its own file `menu/BadDishException.java` in the project, printed here with its only caller to save a second code block — same shape as `BadListQueryException` from Listing 1, door vocabulary and all.) The service never learns that v2 exists. That is the whole trick: each version is a translator at the edge — a view record on the way out, an input record that converts on the way in.

(Notice the honest limit in `toNewDish`. Our database still stores whole naira, so v2 can *show* kobo but only *accept* whole naira for now. The real fix is a migration that stores kobo and after it both presenters read from kobo. That is part 2's Practice. Versioning the API first, and the storage second, is a normal and safe order.)

## Seeing one dish, two ways
<!-- bite: 9ddbf528-593e-474c-8c9a-cc9e07bb4a20 -->

Here is jollof rice at ₦1,500 going out through both presenters.

![One service, two presenters: the same Dish record from MenuService is shown by v1 as priceNaira 1500 for the old app and by v2 as price amount 150000 with currency NGN for the new app, with versions differing only at the edge.](../../../images/sb4-presenters.svg)

## The Java in this lesson
<!-- bite: eef1bde4-78a4-4c2f-a628-228483e54807 -->

1. **A record per view, with a static `of` factory**: The component list is the contract, checked by the compiler — add a component and every `of` factory fails to compile until it supplies the new field. `ListMenuQuery.of` from Listing 1 is the same pattern at the door.
2. **`@Valid` on a nested record component**: Cascades validation into `Money`, so the amount bounds and the `NGN` pattern are checked as part of the same `400 invalid-request` door as the outer record's rules.
3. **Integer kobo arithmetic**: `priceNaira * 100` and `amount / 100` are exact for whole naira. The `% 100` refusal in `toNewDish` is what keeps the division honest until storage moves to kobo.
4. **A package-private exception beside its record**: `BadDishException` needs no public API — its only caller is `NewDishV2` in the same package, and the advice door cares only that it extends `ApiException` with the `INVALID` kind.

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
4. **Presenting into maps when the docs generator needs types.** The JSON looks right today and the generated document describes a generic object tomorrow. Typed view records keep presenter, compiler and documentation describing the same shape.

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

   - [x] The component list is compiler-checked and is the shape the documentation generator reads — a map would be documented as a generic object and could drift silently
   - [ ] Records serialise faster than maps
   - [ ] Jackson cannot serialise maps
   - [ ] Maps cannot hold nested money objects

   <details><summary>Answer</summary>

   One declaration serves as presenter type, compiler-checked field list and documentation input. A map presenter produces identical JSON today and an undescribed object in the generated document tomorrow.

   </details>

## Practice
<!-- bite: 88d5b6dc-2c81-4446-92fc-b8af533c9b0c -->

1. Classify each change as breaking or safe, and write one line why: (a) `limit`'s maximum goes from 100 to 50; (b) a new optional `spiceLevel` field on dishes; (c) `GET /orders` starts returning newest first instead of oldest first; (d) names may now be up to 120 characters instead of 80.
2. In a scratch main, pass one dish through `DishV1View.of` and `DishV2View.of` and print both records.

**Done when** you have marked (a) and (c) breaking and (b) and (d) safe, and the two printed shapes match the picture above for your dish.

## Before moving on
<!-- bite: 9b14dc42-f6c2-4fa6-9881-558d702999c6 -->

You can tell when a change breaks clients, you know the four ways to ask for a version, this subject's mechanism is chosen and its counting consequence pinned, and one `Dish` can now be shown two ways.

But nothing serves v2 yet, and nothing tells v1's users it is going away.

**Next:** [[backend/frameworks/spring-boot/03-designing-the-api-properly/023-versioning-2|Versioning 2: Running Two Versions and Retiring One]]. A controller per version, the header way, and deprecating v1 with headers, a sunset date and a 410.

## Related
<!-- bite: 438da991-6183-4781-a1f0-cd27720cacd5 -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]]: designing an API that needs fewer versions
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/021-indexes-and-query-plans-2|Previous: Indexes and Query Plans 2]]

## About this lesson
<!-- bite: 85857d1f-0903-47a4-8305-61987bc70a75 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/03-designing-the-api-properly/021-versioning-1|Versioning 1: Breaking Changes and Presenters]]. Written from that lesson in Spring idiom (typed view records with static factories where the siblings present into maps or functions — chosen aloud for the compiler check and the documentation shape — separate controller classes per mount where Boot's scan makes that the natural spelling, orders left unversioned as in Flask), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21 as the full tree of this lesson's end state, and the presenter and conversion arithmetic was executed in a scratch harness (1500 × 100 = 150000, whole-naira refusal and division) — Spring's mapping-version resolvers and their documentation interplay are named-not-chosen and on this batch's live-check list, as is every HTTP answer. Lessons pin `postgres:17`.
- **Level:** Intermediate. Lesson 22, part 1 of 2 on versioning, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers breaking versus non-breaking changes, path, header, media-type, query and dated versioning, the Spring mechanism chosen aloud with its operation-count consequence pinned at 30, and typed presenter records per version over one shared service.
