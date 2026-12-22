---
id: 0aebe6d9-fee3-415b-a5d6-e3304899ce58
---

# Middleware

**Middleware is code that wraps your whole app: every request enters it on the way in, and the response leaves through it on the way out, between the app and the routes.**

## Before you start
<!-- bite: 284293b8-301d-4a5c-909c-ee15bd1da565 -->

You should have the menu routes, the menu router from [[backend/frameworks/fastapi/02-the-core-backend/003-routing|Routing]], and your orders router from its practice.

After this lesson you will be able to:

1. Explain what HTTP middleware is, and what `await call_next(request)` does.
2. Write a request-logging middleware, and say why the last middleware added runs first.
3. Write route dependencies: a `load_dish` that stops with 404, and a `kitchen_only` staff-key check on the write routes only.
4. Shape the app's own 404 and 500 answers with exception handlers.

## What middleware is
<!-- bite: d368faa5-d94d-455f-bd85-a7fa8acb18cd -->

Our routes work, but some jobs don't belong to any one route: logging every request, "find this dish or 404", soon "is this person kitchen staff?". So where does work that runs around many routes go? In FastAPI it has two homes: middleware around the whole app, and dependencies around one route. You've already used it without being told: when FastAPI parsed a JSON body into `NewDish` in Routing, work ran around your handler and handed it a ready model. Logging every request and timing it are middleware too. In FastAPI, the work that runs *around* routes splits in two: middleware for the whole app, and dependencies for one route.

In this lesson we write the logger, see why middleware order is behaviour, turn `find_dish` into a `load_dish` dependency, guard the write routes with `kitchen_only`, and meet the app's 404 and 500 handlers.

## Where we stopped
<!-- bite: cd67dca3-2482-4eed-aa37-2bba7823fcf4 -->

At the end of Routing we noticed three things that didn't fit inside any single route:

1. "Find the dish or answer 404", the same `find_dish` call in GET, PATCH and DELETE.
2. Soon, "is this person kitchen staff?", which only the write routes need.
3. And nobody is logging anything: the terminal shows uvicorn's own lines, not "PATCH /menu/2 took 1 ms".

These are all the same kind of thing: work that should happen **around** your routes, not inside one of them. FastAPI's answers are middleware and dependencies.

## Think of it like this
<!-- bite: 1b6d7331-a065-446d-9938-11a7ad94dbe2 -->

Back to Mama Put's stand, but now she has helpers. A customer's order passes along a line:

1. The first helper writes the order in the book (a logger).
2. The second checks the customer has paid (a staff check).
3. The third checks the pot isn't empty (load the dish or say "finished").
4. Mama dishes the food (your handler).

Each helper either passes the order down the line, or stops it and answers the customer straight away ("you haven't paid", "jollof is finished"). Mama only sees orders that got past everybody.

**Where the picture stops working.** In Express the helpers are one chain you walk down. In FastAPI there are two lines: app middleware wraps *everything* (even the 404 for a path you never wrote, even `/docs`), while dependencies wrap only the routes that ask for them. The logger is the first kind; `load_dish` and `kitchen_only` are the second. Knowing which line a job belongs on is most of this lesson.

## Terms used in middleware
<!-- bite: c2ac790d-8fc6-406e-892e-5286c7c1d2be -->

1. **Middleware**: This is a function that wraps the app. An HTTP middleware has the shape `async def ...(request, call_next)`: it sees the request before the routes, can change it or answer it, and always gets the response afterwards.
2. **`call_next`**: This is the function FastAPI gives an HTTP middleware. `await call_next(request)` runs the rest of the app — the next middleware, the router, the dependencies, the handler — and hands back the response. Not calling it means "I have answered; stop here".
3. **The stack**: This is the list of middleware wrapped around the app, outermost first. The last middleware you add becomes the outermost, and the response travels back out through every layer.
4. **Dependency**: This is also called a **route dependency**. It is a function FastAPI runs for one route before the handler, whose return value fills a handler parameter (or which simply checks something and returns nothing useful). `Depends(load_dish)` is one.
5. **Exception handler**: This is a function registered for an error kind — a status like 404, or unhandled exceptions — that turns the error into your own response shape.

