---
id: 194d1c40-5fd9-4d2b-9432-cc50f871d180
---

# Middleware

**Middleware lets you write a check once and have it run on every request.**

## Before you start
<!-- bite: ec71942d-5771-45c8-a6a6-7f4ac93d6abd -->

You should have the menu resource from [[backend/frameworks/django/02-the-core-backend/003-routing|003 — Routing]] answering all five jobs plus specials, pin at 7, with `request.method` branching inside the views. You should be able to explain why `GET /suya` currently gets Django's default 404 page rather than our JSON.

After this lesson you will be able to:

1. Write a new-style middleware class (`__init__` taking `get_response`, `__call__` taking the request) that passes a request on and stamps the response.
2. Register middlewares in settings' `MIDDLEWARE` list, and predict the journey of an accepted and a refused request from the written order alone.
3. Short-circuit a request: answer 401 yourself so the view never runs, and say what an outer middleware still gets to do afterwards.
4. Name the app's own 404 handler, and re-derive the pin after adding guards: still 7.

## What middleware is
<!-- bite: 6153b6be-1302-4264-b5a3-752be93897fe -->

> **Middleware is code that wraps your app: it runs on the way in, the view runs in the middle, and the same code unwinds on the way out.**

Express has one `next()` chain every request walks. Flask deliberately has no chain: before and after hooks plus decorators. Spring splits the job between servlet filters and interceptors. Django's answer is **the `MIDDLEWARE` list — genuine onion layering**. Each middleware wraps everything inside it. The request travels inward through the list in written order, reaches the view (or the resolver's 404), and the response travels outward through the same list in reverse. Knowing which home a job belongs in — a middleware that wraps every route, a branch inside one view, the resolver itself — is most of this lesson.

Each entry in the list is a class that receives the next handler. It can pass the request on, answer it itself, or stamp the response on its way back.

In this lesson you write two middlewares, put them in the right order, refuse a write that comes without a kitchen key, and give the app its own 404 answer. The number of operations stays the same: guards change who gets through, not how many operations exist.

## Where we stopped
<!-- bite: 7f6a4730-2b7e-4fa5-8011-859c7db0a123 -->

Routing ended with three things that do not fit inside any single route:

1. Nobody is logging requests, and no answer carries anything that ties it to the request that produced it.
2. The write routes (POST, PATCH, DELETE on the menu) should not be open to every caller, even as a placeholder until real authentication arrives.
3. An unknown path gets Django's debug 404 page, HTML in an API that otherwise speaks JSON.

All three are work *around* the routes. That is middleware's job description, and the third one additionally needs the app's own not-found handler.

## Think of it like this
<!-- bite: e6a6f45b-3166-42e3-a2d5-5d56d73cca7f -->

Think of the serving hatch at a busy Mama Put counter. Order slips come in through the hatch. The person at the hatch stamps each slip with a number as it arrives, passes it to the kitchen, and stamps the finished plate with the same number on its way out. A slip for a staff-only task can be turned away at the hatch without the kitchen ever seeing it — but the stamping still happened, because the stamper sits outside the turn-away desk.

**Where the picture stops working.** Slips are paper; middleware is code with an exact call order the framework builds from a list, and "turning away" means returning a response object without ever calling the next handler. The hatch picture carries the one fact that matters: outer layers see the request first and the response last, refused or not.

## Terms used in middleware
<!-- bite: 410ed33a-46ae-440b-99be-aed058a31e8b -->

1. **Middleware**: A middleware is a class that wraps the rest of the application. Django builds one instance per middleware at startup, each holding the next handler it should call.
2. **`get_response`**: This is also called the **next handler**. It is the callable the framework hands a middleware's constructor; calling it with the request runs everything inside this layer, view included.
3. **Short-circuit**: To short-circuit is to answer the request yourself — return a response without calling `get_response` — so nothing inside this layer runs. The kitchen guard below is the lesson's example.
4. **Onion order**: The list order in `MIDDLEWARE` is the journey: first entry outermost. On the way in, entries run top to bottom; on the way out, the response passes them bottom to top.
5. **`MIDDLEWARE`**: The settings key holding the ordered list of middleware class paths (dotted strings like `"mama_put_api.middleware.RequestIdMiddleware"`). A class that is not listed there never runs, however correct it is.
6. **`handler404`**: The name a root URLconf gives Django for "no pattern matched": when the resolver finds nothing, Django calls the view assigned to `handler404` instead of its default page.

