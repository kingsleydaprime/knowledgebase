---
id: 7e9fa8f4-23d6-43a6-bafc-36c58f41e09b
---

# Versioning 1: Breaking Changes and Presenters

**API versioning is running more than one shape of your API at the same time, so clients can move over at their own pace instead of breaking on one day.**

## Before you start
<!-- bite: 742e473b-43fe-4849-9d40-780227cde8d2 -->

You should have the menu and orders APIs from [[backend/frameworks/fastapi/03-designing-the-api-properly/020-indexes-and-query-plans-2|Indexes and Query Plans 2]]: presenters are the missing piece you are about to write, over services that already work.

After this lesson you will be able to:

1. Say which API changes break clients, and which don't.
2. Choose how clients ask for a version, with reasons.
3. Show one `Dish` two ways, with a presenter per version over one shared service, and the input model that feeds each.

## What API versioning is
<!-- bite: d6435ae1-31d8-4db2-b8e7-84215a04c4dd -->

The phone team wants prices in kobo, as `{ amount, currency }`. But last month's app, still on thousands of phones, reads `price_naira`. So how do you change an API's shape without breaking the apps already using it? The shapes differ where the contract differs — field names, types, meanings — and share everything underneath: the same services, the same database, the same rules.

This is part 1 of 2. Here we decide when a new version is needed, choose how clients ask for one, and write the presenters that show each version. Part 2 runs v1 and v2 side by side and retires v1 properly.

## Where we stopped
<!-- bite: 2d9e44cf-45a8-4d2b-8cfd-1ac88ac97979 -->

The phone team wants this for every dish:

```json
{ "price": { "amount": 150000, "currency": "NGN" } }
```

150000 kobo for ₦1,500, with the currency spelled out, so the app can format "₦1,500.00" without guessing. But last month's app reads today's shape:

```json
{ "id": 1, "name": "Jollof rice", "price_naira": 1500, "available": true, "portions_left": 40 }
```

Change `price_naira` to `price`, and every phone still on the old app shows no price at all — or crashes. You cannot reach into a customer's pocket and update their app today. So both shapes have to work, at once, from one service.

## Think of it like this
<!-- bite: fd711d23-68b7-4455-a558-33c92649721f -->

Mama Put prints a new menu card every season. When she renames "beans and plantain" to "beans and dodo", the old card in people's pockets still says the old name for a while. She doesn't recall the old cards; she just stops printing them, after everyone has the new one.

An API version is the old card still being honored. The presenter is the printer setting: same kitchen underneath, two cards coming out.

**Where the picture stops working.** Old menu cards never *send anything back*. Old API clients do: they POST prices in the old shape, and the server must understand them too. Versioning is two-way at the door, which is why part 1 writes input models per version, not just presenters.

## Terms used in versioning
<!-- bite: 55c9f49b-bae1-4986-a23d-f81c3ba8309a -->

1. **Breaking change**: This is a change that breaks a client that was built against the old contract: renaming or removing a field, changing a field's type or meaning, removing a route. Adding a field is usually safe; renaming `price_naira` to `price` is breaking.
2. **Version**: This is a named contract — v1, v2 — that a client asks for explicitly, so the server knows which shape to speak.
3. **Presenter**: This is a small function that turns our internal data (a `Dish`) into one version's public shape. Different versions, different presenters, same data underneath.
4. **Money object**: This is also called a **money value**. It is `{ "amount": ..., "currency": ... }` instead of a bare number, because a number alone doesn't say which currency, or whether it's naira or kobo. Ours is in kobo: ₦1,500 is `{"amount": 150000, "currency": "NGN"}`.
5. **Envelope type**: This is the generic `{ data, meta }` wrapper from Errors 1, made into a Pydantic model parameterised by its contents — `Envelope[DishOutV2]` — so each version's responses type-check against their own output model. Part 2 wires it into the routes.

## Step 1: what counts as breaking
<!-- bite: 36fdc29a-3b3f-4578-a186-e37fafdb4fa0 -->

A useful test: **could a client built yesterday break tomorrow because of this change?**

