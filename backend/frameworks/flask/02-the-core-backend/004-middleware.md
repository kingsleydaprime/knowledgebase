---
id: 55aa22cd-1bdf-4641-8bc0-fd5fcb6d31b3
---

# Middleware

**Middleware is code that wraps your app: some of it runs before your views, some after, and the response passes back through on its way out.**

## Before you start
<!-- bite: b2dc5faa-bc1b-4127-977c-5db099893dae -->

You should have the menu blueprint from [[backend/frameworks/flask/02-the-core-backend/003-routing|Routing]], and your orders blueprint from its practice.

After this lesson you will be able to:

1. Explain what `before_request` and `after_request` hooks do, and what returning a response early from a before hook means.
2. Write the logger pair (before stores the time on `g`, after prints it), and say why before hooks run in registration order but after hooks run in reverse.
3. Write two decorators, `load_dish` and `kitchen_only`, that wrap one view each.
4. Shape the app's own 404 and 500 answers with error handlers.

## What middleware is
<!-- bite: 1d589227-698c-41e0-9fa6-2d7c879e9ee2 -->

Our routes work, but some jobs don't belong to any one route: logging every request, "find this dish or 404", soon "is this person kitchen staff?". So where does work that runs around many routes go? In Flask it has three homes with different scopes: `before_request` and `after_request` hooks around the whole app, decorators around one view, and — when you need it — WSGI middleware wrapped around the app object itself. In Express there is one `next()` chain every request walks down. Flask deliberately has no such chain: instead there are hooks. A **before hook** runs before the view and may answer the request itself; an **after hook** always receives the finished response and may change it; a **decorator** wraps one view and runs code on both sides of it. Knowing which home a job belongs in is most of this lesson.

In this lesson we write the logger hooks, see why hook order is behaviour, turn `find_dish` into a `load_dish` decorator, guard the write routes with `kitchen_only`, and meet the app's 404 and 500 handlers.

## Where we stopped
<!-- bite: 18582519-5a26-446c-b323-0477e0b4b978 -->

At the end of Routing we noticed three things that didn't fit inside any single route:

1. "Find the dish or answer 404", the same `find_dish` call in GET, PATCH and DELETE.
2. Soon, "is this person kitchen staff?", which only the write routes need.
3. And nobody is logging anything: the terminal shows Flask's own request lines, not "PATCH /menu/2 took 1 ms".

These are all the same kind of thing: work that should happen **around** your routes, not inside one of them. Flask's answers are hooks and decorators.

## Think of it like this
<!-- bite: 43299b09-33b5-410d-a818-440c4640b3be -->

Back to Mama Put's stand, but now she has helpers. An order goes down the line and the answer comes back up it:

1. The first helper writes the order in the book (a before hook noting the time).
2. The second checks the customer has paid (a staff check).
3. The third checks the pot isn't empty (load the dish or say "finished").
4. Mama dishes the food (your view).
5. On the way back, the helpers stamp the receipt and the first helper writes how long it took (after hooks).

Each helper either passes the order down the line, or stops it and answers the customer straight away ("you haven't paid", "jollof is finished"). Mama only sees orders that got past everybody.

**Where the picture stops working.** In Express the helpers are one chain you walk down with `next()`. In Flask there is no chain to walk: before hooks are a list Flask calls in order, and the moment one of them returns a response the rest — later before hooks and the view — never run. After hooks are a separate list Flask calls on the way back, in reverse order, and each one *must* hand the response on. And the paid/finished checks are not hooks at all in this lesson: they are decorators wrapped around one view, which is Flask's way of saying "only for this route". Three homes, three scopes.

## Terms used in middleware
<!-- bite: ecc6c304-f69e-45a2-8859-f94cc8416b49 -->

1. **Before hook**: This is also called a **preprocess function**. It is a function registered with `@app.before_request` (or `@bp.before_request` on a blueprint). Flask runs every before hook before the view, in the order they were registered. Returning `None` (the default) means "carry on"; returning a response means "answer with this, and run nothing else".
2. **After hook**: This is also called a **postprocess function**. It is a function registered with `@app.after_request`. Flask runs after hooks on the way back, in **reverse** registration order, each receiving the response. An after hook must return the response (changed or not) — forgetting breaks the request.
3. **`g`**: This is Flask's per-request scratch space, described in Your First Flask Server. Hooks and views in the same request share it, so a before hook can stash the start time and an after hook can read it back.
4. **Decorator wrapper**: This is a function that takes a view and returns a new function to run in its place. `load_dish` and `kitchen_only` are wrappers: Flask registers the wrapper as the view, and the wrapper decides whether to call the real view at all.
5. **Error handler**: This is a function registered with `@app.errorhandler(404)` (or for 500, or for an exception type) that turns an error into your own response shape.
6. **WSGI middleware**: This is a callable wrapped around the app object itself (`app.wsgi_app = ...`), sitting outside Flask entirely. Flask-CORS and proxy-fixing tools work this way. This lesson doesn't need one; the hooks and decorators cover its jobs.

