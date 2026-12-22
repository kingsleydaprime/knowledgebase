---
id: 762b858a-0bfc-489d-bf05-5bc8dc953d93
---

# Routing

**Routing is how your app decides which function should answer a request, by looking at its method (like GET or POST) and its path (like `/menu/2`).**

## Before you start
<!-- bite: f07a0603-1ef8-43b5-934a-c91dc4ee3106 -->

You should have the Mama Put API from [[backend/frameworks/flask/02-the-core-backend/002-flask|Your First Flask Server]] running with `uv run flask --app app.main run`.

After this lesson you will be able to:

1. Write routes for all the common methods: GET, POST, PATCH and DELETE.
2. Read an ID from the path, filters from the query string, and data from the body — in Flask's way, where you ask for each one yourself.
3. Choose the right status code for each answer.
4. Group related routes on a `Blueprint`.

## What routing is
<!-- bite: b8e169f7-dfed-4c6b-838f-59f119d12fdb -->

Our first app answered two fixed addresses. But a real menu needs one dish by its ID, new dishes, changes and removals. So how does Flask decide which function answers which request, and where does each piece of the request land? That's routing. You meet routing every time you use a website: `/menu` shows the whole menu, `/menu/2` shows one dish, and the same address can mean "show it" or "delete it" depending on the method.

In this lesson the menu gets all five jobs a resource needs, reads data from the three places a request carries it (path, query string and body), answers with the right status, and moves into a Blueprint of its own. One honest difference from the FastAPI subject to watch for: Flask reads each piece for you only when you ask — `request.args`, `request.get_json()` — and hands it over unconverted. The path gets a converter; the query string and the body stay yours.

## Where we stopped
<!-- bite: 489254e0-8847-410e-9ca7-a4769325809d -->

Remember our menu from Your First Flask Server? It was two dictionaries written straight into a view, and the only thing a client could do was ask for all of it. Mama's kitchen needs more than that:

1. See the whole menu, or only what's available today.
2. See one dish.
3. Add a new dish (she's started selling ofada rice).
4. Change a dish (the price of beans went up again).
5. Remove a dish.

Five jobs. Each one is a route, and in Flask each piece of the request — the ID, the filter, the body — is read from the `request` object inside the view that needs it.

## Terms used in routing
<!-- bite: 9c9f3091-cfc8-4aaf-93ca-c32768c1f6c9 -->

1. **Method**: This is also called the **HTTP verb**. It is the word at the front of a request that says what kind of action the client wants. GET means "give me", POST means "create this", PATCH means "change part of this", PUT means "replace this", and DELETE means "remove this".
2. **Path**: This is the part of the address after the domain, like `/menu/2`.
3. **Path parameter**: This is also called a **route parameter**. It is a named slot in a path, written in angle brackets like `/menu/<int:dish_id>`. When a request for `/menu/2` arrives, Flask passes `2` to the view as its `dish_id` argument — as an **integer**, because the `int:` converter says so and only lets digits through.
4. **Query parameter**: This is the part after a `?` in an address, like `?available=true`. It carries optional extras such as filters and page numbers. In Flask you read it from `request.args`, and it arrives as **text**: `request.args.get("available")` gives you the string `"true"`, and converting it is your job.
5. **Body**: This is the data a client sends inside the request, usually as JSON, when it creates or changes something. In Flask you read it with `request.get_json()`, which parses the JSON text into a dictionary for you — or answers 400 or 415 itself if the body is malformed JSON or not JSON at all.
6. **Resource**: This is one kind of thing your API is about. The menu is a resource. Each dish is one item of it, with its own path.

## The menu as a resource
<!-- bite: 88ec1758-7757-40a2-8e56-ebc0c53c4f88 -->

The usual way to design these routes is around the resource, not the action. One path for the whole collection, one path for a single item, and the method says what to do:

| Method | Path | What it does | Status on success |
|---|---|---|---|
| GET | `/menu` | list dishes | 200 OK |
| GET | `/menu/<int:dish_id>` | get one dish | 200 OK |
| POST | `/menu` | add a dish | 201 Created |
| PATCH | `/menu/<int:dish_id>` | change some fields of a dish | 200 OK |
| DELETE | `/menu/<int:dish_id>` | remove a dish | 204 No Content |

## Seeing the menu as a resource
<!-- bite: 624b978c-efdd-4e31-a6be-9de5747d74f9 -->

The same five routes as a picture: two paths, and the method decides what happens to each.

![The menu as a resource: /menu/<int:dish_id> is one dish, where GET returns it (200), PATCH changes some fields (200) and DELETE removes it (204); /menu is the collection, where GET lists dishes (200) and POST adds one (201 Created with a Location header)](../../../images/fl-menu-resource.svg)

Notice there's no `/addDish` or `/deleteDish`. The method already says "add" or "delete", so the path only needs to say *what*. This is the style called REST, and [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] explains it properly. Here we just use it.

## A place to keep the dishes
<!-- bite: 1bd50693-9ecd-406c-843f-553164e84bbe -->

We don't have a database yet; that comes in [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]]. For now, a list in memory will do. It resets every time the app restarts, which is fine while we're learning.

Flask has no model layer to declare, so a dish is a plain **dictionary** — Python's named-values bundle, and already JSON-shaped. Replace `app/main.py` with this start (the views from Your First Flask Server are rewritten as `@app` routes inside the factory for now; the Blueprint at the end of this lesson moves them out):

```python
from flask import Flask, abort, jsonify, request


def create_app():
    app = Flask(__name__)

    dishes = [
        {"id": 1, "name": "Jollof rice", "price_naira": 1500, "available": True},
        {"id": 2, "name": "Beans and plantain", "price_naira": 1200, "available": True},
        {"id": 3, "name": "Pounded yam and egusi", "price_naira": 2500, "available": False},
    ]
    next_id = 4

    def find_dish(dish_id):
        for dish in dishes:
            if dish["id"] == dish_id:
                return dish
        abort(404, description="Dish not found")

    return app
```

`abort(404, description="Dish not found")` stops the view on the spot and Flask answers 404 (an HTML page, for now — Middleware gives it your shape). This is a different 404 from Your First Flask Server's: there, *no route* matched. Here the route matched fine, but the dish doesn't exist. Both mean "not found", and the client doesn't need to know which.

## Reading the query string: listing dishes
<!-- bite: f353ee4b-40a5-496b-a63b-4e8f83d6edab -->

```python
    @app.get("/menu")
    def list_menu():
        available = request.args.get("available")
        if available is None:
            return dishes
        wanted = available == "true"
        return [dish for dish in dishes if dish["available"] == wanted]
```

```bash
curl http://127.0.0.1:5000/menu
curl "http://127.0.0.1:5000/menu?available=true"
```

Two things to notice, both Flask-honest. First, the query value arrives as the **text** `"true"`, and nothing converts it for you: `available == "true"` is your conversion, written by hand. Ask for `?available=maybe` and this code silently treats it as `wanted = False` and lists the unavailable dishes — where FastAPI's subject answered 422 at the door. That hole is real, and closing it properly is [[backend/frameworks/flask/02-the-core-backend/007-validation-1|Input Validation 1]]'s job; here we just don't pretend it isn't there. Second, the query string is optional: the same route answers both requests, because `request.args.get` returns `None` when the key is absent. That's what query strings are for, extras that change *how* you get the resource, not *which* resource.

## Reading a path parameter: one dish
<!-- bite: 30dd76ab-1dd7-4b4a-ae76-0e7de29aeced -->

```python
    @app.get("/menu/<int:dish_id>")
    def get_dish(dish_id):
        return find_dish(dish_id)
```

```bash
curl http://127.0.0.1:5000/menu/2
curl -i http://127.0.0.1:5000/menu/99
curl -i http://127.0.0.1:5000/menu/specials
```

`<int:dish_id>` is a slot with a **converter**: for `/menu/2`, Flask passes `dish_id=2` as an integer, because `int:` only matches digits and converts them. For `/menu/99` nothing matches in our list, so `find_dish` aborts with the 404. For `/menu/specials` — hold that thought until "The order of routes matters" below.

## Reading the body: adding a dish
<!-- bite: a37d44fe-06f1-459b-8b78-14c7af198c65 -->

```python
    @app.post("/menu")
    def add_dish():
        nonlocal next_id
        data = request.get_json()
        dish = {
            "id": next_id,
            "name": data.get("name"),
            "price_naira": data.get("price_naira"),
            "available": True,
        }
        next_id += 1
        dishes.append(dish)
        return jsonify(dish), 201, {"Location": f"/menu/{dish['id']}"}
```

```bash
curl -i -X POST http://127.0.0.1:5000/menu \
  -H "Content-Type: application/json" \
  -d '{"name":"Ofada rice","price_naira":2000}'
```

`-X POST` sets the method, `-H` says "this body is JSON", and `-d` is the body itself. The answer is `201 Created`, not 200, because something new now exists — the status is in the tuple you return, where it belongs. The `Location` header tells the client where to find it. Good APIs do both, and clients rely on them.

Two Flask facts about that body, stated honestly. `request.get_json()` parses the JSON text into a dictionary — but if the body is malformed JSON it answers **400**, and if it arrives without a JSON content type it answers **415**, both before your view's next line runs. And what it does *not* check is the sense of the values: send no `name` at all and `data.get("name")` is `None`, stored happily in a dish. Checking every value properly is [[backend/frameworks/flask/02-the-core-backend/007-validation-1|Input Validation 1]]. Keep the hole in mind; we'll close it.

## Changing and removing a dish
<!-- bite: bf296f45-d70f-4353-8baf-38a70f0f8a81 -->

```python
    @app.patch("/menu/<int:dish_id>")
    def change_dish(dish_id):
        data = request.get_json(silent=True) or {}
        dish = find_dish(dish_id)
        for field in ("name", "price_naira", "available"):
            if field in data:
                dish[field] = data[field]
        return dish

    @app.delete("/menu/<int:dish_id>")
    def remove_dish(dish_id):
        dishes.remove(find_dish(dish_id))
        return "", 204
```

PATCH only changes the fields the client sent: the `if field in data` check is the whole trick, so sending `{"price_naira": 1400}` leaves the name alone. (`silent=True` makes a bad or missing body come back as `None` → `{}`, so a PATCH with no usable body changes nothing instead of erroring; PUT would replace the whole dish, so the client would have to send every field.) DELETE answers `204 No Content`: it worked, and there's nothing more to say — note the empty string body, because a 204 must not carry one.

```bash
curl -X PATCH http://127.0.0.1:5000/menu/2 \
  -H "Content-Type: application/json" -d '{"price_naira":1400}'
curl -i -X DELETE http://127.0.0.1:5000/menu/3
```

## Path parameters or query parameters?
<!-- bite: 1b265dd9-f4ab-4f34-8d49-b200ffba34bc -->

You've now used both, so here's the rule for choosing.

1. **A path parameter says *which thing*.** `/menu/2` is dish 2. Take the `2` away and you're asking for something else. If it identifies the resource, it goes in the path.
2. **A query parameter says *how you want it*.** `/menu?available=true` is still the menu, just filtered. Take the query away and you still get the menu. Filters, searches, sorting, page numbers and "which fields to include" all go in the query.

So `GET /orders?customer=ada&status=pending` is the orders list, filtered. And `GET /customers/ada/orders` is "Ada's orders" as its own resource. Both are fine REST. Pick one and use it everywhere.

Query parameters get a whole lesson later, [[backend/frameworks/flask/03-designing-the-api-properly/017-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1]], because once the menu has 500 dishes, "give me everything" stops working.

One more thing you may have noticed: success answers are a bare list, a dish, or a 204, and failures are Flask's default HTML or `{"error": ...}` once Middleware shapes them. A client has to guess what it'll get. In [[backend/frameworks/flask/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]] every response, good or bad, gets one predictable shape.

## The order of routes matters
<!-- bite: dbb1f682-4423-4f1d-b4dc-8d62280029ea -->

Mama wants a "today's specials" page. You add it at the bottom, below the one-dish route:

```python
    @app.get("/menu/specials")
    def specials():
        return [dish for dish in dishes if dish["price_naira"] < 1500]
```

Before you try it, predict: what does `GET /menu/specials` return?

It returns the specials, even down here — and this is where Flask differs from both Express and FastAPI. Those two walk their routes **in the order you wrote them**, first match wins. Werkzeug, underneath Flask, does something else: it **ranks** every rule by how specific it is — a fully static path outranks an `int` converter, which outranks the default string converter — and the best-ranked matching rule answers, whatever order you registered them in. `/menu/specials` is static, so it outranks `/menu/<int:dish_id>`; the `int` slot would have rejected `"specials"` anyway. `GET /menu/2` still reaches the one-dish view, with `dish_id=2` as an integer.

Two edges of the same ranking are worth knowing now. A route written with a trailing slash behaves differently from one without: our routes have no trailing slash, so `GET /menu/2/` is a 404 (strict slashes); a route defined *with* the slash, like `/menu/`, answers `GET /menu` with a 308 redirect to the slashed form. And GET routes answer HEAD and OPTIONS automatically — that `Allow` header from Your First Flask Server is Flask telling the truth about it.

## Seeing the route order
<!-- bite: 32e78869-a746-422b-8680-9679af3dbb93 -->

Here are both cases side by side. On the left, our `int` slot rejects "specials" and the static path — best rank — answers. On the right, the trap: a **string** slot alone accepts any text, swallows "specials", and the dish lookup answers 404.

![Route order in Flask: Werkzeug ranks rules by specificity, so a static path beats an int converter and an int beats the default string converter in either registration order; a string slot alone swallows specials and the dish lookup answers 404 Dish not found](../../../images/fl-route-order.svg)

The habit is still: put fixed paths **before** paths with parameters. In Flask you get away with the wrong order more often than in Express or FastAPI, because the ranking rescues you — but fixed-first costs nothing, reads clearly, and keeps working when an ID shape changes (a string slug, a UUID) and the ranking stops protecting you. This "most specific rule wins" rule comes back again and again. Keep it close.

## Grouping routes with a Blueprint
<!-- bite: 0470be2d-c55b-495e-9a78-7357a45aadc4 -->

Look at our file. Every menu route starts with `/menu`, every view is nested inside `create_app()`, and soon we'll have `/orders` and `/auth` too. One long file gets hard to read fast, and views nested in a factory can't be imported or reused anywhere else.

A `Blueprint` is a mini-app that holds a group of routes at module level. Give it the shared prefix once, write the paths relative to it, then register it on the app in the factory:

```python
from flask import Blueprint, Flask, abort, jsonify, request

menu = Blueprint("menu", __name__, url_prefix="/menu")


@menu.get("")
def list_menu():
    ...


@menu.get("/specials")
def specials():
    ...


@menu.get("/<int:dish_id>")
def get_dish(dish_id):
    ...
```

```python
def create_app():
    app = Flask(__name__)
    app.register_blueprint(menu)
    return app


app = create_app()
```

`app.register_blueprint(menu)` says "handle everything under `/menu` with this blueprint". Inside, `""` means `/menu` and `"/<int:dish_id>"` means `/menu/<int:dish_id>`. Same routes, now at module level where views belong, in one group. The dishes list and `find_dish` move to module level beside the blueprint too (they were only nested to keep the factory tidy) — and a module-level list shared by every app instance is a smell [[backend/frameworks/flask/02-the-core-backend/005-structuring-a-flask-app|Structuring a Flask App]] fixes properly with repositories. In Structuring a Flask App each feature gets its own file and its own blueprint.

## The Python in this lesson
<!-- bite: faadc4a8-4106-4118-8a76-836a06f59484 -->

1. **`{"id": 1, "name": "Jollof rice", ...}`**: This is a **dictionary**: named values in braces. A dish is one dictionary, and Flask jsonifies it without being asked.
2. **`dish["id"]`, `data.get("name")`**: Square brackets read a key that must exist; `.get(...)` reads a key and gives `None` if it doesn't. The POST view uses `.get` for client data, which is exactly why a missing `name` becomes a stored `None` until validation closes that hole.
3. **`request.args.get("available")`**: `request` is Flask's proxy for the current request (Your First Flask Server's context bite). `request.args` is the query string as a dictionary-like object, and its values are always text.
4. **`nonlocal next_id`**: Inside `create_app`, the views are nested functions. Assigning to `next_id` in `add_dish` would make it a local unless declared; `nonlocal` says "the `next_id` in the enclosing function". (At module level the word is `global` instead.)
5. **`[dish for dish in dishes if dish["price_naira"] < 1500]`**: This is a **list comprehension**: build a new list from the old one, keeping only items where the condition holds.
6. **`abort(404, description="Dish not found")`**: `abort` raises an HTTP exception that ends the view. Flask turns it into a response with that status; nothing after the `abort` in this call path runs.

