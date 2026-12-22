---
id: fd1d816b-55f2-4018-9fc6-0eb5a1904984
---

# Wiring Dependencies

**Wiring dependencies means handing each part of your app the things it needs (its dependencies) from the outside, instead of letting it grab them itself.**

## Before you start
<!-- bite: 4ee00f85-5b4f-4b6b-8273-dddacf5e190f -->

You should have the feature folders from [[backend/frameworks/fastapi/02-the-core-backend/005-structuring-a-fastapi-app|Structuring a FastAPI App]]: models, a repository, a service and routes for `menu/` and `orders/`, plus `app/factory.py`, `app/main.py` and `app/shared/`.

After this lesson you will be able to:

1. Turn a module that grabs its own dependencies into a factory function that receives them.
2. Write a composition root: one function in `main.py` that builds and connects everything.
3. Swap a real piece for a fake one without changing any other file, and say where FastAPI's own `Depends()` fits beside that.

## What wiring dependencies is
<!-- bite: 35bfcb87-c933-4389-ba15-3c3051d07bcd -->

Our files each have one job now, but the orders service still imports the real menu itself. So how do you give it a fake menu in a test, or a database connection later? You hand it what it needs, instead of letting it grab. FastAPI has a built-in mechanism for part of this — `Depends()`, which you met in Your First FastAPI Server — but `Depends()` solves per-request pieces. The long-lived pieces of this app (repositories, services) are built once at startup, and in this subject they are built by plain factory functions in one place, which is the only file that knows how the whole app fits together.

In this lesson every repository, service and router becomes a factory function that receives its dependencies, `main.py` becomes the one place that builds them, `factory.py`'s `create_app` receives the finished services, and we write our first test with a fake.

## Where we stopped
<!-- bite: d4804c14-ed8b-49d6-8640-beddd6797312 -->

Structuring a FastAPI App ended on these lines:

```python
# app/menu/service.py
menu_service = MenuService(InMemoryMenuRepository(SEED))

# app/orders/service.py
from app.menu.service import menu_service
orders_service = OrdersService(InMemoryOrdersRepository(), menu_service)
```

They look harmless. But they mean each service decides for itself *which* dependencies it uses, and the answer is always "the real ones, built at import time". Three problems come out of that:

1. **Testing.** To test "you can't order an unavailable dish", you want a fake menu with exactly one unavailable dish. You can't give it one, because the orders service imported the real menu.
2. **The database.** In Data with PostgreSQL 2 the repositories need a database connection. Where does each one get it? If every file builds its own at import time, you can't open the connection late, close it cleanly, or point tests at a different database.
3. **Hidden shape.** To know what the orders service depends on, you have to read its imports and its module bottom. Nothing in its constructor signature tells you — well, `__init__` does; the import at the bottom is the part that overrides it.

## Think of it like this
<!-- bite: 15918b85-1881-4680-9e5e-034c3fe8444e -->

Think of the cook in Mama's kitchen again. In Structuring a FastAPI App, the cook walked to the market himself every morning and bought whatever rice he found. If you wanted him to try a new rice, you had to change his route to the market.

Now Mama buys the ingredients and **hands** them to the cook when he arrives. The cook just cooks with what he's given. Want to try a new rice? Mama hands him a different bag. The cook doesn't change at all.

**Where the picture stops working.** In code, "handing over" happens once, when the app starts, not every morning. After that, every request uses the same pieces.

## Terms used in wiring
<!-- bite: cf07df3c-bce0-4956-b32f-006d05e39998 -->

1. **Dependency**: This is something a piece of code needs in order to work. The orders service needs the menu service and the orders repository. Those are its dependencies.
2. **Factory function**: This is a function that builds and returns something. `create_orders_service(orders_repository, menu_service)` builds an orders service from the dependencies you pass in.
3. **Dependency injection**: This is also called **DI**. It is the name for handing dependencies in from the outside instead of importing them inside. "Injection" sounds big; here it is just passing arguments to a constructor or a factory.
4. **Composition root**: This is the one place, usually at startup, where every real piece is built and connected. In our app it's `build_services()` in `main.py`.
5. **Fake**: This is a simple stand-in for a real dependency, used in tests. A fake menu service returns one hard-coded dish.
6. **Protocol**: This is a Python type that describes a shape — "anything with these methods" — without caring which class provides them. A repository **protocol** says what a menu repository must be able to do.