## Writing your first hooks: a logger
<!-- bite: e1b6365d-68b9-4654-93fb-99d33e6ac615 -->

Mama wants to know what people are asking for. A logger needs both sides of the trip — the time on the way in, the status and duration on the way out — so it is a before/after pair, registered inside `create_app()` in `app/main.py`:

```python
import time

from flask import Flask, g, request


def create_app():
    app = Flask(__name__)

    @app.before_request
    def log_start():
        g.started_at = time.perf_counter()

    @app.after_request
    def log_finish(response):
        elapsed_ms = (time.perf_counter() - g.started_at) * 1000
        print(f"{request.method} {request.path} -> {response.status_code} ({elapsed_ms:.0f} ms)")
        return response
```

Make a few requests and watch the server's terminal:

```text
GET /menu -> 200 (2 ms)
GET /menu/99 -> 404 (0 ms)
POST /menu -> 201 (1 ms)
```

Read it slowly, because it shows the in-and-out idea from the everyday picture:

1. On the way **in**, the before hook notes the time on `g` — the per-request scratch space both hooks share.
2. The view (or an error handler) produces the response.
3. On the way **out**, the after hook knows the status code, so it can print it with the time taken, and `return response` lets it leave.

Forget the `return response`, and the after hook hands Flask `None` where a response must be: the request fails instead of answering. Try it once on purpose, so you recognise the symptom.

## Order is behaviour
<!-- bite: 003b8324-4af6-464a-9fb9-17c1d0379061 -->

Now add a second after hook, below the logger in `create_app()`:

```python
    @app.after_request
    def stamp_response(response):
        response.headers["X-Mama-Put"] = "open"
        return response
```

Predict before you run it: on the way out, which after hook runs first, the logger (registered first) or the stamper (registered second)?

