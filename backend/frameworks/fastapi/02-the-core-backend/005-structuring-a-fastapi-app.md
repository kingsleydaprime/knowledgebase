---
id: b9edabe9-1b1d-46e8-bd95-0c4210b54977
---

# Structuring a FastAPI App

**Structuring an app means deciding which code goes in which file, so that each file has one job and you can find, change and test things without reading everything.**

## Before you start
<!-- bite: 952893bd-1b8c-4e59-b7ae-31c83bf54a67 -->

You should have the menu router, the orders router, the `load_dish` and `kitchen_only` dependencies, and the two middlewares from [[backend/frameworks/fastapi/02-the-core-backend/004-middleware|Middleware]].

After this lesson you will be able to:

1. Split a FastAPI app into feature folders.
2. Explain the job of a routes file, a service and a repository, and keep each to its job.
3. Separate "build the app" (`factory.py`) from "the object uvicorn serves" (`main.py`), and say why that matters.

## What structuring an app is
<!-- bite: c0a58c7f-3ae6-4b05-9eec-f9d166c89995 -->

Everything we've built lives in one `main.py`, and it's getting crowded. FastAPI will happily run it like that forever. So how should the code be split up, and who decides? In FastAPI, you do. FastAPI doesn't decide this for you. It will run a 2,000-line `main.py` just as happily as a tidy project, so the structure is your job, and the earlier you do it, the cheaper it is.

In this lesson Mama Put API gets feature folders (`menu/`, `orders/`), three layers in each (routes, service, repository), a `shared/` folder for the pieces both features use, and a `factory.py` that builds the app where `main.py` used to do everything.

## Where we stopped
<!-- bite: 6c7565da-a0ea-4dd3-823e-452457d995a1 -->

Open `app/main.py`. Everything is in there: the models, the dishes list, the orders list, the middlewares, `load_dish`, `kitchen_only`, two routers, the 404 and error handlers. It works. But try to answer these quickly:

1. Where is the rule "you can't order a dish that isn't available"?
2. If Mama moves the menu into a database, which lines change?
3. How would you test the price total without starting a server?

In one big file, the answers are "somewhere", "lots of them, all over" and "you can't, really". Good structure turns each answer into one file.

## Think of it like this
<!-- bite: 19681b90-ab4c-42d7-b396-7f9b853f6d2f -->

Mama Put has grown. She now has a proper kitchen with three people:

1. **The waiter** takes the order from the customer and brings back the plate. He doesn't cook and doesn't know where the rice is stored.
2. **The cook** knows the rules: how much a plate costs, that you can't sell jollof once the pot is finished, that nobody gets 50 plates at once.
3. **The storekeeper** knows where everything is kept and fetches it. He doesn't care who ordered or why.

When Mama buys a bigger freezer, only the storekeeper's job changes. The waiter and the cook carry on as before.

**Where the picture stops working.** Real staff can talk to anyone. In code, we'll be strict: the waiter only talks to the cook, and the cook only talks to the storekeeper. That one-way line is what keeps changes small.

## Terms used in structuring
<!-- bite: 094b03c8-c346-48c7-85f1-1a6905dfef4b -->

1. **Layer**: This is a group of code with one kind of job. We'll use three layers, and each one only calls the layer below it.
2. **Routes file**: This is the waiter. It is also called the **controller** in many frameworks. It declares the paths, reads the typed parameters, calls a service, and turns the result into a response. It knows about HTTP. It doesn't know business rules.
3. **Service**: This is the cook. It holds the business rules ("total is price times quantity", "can't order an unavailable dish"). It knows nothing about requests, responses or status codes.
4. **Repository**: This is the storekeeper. It saves and fetches data. Today that's a list attached to a repository object; in Data with PostgreSQL 2 it's PostgreSQL. Nothing above it should care which.
5. **Feature folder**: This is also called a **feature package**. It is one folder per part of the business (`menu/`, `orders/`), holding that feature's models, routes, service and repository together.

[[backend/04-structuring-a-backend/01-layers-1/index|Layers: Controllers, Services, Repositories]] explains these ideas for any framework. Here we do them the FastAPI way.

## Seeing the layers
<!-- bite: 8a5d6460-41c9-4450-b7e5-826fe9faa80f -->

