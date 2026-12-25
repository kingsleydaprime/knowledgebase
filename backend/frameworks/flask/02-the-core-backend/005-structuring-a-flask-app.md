---
id: 0b946482-aa29-4bf9-8169-73e777d1c92f
---

# Structuring a Flask App

**Structuring an app means deciding which code goes in which file, so that each file has one job and you can find, change and test things without reading everything.**

## Before you start
<!-- bite: 09576e6d-46d2-45fa-be19-6ebff8dc7a90 -->

You should have the menu blueprint, the orders blueprint from its practice, the `load_dish` and `kitchen_only` decorators, and the logger hooks from [[backend/frameworks/flask/02-the-core-backend/004-middleware|Middleware]].

After this lesson you will be able to:

1. Split a Flask app into feature folders, one blueprint per feature.
2. Explain the job of a routes file, a service and a repository, and keep each to its job.
3. Separate "build the app" (`create_app()`) from "the object a server loads", and say why that matters — and how it compares to the FastAPI subject's `factory.py`.

## What structuring an app is
<!-- bite: a196450f-59fe-43b1-b3b2-0a3699c08497 -->

Everything we've built lives in one `main.py`, and it's getting crowded. Flask will happily run it like that forever. So how should the code be split up, and who decides? In Flask, you do — with Blueprints as the grouping tool and `create_app()` as the builder. Flask doesn't decide this for you. It will run a 2,000-line `main.py` just as happily as a tidy project, so the structure is your job, and the earlier you do it, the cheaper it is.

In this lesson Mama Put API gets feature folders (`menu/`, `orders/`), three layers in each (routes, service, repository), a `shared/` folder for the pieces both features use, and its `create_app()` in `main.py` becomes the one place that registers everything — the Flask version of the FastAPI subject's `factory.py`.

## Where we stopped
<!-- bite: c5683653-6d6d-494b-8dc0-14c1dd3e37e0 -->

Open `app/main.py`. Everything is in there: the dishes list, `find_dish`, the two decorators, the logger hooks, two blueprints, the 404 and error handlers. It works. But try to answer these quickly:

1. Where is the rule "you can't order a dish that isn't available"?
2. If Mama moves the menu into a database, which lines change?
3. How would you test the price total without starting a server?

In one big file, the answers are "somewhere", "lots of them, all over" and "you can't, really". Good structure turns each answer into one file.

## Think of it like this
<!-- bite: ab8c1049-d004-4c78-9ef9-a4935c97f8a3 -->

Mama Put has grown. She now has a proper kitchen with three people:

1. **The waiter** takes the order from the customer and brings back the plate. He doesn't cook and doesn't know where the rice is stored.
2. **The cook** knows the rules: how much a plate costs, that you can't sell jollof once the pot is finished, that nobody gets 50 plates at once.
3. **The storekeeper** knows where everything is kept and fetches it. He doesn't care who ordered or why.

When Mama buys a bigger freezer, only the storekeeper's job changes. The waiter and the cook carry on as before.

**Where the picture stops working.** Real staff can talk to anyone. In code, we'll be strict: the waiter only talks to the cook, and the cook only talks to the storekeeper. That one-way line is what keeps changes small. (In Flask the waiter is a Blueprint's views, and the cook and storekeeper are plain sync classes — no `async`, because Flask views run in worker threads and everything they call can simply block, which is honest here in a way it never was on FastAPI's event loop.)

## Terms used in structuring
<!-- bite: 2a419a84-0cf5-4b37-a5e2-7cf94b074503 -->

1. **Layer**: This is a group of code with one kind of job. We'll use three layers, and each one only calls the layer below it.
2. **Routes file**: This is the waiter. It is also called the **controller** in many frameworks. It declares the paths on a Blueprint, reads the request, calls a service, and turns the result into a response. It knows about HTTP. It doesn't know business rules.
3. **Service**: This is the cook. It holds the business rules ("total is price times quantity", "can't order an unavailable dish"). It knows nothing about requests, responses or status codes — not even `abort`.
4. **Repository**: This is the storekeeper. It saves and fetches data. Today that's a list attached to a repository object; in Data with PostgreSQL 2 it's PostgreSQL. Nothing above it should care which.
5. **Feature folder**: This is also called a **feature package**. It is one folder per part of the business (`menu/`, `orders/`), holding that feature's routes, service and repository together.

