---
id: 6173693b-a1e9-43ac-bfd7-dbad8bf25ada
---

# Wiring Dependencies

**Wiring dependencies means handing each part of your app the things it needs (its dependencies) from the outside, instead of letting it grab them itself.**

## Before you start
<!-- bite: 800789e0-58ab-45aa-9a3b-feb008647f32 -->

You should have the feature folders from [[backend/frameworks/flask/02-the-core-backend/005-structuring-a-flask-app|Structuring a Flask App]]: a repository, a service and a routes file with a Blueprint for `menu/` and `orders/`, plus `app/main.py` and `app/shared/`.

After this lesson you will be able to:

1. Turn a module that grabs its own dependencies into a factory function that receives them.
2. Write a composition root inside `create_app()`: one function that builds and connects everything.
3. Swap a real piece for a fake one without changing any other file, and say where Flask's anchoring choices (`g`, `current_app.extensions`, blueprint-factory closures) stand next to FastAPI's `Depends()`.

## What wiring dependencies is
<!-- bite: fa4ed21d-dadd-40af-9014-13a2a549d42d -->

Our files each have one job now, but the orders service still imports the real menu itself. So how do you give it a fake menu in a test, or a database connection later? You hand it what it needs, instead of letting it grab. Flask gives you no dependency-injection system for this — no `Depends()`, no container — so this lesson names the three anchoring choices Flask code actually has, and picks one on purpose. FastAPI has a built-in mechanism for part of this — `Depends()`, which solves per-request pieces by having the framework resolve them. Flask has no resolver at all: nothing runs your providers, caches their results per request, or lets a test override them by name. The long-lived pieces of this app (repositories, services) are built once at startup either way, and in this subject they are built by plain factory functions in one place, which is the only file that knows how the whole app fits together.

In this lesson every repository, service and blueprint becomes a factory function that receives its dependencies, `create_app()` in `main.py` becomes the builder that connects them, and we write our first test with a fake.

## Where we stopped
<!-- bite: 2eb9fb33-cb0f-43da-bf06-959d124e3cea -->

Structuring a Flask App ended on these lines:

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
<!-- bite: 4c1203bf-c1e3-4cf1-9f59-66fd999db29c -->

Think of the cook in Mama's kitchen again. In Structuring a Flask App, the cook walked to the market himself every morning and bought whatever rice he found. If you wanted him to try a new rice, you had to change his route to the market.

Now Mama buys the ingredients and **hands** them to the cook when he arrives. The cook just cooks with what he's given. Want to try a new rice? Mama hands him a different bag. The cook doesn't change at all.

**Where the picture stops working.** In code, "handing over" happens once, when the app starts, not every morning. After that, every request uses the same pieces — in Flask, the same app object and the same services hanging off it, which is exactly why the factory is the natural place for the handing-over to live.

## Terms used in wiring
<!-- bite: 00b0b857-7bf1-45a4-95ca-5e163c71f3ce -->

1. **Dependency**: This is something a piece of code needs in order to work. The orders service needs the menu service and the orders repository. Those are its dependencies.
2. **Factory function**: This is a function that builds and returns something. `create_orders_service(orders_repository, menu_service)` builds an orders service from the dependencies you pass in. `create_app()` is itself a factory function, for the whole app.
3. **Dependency injection**: This is also called **DI**. It is the name for handing dependencies in from the outside instead of importing them inside. "Injection" sounds big; here it is just passing arguments to a constructor or a factory.
4. **Composition root**: This is the one place, usually at startup, where every real piece is built and connected. In our app it's `build_services()` called from `create_app()` in `main.py` — Flask puts the root inside the factory, because the factory is what every server loads.
5. **Fake**: This is a simple stand-in for a real dependency, used in tests. A fake menu service returns one hard-coded dish.
6. **Extension slot**: This is also called the app's `extensions` **registry**. Flask gives every app object an `extensions` dictionary for libraries and pieces of the app to live on, reachable in a request as `current_app.extensions[...]`. "Where the pieces are anchored", below, sorts out what belongs there.
7. **Protocol**: This is a Python type that describes a shape — "anything with these methods" — without caring which class provides them. A repository **protocol** says what a menu repository must be able to do.

[[backend/04-structuring-a-backend/07-dependency-injection-1/index|Dependency Injection and Wiring]] explains the idea in any language. Here's the Flask way, which is factories plus one place to anchor the finished pieces.

