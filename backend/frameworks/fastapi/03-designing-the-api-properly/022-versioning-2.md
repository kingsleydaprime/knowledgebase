---
id: 859103b0-4b86-4bbd-a8a3-d45ff9a1e6ec
---

# Versioning 2: Running Two Versions and Retiring One

**Running two versions means mounting one router per version (`/v1`, `/v2`) built from the same services, each with its own presenter, input model and `response_model`, so old and new clients are both served correctly at the same time.**

## Before you start
<!-- bite: 8b32c5f9-8e3f-4700-92d2-747de2d10f04 -->

You should have `app/menu/versions.py` and `app/orders/versions.py` from [[backend/frameworks/fastapi/03-designing-the-api-properly/021-versioning-1|Versioning 1]]: `DishOutV1`/`DishOutV2`, `present_dish_v1`/`present_dish_v2`, `NewDishV2` with `to_new_dish`, and the envelope habit from Errors 2.

After this lesson you will be able to:

1. Mount one router per version (`/v1`, `/v2`, plus the legacy un-prefixed paths as v1) from the same services, each route typed by its version's `response_model`.
2. Explain the header way of choosing a version and why it needs `Vary` — and why Mama Put chose the path instead.
3. Deprecate a version properly: headers, a sunset date, usage visibility, and finally switching it off with a 410.

## What running two versions is
<!-- bite: 2f18a59e-53bf-4349-9552-1981c9a29d22 -->

In part 1 we wrote a presenter for each version. So how do v1 and v2 run side by side in one FastAPI app, and how do you switch v1 off without stranding anyone? The un-prefixed paths (`/menu`, `/orders`) keep answering as v1, because that is where every existing client is already pointing.

This is part 2 of 2. We wire the presenters into the router factories, mount both versions in the lifespan, then retire v1 on a schedule everyone can see.

## Where we stopped
<!-- bite: 915b854d-9af7-4e29-b1e8-cf414fb4b9e4 -->

Part 1 gave us `present_dish_v1` and `present_dish_v2` over one stored `Dish`, and scratch output proving both shapes. Right now every route still answers in one shape (the internal models straight through), and there's no `/v2` at all.

## Terms used in this lesson
<!-- bite: 2c1316a0-e60c-4132-ba8a-840d79b29cd9 -->

1. **Deprecation**: This is announcing that a version is old and will go away, while it still works.
2. **Sunset**: This is the date a deprecated version stops working.
3. **410 Gone**: This is the status for "the thing you asked for existed and is deliberately gone". It is clearer than a 404, which would claim the route never existed.
4. **Vary**: This is a response header telling caches "this answer depends on that request header, so key cached copies by it". If a version came from a header, forgetting `Vary` serves one client's version to another.

## Step 1: the routers learn their version
<!-- bite: 5b68bc59-573e-4676-b52a-de9374bb685b -->

The envelope from Errors 2 becomes a typed model first. `app/shared/envelope.py`:

```python
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class Envelope(BaseModel, Generic[T]):
    data: T
    meta: dict | None = None
```

`Envelope[DishOutV2]` is then a real response model FastAPI can validate and document: `data` must be a `DishOutV2`, extra fields the presenter might accidentally add are stripped, and a presenter returning the wrong shape fails at the boundary, in tests, not in a phone app.

`create_menu_router` gains a `version` and chooses presenter, output model and input model from it. The shape of the change (menu shown; orders is the same pattern with `OrderOutV1`/`OrderOutV2`):