[[backend/04-structuring-a-backend/07-dependency-injection-1/index|Dependency Injection and Wiring]] explains the idea in any language. Here's the FastAPI way, which is two mechanisms that fit together: factories for the long-lived pieces, `Depends()` for the per-request ones.

## Step 1: describe what each piece needs
<!-- bite: 03792cb9-433e-4756-b516-a86630171986 -->

First, give each repository a protocol that says what it can do, not which class it is. In `app/menu/repository.py`, above the class:

```python
from typing import Protocol

class MenuRepository(Protocol):
    async def list(self) -> list[Dish]: ...
    async def find_by_id(self, dish_id: int) -> Dish | None: ...
    async def create(self, new_dish: NewDish) -> Dish: ...
    async def update(self, dish_id: int, changes: dict) -> Dish | None: ...
    async def remove(self, dish_id: int) -> bool: ...
```

This is a promise about behaviour: "anything that can do these five things is a menu repository". The in-memory class can. The PostgreSQL one in Data with PostgreSQL 2 will. A test fake can. The service will only ever see this protocol, never the class behind it. (The `...` bodies are Python's "no body here" — a protocol only declares, it never runs.)

## Step 2: turn modules into factories
<!-- bite: 5f2ca2fc-4004-4177-962f-966b7a73433d -->

`app/menu/repository.py` gains a factory in front of the class:

```python
def create_in_memory_menu_repository(seed: list[Dish] | None = None) -> InMemoryMenuRepository:
    return InMemoryMenuRepository(seed)
```

The service receives its repository through the protocol, and its factory says so:

```python
# app/menu/service.py
from app.menu.models import Dish, DishPatch, NewDish
from app.menu.repository import MenuRepository

class MenuService:
    def __init__(self, menu_repository: MenuRepository):
        self._menu_repository = menu_repository

    # ...the same five methods as Structuring a FastAPI App, unchanged...

def create_menu_service(menu_repository: MenuRepository) -> MenuService:
    return MenuService(menu_repository)
```

And the module-level instance is gone. Nothing in `service.py` builds anything any more; it only defines how to build.

And now the line that started all this. The orders service *receives* the menu. In `app/orders/service.py` the constructor already took it as a parameter; what changes is that the module stops filling that parameter in itself:

```python
from app.menu.service import MenuService
from app.orders.models import NewOrder, Order, OrderStatus
from app.orders.repository import OrdersRepository

class OrdersService:
    def __init__(self, orders_repository: OrdersRepository, menu_service: MenuService):
        self._orders_repository = orders_repository
        self._menu_service = menu_service

    # ...place(), get() and change_status(), unchanged...

def create_orders_service(orders_repository: OrdersRepository, menu_service: MenuService) -> OrdersService:
    return OrdersService(orders_repository, menu_service)
```

Read the imports now: the orders service borrows the *names* `MenuService` and `OrdersRepository` for its annotations. At runtime it still imports those modules (Python imports are real), but it no longer decides which objects fill the slots. Its parameters say, in one place, exactly what it needs — and, as the fake test below shows, Python's duck typing means a stand-in only has to *behave* like a menu service, not inherit from one.

## Step 3: routers receive their services
<!-- bite: a9a44159-5834-423f-b613-e369b6487a82 -->

The routes become a factory too. `app/menu/routes.py`:

```python
from fastapi import APIRouter, Depends, HTTPException, Response

from app.menu.models import Dish, DishPatch, NewDish
from app.menu.service import MenuService
from app.shared.kitchen_only import kitchen_only

def create_menu_router(menu_service: MenuService) -> APIRouter:
    menu_router = APIRouter(prefix="/menu", tags=["menu"])

    async def load_dish(dish_id: int) -> Dish:
        dish = await menu_service.get(dish_id)
        if dish is None:
            raise HTTPException(status_code=404, detail="Dish not found")
        return dish

    @menu_router.get("")
    async def list_menu(available: bool | None = None):
        return await menu_service.list(available)

    # ...specials, get_dish with Depends(load_dish), and the write routes
    # with dependencies=[Depends(kitchen_only)], exactly as before,
    # all using the menu_service parameter...

    return menu_router
```

The handlers inside don't change at all. They still say `await menu_service.list(...)`. The only difference is where `menu_service` came from: a parameter instead of an import. Notice `load_dish` moved inside the factory: it is a **closure**, a function that remembers the `menu_service` it was defined next to, so `Depends(load_dish)` still works while closing over the injected service.

`create_app` receives everything the routers need:

```python
# app/factory.py
from fastapi import FastAPI

from app.menu.routes import create_menu_router
from app.menu.service import MenuService
from app.orders.routes import create_orders_router
from app.orders.service import OrdersService
from app.shared.errors import not_found, server_error
from app.shared.log_requests import log_requests, stamp_response

def create_app(menu_service: MenuService, orders_service: OrdersService) -> FastAPI:
    app = FastAPI(title="Mama Put API")
    app.middleware("http")(log_requests)
    app.middleware("http")(stamp_response)
    app.include_router(create_menu_router(menu_service))
    app.include_router(create_orders_router(orders_service))
    app.exception_handler(404)(not_found)
    app.exception_handler(Exception)(server_error)
    return app
```

## Step 4: the composition root
<!-- bite: 7eecf8e3-4c53-4673-bb51-b6f346c81343 -->

Now everything receives and nothing grabs. Someone has to do the building. That's `main.py`, and only `main.py`:

```python
# app/main.py
from app.factory import create_app
from app.menu.repository import SEED, create_in_memory_menu_repository
from app.menu.service import create_menu_service
from app.orders.repository import create_in_memory_orders_repository
from app.orders.service import create_orders_service

def build_services():
    menu_repository = create_in_memory_menu_repository(SEED)
    orders_repository = create_in_memory_orders_repository()
    menu_service = create_menu_service(menu_repository)
    orders_service = create_orders_service(orders_repository, menu_service)
    return menu_service, orders_service

menu_service, orders_service = build_services()
app = create_app(menu_service, orders_service)
```

Read `build_services` from top to bottom and you're reading the app's whole wiring diagram: repositories first, then the services that use them, then the app that uses the services. It's the only place in the codebase that names a *real* implementation.

So when Data with PostgreSQL 2 brings PostgreSQL, this is the change:

```python
menu_repository = create_pg_menu_repository(pool)   # was create_in_memory_menu_repository(SEED)
```

One line, in one file. Every service, router and test carries on.

## Seeing the wiring
<!-- bite: 851597e7-c6da-423f-9126-62e32c07dd17 -->

Here is `build_services` as a picture. On the right, a test does its own wiring and hands the orders service a fake menu instead of the real one.

![The composition root: build_services in main.py makes the in-memory menu and orders repositories, hands the menu repository to create_menu_service, hands the orders repository and the menu service to create_orders_service, and both services go to create_app; a test hands create_orders_service a fake menu instead](../../../images/fa-wiring.svg)

## Where `Depends()` fits
<!-- bite: c78520ed-ac94-4f82-8800-ea460bea5d6c -->

You met `Depends()` in Your First FastAPI Server as DI with no container, and this lesson builds services without it. Both are the same idea at two lifetimes:

1. **Per-request pieces are `Depends()` functions.** `load_dish` and `kitchen_only` run fresh for each request that needs them (and FastAPI caches each one's result within that one request). A dependency that opens a database session per request belongs here — that is the `get_db` shape from the overview.
2. **Long-lived pieces are built once and handed over.** A service is one object for the whole process. Building it inside a `Depends` provider would give every request a *new* service (the cache is per-request, not app-wide), so we build them in `main.py` and hand them to router factories, as above. An equally FastAPI way is a provider that reads the services back off `app.state`, where `create_app` could store them; factories keep the wiring in one readable function, which is why this subject uses them.

And the test superpower from the overview still applies to the `Depends` pieces: `app.dependency_overrides[load_dish] = fake_load_dish` replaces a dependency for HTTP tests without touching app code. [[backend/frameworks/fastapi/04-who-can-do-what/034-testing-1|Testing 1]] uses it.

## What this buys you: a test with a fake
<!-- bite: 3a8771f3-6391-4864-be4e-8f3291d16679 -->

Here's the payoff from the first problem. This test needs no server and no real menu. Create `tests/__init__.py` (empty) and `tests/test_orders_service.py`:

```python
import asyncio

from app.menu.models import Dish
from app.orders.models import NewOrder
from app.orders.repository import create_in_memory_orders_repository
from app.orders.service import create_orders_service

class FakeMenuService:
    def __init__(self, dish: Dish | None):
        self._dish = dish
        self.calls = 0

    async def get(self, dish_id: int) -> Dish | None:
        self.calls += 1
        return self._dish

async def main():
    finished = Dish(id=9, name="Ofada rice", price_naira=2000, available=False)
    orders = create_orders_service(
        create_in_memory_orders_repository(), FakeMenuService(finished)
    )
    result = await orders.place(NewOrder(dish_id=9, quantity=1))
    assert result == (None, "dish-unavailable"), result
    print("orders service test: ok (a finished dish cannot be ordered)")

asyncio.run(main())
```

Run it as a module, from the project root:

```bash
uv run python -m tests.test_orders_service
# orders service test: ok (a finished dish cannot be ordered)
```

The fake menu does one thing: say "this dish exists, but it's finished". The test is about the orders rule and nothing else. `assert` is Python's built-in check: if the result is wrong, the script exits with an error instead of printing `ok`. In [[backend/frameworks/fastapi/04-who-can-do-what/034-testing-1|Testing 1]] this grows into a proper pytest suite with HTTP tests; today, plain asserts are enough to prove the wiring pays.

## Why not a container?
<!-- bite: 2df58d27-5114-4b65-b04e-cfeeadf3974b -->

Frameworks like NestJS and Spring have a **DI container**: a library that reads your classes and builds them in the right order automatically. FastAPI's `Depends()` is a deliberate half-step: it wires per-request pieces with no registration and no declarations to keep in step. For the long-lived pieces, `build_services` is ten readable lines that anyone can follow, with no magic. You don't need a container to do what a function with clear parameters already says out loud.

## The Python in this lesson
<!-- bite: d0755fec-1a66-4d24-9f5b-f3ae52caa12a -->

1. **`class MenuRepository(Protocol)`**: A protocol declares a shape: these methods, with these signatures. Any class with matching methods satisfies it, with no inheritance and no registration. Tools like mypy check the promise; at runtime the methods are never called on the protocol itself. This is Python's structural typing.
2. **`async def list(self) -> list[Dish]: ...`**: Inside a protocol, `...` (the Ellipsis literal) is the conventional empty body: "declared, not implemented". It is never executed.
3. **`def create_menu_service(menu_repository: MenuRepository) -> MenuService`**: A factory with annotated parameters and return type. The annotation is documentation the type checker enforces; at runtime, anything passed in is used as-is (see duck typing, below).
4. **Closures, again**: `load_dish` inside `create_menu_router` remembers the factory's `menu_service` parameter. Each call to the factory makes a new router whose handlers and dependencies close over that call's service. This is the same mechanism as the Express middleware logger's `started` variable.
5. **`asyncio.run(main())`**: This starts Python's asyncio event loop, runs the coroutine `main()` on it to completion, and exits with its result. It is the standard-library way to run async code from a script, and what a test file needs.
6. **`assert result == (None, "dish-unavailable"), result`**: The first part is the check; the second, after the comma, is the message shown if it fails. A failed assert raises `AssertionError`, so the command exits non-zero — a test that cannot fail silently.

## The Python in this lesson, continued
<!-- bite: aae0f97e-55ae-4792-8684-47d189979b75 -->

The rest of the Python this lesson used.

7. **Duck typing**: `FakeMenuService` does not inherit from `MenuService`. It works anyway, because Python calls `await menu_service.get(...)` by looking the method up on whatever object was passed. "If it walks like a duck…" — attributes and behaviour, not ancestry, decide. (A type checker would want the fake declared against a protocol; the runtime does not care, and this lesson stays runtime-honest about that.)
8. **`uv run python -m tests.test_orders_service`**: Running by `-m` module path puts the project root on the import path, which is what `from app.... import ...` needs. Running the file by path (`python tests/test_orders_service.py`) puts `tests/` first instead, and the `app` imports fail. Module runs are the habit.
9. **Return annotations on factories**: `-> MenuService` after the parameters is the return type. It costs one line and means the composition root's variables carry their types without being spelled twice.

## Common mistakes
<!-- bite: 1882aaf1-f277-4c99-9dd4-3a22624ff50b -->

1. **Half wiring.** The service receives a repository but still imports a global clock or config. Then that one thing can't be swapped. Pass it in too.
2. **Building dependencies inside handlers (or inside a `Depends` provider).** `create_menu_service(create_in_memory_menu_repository())` inside a handler runs on every request, and each request gets its own empty repository. Build once, at startup. `Depends` caching is per-request, so a provider does not save you here.
3. **Real implementations imported outside the composition root.** If a routes or service file imports `create_in_memory_menu_repository`, the wiring has leaked. The practice's `grep` is the check.
4. **Passing everything to everything.** Each factory should ask only for what it uses. A long parameter list is a sign the piece does too much.

## Check your understanding
<!-- bite: 4e41250c-8726-46ab-8379-4dc5c1f4a5f5 -->

1. <!-- q: mcq id="93eee45f" -->
   In a FastAPI app wired with factories, which file is allowed to import `create_in_memory_menu_repository` (tests aside)?

   - [x] `app/main.py`, the composition root
   - [ ] `app/menu/service.py`
   - [ ] `app/menu/routes.py`
   - [ ] Any file that needs dishes

   <details><summary>Answer</summary>

   Only the composition root decides which real implementation the app uses, so swapping one means changing one line in one file.

   </details>

2. <!-- q: open id="0f82be61" -->
   `orders/service.py` annotates a parameter with `MenuService`. Why does the fake in the test not need to inherit from `MenuService`?

   <details><summary>Answer</summary>

   Python is duck-typed at runtime: the orders service only calls `await menu_service.get(...)`, and any object with an async `get` that behaves that way works. The annotation documents the expected shape (and a type checker would want a protocol), but no inheritance is required for the call to run.

   </details>

3. <!-- q: mcq id="f24082cb" -->
   A `Depends` provider builds a fresh `MenuService(InMemoryMenuRepository(SEED))` each time it runs. What goes wrong?

   - [x] `Depends` results are cached per request only, so across requests each call gets a new service over a newly seeded repository — dishes added in one request vanish in the next
   - [ ] Nothing; it's just slower
   - [ ] FastAPI refuses to run a provider that constructs objects
   - [ ] The provider runs once per process, so this is actually fine

   <details><summary>Answer</summary>

   Per-request caching shares a dependency within one request, not across them. Long-lived services belong in each other's constructors via the composition root, built once at startup.

   </details>

4. <!-- q: gap id="59319c8a" answers="composition" -->
   The one place at startup where every real piece is built and connected is called the ___ root.

   <details><summary>Answer</summary>

   The composition root. In Mama Put API it's `build_services()` in `app/main.py`.

   </details>

5. <!-- q: open id="6bdfacfa" -->
   Before wiring, the orders service imported the real menu service. What would you have had to do to test "you can't order a finished dish" with a fake menu?

   <details><summary>Answer</summary>

   Something awkward: change the import for the test (and remember to change it back), or patch the module attribute and hope nothing else imported it first. With wiring you just pass a different object to `create_orders_service`.

   </details>

## Practice
<!-- bite: 88fce961-7750-4035-ad94-9113bd115f5f -->

1. Pass the staff key in through the wiring instead of hardcoding `"jollof123"` in `app/shared/kitchen_only.py`: make it `create_kitchen_only(staff_key: str)`, which returns the dependency function, and thread it through `create_app` and `create_menu_router` from `main.py`, where the key is written once.
2. Write one more test with a fake menu: ordering 21 plates gives `(None, "bad-quantity")`, and the fake menu's `get` is never called. (The test file's `FakeMenuService` already counts its calls in `self.calls` — assert it is still `0`.)

**Done when** `grep -rn "create_in_memory" app` shows matches only in `app/main.py`, and `uv run python -m tests.test_orders_service` passes both tests.

## Your project so far
<!-- bite: 3995dc34-bc0e-4409-9167-aab97b6a849c -->

```text
mama-put/
├── pyproject.toml
├── uv.lock
├── app/
│   ├── main.py                 ← build_services(): the composition root
│   ├── factory.py              ← create_app(menu_service, orders_service)
│   ├── menu/
│   │   ├── models.py           ← Dish, NewDish, DishPatch
│   │   ├── repository.py       ← MenuRepository protocol, InMemoryMenuRepository,
│   │   │                         create_in_memory_menu_repository(SEED)
│   │   ├── service.py          ← MenuService, create_menu_service(repository)
│   │   └── routes.py           ← create_menu_router(menu_service)
│   ├── orders/
│   │   ├── models.py           ← Order, OrderStatus, NewOrder, StatusPatch
│   │   ├── repository.py       ← OrdersRepository protocol + in-memory factory
│   │   ├── service.py          ← OrdersService, create_orders_service(repo, menu)
│   │   └── routes.py           ← create_orders_router(orders_service)
│   └── shared/
│       ├── log_requests.py
│       ├── kitchen_only.py     ← create_kitchen_only(staff_key) after the practice
│       └── errors.py
└── tests/
    ├── __init__.py
    └── test_orders_service.py  ← the first tests, using a fake menu
```

What changed since Structuring a FastAPI App: every `create...` is now a function that **receives** its dependencies, and `main.py` is the only file that builds the real ones. Tests live at the project root under `tests/`, run as modules.

## Before moving on
<!-- bite: 08e8beee-1934-4139-b835-1dab60901ff3 -->

Every piece of Mama Put API now receives what it needs, and `main.py` is the one place that builds and connects it all. That made our first real test possible.

Now remember the holes from [[backend/frameworks/fastapi/02-the-core-backend/003-routing|Routing]]? We still trust more of the client than we should. A body model refuses a missing `name`, but a price of `-5`, a quantity of `0`, and a 400-character name all parse fine, and `available` as text is coerced without anyone deciding the rules. Wiring made the inside of the app clean. Now we have to guard the door properly.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/007-validation-1|Input Validation 1]]. Every request is described, checked and cleaned before any of our code trusts it.

## Related
<!-- bite: bdce4527-6744-47ec-a0bd-d1e5949cd9b1 -->

- [[backend/04-structuring-a-backend/07-dependency-injection-1/index|Dependency Injection and Wiring]] — the idea in every language
- [[backend/frameworks/fastapi/02-the-core-backend/005-structuring-a-fastapi-app|Previous: Structuring a FastAPI App]]

## About this lesson
<!-- bite: 17dd2155-31a0-41ef-99ec-2da7305498e3 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] in FastAPI idiom, adapted to this subject's real state (factories plus `Depends()` for per-request pieces, where Express has factories alone), and not run. Compile risks on the live-check list: the router factories closing over services for `Depends(load_dish)`, and running the test as `uv run python -m tests.test_orders_service`.
- **Level:** Intermediate. Lesson 06 of [[backend/frameworks/fastapi/index|FastAPI]]. Covers repository protocols, factory functions for repositories, services and routers, the composition root in `main.py`, where `Depends()` fits beside factories, and a first test with a fake.
