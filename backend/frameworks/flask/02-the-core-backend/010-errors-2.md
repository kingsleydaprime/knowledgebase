---
id: 53ce5c7a-e5f0-4e87-951a-e8dcf7d5625c
---

# Errors and Structured Responses 2: One Error Handler

**An error handler in Flask is a function registered for an exception type or status code — `@app.errorhandler(AppError)`, `@app.errorhandler(404)`, `@app.errorhandler(Exception)` — that Flask calls whenever a matching exception escapes a view, a hook or routing itself.**

## Before you start
<!-- bite: 0fa7c36f-9f1c-40ec-8f79-77f718cc3d5d -->

You should have `app/shared/errors.py` from [[backend/frameworks/flask/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]: `AppError` with its kinds, services that raise it, and `ValidationFailed` as an `AppError`.

After this lesson you will be able to:

1. Give every request an ID that appears in its response and in your logs.
2. Write one set of error handlers — three doors — that turns every kind of failure into the right status and shape.
3. Make sure an unexpected crash never shows a stack trace to the client, while you can still find it in your logs.
4. Wrap every success in the `{ data }` envelope through one helper.

## What an error handler is
<!-- bite: ab18fb6e-e480-4a2b-a5c1-7a96bf452f1f -->

In part 1 the services learnt to raise errors in business words. So who turns a raised `dish-unavailable` into a 422 with the right shape, and what happens to the errors we never expected — including the ones Flask itself raises before your view runs? An error handler in Flask decides the status and shape of every failure, so no view has to.

This is part 2 of 2 on errors. We add a request ID, write the handlers as three doors, put every success in its envelope, and then try every door with `curl`.

## Where we stopped
<!-- bite: 861d3ed8-c13c-406b-a71b-e56c2a5a64da -->

The services raise `AppError`s, but the handlers are still the old set. Right now:

1. A finished dish (`rule_broken`) comes out as a 500, as if it were our bug.
2. Broken JSON gets Flask's own HTML error page; an unknown route leaks Werkzeug's long sentence as the `error` value.
3. No answer carries a request ID, so a customer's "it failed" can't be matched to a log line.

## Step 1: a request ID for every request
<!-- bite: df711a07-c627-458f-9329-e32e22927428 -->

One small before hook, in `app/shared/hooks.py`, registered first in `create_app()`:

```python
import uuid


def request_id_start():
    g.request_id = str(uuid.uuid4())
```

And the stamper — the after hook that already touches every response — adds it as a header beside `X-Mama-Put`:

```python
def stamp_response(response):
    response.headers["X-Mama-Put"] = "open"
    response.headers["X-Request-Id"] = g.request_id
    return response
```

Every response now carries `X-Request-Id`. The logger prints it too: change `log_finish`'s line to include `g.request_id` in brackets, so a log line and a customer's report share the same label. [[backend/frameworks/flask/08-production/075-observability-1|Observability 1]] takes this further, passing the same ID from service to service.

(Why `g` is right *here*, after Wiring Dependencies warned you off anchoring services on it: a request ID is a per-request value by definition — born with the request, read by hooks and the handler during that same request, gone after. That is exactly `g`'s job. Services live on the app; per-request labels live on `g`.)

## Step 2: the response builders
<!-- bite: eef42131-901d-4ba7-999a-8733a53d2186 -->

New file `app/shared/responses.py`. Two functions own the two shapes, so no view hand-builds either one:

```python
import uuid

from flask import g, jsonify


def ok(data, status=200, meta=None, headers=None):
    body = {"data": data}
    if meta is not None:
        body["meta"] = meta
    response = jsonify(body)
    response.status_code = status
    if headers:
        response.headers.update(headers)
    return response


def problem(status, code, title, detail, errors=None):
    body = {
        "type": f"https://mamaput.example/problems/{code}",
        "title": title,
        "status": status,
        "detail": detail,
        "code": code,
        "requestId": getattr(g, "request_id", None),
    }
    if errors is not None:
        body["errors"] = errors
    response = jsonify(body)
    response.status_code = status
    response.content_type = "application/problem+json"
    return response
```

Note `content_type`: `jsonify` sets `application/json`, and problem details has its own content type by the standard. Setting it is one line and it's the difference between "a JSON body that looks like problem details" and actual problem details, which tooling can recognise.

## Step 3: one handler set for everything
<!-- bite: 0cfd3094-15c6-4f7e-95f0-9765433ec2c9 -->

`app/shared/errors.py` now holds the class from part 1 **and** the registrations. The old `not_found`/`server_error` handler functions from Middleware are deleted — this replaces them.

```python
from flask import g, request
from werkzeug.exceptions import HTTPException

from app.shared.responses import problem

STATUS = {
    "invalid": 400,
    "unauthenticated": 401,
    "forbidden": 403,
    "not_found": 404,
    "conflict": 409,
    "rule_broken": 422,
}


def _title_for(code: str) -> str:
    words = code.replace("-", " ")
    return words[0].upper() + words[1:]


def register_error_handlers(app):
    # Door 1: our own errors. We know exactly what they mean.
    @app.errorhandler(AppError)
    def handle_app_error(err):
        return problem(
            STATUS[err.kind],
            err.code,
            _title_for(err.code),
            err.message,
            errors=err.details,
        )

    # Door 2: errors Flask/Werkzeug raise before or around your views.
    @app.errorhandler(HTTPException)
    def handle_http_error(err):
        if err.code == 404:
            code = "route-not-found"
            detail = f"There is no {request.method} {request.path} here."
            return problem(404, code, _title_for(code), detail)
        if err.code == 400:
            code = "malformed-json"
            return problem(400, code, _title_for(code), "The request body is not valid JSON.")
        if err.code == 413:
            code = "body-too-large"
            return problem(413, code, _title_for(code), "The request body is larger than this API accepts.")
        if err.code == 415:
            code = "unsupported-media-type"
            return problem(415, code, _title_for(code), "Send the request body as application/json.")
        if err.code == 405:
            code = "method-not-allowed"
            response = problem(405, code, _title_for(code), "That method is not allowed here.")
            if err.valid_methods:
                response.headers["Allow"] = ", ".join(err.valid_methods)
            return response
        code = err.name.lower().replace(" ", "-")
        return problem(err.code, code, _title_for(code), err.description)

    # Door 3: anything else is a bug. Log everything; tell the client nothing.
    @app.errorhandler(Exception)
    def handle_bug(err):
        app.logger.exception("unhandled error (request_id=%s)", getattr(g, "request_id", None))
        return problem(
            500,
            "internal-error",
            "Internal error",
            "Something went wrong on our side. Quote the request ID if you contact us.",
        )
```

`create_app()` in `app/main.py` calls `register_error_handlers(app)`, drops Input Validation 2's separate `ValidationFailed` handler (door 1 catches it, as a subclass), and sets one body-size limit so door 2's 413 is real:

```python
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 1_000_000  # 1 MB; door 2 answers 413 beyond it
```

Flask chooses handlers by the exception's class, most specific first: an `AppError` matches door 1 even though it is also an `Exception`; an `HTTPException` (404, 405, the `abort`s and `get_json` failures) matches door 2; only an unrecognised exception falls through to door 3. There is no Express-style "headers already sent" check to copy: Flask views here return complete responses (WSGI computes headers when the view returns), so by the time a handler runs, nothing has been sent yet. When streaming responses arrive in Real-time Updates 1, that stops being true — and that lesson will say so.

## Step 4: reading the three doors
<!-- bite: ebd575ef-b766-4267-b7c9-d3f7fcc1ee11 -->

The handlers are long, so here they are as a picture first. Every failure enters at the top and leaves through exactly one door.

![The error handlers' three doors: an AppError becomes a problem with STATUS for its kind; an HTTPException from Flask or Werkzeug becomes a problem with a code by status (route-not-found 404, malformed-json 400, body-too-large 413, unsupported-media-type 415, method-not-allowed 405 with Allow); anything else is logged in full with the request ID and answered 500 internal-error](../../../images/fl-error-doors.svg)

Read it as three doors, in order:

1. **Our own `AppError`s.** We look up the status from the kind, and send the code, message and any details (like validation issues) in the problem shape. `ValidationFailed` arrives here too and becomes the 400 with `errors`.
2. **Flask's own `HTTPException`s.** If a client sends `{"name": "Jollof"` (missing `}`), `get_json()` fails before the view runs. Until now Flask answered that with an HTML page. Now it's a proper 400 problem. A wrong content type is 415, a body over `MAX_CONTENT_LENGTH` is 413, an unknown route is 404 `route-not-found` — both 404 kinds now speak problem details, with different codes a client can tell apart — and a wrong method is 405 with the `Allow` header preserved.
3. **Everything else is a bug.** We log the whole thing (`app.logger.exception` prints the traceback server-side, with the request ID) and the client gets a polite 500 with only the request ID. They can't see your code; you can find the exact log line.

## Step 5: success in the envelope
<!-- bite: c4691075-5952-4a11-a6a2-da0e0dac124e -->

Go through the routes and return every success through `ok()`:

```python
    @menu_bp.get("")
    def list_menu():
        query = parse_query(ListMenuQuery)
        dishes = menu_service.list(query.available, query.max_price)
        return ok(dishes, meta={"count": len(dishes)})


    @orders_bp.post("")
    def place_order():
        order_in = parse_body(PlaceOrder)
        order = orders_service.place(order_in.dish_id, order_in.quantity)
        return ok(order, status=201, headers={"Location": f"/orders/{order['id']}"})
```

Note `list_menu` now passes `max_price` into the service (Input Validation 2's practice made it yours to wire properly, in the service where filters belong, not in the view). `204 No Content` answers stay `return "", 204`, because "no content" means exactly that — no envelope, no body.

## Trying every door
<!-- bite: 2bc301da-1bb9-4552-ae46-a325be7a328a -->

```bash
curl -s http://127.0.0.1:5000/menu/2
# {"data":{"id":2,"name":"Beans and plantain","price_naira":1200,"available":true}}

curl -s http://127.0.0.1:5000/menu/999
# {"type":".../problems/dish-not-found","title":"Dish not found","status":404,
#  "detail":"Dish 999 was not found.","code":"dish-not-found","requestId":"..."}

curl -s -X POST http://127.0.0.1:5000/orders -H "Content-Type: application/json" \
  -d '{"dish_id":3,"quantity":1}'
# 422 dish-unavailable: "Pounded yam and egusi is finished for today."

curl -s -X POST http://127.0.0.1:5000/orders -H "Content-Type: application/json" \
  -d '{"dish_id":1,"quantity":1'
# 400 malformed-json, as application/problem+json

curl -s http://127.0.0.1:5000/suya
# 404 route-not-found: "There is no GET /suya here."
```

Now break something on purpose: in `menu_service.list`, make it `raise RuntimeError("oops")`. Predict what the client sees and what your terminal shows. Then check: the client gets a 500 problem with a request ID (and the same ID in the `X-Request-Id` header), and your terminal shows the full traceback under that same request ID. Put the code back afterwards.

## The Python in this lesson
<!-- bite: 887b8665-bf24-489a-be89-d288911d584a -->

1. **`@app.errorhandler(AppError)` / `@app.errorhandler(HTTPException)` / `@app.errorhandler(Exception)`**: Flask picks the handler whose registered class matches the raised exception most specifically. Registering `Exception` last is the catch-all: it only ever sees what neither narrower door claimed.
2. **`err.valid_methods`**: Werkzeug's `MethodNotAllowed` exception carries the allowed methods it put in the `Allow` header. The handler copies them onto the problem response, so shaping the body doesn't lose the header.
3. **`app.logger.exception(...)`**: Logs at ERROR level *with* the current traceback. This must run inside the handler while the exception is being handled — that's the only moment the traceback exists to print.
4. **`getattr(g, "request_id", None)`**: `g` is a namespace; reading a missing attribute raises `AttributeError`. `getattr` with a default keeps the handler itself from crashing when an error happens before the request-id hook ran (routing failures included).
5. **`response.content_type = "application/problem+json"`**: `jsonify` returns a full response object, so its content type can be corrected after creation. Clients and tools identify problem details by exactly this header.
6. **`app.config["MAX_CONTENT_LENGTH"] = 1_000_000`**: Flask compares the incoming body against this many bytes while reading it; beyond it, request parsing raises the 413 that door 2 shapes. Without the setting there is no limit and no 413.

## Your project so far
<!-- bite: 02fe2e21-b41a-42d3-a6b3-2a09509d9090 -->

```text
mama-put/
└── app/
    ├── main.py                 ← request-id hook first; register_error_handlers(app); body limit
    ├── menu/
    │   ├── schemas.py
    │   ├── repository.py
    │   ├── service.py          ← get() throws not_found instead of returning None
    │   └── routes.py           ← every success is ok(...); no load_dish
    ├── orders/
    │   ├── schemas.py
    │   ├── repository.py
    │   ├── service.py          ← place() returns an order or raises; no reason tuples
    │   └── routes.py           ← no status picking; every success is ok(...)
    ├── tests/test_orders_service.py ← expects a raised AppError (part 1)
    └── shared/
        ├── errors.py           ← AppError, STATUS, register_error_handlers (three doors)
        ├── responses.py        ← NEW: ok() and problem() own the two shapes
        ├── validate.py         ← ValidationFailed is an AppError (caught by door 1)
        ├── hooks.py            ← request_id_start; stamp also sends X-Request-Id
        └── kitchen_only.py     ← should raise AppError("unauthenticated", ...) (see practice)
```

## Common mistakes
<!-- bite: 88fd7048-c60e-4e8d-beee-3a97d725636f -->

1. **Sending `err.message` for unknown errors.** An exception message can contain table names, file paths or even data. Unknown errors get a generic message; the real one goes to the log. (Door 1 is the exception: those messages are *ours*, written for clients.)
2. **Answering errors with `jsonify` but forgetting the content type.** Without `application/problem+json`, problem-details tooling can't recognise the body. `problem()` sets it; keep using `problem()`.
3. **Using 500 for the client's mistakes.** 500 means "our fault". Bad input is 400, a missing thing is 404.
4. **Returning 200 with an error in the body.** Clients, proxies and monitoring all read the status. An error must have an error status.
5. **Registering handlers but never testing door 3.** Break something on purpose once, watch the log line and the client answer, then put it back. An untested catch-all is a hope, not a handler.

## Check your understanding
<!-- bite: 8905ebb3-0397-4c57-9e19-352a51e88181 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0f0d4834" -->
   A service raises `rule_broken("shop-closed", "Mama Put is closed. We open at 7am.")`. What does the client get?

   - [x] 422, `application/problem+json`, with `code: "shop-closed"` and that sentence as `detail`
   - [ ] 500 with "Something went wrong on our side"
   - [ ] 400 with the issues list
   - [ ] 200 with `{ "error": "shop-closed" }`

   <details><summary>Answer</summary>

   Door 1: it's an `AppError`, so the status comes from its kind (`rule_broken` → 422) and the body carries its code and message.

   </details>

2. <!-- q: open id="8c616908" -->
   The database is down, and `menu_repository.list()` raises a connection error. What does the client see, and what do you see?

   <details><summary>Answer</summary>

   It isn't an `AppError` or an `HTTPException`, so it goes through door 3. The client sees a 500 problem, "Something went wrong on our side", and a request ID. You see the full connection error and traceback in your log, under that same ID (printed by `app.logger.exception`).

   </details>

3. <!-- q: exact id="b1dbd8ff" answer="413" -->
   A client sends a JSON body bigger than `MAX_CONTENT_LENGTH` allows. What status does Mama Put's handler answer with?

   <details><summary>Answer</summary>

   413, with code `body-too-large`: door 2 handles Flask's `HTTPException`s, and Werkzeug raises `RequestEntityTooLarge` (413) while reading an oversized body.

   </details>

4. <!-- q: mcq id="cc5bf6d4" -->
   Why does an unknown route (`/suya`) go through door 2 instead of the old 404 handler answering by itself?

   - [x] So "no such route" gets the same problem shape as every other error, with its own code (`route-not-found`) distinct from a missing dish
   - [ ] Because Flask can't answer 404 without a view
   - [ ] So Flask can try the routes again
   - [ ] Because error handlers only run for exceptions now

   <details><summary>Answer</summary>

   Routing raises `NotFound`, an `HTTPException`. Door 2 turns it into the same problem shape as door 1's errors, and the code tells the client *which* 404 it was: wrong URL, not wrong id.

   </details>

5. <!-- q: open id="c1c5ca75" -->
   Why must the handler never send `err.message` to the client for an error it doesn't recognise?

   <details><summary>Answer</summary>

   An unknown exception's message can hold table names, file paths, connection strings or even data, which shows the inside of your system to anyone who asks. Unknown errors get a generic message; the real one goes to the log under the request ID.

   </details>

6. <!-- q: gap id="8452049f" answers="code" -->
   In a problem body, the field a *program* should branch on — the short fixed word like `"dish-unavailable"` — is called ___.

   <details><summary>Answer</summary>

   `code`. It sits beside the human-readable `detail`, and unlike `detail` it never changes wording.

   </details>

## Practice
<!-- bite: fdbcf629-21d3-4e95-9f41-ec09e6bfeb20 -->

1. Make `kitchen_only` raise `unauthenticated("staff-key-required", "Kitchen staff only.")` instead of returning a 401 tuple itself.
2. Make `PATCH /orders/<int:order_id>/status` raise `conflict("bad-status-change", ...)` when the order would go backwards (collected → pending).

**Done when** every error you can trigger with `curl` (bad input, missing dish, missing order, finished dish, too many plates, bad status change, no staff key, broken JSON, wrong content type, unknown route, wrong method) answers with the problem shape and the right status, every success has `data`, a deliberately broken `list` shows a logged traceback with the same ID the client got, and `uv run python -m tests.test_orders_service` passes.

## Before moving on
<!-- bite: faf1c59a-cb9c-44d8-98aa-7a295a77907d -->

Mama Put API now speaks one language. Every success is `{ data }`, every failure is a problem with a status, a code and a request ID, and bugs stay in your logs.

But all our data still lives in lists that vanish on every restart. Mama added ofada rice yesterday, the app restarted, and it's gone. Customers' orders, gone. And two customers can both "buy" the last plate of jollof at the same time, because nothing stops them. A real backend needs a real database.

**Next:** [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]]: Tables and Migrations. The menu and orders move into Postgres, and a transaction makes sure the last plate goes to one customer.

## Related
<!-- bite: ccfb8ede-53ca-4440-9843-aaa5f9f13a23 -->

- [[backend/frameworks/flask/02-the-core-backend/009-errors-1|Previous: Errors and Structured Responses 1]]
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] — the idea in any framework

## About this lesson
<!-- bite: c0e2ad17-3236-49f6-abda-292a70ccf57f -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]] in Flask idiom (three registered handlers by exception class, where Express has one four-argument middleware), and not run as a whole. Claims to verify on the live run, on this batch's live-check list: door selection by exception class (a `ValidationFailed` reaching door 1, an `HTTPException` reaching door 2, a plain `RuntimeError` reaching door 3 and being logged by `app.logger.exception`), the `Allow` header surviving door 2's 405, and `X-Request-Id` present on error responses thrown before routing.
- **Level:** Intermediate. Lesson 10, part 2 of 2 on errors, in [[backend/frameworks/flask/index|Flask]]. Covers request IDs on `g`, the `ok()`/`problem()` builders, one handler set with three doors (our errors, Flask's HTTPExceptions, bugs), route-not-found versus dish-not-found, and the `{ data }` envelope on every success.
