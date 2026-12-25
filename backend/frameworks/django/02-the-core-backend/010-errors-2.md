---
id: 9bbdb175-91b3-4162-8d62-dd878b5e1774
---

# Errors and Structured Responses 2: One Error Handler

**One error handler means every failure in the API — door, service, routing or sheer bug — is turned into the same problem shape by the same code, in one place.**

## Before you start
<!-- bite: 36f2f8c5-a104-4a01-80f0-5ae75dfb3c71 -->

You should have the shaped app from [[backend/frameworks/django/02-the-core-backend/009-errors-1|009 — Errors and Structured Responses 1: One Shape, in Business Words]]: envelope successes in the menu views, `AppError` kinds raised by both services, `ValidationFailed` as kind `invalid`, per-view interim 400 catches, and a missing dish answering Django's default 500 page until a handler exists. Pin at 7.

After this lesson you will be able to:

1. Mint a request id on the way in, so error bodies, headers and log lines all agree on it.
2. Register one error handler middleware that turns kinds into problems — and bugs into a plain 500.
3. Delete the per-view interim catches and the hand-answered 405 bodies, replaced by raises.
4. Re-derive the pin: still 7.

## What an error handler is
<!-- bite: 7a5b373d-502c-49f3-91ef-463ca877fe50 -->

Services raise kinds in business words; views stop catching anything; the handler — a middleware wrapping the views — translates each kind into its problem status and body, routes unmatched paths through the app's own 404 problem, and catches whatever nobody expected into a 500 that tells the client almost nothing and logs almost everything. Three doors, one handler stack: an `AppError` becomes its kind's problem, the resolver's no-match becomes `route-not-found`, and any other exception becomes `internal-error`.

## Think of it like this
<!-- bite: 5a3045b7-8e0b-4069-a22e-77b56c96d969 -->

Think of one complaints desk at the stand, with a stamp for every kind of complaint. Customers do not carry their complaint to the cook, the buyer and the cashier in turn; they carry it to the desk. The desk stamps it, writes the slip number on it, and hands back the same form whatever went wrong. The kitchen staff never handle complaint forms at all.

**Where the picture stops working.** A desk can ask what happened. The handler must decide from the exception alone — which is why exceptions here carry structured fields (`kind`, `code`, `message`) instead of prose that needs interpreting. And a bug is not a complaint with a stamp: door three deliberately refuses to describe it to the client at all.

## Where we stopped
<!-- bite: 5d0b242e-eef3-4d4b-b540-474ff46b7933 -->

Failure answers still come from four places: the views' interim 400, the views' hand-written `{"detail": ...}` 404 and 405 bodies, the kitchen guard's own `{"detail": "Kitchen staff only"}` 401, and Django's default pages for everything unhandled — including, since the last lesson, an ordinary missing dish. The root URLconf's `handler404` still answers its old `{"detail": "Not found"}` shape. And Error 1's problem bodies promise a `requestId` that nothing mints yet: the request-id middleware stamps a header on the way out, too late for a body built on the way through.

## Step 1: mint the request id on the way in
<!-- bite: bc5cc68f-9607-439e-a020-828c7d4a3f53 -->

Middleware from 004 stamps the response with an id it picks *after* the view returns. Error bodies are built by code running inside that call, so the id has to exist before the view runs. Edit `RequestIdMiddleware.__call__` in `mama_put_api/middleware.py` — only the first two lines move:

```python
# mama_put_api/middleware.py — RequestIdMiddleware, changed lines marked
    def __call__(self, request):
        started = time.monotonic()
        request_id = request.headers.get("X-Request-Id") or uuid.uuid4().hex
        request.request_id = request_id
        response = self.get_response(request)
        elapsed_ms = round((time.monotonic() - started) * 1000)
        response["X-Request-Id"] = request_id
        print(f"{request.method} {request.path} -> {response.status_code} in {elapsed_ms} ms")
        return response
```

The caller's own `X-Request-Id` still wins when sent; otherwise a fresh uuid hex is minted and stored on the request itself. From here on, anything inside — handler, guard, `handler404` — can read the same id the header will carry. The log line, the header and the problem body's `requestId` are one value, minted once.