[[backend/04-structuring-a-backend/01-layers-1/index|Layers: Controllers, Services, Repositories]] explains these ideas for any framework. Here we do them the Flask way.

## Seeing the layers
<!-- bite: cfb3818e-7337-48a5-84fe-ccfa0ebf68f1 -->

Here are the three layers for the menu. Each one only calls the one below it, and only the bottom one knows where the dishes are really kept.

![Three layers: main.py builds the app object the server loads, create_app registers hooks, error handlers and blueprints, menu/routes.py is the waiter holding the menu Blueprint which reads the request and returns dishes, menu/service.py is the cook with the rules and no HTTP, menu/repository.py is the storekeeper holding the list today and PostgreSQL in Data with PostgreSQL 2; orders/service.py asks the menu service, never the menu repository](../../../images/fl-layers.svg)

## The shape we're aiming for
<!-- bite: 4691ef5c-886b-4121-abe8-08a145971b8a -->

```text
mama-put/
└── app/
    ├── main.py               ← create_app() builds the app; app = create_app()
    ├── menu/
    │   ├── __init__.py
    │   ├── repository.py
    │   ├── service.py
    │   └── routes.py
    ├── orders/
    │   ├── __init__.py
    │   ├── repository.py
    │   ├── service.py
    │   └── routes.py
    └── shared/
        ├── __init__.py
        ├── hooks.py
        ├── kitchen_only.py
        └── errors.py
```

Why folders by **feature** and not by layer (one `routes/` folder, one `services/` folder)? Because when Mama asks "change how orders work", everything you need is in `orders/`. With layer folders you'd open three folders to change one feature. [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|Organising by Layer vs by Feature]] has the full argument.

Let's build it from the bottom up, starting with the storekeeper.

## The repository: where data lives
<!-- bite: 2058cbdc-c831-4b80-910e-63900a37c1a7 -->

`app/menu/repository.py`. A dish is the dictionary Routing made; the repository is the first thing that knows the dishes live in a list:

```python
SEED = [
    {"id": 1, "name": "Jollof rice", "price_naira": 1500, "available": True},
    {"id": 2, "name": "Beans and plantain", "price_naira": 1200, "available": True},
    {"id": 3, "name": "Pounded yam and egusi", "price_naira": 2500, "available": False},
]


class InMemoryMenuRepository:
    def __init__(self, seed=None):
        self._dishes = [dict(dish) for dish in (seed or [])]
        self._next_id = max((dish["id"] for dish in self._dishes), default=0) + 1

    def list(self):
        return list(self._dishes)

    def find_by_id(self, dish_id):
        for dish in self._dishes:
            if dish["id"] == dish_id:
                return dish
        return None

    def create(self, name, price_naira):
        dish = {"id": self._next_id, "name": name, "price_naira": price_naira, "available": True}
        self._next_id += 1
        self._dishes.append(dish)
        return dish

    def update(self, dish_id, changes):
        dish = self.find_by_id(dish_id)
        if dish is None:
            return None
        dish.update(changes)
        return dish

    def remove(self, dish_id):
        dish = self.find_by_id(dish_id)
        if dish is None:
            return False
        self._dishes.remove(dish)
        return True
```

Why plain sync methods, when the FastAPI subject's repositories were `async` from day one? Because Flask is the opposite shape: a view runs start-to-finish in one worker thread, so a database call that blocks is just... blocking that thread, which is the normal, honest cost here. When PostgreSQL arrives in Data with PostgreSQL 2, its driver will be a sync one, and a sync repository swaps cleanly. FastAPI needed `async` shaping because its handlers share an event loop; copying that shape into Flask would buy nothing.

Notice what it **doesn't** do: no `request`, no `jsonify`, no status codes, no rules. Just save and fetch. And notice the `_dishes` name: the leading underscore is Python's way of saying "private to this object". Outside code goes through the five methods or not at all.

## The service: where the rules live
<!-- bite: ce2da9cd-43c2-46be-a65f-878fe63dbe1d -->

`app/menu/service.py`:

```python
from app.menu.repository import SEED, InMemoryMenuRepository


class MenuService:
    def __init__(self, menu_repository):
        self._menu_repository = menu_repository

    def list(self, only_available):
        dishes = self._menu_repository.list()
        if only_available is None:
            return dishes
        return [dish for dish in dishes if dish["available"] == only_available]

    def specials(self):
        return [dish for dish in self.list(None) if dish["price_naira"] < 1500]

    def get(self, dish_id):
        return self._menu_repository.find_by_id(dish_id)

    def add(self, name, price_naira):
        return self._menu_repository.create(name, price_naira)

    def change(self, dish_id, changes):
        return self._menu_repository.update(dish_id, changes)

    def remove(self, dish_id):
        return self._menu_repository.remove(dish_id)


menu_service = MenuService(InMemoryMenuRepository(SEED))
```

That last line builds the one real menu service the app uses, seeded with today's three dishes. Hold on to the problem it creates — the service file reaching out and grabbing its own repository — because [[backend/frameworks/flask/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] is entirely about it.

The menu service is thin, because the menu has few rules. That's fine. The orders service is where the cook really works.

`app/orders/service.py` (its repository mirrors the menu one, with `create`, `find_by_id`, a `list_all` and `update_status`; write it as the practice, or copy the menu repository and adjust):

```python
from app.menu.service import menu_service
from app.orders.repository import InMemoryOrdersRepository


class OrdersService:
    def __init__(self, orders_repository, menu_service):
        self._orders_repository = orders_repository
        self._menu_service = menu_service

    def place(self, dish_id, quantity):
        if not 1 <= quantity <= 20:
            return None, "bad-quantity"
        dish = self._menu_service.get(dish_id)
        if dish is None:
            return None, "dish-not-found"
        if not dish["available"]:
            return None, "dish-unavailable"
        order = self._orders_repository.create(
            dish_id=dish_id,
            quantity=quantity,
            total_naira=dish["price_naira"] * quantity,
        )
        return order, None

    def get(self, order_id):
        return self._orders_repository.find_by_id(order_id)

    def change_status(self, order_id, status):
        return self._orders_repository.update_status(order_id, status)


orders_service = OrdersService(InMemoryOrdersRepository(), menu_service)
```

Now you can point at the rules. "No more than 20 plates" is in one place. "Total is price times quantity" is in one place. And there isn't a single `abort` here. The service says *what went wrong* ("dish-unavailable") and leaves it to the waiter to decide how to say that in HTTP — `abort` is an HTTP idea, and services have none.

One more rule worth noticing: the orders service asks the **menu service** for the dish. It doesn't reach into the menu repository. Features talk to each other through their services, so the menu's rules (like "only available dishes") can't be skipped by accident.

## The routes: talking HTTP
<!-- bite: 7f5c6067-4d85-4d6b-aaef-3ceadf698aec -->

`app/menu/routes.py`. The decorators from Middleware move here with the views they wrap; `load_dish` becomes a decorator in this file, closing over the imported `menu_service` singleton for now:

```python
import functools

from flask import Blueprint, abort, g, jsonify, request

from app.menu.service import menu_service
from app.shared.kitchen_only import kitchen_only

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


@menu_bp.get("/specials")
def specials():
    return menu_service.specials()


@menu_bp.get("/<int:dish_id>")
@load_dish
def get_dish(dish_id):
    return g.dish


@menu_bp.post("")
@kitchen_only
def add_dish():
    data = request.get_json()
    dish = menu_service.add(data.get("name"), data.get("price_naira"))
    return jsonify(dish), 201, {"Location": f"/menu/{dish['id']}"}


@menu_bp.patch("/<int:dish_id>")
@kitchen_only
@load_dish
def change_dish(dish_id):
    data = request.get_json(silent=True) or {}
    dish = g.dish
    menu_service.change(dish["id"], data)
    return dish


@menu_bp.delete("/<int:dish_id>")
@kitchen_only
@load_dish
def remove_dish(dish_id):
    menu_service.remove(g.dish["id"])
    return "", 204
```

And the waiter for orders, turning each service reason into a status code:

```python
# app/orders/routes.py
from flask import Blueprint, jsonify, request

from app.orders.service import orders_service

orders_bp = Blueprint("orders", __name__, url_prefix="/orders")


@orders_bp.post("")
def place_order():
    data = request.get_json()
    order, reason = orders_service.place(data.get("dish_id"), data.get("quantity"))
    if reason == "dish-not-found":
        return jsonify(error="Dish not found"), 404
    if reason is not None:
        return jsonify(error=reason), 422
    return jsonify(order), 201, {"Location": f"/orders/{order['id']}"}
```

`422 Unprocessable Content` means "I understood your request, but I can't do it": the dish exists but the pot is finished. The views are plain sync functions all the way down — services and repositories block their own worker thread while they work, and nothing else is promised. [[backend/frameworks/flask/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]] gives the reasons proper business kinds and one response shape.

## Building the app vs the object a server loads
<!-- bite: c27eb1c5-7a1d-4387-b62b-425e429e25bc -->

`app/shared/hooks.py` holds the three hook functions from Middleware as plain functions (no decorators now), `app/shared/kitchen_only.py` holds the `kitchen_only` decorator, and `app/shared/errors.py` holds the `not_found` and `server_error` handler functions. (Python filenames spell words with underscores, never dashes: modules are imported by dotted name, and a dash is not a name character.)

`app/main.py` — the whole builder, and the Flask counterpart of the FastAPI subject's `factory.py`:

```python
from flask import Flask

from app.menu.routes import menu_bp
from app.orders.routes import orders_bp
from app.shared.errors import not_found, server_error
from app.shared.hooks import log_finish, log_start, stamp_response


def create_app():
    app = Flask(__name__)

    app.before_request(log_start)
    app.after_request(log_finish)     # registered first...
    app.after_request(stamp_response) # ...so the stamper runs first on the way out

    app.register_blueprint(menu_bp)
    app.register_blueprint(orders_bp)

    app.errorhandler(404)(not_found)
    app.errorhandler(500)(server_error)
    return app


app = create_app()
```

Why does Flask keep its factory in `main.py` where the FastAPI subject needed a separate `factory.py`? Because the *serving* side differs, not the building. In FastAPI, your code never listens on a port — uvicorn does, loading the `app` object from `main.py` — so the builder and the loaded object live in two files. In Flask, the command line (`flask --app app.main run`) and gunicorn (`gunicorn "app.main:create_app()"`, which calls the factory itself, once per worker) both know how to load a factory, so one file can hold the builder and the loaded object side by side. Many Flask projects put `create_app()` in the package's `app/__init__.py` instead; that is the same pattern filed differently. The invariant is the split: `create_app()` *builds* the app without *starting* it, a test can call it again and send the result requests with no port and no network (Testing 1 does exactly that), and `main.py`'s builder reads like a table of contents: open it and see the whole app's order in fifteen lines.

One naming note: the folder is called `app` and the variable inside `create_app()` is also `app`. That's fine — imports are absolute (`from app.menu.routes import ...`) and the local variable shadows nothing at module level, which is why the builder function lives in `main.py` and not in an `app/app.py`, which reads as a riddle.

## The Python in this lesson
<!-- bite: b24b9cfe-0eb2-4fc3-94c5-d364841d80b7 -->

1. **`class MenuService:` and `def __init__(self, ...)`**: A class groups behaviour around its data. `__init__` runs when an object is built; `self` is the object being built, passed automatically to every method. The service stores its repository as `self._menu_repository`, set once here.
2. **The leading underscore, `self._dishes`**: This is a convention, not a lock: "private to this object; callers use the methods". Python lets you break it, and style (and reviews) say don't.
3. **`def list(self) -> ...` with no `async`**: A plain method runs where it is called and blocks until it returns. In Flask that is the honest shape: the view's worker thread waits, and no event loop is frozen because there isn't one.
4. **`[dict(dish) for dish in (seed or [])]`**: A list comprehension copying each seed dictionary, so the repository's list and the caller's `SEED` are different objects — editing one dish can't rewrite the seed.
5. **`from app.menu.models import ...`-style absolute imports**: An **absolute import** names the full dotted path from the project root, which is why every command runs from `mama-put/` (uv does this for you with `uv run`). Relative imports also exist; absolute ones keep the wiring visible.
6. **`menu_service = MenuService(InMemoryMenuRepository(SEED))`**: A **module-level instance**: built once when the module is first imported, then shared by every import of it. That sharing is convenient and is also the problem Wiring Dependencies removes.

