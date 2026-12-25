---
id: 901e4cab-1971-4cd9-a428-e59561cca053
---

# Input Validation 2: Checking Every Request

**Checking every request means running each piece of it through the door before the view does anything else, and stopping with one 400 that lists every problem when any piece fails.**

## Before you start
<!-- bite: a57f9909-203b-4524-bd62-21c8c2252224 -->

You should have the door from [[backend/frameworks/django/02-the-core-backend/007-validation-1|007 — Input Validation 1: Describing Good Input]]: `decode_body`, `validate_new_dish`, `validate_dish_changes` and `validate_list_query` in `mama_put_api/validation.py`, proved standalone in `check_door.py`, and no view using them yet. The routes still read bodies with `json.loads(request.body)` and trust what they find.

After this lesson you will be able to:

1. Check the body and the query string of every menu request at the door, answering 400 with every problem listed.
2. Hand the service only clean values — a real boolean filter, a trimmed name, a strict integer price.
3. Tell a validation problem (400) apart from a broken business rule (422), and say where each is decided.
4. Re-derive the pin: still 7.

## What checking a request means
<!-- bite: 9e1aaf09-1ec6-4c3c-b1fd-95844d18831b -->

The view passes raw bytes or raw query text to a door function and holds one of two things afterwards: a clean value it can trust for the rest of the request, or a `ValidationFailed` carrying every issue, which becomes a 400 and nothing reaches the service. Path parameters stay out of the door's work: `<int:dish_id>` already converted them, and a word where an id belongs matched no pattern at all.

## Think of it like this
<!-- bite: de87a3af-d79e-4a96-8c66-3d60beff9263 -->

Think of the helper at the counter again, now with a queue. Every order slip passes her hands before the kitchen sees it — reads, checks, sends on or sends back. A slip that never reaches her goes straight to the kitchen unchecked, and one helper checking only the lunch queue leaves dinner open.

Every view reading input is a queue at the same hatch. The door has to sit on all of them, or the one unwatched queue is the hole.

**Where the picture stops working.** The helper reads one slip at a time and can stop at the first problem. The door collects every issue in the request and answers once, because an API client fixing one problem per round trip is a client having a bad day.

## Where we stopped
<!-- bite: dd554744-03ce-4b9f-a065-4288b0175242 -->

The door exists and protects nothing. This request still stores a nameless dish (with the kitchen key the guard requires for writes):

```bash
curl -i -X POST http://127.0.0.1:8000/menu \
  -H "Content-Type: application/json" -H "X-Kitchen-Key: mama-kitchen" \
  -d '{"price_naira": "free", "available": "maybe", "id": 999}'
```

And `GET /menu?available=maybe` still lists everything at 200. By the end of the lesson the bad POST answers 400 naming all three body problems — missing name, text price, non-boolean available — the `id` is stripped without comment, and the maybe query answers the same 400 shape with its one issue located in the query.

## Step 1: every view through the door
<!-- bite: 84188bd7-d8b2-4b40-9c02-564e03da550b -->

Rewrite `menu/views.py`. The service call in each view is preceded by exactly one door call, and a `ValidationFailed` becomes the interim 400 answer in one small helper per view — three honest repetitions that Errors and Structured Responses 2 removes:

```python
from django.http import HttpResponse, JsonResponse
from mama_put_api.validation import (
    ValidationFailed,
    decode_body,
    validate_dish_changes,
    validate_list_query,
    validate_new_dish,
)
from mama_put_api.wiring import build_menu_service
from menu.services import DishNotFound

_service = build_menu_service()


def _bad_request(exc):
    return JsonResponse(
        {"error": "The request is not valid", "issues": exc.issues}, status=400
    )


def list_menu(request):
    if request.method == "GET":
        try:
            available = validate_list_query({"available": request.GET.get("available")})
        except ValidationFailed as exc:
            return _bad_request(exc)
        return JsonResponse(_service.list_menu(available), safe=False)
    if request.method == "POST":
        try:
            dish = _service.add_dish(validate_new_dish(decode_body(request.body)))
        except ValidationFailed as exc:
            return _bad_request(exc)
        response = JsonResponse(dish, status=201)
        response["Location"] = f"/menu/{dish['id']}"
        return response
    return JsonResponse({"detail": "Method not allowed"}, status=405)


def specials(request):
    if request.method != "GET":
        return JsonResponse({"detail": "Method not allowed"}, status=405)
    return JsonResponse(_service.specials(), safe=False)


def dish_detail(request, dish_id):
    try:
        if request.method == "GET":
            return JsonResponse(_service.get_dish(dish_id))
        if request.method == "PATCH":
            changes = validate_dish_changes(decode_body(request.body))
            return JsonResponse(_service.change_dish(dish_id, changes))
        if request.method == "DELETE":
            _service.remove_dish(dish_id)
            return HttpResponse(status=204)
    except DishNotFound:
        return JsonResponse({"detail": "Dish not found"}, status=404)
    except ValidationFailed as exc:
        return _bad_request(exc)
    return JsonResponse({"detail": "Method not allowed"}, status=405)
```

Read the POST view as the pattern: decode the bytes, describe them, and only then call the service — with the clean dict, never the raw one. Using the raw `json.loads` result after validating would throw away the trimming and the stripping, which is the whole point of the door.

Two decisions to notice. First, the old `_json_body` helper is gone: `decode_body` covers empty, malformed and non-object bodies as issues at the body, so a POST with no body at all now answers this same 400 instead of storing a dish of `None` fields. Second, in `dish_detail` the PATCH branch validates *before* the service looks the dish up, so a bad body to a missing dish answers 400, not 404. The door runs before the service states anything about the world; a malformed request is refused without the service ever being asked.

The service needs one signature change to accept the door's converted filter. In `menu/services.py`, `list_menu` takes the boolean-or-`None` the query door returns instead of comparing text itself:

```python
# menu/services.py — list_menu only; every other method unchanged
    def list_menu(self, available=None):
        dishes = self._repository.list_dishes()
        if available is True:
            return [dish for dish in dishes if dish["available"]]
        if available is False:
            return [dish for dish in dishes if not dish["available"]]
        return dishes
```

`specials` needs no door call: it reads no input. A view that reads nothing checks nothing — that is not a gap in the door, it is the door's scope stated correctly.

**Done when** the bad POST from "Where we stopped" answers 400 with the three issues and stores nothing, `?available=maybe` answers 400 with one query issue, and a keyed good POST still answers 201.

## Step 2: try every door
<!-- bite: 84c95811-409d-4dff-9b52-be52a9b6f223 -->

Restart the server and walk the family. Writes need the kitchen key, as they have since Middleware — the guard short-circuits before any view runs, so a keyless bad POST answers 401, never reaching the door. That ordering is correct and worth predicting before running it:

```bash
curl -s -X POST http://127.0.0.1:8000/menu \
  -H "Content-Type: application/json" -H "X-Kitchen-Key: mama-kitchen" \
  -d '{"price_naira": "free", "available": "maybe", "id": 999}'
# {"error": "The request is not valid", "issues": [
#   {"in": "body", "path": "name", "message": "name is required"},
#   {"in": "body", "path": "price_naira", "message": "price_naira must be a whole number"},
#   {"in": "body", "path": "available", "message": "available must be true or false"}]}

curl -s "http://127.0.0.1:8000/menu?available=maybe"
# {"error": "The request is not valid", "issues": [
#   {"in": "query", "path": "available", "message": "available must be true or false"}]}

curl -si -X POST http://127.0.0.1:8000/menu \
  -H "Content-Type: application/json" -H "X-Kitchen-Key: mama-kitchen" \
  -d '{"name": " Ofada rice ", "price_naira": 2000, "id": 999}'
# 201 ... Location: /menu/4 ... {"id": 4, "name": "Ofada rice", "price_naira": 2000, "available": true}
```

400, every problem listed, and nothing reached the service. (The interim body shape — `error` plus `issues` — is replaced by the problem shape in Errors and Structured Responses 2; the issue list inside it does not change.)

**Done when** all three answers above match, a following `GET /menu` shows no dish created by the refused POST, and a keyless bad POST answers 401 from the guard rather than 400 from the door.