The stamper runs first. **After hooks run in reverse registration order**: the last one registered is the first to touch the response on its way back. Check with `curl -i`: every response, even the 404 for `/nope`, carries `x-mama-put: open`, because after hooks run on error-handler responses too. Before hooks are the mirror image — they run in registration order, app hooks before blueprint hooks. (These orders are asserted in this subject's diagram script, from the same behaviour a real Flask test client shows.)

Two Flask differences from Express to keep straight:

1. **There is no file position switch.** In Express, `app.use(...)` below a route never runs for it. Here, app hooks wrap every route wherever in the file you register them; blueprint hooks (`@menu.before_request`) wrap only that blueprint's routes, and run after the app's before hooks. What matters is the order *among the hooks themselves*, and whether a job is app-wide, blueprint-wide or one view's.
2. **Order still decides behaviour.** An after hook registered before the logger prints through a different layer; a before hook that answers early (see the guard shape below) skips every later before hook and the view. Same habit as every framework: when something "isn't running" (or runs when it shouldn't), check the order first.

The guard shape — a before hook that answers early — is worth seeing once, because auth and rate limits later use exactly it:

```python
@app.before_request
def staff_only():
    if request.path.startswith("/menu") and request.method != "GET":
        if request.headers.get("X-Staff-Key") != "jollof123":
            return jsonify(error="Kitchen staff only"), 401
```

Returning a response from a before hook short-circuits: no later before hook runs, and no view runs. In this lesson the staff check itself lives in a decorator instead, because it belongs to three specific views — but the mechanism is the same, and the sketch above is the app-wide version of it.

## Seeing the chain
<!-- bite: d20e33cb-fc2d-485d-873b-73b84b5ba097 -->

Here is the whole trip for one request, `PATCH /menu/2`, once this lesson is done. Each wrapper either passes (the view runs) or answers (the view never runs). The logger acts twice: on the way in, and again on the way out.

![One PATCH /menu/2 through Flask: the log_start before_request runs first and stores the time on g, the menu blueprint matches the path, the kitchen_only and load_dish decorators wrap the view (401 or 404 stops it), then stamp_response and log_finish run on the way out in reverse registration order](../../../images/fl-middleware-chain.svg)

## Removing the repetition: the `load_dish` decorator
<!-- bite: f89ee2ce-b259-4378-95b6-07edc9eb64e2 -->

The one-view version of the same idea is a decorator. `find_dish` already does the find-or-404; a wrapper around the view can call it first and stash the result on `g` for the view to read:

```python
import functools

from flask import g


def load_dish(view):
    @functools.wraps(view)
    def wrapper(dish_id):
        g.dish = find_dish(dish_id)
        return view(dish_id)

    return wrapper
```

```python
@menu.get("/<int:dish_id>")
@load_dish
def get_dish(dish_id):
    return g.dish
```

Read the shapes as Flask reads them: the wrapper receives the same `dish_id` argument Flask would have passed the view; `find_dish` aborts with the 404 before the view body ever runs if the dish is missing; if it finds the dish, the result rides on `g` and the view reads it back. One copy of the check, shared by every one-dish route — and `functools.wraps` copies the view's name onto the wrapper, so Flask registers the endpoint under the right name. (Without it, every wrapped view would register as `wrapper` and collide.)

Notice what this is *not*: it is not FastAPI's `Depends(load_dish)`. There is no resolver filling a parameter — the view asks for `g.dish` explicitly, and nothing would stop a view from reading `g.dish` when no decorator set it (an `AttributeError` would tell you). The decorator is Flask's per-route wrap; [[backend/frameworks/flask/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] names this trade against `Depends()` properly.

## Middleware you guard with: `kitchen_only`
<!-- bite: fd170bde-df75-40fd-9ffb-52657f4d64f1 -->

Not everything should run for every request, and not everything should run for all requests of one blueprint either. The staff check belongs on the write routes only, as a decorator that needs nothing but the header:

```python
from flask import jsonify, request


def kitchen_only(view):
    @functools.wraps(view)
    def wrapper(*args, **kwargs):
        if request.headers.get("X-Staff-Key") != "jollof123":
            return jsonify(error="Kitchen staff only"), 401
        return view(*args, **kwargs)

    return wrapper
```

Attach it where it belongs, on POST, PATCH and DELETE but not on the GETs — customers can still read the menu. Stacked with `load_dish`, the order of the decorators decides which refusal wins, so write it guard-outside:

```python
@menu.patch("/<int:dish_id>")
@kitchen_only
@load_dish
def change_dish(dish_id):
    data = request.get_json(silent=True) or {}
    dish = g.dish
    for field in ("name", "price_naira", "available"):
        if field in data:
            dish[field] = data[field]
    return dish
```

Decorators apply bottom-up ( `load_dish` wraps the view first), so execution runs top-down: `kitchen_only` checks the header first and answers 401, and only then does `load_dish` look for the dish and possibly answer 404. A wrong key on a missing dish gets 401 — the guard outside, the lookup inside, on purpose.

(A secret header is not real security. It's a stand-in until we do proper logins in [[backend/frameworks/flask/04-who-can-do-what/025-authentication-1|Authentication 1]].)

Most real apps also use middleware written by other people — a CORS middleware for browser access and security headers arrive in [[backend/frameworks/flask/04-who-can-do-what/030-security-1|Security 1]]. In Flask those are usually extensions that register hooks or wrap `wsgi_app`: the same three homes, other people's code in them.

## The app's own 404 and 500
<!-- bite: 0ec48270-2025-4393-b457-bb955b2b873b -->

Two more pieces go on the app itself inside `create_app()`. We'll give every response one proper shape in [[backend/frameworks/flask/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]], but the registration is worth knowing now:

```python
    @app.errorhandler(404)
    def not_found(error):
        return jsonify(error=error.description), 404

    @app.errorhandler(500)
    def server_error(error):
        return jsonify(error="Something went wrong"), 500
```

The 404 handler catches both kinds of not-found from Routing: an unknown path (Werkzeug's own description, a full sentence about checking your spelling, becomes the `error` value) and `find_dish`'s `abort(404, description="Dish not found")` (its description comes through as `"Dish not found"`). Try both with `curl` and read the difference — it is exactly why Errors 1 gives every answer one business shape. The 500 handler is the net under everything else: unhandled errors are logged by Flask with their real cause server-side, and the client gets one fixed sentence. More specific handlers win over this one, so a 404 still answers 404.

A blueprint can carry its own handlers too — `@menu.errorhandler(404)` would shape only errors raised inside menu views, leaving the app-wide paths to the app handler. This subject mostly uses app-wide ones, in `shared/` from Structuring a Flask App on.

## The Python in this lesson
<!-- bite: d31781a7-f38c-4e3a-a829-ab8af88de862 -->

1. **`@app.before_request`**: The same decorator idea as `@app.get("/")`, with no argument: it registers the function below in the app's before-hook list. Order in that list is registration order.
2. **`g.started_at = time.perf_counter()`**: `g` is a proxy object for the current app context's scratch space (Your First Flask Server). Setting an attribute on it is how hooks that run at different times in one request pass values to each other.
3. **`functools.wraps(view)`**: This decorator copies the wrapped function's name and docstring onto the wrapper. Without it, Flask would see every decorated view as a function called `wrapper` — same endpoint name, registered three times.
4. **`wrapper(dish_id)` and `wrapper(*args, **kwargs)`**: `*args` and `**kwargs` collect whatever arguments Flask passes, so one wrapper shape fits views with different parameters. `load_dish` names `dish_id` because it needs it; `kitchen_only` passes everything through unnamed.
5. **`decorators apply bottom-up`**: In a stack, the decorator nearest the function wraps it first, so the topmost decorator is the outermost wrapper and runs first. Stack order is execution order, read top to bottom at call time.
6. **`error.description`**: An `HTTPException` carries a human-readable `description` — yours if you used `abort(..., description=...)`, Werkzeug's default sentence otherwise. The handler receives the exception object, not the status code alone.

## The Python in this lesson, continued
<!-- bite: 8e46af7a-4f55-419f-b430-a35202b19d97 -->

The rest of the Python this lesson used.

7. **`request.headers.get("X-Staff-Key")`**: Headers are case-insensitive, and `.get` returns `None` for a missing one — which is not equal to the key, so a missing header is refused here instead of crashing.
8. **`return jsonify(error="Kitchen staff only"), 401`**: The wrapper answers by returning a response instead of calling the view. This is the short-circuit: nothing inside the wrapper runs.
9. **`response.headers["X-Mama-Put"] = "open"`**: An after hook receives the finished response object and can change it — headers included — before returning it on its way out.

## Common mistakes
<!-- bite: 5678b777-4138-4a9e-8258-634f03bf7c48 -->

1. **Forgetting `return response` in an after hook.** The hook hands Flask `None` where a response must be, and the request fails instead of answering. If every request breaks the moment you add a hook, look here first.
2. **Expecting file position to switch hooks off.** It doesn't in Flask: app hooks wrap every route wherever you register them. To limit work to some routes, use a blueprint hook, a decorator, or check the path yourself.
3. **Putting a per-route check in an app hook.** A staff check as a before hook also runs for `GET /menu`, for the 404 of a typo'd path and for every other blueprint. `@kitchen_only` on the write views only is the precise tool.
4. **Stacking decorators in the wrong order.** `@load_dish` outside `@kitchen_only` would answer 404 for a missing dish before the staff check ever runs — and leak which IDs exist to anyone. Guard outside, lookup inside.
5. **Wrapping without `functools.wraps`.** Every wrapped view registers under the name `wrapper`, and Flask refuses or shadows the duplicates. Decorate the wrapper with `@functools.wraps(view)`, every time.
6. **A catch-all handler that hides real errors from yourself.** The 500 handler answers the client politely, but make sure the real exception is in your server log — Flask logs unhandled exceptions before the handler answers, and that log line is yours to keep.

## Check your understanding
<!-- bite: 6ea80c61-4725-4760-ac55-9720125e6ff1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0bbc7d08" -->
   A before hook returns a response of its own — say, a 401. What happens next?

   - [x] Flask sends that response: no later before hook runs, and no view runs
   - [ ] Flask carries on to the next before hook, then the view, and only uses the returned response if the view fails
   - [ ] The request is sent back to an earlier hook to ask again
   - [ ] Flask runs the view anyway and appends the hook's response to the view's

   <details><summary>Answer</summary>

   Returning a response from a before hook short-circuits the request. To carry on instead, a before hook returns `None`; before answering, it commonly also stashes things on `g` for later hooks and the view, as the logger does with the start time.

   </details>

2. <!-- q: mcq id="879c5379" -->
   An app registers an after hook `log_finish` first and `stamp_response` second. On the way out, which runs first?

   - [x] `stamp_response`: after hooks run in reverse registration order
   - [ ] `log_finish`: hooks run in the order they were registered
   - [ ] Whichever is written above the routes in the file
   - [ ] Both at once; Flask runs the hooks in parallel

   <details><summary>Answer</summary>

   After hooks unwind in reverse: the last registered touches the response first on its way back, then the earlier ones. Before hooks are the opposite — registration order, app hooks before blueprint hooks.

   </details>

3. <!-- q: open id="49ceafc2" -->
   The logger prints `GET /menu -> 200 (2 ms)`. Why does it print in the after hook instead of straight away in the before hook?

   <details><summary>Answer</summary>

   In the before hook, nobody knows the status code or how long the request will take. The after hook receives the finished response, when both are known; the before hook's only job is to stash the start time on `g` for it.

   </details>

4. <!-- q: mcq id="d89d2b7d" -->
   Every request fails with a server error the moment you add an after hook, and no view code changed. What's the most likely cause?

   - [x] The after hook never returns the response (`return response` is missing)
   - [ ] The hook is registered below the routes in the file
   - [ ] The app now has two after hooks
   - [ ] A view answers with 204

   <details><summary>Answer</summary>

   An after hook must hand a response back. Flask gets `None`, there is nothing to send, and the request fails. File position relative to the routes means nothing for app hooks, so that cannot be it.

   </details>

5. <!-- q: gap id="d192c352" answers="reverse" -->
   Before hooks run in registration order; after hooks run in ___ registration order.

   <details><summary>Answer</summary>

   Reverse. The after hooks unwind like a stack on the way back out: last registered, first to touch the response.

   </details>

6. <!-- q: open id="2bff4f14" -->
   `load_dish` stashes the dish on `g.dish` and the view reads it back. In what way is that weaker than FastAPI's `dish: Dish = Depends(load_dish)`?

   <details><summary>Answer</summary>

   Nothing enforces it. There is no resolver filling a declared parameter: a view that forgets the decorator, or reads `g.dish` when nothing set it, fails at runtime with an attribute error instead of being refused at wiring time. And the value's type is whatever the decorator put there — Flask checks nothing. The decorator is a convention the code keeps, not a contract the framework holds.

   </details>

## Practice
<!-- bite: 6254da63-5192-4d50-b90c-49ae8af8a435 -->

1. Write a `load_order` decorator for your orders blueprint from the Routing practice — find the order or abort 404 with description "Order not found", stash it on `g.order` — and use it on its GET and status-PATCH views, the way `load_dish` is used here.
2. Confirm the stamper from "Order is behaviour": `curl -i` a good path and a typo'd path, and check both carry `x-mama-put: open`.

**Done when** `curl -X DELETE /menu/1` without the staff header gets 401, the same with `-H "X-Staff-Key: jollof123"` gets 204, `GET /menu` works with no header at all, `PATCH /orders/99/status` answers the order 404, and both curls in step 2 show the header.

## Your project so far
<!-- bite: 724a9911-4299-4689-9059-7392f0cef731 -->

```text
mama-put/
├── pyproject.toml
├── uv.lock
└── app/
    ├── __init__.py
    └── main.py        ← everything, still in one file, now in this order:
                          log_start / log_finish / stamp_response hooks →
                          load_dish and kitchen_only decorators → the menu
                          blueprint views → the orders blueprint (from the
                          practice) → the 404 and 500 error handlers
```

## Before moving on
<!-- bite: 3048363a-3b3e-4974-9a05-746f9c715189 -->

You now see a Flask app the way Flask sees it: before hooks in registration order, the view (wrapped in any decorators it carries) in the middle, after hooks unwinding in reverse, and error handlers shaping the failures. Order decides behaviour — but in Flask there are three orders to keep apart: among before hooks, among after hooks, and down a decorator stack.

But our `main.py` is getting crowded. The dishes list, two decorators, three hooks, two blueprints, two error handlers, all in one file, with views at module level but the list they share sitting at module level too. Mama's business is growing, and the code needs rooms.

**Next:** [[backend/frameworks/flask/02-the-core-backend/005-structuring-a-flask-app|Structuring a Flask App]]. One file per job — feature folders, blueprints per feature, services and repositories — so each rule, each route and each piece of data has a home you can find.

## Related
<!-- bite: 57ff78e1-a12a-4209-a949-8938109353fa -->

- [[backend/01-foundations/03-the-request-lifecycle-1/index|The Request Lifecycle]] — the same pipeline, in every framework
- [[backend/frameworks/flask/02-the-core-backend/003-routing|Previous: Routing]]

## About this lesson
<!-- bite: 16d44eaa-91ef-4a1f-a5d1-ee693360fe29 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/004-middleware|Middleware]] in Flask idiom (before/after hooks plus view decorators, where Express has one `next()` chain), against the single-file state Routing created, and not run as a whole. Claims to verify on the live run, and on this batch's live-check list: the before-in-order / after-in-reverse behaviour (asserted in `scripts/diagrams/backend_flask.py` and checked against a real Flask 3.1 test client while writing), and the 404 handler receiving both routing 404s and `abort` 404s.
- **Level:** Beginner → Intermediate. Lesson 04 of [[backend/frameworks/flask/index|Flask]]. Covers before/after hooks and `g`, hook order in both directions, the short-circuit shape, route decorators (`load_dish`, `kitchen_only`), and the app's 404 and 500 error handlers.