## Step 1: describe what each piece needs
<!-- bite: 3058162c-58e5-4ba7-86fb-4aeddd5a820d -->

First, give each repository a protocol that says what it can do, not which class it is. In `app/menu/repository.py`, above the class:

```python
from typing import Protocol


class MenuRepository(Protocol):
    def list(self) -> list[dict]: ...
    def find_by_id(self, dish_id: int) -> dict | None: ...
    def create(self, name: str, price_naira: int) -> dict: ...
    def update(self, dish_id: int, changes: dict) -> dict | None: ...
    def remove(self, dish_id: int) -> bool: ...
```

This is a promise about behaviour: "anything that can do these five things is a menu repository". The in-memory class can. The PostgreSQL one in Data with PostgreSQL 2 will. A test fake can. The service will only ever see this protocol, never the class behind it. (The `...` bodies are Python's "no body here" — a protocol only declares, it never runs.)

## Step 2: turn modules into factories
<!-- bite: e0a2c491-d929-4a57-8b8b-f04a0da8a980 -->

`app/menu/repository.py` gains a factory in front of the class:

```python
def create_in_memory_menu_repository(seed=None) -> InMemoryMenuRepository:
    return InMemoryMenuRepository(seed)
```

The service receives its repository through the protocol, and its factory says so:

```python
# app/menu/service.py
from app.menu.repository import MenuRepository


class MenuService:
    def __init__(self, menu_repository: MenuRepository):
        self._menu_repository = menu_repository

    # ...the same six methods as Structuring a Flask App, unchanged...


def create_menu_service(menu_repository: MenuRepository) -> MenuService:
    return MenuService(menu_repository)
```

And the module-level instance is gone. Nothing in `service.py` builds anything any more; it only defines how to build.

And now the line that started all this. The orders service *receives* the menu. In `app/orders/service.py` the constructor already took it as a parameter; what changes is that the module stops filling that parameter in itself:

```python
from app.menu.service import MenuService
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

## Step 3: blueprint factories receive their services
<!-- bite: 648eadac-d3bd-476f-82e5-036e598e907f -->

The routes become a factory too. A Blueprint is just an object holding route registrations, so a function can build one around a service the same way `create_app()` builds the app:

```python
# app/menu/routes.py
import functools

from flask import Blueprint, abort, g, jsonify, request

from app.menu.service import MenuService
from app.shared.kitchen_only import kitchen_only


def create_menu_blueprint(menu_service: MenuService):
    menu_bp = Blueprint("menu", __name__, url_prefix="/menu")

    def load_dish(view):
        @functools.wraps(view)
        def wrapper(dish_id):
            dish = menu_service.get(dish_id)
            if dish is None:
                abort(404, description="Dish not found")
            g.dish = dish
            return view(dish_id)

        return wrapper

    @menu_bp.get("")
    def list_menu():
        available = request.args.get("available")
        wanted = None if available is None else available == "true"
        return menu_service.list(wanted)

    # ...specials, get_dish with @load_dish, and the write routes with
    # @kitchen_only, exactly as before, all using the menu_service parameter...

    return menu_bp
```

The views inside don't change at all. They still say `menu_service.list(...)` and read `g.dish`. The only difference is where `menu_service` came from: a parameter instead of an import. Notice `load_dish` is defined *inside* the factory: it is a **closure**, a function that remembers the `menu_service` it was defined next to — the same mechanism as FastAPI's router factories closing over a service for their dependencies.

## Step 4: the composition root
<!-- bite: a235d467-2bcc-4a45-b3b1-a5cf778f188a -->

Now everything receives and nothing grabs. Someone has to do the building. In Flask that someone is the factory itself — `create_app()` is what `flask run` and gunicorn both load, so the composition root lives inside it, in `main.py`:

```python
# app/main.py
from flask import Flask

from app.menu.repository import SEED, create_in_memory_menu_repository
from app.menu.routes import create_menu_blueprint
from app.menu.service import create_menu_service
from app.orders.repository import create_in_memory_orders_repository
from app.orders.routes import create_orders_blueprint
from app.orders.service import create_orders_service
from app.shared.errors import not_found, server_error
from app.shared.hooks import log_finish, log_start, stamp_response


def build_services():
    menu_repository = create_in_memory_menu_repository(SEED)
    orders_repository = create_in_memory_orders_repository()
    menu_service = create_menu_service(menu_repository)
    orders_service = create_orders_service(orders_repository, menu_service)
    return menu_service, orders_service


def create_app(menu_service=None, orders_service=None):
    if menu_service is None or orders_service is None:
        menu_service, orders_service = build_services()

    app = Flask(__name__)
    app.extensions["menu_service"] = menu_service
    app.extensions["orders_service"] = orders_service

    app.before_request(log_start)
    app.after_request(log_finish)
    app.after_request(stamp_response)

    app.register_blueprint(create_menu_blueprint(menu_service))
    app.register_blueprint(create_orders_blueprint(orders_service))

    app.errorhandler(404)(not_found)
    app.errorhandler(500)(server_error)
    return app


app = create_app()
```

Read `build_services` from top to bottom and you're reading the app's whole wiring diagram: repositories first, then the services that use them, then the blueprints that use the services. It's the only place in the codebase that names a *real* implementation.

So when Data with PostgreSQL 2 brings PostgreSQL, this is the change:

```python
menu_repository = create_pg_menu_repository(pool)   # was create_in_memory_menu_repository(SEED)
```

One line, in one file. Every service, blueprint and test carries on.

## Seeing the wiring
<!-- bite: 5f06a23c-4e76-48dc-81ed-76ac03b8782a -->

Here is `build_services` as a picture. On the right, a test does its own wiring and hands the app a fake menu instead of the real one.

![The composition root: build_services called by create_app in main.py makes the in-memory menu and orders repositories, hands the menu repository to create_menu_service, hands the orders repository and the menu service to create_orders_service, and the blueprint factories receive the services; a test calls create_app with a fake menu service instead](../../../images/fl-wiring.svg)

## Where the pieces are anchored: closures, `app.extensions`, and `g`
<!-- bite: f6b46c04-0bb1-4302-87bf-40ea87631a83 -->

You met FastAPI's answer to this in [[backend/frameworks/fastapi/02-the-core-backend/002-fastapi|Your First FastAPI Server]]: `Depends()`. It is worth naming exactly what Flask does *not* have, because Flask code online reaches for `g` as if it were the same thing. It is not. There are three places a finished service can live in a Flask app, and they trade off honestly:

1. **A blueprint-factory closure (this subject's choice for routes).** `create_menu_blueprint(menu_service)` hands the service to the views at build time. The views just use the name, like any local variable. Precise, typed by the annotation, and a test swaps the service by calling `create_app(menu_service=fake)` — no patching anywhere.
2. **`app.extensions` (this subject's registry for the app as a whole).** `create_app()` stores each service once on the app object, and code running inside a request can pull it back with `current_app.extensions["menu_service"]` — including code that was never built by a factory, like an extension's own hooks. The cost is that the lookup is ambient and stringly-typed: a typo is a `KeyError` at request time, not a mistake at startup.
3. **`g` (per-request values only — not services).** `g` is scratch space for *this* request's app context: `g.dish`, `g.started_at`, and later `g.current_user`. It is rebuilt for every request, so anchoring a long-lived service there means a before hook copies the reference in on every single request — a pointless extra hop — and anything that runs outside a request context (a background thread, a CLI command) finds `g` empty or raises, which is Your First Flask Server's context-locals bite coming back. Services are one object for the whole process; they belong on the app, not in per-request scratch.

Against FastAPI's `Depends()`, then: **Flask has no resolver.** `Depends` runs a provider per request, caches its result within that request, and `app.dependency_overrides[load_dish] = fake` swaps it for HTTP tests without rebuilding anything. Flask replaces each half with something plainer: per-request pieces are set up by hooks and decorators that pass values through `g` by convention (Middleware's `load_dish` is exactly that, convention included), and long-lived pieces are built once by the factory and handed over — so the test swap is not an override table, it is `create_app(menu_service=fake)`. Building the app again is cheap in Flask; that is the factory's whole point.

## What this buys you: a test with a fake
<!-- bite: cc57384c-739e-4fbc-88ab-1044c3802009 -->

Here's the payoff from the first problem. This test needs no server and no real menu. Create `tests/__init__.py` (empty) and `tests/test_orders_service.py`:

```python
from app.orders.repository import create_in_memory_orders_repository
from app.orders.service import create_orders_service


class FakeMenuService:
    def __init__(self, dish):
        self._dish = dish
        self.calls = 0

    def get(self, dish_id):
        self.calls += 1
        return self._dish


finished = {"id": 9, "name": "Ofada rice", "price_naira": 2000, "available": False}
orders = create_orders_service(
    create_in_memory_orders_repository(), FakeMenuService(finished)
)
result = orders.place(9, 1)
assert result == (None, "dish-unavailable"), result
print("orders service test: ok (a finished dish cannot be ordered)")
```

Run it as a module, from the project root:

```bash
uv run python -m tests.test_orders_service
# orders service test: ok (a finished dish cannot be ordered)
```

The fake menu does one thing: say "this dish exists, but it's finished". The test is about the orders rule and nothing else. `assert` is Python's built-in check: if the result is wrong, the script exits with an error instead of printing `ok`. In [[backend/frameworks/flask/04-who-can-do-what/034-testing-1|Testing 1]] this grows into a proper pytest suite with HTTP tests through `create_app(...)`; today, plain asserts are enough to prove the wiring pays. And notice there is no event loop to run: Flask's world is sync, so the test script is straight-line code, top to bottom.

## Why not a container?
<!-- bite: cc91ee6c-54d0-4a06-a382-ea4dd577ef54 -->

Frameworks like NestJS and Spring have a **DI container**: a library that reads your classes and builds them in the right order automatically. Flask extensions offer containers, and FastAPI's `Depends()` is a deliberate half-step in the other direction. For the long-lived pieces, `build_services` is ten readable lines that anyone can follow, with no magic and nothing to register. You don't need a container to do what a function with clear parameters already says out loud.

## The Python in this lesson
<!-- bite: a02ab4b6-766c-43d3-b89f-95dce480e6dd -->

1. **`class MenuRepository(Protocol)`**: A protocol declares a shape: these methods, with these signatures. Any class with matching methods satisfies it, with no inheritance and no registration. Tools like mypy check the promise; at runtime the methods are never called on the protocol itself. This is Python's structural typing.
2. **`def list(self) -> list[dict]: ...`**: Inside a protocol, `...` (the Ellipsis literal) is the conventional empty body: "declared, not implemented". It is never executed.
3. **`def create_menu_service(menu_repository: MenuRepository) -> MenuService`**: A factory with annotated parameters and return type. The annotation is documentation the type checker enforces; at runtime, anything passed in is used as-is (see duck typing, below).
4. **Closures, again**: `load_dish` inside `create_menu_blueprint` remembers the factory's `menu_service` parameter. Each call to the factory makes a new blueprint whose views and decorators close over that call's service.
5. **`app.extensions["menu_service"] = menu_service`**: The app object carries a plain dictionary named `extensions` for exactly this: pieces a library or the app itself needs to find later. Inside a request, `current_app.extensions["menu_service"]` reads it back through the context proxy.
6. **`assert result == (None, "dish-unavailable"), result`**: The first part is the check; the second, after the comma, is the message shown if it fails. A failed assert raises `AssertionError`, so the command exits non-zero — a test that cannot fail silently.

## The Python in this lesson, continued
<!-- bite: f666560d-d49c-4a2a-b47d-db2f54846e2d -->

The rest of the Python this lesson used.

7. **Duck typing**: `FakeMenuService` does not inherit from `MenuService`. It works anyway, because the orders service only calls `menu_service.get(...)`, and Python looks the method up on whatever object was passed. "If it walks like a duck…" — attributes and behaviour, not ancestry, decide. (A type checker would want the fake declared against a protocol; the runtime does not care, and this lesson stays runtime-honest about that.)
8. **`uv run python -m tests.test_orders_service`**: Running by `-m` module path puts the project root on the import path, which is what `from app.... import ...` needs. Running the file by path puts `tests/` first instead, and the `app` imports fail. Module runs are the habit.
9. **Default-argument factories**: `create_app(menu_service=None, ...)` with a `None` default means "build the real ones if none were handed in". Production calls it bare; a test calls it with a fake. One function, both callers, no patching.

## Common mistakes
<!-- bite: cd50f182-2ec8-441e-8a9f-290083543f9a -->

1. **Half wiring.** The service receives a repository but still imports a global clock or config. Then that one thing can't be swapped. Pass it in too.
2. **Building dependencies inside views.** `create_menu_service(create_in_memory_menu_repository())` inside a view runs on every request, and each request gets its own empty repository. Build once, in `create_app()`. (Flask has no per-request dependency cache to save you here — there is no `Depends` — which makes this mistake *more* expensive, not less.)
3. **Anchoring services on `g`.** A before hook copying services onto `g` every request works until code runs outside a request context and finds nothing there. Long-lived pieces live on the app (`app.extensions`, closures); `g` is for per-request values.
4. **Real implementations imported outside the composition root.** If a routes or service file imports `create_in_memory_menu_repository`, the wiring has leaked. The practice's `grep` is the check.
5. **Passing everything to everything.** Each factory should ask only for what it uses. A long parameter list is a sign the piece does too much.

## Check your understanding
<!-- bite: 92fb6432-ae69-456c-8bb3-330ded15b8e4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7275d0cb" -->
   In a Flask app wired with factories, which file is allowed to import `create_in_memory_menu_repository` (tests aside)?

   - [x] `app/main.py`, inside `build_services()`
   - [ ] `app/menu/service.py`
   - [ ] `app/menu/routes.py`
   - [ ] Any file that needs dishes

   <details><summary>Answer</summary>

   Only the composition root decides which real implementation the app uses, so swapping one means changing one line in one file.

   </details>

2. <!-- q: open id="ddfa7829" -->
   `orders/service.py` annotates a parameter with `MenuService`. Why does the fake in the test not need to inherit from `MenuService`?

   <details><summary>Answer</summary>

   Python is duck-typed at runtime: the orders service only calls `menu_service.get(...)`, and any object with a `get` that behaves that way works. The annotation documents the expected shape (and a type checker would want a protocol), but no inheritance is required for the call to run.

   </details>

3. <!-- q: mcq id="6aa188ba" -->
   A Flask app anchors its long-lived services by copying them onto `g` in a before hook, every request. What goes wrong first?

   - [x] `g` is rebuilt per request, so every request pays a copy-in hop for no benefit — and code running outside a request context (a background thread, a CLI command) finds nothing anchored at all
   - [ ] Nothing; `g` is a global, so the services persist for the whole process
   - [ ] Flask refuses to let hooks touch `g`
   - [ ] Each request gets a brand-new service object, freshly built

   <details><summary>Answer</summary>

   `g` lives and dies with the app context, which in a running server means one request. The service objects themselves persist (they are the same objects, copied by reference), but anchoring them there buys nothing and breaks the moment code runs context-less. Long-lived pieces belong on the app object — closures and `current_app.extensions` — and `g` is for per-request values like `g.dish`.

   </details>

4. <!-- q: gap id="c0a061f8" answers="composition" -->
   The one place at startup where every real piece is built and connected is called the ___ root.

   <details><summary>Answer</summary>

   The composition root. In Mama Put API it's `build_services()` in `app/main.py`, called by `create_app()`.

   </details>

5. <!-- q: open id="e70ba06f" -->
   Before wiring, the orders service imported the real menu service. What would you have had to do to test "you can't order a finished dish" with a fake menu?

   <details><summary>Answer</summary>

   Something awkward: change the import for the test (and remember to change it back), or patch the module attribute and hope nothing else imported it first. With wiring you just pass a different object to `create_orders_service` — or a fake to `create_app(menu_service=...)` for HTTP tests. Flask has no `dependency_overrides` table to swap a provider by name; rebuilding the app with a different argument is the swap.

   </details>

6. <!-- q: mcq id="48e6a152" -->
   How does a Flask test substitute a fake menu service, in the wiring this lesson builds?

   - [x] It calls `create_app(menu_service=fake)` (or passes the fake to `create_orders_service`), building a separate app with the fake inside
   - [ ] It sets `app.dependency_overrides[load_dish] = fake`, the way FastAPI tests do
   - [ ] It monkey-patches `request` so the views see fake dishes
   - [ ] It edits `app/menu/service.py` to the fake for the test run, then edits it back

   <details><summary>Answer</summary>

   Flask has no dependency resolver and no override table. The factory pattern is the substitution mechanism: `create_app()` takes the services as arguments, defaulting to the real ones, so a test builds its own app with a fake handed in and nothing in the codebase changes.

   </details>

## Practice
<!-- bite: 94b4defe-25b4-4793-88ef-cc4f964c1401 -->

1. Pass the staff key in through the wiring instead of hardcoding `"jollof123"` in `app/shared/kitchen_only.py`: make it `create_kitchen_only(staff_key)`, which returns the decorator, and thread it through `create_app` and `create_menu_blueprint` from `main.py`, where the key is written once.
2. Write one more test with a fake menu: ordering 21 plates gives `(None, "bad-quantity")`, and the fake menu's `get` is never called. (The test file's `FakeMenuService` already counts its calls in `self.calls` — assert it is still `0`.)

**Done when** `grep -rn "create_in_memory" app` shows matches only in `app/main.py`, and `uv run python -m tests.test_orders_service` passes both tests.

## Your project so far
<!-- bite: 55abf304-196d-421a-8179-c2f78f1ec19c -->

```text
mama-put/
├── pyproject.toml
├── uv.lock
├── app/
│   ├── main.py                 ← build_services(): the composition root,
│   │                             create_app(menu_service, orders_service)
│   ├── menu/
│   │   ├── repository.py       ← MenuRepository protocol, InMemoryMenuRepository,
│   │   │                         create_in_memory_menu_repository(SEED)
│   │   ├── service.py          ← MenuService, create_menu_service(repository)
│   │   └── routes.py           ← create_menu_blueprint(menu_service)
│   ├── orders/
│   │   ├── repository.py       ← OrdersRepository protocol + in-memory factory
│   │   ├── service.py          ← OrdersService, create_orders_service(repo, menu)
│   │   └── routes.py           ← create_orders_blueprint(orders_service)
│   └── shared/
│       ├── hooks.py
│       ├── kitchen_only.py     ← create_kitchen_only(staff_key) after the practice
│       └── errors.py
└── tests/
    ├── __init__.py
    └── test_orders_service.py  ← the first tests, using a fake menu
```

What changed since Structuring a Flask App: every `create...` is now a function that **receives** its dependencies, `main.py` is the only file that builds the real ones, and the finished services are anchored by blueprint closures and on `app.extensions` — never on `g`. Tests live at the project root under `tests/`, run as modules.

## Before moving on
<!-- bite: 9cc6dfbb-6d24-4cb5-a713-d0344b9ee24b -->

Every piece of Mama Put API now receives what it needs, and `create_app()` is the one place that builds and connects it all. That made our first real test possible.

Now remember the holes from [[backend/frameworks/flask/02-the-core-backend/003-routing|Routing]]? We still trust more of the client than we should. A POST with no `name` stores `None` as the name, a price of `-5` is happily saved, `?available=maybe` silently lists the unavailable dishes, and a quantity of `0` or `10,000` reaches the orders service unchecked (the 1–20 rule lives there only because `place` checks it). Wiring made the inside of the app clean. Now we have to guard the door properly — and Flask, having no declared body models, makes you choose the guard yourself.

**Next:** [[backend/frameworks/flask/02-the-core-backend/007-validation-1|Input Validation 1]]. Describing good input, stripping unknown fields, and one schema giving one type — with the Flask choice (marshmallow, pydantic, or manual) made out loud.

## Related
<!-- bite: fc937e1e-0b69-4838-9f3f-7e156116adba -->

- [[backend/04-structuring-a-backend/07-dependency-injection-1/index|Dependency Injection and Wiring]] — the idea in every language
- [[backend/frameworks/flask/02-the-core-backend/005-structuring-a-flask-app|Previous: Structuring a Flask App]]

## About this lesson
<!-- bite: 395d9a08-d6f3-42e2-8bf0-6109346e60df -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] in Flask idiom, adapted to this subject's real state (factories and blueprint closures, with services anchored on the app and `app.extensions` — never on `g` — where FastAPI has factories plus `Depends()`), and not run. Compile risks on the live-check list: the blueprint factories closing over services for `@load_dish`, `create_app(menu_service=None, ...)` building real services when handed none, and running the test as `uv run python -m tests.test_orders_service`.
- **Level:** Intermediate. Lesson 06 of [[backend/frameworks/flask/index|Flask]]. Covers repository protocols, factory functions for repositories, services and blueprints, the composition root inside `create_app()`, where the finished pieces are anchored (`g` vs `current_app.extensions` vs closures, against FastAPI's `Depends()` named aloud), and a first test with a fake.