## Validation is not business rules
<!-- bite: 1d65b004-941f-48aa-a6fb-444f6c3347cb -->

Now the line the whole subject keeps. Validation asks: *is this a sensible request?* Is the quantity a whole number? Is the dish id there? Anyone can answer by looking at the request alone. Business rules ask: *can we do this, right now?* Is the dish available? Is 25 plates over Mama's limit of 20? Answering needs knowledge of the business, and soon the database.

The quantity limit is the cleanest example, and it is deliberately *not* in any door function. A place-order body gets a door of its own in Data with PostgreSQL 3 — `dish_id` and `quantity` as strict positive integers — while "at most 20 plates" stays in the orders service that Errors and Structured Responses 1 builds next. Three reasons, stated once. The rule changes for business reasons: when Mama says "for owambe season, 50 plates", that is one line in the service, not a hunt through door functions. The rule must hold however an order arrives — a later GraphQL resolver or background job calling the same service skips the door entirely and must still be refused. And the answers differ, which is the point clients branch on:

| Problem | Example | Status |
|---|---|---|
| Malformed input | `quantity: "two"`, `?available=maybe`, a boolean price | 400 Bad Request |
| Breaks a business rule | 25 plates, a finished dish | 422 Unprocessable Content |
| Thing does not exist | dish 999 | 404 Not Found |

A client reading 400 knows its code sent garbage and fixes the code. A client reading 422 knows the request was fine and the answer is no, and shows the user why. No menu route can answer 422 yet — the menu has no business rule beyond existence — and this lesson pins the line now so the errors lessons build to it, rather than discovering it at the orders service.

## Seeing which status
<!-- bite: c79b103e-eb0e-47d6-88b7-1e919305cd5c -->

The picture is the order the code checks things in: door first, service second, existence wherever the service asks.

![Choosing the status in the order Mama Put checks: malformed input fails at the validation door with 400, a well-formed request that breaks a business rule like more than 20 plates or a finished dish is refused by the service with 422, and a thing that does not exist is 404; the client fixes its code on 400 and shows the user why on 422](../../../images/django2-status-choice.svg)

## Counting again: wiring changes no pair
<!-- bite: 20b9a8f6-f37a-4e66-a063-8ae76de4fb5c -->

$\text{new pairs} = 0$ (door calls inside existing views answer no new (method, path) pair). $\text{public} = 7 + 0$ (put the values in). $\text{pin} = 7 + 0 + 0$ (put the values in). $\text{pin} = 7$ (add).

**Answer: 7, unchanged — 7 public + 0 login + 0 permission.** Answers changed (400s where 201s and silent fall-throughs were); pairs did not. Errors 1 and 2 re-derive 7 again while changing shapes.

## Worked example 1: the bad POST, caught at the door
<!-- bite: 618f1ec3-475e-4bfb-9739-5cda701f4747 -->

**What we know.** The request from "Where we stopped", now through the rewired views, carrying the kitchen key. **What we want.** The status, the body, and whether the service ran.

1. The middleware guard runs first: a write to `/menu` *with* the key passes on. (Without the key the answer would be its 401 and none of what follows happens.)
2. The resolver matches `menu`; `list_menu` sees `POST` and calls `decode_body`, which parses the JSON object fine.
3. `validate_new_dish` collects three issues — name required, price not a whole number, available not a boolean — and raises one `ValidationFailed`. The `"id": 999` is stripped along the way.
4. The view's `except ValidationFailed` returns `_bad_request`: status **400**, the interim body with all three issues.
5. `_service.add_dish` was never called. A following `GET /menu` shows no new dish, and no id was consumed.

**Answer: 400 with three issues, service untouched, tray unchanged.** The same request in Routing's shape stored a dish at 201. The difference is one door call and one except clause — the whole lesson in one request.

## Worked example 2: classifying three requests
<!-- bite: efaa4e73-ee8a-48bf-a175-64c0ecc45f61 -->

**What we know.** Three requests against the rewired app, and the status line from the table above. **What we want.** Each status, and which layer decided it.