## Step 2: the kind table and the problem builder
<!-- bite: d517f17b-3c65-4c9f-a6a1-74991446938c -->

Append the translation table and the body builder to `mama_put_api/errors.py`. Error 1 pinned the numbers; the handler implements them in exactly one dict:

```python
STATUS_FOR_KIND = {
    "invalid": 400,
    "unauthenticated": 401,
    "forbidden": 403,
    "not_found": 404,
    "conflict": 409,
    "rule_broken": 422,
    "method_not_allowed": 405,
}

TITLES_FOR_KIND = {
    "invalid": "Request is not valid",
    "unauthenticated": "Not signed in",
    "forbidden": "Not allowed",
    "not_found": "Not found",
    "conflict": "Conflict",
    "rule_broken": "Rule broken",
    "method_not_allowed": "Method not allowed",
}


def problem_body(request_id, err: AppError):
    body = {
        "type": f"https://mamaput.example/problems/{err.code}",
        "title": TITLES_FOR_KIND[err.kind],
        "status": STATUS_FOR_KIND[err.kind],
        "detail": err.message,
        "code": err.code,
        "requestId": request_id,
    }
    if err.details is not None:
        body["errors"] = err.details
    return body
```

One consequence deserves naming: a validation problem's `title` is the kind's title, "Request is not valid" — the same sentence the interim body used, now in its standard place. And both of the API's 404s share the kind `not_found` and this title, differing only in `code`: `dish-not-found` from the service, `route-not-found` from the resolver.

## Step 3: one handler middleware, three doors
<!-- bite: 4d502d35-84cc-4b02-9595-62c7e1001a0b -->

Add `ErrorHandlerMiddleware` to `mama_put_api/middleware.py`:

```python
from django.http import JsonResponse

from mama_put_api.errors import STATUS_FOR_KIND, AppError, problem_body


class ErrorHandlerMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            return self.get_response(request)
        except AppError as err:
            response = JsonResponse(
                problem_body(getattr(request, "request_id", None), err),
                status=STATUS_FOR_KIND[err.kind],
            )
            response["Content-Type"] = "application/problem+json; charset=utf-8"
            return response
        except Exception:
            request_id = getattr(request, "request_id", None)
            print(f"unhandled error [{request_id}] on {request.method} {request.path}")
            body = {
                "type": "https://mamaput.example/problems/internal-error",
                "title": "Something went wrong",
                "status": 500,
                "detail": "Something went wrong on our side.",
                "code": "internal-error",
                "requestId": request_id,
            }
            response = JsonResponse(body, status=500)
            response["Content-Type"] = "application/problem+json; charset=utf-8"
            return response
```

Three decisions, stated aloud. First, a `try`/`except` around `get_response` in `__call__` rather than Django's `process_exception` middleware hook, which 004 deferred in the open. The hook fires only for exceptions raised by the view itself; the `__call__` wrap catches everything inside this layer, guard included, in the one middleware shape this subject already teaches. If a future lesson needs view-boundary precision, the hook is argued there — not smuggled here. Second, `JsonResponse` always sends `application/json`; problem details has its own content type, so the header is set on the response object after construction. Third, door three prints one line for the log — request id, method, path — and answers with a body that contains no exception text and no stack trace. In production the traceback goes to proper logging; the client gets a slip number to quote, which is `requestId`.

Register it in settings, with the request-id layer still outermost so refusals and handler answers alike are stamped and logged:

```python
MIDDLEWARE = [
    "mama_put_api.middleware.RequestIdMiddleware",
    "mama_put_api.middleware.ErrorHandlerMiddleware",
    "mama_put_api.middleware.KitchenOnlyMiddleware",
    # ...the generated entries follow, unchanged...
]
```

The kitchen guard's own refusal aligns next, returning the same problem shape instead of its 004-era body. Edit its refusal branch in the same module:

```python
# mama_put_api/middleware.py — KitchenOnlyMiddleware.__call__, refusal branch
        if is_write and is_menu and request.headers.get("X-Kitchen-Key") != KITCHEN_KEY:
            err = AppError("unauthenticated", "kitchen-only", "Kitchen staff only")
            response = JsonResponse(problem_body(getattr(request, "request_id", None), err), status=401)
            response["Content-Type"] = "application/problem+json; charset=utf-8"
            return response
        return self.get_response(request)
```