## The Python in this lesson, continued
<!-- bite: 57276ddf-3024-474a-ac42-7db58534164b -->

The rest of the Python this lesson used.

7. **`tuple[order | None, str | None]`-style returns, written plainly**: `place` always returns a pair with exactly one side filled — `(order, None)` or `(None, reason)`. The routes file unpacks it and turns a reason into a status.
8. **`max((dish["id"] for dish in self._dishes), default=0)`**: `max` over a **generator expression** — values produced one at a time — with a fallback for an empty sequence. Here it finds the highest existing ID so the next one is free.
9. **`app.before_request(log_start)`**: Registering by call instead of decorator. `before_request` takes the function and returns it unchanged, so the decorator form (`@app.before_request` over a function defined in place) and this form (a plain function defined in `shared/hooks.py`) are the same registration.
10. **`dish.update(changes)`**: A dictionary method that copies the given keys into the dish. It is the repository-side half of PATCH: the service decides the changes are allowed, the storekeeper applies them.

## Common mistakes
<!-- bite: abd78514-a4ec-404d-be57-b6765335ea2d -->

1. **Business rules in routes files.** If you see `if quantity > 20` next to a status code, it's in the wrong layer.
2. **`request` or `jsonify` inside a service.** The service then only works inside a request, and you can't test it or call it from a background job. Services return values and reasons; routes turn them into responses.
3. **One feature reaching into another's repository.** Ask the other feature's service instead.
4. **Circular imports.** If `orders/service.py` imports from `menu/routes.py` (or the two features import each other), Python reports a partially-initialised module at import time. The one-way rule — routes → service → repository, features → other services — is what prevents it.
5. **A `utils/` folder that eats everything.** "Shared" is only for things used by several features, like the hooks and error handlers. A dumping-ground module hides ownership.

## Check your understanding
<!-- bite: ea73136b-0832-4266-932a-5076f25cb128 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c3825148" -->
   Mama decides orders over 10 plates get 10% off. In an app with feature folders and three layers, which file changes?

   - [x] `orders/service.py`
   - [ ] `orders/routes.py`
   - [ ] `orders/repository.py`
   - [ ] `main.py`

   <details><summary>Answer</summary>

   It's a business rule, and business rules live in the service.

   </details>

2. <!-- q: mcq id="3c3f9d5e" -->
   The menu moves from an in-memory list to PostgreSQL, behind a sync repository with the same five methods. Which file has to change?

   - [x] Only `menu/repository.py` (and the one line that builds it)
   - [ ] The repository and the service
   - [ ] The repository, the service and the routes
   - [ ] Every file that mentions a dish

   <details><summary>Answer</summary>

   Only the storekeeper changes. The repository was plain sync methods from the start, and a sync PostgreSQL repository has the same shape, so the service and routes don't notice the difference. (In the FastAPI subject the same trick needed `async` repositories, because there the callers await.)

   </details>

3. <!-- q: open id="377012ff" -->
   An orders service finds the dish is finished. Why should it return `(None, "dish-unavailable")` instead of calling `abort(422, ...)` itself?

   <details><summary>Answer</summary>

   A service doesn't know about HTTP. It says what went wrong in business words, and the routes file decides that "unavailable" means 422. The same service can then be called from a test or a background job, where there's no response at all — and `abort` outside a request context would raise entirely the wrong error.

   </details>

4. <!-- q: mcq id="cc42a9ec" -->
   Why does `create_app()` build the app while `flask run` and gunicorn do the serving, instead of the app listening inside `create_app()`?

   - [x] So tests can build the app and send it requests without opening a real port; Flask code builds the object, the server program (the command line in dev, gunicorn in production) is what listens
   - [ ] Because Flask cannot be imported from inside a function
   - [ ] So the app starts faster
   - [ ] Because gunicorn only loads files called `main.py`

   <details><summary>Answer</summary>

   Building and starting are separate jobs. `create_app()` assembles hooks, handlers and blueprints and returns the object; `flask run` (dev) or gunicorn (production, calling the factory itself per worker) is what accepts connections. A test calls `create_app()` and talks to the object directly.

   </details>