Here are the three layers for the menu. Each one only calls the one below it, and only the bottom one knows where the dishes are really kept.

![Three layers: main.py builds the app object uvicorn serves, factory.create_app puts middleware and routers in order, menu/routes.py is the waiter which reads typed parameters and returns dishes, menu/service.py is the cook with the rules and no HTTP, menu/repository.py is the storekeeper holding the list today and PostgreSQL in Data with PostgreSQL 2; orders/service.py asks the menu service, never the menu repository](../../../images/fa-layers.svg)

## The shape we're aiming for
<!-- bite: 29d8b28b-c056-48df-b032-c7ae00df5116 -->

```text
mama-put/
└── app/
    ├── main.py               ← app = create_app() (the object uvicorn serves)
    ├── factory.py            ← builds the FastAPI app: middleware, routers, handlers
    ├── menu/
    │   ├── __init__.py
    │   ├── models.py
    │   ├── repository.py
    │   ├── service.py
    │   └── routes.py
    ├── orders/
    │   ├── __init__.py
    │   ├── models.py
    │   ├── repository.py
    │   ├── service.py
    │   └── routes.py
    └── shared/
        ├── __init__.py
        ├── log_requests.py
        ├── kitchen_only.py
        └── errors.py
```

Why folders by **feature** and not by layer (one `routes/` folder, one `services/` folder)? Because when Mama asks "change how orders work", everything you need is in `orders/`. With layer folders you'd open three folders to change one feature. [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|Organising by Layer vs by Feature]] has the full argument.

Let's build it from the bottom up, starting with the storekeeper.

## The repository: where data lives
<!-- bite: ce6b5447-6ff4-4c0f-8573-6f81253301ad -->

`app/menu/models.py` — the Dish model from Routing moves here, with `NewDish` and `DishPatch` beside it (their code is unchanged; the file is their new home).

`app/menu/repository.py`:

```python
from app.menu.models import Dish, NewDish

SEED = [
    Dish(id=1, name="Jollof rice", price_naira=1500),
    Dish(id=2, name="Beans and plantain", price_naira=1200),
    Dish(id=3, name="Pounded yam and egusi", price_naira=2500, available=False),
]

class InMemoryMenuRepository:
    def __init__(self, seed: list[Dish] | None = None):
        self._dishes = list(seed or [])
        self._next_id = max((dish.id for dish in self._dishes), default=0) + 1

    async def list(self) -> list[Dish]:
        return list(self._dishes)

    async def find_by_id(self, dish_id: int) -> Dish | None:
        for dish in self._dishes:
            if dish.id == dish_id:
                return dish
        return None

    async def create(self, new_dish: NewDish) -> Dish:
        dish = Dish(id=self._next_id, name=new_dish.name, price_naira=new_dish.price_naira)
        self._next_id += 1
        self._dishes.append(dish)
        return dish

    async def update(self, dish_id: int, changes: dict) -> Dish | None:
        dish = await self.find_by_id(dish_id)
        if dish is None:
            return None
        for field, value in changes.items():
            setattr(dish, field, value)
        return dish

    async def remove(self, dish_id: int) -> bool:
        dish = await self.find_by_id(dish_id)
        if dish is None:
            return False
        self._dishes.remove(dish)
        return True
```

Why `async`, when a list is instant? Because a database is *not* instant: every database call is awaited work. If the repository is async from day one, then when we swap the list for PostgreSQL in Data with PostgreSQL 2, nothing that calls it has to change. We're shaping the storekeeper's job for the freezer we know is coming. (These are `async def` methods that never await anything — legal Python, and exactly the shape the database version needs.)

Notice what it **doesn't** do: no `Request`, no `Response`, no status codes, no rules. Just save and fetch. And notice the `_dishes` name: the leading underscore is Python's way of saying "private to this object". Outside code goes through the five methods or not at all.

## The service: where the rules live
<!-- bite: ece0d071-8059-4c7a-8d9c-a8dda2f96b9e -->

`app/menu/service.py`:

```python
from app.menu.models import Dish, DishPatch, NewDish
from app.menu.repository import SEED, InMemoryMenuRepository

class MenuService:
    def __init__(self, menu_repository: InMemoryMenuRepository):
        self._menu_repository = menu_repository

    async def list(self, only_available: bool | None) -> list[Dish]:
        dishes = await self._menu_repository.list()
        if only_available is None:
            return dishes
        return [dish for dish in dishes if dish.available is only_available]

    async def specials(self) -> list[Dish]:
        return [dish for dish in await self.list(None) if dish.price_naira < 1500]

    async def get(self, dish_id: int) -> Dish | None:
        return await self._menu_repository.find_by_id(dish_id)

    async def add(self, new_dish: NewDish) -> Dish:
        return await self._menu_repository.create(new_dish)

    async def change(self, dish_id: int, patch: DishPatch) -> Dish | None:
        return await self._menu_repository.update(
            dish_id, patch.model_dump(exclude_unset=True)
        )

    async def remove(self, dish_id: int) -> bool:
        return await self._menu_repository.remove(dish_id)

menu_service = MenuService(InMemoryMenuRepository(SEED))
```

That last line builds the one real menu service the app uses, seeded with today's three dishes. Hold on to the problem it creates — the service file reaching out and grabbing its own repository — because [[backend/frameworks/fastapi/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] is entirely about it.

The menu service is thin, because the menu has few rules. That's fine. The orders service is where the cook really works.

`app/orders/models.py`:

```python
from typing import Literal

from pydantic import BaseModel

OrderStatus = Literal["pending", "ready", "collected"]

class Order(BaseModel):
    id: int
    dish_id: int
    quantity: int
    total_naira: int
    status: OrderStatus = "pending"

class NewOrder(BaseModel):
    dish_id: int
    quantity: int

class StatusPatch(BaseModel):
    status: OrderStatus
```

`app/orders/service.py` (its repository mirrors the menu one, with `create`, `find_by_id`, a `list_all` and `update_status`; write it as the practice, or copy the menu repository and adjust):

```python
from app.menu.service import menu_service
from app.orders.models import NewOrder, Order, OrderStatus
from app.orders.repository import InMemoryOrdersRepository

class OrdersService:
    def __init__(self, orders_repository: InMemoryOrdersRepository, menu_service):
        self._orders_repository = orders_repository
        self._menu_service = menu_service

    async def place(self, new_order: NewOrder) -> tuple[Order | None, str | None]:
        if not 1 <= new_order.quantity <= 20:
            return None, "bad-quantity"
        dish = await self._menu_service.get(new_order.dish_id)
        if dish is None:
            return None, "dish-not-found"
        if not dish.available:
            return None, "dish-unavailable"
        order = await self._orders_repository.create(
            dish_id=new_order.dish_id,
            quantity=new_order.quantity,
            total_naira=dish.price_naira * new_order.quantity,
        )
        return order, None

    async def get(self, order_id: int) -> Order | None:
        return await self._orders_repository.find_by_id(order_id)

    async def change_status(self, order_id: int, status: OrderStatus) -> Order | None:
        return await self._orders_repository.update_status(order_id, status)

orders_service = OrdersService(InMemoryOrdersRepository(), menu_service)
```

Now you can point at the rules. "No more than 20 plates" is in one place. "Total is price times quantity" is in one place. And there isn't a single `HTTPException` here. The service says *what went wrong* ("dish-unavailable") and leaves it to the waiter to decide how to say that in HTTP.

One more rule worth noticing: the orders service asks the **menu service** for the dish. It doesn't reach into the menu repository. Features talk to each other through their services, so the menu's rules (like "only available dishes") can't be skipped by accident.

## The routes: talking HTTP
<!-- bite: 4197729e-34a1-480a-9537-e7014be1ce09 -->

`app/menu/routes.py`:

```python
from fastapi import APIRouter, Depends, HTTPException, Response

from app.menu.models import Dish, DishPatch, NewDish
from app.menu.service import menu_service
from app.shared.kitchen_only import kitchen_only

menu_router = APIRouter(prefix="/menu", tags=["menu"])

async def load_dish(dish_id: int) -> Dish:
    dish = await menu_service.get(dish_id)
    if dish is None:
        raise HTTPException(status_code=404, detail="Dish not found")
    return dish

@menu_router.get("")
async def list_menu(available: bool | None = None):
    return await menu_service.list(available)

@menu_router.get("/specials")
async def specials():
    return await menu_service.specials()

@menu_router.get("/{dish_id}")
async def get_dish(dish: Dish = Depends(load_dish)):
    return dish

@menu_router.post("", status_code=201, dependencies=[Depends(kitchen_only)])
async def add_dish(new_dish: NewDish, response: Response):
    dish = await menu_service.add(new_dish)
    response.headers["Location"] = f"/menu/{dish.id}"
    return dish

@menu_router.patch("/{dish_id}", dependencies=[Depends(kitchen_only)])
async def change_dish(patch: DishPatch, dish: Dish = Depends(load_dish)):
    return await menu_service.change(dish.id, patch)

@menu_router.delete("/{dish_id}", status_code=204, dependencies=[Depends(kitchen_only)])
async def remove_dish(dish: Dish = Depends(load_dish)):
    await menu_service.remove(dish.id)
    return Response(status_code=204)
```

And the waiter for orders, turning each service reason into a status code:

```python
# app/orders/routes.py
from fastapi import APIRouter, Depends, HTTPException, Response

from app.orders.models import NewOrder, StatusPatch
from app.orders.service import orders_service

orders_router = APIRouter(prefix="/orders", tags=["orders"])

@orders_router.post("", status_code=201)
async def place_order(new_order: NewOrder, response: Response):
    order, reason = await orders_service.place(new_order)
    if reason == "dish-not-found":
        raise HTTPException(status_code=404, detail="Dish not found")
    if reason is not None:
        raise HTTPException(status_code=422, detail=reason)
    response.headers["Location"] = f"/orders/{order.id}"
    return order
```

`422 Unprocessable Content` means "I understood your request, but I can't do it": the dish exists but the pot is finished. The handlers are `async` now, because services return awaited work — and remember the blocking trap: everything these call is awaited, never a blocking call inside `async def`. [[backend/frameworks/fastapi/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]] gives the reasons proper business kinds and one response shape.

## Building the app vs the object uvicorn serves
<!-- bite: 7acfd712-ff71-4c91-8ea4-aae8600305b7 -->

`app/shared/log_requests.py` holds the two middleware functions from Middleware (now plain functions, no decorator), `app/shared/kitchen_only.py` holds `kitchen_only`, and `app/shared/errors.py` holds the `not_found` and `server_error` handler functions. (Python filenames spell words with underscores, never dashes: modules are imported by dotted name, and a dash is not a name character.)

`app/factory.py`:

```python
from fastapi import FastAPI

from app.menu.routes import menu_router
from app.orders.routes import orders_router
from app.shared.errors import not_found, server_error
from app.shared.log_requests import log_requests, stamp_response

def create_app() -> FastAPI:
    app = FastAPI(title="Mama Put API")
    app.middleware("http")(log_requests)
    app.middleware("http")(stamp_response)
    app.include_router(menu_router)
    app.include_router(orders_router)
    app.exception_handler(404)(not_found)
    app.exception_handler(Exception)(server_error)
    return app
```

And `app/main.py` shrinks to two lines:

```python
from app.factory import create_app

app = create_app()
```

Why two files? Because `create_app()` *builds* the app without *starting* it. In FastAPI nothing in your code listens on a port — uvicorn does that, loading the `app` object from `main.py`. A test can call `create_app()` and send it requests with no port and no network (Testing 1 does exactly that). And `factory.py` now reads like a table of contents: open it and see the whole app's order in ten lines.

One naming note: the folder is called `app` and the variable in `factory.py` is also `app`. That's fine — imports are absolute (`from app.menu.routes import ...`) and resolved before the function runs — but it is why the builder lives in `factory.py` and not in an `app/app.py`, which reads as a riddle.

## The Python in this lesson
<!-- bite: d44bfa91-0bb2-4429-9d34-c3fa2be465b0 -->