## The Python in this lesson, continued
<!-- bite: 33b1bb8f-bd31-4740-b51f-71392a68bcc9 -->

The rest of the Python this lesson used.

7. **`request.get_json(silent=True) or {}`**: Without `silent`, bad JSON raises its own 400 inside Werkzeug. With `silent=True` it returns `None`, and `or {}` turns that `None` (or an empty body) into an empty dictionary PATCH can safely loop over.
8. **`if field in data: dish[field] = data[field]`**: `in` on a dictionary asks whether the key is present. PATCH copies only the fields the client actually sent, so unsent fields keep their values instead of becoming `None`.
9. **`return jsonify(dish), 201, {"Location": f"/menu/{dish['id']}"}`**: The three-part tuple from Your First Flask Server, with an **f-string** building the `Location` value from the new dish's ID.
10. **`return "", 204`**: An empty string body with a no-content status. A 204 response carries no body at all, which is why the first item is `""` and not a dish with its fields blanked.

## Common mistakes
<!-- bite: 34a64553-088a-44ef-bbaf-e2c9d595033b -->

1. **Verbs in paths.** `/getDish/2` instead of `GET /menu/2`. The method is already the verb.
2. **Always answering 200.** Created things are 201, empty answers are 204, missing things are 404. Clients make decisions from the status — and in Flask the status lives in the tuple you return, not in a prayer at the end of the view.
3. **Treating the query as converted.** `available` arrives as the text `"true"`, because Flask converts nothing outside a path converter. `?available=maybe` silently means "not true" here; nothing answers 422 until validation does.
4. **Assuming registration order decides (the Express and FastAPI habit).** Werkzeug ranks by specificity: static beats `int` beats string, in either order. The trap that remains is a string slot with no static route registered, swallowing `/specials` into a dish lookup.
5. **Trailing-slash surprises.** `GET /menu/2/` is a 404; a route defined as `/menu/` redirects `GET /menu` to `/menu/` with a 308. Pick one spelling per route and use it everywhere (this subject writes none).
6. **PATCH that overwrites with `None`.** Copying every field, sent or not, erases the fields the client didn't mention. The `if field in data` check is the whole fix.