## Writing your first middleware: a logger
<!-- bite: 05ee2fb8-839f-4edb-9a41-511f06d0c354 -->

Mama wants to know what people are asking for. Add this near the top of `app/main.py`, after the `app = FastAPI()` line:

```python
import time

from fastapi import Request

@app.middleware("http")
async def log_requests(request: Request, call_next):
    started = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = (time.perf_counter() - started) * 1000
    print(f"{request.method} {request.url.path} -> {response.status_code} ({elapsed_ms:.0f} ms)")
    return response
```

Make a few requests and watch the server's terminal:

```text
GET /menu -> 200 (2 ms)
GET /menu/99 -> 404 (0 ms)
POST /menu -> 201 (1 ms)
```

Read it slowly, because it shows the in-and-out idea from the everyday picture:

1. On the way **in**, the logger notes the time.
2. `await call_next(request)` runs the rest of the app and gives the logger the finished response.
3. By then we know the status code, so we can print it with the time taken, and `return response` lets it leave.

Forget the `return response`, and the middleware has produced nothing to send: the request fails instead of answering. Try it once on purpose, so you recognise the symptom.

## Order is behaviour
<!-- bite: 2305ae3c-990c-43e7-8160-2cdf9888a81d -->

Now add a second middleware, below the logger in the file:

```python
@app.middleware("http")
async def stamp_response(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Mama-Put"] = "open"
    return response
```

Predict before you run it: which middleware sees the request first, the logger (added first) or the stamper (added second)?