5. <!-- q: gap id="70b21e14" answers="feature" -->
   Folders like `menu/` and `orders/`, each holding its own routes, service and repository with its own Blueprint, are called ___ folders.

   <details><summary>Answer</summary>

   Feature folders. When Mama says "change how orders work", everything you need is in `orders/`.

   </details>

## Practice
<!-- bite: 18462762-1e61-4aa8-a317-f8ab9fa324b2 -->

1. Finish the split: write `app/orders/repository.py` (create, find_by_id, list_all, update_status — mirror the menu repository), and the orders routes for `GET /orders/<int:order_id>` and `PATCH /orders/<int:order_id>/status`, with a `load_order` decorator like `load_dish`.
2. Add the rule "an order can only go pending → ready → collected, never backwards" in `orders/service.py` (return a `"bad-transition"` reason the way `place` returns its reasons), and answer 409 for it in the routes file.

**Done when** marking a collected order as "pending" gets 409, `grep -rn "abort" app/orders/service.py app/menu/service.py` finds nothing (routes files still may), and `curl` shows the orders routes working through the new structure.

## Your project so far
<!-- bite: 03569a1d-f973-4e80-bb64-c7f2769e7435 -->

```text
mama-put/
├── pyproject.toml
├── uv.lock
└── app/
    ├── main.py               ← create_app(): hooks, handlers, blueprints
    │                           in order; app = create_app() at the bottom
    ├── menu/
    │   ├── repository.py     ← InMemoryMenuRepository over a private list
    │   ├── service.py        ← MenuService, and the shared menu_service
    │   └── routes.py         ← menu_bp Blueprint, load_dish, HTTP in and out
    ├── orders/
    │   ├── repository.py     ← the orders list (from the practice)
    │   ├── service.py        ← OrdersService.place(): the rules, and orders_service
    │   └── routes.py         ← orders_bp, service reasons → status codes
    └── shared/
        ├── hooks.py          ← log_start, log_finish, stamp_response
        ├── kitchen_only.py   ← the staff-key decorator
        └── errors.py         ← the 404 and 500 handler functions
```

Each file now has one job. Only `routes.py`, `main.py` and `shared/` know Flask's request objects; services and repositories don't.

## Before moving on
<!-- bite: 97c2b52a-5ed2-4c47-ba32-8f8e03ec6e4d -->

Each file now has one job: routes talk HTTP, services hold rules, repositories hold data, and `create_app()` puts them in order.

But look at this line in `orders/service.py`: `from app.menu.service import menu_service`. The orders service grabs its own dependency. So in a test, how do you give it a fake menu? Or in Data with PostgreSQL 2, a repository that needs a database connection? You'd have to change the imports. The fix is to *hand* each piece what it needs instead of letting it grab.

**Next:** [[backend/frameworks/flask/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]]. Each piece receives what it needs, and one place at startup builds them all.

## Related
<!-- bite: 9563c256-58af-46cf-97c0-f3c2de902d4e -->

- [[backend/04-structuring-a-backend/01-layers-1/index|Layers: Controllers, Services, Repositories]]
- [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|Organising by Layer vs by Feature]]
- [[backend/frameworks/flask/02-the-core-backend/004-middleware|Previous: Middleware]]

## About this lesson
<!-- bite: 7741649a-90d5-441f-9ebd-7466888f4097 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/005-structuring-an-express-app|Structuring an Express App]] in Flask idiom, adapted to this subject's real state (the factory stays in `main.py` beside the loaded `app` object, because Flask's command line and gunicorn can both call a factory, where FastAPI's subject needed a separate `factory.py` for uvicorn), and not run. Compile risks on the live-check list: the module-level service instances and their import order, and `app.before_request(fn)` / `app.errorhandler(404)(fn)` registration as written.
- **Level:** Intermediate. Part of [[backend/frameworks/flask/index|Flask]]. Covers feature folders, the three layers with sync services and repositories, service reasons instead of HTTP inside services, blueprints per feature, and the `create_app()` builder.