## Check your understanding
<!-- bite: 1aff054f-ed9d-4537-b9c3-2c1b4c0e5632 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0a25d08d" -->
   A client wants all the dishes that are available today. Which request fits a REST design?

   - [x] `GET /menu?available=true`
   - [ ] `GET /menu/available`
   - [ ] `POST /menu/filter` with `{ "available": true }`
   - [ ] `GET /getAvailableDishes`

   <details><summary>Answer</summary>

   It's still the menu, just filtered, so the filter goes in the query string. In Flask the view reads the text `"true"` itself and compares; nothing converts it for you.

   </details>

2. <!-- q: mcq id="64b6938d" -->
   Where does each piece of this request land in the view? `GET /menu/5?available=true`, against `def get_dish(dish_id)` on route `/menu/<int:dish_id>` with `request.args.get("available")` read inside.

   - [x] `dish_id` is the integer `5` passed from the path converter, and `available` is the text `"true"` from the query string
   - [ ] `dish_id` is the text `"5"` from the query, `available` is the boolean `True` from the path
   - [ ] Both arrive converted, because Flask reads the annotations like FastAPI does
   - [ ] The path part stays in the URL and only the query reaches the view

   <details><summary>Answer</summary>

   The `int:` converter converts the path slot and hands the view a number. The query string has no converter: `request.args` gives you text, and comparing it to `"true"` is your conversion, written by hand.

   </details>

