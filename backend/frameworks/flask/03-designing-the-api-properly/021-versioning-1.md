---
id: 7f7bcd3f-117e-4a26-a5c6-4c3e18b48271
---

# Versioning 1: Breaking Changes and Presenters

**API versioning is how you change the shape of your API without breaking the apps that already use it: you keep the old version running for old clients, offer the new one beside it, and retire the old one on a date you announce.**

## Before you start
<!-- bite: c5d38eff-78e6-461c-8655-6758f4e63148 -->

You should have the list endpoints from [[backend/frameworks/flask/03-designing-the-api-properly/018-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2]], answering in the `{ data, meta }` shape, with dishes as dicts produced by the repositories and shaped only by `pick()` for field selection.

After this lesson you will be able to:

1. Tell a breaking change from a safe one.
2. Name the four ways a client can say which version it wants, and what each costs.
3. Show one dish two ways, with a presenter per version over one shared service — and name the mechanism this subject uses for output shaping, chosen aloud.

## What API versioning is
<!-- bite: c6597b08-91cd-406d-b9a9-4ab24b9f8360 -->

The phone team wants prices in kobo, as `{ amount, currency }`. But last month's app, still on thousands of phones, reads `price_naira`. So how do you change an API's shape without breaking the apps already using it? You've seen this from the other side every time an app said "please update to keep using this". Somewhere behind it, a backend was serving two versions while people moved over.

This is part 1 of 2. Here we decide when a new version is needed, choose how clients ask for one, and write the presenters that show each version. Part 2 runs v1 and v2 side by side and retires v1 properly.

## Where we stopped
<!-- bite: 293eafa4-29d8-405a-bfaa-3e4359a0d03b -->

Pagination, Filtering, Searching, Sorting and Field Selection 2 ended with a happy problem. Paystack, which we use for payments in [[backend/frameworks/flask/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]], counts money in **kobo** (₦1 = 100 kobo), and the phone app team wants prices like this:

```json
{ "price": { "amount": 150000, "currency": "NGN" } }
```

instead of today's:

```json
{ "price_naira": 1500 }
```

It's a better shape. It can carry kobo, so ₦1,499.50 becomes possible, and the currency is written down instead of assumed. But thousands of customers still have last month's app on their phones, and that app reads `price_naira`. People don't update apps quickly. Some never do. Ship the new shape on the same URL, and every one of those phones shows "₦undefined".

## Think of it like this
<!-- bite: 02247981-ec17-46d8-8bca-f2285a9cd0f7 -->

Mama Put prints a menu card. One day she changes the layout: prices move to the right, dishes are grouped differently. If she just swapped every card overnight, the regular customers who order by pointing at "the third thing on the left" would get the wrong food.

So she keeps the old cards on the left side of the counter and puts the new cards on the right. She tells everyone: "the old cards go away at the end of June". By July, everyone has moved over, and she throws the old cards away.

**Where the picture stops working.** Mama can see who's still using the old card. An API has to *measure* it, by logging which version each request used, or it will never know when it's safe to switch the old one off.

## Terms used in versioning
<!-- bite: 64fafd58-4394-4ca6-81fd-92562223a793 -->

1. **Breaking change**: This is a change that makes a correctly written old client stop working. Renaming `price_naira` is breaking.
2. **Non-breaking change**: This is also called a **backward-compatible change**. It's a change old clients don't notice, like adding a new optional field.
3. **Version**: This is a named, frozen shape of the API. Inside one version, you only ever make non-breaking changes.
4. **Presenter**: This is a small function that turns our internal data (a dish dict) into one version's public shape. Different versions, different presenters, same data underneath.
5. **Tolerant reader**: This is a client that ignores fields it doesn't know about. Clients written this way make adding fields safe.

## Step 1: what counts as breaking
<!-- bite: d01c420b-08b1-460d-8bf6-0bce968ad12f -->

Before choosing *how* to version, know *when* you need to. Most changes don't need a new version at all.

**Safe, in the same version:**

1. Adding a new endpoint, like `GET /menu/specials`.
2. Adding a new **optional** field to a response, like `description`. (Tolerant readers ignore it.)
3. Adding a new **optional** query parameter or body field.
4. Making a validation rule looser, like allowing names up to 120 characters instead of 80.