| Change | Breaks? | Why |
|---|---|---|
| Add a field to a response | Usually no | Clients ignore what they don't read (and our presenters decide what's there) |
| Rename `price_naira` → `price` | **Yes** | Old code reads `price_naira` and gets nothing |
| Change `price_naira` 1500 → `"₦1,500"` | **Yes** | Type change; every arithmetic and format call breaks |
| Add an optional field to a request body | Usually no | Old clients simply don't send it |
| Make a previously optional request field required | **Yes** | Old clients don't send it, and now fail |
| Remove a route | **Yes** | Clients calling it get 404 |

When in doubt, assume breaking. The cost of versioning unnecessarily is some presenters; the cost of not versioning is your customers' apps.

There's a second, quieter kind: **semantic breaks**, where the field keeps its name but changes meaning — `price_naira` still an int, but suddenly in kobo. Same shape, wrong money. Versioned contracts exist so meanings never move under a name.

## Step 2: four ways to ask for a version
<!-- bite: a4c6e895-b1c8-4581-b829-85893dbd914f -->

| Way | Example | Good | Bad |
|---|---|---|---|
| **In the path** | `GET /v2/menu` | obvious, easy to test in a browser or `curl`, easy to route, cache and log | the URL changes; some say a version isn't part of a resource's identity |
| **In a header** | `X-API-Version: 2` | URLs stay clean | invisible in logs and links; every cache must `Vary` on it |
| **In the media type** | `Accept: application/vnd.mamaput.v2+json` | the "REST-pure" way | hard to test, easy to get wrong, hostile to simple clients |
| **In the query** | `GET /menu?version=2` | easy to add anywhere | pollutes the resource's own parameters; caches and logs get muddy |

Mama Put chooses **the path**: `/v1/...` and `/v2/...`, with the un-prefixed legacy paths treated as v1 so nothing old breaks on day one. Path versioning is what FastAPI routing and the generated OpenAPI document both natively understand (a router per version, included under a prefix), it shows in every log line, and a customer support conversation can read it off a URL. Part 2 mounts exactly that.

## Step 3: one service, two presenters
<!-- bite: 1b4fa74e-2696-4afa-bf71-7623eb86b0c8 -->

The separation to hold onto, from Structuring a FastAPI App:

1. How a `Dish` is **stored**: the `Dish` model and the repositories. Unchanged by versioning.
2. How a `Dish` is **shown**: the presenter. One per version.
3. How a new dish is **sent**: the input model. Also one per version, because v2 clients send money objects.

`app/menu/versions.py`:

```python
from typing import Literal

from pydantic import BaseModel, Field

from app.menu.models import Dish


class MoneyOut(BaseModel):
    amount: int = Field(gt=0, description="In kobo. 150000 is ₦1,500.")
    currency: Literal["NGN"] = "NGN"


class DishOutV1(BaseModel):
    id: int
    name: str = Field(max_length=80)
    price_naira: int = Field(gt=0)
    available: bool
    portions_left: int = Field(ge=0)


class DishOutV2(BaseModel):
    id: int
    name: str = Field(max_length=80)
    price: MoneyOut
    available: bool
    portions_left: int = Field(ge=0)


def present_dish_v1(dish: Dish) -> DishOutV1:
    return DishOutV1(
        id=dish.id,
        name=dish.name,
        price_naira=dish.price_naira,
        available=dish.available,
        portions_left=dish.portions_left,
    )


def present_dish_v2(dish: Dish) -> DishOutV2:
    return DishOutV2(
        id=dish.id,
        name=dish.name,
        price=MoneyOut(amount=dish.price_naira * 100, currency="NGN"),
        available=dish.available,
        portions_left=dish.portions_left,
    )
```

And the v2 input shape, with the conversion back to the internal model at the same seam:

```python
class MoneyIn(BaseModel):
    amount: int = Field(gt=0, multiple_of=100, description="In kobo; whole naira only for now")
    currency: Literal["NGN"] = "NGN"


class NewDishV2(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    price: MoneyIn
    portions_left: int = Field(default=0, ge=0, le=500)


def to_new_dish(body: NewDishV2) -> NewDish:
    return NewDish(
        name=body.name,
        price_naira=body.price.amount // 100,
        portions_left=body.portions_left,
    )
```

(Notice the honest limit in `multiple_of=100`. Our database still stores whole naira, so v2 can *show* kobo but only *accept* whole naira amounts for now. The real fix is a migration that stores kobo and drops the constraint — the practice task in Versioning 2. Versioning the API first, and the storage second, is a normal and safe order.)