```python
from app.menu.versions import (
    DishOutV1, DishOutV2, NewDishV2, present_dish_v1, present_dish_v2, to_new_dish,
)
from app.shared.envelope import Envelope


def create_menu_router(menu_service, kitchen_only, *, version: int):
    present = present_dish_v1 if version == 1 else present_dish_v2
    out_model = DishOutV1 if version == 1 else DishOutV2

    menu_router = APIRouter(prefix="/menu", tags=["menu"])

    @menu_router.get("", response_model=Envelope[out_model], deprecated=version == 1)
    async def list_menu(query: Annotated[ListMenuQuery, Query()]):
        # ...options built from the query exactly as in Listing 1...
        page = await menu_service.list(options)
        return {"data": [present(dish) for dish in page.items], "meta": {...}}

    @menu_router.get("/{dish_id}", response_model=Envelope[out_model], deprecated=version == 1)
    async def get_dish(dish: Dish = Depends(load_dish)):
        return {"data": present(dish)}

    async def _created(new_dish, response: Response, request: Request):
        dish = await menu_service.add(new_dish)
        response.headers["Location"] = f"{request.url.path}/{dish.id}"
        return {"data": present(dish)}

    if version == 1:
        @menu_router.post("", status_code=201, response_model=Envelope[out_model],
                          dependencies=[Depends(kitchen_only)])
        async def add_dish_v1(body: NewDish, response: Response, request: Request):
            return await _created(body, response, request)
    else:
        @menu_router.post("", status_code=201, response_model=Envelope[out_model],
                          dependencies=[Depends(kitchen_only)])
        async def add_dish_v2(body: NewDishV2, response: Response, request: Request):
            return await _created(to_new_dish(body), response, request)

    return menu_router
```

Three things to notice:

1. **`response_model=Envelope[out_model]` is computed per router instance.** Each version's routes validate and document against their own output model — this is the FastAPI idiom for "presenters as response models": the presenter builds the version's object, the response model guarantees it.
2. **Only the create route branches.** List/get/delete/restock inputs don't change between versions; create (and patch, when it carries a price — the practice) is where clients *send* money, so v2 gets its own input model and the one-line `to_new_dish` conversion. One service, one internal `NewDish`, two doors.
3. **`deprecated=version == 1`** marks v1 operations in the generated OpenAPI document (struck through in `/docs`), which API Docs 2 will count on. It costs one kwarg because FastAPI carries it into the document for free.

The `Location` header now has to point into the version the client used. Handlers take the `Request` and build it from the actual path: `f"{request.url.path}/{dish.id}"` gives `/v2/menu/7` for a v2 create and `/menu/7` for a legacy one, with no version arithmetic in the handler.

## Step 2: mount both versions side by side
<!-- bite: 752abf46-6466-4512-913a-7b88a1d05542 -->

In the lifespan (`app/factory.py`), build both routers from the same services and include each mount:

```python
menu_v1 = create_menu_router(menu_service, kitchen_only, version=1)
menu_v2 = create_menu_router(menu_service, kitchen_only, version=2)
orders_v1 = create_orders_router(orders_service, version=1)
orders_v2 = create_orders_router(orders_service, version=2)

app.include_router(menu_v1)                  # legacy: /menu... (answers as v1)
app.include_router(menu_v1, prefix="/v1")    # explicit v1: /v1/menu...
app.include_router(menu_v2, prefix="/v2")    # new: /v2/menu...

app.include_router(orders_v1)
app.include_router(orders_v1, prefix="/v1")
app.include_router(orders_v2, prefix="/v2")
```

Try it:

```bash
curl -s http://127.0.0.1:8000/menu/1
curl -s http://127.0.0.1:8000/v1/menu/1
curl -s http://127.0.0.1:8000/v2/menu/1
# {"data":{"id":1,"name":"Jollof rice","price":{"amount":150000,"currency":"NGN"},...}}
```

Same dish, same service, three mounts, two shapes. The legacy paths answer as v1 because phones in pockets point there today; `/v1` exists so clients can say which version they mean out loud; `/v2` is where the new app goes.

Count what that mounting means for the generated document, because API Docs 2 will pin it: each mount carries 8 menu operations (list, specials, get, create, patch, delete, restock, batch restock) and 6 orders operations (create, list, get, quantity patch, status patch, summary) — 14 per mount, three mounts, **42 operations** in one OpenAPI document. Aliases are not free in the document, and the contract test in API Docs 2 exists to make that number deliberate rather than discovered.

## Step 3: the header way, and why `Vary` rides with it
<!-- bite: a30039b2-799a-4a5a-b45d-553d044a6ffa -->

Versioning 1 tabled the alternatives. The header way deserves its thirty seconds here because you will meet it in the wild: the client sends `X-API-Version: 2` (or an `Accept` media type naming v2), one `/menu` path serves both shapes, and a dependency or middleware picks the presenter. It keeps URLs clean — and it makes every cache, log line and support conversation blind to which version answered, unless every response also carries `Vary: X-API-Version` so caches key copies by the header. Forget the `Vary`, and a shared cache can serve a v2 answer to a v1 phone that asked at the same URL moments later. That failure mode — correct code, wrong cached answer — is why Mama Put versions in the path, where routing, caching, logging and the generated docs all see the version in the one place everyone already looks. The middleware in Step 4 still sets `Vary: X-API-Version` on v1 answers: harmless today, and correct if a future header-negotiated addition ever appears.