3. <!-- q: exact id="6d27b22a" answer="201" -->
   A `POST /orders` succeeds and a new order now exists. What status code should the API answer with?

   <details><summary>Answer</summary>

   201 Created, with a `Location` header saying where the new order lives. In Flask that status goes in the returned tuple: `return jsonify(order), 201, {"Location": ...}`. 200 only means "it went fine".

   </details>

4. <!-- q: exact id="53030bf5" answer="204" -->
   A `DELETE /menu/3` succeeds and there's nothing more to say. What status code fits?

   <details><summary>Answer</summary>

   204 No Content: it worked, and the response has no body. The view returns `return "", 204`.

   </details>

5. <!-- q: open id="b60b4a8a" -->
   An app registers `GET /menu/<int:dish_id>` first and `GET /menu/specials` below it. A request for `GET /menu/specials` arrives. What runs, and what would change if `dish_id` used the default string converter and no specials route existed?

   <details><summary>Answer</summary>

   The specials view runs. Werkzeug ranks rules by specificity rather than taking the first match: the static path outranks the `int` converter (which would reject `"specials"` anyway), so registration order does not save or sink you here. With a string slot and no static route, `<dish_id>` matches `"specials"` as text, the one-dish view runs, finds no such dish, and answers 404. The habit either way: fixed paths before parameter paths.

   </details>