`401` with code `kitchen-only`: a placeholder guard wearing the real shape, so swapping in real authentication in Part 3 changes who is refused, not how refusal reads. (The guard still covers menu paths only; orders paths join it in Data with PostgreSQL 3, where the route arrives.)

**Done when** settings lists the three middlewares in that order and the server restarts cleanly — a changed `MIDDLEWARE` list is startup configuration, as in 004.

## Step 4: views stop catching, and start raising
<!-- bite: b777cfbd-62aa-46e7-a434-2a7982f13d31 -->

Replace `menu/views.py` with the final shape of the interim removals: no `_bad_request`, no `except` clauses at all, and 405s raised as kinds instead of hand-written bodies:

```python
from django.http import HttpResponse, JsonResponse

from mama_put_api.errors import AppError
from mama_put_api.validation import (
    decode_body,
    validate_dish_changes,
    validate_list_query,
    validate_new_dish,
)
from mama_put_api.wiring import build_menu_service

_service = build_menu_service()


def _method_not_allowed():
    return AppError(
        "method_not_allowed", "method-not-allowed", "That method is not offered here."
    )


def list_menu(request):
    if request.method == "GET":
        available = validate_list_query({"available": request.GET.get("available")})
        dishes = _service.list_menu(available)
        return JsonResponse({"data": dishes, "meta": {"count": len(dishes)}})
    if request.method == "POST":
        dish = _service.add_dish(validate_new_dish(decode_body(request.body)))
        response = JsonResponse({"data": dish}, status=201)
        response["Location"] = f"/menu/{dish['id']}"
        return response
    raise _method_not_allowed()


def specials(request):
    if request.method != "GET":
        raise _method_not_allowed()
    dishes = _service.specials()
    return JsonResponse({"data": dishes, "meta": {"count": len(dishes)}})


def dish_detail(request, dish_id):
    if request.method == "GET":
        return JsonResponse({"data": _service.get_dish(dish_id)})
    if request.method == "PATCH":
        changes = validate_dish_changes(decode_body(request.body))
        return JsonResponse({"data": _service.change_dish(dish_id, changes)})
    if request.method == "DELETE":
        _service.remove_dish(dish_id)
        return HttpResponse(status=204)
    raise _method_not_allowed()
```

The 405 deserves its sentence: Django's resolver matches paths, not methods (Routing's hole, kept), so a view must still refuse wrong methods itself. Raising kind `method_not_allowed` keeps the refusal without keeping a fourth answer shape — the handler stamps it like every other problem.

The root URLconf joins up. `open_shop` takes the envelope, and `handler404` answers the routing door in the problem shape:

```python
# mama_put_api/urls.py — the two changed functions; patterns unchanged
from django.http import JsonResponse
from django.urls import include, path

from mama_put_api.errors import AppError, problem_body


def open_shop(request):
    return JsonResponse({"data": {"message": "Mama Put is open!"}})


def not_found(request, exception=None):
    err = AppError("not_found", "route-not-found", "Not found.")
    response = JsonResponse(
        problem_body(getattr(request, "request_id", None), err), status=404
    )
    response["Content-Type"] = "application/problem+json; charset=utf-8"
    return response


handler404 = not_found
```

`getattr(request, "request_id", None)` appears in both new places for one reason: `handler404` is called by Django's resolver machinery, and a request that somehow arrives without passing the request-id layer (a direct call in a test, a future middleware reorder) must still answer a well-formed problem with a `null` id rather than crash inside the error path. Error paths must not have error paths.

**Done when** `grep -n "except" menu/views.py` finds nothing, and every menu answer's shape is accounted for by the envelope or the handler.

## Step 5: success in the envelope, everywhere
<!-- bite: 4531f3eb-72a8-4782-8c75-c254a0a41ba1 -->

Restart and walk the whole API once, success and failure doors together:

```bash
curl -s http://127.0.0.1:8000/
# {"data": {"message": "Mama Put is open!"}}

curl -s http://127.0.0.1:8000/menu/2
# {"data": {"id": 2, "name": "Beans and plantain", "price_naira": 1200, "available": true}}

curl -s http://127.0.0.1:8000/menu/99
# {"type": ".../dish-not-found", "title": "Not found", "status": 404,
#  "detail": "Dish 99 was not found.", "code": "dish-not-found", "requestId": "..."}

curl -s http://127.0.0.1:8000/suya
# {... "code": "route-not-found", "status": 404 ...}

curl -s -X POST http://127.0.0.1:8000/menu -H "X-Kitchen-Key: mama-kitchen" \
  -H "Content-Type: application/json" -d '{"price_naira": "free"}'
# {... "code": "invalid-request", "status": 400,
#  "errors": [{"in": "body", "path": "name", ...}, {"in": "body", "path": "price_naira", ...}]}
```

Every success wears `data` (with `meta` on lists, and the bodyless 204 still empty on purpose). Every failure wears the problem fields, with `errors` present exactly on the 400 door. The missing-dish 500 from Error 1 is gone: door one answers 404 `dish-not-found`, and the terminal log line for that request shows the same request id the body carries.

![One error handler with three doors: a service AppError is translated by kind into its problem status, an unmatched path is answered route-not-found by handler404, and any other exception becomes a plain 500 problem carrying the request id and no stack trace; the request id is minted on the way in so every door agrees on it](../../../images/django2-error-handler.svg)

**Done when** the five answers above match in shape (ids and timestamps aside), a keyless write answers the 401 problem with its header stamped, and `PUT /menu/2` answers the 405 problem — no `{"detail": ...}` body survives anywhere in the API.

## Counting again: handlers are not pairs
<!-- bite: 828f1f9c-0621-4a68-8c0d-e39bd88ce5a8 -->

$\text{new pairs} = 0$ (a middleware, a handler and raised 405s answer no new pair). $\text{public} = 7 + 0$ (put the values in). $\text{pin} = 7 + 0 + 0$ (put the values in). $\text{pin} = 7$ (add).

**Answer: 7, unchanged — 7 public + 0 login + 0 permission.** The API's answers all changed shape twice in two lessons; the count never blinked, which is the pin apparatus working as designed.

## Worked example 1: a missing dish, through the handler
<!-- bite: e014f478-54ea-459e-b0a7-55ae6723b57a -->

**What we know.** The three-middleware stack and `GET /menu/99`. **What we want.** Every step, and the exact reason the answer is 404 and not 500 any more.

1. `RequestIdMiddleware` mints (or adopts) the id and stores it as `request.request_id`, then calls inward.
2. `ErrorHandlerMiddleware` enters its `try` and calls inward; the kitchen guard passes the GET on untouched.
3. The resolver matches `menu/<int:dish_id>`; `dish_detail` calls `_service.get_dish(99)`.
4. The repository returns `None`; the service raises `not_found("Dish", 99)` — an `AppError`, kind `not_found`, code `dish-not-found`, no status anywhere.
5. The exception unwinds to the handler's `except AppError`: `STATUS_FOR_KIND["not_found"]` is 404, `problem_body` builds the six fields with the stored request id, the content type is set to problem+json.
6. The response travels outward through the request-id layer, which stamps the header and logs `GET /menu/99 -> 404 ...` with the same id.

**Answer: a 404 problem, code `dish-not-found`, header and log agreeing on the id.** In Error 1 the same raise reached Django's default 500 page. Nothing in the service changed; the handler is the whole difference.

## Worked example 2: telling the three doors apart
<!-- bite: 6558fcc8-593f-4c9c-91b1-c31a57f45951 -->

**What we know.** Four failures against the finished stack. **What we want.** Each door, status and code.

1. `GET /menu/99` — worked example 1: **door one**, 404, `dish-not-found`. The thing exists in no store; the road to it was fine.
2. `GET /suya` — no pattern matches, so no view ever runs. Django calls `handler404`: **door two**, 404, `route-not-found`. Same status, different code, different meaning: the *address* does not exist.
3. The keyed bad POST from Input Validation 2 — `ValidationFailed` is an `AppError` of kind `invalid`: **door one** again, 400, `invalid-request`, with the `errors` list attached. Door failures need no special case because Error 1 made them first-class kinds.
4. A bug — say a dish dict loses its `price_naira` key and the orders service raises `KeyError`: **door three**, 500, `internal-error`, one log line with the request id, and a body that says almost nothing.