1. `POST /menu` with `{"dish_id": 1, "quantity": "two"}`-shaped garbage — here, `{"name": "X", "price_naira": true}`: the request is malformed on its face. The door refuses it. **400, decided by the door.**
2. `GET /menu?available=maybe`: the query text cannot be honestly read as a boolean. Malformed again, located in the query. **400, decided by the door.**
3. `GET /menu/99`: a perfectly formed request for a dish that does not exist. No door function can know that; the service asks the repository, gets `None`, raises `DishNotFound`, and the view answers. **404, decided by the service-and-view, shaped by the view.**

**Answer: 400, 400, 404 — and the layer that decided each is the lesson.** A fourth case is pinned for later: a well-formed order for 25 plates passes every door function and is refused by the orders service as a business rule — **422**, shaped by the errors lessons. Malformed is the door's word; refused-on-purpose is the service's.

## The Python in this lesson
<!-- bite: f6e8b63d-d6d8-4ce8-98c9-2acb61ca297c -->

1. **`validate_new_dish(decode_body(request.body))`**: Two door calls in one expression — bytes to a dict, dict to a clean dict. The service call sits after both, so it can only ever receive the clean half.
2. **`except ValidationFailed as exc: return _bad_request(exc)`**: The interim shape lives in one three-line helper, repeated per view. Errors and Structured Responses 2 deletes the repetitions when one handler owns every failure.
3. **`request.GET.get("available")` handed to the query door**: The view reads raw text; the door decides what the text means. Reading is the view's job, meaning is the door's — the same split Structuring drew between views and services.
4. **`available is True` / `is False` in the service**: Identity against the booleans the door produced. The service no longer compares text at all, so `maybe` cannot fall through inside it.
5. **Validating PATCH before looking up the dish**: The door runs before the service states anything about the world, so a malformed patch to a missing dish answers 400. Existence is the service's question and comes second.

## Common pitfalls
<!-- bite: 5f511cc7-0092-4cf5-aa4d-0fcbcab30761 -->

1. **Validating, then reading the raw body anyway.** `data.get("name")` after the door call throws away the trim and hands the service the unvalidated value. The clean dict is the only dict downstream.
2. **Putting the 20-plate limit in a door function.** The limit is a business rule: it changes by season, and it must hold for callers that never pass the door. Doors check shape; services check rules.
3. **Answering 400 from inside the service.** A service that knows status codes is a service that cannot be tested with a fake, per 006. Services raise; views and handlers translate.
4. **Forgetting one view.** A new or missed route that reads input without a door call is an open queue at the hatch. `specials` is the only menu view exempt, because it reads nothing.
5. **Expecting the guard's refusal to reach the door.** A keyless bad POST answers 401 from middleware before the view runs. If it answers 400, the guard order — not the door — is broken.
6. **Letting an empty POST body become `{}` again.** `decode_body` refuses empty bytes as an issue at the body. An empty body that "succeeds" recreates Routing's nameless dish.

## Check your understanding
<!-- bite: 43399d17-28a8-428f-9d15-ea9f3b70cab6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="405fdb41" -->
   A keyed POST `/menu` sends `{"price_naira": "free", "available": "maybe", "id": 999}`. What answers, and what ran?

   - [x] A 400 listing missing name, text price and non-boolean available; the service never ran and nothing was stored
   - [ ] A 201 storing the dish, because unknown and wrong fields are stripped
   - [ ] A 400 listing only the first problem, name, as the cheapest refusal
   - [ ] A 422, because the dish description could not be processed

   <details><summary>Answer</summary>

   The door collects all three issues and raises once; the view answers 400 and `add_dish` is never called. Worked example 1 traces the request step by step.

   </details>

2. <!-- q: mcq id="dd596cf4" -->
   Which layer decides a 422, and which decides a 400?

   - [x] 400 at the door for malformed input; 422 in the service for a well-formed request that breaks a business rule
   - [ ] Both at the door, because the door knows every rule once the schemas are complete
   - [ ] 400 in the service and 422 at the door, because Django answers unprocessable content first
   - [ ] Either layer, as long as the JSON body shape matches the errors lessons

   <details><summary>Answer</summary>

   Malformed is decidable from the request alone, so the door decides 400. "At most 20 plates" needs the business (and soon the database), so the service decides it and the answer is 422. Worked example 2 classifies all three layers.

   </details>