**Breaking, needs a new version:**

1. Removing or renaming a field (`price_naira` → `price`).
2. Changing a field's type or meaning (`price` in naira → `price` in kobo, even with the same name, and that one is the most dangerous, because nothing *looks* broken).
3. Making an optional input field required.
4. Making validation stricter, like names now at most 40 characters.
5. Changing status codes, error codes, or the response envelope.
6. Changing what a filter or sort means.

A good habit: **add, don't change.** If you can give clients the new thing *next to* the old thing, you don't need a new version. Here we could add `price` alongside `price_naira` in v1. Often that's the right call. We'll do a real v2 anyway, because one day you'll need it, and because v2 also lets new clients send kobo when they *create* dishes.

## Step 2: the four ways to say which version
<!-- bite: 3ccc57a1-0f0c-40cd-9bd7-3f3a8b4a5fa4 -->

| Way | Looks like | Good | Costs |
|---|---|---|---|
| **In the path** | `GET /v2/menu` | obvious, easy to test in a browser or `curl`, easy to route, cache and log | the URL changes; some say a version isn't part of a resource's identity |
| **In a header** | `Api-Version: 2` | URLs stay clean | invisible in a browser, easy to forget; caches must be told it matters (`Vary`) |
| **By media type** | `Accept: application/vnd.mamaput.v2+json` | the most "correct" by HTTP's rules: same resource, different representation | awkward to type and test; few people know it |
| **By query parameter** | `GET /menu?api-version=2` | easy to add to any URL | mixes versioning with filters; easy to drop by accident |

There's a fifth style worth knowing: **dated versions**, like Stripe's `Stripe-Version: 2026-11-01`. Every breaking change gets a date, and each client is pinned to the date it signed up. It's powerful and a lot of work, best for big public APIs.

For Mama Put we choose **the path** for the main API. It's what most public APIs do, and anyone can see the version in a log line or a browser bar. But all four ride on the same idea underneath, so we'll build the header way too, and you'll see it's a small difference.

## Step 3: one service, two presenters — and the mechanism, chosen aloud
<!-- bite: 8dce3047-07ac-4c03-811d-f24bfd93cb6e -->

Here's the key idea: **versions differ at the edge, not inside.** v1 and v2 share the same `menu_service`, the same rules, the same repository and the same database. Only two things change per version:

1. How a dish is **shown** (the presenter).
2. How a request body is **read** (the input model).

Now the mechanism, because "presenter" could mean three different Flask things and this subject's choice should be defensible. Our storage shape is already a dict (`price_naira` and friends, from the repositories), routes already send dicts through `ok()`/`jsonify`, and Listing 1's `pick()` already shapes dicts field by field. So the presenter here is a **plain function from dish dict to response dict**, and the version's input side is a **pydantic model that transforms into the internal `NewDish`**. The rejected alternative: pydantic *output* models (`model_validate` every row on the way out). That works, and for object-shaped storage it is the tidy choice — but here it buys validation of data we just read from our own repository, at the cost of a model copy per row and strict-int fights with `created_at` datetimes, to produce the dict `jsonify` was going to build anyway. Presenter functions put the field list in exactly one readable place per version, which is the property that matters at the edge. (If a future version needs output *validation* as a safety net, one `model_validate` in the presenter is the upgrade path — named, not hidden.)

`app/menu/presenters.py`:

```python
from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_validator

from app.menu.schemas import NewDish


def present_dish_v1(dish: dict) -> dict:
    return {
        "id": dish["id"],
        "name": dish["name"],
        "price_naira": dish["price_naira"],
        "available": dish["available"],
        "portions_left": dish["portions_left"],
    }


class Money(BaseModel):
    model_config = ConfigDict(extra="ignore")

    amount: StrictInt = Field(gt=0)
    currency: str = "NGN"

    @field_validator("amount")
    @classmethod
    def whole_naira_for_now(cls, value):
        if value % 100 != 0:
            raise ValueError("Amount is in kobo; whole naira only for now")
        return value


class NewDishV2(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=80)
    price: Money
    portions_left: StrictInt = Field(ge=0, le=500)

    def to_new_dish(self) -> NewDish:
        return NewDish(
            name=self.name,
            price_naira=self.price.amount // 100,
            portions_left=self.portions_left,
        )


def present_dish_v2(dish: dict) -> dict:
    return {
        "id": dish["id"],
        "name": dish["name"],
        "price": {"amount": dish["price_naira"] * 100, "currency": "NGN"},
        "available": dish["available"],
        "portions_left": dish["portions_left"],
    }
```