1. **`class MenuService:` and `def __init__(self, ...)`**: A class groups behaviour around its data. `__init__` runs when an object is built; `self` is the object being built, passed automatically to every method. The service stores its repository as `self._menu_repository`, set once here.
2. **The leading underscore, `self._dishes`**: This is a convention, not a lock: "private to this object; callers use the methods". Python lets you break it, and style (and reviews) say don't.
3. **`async def list(self) -> list[Dish]`**: An async method returns a **coroutine** — work that finishes when awaited. Callers write `await menu_repository.list()`. The `-> list[Dish]` after the parameters is the return annotation.
4. **`Dish | None`**: `None` is Python's "there is no value", like `null` elsewhere. "A Dish or None" says find-or-nothing out loud, and callers must handle the nothing.
5. **`from app.menu.models import Dish`**: An **absolute import**: it names the full dotted path from the project root, which is why every command runs from `mama-put/` (uv does this for you with `uv run`). Relative imports (`from .models import ...`) also exist; absolute ones keep the wiring visible.
6. **`menu_service = MenuService(InMemoryMenuRepository(SEED))`**: A **module-level instance**: built once when the module is first imported, then shared by every import of it. That sharing is convenient and is also the problem Wiring Dependencies removes.

## The Python in this lesson, continued
<!-- bite: f8a182bb-f559-4717-a6a8-60daaea45a4e -->

The rest of the Python this lesson used.

7. **`tuple[Order | None, str | None]`**: A generic tuple type: a pair whose first item is an Order-or-nothing and whose second is a reason-or-nothing. `place` always returns exactly one of the two filled — the Python shape of Express's discriminated result.
8. **`Literal["pending", "ready", "collected"]`**: A type made of exact values. An `OrderStatus` can only ever be one of those three strings; `"cooking"` would be refused by the body parser at the door.
9. **`max((dish.id for dish in self._dishes), default=0)`**: `max` over a **generator expression** — values produced one at a time — with a fallback for an empty sequence. Here it finds the highest existing ID so the next one is free.
10. **`list(seed or [])`**: `seed or []` means "the seed, unless it's `None` or empty, then an empty list". `list(...)` copies it, so the caller's list and the repository's list are different objects.

## Common mistakes
<!-- bite: a95ca859-ee02-41d6-8d01-e353fb6df47d -->

1. **Business rules in route files.** If you see `if quantity > 20` next to `HTTPException`, it's in the wrong layer.
2. **`Request` or `Response` inside a service.** The service then only works inside a request, and you can't test it or call it from a background job.
3. **One feature reaching into another's repository.** Ask the other feature's service instead.
4. **Circular imports.** If `orders/service.py` imports from `menu/routes.py` (or the two features import each other), Python reports a partially-initialised module at import time. The one-way rule — routes → service → repository, features → other services — is what prevents it.
5. **A `utils/` folder that eats everything.** "Shared" is only for things used by several features, like the error handlers. A dumping-ground module hides ownership.

## Check your understanding
<!-- bite: 2e39724e-c85d-4e98-a167-208e8dc841e3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f4dff86e" -->
   Mama decides orders over 10 plates get 10% off. In an app with feature folders and three layers, which file changes?

   - [x] `orders/service.py`
   - [ ] `orders/routes.py`
   - [ ] `orders/repository.py`
   - [ ] `factory.py`

   <details><summary>Answer</summary>

   It's a business rule, and business rules live in the service.

   </details>

2. <!-- q: mcq id="a8655315" -->
   The menu moves from an in-memory list to PostgreSQL. The repository's methods were `async` from the start. Which file has to change?

   - [x] Only `menu/repository.py`
   - [ ] The repository and the service
   - [ ] The repository, the service and the routes
   - [ ] Every file that mentions a dish

   <details><summary>Answer</summary>

   Only the storekeeper changes. Because the repository already returned awaitable work, the service and routes don't notice the difference.

   </details>

3. <!-- q: open id="aab18a8b" -->
   An orders service finds the dish is finished. Why should it return `(None, "dish-unavailable")` instead of raising `HTTPException(422, ...)` itself?

   <details><summary>Answer</summary>

   A service doesn't know about HTTP. It says what went wrong in business words, and the routes file decides that "unavailable" means 422. The same service can then be called from a test or a background job, where there's no response at all.

   </details>

4. <!-- q: mcq id="a1e103d0" -->
   Why does `factory.py` expose `create_app()` and leave the serving to uvicorn loading `app` from `main.py`?

   - [x] So tests can build the app and send it requests without opening a real port; your code never listens, uvicorn does
   - [ ] Because FastAPI cannot be imported from inside a function
   - [ ] So the app starts faster
   - [ ] Because uvicorn only loads files called `main.py`

   <details><summary>Answer</summary>

   Building and starting are separate jobs. In FastAPI the split is even cleaner than in Express: your code only ever builds the `app` object, and uvicorn (the server program) is what listens. A test calls `create_app()` and talks to the object directly.

   </details>