3. <!-- q: exact id="21240ce2" answer="7" -->
   Every view now checks input at the door, answering 400s where 201s were. No pair was added, removed or re-gated. The pin was 7 public, 0 login, 0 permission. What is it now?

   <details><summary>Answer</summary>

   7. Answers changed; pairs did not: 7 + 0 + 0 = 7.

   </details>

4. <!-- q: gap id="e391ed34" answers="service" -->
   The "at most 20 plates" rule lives in the orders ___, not in any door function, because it changes for business reasons and must hold for callers that skip the door.

   <details><summary>Answer</summary>

   The service. Doors check shape from the request alone; the plate limit needs the business, changes by season, and must bind every caller — a resolver or a job calling the service directly included.

   </details>

5. <!-- q: open id="44b79555" -->
   A keyless POST with a malformed body answers 401, while the same body with the kitchen key answers 400. Why is that ordering correct?

   <details><summary>Answer</summary>

   The kitchen guard is middleware outside the view: without the key it short-circuits before routing to any view, so the door never runs. Refusing unauthenticated writes before inspecting their bodies is the hatch doing its job first. With the key, the request reaches the view and the door's 400 is the first refusal that applies.

   </details>

6. <!-- q: open id="0fde337c" -->
   Why does `specials` have no door call, and what would change that?

   <details><summary>Answer</summary>

   `specials` reads no input — no body, no query it interprets — so there is nothing to check. The moment it accepts a parameter (a max price, a count), that parameter goes through a door function first. The exemption follows from reading nothing, not from the view's name.

   </details>

## Check your understanding: worked problems
<!-- bite: 43e6c3c0-528d-478f-93de-864b594b5860 -->

Work each one before you open the answer.

1. <!-- q: exact id="51b2d166" answer="3" -->
   The keyed bad POST of worked example 1 is sent. How many issues does the 400 carry, counting only the three described fields?

   <details><summary>Answer</summary>

   3. Missing name, text price, non-boolean available. The `id: 999` is stripped and does not count as an issue.

   </details>

2. <!-- q: exact id="bf8a426e" answer="0" -->
   After that refused POST, how many dishes did `_service.add_dish` store?

   <details><summary>Answer</summary>

   0. The `ValidationFailed` is raised before the service call in the same expression, so the view answers 400 and the service never runs. A following GET shows the tray unchanged.

   </details>

3. <!-- q: exact id="9bea013b" answer="400" -->
   `GET /menu?available=maybe` arrives at the rewired view. What status answers it?

   <details><summary>Answer</summary>

   400. The query door refuses `maybe` as an unconvertible boolean, located in the query — the Routing fall-through, closed.

   </details>

4. <!-- q: exact id="acb42887" answer="422" -->
   A well-formed order request asks for 25 plates of an available dish. The door passes it and the orders service refuses it as over the house limit. What status is pinned for that refusal?

   <details><summary>Answer</summary>

   422. The request is well-formed but breaks a business rule, so the service refuses it: 422, not the door's 400. The errors lessons give that refusal its problem shape.

   </details>

## Practice — independent task
<!-- bite: 0d27f229-9778-44c3-9646-df0d38a1565e -->

Break the door on purpose, in a scratch copy of the views, and watch each hole:

1. In a copy of `list_menu`'s POST branch, call the service with the raw decoded dict instead of the clean one. POST the bad body from worked example 1 and record what gets stored; restore.
2. Remove the `validate_dish_changes` call from the PATCH branch. PATCH a dish with `{"price_naira": "free"}` and record the stored value; restore.
3. Send the keyless bad POST and confirm the 401-before-400 ordering with your own eyes.

**Done when** you have seen both unchecked paths store garbage, the restored views answer the three-issue 400 again, and your notes name which single line in each view was load-bearing.

## Tradeoffs, limits and extensions
<!-- bite: 03bb9eca-1ada-48d2-bba0-173c57303035 -->

Wiring the door into every view buys one rule — raw request data is never read twice — at an interim cost stated in the code: three views each carry the same six-line try/except, and the 400 body is a temporary shape (`error` plus `issues`) that the errors lessons replace. That repetition is deliberate scaffolding, not a pattern to keep: Errors and Structured Responses 2 deletes it when one handler owns every failure, and a view added before then copy-pastes it honestly.