Look at `NewDishV2`. It reads the v2 shape from the client, then **transforms** it into the same `NewDish` the service has always taken. The service never learns that v2 exists. That's the whole trick: each version is a translator at the door — pydantic on the way in (our guard from Input Validation 1, doing its second job), a presenter function on the way out.

(Notice the honest limit in the `amount` validator. Our database still stores whole naira, so v2 can *show* kobo but only *accept* whole naira for now. The real fix is a migration that stores kobo, and after it both presenters read from that. That's the practice task. Versioning the API first, and the storage second, is a normal and safe order.)

## Seeing one dish, two ways
<!-- bite: 3b2520f1-03f1-4ac3-b307-340dae378269 -->

Here is jollof rice at ₦1,500 going out through both presenters.

![One service, two presenters: the same dish dict from menu_service is shown by v1 as price_naira 1500 for last month's app and by v2 as price amount 150000 kobo with currency NGN for the new app; only the edge translators differ](../../../images/fl-presenters.svg)

## The Python in this lesson
<!-- bite: e16a97b5-ab22-4ed7-9866-4c98aa91b6a5 -->

1. **`def present_dish_v1(dish: dict) -> dict:`**: An explicit field pick, like Listing 1's `pick()` but written out per version. Every field the version promises is named here and nowhere else — grep this function and you have the v1 contract.
2. **`class Money(BaseModel)` nested as a field type**: `price: Money` means the body's `price` must itself validate as a Money object. Pydantic recurses into nested models automatically; errors report at `price.amount`.
3. **`@field_validator("amount")` with `% 100`**: A value-level rule the field constraints can't state ("multiple of 100"), raising `ValueError` to become a door issue at `price.amount`. This is the whole-naira-for-now limit, enforced where clients can see it.
4. **`def to_new_dish(self) -> NewDish:`**: The translator seam. The v2 route calls `parse_body(NewDishV2)`, then `menu_service.add(**vars(body.to_new_dish()))`-style handover into the internal model the service already speaks — v1 routes skip the translation because their model *is* `NewDish`.

## Your project so far
<!-- bite: 75d261c3-f390-4152-bf8c-81d18b5c5ea2 -->

```text
mama-put/
└── app/
    └── menu/
        └── presenters.py      ← NEW: present_dish_v1/v2, Money, NewDishV2 (the v2 door translator)
```

Only the new file is shown. No route uses it yet; part 2 gives each version its own blueprint.

## Common mistakes
<!-- bite: c7654f7a-1d96-40b4-aee6-89426d3b1992 -->

1. **Versioning for every change.** Adding a field isn't breaking. Save new versions for real breaks, and prefer "add, don't change".
2. **Copying the whole app per version.** Two copies of every service means every bug fix twice. Versions differ at the edge: presenters and input models.
3. **Changing the meaning of a field without renaming it.** `price` silently switching from naira to kobo makes every old client charge 100 times too much. Change the name, or change the version.
4. **Validating output you just read from your own repository.** If presenters are field picks over trusted dicts, an output model per row is cost without a threat model. (The reverse — trusting *input* — is the mistake Input Validation 1 exists to prevent.)

## Check your understanding
<!-- bite: adf6990c-bb38-4cd1-adca-52914c358ed1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ea44e9a0" -->
   Which of these changes needs a new version?

   - [x] Making `portions_left` required when creating a dish
   - [ ] Adding an optional `description` to dishes
   - [ ] Adding a new route, `GET /menu/specials`
   - [ ] Allowing dish names up to 120 characters instead of 80

   <details><summary>Answer</summary>

   Making an optional field required breaks old clients that don't send it. (Renaming the `dish-unavailable` error code would be breaking for the same reason — anything a correct old client depends on changing is the test.) The other three are additions or loosenings old clients don't notice.

   </details>

2. <!-- q: open id="8f88c152" -->
   Why does `menu_service` know nothing about v1 and v2?

   <details><summary>Answer</summary>

   Versions only change how data is shown and read at the edge. The rules (what a dish is, who can order what) are the same in every version, so they live once, in the service. Two copies would mean every bug fixed twice.

   </details>

3. <!-- q: exact id="e935ef8b" answer="125000" accept="125,000" -->
   A dish costs ₦1,250. v2 shows prices in kobo (₦1 = 100 kobo). What is `price.amount` in the v2 response?

   <details><summary>Answer</summary>

   1,250 × 100 = 125000.

   </details>

4. <!-- q: mcq id="95feebda" -->
   `price` silently changes from naira to kobo but keeps its name. What do old clients do?

   - [x] Show and charge prices 100 times too high, with no error
   - [ ] Crash with "field not found"
   - [ ] Get a 400 from the API
   - [ ] Keep working, because the name didn't change

   <details><summary>Answer</summary>

   Nothing *looks* broken, which is what makes it the most dangerous change: every old client now reads a number 100 times too big.

   </details>

5. <!-- q: gap id="449adc08" answers="reader" -->
   A client written to ignore fields it doesn't recognise is called a tolerant ___. It's what makes adding fields safe.

   <details><summary>Answer</summary>

   A tolerant reader.

   </details>

6. <!-- q: open id="b4550d77" -->
   Why does this subject present with plain dict functions instead of pydantic output models for every response row?

   <details><summary>Answer</summary>

   Storage here is already dicts that `jsonify` sends as-is, so an output model would validate trusted repository data per row — cost and strictness fights (datetimes, extra keys) to produce the dict we already had. The presenter function puts each version's field list in one explicit place. Input still gets full pydantic validation at the door; output shaping is a pick, not a proof. If output validation ever becomes the requirement, one `model_validate` inside the presenter is the named upgrade path.

   </details>

## Practice
<!-- bite: 44b50f47-1fa4-4ed0-a93b-878b97c642af -->

1. Classify each change as breaking or safe, and write one line why: (a) `limit`'s maximum goes from 100 to 50; (b) a new optional `spice_level` field on dishes; (c) `GET /orders` starts returning newest first instead of oldest first; (d) names may now be up to 120 characters instead of 80.
2. In a scratch file, pass one dish dict to `present_dish_v1` and `present_dish_v2` and print both.

**Done when** you've marked (a) and (c) breaking and (b) and (d) safe, and the two printed shapes match the picture above for your dish.

## Before moving on
<!-- bite: f924be95-eb67-43ef-a20e-7fd262b838b8 -->

You can tell when a change breaks clients, you know the four ways to ask for a version, and one dish can now be shown two ways — presenters in, translators at the door.

But nothing serves v2 yet, and nothing tells v1's users it's going away.

**Next:** [[backend/frameworks/flask/03-designing-the-api-properly/022-versioning-2|Versioning 2: Running Two Versions and Retiring One]]. A blueprint per version, the header way, and deprecating v1 with headers, a sunset date and a 410.

## Related
<!-- bite: a90b0ecf-ad48-4ebc-b1cc-cb68475608ed -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]]: designing an API that needs fewer versions
- [[backend/frameworks/flask/03-designing-the-api-properly/020-indexes-and-query-plans-2|Previous: Indexes and Query Plans 2]]

## About this lesson
<!-- bite: 4599f642-fa37-4e09-9d79-a87e98bdb506 -->

- **Not run yet:** written from [[backend/frameworks/express/03-designing-the-api-properly/021-versioning-1|Versioning 1]] in Flask idiom (presenter functions over dish dicts + a pydantic v2 translator model, chosen aloud over output models for this dict-shaped storage), and not run as a whole. The presenter field sets and kobo arithmetic are asserted in `scripts/diagrams/backend_flask.py`; the `NewDishV2` whole-naira limit and `to_new_dish` transform follow the pydantic patterns verified in Input Validation 1's scratch checks. Full route wiring is part 2 and on this batch's live-check list.
- **Level:** Intermediate. Lesson 21, part 1 of 2 on versioning, in [[backend/frameworks/flask/index|Flask]]. Covers breaking versus non-breaking changes, path, header, media-type, query and dated versioning, and presenters and input translators per version over one shared service.