5. <!-- q: gap id="d9012a41" answers="feature" -->
   Folders like `menu/` and `orders/`, each holding its own models, routes, service and repository, are called ___ folders.

   <details><summary>Answer</summary>

   Feature folders. When Mama says "change how orders work", everything you need is in `orders/`.

   </details>

## Practice
<!-- bite: 5aca3bd8-bf11-4bd1-a040-232c9841485e -->

1. Finish the split: write `app/orders/repository.py` (create, find_by_id, list_all, update_status — mirror the menu repository), and the orders routes for `GET /orders/{order_id}` and `PATCH /orders/{order_id}/status`.
2. Add the rule "an order can only go pending → ready → collected, never backwards" in `orders/service.py` (return a `"bad-transition"` reason the way `place` returns its reasons), and answer 409 for it in the routes file.

**Done when** marking a collected order as "pending" gets 409, `grep -rn "HTTPException" app/orders/service.py app/menu/service.py` finds nothing (route files still may), and `curl` shows the orders routes working through the new structure.

## Your project so far
<!-- bite: dcf2e057-9f33-41ae-99c0-decc3001ad69 -->

```text
mama-put/
├── pyproject.toml
├── uv.lock
└── app/
    ├── main.py                 ← app = create_app()
    ├── factory.py              ← create_app(): middleware and routers in order
    ├── menu/
    │   ├── models.py           ← Dish, NewDish, DishPatch
    │   ├── repository.py       ← InMemoryMenuRepository over a private list
    │   ├── service.py          ← MenuService, and the shared menu_service
    │   └── routes.py           ← menu_router, load_dish, HTTP in and out
    ├── orders/
    │   ├── models.py           ← Order, OrderStatus, NewOrder, StatusPatch
    │   ├── repository.py       ← the orders list (from the practice)
    │   ├── service.py          ← OrdersService.place(): the rules, and orders_service
    │   └── routes.py           ← orders_router, service reasons → status codes
    └── shared/
        ├── log_requests.py     ← the request logger and the response stamper
        ├── kitchen_only.py     ← the staff-key dependency
        └── errors.py           ← the 404 and 500 handler functions
```

Each file now has one job. Only `routes.py`, `factory.py` and `shared/` know FastAPI's request objects; services and repositories don't.

## Before moving on
<!-- bite: 91d04197-c7b3-4a45-915b-a25f5d98e9f5 -->

Each file now has one job: routes talk HTTP, services hold rules, repositories hold data, and `factory.py` puts them in order.

But look at this line in `orders/service.py`: `from app.menu.service import menu_service`. The orders service grabs its own dependency. So in a test, how do you give it a fake menu? Or in Data with PostgreSQL 2, a repository that needs a database connection? You'd have to change the imports. The fix is to *hand* each piece what it needs instead of letting it grab.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]]. Each piece receives what it needs, and one place at startup builds them all.

## Related
<!-- bite: d7d3dbd1-e5ac-46cb-a3ba-ecbecc9f6f2c -->

- [[backend/04-structuring-a-backend/01-layers-1/index|Layers: Controllers, Services, Repositories]]
- [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|Organising by Layer vs by Feature]]
- [[backend/frameworks/fastapi/02-the-core-backend/004-middleware|Previous: Middleware]]

## About this lesson
<!-- bite: f69c879e-de9d-47a8-9f6b-b98c4bc73dee -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/005-structuring-an-express-app|Structuring an Express App]] in FastAPI idiom, adapted to this subject's real state (a `factory.py` builds the app and uvicorn serves `main.py`'s object, because FastAPI code never listens), and not run. Compile risks on the live-check list: the module-level service instances and their import order, and `app.middleware("http")(fn)` registration as written.
- **Level:** Intermediate. Part of [[backend/frameworks/fastapi/index|FastAPI]]. Covers feature folders, the three layers, async repositories ahead of a database, service results instead of HTTP inside services, and the `factory.py` / `main.py` split.