6. <!-- q: mcq id="212b7230" -->
   A request to `GET /menu?available=true` arrives, and the view reads `request.args.get("available")`. What is that value inside the view?

   - [x] The text `"true"`
   - [ ] The boolean `True`
   - [ ] `None`, until you parse the query string yourself
   - [ ] The number 1

   <details><summary>Answer</summary>

   Flask converts nothing in the query string. You get the text, and `available == "true"` is the conversion. An unrecognised value like `?available=maybe` compares unequal to `"true"` and is silently treated as false; closing that hole is Input Validation 1's job.

   </details>

## Practice
<!-- bite: 1ac6cadd-ba72-458d-8642-1365e935cf8e -->

Mama Put API needs orders. Using a second list of dictionaries and a second blueprint mounted at `/orders`, add:

1. `POST /orders` with a body like `{ "dish_id": 1, "quantity": 2 }`. Answer 201 with the new order, which has an `id`, the `dish_id`, the `quantity`, and `status: "pending"`, plus a `Location` header.
2. `GET /orders/<int:order_id>` returns one order, or 404.
3. `PATCH /orders/<int:order_id>/status` with `{ "status": "ready" }` changes the status.

Edge cases: ordering a dish that doesn't exist should answer 404, not create an order.

**Done when** you can create an order with `curl`, fetch it, mark it ready, and fetch it again to see the new status.

## Your project so far
<!-- bite: 07e52126-8bb2-43a0-ae0d-69e87a60d042 -->

```text
mama-put/
├── pyproject.toml
├── uv.lock
└── app/
    ├── __init__.py
    └── main.py        ← the dishes list of dicts, find_dish, the menu
                          blueprint (list, specials, get one, add, change,
                          remove) registered by create_app, and app =
                          create_app() (the orders practice adds a second
                          blueprint here)
```

## Before moving on
<!-- bite: e44a4cfe-ef46-45b2-a9b5-09be592bd8a2 -->

You can now design a resource's routes, read the three places a request carries data (path converter, query text, JSON body) in Flask's way, answer with the right status, and keep related routes together with a blueprint.

But look at what we keep repeating. Every route that takes an ID does the same "find it or 404" through `find_dish`. Every route will soon need "is this user logged in?". And the request passes through work that isn't any route's business — logging it, timing it. In Flask that around-the-route work has hooks with their own names: **before_request** and **after_request** for the whole app, decorators for one view, and **error handlers** for the app's own 404 and 500. [[backend/frameworks/flask/02-the-core-backend/004-middleware|Middleware]] is about all of them.

**Next:** [[backend/frameworks/flask/02-the-core-backend/004-middleware|Middleware]]. How one piece of work (logging every request, finding the dish, checking a staff key) runs around many routes without being copied into each, and why the order of that work is the behaviour.

## Related
<!-- bite: 02e6fb06-b524-4985-8f57-40561f0dae4c -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — the design ideas behind these routes
- [[backend/frameworks/flask/02-the-core-backend/002-flask|Previous: Your First Flask Server]]

## About this lesson
<!-- bite: 223fb430-fa42-4ade-9c00-928278e48180 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/003-routing|Routing]] in Flask idiom, against the in-memory state Routing itself created, and not run as a whole. The route-order claim here (Werkzeug ranks static above `int` above string, in either registration order) is asserted in `scripts/diagrams/backend_flask.py` and was checked against a real Flask 3.1 test client while writing; the `get_json` 400/415 behaviour likewise.
- **Level:** Beginner. Lesson 03 of [[backend/frameworks/flask/index|Flask]]. Covers routes for every common method, path converters, query parameters as text, JSON bodies via `request.get_json()`, status codes, Werkzeug's specificity ranking, and grouping routes on a `Blueprint`.