## Step 4: deprecate v1, on a schedule
<!-- bite: 4ce2b161-1eb5-497e-8246-e483ad5daa05 -->

Three things retire a version politely, and all three are cheap:

**1. Tell clients, in every response.** Two standard headers do this. `Deprecation` says when the version was deprecated (seconds since the epoch), and `Sunset` says when it stops working (an HTTP date). A `Link` points to the migration guide.

**2. Count who is still calling it.** The same middleware logs each v1 request (method, path, request ID) — your signal for when the last old phone has updated, and the evidence for moving the sunset date if the migration guide isn't landing.

**3. Tell people directly.** Headers are for programs. Humans need an email, a changelog entry, a note in the docs. If the phone app is yours, ship an update that moves to v2 *before* the sunset, and maybe a "please update" screen when v1 calls start returning deprecation headers.

**4. Switch it off kindly.** After the sunset date, the middleware answers **410 Gone** with a problem that says what happened and where to go. A clear 410 is far better than a confusing 404 or, worse, quietly returning v2 data to a v1 client.

`app/shared/deprecated.py`:

```python
from datetime import datetime, timezone
from email.utils import format_datetime

from fastapi import Request

from app.shared.errors import send_problem

DEPRECATED_AT = datetime(2026, 12, 1, tzinfo=timezone.utc)
SUNSET_AT = datetime(2027, 6, 1, tzinfo=timezone.utc)
GUIDE = "https://mamaput.example/migration/v2"


def _is_v1(request: Request) -> bool:
    path = request.url.path
    if path.startswith("/v2"):
        return False
    return path == "/v1" or path.startswith(("/v1/", "/menu", "/orders"))


async def deprecated_v1(request: Request, call_next):
    if not _is_v1(request):
        return await call_next(request)

    if datetime.now(timezone.utc) >= SUNSET_AT:
        return send_problem(
            request, 410, "version-retired", "Version retired",
            f"This API version stopped working on {SUNSET_AT.date().isoformat()}. See {GUIDE} to migrate to v2.",
        )

    print({
        "requestId": getattr(request.state, "request_id", None),
        "version": "v1-usage",
        "method": request.method,
        "path": request.url.path,
    })
    response = await call_next(request)
    response.headers["Deprecation"] = f"@{int(DEPRECATED_AT.timestamp())}"
    response.headers["Sunset"] = format_datetime(SUNSET_AT, usegmt=True)
    response.headers["Link"] = f'<{GUIDE}>; rel="sunset"'
    response.headers["Vary"] = "X-API-Version"
    return response
```

Register it in `create_app` **before** the request-ID middleware registration, so `request_id` stays the outermost middleware (last added): the ID lands on `request.state` before this middleware runs, and the 410 problem can carry it. Legacy paths count as v1 (they answer as v1, so they deprecate with it).

```bash
curl -si http://127.0.0.1:8000/v1/menu/1 | head -8
# HTTP/1.1 200 OK
# Deprecation: @1796083200
# Sunset: Tue, 01 Jun 2027 00:00:00 GMT
# Link: <https://mamaput.example/migration/v2>; rel="sunset"
```