**Answer: 404/404 distinguished by code, 400 with errors, 500 silent — four failures, three doors, one shape.** A client branches on `code` for the first three and shows the slip number for the fourth.

## The Python in this lesson
<!-- bite: 0c7efedf-a167-4725-a417-76c0f0c55bfa -->

1. **`request.request_id = request_id` on the way in**: Storing the id on the request object makes it available to every layer inside, error bodies included, before the response exists.
2. **`except AppError` before `except Exception`**: Narrow first, broad second. The broad door catches bugs; reversing them would swallow every business refusal into a 500.
3. **`response["Content-Type"] = "application/problem+json; charset=utf-8"`**: `JsonResponse` sets `application/json` at construction; the problem content type is an override applied to the same response object.
4. **`getattr(request, "request_id", None)`**: A safe read for code paths that may run without the minting middleware — above all inside an error path, which must never raise its own `AttributeError`.
5. **`raise _method_not_allowed()`**: Raising the constructed `AppError` object (built by a helper so all three views spell it identically) instead of returning a hand-written body. Django-hand-answered 405s now wear the common shape.

## Common pitfalls
<!-- bite: c169fc87-8ded-4c62-9e37-99ecfc257bc9 -->

1. **Minting the request id after the view runs.** Error bodies built inside the call then carry `null` or a second, disagreeing id. Mint on the way in, stamp on the way out.
2. **Registering the handler inside the request-id layer.** Refusals and handler answers would lose their stamps and log lines — 004's swapped-order lesson, now with error bodies at stake.
3. **Leaking the exception into door three's body.** `detail` from `str(exc)` shows the inside of the code to anyone who asks. The client gets a slip number; the log gets the truth.
4. **Keeping one interim per-view catch "just in case".** A surviving `except ValidationFailed` in a view answers the old shape and hides the handler's. The grep for `except` in views is this lesson's audit.
5. **Forgetting the content-type override.** A problem body served as plain `application/json` breaks clients and tools that dispatch on `application/problem+json`. Both handler doors set it.
6. **Returning 405 bodies by hand again.** The refusal is correct and the shape is wrong. Raise the kind; one handler stamps every refusal identically.

## Check your understanding
<!-- bite: dd2dc1a2-0687-4649-9f22-4664b663435c -->

Try each one before you open the answer.

1. <!-- q: mcq id="827e96c6" -->
   `GET /menu/99` and `GET /suya` both answer 404. What distinguishes them in the body?

   - [x] The `code`: `dish-not-found` for the missing dish, `route-not-found` for the unmatched path
   - [ ] The `title`: one says "Dish not found", the other "Route not found"
   - [ ] Nothing: identical bodies, because both are kind `not_found`
   - [ ] The status: one is 404 and the other is the handler's 500

   <details><summary>Answer</summary>

   Same kind, same title, same status — different codes. The kind says *not found*; the code says *what* was not found. Worked example 2 traces all four failures.

   </details>

2. <!-- q: mcq id="9fefe804" -->
   A service raises `KeyError` (a bug, not an `AppError`). What does the client get?

   - [x] A 500 problem, code `internal-error`, carrying the request id and no exception detail
   - [ ] Django's default debug page with the traceback
   - [ ] A 422 problem, because unhandled errors are unprocessable
   - [ ] Nothing: the exception propagates out of the middleware stack

   <details><summary>Answer</summary>

   Door three catches `Exception`, logs one line with the request id, and answers the plain 500 problem. The traceback belongs in server logs, never in a client body.

   </details>

3. <!-- q: exact id="0c3bd9b4" answer="7" -->
   A handler middleware was added, every view stopped catching, and 405s became raises. No pair was added, removed or re-gated. The pin was 7 public, 0 login, 0 permission. What is it now?

   <details><summary>Answer</summary>

   7. Middleware and handlers answer no pair of their own: 7 + 0 + 0 = 7.

   </details>