## Step 1: a logger that stamps every answer
<!-- bite: f105d99e-3212-49fe-b9df-c2ce346e3dc3 -->

Create `mama_put_api/middleware.py`. One rule of this subject's early lessons is visible here: the class is defined in the project package, because the work it does is the whole app's, not one feature's.

```python
import time
import uuid

from django.http import JsonResponse


class RequestIdMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        started = time.monotonic()
        response = self.get_response(request)
        elapsed_ms = round((time.monotonic() - started) * 1000)
        request_id = request.headers.get("X-Request-Id") or uuid.uuid4().hex
        response["X-Request-Id"] = request_id
        print(f"{request.method} {request.path} -> {response.status_code} in {elapsed_ms} ms")
        return response
```

Read it as the hatch: `__init__` stores the next handler it was handed. `__call__` stamps the start time, *passes the request on* by calling that handler — everything inside this layer, views included, happens inside that one call — then stamps the response with a request id (the caller's own if it sent one, a fresh uuid hex if not) and a log line to the server terminal, and returns the response to whoever wraps this layer.

That log line is deliberately a `print` to the server's terminal for now: this lesson is about the position of the code, not about logging configuration, which the production lessons do properly. The `X-Request-Id` value is the one nondeterministic output in this lesson's curl examples: present, and equal to what the caller sent when they sent one, but otherwise a fresh value each request.

## Step 2: a guard that can refuse at the hatch
<!-- bite: 112b552c-b980-4065-88ae-ffdb5cb7f366 -->

Add the second class to the same module:

```python
KITCHEN_KEY = "mama-kitchen"  # lesson placeholder; real auth arrives in Part 3


class KitchenOnlyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        is_write = request.method in ("POST", "PATCH", "DELETE")
        is_menu = request.path == "/menu" or request.path.startswith("/menu/")
        if is_write and is_menu and request.headers.get("X-Kitchen-Key") != KITCHEN_KEY:
            return JsonResponse({"detail": "Kitchen staff only"}, status=401)
        return self.get_response(request)
```

Honest labelling first: `mama-kitchen` is a **placeholder**, written in the open in the code so nobody mistakes it for security. Real caller identity arrives in Authentication 1 ([[backend/frameworks/django/04-who-can-do-what/025-authentication-1|lesson 025]]) and the permission check in Authorization 1; this guard exists so the short-circuit journey can be watched in this lesson, and it will be replaced, not hardened. A string constant in source is not a secret and must never become one — pitfalls return to this.

The guard's two exits are the whole lesson in miniature. Refused: it returns a `JsonResponse` with status 401 **without calling `get_response`**, so no view, and not even the resolver's item patterns, run for that request. Accepted: it calls `get_response(request)` and returns whatever comes back, untouched.

## Step 3: registering the order — which is the behaviour
<!-- bite: 2c244865-ddc9-4a03-964f-8334433cdaa8 -->

A defined class runs nowhere until settings lists it. Open `mama_put_api/settings.py` and put these two dotted paths at the **top** of the existing `MIDDLEWARE` list, in this order, leaving every generated entry below them untouched:

```python
MIDDLEWARE = [
    "mama_put_api.middleware.RequestIdMiddleware",
    "mama_put_api.middleware.KitchenOnlyMiddleware",
    # ...the generated entries follow, unchanged...
]
```

Fragment, labelled: the generated list's contents vary between releases, so this lesson shows the position and the two additions, not the whole list — and the live check verifies it on a current release. The order written here is a decision, stated as one: `RequestIdMiddleware` is outermost so that *even a refused write* gets a request id stamped and a log line, because its refusal still passes back through the outer layer on the way out. Swap the two lines and refused writes lose both. Worked example 3 makes you predict that swap before you are tempted to try it as a fix for something else.

Restart the server (`runserver` reloads code, but a changed `MIDDLEWARE` list is startup configuration), then:

```bash
curl -i http://127.0.0.1:8000/menu
# ... 200 ... X-Request-Id: <a fresh value> ...

curl -i -X POST http://127.0.0.1:8000/menu -H "Content-Type: application/json" -d '{"name":"Ofada rice","price_naira":2000}'
# ... 401 ... {"detail": "Kitchen staff only"} ... X-Request-Id still present ...

curl -i -X POST http://127.0.0.1:8000/menu -H "X-Kitchen-Key: mama-kitchen" -H "Content-Type: application/json" -d '{"name":"Ofada rice","price_naira":2000}'
# ... 201 ... Location: /menu/4 ...
```

**Done when** the refused POST answered 401 with an `X-Request-Id` header anyway (that header on a refusal is this step working, not a coincidence), the keyed POST answered 201, and the server terminal printed one log line per request including the refused one.

## Step 4: the app's own 404
<!-- bite: 31aeb30c-5f79-4608-9051-06a8dedca86b -->

Add to `mama_put_api/urls.py`, below the views:

```python
def not_found(request, exception=None):
    return JsonResponse({"detail": "Not found"}, status=404)


handler404 = not_found
```

`handler404` is a name Django looks up in the root URLconf: when no pattern matches, Django calls that view instead of rendering its default page. The `exception=None` parameter is written so the same function can be called with or without the resolver's exception object; that calling convention is labelled written-not-run and is on the live check (LIVE 168), because URLconf handler signatures are exactly the kind of framework detail to re-confirm on the release you downloaded. What this lesson claims without reservation is the journey: an unmatched path now comes back as our JSON 404, and it still passes outward through both middlewares — the log line and the request id appear on 404s too, which is the point of outermost layers.

```bash
curl -i http://127.0.0.1:8000/suya
# ... 404 ... {"detail": "Not found"} ... X-Request-Id present ...
```

**Done when** `/suya` answers our JSON 404, and the terminal logged it like every other request.

## Counting again: guards do not move the pin
<!-- bite: 8b23e48d-b7d3-4880-a4a0-e70047936dea -->

**What we know.** Routing's pin: 7 public + 0 login + 0 permission = 7. This lesson added two middlewares and one handler. **What we want:** the new pin.

$$\begin{aligned}
\text{new pairs} &= 0 &&\text{middlewares and handlers answer no (method, path) pair} \\
\text{public} &= 7 + 0 &&\text{put the values in} \\
\text{pin} &= 7 + 0 + 0 &&\text{put the values in} \\
\text{pin} &= 7 &&\text{add}
\end{aligned}$$

**Answer: the pin stays 7, still classified 7 public + 0 login + 0 permission.** The kitchen key deserves its sentence: it is a placeholder at the hatch, not a login — there are no accounts, no identities and no permissions yet, so by [[backend/frameworks/django/02-the-core-backend/002-django|lesson 002]]'s counting rule nothing can move into the login or permission classes until Authentication 1 builds the real gate. When it does, the write routes will be reclassified there, in the open, with the same arithmetic. Until then, "guarded by a header constant" is a lesson about short-circuits, counted honestly as what it is.

## Worked example 1: an accepted write, through the onion
<!-- bite: fac06272-05a8-4fa1-8ba6-aec0af24c7bc -->

**What we know.** The list order from Step 3, and a request `PATCH /menu/2` carrying the header `X-Kitchen-Key: mama-kitchen` with a JSON body. **What we want.** Every step, in order, and the final answer.

![One write request through the Django middleware list: RequestIdMiddleware is outermost and stamps the answer on the way out either way, KitchenOnlyMiddleware inside it either passes the request to the view or answers 401 itself so the view never runs, and the list order in settings decides which of those two journeys a request takes](../../../images/django1-middleware-chain.svg)

1. `RequestIdMiddleware.__call__` stamps the start time and calls its `get_response`.
2. `KitchenOnlyMiddleware.__call__` runs: the method is a write, the path is the menu, the key matches — so it calls *its* `get_response`.
3. The resolver matches `menu/<int:dish_id>`, `dish_detail` runs, applies the PATCH, returns 200 with the dish.
4. Back in the kitchen guard: the response passes through untouched and is returned.
5. Back in the request-id layer: the header is stamped, the log line prints `PATCH /menu/2 -> 200 in ... ms`, and the response goes to curl.

**Answer: 200 with the changed dish, an `X-Request-Id` header, one log line.** Count the touches: each middleware was entered once and exited once — 2 in, the view, 2 out, five steps in all.

## Worked example 2: a refused write, and what still happens
<!-- bite: 54c83b51-3ae2-4755-bb5c-ca7c3e52e551 -->

**What we know.** The same list order. The request is `POST /menu` with **no** kitchen key. **What we want.** The status, and whether the view, the log line and the request id happen.

1. `RequestIdMiddleware.__call__` stamps the start time and calls its `get_response`.
2. `KitchenOnlyMiddleware.__call__` runs: write, menu path, key absent and therefore unequal. It **returns** `JsonResponse({"detail": "Kitchen staff only"}, status=401)` — and never calls its `get_response`.
3. So the resolver's item patterns and `list_menu` never run: no dish is created, whatever the body said.
4. The 401 response returns into step 1's caller, which is the request-id layer: header stamped, log line printed (`POST /menu -> 401 ...`), response returned to curl.

**Answer: 401, no dish created, and the outer layer still logged and stamped it.** Three steps, two touches by the outer middleware, one by the inner. The picture above shows both journeys side by side; the refused row is the one with no view in it. This is the whole reason for Step 3's order: refusal is a response travelling outward, and whoever sits outside the guard still gets to do their work on it.

## Worked example 3: predict the swap before you try it
<!-- bite: 16d7b670-74a0-41f3-8252-e0eaa2b65e57 -->

**What we know.** Settings now lists `KitchenOnlyMiddleware` first and `RequestIdMiddleware` second — the swap. The request is again `POST /menu` with no key. **What we want.** The status, and whether an `X-Request-Id` header or a log line appears.

Trace it with the same discipline. The guard is now outermost: it runs first, refuses, and returns its 401 without calling `get_response`. The request-id layer is *inside* the guard, so it is part of what never runs. The response travels outward past nobody.

**Answer: still 401, but no `X-Request-Id` header and no log line.** The behaviour of refused requests changed with two swapped lines and zero code changes — that is the lesson's title claim, proved: **order is behaviour**. If your logs ever go silent exactly on the requests being refused, this swap, in either direction, is the first place to look.

## The Python in this lesson
<!-- bite: f69035a6-e231-49b8-b1e5-cc6cfac97e3b -->

1. **`def __init__(self, get_response)`**: Dunder init is the constructor Python calls when Django builds the middleware once at startup. Storing `get_response` keeps the next handler for every request that follows; building per request would rebuild the chain each time.
2. **`return self.get_response(request)`**: Passing the request on is this one call. Everything inside — other middlewares, the resolver, the view — happens inside it, which is why code before the call is "on the way in" and code after it is "on the way out".
3. **`time.monotonic()`**: A clock that only moves forward, for measuring durations. Its difference can never go backwards across a clock adjustment the way wall-clock time can, so elapsed time stays honest.
4. **`request.headers.get("X-Kitchen-Key")`**: Request headers are read by name; a missing header gives `None`, which is unequal to the key, so absence and wrongness take the same refusal path — by design here, and a thing to notice when real auth arrives.
5. **`handler404 = not_found`**: A module-level name assignment, not a decorator or a registration call. Django's resolver looks the name up in the root URLconf; the assignment is the registration.

## Common pitfalls
<!-- bite: f1215b36-4bed-492b-8da3-c021795b0608 -->

1. **Defining a middleware and never listing it.** A class in `middleware.py` that settings' `MIDDLEWARE` list does not name runs nowhere, silently. If your log lines vanished, check the list before the class.
2. **Expecting the outermost layer to run last on the way in.** The list is the journey: first entry wraps all others, enters first and exits last. Swapping two lines changes refused requests' behaviour with no code change — worked example 3.
3. **Short-circuiting with `None`.** Returning without calling `get_response` means *you* owe the caller a response. Falling off the end returns `None`, which is not a response and fails loudly downstream; return the `JsonResponse` on purpose.
4. **Treating the placeholder key as security.** `mama-kitchen` is printed in the lesson and in the code. It demonstrates a short-circuit; Part 3's real authentication replaces it. Anything that must actually be secret never lives as a constant in source.
5. **Editing the generated `MIDDLEWARE` entries away.** The two additions go at the top; the generated entries below them stay. Removing framework entries to "tidy up" breaks behaviours (sessions, CSRF protection and friends) this subject uses later, invisibly until they matter.
6. **Guarding inside the view what belongs at the hatch.** A check copied into POST, PATCH and DELETE branches is three places to forget. Cross-cutting work — logging, stamping, refusing a class of writes — belongs in the layer, once.

## Check your understanding
<!-- bite: 4c49947f-f20b-491a-bce6-3d3f7503306b -->

Try each one before you open the answer.

1. <!-- q: mcq id="9941e4ee" -->
   Settings lists `RequestIdMiddleware` before `KitchenOnlyMiddleware`. A `POST /menu` with no kitchen key arrives. What does the client get, and what still ran?

   - [x] A 401 from the guard, with an `X-Request-Id` header and a log line, because the outer layer stamps the refusal on its way out
   - [ ] A 401 with no header and no log line, because refusal skips all middleware
   - [ ] A 201, because the guard only refuses wrong keys, not missing ones
   - [ ] A 404 from the resolver, because the guard runs after routing

   <details><summary>Answer</summary>

   The guard short-circuits with its own 401 response, and that response travels back outward through the request-id layer, which stamps and logs it. Worked example 2 traces all three steps.

   </details>

2. <!-- q: mcq id="7a477413" -->
   You define `AuditMiddleware` in `middleware.py` but change nothing else. A request arrives. What happens?

   - [x] Nothing from `AuditMiddleware`: a class not named in settings' `MIDDLEWARE` list never runs
   - [ ] Django auto-discovers every middleware class in the project package
   - [ ] It runs, but only for requests to `menu` paths
   - [ ] The server refuses to start until the class is registered

   <details><summary>Answer</summary>

   Registration is the list. The class existing in a module has no effect until its dotted path is an entry in `MIDDLEWARE`, in the position you intend.

   </details>

3. <!-- q: exact id="443a98d6" answer="7" -->
   This lesson adds two middlewares and a 404 handler, and no new (method, path) pair. Routing's pin was 7 public, 0 login, 0 permission. What is the pin now?

   <details><summary>Answer</summary>

   7. Middlewares and handlers answer no pair of their own, so public stays 7 + 0 = 7 and the pin is 7 + 0 + 0 = 7. Guards change journeys, not the count.

   </details>

4. <!-- q: gap id="9d54e7af" answers="get_response" -->
   Passing a request onward, in this lesson's classes, is the single call `self.___(request)`.

   <details><summary>Answer</summary>

   `get_response`. It is the next handler Django handed the constructor; calling it runs everything inside this layer, and not calling it is the short-circuit.

   </details>

5. <!-- q: open id="efe809cd" -->
   Why must the request-id middleware sit outside the kitchen guard, in this lesson's design?

   <details><summary>Answer</summary>

   Because a refused write still deserves a log line and a request id, and a refusal is a response travelling outward. Only a layer outside the guard sees every response, refused ones included. Inside the guard it would never run for the requests it most needs to record.

   </details>

6. <!-- q: open id="1a85eac2" -->
   What is wrong with describing `mama-kitchen` as this API's authentication?

   <details><summary>Answer</summary>

   It identifies nobody: it is one shared string, printed in the lesson and in the source, that any caller who reads either can present. Authentication in Part 3 establishes who the caller is per person (passwords, then tokens); this guard only demonstrates that a middleware can refuse a class of writes at the hatch. Counting it as a gate class would also be wrong — the pin keeps all 7 routes public until real login exists.

   </details>

## Check your understanding: worked problems
<!-- bite: 6aa6bc19-5174-456c-a8a4-99a5e6d7223e -->

Work each one before you open the answer, counting touches one at a time.

1. <!-- q: exact id="d1a2d867" answer="4" -->
   An accepted request passes 2 middlewares on the way in and the same 2 on the way out. How many middleware touches is that in total, before counting the view?

   <details><summary>Answer</summary>

   4. Two on the way in (outer, inner), the view, then two on the way out (inner, outer): 2 + 2 = 4 touches. Worked example 1 counts the same journey as five steps including the view.

   </details>

2. <!-- q: exact id="aebc11cc" answer="1" -->
   The inner guard refuses a write. The outer logger still runs on the way in and on the way out. How many times does the *inner* middleware run (enter or exit) for that refused request?

   <details><summary>Answer</summary>

   1. The guard runs once, on the way in, answers, and its "on the way out" is the same return — it never called inward, so there is no second touch. The outer layer touches twice; the inner once.

   </details>

3. <!-- q: exact id="495d841f" answer="6" -->
   A third middleware is added inside the existing two, and a request is accepted all the way to the view. Counting only middleware touches (in and out, all three layers), what is the total?

   <details><summary>Answer</summary>

   6. Three layers in, three layers out: 3 + 3 = 6 touches, the view between them. The pattern is 2 per layer, accepted.

   </details>

4. <!-- q: exact id="f0f58f1a" answer="7" -->
   From the pin 7 = 7 public + 0 login + 0 permission, a guard is added to the write routes but no route is added or removed, and no login exists yet. What is the pin?

   <details><summary>Answer</summary>

   7. Adding a guard adds no (method, path) pair and moves no route into a gate class that does not exist yet: 7 + 0 + 0 = 7, as this lesson derives.

   </details>

## Practice — independent task
<!-- bite: b0cf43ae-98e2-4d2c-8d1d-aff672a100c8 -->

Add a third middleware of your own, outermost of all:

1. Write `OpenSignMiddleware` in `mama_put_api/middleware.py`: pass every request on, then set `response["X-Mama-Put"] = "open"` before returning.
2. Register it **above** `RequestIdMiddleware` in settings and restart the server.
3. `curl -i` an ordinary `GET /menu`, a refused keyless POST, and `GET /suya`.

**Done when** all three answers — 200, 401 and our JSON 404 — carry `X-Mama-Put: open` (outermost means even refusals and resolver answers pass it), the terminal still logs all three, and the pin is still 7.

## Tradeoffs, limits and extensions
<!-- bite: 83788774-2a67-4b85-a863-ae74c4e8f087 -->

The middleware list is Django at its most honest: a visible order, in one settings key, that fully determines every request's journey. The gain over hooks scattered through an app is that the journey can be read — and predicted, as worked example 3 insists — from the list alone. The cost is the same visibility in reverse: order bugs are silent (a swapped pair changes behaviour with no error anywhere), and the list mixes our two entries with the framework's generated ones, whose positions matter in ways later lessons will meet.

Two limits to carry forward. Everything here is per-process and in-memory: the log line goes to one terminal, the guard's key is one constant, and the tray of dishes still resets on restart. And the middleware `__call__` shape is only one of Django's hooks — process-view and process-exception hooks exist for work aimed at the view boundary specifically. This subject keeps to `__call__` because it is the one shape that explains every journey in this lesson; reaching for the others comes when a job genuinely belongs at that boundary.

## Your project so far
<!-- bite: 46d7e681-f6d4-49be-b967-269211fcc383 -->

```text
mama-put-api/
├── .venv/                 ← the project's Python environment (never commit)
├── manage.py              ← python manage.py runserver
└── mama_put_api/
    ├── settings.py        ← MIDDLEWARE now starts: RequestId, KitchenOnly, then generated
    ├── middleware.py      ← RequestIdMiddleware (stamps/logs) + KitchenOnlyMiddleware (401 guard)
    ├── urls.py            ← today's views + handler404 = not_found (JSON 404)
    └── wsgi.py            ← untouched
```

Pin unchanged: 7 operations, still 7 public + 0 login + 0 permission; the key guard is a placeholder, not a class.

## Before moving on
<!-- bite: 566886be-2f64-486d-b79c-4c0e20e0ee21 -->

**Done when** an accepted write journeys through five steps, a refused write through three with the view untouched yet still logged and stamped, `/suya` answers our JSON 404, and you can predict the swapped-list behaviour without running it.

**Next:** [[backend/frameworks/django/02-the-core-backend/005-structuring-a-django-app|005 — Structuring a Django App]]. Everything so far lives in the project package's `urls.py`; that lesson gives the menu its own app folder, splits views from services from repositories, and separates the app from the server that loads the project.

## Related
<!-- bite: 00fcca6f-fddb-41a5-b000-2a3fb9302a3d -->

- [[backend/frameworks/django/02-the-core-backend/003-routing|Previous: Routing]]
- [[backend/frameworks/flask/02-the-core-backend/004-middleware|Middleware in Flask]] — hooks and decorators where Django has one list
- [[backend/frameworks/spring-boot/02-the-core-backend/005-middleware|Middleware in Spring Boot]] — filters outside, interceptors inside
- [[backend/01-foundations/03-the-request-lifecycle-1/index|The Request Lifecycle]] — the same pipeline in every framework

## About this lesson
<!-- bite: 64bc58da-04a4-483b-a32b-ac2cf372b558 -->

- **Not run yet:** written from the stub on 2026-12-15, with Django absent on the authoring machine, so the middleware calling convention (`get_response` chaining, list order, short-circuit unwinding), the `MIDDLEWARE` registration fragment against a generated settings list, and the `handler404` signature (`exception=None`) are written-not-run and queued checks-first on LIVE 168 — middleware order is named there first among equals. The onion journeys, touch counts and pin-stays-7 derivation printed here were exercised against hand-written fake `django.http` stubs and a pure-logic chain model in scratch while writing, and are asserted by `scripts/diagrams/django_batch1.py`. The kitchen key is labelled a placeholder throughout; real authentication is Part 3's work.
- **Level:** Beginner → Intermediate. Part of [[backend/frameworks/django/index|Django]]. Covers the `MIDDLEWARE` chain and passing a request on, why written order is behaviour (including the swap prediction), a short-circuiting guard that still lets outer layers stamp refusals, the app's own 404 via `handler404`, and the pin re-derivation that guards alone do not move it.