The limits are the door's own. It describes flat bodies and one query key; nested objects, lists of items and repeated query keys need new describe functions, argued when a feature needs them. And the door cannot know the world: a well-formed dish id for a dish that does not exist passes the door and fails in the service at 404 — correctly, because existence is not shape.

## Your project so far
<!-- bite: 79d599bb-8ef7-4001-8f48-36b0976138bf -->

```text
mama-put-api/
├── .venv/                  ← the project's Python environment (never commit)
├── manage.py               ← python manage.py runserver / startapp
├── check_door.py           ← throwaway scratch proof (delete it)
├── tests/
│   └── test_menu_service.py← 006's fake test, unchanged
└── mama_put_api/           ← the project package
    ├── settings.py         ← MIDDLEWARE (ours on top) + INSTALLED_APPS includes "menu"
    ├── middleware.py       ← RequestId + KitchenOnly (placeholder guard)
    ├── validation.py       ← the door: decode_body + menu doors (from 007)
    ├── wiring.py           ← build_menu_service, the composition root
    ├── urls.py             ← open_shop + include("menu.urls") + handler404
    └── wsgi.py             ← untouched
menu/                       ← the app, at the project root
    ├── urls.py             ← specials, item, collection patterns
    ├── views.py            ← REWRITTEN: every input through the door, interim 400s
    ├── services.py         ← list_menu now takes bool-or-None; DishNotFound still raised
    └── repositories.py     ← InMemoryMenuRepository over SEED_DISHES
```

Pin unchanged: 7 operations, 7 public + 0 login + 0 permission. Every request is checked; every answer's shape is still view-local. One shape for all of them is the errors lessons' work.

## Before moving on
<!-- bite: 8b49d833-0e23-41db-ae57-c2dc7f17fd80 -->

**Done when** the bad POST answers the three-issue 400 with nothing stored, `?available=maybe` answers 400 in the query, the good POST still answers 201 with `id` stripped, and you can classify malformed, business-rule and missing cases by layer and status without looking.

**Next:** [[backend/frameworks/django/02-the-core-backend/009-errors-1|009 — Errors and Structured Responses 1: One Shape, in Business Words]]. One envelope for success, problem details for failure, and services that raise business-worded errors instead of returning reasons.

## Related
<!-- bite: f78751ca-c8f1-45d2-8c5a-45c6f1f474cd -->

- [[backend/frameworks/django/02-the-core-backend/007-validation-1|Previous: Input Validation 1]]
- [[backend/frameworks/flask/02-the-core-backend/008-validation-2|Input Validation 2 in Flask]] — the same helper-and-line shape over pydantic models
- [[backend/frameworks/spring-boot/02-the-core-backend/009-validation-2|Input Validation 2 in Spring Boot]] — handlers per exception where Django has views raising
- [[backend/04-structuring-a-backend/01-layers-1/index|Layers: Controllers, Services, Repositories]] — the door as the edge layer

## About this lesson
<!-- bite: 6798b77c-1944-4c26-a73b-b68eedf688d4 -->

- **Not run yet:** written from the stub on 2026-12-15, with Django absent on the authoring machine, so the rewired views' HTTP answers (the three-issue 400, the query 400, the stripped-id 201, the keyless 401) are written-not-run and queued on LIVE 171. The view, door and service logic printed here was compiled and exercised against hand-written fake `django.http` stubs in scratch while writing (bad POST refused with three issues and nothing stored, `maybe` query refused, good POST storing the trimmed dish at the next id), and the interim-400 shape is asserted by `scripts/diagrams/django_batch2.py`. The `available is True` service signature is the only service change; `DishNotFound` still exists until Errors 1.
- **Level:** Beginner → Intermediate. Part of [[backend/frameworks/django/index|Django]], part 2 of 2 on input validation. Covers one door call per view, the interim 400 that lists every problem, the converted query filter, and the pinned line between validation (400), business rules (422) and missing things (404) — with the pin re-derived unchanged at 7. Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order.