4. <!-- q: gap id="0de4b32e" answers="request_id" -->
   The id minted on the way in is stored on the request as `request.___`, which error bodies then read.

   <details><summary>Answer</summary>

   `request_id`. Minting before the view runs is what lets handler bodies, the response header and the log line all carry the same id.

   </details>

5. <!-- q: open id="fbde4acd" -->
   Why a `try`/`except` in `__call__` instead of Django's `process_exception` hook?

   <details><summary>Answer</summary>

   `process_exception` fires only for exceptions raised by the view itself. The `__call__` wrap catches everything inside the layer — views and inner middleware alike — in the one new-style middleware shape this subject teaches. The hook remains available and deferred in the open, to be argued if a job ever belongs at the view boundary specifically.

   </details>

6. <!-- q: open id="24fad2fe" -->
   Why does the handler read the request id with `getattr(request, "request_id", None)` instead of `request.request_id` directly?

   <details><summary>Answer</summary>

   Error paths must not raise their own errors. A request that somehow reaches `handler404` or the handler without the minting layer (a direct call, a future reorder) still deserves a well-formed problem with a null id — not an `AttributeError` answering a failure with a failure.

   </details>

## Check your understanding: worked problems
<!-- bite: 39b41a1e-f756-47e5-b244-2bedb2a331f2 -->

Work each one before you open the answer.

1. <!-- q: exact id="8e04b1c9" answer="404" -->
   `GET /menu/99` travels through the finished stack. What status answers it, and in how many layers' code does the number 404 appear for this answer — service, view or handler?

   <details><summary>Answer</summary>

   404, appearing in exactly 1 layer's code: the handler's `STATUS_FOR_KIND` table. The service raises kind `not_found`, the view raises nothing, and the number lives only in the translation — worked example 1.

   </details>

2. <!-- q: exact id="bc75099c" answer="2" -->
   Four failures are sent: missing dish, unknown path, bad body, and a `KeyError` bug. How many distinct `code` values answer them?

   <details><summary>Answer</summary>

   4 — `dish-not-found`, `route-not-found`, `invalid-request` and `internal-error`. The first two share a status and still differ by code.

   </details>

3. <!-- q: exact id="dd27aa78" answer="1" -->
   The problem body carries six fields. On a 400 validation problem, how many extra fields appear beyond those six?

   <details><summary>Answer</summary>

   1. The `errors` list is attached only when `err.details` is not `None` — validation problems carry it, other kinds do not.

   </details>

4. <!-- q: exact id="61c1d44a" answer="7" -->
   From the pin 7 = 7 public + 0 login + 0 permission, an error-handler middleware is registered and `handler404` changes shape, with no route added or removed. What is the pin?

   <details><summary>Answer</summary>

   7. Handlers and middleware answer no new pair: 7 + 0 + 0 = 7, as this lesson derives.

   </details>

## Practice — independent task
<!-- bite: 042c7771-2a05-4ded-934f-ec2f3ebf2721 -->

Attack the handler stack and confirm each door:

1. Send the five requests from Step 5 and record each `code` (and the 400's `errors` paths) in your notes before looking at the terminal.
2. Send a request with your own `X-Request-Id: probe-1` header to a missing dish and confirm the body, the response header and the log line all carry `probe-1`.
3. Swap the first two `MIDDLEWARE` lines in a scratch settings copy (handler outside request-id), restart, and send the missing-dish request again. Record what the body and log line lost, then restore the correct order.

**Done when** all five codes matched your predictions, the `probe-1` id agreed in all three places, and the swapped-order run showed exactly what the outer layer was protecting.

## Tradeoffs, limits and extensions
<!-- bite: d1469815-a3d5-45d4-ab59-6b8402590b3d -->

One handler buys a single audit point: grep the views for `except` and find nothing, grep the codebase for status codes and find one table. The cost is a middleware that must never fail — a bug inside the handler itself answers through Django's defaults, which is why the handler body is kept deliberately boring and the `getattr` reads are defensive.

Two limits. The handler catches what happens *inside* its layer: an exception in a middleware registered outside it (none today, by design) would sail past. And `handler404` covers only unmatched paths; a view-raised 404 in Django-shaped code elsewhere would need the same treatment or the same raise. Django also offers `handler500` at the URLconf level; this subject keeps the one middleware door instead, so 500s and business problems are logged and shaped by the same code.

## Your project so far
<!-- bite: 03d62a38-c3bf-4a88-9644-712c6389a34f -->

```text
mama-put-api/
├── .venv/                  ← the project's Python environment (never commit)
├── manage.py               ← python manage.py runserver / startapp
├── check_door.py           ← throwaway scratch proof (delete it)
├── tests/
│   ├── test_menu_service.py← 006's fake test, unchanged
│   └── test_orders_service.py← orders kinds over shared menu service (009 practice)
└── mama_put_api/           ← the project package
    ├── settings.py         ← MIDDLEWARE: RequestId, ErrorHandler, KitchenOnly, generated
    ├── middleware.py       ← RequestId (mint early) + ErrorHandler + KitchenOnly (problem 401)
    ├── validation.py       ← the door; ValidationFailed is AppError kind invalid
    ├── errors.py           ← kinds + STATUS_FOR_KIND + problem_body
    ├── wiring.py           ← build_menu_service + build_orders_service
    ├── urls.py             ← open_shop envelope + handler404 problem (route-not-found)
    └── wsgi.py             ← untouched
menu/                       ← the app, at the project root
    ├── urls.py             ← specials, item, collection patterns
    ├── views.py            ← raises only; envelope successes; no except anywhere
    ├── services.py         ← raises kinds, no Django imports
    └── repositories.py     ← InMemoryMenuRepository over SEED_DISHES
orders/                     ← app: service + in-memory repository, still no route
    ├── services.py         ← OrdersService raising kinds
    └── repositories.py     ← InMemoryOrdersRepository
```

Pin unchanged: 7 operations, 7 public + 0 login + 0 permission. One shape for every answer, one handler for every failure — and still nothing survives a restart. The database lessons give the tray a memory.

## Before moving on
<!-- bite: 22f617fb-8260-463d-988a-c96c5439ce3a -->

**Done when** the five Step 5 answers match in shape, `grep -n "except" menu/views.py` is empty, a missing dish and an unknown path both answer 404 problems distinguished only by `code`, and no `{"detail": ...}` body survives anywhere.

**Next:** [[backend/frameworks/django/02-the-core-backend/011-data-with-postgres-1|011 — Data with PostgreSQL 1: Tables and Migrations]]. Postgres in a container, credentials in `.env`, the Dish and Order models proper, and Django's own migration runner — read before anything runs.

## Related
<!-- bite: 06e04316-10ce-40ee-8d01-63244106ddc2 -->

- [[backend/frameworks/django/02-the-core-backend/009-errors-1|Previous: Errors and Structured Responses 1]]
- [[backend/frameworks/flask/02-the-core-backend/010-errors-2|Errors and Structured Responses 2 in Flask]] — one handler set over Flask's error machinery
- [[backend/frameworks/spring-boot/02-the-core-backend/011-errors-2|Errors and Structured Responses 2 in Spring Boot]] — the advice pattern Django's middleware replaces
- [[backend/01-foundations/03-the-request-lifecycle-1/index|The Request Lifecycle]] — where handlers sit in every framework's pipeline

## About this lesson
<!-- bite: ade7de78-940f-4b54-9956-a05571c519fe -->

- **Not run yet:** written from the stub on 2026-12-15, with Django absent on the authoring machine, so the middleware `__call__` wrap, `MIDDLEWARE` registration order, `handler404` calling convention, and the `application/problem+json` header override over HTTP are written-not-run and queued on LIVE 171. The handler, guard, views and problem builder printed here were compiled and exercised against hand-written fake `django.http` stubs in scratch while writing (all three doors, the minted-id agreement across body, header and log, the keyless 401 problem, the raised 405), and the door classifications are asserted by `scripts/diagrams/django_batch2.py`. The `process_exception` alternative is named and deferred in-lesson, per 004's honest deferral.
- **Level:** Beginner → Intermediate. Part of [[backend/frameworks/django/index|Django]], part 2 of 2 on errors and structured responses. Covers request ids minted on the way in, one error handler middleware with three doors, the guard and `handler404` aligned to the problem shape, raised 405s, and `{ data }` on every success including the root — with the pin re-derived unchanged at 7. Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order.