And the sunset arithmetic, pinned: 1 December 2026 (`@1796083200`) to 1 June 2027 is 182 days — December 31, January 31, February 28 (2027 isn't a leap year), March 31, April 30, May 31.

## Seeing the retirement
<!-- bite: 043b6641-4a15-4bd3-abfa-a373acd8b378 -->

The schedule in one picture.

![Retiring v1: from 1 December 2026 every v1 answer carries Deprecation, Sunset and Link headers and usage is counted per version; from 1 June 2027, 182 days later, v1 answers 410 Gone with a problem pointing to the migration guide](../../../images/fa-deprecation.svg)

## The Python in this lesson
<!-- bite: ebab9657-3006-4c7e-8b87-fa774350c3b0 -->

1. **`Envelope[out_model]`**: A parameterised generic model built at runtime from the version's output class. `Envelope[DishOutV2].model_validate(...)` would check `data` against `DishOutV2`; as a `response_model`, FastAPI does that validation on every response and documents the component.
2. **`deprecated=version == 1`** on route decorators: FastAPI carries this into OpenAPI as `"deprecated": true` on v1 operations — the docs page strikes them through with no extra configuration.
3. **`format_datetime(SUNSET_AT, usegmt=True)`**: `email.utils` formats a datetime as an HTTP date (`Tue, 01 Jun 2027 00:00:00 GMT`), which is the format the `Sunset` header standard wants. Aware datetimes convert to GMT correctly.
4. **`int(DEPRECATED_AT.timestamp())`**: Seconds since the epoch — the `Deprecation` header's `@`-prefixed form. 1 December 2026 UTC is `@1796083200`.
5. **Middleware returning `send_problem(...)` directly**: The sunset 410 is answered by middleware, upstream of routing, so it cannot raise into the exception handlers (they sit inside the middleware stack). Building the problem with the same `send_problem` helper keeps one shape anyway; `request.state` is readable because the request-ID middleware wraps outside it.

## Your project so far
<!-- bite: 8125caab-4d19-4282-9910-62adf06f36d6 -->

```text
mama-put/
└── app/
    ├── factory.py        ← lifespan mounts legacy (v1), /v1 and /v2 router sets from
    │                        one pair of services; deprecated_v1 middleware registered
    │                        before request_id (which stays outermost)
    ├── menu/
    │   ├── versions.py   ← DishOutV1/V2, presenters, NewDishV2 (from Versioning 1)
    │   └── routes.py     ← create_menu_router(service, kitchen_only, version=...)
    ├── orders/
    │   ├── versions.py   ← OrderOutV1/V2, presenters
    │   └── routes.py     ← create_orders_router(service, version=...)
    └── shared/
        ├── envelope.py   ← NEW: Envelope[T] (data + optional meta)
        └── deprecated.py ← NEW: Deprecation/Sunset/Link headers; 410 after sunset
```

## Common mistakes
<!-- bite: 1bb82405-1532-4896-8ed0-a8806feb5acc -->

1. **Copying services per version.** Presenters and input models differ; services don't. Two service copies means every bug fix twice.
2. **Forgetting the legacy paths in the deprecation check.** Existing phones point at `/menu`, not `/v1/menu`; deprecating only the prefixed mount leaves the real traffic silent.
3. **No sunset date.** "Deprecated" with no end date means nobody moves.
4. **Answering 404 after sunset.** 410 Gone says "we know, on purpose"; 404 says "never heard of it". Clients deserve the honest one.
5. **Registering the deprecation middleware outside the request-ID middleware.** Then its 410 problem has no `requestId` in `state` yet. Registration order is the stack order (Errors 2's lesson, applied).

## Check your understanding
<!-- bite: c95f346e-236e-4c5b-81b4-e83023f2d500 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e42eec35" -->
   A service raises nothing; the v2 list route builds `{"data": [present_dish_v2(d) for d in dishes]}` against `response_model=Envelope[DishOutV2]`. A dish somehow carries an extra field. What happens?

   - [x] The response validates against `DishOutV2` and extra fields are stripped by the response model
   - [ ] The extra field leaks into the v2 response
   - [ ] FastAPI refuses to register a generic response model
   - [ ] The presenter is bypassed entirely

   <details><summary>Answer</summary>

   `response_model` is an output filter as well as documentation: only `DishOutV2`'s fields leave, in v2's shape, whatever the handler built.

   </details>

2. <!-- q: open id="8dffc43c" -->
   Why mount the v1 router twice (legacy paths and `/v1`) instead of only under `/v1`?

   <details><summary>Answer</summary>

   Existing phones point at `/menu`; moving them would break the clients versioning exists to protect. The legacy mount keeps answering as v1 (and deprecates with it), while `/v1` lets new code say the version out loud.

   </details>

3. <!-- q: exact id="6668b428" answer="410" -->
   v1's sunset date is 1 June 2027. A v1 request arrives on 2 June 2027. What should it get?

   <details><summary>Answer</summary>

   410 Gone, with a `version-retired` problem pointing at the migration guide — answered by the deprecation middleware before routing.

   </details>

4. <!-- q: exact id="1de5fedd" answer="42" -->
   Each mount carries 8 menu operations and 6 orders operations, and there are three mounts (legacy, `/v1`, `/v2`). How many operations does the generated OpenAPI document contain?

   <details><summary>Answer</summary>

   42: (8 + 6) × 3. Aliases duplicate operations in the document — API Docs 2's contract test pins this number on purpose.

   </details>

5. <!-- q: gap id="7dbb710f" answers="Vary" -->
   If a version were chosen by a request header, every response would need a ___ header naming that header, or shared caches could serve one version's answer to another version's client.

   <details><summary>Answer</summary>

   `Vary: X-API-Version`. It is set on v1 answers here even though Mama Put versions in the path — correct-by-default if header negotiation ever appears.

   </details>

6. <!-- q: exact id="491eb673" answer="182" -->
   v1 is deprecated on 1 December 2026 and sunsets on 1 June 2027. How many days do clients get to migrate?

   <details><summary>Answer</summary>

   182 days: December 31, January 31, February 28 (2027 isn't a leap year), March 31, April 30 and May 31.

   </details>

## Practice
<!-- bite: 3e84cc20-5b03-4c5b-a6e7-eb0fc8cf1198 -->

1. Move prices to kobo for real: write `migrations/006_price_kobo.sql`... this subject's numbering is already at `005` from Indexes and Query Plans 2, so yours might be `006_price_kobo.sql` — add `price_kobo integer`, fill it with `price_naira * 100`, make it `NOT NULL`, and drop `price_naira`; do the same for orders (`total_naira` → `total_kobo`). Change the internal `Dish`/`Order` models to kobo, update both presenters (v1 divides by 100, v2 shows as-is) and drop v2's `multiple_of=100` input constraint. From here on, the lessons use kobo.
2. Give each version its own allowed `fields`/sort names where they differ (`price_naira` in v1, `price` in v2), so `GET /v2/menu?fields=price_naira` is a 422 naming `fields` — the allow-lists from Listing 1, now per version.
3. Temporarily set `SUNSET_AT` to yesterday, restart, and confirm `/v1/menu/1` and legacy `/menu/1` answer 410 `version-retired` while `/v2/menu/1` still answers 200. Restore the date.

**Done when** v1 and v2 show the same dish correctly after the kobo migration, ₦1,499.50 can be created through v2 and shows as `1499.5` in v1, v1 responses carry `Deprecation` and `Sunset` headers, and the temporary-sunset test flips v1 to 410 and back.

## Before moving on
<!-- bite: 7aeff021-6257-4d61-833a-dd92df71e146 -->

Mama Put now runs two versions side by side from one pair of services, retires v1 on a published schedule, and counts its operations honestly (42, aliases included).

But nobody outside the team can *see* any of this without reading route code. The phone team is still asking on WhatsApp what v2 looks like. Every answer already exists — in the models FastAPI generates documents from.

**Next:** [[backend/frameworks/fastapi/03-designing-the-api-properly/023-api-docs-1|API Docs with OpenAPI 1]]. Schemas that describe themselves, response models that type the presenters, and a document that cannot fall out of date.

## Related
<!-- bite: 9c5c2b1e-1f04-4476-a2b2-3bc0bb389004 -->

- [[backend/frameworks/fastapi/03-designing-the-api-properly/021-versioning-1|Previous: Versioning 1]]
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — resources, and what a contract is

## About this lesson
<!-- bite: f0cef58d-65fb-4bcb-86e2-7063b566e284 -->

- **Not run yet:** written from [[backend/frameworks/express/03-designing-the-api-properly/022-versioning-2|Versioning 2]] in FastAPI idiom, and not run. Versioned routers are one factory called per version (presenter + `response_model=Envelope[Out]` + conditional create input), mounted three ways in the lifespan (legacy, `/v1`, `/v2`); deprecation and the 410 live in one middleware registered inside the request-ID middleware so `send_problem` can carry the ID. Live-check risks: generic `Envelope[Out]` as `response_model` per mount, `deprecated=True` kwarg propagation, double-mounting one router object, `format_datetime` output spelling, and the kobo practice migration numbering against your project (`006` here assumes `005` from Indexes 2 ran).
- **Level:** Intermediate. Lesson 22, part 2 of 2 on versioning, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers a router per version with typed response models, path versioning with a legacy v1 alias, the header way with `Vary`, the `Deprecation`, `Sunset` and `Link` headers, usage logging, and 410 after the sunset date.