The stamper runs first. **The last middleware added is the outermost**: it wraps the earlier ones, so a request enters it before the logger, and leaves through the logger before it. Check with `curl -i`: every response, even the 404 for `/nope`, carries `x-mama-put: open`, because middleware wraps the 404 answers too. (This exact entry order — last added, outermost — is on this batch's live-check list; if your FastAPI version prints the opposite, the picture and this paragraph are what the run corrects.)

Two FastAPI differences from Express to keep straight:

1. **Position relative to the routes means nothing.** In Express, `app.use(...)` below a route never runs for it. Here, middleware wraps the whole app wherever in the file you register it. What matters is the order *among the middleware themselves*.
2. **Order still decides behaviour.** A logger registered after a stamper prints on the way back out through a different layer; an auth middleware registered before a logger would leave refused requests unlogged. Same habit as every framework: when something "isn't running" (or runs when it shouldn't), check the order of the stack first.

## Seeing the chain
<!-- bite: 34c2a5e7-f77c-470d-b424-56ea91415305 -->

Here is the whole trip for one request, `PATCH /menu/2`, once this lesson is done. Each dependency either passes (the handler runs) or raises (FastAPI answers and the handler never runs). The logger acts twice: on the way in, and again on the way out.

![One PATCH /menu/2 through the stack: the log_requests middleware is outermost, the menu router matches the path, the kitchen_only and load_dish dependencies run before the handler, and the logger prints the status on the way back out](../../../images/fa-middleware-chain.svg)

## Removing the repetition: the `load_dish` dependency
<!-- bite: 1f845576-2e2b-40f7-b080-3692942d6771 -->

The route-level version of the same idea is a dependency. Turn `find_dish` into one:

```python
from fastapi import Depends

async def load_dish(dish_id: int) -> Dish:
    return find_dish(dish_id)

@menu_router.get("/{dish_id}")
async def get_dish(dish: Dish = Depends(load_dish)):
    return dish

@menu_router.patch("/{dish_id}")
async def change_dish(patch: DishPatch, dish: Dish = Depends(load_dish)):
    for field, value in patch.model_dump(exclude_unset=True).items():
        setattr(dish, field, value)
    return dish
```

Read the signature as FastAPI reads it: `dish_id: int` in `load_dish` is filled from the path, exactly as it was in the handler; the handler's `dish` parameter is filled by running that dependency first. If the dish doesn't exist, `find_dish` raises the 404 before the handler body ever runs — one copy of the check, shared by every one-dish route. Notice the parameter order: `patch` (a body a handler must read) comes before `dish`, because Python forbids a parameter without a default after one with a default, and `Depends(...)` is a default.

## Middleware you guard with: `kitchen_only`
<!-- bite: 49f33f32-53c7-432d-8213-ebcecfc82abb -->

Not everything should run for every request, and not everything should run for all requests of one router either. The staff check belongs on the write routes only, as a dependency that needs nothing but the header:

```python
from fastapi import Header

async def kitchen_only(x_staff_key: str | None = Header(default=None)):
    if x_staff_key != "jollof123":
        raise HTTPException(status_code=401, detail="Kitchen staff only")
```

The annotation does the reading: `x_staff_key` names the `X-Staff-Key` header (underscores become dashes), and `Header(default=None)` says it's optional — so a missing header arrives as `None` and is refused here, not by an unpacking error. Attach it where it belongs, in the decorator's `dependencies` list, on POST, PATCH and DELETE but not on the GETs — customers can still read the menu:

```python
@menu_router.post("", status_code=201, dependencies=[Depends(kitchen_only)])
async def add_dish(new_dish: NewDish, response: Response):
    ...

@menu_router.patch("/{dish_id}", dependencies=[Depends(kitchen_only)])
async def change_dish(patch: DishPatch, dish: Dish = Depends(load_dish)):
    ...
```

(A secret header is not real security. It's a stand-in until we do proper logins in [[backend/frameworks/fastapi/04-who-can-do-what/025-authentication-1|Authentication 1]].)

Most real apps also use middleware written by other people — a CORS middleware for browser access and security headers arrive in [[backend/frameworks/fastapi/04-who-can-do-what/030-security-1|Security 1]]. It is the same shape: registered on the app, wrapping everything, outermost first as you add them.

## The app's own 404 and 500
<!-- bite: 514ba0e4-2151-4dc0-8547-3c18fe6edfaa -->

Two more pieces go on the app itself. We'll give every response one proper shape in [[backend/frameworks/fastapi/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]], but the registration is worth knowing now:

```python
from fastapi.responses import JSONResponse

@app.exception_handler(404)
async def not_found(request: Request, exc):
    detail = getattr(exc, "detail", "Not found")
    return JSONResponse(status_code=404, content={"error": detail})

@app.exception_handler(Exception)
async def server_error(request: Request, exc: Exception):
    print(f"unhandled: {exc!r}")
    return JSONResponse(status_code=500, content={"error": "Something went wrong"})
```

The 404 handler catches both kinds of not-found from Routing: an unknown path (Starlette's `{"detail":"Not Found"}` becomes `{"error":"Not Found"}`) and `find_dish`'s raised 404 (its detail, `"Dish not found"`, comes through). The `Exception` handler is the net under everything else: unhandled errors are printed server-side with their real cause, and the client gets one fixed sentence. More specific handlers win over this one, so `HTTPException`s still answer with their own status.

## The Python in this lesson
<!-- bite: 47710a6e-3bee-4418-a1d7-866dc8ee5435 -->

1. **`@app.middleware("http")`**: The same decorator idea as `@app.get("/")`, with an argument: it registers the function below as HTTP middleware. In this lesson both take the same shape, `(request, call_next)`.
2. **`await call_next(request)`**: `call_next` is an async callable FastAPI hands the middleware. Awaiting it runs the rest of the app and returns the response. Inside an `async def`, `await` is how you wait without freezing the event loop (Your First FastAPI Server's blocking bug, in reverse).
3. **`time.perf_counter()`**: This gives a high-resolution timer reading. Subtracting two readings gives elapsed seconds as a float; `* 1000` turns it into milliseconds.
4. **`request: Request`**: `Request` is FastAPI's (Starlette's) request object. Annotating the parameter tells FastAPI to fill it with the current request instead of looking for a path or query value.
5. **`dish: Dish = Depends(load_dish)`**: The default value is not a fallback here; it is an instruction. `Depends(...)` says "fill this parameter by running `load_dish`". This is the standard FastAPI idiom for a parameter a dependency provides.
6. **`Header(default=None)`**: This says the parameter comes from a header, named by converting underscores to dashes, and may be absent. Without it, a missing header would be a 422 at the door instead of your own 401.

## The Python in this lesson, continued
<!-- bite: eedac18b-0ed1-47c7-bfbf-b85c09d8dbcd -->

The rest of the Python this lesson used.

7. **`getattr(exc, "detail", "Not found")`**: This reads an attribute by name, with a fallback if the error has none. The 404 handler receives different error objects (Starlette's routing 404, FastAPI's `HTTPException`), and this one line serves both.
8. **`JSONResponse(status_code=404, content={...})`**: This builds a response directly: a status plus a value to serialise as JSON. Exception handlers return these because a handler must answer where the routing already failed.
9. **`f"unhandled: {exc!r}"`**: The `!r` in an f-string asks for the object's `repr` — the developer-facing spelling, with the error type included — which is what a server log wants and a client must never see.

## Common mistakes
<!-- bite: 62e7bbe1-e00c-4282-9b2c-398626e68f91 -->

1. **Forgetting `return response` in a middleware.** The middleware produced no response to send, so requests fail instead of answering. If every request breaks the moment you add middleware, look here first.
2. **Expecting file position (above/below the routes) to switch middleware off.** It doesn't in FastAPI: middleware wraps the whole app. To limit work to some routes, use a dependency instead.
3. **Putting a per-route check in app middleware.** A staff check as middleware also runs for `GET /menu`, for `/docs`, and for the 404 of a typo'd path. `dependencies=[Depends(kitchen_only)]` on the write routes only is the precise tool.
4. **Depending on the order of dependencies.** `kitchen_only` (401) and `load_dish` (404) both run before the handler, but code that needs one answer when both would fail is guessing. Don't build behaviour on which dependency FastAPI resolves first.
5. **A catch-all handler that hides real errors from yourself.** Print (later: log) the real exception server-side, as above, or the 500s become silent.

## Check your understanding
<!-- bite: c85548db-4249-4b53-ab3f-dad904941c88 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f3a16955" -->
   A middleware receives a request. Which two things can it do with it? Choose all that apply.

   - [x] `await call_next(request)` to run the rest of the app, and return the response it gets
   - [x] Answer it itself, by returning a `JSONResponse` without calling `call_next`
   - [ ] Send it back to an earlier middleware to ask again
   - [ ] Skip straight to a route of its choosing

   <details><summary>Answer</summary>

   Await `call_next` (and return what comes back), or answer directly without calling it. Before passing it on, it can also change the request; after, it can change the response, as the stamper does.

   </details>

2. <!-- q: mcq id="621b4747" -->
   An app registers `log_requests` first and `stamp_response` second, both with `@app.middleware("http")`. Which sees a request first?

   - [x] `stamp_response`: the last middleware added is the outermost
   - [ ] `log_requests`: middleware run in the order they were registered
   - [ ] Whichever is written above the routes in the file
   - [ ] Both at once; FastAPI runs the stack in parallel

   <details><summary>Answer</summary>

   Middleware wrap the app like layers, last added outermost. The request enters `stamp_response` first, then `log_requests`, then the routes — and leaves in the reverse order.

   </details>

3. <!-- q: open id="d0ea0593" -->
   The logger prints `GET /menu -> 200 (2 ms)`. Why does it print after `await call_next(request)` instead of straight away when the request arrives?

   <details><summary>Answer</summary>

   When the request arrives, nobody knows the status code or how long it will take. `call_next` runs the rest of the app and hands back the response, when both are known.

   </details>

4. <!-- q: mcq id="10c4de3d" -->
   Every request fails with a server error the moment you add a middleware, and no handler code changed. What's the most likely cause?

   - [x] The middleware never returns the response (`return response` is missing)
   - [ ] The middleware is registered below the routes in the file
   - [ ] The app now has two middlewares
   - [ ] A route answers with 204

   <details><summary>Answer</summary>

   An HTTP middleware must hand a response back. Await `call_next`, then return what it gave you (possibly changed). File position relative to the routes means nothing in FastAPI, so that cannot be it.

   </details>

5. <!-- q: gap id="6bdac8f9" answers="last" -->
   The middleware added ___ is the outermost, so it sees the request first.

   <details><summary>Answer</summary>

   Last. Middleware wrap the app in reverse registration order: the newest layer sits outside all the older ones, and the response travels back out through them in the opposite order.

   </details>

## Practice
<!-- bite: 5970395c-5bd4-4dc2-8854-253a6e202505 -->

1. Write a `load_order` dependency for your orders router from the Routing practice — find the order or raise `HTTPException(404, "Order not found")` — and use it as a `Depends` parameter in its GET and status-PATCH handlers, the way `load_dish` is used here.
2. Confirm the stamper from "Order is behaviour": `curl -i` a good path and a typo'd path, and check both carry `x-mama-put: open`.

**Done when** `curl -X DELETE /menu/1` without the staff header gets 401, the same with `-H "X-Staff-Key: jollof123"` gets 204, `GET /menu` works with no header at all, `PATCH /orders/99/status` answers the order 404, and both curls in step 2 show the header.

## Your project so far
<!-- bite: e4416cdd-48c5-44e1-9794-ba491463a3c7 -->

```text
mama-put/
├── pyproject.toml
├── uv.lock
└── app/
    ├── __init__.py
    └── main.py        ← everything, still in one file, now in this order:
                          log_requests and stamp_response middleware →
                          models and the dishes/orders lists → load_dish
                          and kitchen_only dependencies → the menu and
                          orders routers → the 404 and 500 handlers
```

## Before moving on
<!-- bite: 4fd5d584-3a07-4282-891b-6da245dc41fa -->

You now see a FastAPI app the way FastAPI sees it: middleware wrapped around everything, routers matching paths inside that, and dependencies solved per route before each handler. Order decides behaviour, but in FastAPI the order that matters is among the middleware themselves.

But our `main.py` is getting crowded. Models, two lists, two middlewares, two dependencies, two routers, two error handlers, all in one file. Mama's business is growing, and the code needs rooms.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/005-structuring-a-fastapi-app|Structuring a FastAPI App]]. One file per job, so each rule, each route and each piece of data has a home you can find.

## Related
<!-- bite: e5fba3c1-c5d6-43ed-b71d-6e2fc1b70751 -->

- [[backend/01-foundations/03-the-request-lifecycle-1/index|The Request Lifecycle]] — the same pipeline, in every framework
- [[backend/frameworks/fastapi/02-the-core-backend/003-routing|Previous: Routing]]

## About this lesson
<!-- bite: 015d8c0a-6887-4c49-aca2-1f0d8d5c6861 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/004-middleware|Middleware]] in FastAPI idiom (HTTP middleware plus route dependencies, where Express has one `next()` chain), against the single-file state Routing created, and not run. Claims to verify on the live run: the last-added-outermost middleware order, the `Depends(load_dish)` parameter idiom as written, and the 404 handler receiving both routing 404s and raised `HTTPException`s.
- **Level:** Beginner → Intermediate. Lesson 04 of [[backend/frameworks/fastapi/index|FastAPI]]. Covers HTTP middleware and `call_next`, middleware order, route dependencies (`load_dish`, `kitchen_only`), and the app's 404 and 500 exception handlers.
