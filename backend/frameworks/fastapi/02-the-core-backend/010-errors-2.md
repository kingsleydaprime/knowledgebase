---
id: 1bba64a8-bd3d-4335-be5e-0979126ec0ba
---

# Errors and Structured Responses 2: One Error Handler

**An error handler in FastAPI is a function registered for an exception type — `@app.exception_handler(AppError)` and its kin — that the framework calls whenever that exception escapes a handler or dependency.**

## Before you start
<!-- bite: 998eb6a5-6603-4cc0-9976-3c36bd44fdf1 -->

You should have `app/shared/errors.py` from [[backend/frameworks/fastapi/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]: `AppError` with its kinds, the helpers, and services that raise it.

After this lesson you will be able to:

1. Give every request an ID that appears in its problem bodies and in your logs.
2. Register handlers that turn every kind of failure — ours, FastAPI's, and bugs — into the right status and shape.
3. Make sure an unexpected crash never shows a stack trace to the client, while you can still find it in your logs.
4. Wrap every success in the `{ data }` envelope.

## What an error handler is
<!-- bite: 25557c75-d9e2-4b89-9f48-b1e5832df67a -->

In part 1 the services learnt to raise errors in business words. So who turns a raised `dish-unavailable` into a 422 with the right shape, and what happens to the errors we never expected? An error handler in FastAPI decides the status and shape of every failure of its kind, so no route has to.

This is part 2 of 2 on errors. We add a request ID, write the handlers as three doors, put every success in its envelope, and then try every door with `curl`.

## Where we stopped
<!-- bite: 77ef545e-2a9e-4196-a412-844bc484f04b -->

The services raise `AppError`s, but the registrations are still the old ones from Middleware and Input Validation 2. Right now:

1. A finished dish (`rule_broken`) comes out as a 500, as if it were our bug — the generic `Exception` handler catches it first because nothing more specific is registered for `AppError`.
2. An unknown route answers in the old handler's `{"error": "Not found"}` shape, not problem details.
3. No answer carries a request ID, so a customer's "it failed" can't be matched to a log line.

## Step 1: a request ID for every request
<!-- bite: 7a4bf6d1-25b5-41ee-8266-f5c4b77d8117 -->

Before the handlers, one small middleware. `app/shared/request_id.py`:

```python
import uuid

from fastapi import Request

async def request_id(request: Request, call_next):
    rid = str(uuid.uuid4())
    request.state.request_id = rid
    response = await call_next(request)
    response.headers["X-Request-Id"] = rid
    return response
```

`request.state` is a scratchpad FastAPI attaches to each request object: anything stored there is readable by every later step of *this* request — the logger, the handlers — and nowhere else. Register it in `create_app` **after** the logger and stamper from Middleware, so as the last middleware added it is the outermost: it sees the request first, stamps the ID before the logger prints anything, and the logger can include it:

```python
# app/shared/log_requests.py (the print line)
print(f"{request.method} {request.url.path} -> {response.status_code} ({elapsed_ms:.0f} ms) [{getattr(request.state, 'request_id', '-')}]")
```

Every response that flows back out through middleware carries an `X-Request-Id` header, and — more importantly — every problem body from Step 2 carries the same ID in its `requestId` field, read from `request.state`. That body field is the reliable carrier: even a bug-door 500, answered by the outermost Starlette layer, includes it. [[backend/frameworks/fastapi/08-production/075-observability-1|Observability 1]] takes this further, passing the same ID from service to service.

## Step 2: the handlers, as three doors
<!-- bite: 0a2d76c6-7cc8-420d-baeb-33b54acc6063 -->

`app/shared/errors.py` is rewritten around one builder. New content (the `AppError` kinds and helpers from Errors 1 stay, unchanged):

```python
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

STATUS: dict[ErrorKind, int] = {
    "unauthenticated": 401,
    "forbidden": 403,
    "not_found": 404,
    "conflict": 409,
    "rule_broken": 422,
}

PROBLEMS = "https://mamaput.example/problems/"

def send_problem(request: Request, status: int, code: str, title: str, detail: str, extra: dict | None = None):
    body = {
        "type": PROBLEMS + code,
        "title": title,
        "status": status,
        "detail": detail,
        "code": code,
        "requestId": getattr(request.state, "request_id", None),
    }
    if extra:
        body.update(extra)
    return JSONResponse(status_code=status, media_type="application/problem+json", content=body)

def title_for(code: str) -> str:
    words = code.replace("-", " ")
    return words[0].upper() + words[1:]

async def app_error_handler(request: Request, exc: AppError):
    extra = {"errors": exc.details} if exc.details is not None else None
    return send_problem(request, STATUS[exc.kind], exc.code, title_for(exc.code), str(exc), extra)

async def validation_handler(request: Request, exc: RequestValidationError):
    errors = []
    for err in exc.errors():
        loc = err["loc"]
        errors.append({
            "in": loc[0] if loc else "body",
            "path": ".".join(str(part) for part in loc[1:]),
            "message": err["msg"],
        })
    return send_problem(request, 422, "validation_failed", "Validation failed",
                        "The request is not valid.", {"errors": errors})

async def http_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return send_problem(request, 404, "route-not-found", "Route not found",
                            f"There is no {request.method} {request.url.path} here.")
    if exc.status_code == 405:
        return send_problem(request, 405, "method-not-allowed", "Method not allowed",
                            f"{request.method} is not allowed on {request.url.path}.")
    detail = str(exc.detail) if exc.detail else "Request failed."
    return send_problem(request, exc.status_code, "http-error", title_for("http-error"), detail)

async def server_error_handler(request: Request, exc: Exception):
    print({
        "requestId": getattr(request.state, "request_id", None),
        "method": request.method,
        "path": request.url.path,
        "error": repr(exc),
    })
    return send_problem(request, 500, "internal-error", "Internal error",
                        "Something went wrong on our side. Quote the request ID if you contact us.")
```

Register all four in `create_app`, replacing the old 404/`Exception` registrations:

```python
app.exception_handler(AppError)(app_error_handler)
app.exception_handler(RequestValidationError)(validation_handler)
app.exception_handler(StarletteHTTPException)(http_handler)
app.exception_handler(Exception)(server_error_handler)
```

Registration is by type, and the most specific registered type wins — there is no order to get wrong between these four. FastAPI's own `HTTPException` is a subclass of Starlette's, so the third handler also dresses anything still raising `HTTPException` (today: `kitchen_only`'s 401) in the problem shape, until the practice below gives it its proper kind.

## Step 2 (continued): reading the three doors
<!-- bite: c8f60f36-d2fa-4325-81e3-c16d8f5d7d78 -->

The handlers are long, so here they are as a picture first. Every failure leaves through exactly one door.

![The error handlers as three doors: our AppErrors become problems by kind, FastAPI and Starlette errors (validation, 404, 405) become the same problem shape, and anything else is logged in full and answered 500 with only the request ID](../../../images/fa-error-doors.svg)

Read it as three doors, in order:

1. **Our own `AppError`s.** We look up the status from the kind (`STATUS`), and send the code, message and any details in the problem shape.
2. **FastAPI's and Starlette's own errors.** Validation failures (422 `validation_failed`, with the `errors` list — the handler from Input Validation 2, now sharing `send_problem`), unknown routes (404 `route-not-found`) and wrong methods (405 `method-not-allowed`). Broken JSON lands in the validation door too: FastAPI reports it as one validation issue, so there is no separate malformed-JSON case to build — a small, deliberate difference from Express's body-parser door.
3. **Everything else is a bug.** We log the whole thing (the error, the request ID, method and path) and the client gets a polite 500 with only the request ID. They can't see your code; you can find the exact log line.

## Step 3: success in the envelope
<!-- bite: 01416626-dbd2-47e3-a784-5cee60b8e170 -->

Go through the routes and wrap every success in `{ data }`:

```python
@menu_router.get("")
async def list_menu(available: bool | None = None, max_price: int | None = Query(default=None, gt=0)):
    dishes = await menu_service.list(available, max_price)
    return {"data": dishes, "meta": {"count": len(dishes)}}

@orders_router.post("", status_code=201)
async def place_order(new_order: NewOrder, response: Response):
    order = await orders_service.place(new_order)
    response.headers["Location"] = f"/orders/{order.id}"
    return {"data": order}
```

`204 No Content` answers stay empty, because "no content" means exactly that.

## Trying every door
<!-- bite: f0aa2813-3f59-42b5-b66e-ef7bedbf2c92 -->

```bash
curl -s http://127.0.0.1:8000/menu/2
# {"data":{"id":2,"name":"Beans and plantain","price_naira":1200,"available":true}}

curl -s http://127.0.0.1:8000/menu/999
# {"type":".../problems/dish-not-found","title":"Dish not found","status":404,
#  "detail":"Dish 999 was not found.","code":"dish-not-found","requestId":"..."}

curl -s -X POST http://127.0.0.1:8000/orders -H "Content-Type: application/json" \
  -d '{"dish_id":3,"quantity":1}'
# 422 dish-unavailable: "Pounded yam and egusi is finished for today."

curl -s -X POST http://127.0.0.1:8000/orders -H "Content-Type: application/json" \
  -d '{"dish_id":1,"quantity":1'
# 422 validation_failed (broken JSON is a door refusal here, in: body)

curl -s http://127.0.0.1:8000/suya
# 404 route-not-found: "There is no GET /suya here."
```

Now break something on purpose: in `menu/service.py`, make `list` do `raise RuntimeError("oops")`. Predict what the client sees and what your terminal shows. Then check: the client gets a 500 problem with a request ID, and your terminal shows the full error under the same ID. Put the code back afterwards.

## The Python in this lesson
<!-- bite: 2bbfa1c1-0c19-412f-85b6-43658cc5b51d -->

1. **`uuid.uuid4()`**: The standard library's random universally-unique ID generator. `str(...)` turns it into the text form everyone recognises. No secrets involved; unpredictability is not the point, uniqueness per request is.
2. **`request.state.request_id`**: `state` is an object FastAPI creates per request for exactly this: values later steps can read. Handlers read it with `getattr(request.state, "request_id", None)` so a handler answering an error from *before* middleware ran still works.
3. **`STATUS: dict[ErrorKind, int]`**: The annotation says every kind must have a status. Because `ErrorKind` is a `Literal` of five words, a missing entry is visible to readers (and type checkers) immediately — add a kind later and forget its status, and this table is where the silence would be.
4. **`words[0].upper() + words[1:]`**: Text slicing: first character uppercased, the rest unchanged. `"dish-unavailable"` → `"Dish unavailable"` for the problem `title`.
5. **`from starlette.exceptions import HTTPException as StarletteHTTPException`**: FastAPI's `HTTPException` subclasses Starlette's, so one handler registered for the Starlette type catches both. The `as` rename keeps the lesson's code unambiguous about whose class is meant.

## The Python in this lesson, continued
<!-- bite: 41e3589c-2601-4235-8e54-8d6df9f8f00b -->

The rest of the Python this lesson used.

6. **`body.update(extra)`**: Copies the extra fields (`errors`) into the problem document being built. `send_problem` stays one function; doors pass different extras.
7. **`str(exc)` for an `AppError`**: Because `AppError.__init__` called `Exception`'s constructor with the message, converting the exception gives the message back. The handler sends *our* message for *our* errors — door 1 is safe to be specific in a way door 3 never is.
8. **`repr(exc)` in the server log**: The developer spelling of the error, type included. Logged, never sent.

## Your project so far
<!-- bite: cf629c95-4acc-4e18-92b0-e5e9e7fab5bf -->

```text
mama-put/
└── app/
    ├── factory.py        ← registers the four handlers; request_id middleware last (outermost)
    ├── menu/ · orders/   ← every success is { data } (lists add meta.count)
    └── shared/
        ├── errors.py     ← STATUS + send_problem + the three doors' handlers
        ├── request_id.py ← NEW: an ID on every request, in state and header
        ├── log_requests.py  ← now prints the request ID
        ├── kitchen_only.py  ← should raise AppError("unauthenticated", ...) (see practice)
        └── ...
```

## Common mistakes
<!-- bite: a30c08b3-833c-4690-8006-e68c1cd2d7f5 -->

1. **Sending `str(exc)` for unknown errors.** An unknown error's message can contain table names or even data. Unknown errors get a generic message; the real one goes to the log.
2. **Sending the stack trace "just in development".** It always leaks to production one day. Keep it in the log.
3. **Using 500 for the client's mistakes.** 500 means "our fault". Bad input is a 422 the client can read, a missing thing is 404.
4. **Returning 200 with `{ "error": ... }` in the body.** Clients, proxies and monitoring all read the status. An error must have an error status.

## Check your understanding
<!-- bite: c2468653-0a6c-47f1-b2fe-b33c18644eab -->

Try each one before you open the answer.

1. <!-- q: mcq id="707cb8d0" -->
   A service raises `rule_broken("shop-closed", "Mama Put is closed. We open at 7am.")`. The handler maps `rule_broken` to 422 and sends problem details. What does the client get?

   - [x] 422, `application/problem+json`, with `code: "shop-closed"` and that sentence as `detail`
   - [ ] 500 with "Something went wrong on our side"
   - [ ] 422 `validation_failed` with the issues list
   - [ ] 200 with `{ "error": "shop-closed" }`

   <details><summary>Answer</summary>

   Door 1: it's an `AppError`, so the status comes from its kind and the body carries its code and message.

   </details>

2. <!-- q: open id="f30b0a5d" -->
   The database is down, and `menu_repository.list()` raises a connection error. What does the client see, and what do you see?

   <details><summary>Answer</summary>

   It isn't an `AppError`, a validation error or an HTTP error, so it goes through door 3. The client sees a 500 problem, "Something went wrong on our side", and a request ID. You see the full connection error in your log, under that same ID.

   </details>

3. <!-- q: exact id="4c262433" answer="422" -->
   A client sends a JSON body that fails `NewOrder` validation (`"quantity": "two"`). What status does Mama Put's handler answer with, and what is the problem's `code`?

   <details><summary>Answer</summary>

   422, code `validation_failed`: door 2 handles FastAPI's validation errors, and in this API the door keeps FastAPI's native 422 — in problem-details shape, with an `errors` entry naming `quantity` in the body.

   </details>

4. <!-- q: mcq id="c9beb16d" -->
   Why does an unknown path answer through the registered Starlette handler instead of a catch-all route that answers 404 itself?

   - [x] So "no such route" gets the same problem shape, `code` and request ID as every other error, from one place
   - [ ] Because FastAPI forbids catch-all routes
   - [ ] So FastAPI can try the routes again
   - [ ] Because a route cannot know it matched nothing

   <details><summary>Answer</summary>

   One handler system, one shape. Every framework-raised error — validation, 404, 405 — is dressed by the same `send_problem`, so the client truly has one error format to parse.

   </details>

5. <!-- q: open id="38caaef3" -->
   Why must the bug door never send `str(exc)` to the client for an error it doesn't recognise?

   <details><summary>Answer</summary>

   An unknown error's message can hold table names, file paths or even data, which shows the inside of your system to anyone who asks. Unknown errors get a generic message; the real one goes to the log under the request ID.

   </details>

## Practice
<!-- bite: c0676e74-7c8d-44ab-859a-918d13a7a7d3 -->

1. Make `kitchen_only` raise `AppError("unauthenticated", "staff-key-required", "Kitchen staff only.")` instead of `HTTPException(401, ...)` (your `create_kitchen_only(staff_key)` from Wiring Dependencies' practice returns the dependency; change what it raises).
2. Trigger every door with curl and tabulate them: bad input, missing dish, missing order, finished dish, too many plates, no staff key, broken JSON, unknown route, wrong method on a known path.

**Done when** every error you can trigger answers with the problem shape and the right status (door refusals 422 `validation_failed`, no staff key 401 `staff-key-required`, unknown route 404 `route-not-found`, wrong method 405 `method-not-allowed`), every success has `data`, and `uv run python -m tests.test_orders_service` still passes.

## Before moving on
<!-- bite: 45d20aa7-46ac-4e4b-9dad-c2958fd6856e -->

Mama Put API now speaks one language. Every success is `{ data }`, every failure is a problem with a status, a code and a request ID, and bugs stay in your logs.

But all our data still lives in lists that vanish on every restart. Mama added ofada rice yesterday, the app restarted, and it's gone. Customers' orders, gone. And two customers can both "buy" the last plate of jollof at the same moment, because nothing stops them. A real backend needs a real database.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1: Tables and Migrations]]. The menu and orders move into Postgres, and a transaction makes sure the last plate goes to one customer.

## Related
<!-- bite: 6167590e-835c-4fdf-9f63-49d897bee492 -->

- [[backend/frameworks/fastapi/02-the-core-backend/009-errors-1|Previous: Errors and Structured Responses 1]]
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] — the idea in any framework

## About this lesson
<!-- bite: 2ca5bd46-0e27-4bdb-9ebd-faac92d71113 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]] in FastAPI idiom, and not run. The three doors are FastAPI's registration model (ours / the framework's / bugs), not one middleware: `AppError`, `RequestValidationError` + Starlette HTTP errors, and everything else. Two pinned differences from Express: malformed JSON folds into the 422 validation door (no separate 400 case), and the bug door's body still carries `requestId` from `request.state` even though its response may not pass back through user middleware for the header. Live-check risks: handler precedence as registered, header presence on handled vs unhandled errors, and `kitchen_only` still raising `HTTPException` until the practice.
- **Level:** Intermediate. Lesson 10, part 2 of 2 on errors, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers request IDs, one handler system with three doors (our errors, framework errors, bugs), and the `{ data }` envelope on every success.