Orders follow the same pattern in `app/orders/versions.py`: `OrderOutV1` with `total_naira`, `OrderOutV2` with `total: MoneyOut`, presenters multiplying by 100. Order *inputs* don't change — clients never send a total — so there is no `NewOrderV2`.

Try the presenters on their own before any route uses them:

```bash
uv run python -c "
from app.menu.models import Dish
from app.menu.versions import present_dish_v1, present_dish_v2
dish = Dish(id=1, name='Jollof rice', price_naira=1500, available=True, portions_left=40)
print(present_dish_v1(dish).model_dump())
print(present_dish_v2(dish).model_dump())
"
```

```text
{'id': 1, 'name': 'Jollof rice', 'price_naira': 1500, 'available': True, 'portions_left': 40}
{'id': 1, 'name': 'Jollof rice', 'price': {'amount': 150000, 'currency': 'NGN'}, 'available': True, 'portions_left': 40}
```

## Seeing one dish, two ways
<!-- bite: a269f658-82d0-43b8-947c-af3cd7dde96b -->

Here is jollof rice at ₦1,500 going out through both presenters.

![One service, two presenters: the same Dish from the menu service is shown by v1 as price_naira 1500 for last month's app and by v2 as price amount 150000 kobo with currency NGN for the new app; only the price field differs](../../../images/fa-presenters.svg)

## The Python in this lesson
<!-- bite: 9e625280-27e7-456d-b80d-bc869198a8a9 -->

1. **`class DishOutV2(BaseModel)` with `price: MoneyOut`**: Nested models. A field whose type is another model means a nested JSON object in the document and in responses — FastAPI/Pydantic handle the nesting, the repository never sees it.
2. **`currency: Literal["NGN"] = "NGN"`**: A field that can only ever be the one word, defaulting to it. The generated schema says `enum: ["NGN"]`, and any other currency is a 422 at the door.
3. **`Field(gt=0, multiple_of=100)`**: `multiple_of` is Pydantic's divisibility constraint. v2 input accepts whole-naira amounts only until storage changes — the limit is a stated v2 contract decision, visible in the schema.
4. **`body.price.amount // 100`**: Integer division back to naira at the input seam. The conversion lives in exactly one function (`to_new_dish`), so the service and repository keep speaking internal naira.
5. **Presenters return models, not dicts**: `present_dish_v2` returns a `DishOutV2`, so constructing it validates the output shape at the presenter boundary — a presenter that forgot `currency` fails there, not in a client's hands.

## Your project so far
<!-- bite: e0d0e825-3eb5-43a3-925f-0bf37e6a0cff -->

```text
mama-put/
└── app/
    ├── menu/
    │   ├── versions.py      ← NEW: DishOutV1, DishOutV2, MoneyOut/MoneyIn,
    │   │                        present_dish_v1/v2, NewDishV2, to_new_dish
    │   └── ...              ← routes unchanged until part 2 mounts versions
    └── orders/
        └── versions.py      ← NEW: OrderOutV1, OrderOutV2, present_order_v1/v2
```

The presenters exist, but no route uses them yet. Part 2 mounts v1 and v2 side by side.

## Common mistakes
<!-- bite: 437ce8ac-fc10-4be8-8c5a-7889f621599d -->

1. **Versioning by renaming fields in place.** Changing `price_naira` to `price` on the only route breaks every old phone at once. Versions run side by side precisely so nobody has to.
2. **Copying the whole app per version.** Two copies of every service means every bug fix twice. Versions differ at the edge: presenters and input schemas.
3. **Semantic breaks under the same name.** Same field, new meaning (naira → kobo) is worse than a rename, because nothing looks different while money goes wrong by 100×.
4. **Presenters that reach into repositories.** A presenter turns one `Dish` it was handed into output. Fetching data is the service's job; mixing them makes versions diverge in behavior, not just shape.

## Check your understanding
<!-- bite: 0668fff9-89a9-4c57-a7df-ac7d3b7496ac -->

Try each one before you open the answer.

1. <!-- q: mcq id="e62e225f" -->
   Which of these is a breaking change?

   - [x] Renaming `price_naira` to `price` in dish responses
   - [ ] Adding a `description` field to dish responses
   - [ ] Adding an optional `note` field to order creation
   - [ ] Adding a new route `GET /menu/specials`

   <details><summary>Answer</summary>

   Renaming breaks every client reading `price_naira`. Additions clients can ignore are safe; removals, renames and type changes are breaking.

   </details>

2. <!-- q: mcq id="11305e87" -->
   Why does Mama Put version in the path (`/v2/menu`) rather than a header?

   - [x] It's visible in logs and links, trivial to route and cache, and FastAPI's routers and generated docs understand it natively
   - [ ] Headers can't carry version numbers
   - [ ] Path versions are the only kind clients support
   - [ ] It makes the URLs shorter

   <details><summary>Answer</summary>

   Header and media-type versioning keep URLs clean at the cost of invisibility and `Vary` complexity. For this API, testability with `curl` and log readability win.

   </details>

3. <!-- q: exact id="d4bebae1" answer="125000" -->
   A dish costs ₦1,250. v2 shows prices in kobo (₦1 = 100 kobo). What is `price.amount` in the v2 response?

   <details><summary>Answer</summary>

   125000: the v2 presenter multiplies the internal whole-naira price by 100.

   </details>

4. <!-- q: open id="a1c75f56" -->
   Why do presenters exist instead of letting each route build its version's dict inline?

   <details><summary>Answer</summary>

   One function per version per shape, reused by every route (list, get, create, patch), and checkable in isolation: the same `Dish` in, the version's exact output out. Inline dicts in six routes drift apart the first time someone edits one.

   </details>

5. <!-- q: gap id="f2a57cbc" answers="presenter" -->
   A small function that turns internal data into one version's public shape is a ___.

   <details><summary>Answer</summary>

   A presenter. `present_dish_v1` and `present_dish_v2` turn the same stored `Dish` into each version's contract.

   </details>

## Practice
<!-- bite: 0fb8c1cc-93c4-4081-bd46-2ae7c5bdbb06 -->

1. Add the orders presenters as described (`OrderOutV1`/`OrderOutV2` in `app/orders/versions.py`), and verify in a scratch run that an order totalling ₦2,500 presents as `total_naira: 2500` in v1 and `total: {"amount": 250000, "currency": "NGN"}` in v2.
2. Extend `NewDishV2` conversion the other direction in a scratch run: `to_new_dish` on an amount of `150050` should be refused by the model (not a whole-naira amount yet), while `150000` converts to `price_naira=1500`.

**Done when** both presenters print the expected shapes for dish and order, and `150050` is refused at the input model with a 422-shaped error naming `amount`.

## Before moving on
<!-- bite: c2f02ca9-74a0-4899-81af-d296c0f299cb -->

You can tell breaking from safe, you chose path versioning on purpose, and one `Dish` already prints two ways, in and out.

But no route serves v2 yet, and v1 has no expiry date. Part 2 mounts both versions from one factory, keeps the legacy paths answering as v1, and retires v1 with headers, a sunset date and a 410.

**Next:** [[backend/frameworks/fastapi/03-designing-the-api-properly/022-versioning-2|Versioning 2: Running Two Versions and Retiring One]]. A router per version, the header way with `Vary`, and deprecating v1 properly.

## Related
<!-- bite: 188613a4-8af1-4eee-9df7-39339276f35e -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — resources, and what a contract is
- [[backend/frameworks/fastapi/03-designing-the-api-properly/020-indexes-and-query-plans-2|Previous: Indexes and Query Plans 2]]

## About this lesson
<!-- bite: bcefa5ff-7203-431f-b1a7-102d855fa34e -->

- **Not run yet:** written from [[backend/frameworks/express/03-designing-the-api-properly/021-versioning-1|Versioning 1]] in FastAPI idiom, and not run. Presenters are Pydantic output models (the same classes `response_model` will type the routes with in Versioning 2), and the v2 money input converts to internal whole naira at one seam function — storage stays naira this lesson, as in Express's. Live-check risks: `Field(multiple_of=100)` constraint behaviour, `Literal["NGN"]` default rendering, and nested-model dump shapes as printed.
- **Level:** Intermediate. Lesson 21, part 1 of 2 on versioning, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers breaking versus non-breaking changes, path, header, media-type and query versioning, and presenters and input schemas per version over one shared service.
