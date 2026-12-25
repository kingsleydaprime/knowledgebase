---
id: 664842d0-6bf6-4eac-b1c9-7c996bf61940
---

# Errors and Structured Responses 1: One Shape, in Business Words

**Structured responses means every answer — success or failure — leaves in one chosen shape, and failures are described in business words by the layer that understands them.**

## Before you start
<!-- bite: f53edc01-0a8a-4ab3-94e2-d554c2f91322 -->

You should have the checked-every-request app from [[backend/frameworks/django/02-the-core-backend/008-validation-2|008 — Input Validation 2: Checking Every Request]]: every input through the door, an interim 400 of `error` plus `issues`, bare lists and `{"detail": ...}` answers elsewhere, `DishNotFound` raised by the service and caught in the views, and no orders feature at all. Pin at 7.

After this lesson you will be able to:

1. Wrap every success in the `{ data, meta }` envelope, with `{ data }` alone where there is nothing to count.
2. Describe every failure as problem details — type, title, status, detail, code, requestId — with an `errors` list on a 400.
3. Raise business-worded error *kinds* from services that know no status codes, letting one handler translate later.
4. Re-derive the pin: still 7.

## What structured responses are
<!-- bite: ed3c1553-7280-4471-bde6-277c877a148f -->

A structured response is an answer whose shape is fixed before any particular answer exists. Successes always carry their payload in the same place, under `data`, with shared extras like a count beside it under `meta`. Failures always carry the same problem fields, whatever went wrong: a link naming the kind of problem, a short title, the status repeated in the body, a human detail for this case, a short machine code, and the request id that ties the answer to a log line. Services speak in *kinds* — invalid, not found, rule broken — and only HTTP code ever turns a kind into a status number.

## Think of it like this
<!-- bite: e69a914c-a196-4c5e-8f48-20806bb287ba -->

Think of takeaway packaging at a busy stand. Every plate leaves in the same kind of pack: food in the middle, a label on the outside saying what it is and whose order it is. A refused order leaves in the matching pack for refusals: what was asked for, why it cannot be made, and a slip number to query at the counter. Nobody at the serving hatch invents a new pack per customer.

**Where the picture stops working.** Cardboard cannot enforce itself. The pack here is a convention held by the code: a view that forgets the envelope or a service that invents a status code breaks it silently. One shape is a discipline, and the handler in the next lesson is what enforces it in one place.

## Where we stopped
<!-- bite: 034a511b-84bf-4d80-b48f-8a78bcd7c9e0 -->

Three answers, three shapes, all from the same small API:

```bash
curl -s http://127.0.0.1:8000/menu/2
# {"id": 2, "name": "Beans and plantain", "price_naira": 1200, "available": true}

curl -s http://127.0.0.1:8000/menu/99
# {"detail": "Dish not found"}

curl -s -X POST http://127.0.0.1:8000/menu -H "X-Kitchen-Key: mama-kitchen" \
  -H "Content-Type: application/json" -d '{"price_naira": "free"}'
# {"error": "The request is not valid", "issues": [...]}
```

A client must learn three reading rules for one API, and a fourth is already queued: there is no orders service, so the first business refusal this API needs — ordering 25 plates, or a finished dish — has no home and no shape. Both holes close here: the shapes get chosen and written into the views, and services start raising kinds. The one handler that turns kinds into problem answers arrives in Errors and Structured Responses 2.

## Terms used in structured responses
<!-- bite: 5e4967b8-fa3a-4080-af31-63b269dbeade -->

1. **Envelope**: The envelope is the fixed outer shape around every success: `{ "data": ... }`, with `"meta"` beside `data` on lists. The payload always sits in the same place.
2. **Problem details**: Problem details is the standard shape for errors (RFC 9457): `type`, `title`, `status`, `detail`, plus this API's `code` and `requestId` extras, and its own content type, `application/problem+json`. Clients and tools already know how to read it.
3. **Kind**: A kind is a business category of failure — `invalid`, `not_found`, `conflict`, `rule_broken` and friends. A service raises a kind; only HTTP code translates it into a status.
4. **Code**: The code is the short machine word inside a problem body, like `dish-unavailable`, that a client checks with `if problem["code"] == "dish-unavailable"`. Two failures can share a status and differ by code.
5. **Operational error**: An operational error is an expected failure — bad input, a missing dish, a finished pot. It is told to the client clearly, in the problem shape.
6. **Programmer error**: A programmer error is a bug — a typo, a `None` nobody checked, a database down. The client gets a plain 500 and a request id; the full detail stays in the log, and no stack trace ever reaches the client.

## Step 1: choose the shapes
<!-- bite: c1d2d39f-7cbd-469d-8a60-e328f07003f1 -->

**Success** always looks like this, for one dish:

```json
{ "data": { "id": 1, "name": "Jollof rice", "price_naira": 1500, "available": true } }
```

Lists add the count beside the data, where pagination extras will live in the listing lessons:

```json
{ "data": [ { "id": 1, "...": "..." } ], "meta": { "count": 2 } }
```

**Errors** follow problem details:

```json
{
  "type": "https://mamaput.example/problems/dish-unavailable",
  "title": "Dish unavailable",
  "status": 422,
  "detail": "Suya is finished for today.",
  "code": "dish-unavailable",
  "requestId": "6f1c2e3a0b4d4c8e9a7f2d5e6b8c1a90"
}
```

1. `type` is a link naming the kind of problem. It need not resolve today; it can carry documentation later.
2. `title` is short and identical for every problem of that kind.
3. `status` repeats the HTTP status so the body makes sense alone, in a log line for instance.
4. `detail` is the human explanation for this case.
5. `code` is our extra field and the word clients branch on.
6. `requestId` is our other extra, tying the answer to logs. The next lesson mints it on the way in; the shape is chosen now so nothing changes then.

A 400 validation problem adds an `errors` field carrying the issue list from Input Validation 2 — the same list, untouched, inside the problem shape.

Is an envelope the only right way? No. Many good APIs send bare objects on success and a standard shape only for errors. The envelope is chosen because `data` is one fixed place a client always looks, and `meta` is the room pagination will need. Whichever shape a subject chooses, the rule is the same: **choose once, and never mix**.

![One shape for every answer: success is data with meta beside it on lists, and every error is a problem details object with type, title, status, detail, code and requestId, plus an errors list on a 400; the client checks the status first, then reads data on success or problem code on failure](../../../images/django2-two-shapes.svg)

## Step 2: one error class, in business words
<!-- bite: 3182011a-4355-4c50-98e2-009027e7bfb4 -->

Create `mama_put_api/errors.py`, in the project package beside the door, because both features will raise these:

```python
from typing import Literal

ErrorKind = Literal[
    "invalid",             # the request is malformed
    "unauthenticated",     # we do not know who you are
    "forbidden",           # we know who you are, and the answer is no
    "not_found",           # the thing does not exist
    "conflict",            # it clashes with the current state
    "rule_broken",         # it breaks a business rule
    "method_not_allowed",  # the path offers no such method
]


class AppError(Exception):
    def __init__(self, kind: ErrorKind, code: str, message: str, details=None):
        super().__init__(message)
        self.kind = kind
        self.code = code
        self.message = message
        self.details = details


def not_found(what: str, item_id) -> AppError:
    return AppError("not_found", f"{what.lower()}-not-found", f"{what} {item_id} was not found.")


def rule_broken(code: str, message: str) -> AppError:
    return AppError("rule_broken", code, message)


def conflict(code: str, message: str) -> AppError:
    return AppError("conflict", code, message)
```

Notice what is missing: **status codes**. A service raising `rule_broken("dish-unavailable", ...)` speaks business language and has no idea that means 422 over HTTP. Django *has* furnished exception types of its own — `django.core.exceptions.ValidationError`, `ObjectDoesNotExist`, `PermissionDenied` — and Django-honest code reaches for them at Django-shaped boundaries. The subject's services cross no such boundary: they are plain Python over a repository interface, tested with fakes in 006, and a Django exception type in a service would weld the rule layer to the framework. The translation to HTTP happens once, at the handler, in the next lesson.

`ValidationFailed` becomes one more kind of `AppError` — an edit at the top of `mama_put_api/validation.py`:

```python
# mama_put_api/validation.py (top of the module; everything below unchanged)
import json

from mama_put_api.errors import AppError

NAME_MAX = 80
PRICE_MAX = 100_000


class ValidationFailed(AppError):
    def __init__(self, issues):
        super().__init__("invalid", "invalid-request", "The request is not valid", details=issues)
        self.issues = issues
```

A `ValidationFailed` *is* an `AppError`, so the handler in the next lesson needs no special case for it: kind `invalid` becomes status 400 and `details` becomes the problem's `errors` field. Until that handler exists, the views' existing `except ValidationFailed` clauses still catch it by its narrower class and answer the interim 400 — the door's answers do not regress in this lesson.

## Step 3: services throw kinds, and orders arrives
<!-- bite: b226ca5e-c167-4ce1-9f50-1f799b1a0423 -->

`DishNotFound` goes away. In `menu/services.py`, the exception class is deleted, the import changes, and `get_dish` raises the business word instead:

```python
# menu/services.py — the changed parts; every other method unchanged
from mama_put_api.errors import not_found


class MenuService:
    # ... __init__ and list_menu as they stand ...

    def get_dish(self, dish_id):
        dish = self._repository.get_dish(dish_id)
        if dish is None:
            raise not_found("Dish", dish_id)
        return dish
```

The orders feature arrives now, as service and repository only — `startapp` makes the folder the way Structuring made `menu`, `"orders"` joins `INSTALLED_APPS`, and neither `urls.py` nor views exist yet:

```bash
python manage.py startapp orders
```

Add `"orders"` to `INSTALLED_APPS` in settings, beside `"menu"`. Create `orders/repositories.py`:

```python
class InMemoryOrdersRepository:
    def __init__(self):
        self._orders = []
        self._next_id = 1

    def create(self, dish_id, quantity, total_naira):
        order = {
            "id": self._next_id,
            "dish_id": dish_id,
            "quantity": quantity,
            "total_naira": total_naira,
            "status": "pending",
        }
        self._next_id += 1
        self._orders.append(order)
        return dict(order)

    def find_by_id(self, order_id):
        for order in self._orders:
            if order["id"] == order_id:
                return dict(order)
        return None

    def list_all(self):
        return [dict(order) for order in self._orders]
```

And `orders/services.py`, where the business rules live and throw kinds:

```python
from mama_put_api.errors import not_found, rule_broken

MAX_PLATES = 20


class OrdersService:
    def __init__(self, orders_repository, menu_service):
        self._orders_repository = orders_repository
        self._menu_service = menu_service

    def place(self, dish_id, quantity):
        if quantity > MAX_PLATES:
            raise rule_broken("too-many-plates", "You can order at most 20 plates at once.")
        dish = self._menu_service.get_dish(dish_id)
        if not dish["available"]:
            raise rule_broken("dish-unavailable", f"{dish['name']} is finished for today.")
        return self._orders_repository.create(
            dish_id=dish_id,
            quantity=quantity,
            total_naira=dish["price_naira"] * quantity,
        )

    def get(self, order_id):
        order = self._orders_repository.find_by_id(order_id)
        if order is None:
            raise not_found("Order", order_id)
        return order
```

`place` now promises an order dict, full stop; anything else is a raise in business words. No `(None, reason)` tuple for a caller to unpack wrongly, no status anywhere. The composition root gains the second builder in `mama_put_api/wiring.py`:

```python
from orders.repositories import InMemoryOrdersRepository
from orders.services import OrdersService


def build_orders_service(menu_service, repository=None):
    if repository is None:
        repository = InMemoryOrdersRepository()
    return OrdersService(repository, menu_service)
```

The menu views take the envelope now (success only — failures are the next lesson's handler):

```python
# menu/views.py — the success shapes; door calls and interim 400s as they stand
def list_menu(request):
    if request.method == "GET":
        try:
            available = validate_list_query({"available": request.GET.get("available")})
        except ValidationFailed as exc:
            return _bad_request(exc)
        dishes = _service.list_menu(available)
        return JsonResponse({"data": dishes, "meta": {"count": len(dishes)}})
    if request.method == "POST":
        try:
            dish = _service.add_dish(validate_new_dish(decode_body(request.body)))
        except ValidationFailed as exc:
            return _bad_request(exc)
        response = JsonResponse({"data": dish}, status=201)
        response["Location"] = f"/menu/{dish['id']}"
        return response
    return JsonResponse({"detail": "Method not allowed"}, status=405)


def specials(request):
    if request.method != "GET":
        return JsonResponse({"detail": "Method not allowed"}, status=405)
    dishes = _service.specials()
    return JsonResponse({"data": dishes, "meta": {"count": len(dishes)}})


def dish_detail(request, dish_id):
    try:
        if request.method == "GET":
            return JsonResponse({"data": _service.get_dish(dish_id)})
        if request.method == "PATCH":
            changes = validate_dish_changes(decode_body(request.body))
            return JsonResponse({"data": _service.change_dish(dish_id, changes)})
        if request.method == "DELETE":
            _service.remove_dish(dish_id)
            return HttpResponse(status=204)
    except ValidationFailed as exc:
        return _bad_request(exc)
    return JsonResponse({"detail": "Method not allowed"}, status=405)
```

Honest interim state, stated plainly: `dish_detail` no longer catches a not-found error, because the service now raises `AppError` and no handler owns it yet. `GET /menu/99` answers Django's default 500 page until Errors and Structured Responses 2. A working answer regresses for exactly one lesson — the known cost of splitting the change, and the reason that lesson is next.

**Done when** `GET /menu` answers the envelope with `meta.count`, a good POST answers `{"data": ...}` at 201, no service file imports a status code or a Django exception type, and the orders service exists with no route.

## Counting again: shapes are not pairs
<!-- bite: bc5d2d83-ef63-4900-a9ca-961442a160fd -->

$\text{new pairs} = 0$ (envelopes, kinds and a service with no route answer no pair). $\text{public} = 7 + 0$ (put the values in). $\text{pin} = 7 + 0 + 0$ (put the values in). $\text{pin} = 7$ (add).

**Answer: 7, unchanged — 7 public + 0 login + 0 permission.** The `orders` app existing changes no count: an app is code, and only a pattern in a URLconf answering a method is a pair.

## Worked example 1: three refusals, three kinds
<!-- bite: e5feeb17-9349-4258-8600-e9c712058d1f -->

**What we know.** `OrdersService.place(dish_id, quantity)` over the in-memory menu (dish 1 available at 1500, dish 3 Suya unavailable), menu service shared. **What we want.** The kind and code each refusal raises, and what status the next lesson will pin to it.

1. `place(1, 25)`: quantity 25 exceeds `MAX_PLATES` 20 before any lookup. Raises `rule_broken("too-many-plates", ...)` — kind `rule_broken`, code `too-many-plates`. Pinned status: **422**.
2. `place(99, 1)`: the menu service is asked first and raises `not_found("Dish", 99)` itself; the orders service never catches it. Kind `not_found`, code `dish-not-found`. Pinned status: **404**.
3. `place(3, 1)`: dish 3 exists, `available` is false. Raises `rule_broken("dish-unavailable", "Suya is finished for today.")`. Kind `rule_broken`, code `dish-unavailable`. Pinned status: **422**.

**Answer: two 422s with different codes, one 404 — and the service that raised each never named a status.** The status table the next lesson implements is: `invalid` 400, `unauthenticated` 401, `forbidden` 403, `not_found` 404, `conflict` 409, `rule_broken` 422, `method_not_allowed` 405.

## Worked example 2: which answers gain meta
<!-- bite: 5f00b674-2e38-4a56-894d-cffe20e87d50 -->

**What we know.** The enveloped views, a tray of three dishes. **What we want.** The exact body shape for a list, a specials list, one dish, a creation and a deletion.

1. `GET /menu`: a list, plus how many. `{"data": [...3 dishes...], "meta": {"count": 3}}`.
2. `GET /menu/specials`: a list again (two available). `{"data": [...2...], "meta": {"count": 2}}`.
3. `GET /menu/2`: one dish, nothing to count. `{"data": {"id": 2, ...}}` — no `meta` key at all.
4. `POST /menu` (valid): one created dish at **201** with `Location`. `{"data": {"id": 4, ...}}`.
5. `DELETE /menu/2`: success with nothing to say. **204, empty body** — the envelope wraps payloads, and there is no payload. An empty `data` invented for symmetry would be a lie about what happened.

**Answer: meta appears exactly where a count exists, and 204 stays bodyless.** The root `GET /` answer (`{"message": ...}`) still wears its old shape; it joins the envelope in the next lesson with the handler.

## The Python in this lesson
<!-- bite: fa6768ec-ee04-4eb7-a3c9-0268071b338c -->

1. **`ErrorKind = Literal["invalid", ...]`**: A type alias of exact strings. A typo like `"notfound"` is a type error at writing time, not a silent new kind at runtime.
2. **`class AppError(Exception)` carrying `kind`, `code`, `message`, `details`**: Structured fields beside the message, so a handler reads attributes instead of parsing strings back apart.
3. **`f"{what.lower()}-not-found"`**: One f-string spells every not-found code the same way: `not_found("Dish", 9)` and `not_found("Order", 9)` differ only in the prefix.
4. **`class ValidationFailed(AppError)`**: A subclass is an `AppError`, so one handler catches door failures and business failures alike, while the views' narrower `except ValidationFailed` keeps working until the handler replaces it.
5. **`{"data": dishes, "meta": {"count": len(dishes)}}`**: Ordinary dicts all the way down. `JsonResponse` needs no `safe=False` now because the top level is a dict again — the envelope quietly retires that flag.

## Common pitfalls
<!-- bite: 41f65024-615a-482a-a7bc-d00ee97ca247 -->

1. **Putting a status code in a service.** The moment `services.py` mentions 404 or 422, the fake test from 006 needs HTTP to run. Services raise kinds; the handler owns numbers.
2. **Raising Django's `ObjectDoesNotExist` from a service.** It welds the rule layer to the framework and forces every fake test to configure settings. Django exceptions belong at Django boundaries; the repository and handler are those boundaries.
3. **Catching `AppError` in every view "temporarily".** Interim per-view catches are how temporary shapes become permanent. This lesson's views catch only the door failure; the business kinds fly to one handler next lesson.
4. **Adding `meta` everywhere for symmetry.** One dish has nothing to count. `meta` appears on lists, and an invented count on item answers teaches clients to distrust the field.
5. **Giving 204 an envelope.** A deletion succeeded and there is nothing to serialise. `HttpResponse(status=204)` stays empty on purpose.
6. **Branching clients on `detail` prose.** Clients branch on `code`. The detail sentence can be reworded freely; the code is the contract.

## Check your understanding
<!-- bite: ac20e58f-801f-4230-ba9d-ac4e2bf8d763 -->

Try each one before you open the answer.

1. <!-- q: mcq id="dda6e35a" -->
   `OrdersService.place(1, 25)` raises. What does the raised error carry, and what does it deliberately not carry?

   - [x] Kind `rule_broken`, code `too-many-plates` — and no status code, because only HTTP code translates kinds into statuses
   - [ ] Status 422 directly, because the service knows the house limit
   - [ ] A `(None, "too-many-plates")` tuple the caller must unpack
   - [ ] Django's `PermissionDenied`, because the order was refused

   <details><summary>Answer</summary>

   The service raises business words only. Status 422 is pinned for `rule_broken` and applied by the handler in Errors and Structured Responses 2. Worked example 1 traces all three refusals.

   </details>

2. <!-- q: mcq id="0477f807" -->
   `GET /menu/2` and `GET /menu` answer after the envelope change. What differs?

   - [x] One dish answers `{"data": {...}}` with no `meta`; the list answers `{"data": [...], "meta": {"count": 3}}`
   - [ ] Both answer bare payloads, because the envelope is only for errors
   - [ ] Both carry `meta.count`, because symmetry is the point of an envelope
   - [ ] The item answers at 201 with a `Location` header

   <details><summary>Answer</summary>

   `meta` holds shared extras that exist only on lists — a count today, paging later. Worked example 2 walks all five menu answers.

   </details>

3. <!-- q: exact id="a2601d6c" answer="422" -->
   A service raises kind `rule_broken` with code `dish-unavailable`. Under the pinned kind-to-status table, what status will the handler give it?

   <details><summary>Answer</summary>

   422. `rule_broken` maps to 422 Unprocessable Content wherever the kind appears; the code distinguishes this case from `too-many-plates`.

   </details>

4. <!-- q: gap id="dcc9a561" answers="code" -->
   A client that wants to show "finished for today" branches on the problem's ___ field, never on the `detail` sentence.

   <details><summary>Answer</summary>

   `code`. Detail prose is human wording and may be reworded at any time; the short machine code — `dish-unavailable` — is the stable word clients check.

   </details>

5. <!-- q: open id="39544dc8" -->
   Why does `ValidationFailed` becoming an `AppError` subclass matter for the next lesson?

   <details><summary>Answer</summary>

   One handler registered for `AppError` then catches door failures and business failures through the same door: kind `invalid` becomes 400 and its `details` become the problem's `errors`. No special case for validation is needed anywhere in the handler.

   </details>

6. <!-- q: open id="09f8498e" -->
   `GET /menu/99` answers Django's default 500 page after Step 3. Why is that the honest interim state rather than a bug to hide?

   <details><summary>Answer</summary>

   The service now raises `AppError` and no handler owns it until Errors and Structured Responses 2, so Django's default handling answers. The regression is stated in the lesson, bounded to exactly one lesson, and fixed at that lesson's handler — hiding it with a temporary per-view catch would entrench the interim shape.

   </details>

## Check your understanding: worked problems
<!-- bite: 47d3e50c-50eb-4b5e-bae5-e9c712058d1f -->

Work each one before you open the answer.

1. <!-- q: exact id="47d3e50c" answer="2" -->
   A tray holds three dishes, two available. `GET /menu/specials` answers the envelope. What is `meta.count`?

   <details><summary>Answer</summary>

   2. Specials keeps only available dishes, and the count is the length of the returned list: 2.

   </details>

2. <!-- q: exact id="50ebb5dd" answer="404" -->
   `OrdersService.get(99)` finds no order with id 99 and raises `not_found("Order", 99)`. What status does the pinned table give kind `not_found`?

   <details><summary>Answer</summary>

   404. Kind `not_found` maps to 404; the code `order-not-found` distinguishes it from `dish-not-found` and `route-not-found`.

   </details>

3. <!-- q: exact id="6bea2c60" answer="1" -->
   A failure body carries type, title, status, detail, code and requestId. How many of those six fields repeat information already in the HTTP status line, counting only the `status` field?

   <details><summary>Answer</summary>

   1. Exactly the `status` field repeats the status line, deliberately, so a logged body makes sense on its own. The other five add information the status line does not carry.

   </details>

4. <!-- q: exact id="a087c0ae" answer="7" -->
   From the pin 7 = 7 public + 0 login + 0 permission, an orders app with service and repository (no urls, no views) is added, and every menu answer changes shape. What is the pin?

   <details><summary>Answer</summary>

   7. An app and a shape change answer no (method, path) pair: 7 + 0 + 0 = 7. The orders route arrives in Data with PostgreSQL 3, where the pin moves — derived there.

   </details>

## Practice — independent task
<!-- bite: 74225201-386f-46e7-9323-1599e3fd94a7 -->

Prove the orders service with a plain script, the way 006 proved the menu service. Create `tests/test_orders_service.py` (run as a module from the project root):

1. Build one shared menu service and the orders service over it through the composition root: `menu_service = build_menu_service()`, then `orders_service = build_orders_service(menu_service)`.
2. Predict, then assert, all three refusals from worked example 1 — kinds and codes for 25 plates, dish 99, and the unavailable Suya (dish 3).
3. Assert one success: `place(1, 2)` returns an order with `total_naira` 3000 and status `pending`, and print an `ok` line naming all four outcomes.

**Done when** `python -m tests.test_orders_service` prints the `ok` line with no server running, each predicted kind and code matched, and `grep -rn "404\|422" orders/services.py menu/services.py` finds no status code in either service.

## Tradeoffs, limits and extensions
<!-- bite: 56c8188e-64c7-49ef-a0be-45dee9de88d0 -->

Choosing one envelope and one problem shape up front costs a rewrite of every answer at once — including one honest lesson where a missing dish answers 500 — and buys a client that reads one rule forever: status first, then `data` or `code`. Services that raise kinds instead of returning reasons cost a little ceremony (a shared error module, helper functions) and buy the thing 005's layers promised: the rules can be exercised with fakes, and HTTP translation exists in exactly one place.

Two limits. The problem `type` links are placeholders on an example domain; a real deployment points them at documentation or accepts that they are identifiers, not pages. And kinds are a closed vocabulary on purpose — a failure that fits none of them is a signal to argue for a new kind in the open, not to smuggle a status into a service.

## Your project so far
<!-- bite: 0908e3c2-dd1f-4b3d-bb55-43bab3ab11c5 -->

```text
mama-put-api/
├── .venv/                  ← the project's Python environment (never commit)
├── manage.py               ← python manage.py runserver / startapp
├── check_door.py           ← throwaway scratch proof (delete it)
├── tests/
│   ├── test_menu_service.py← 006's fake test, unchanged
│   └── test_orders_service.py← NEW: orders kinds over shared menu service (practice)
└── mama_put_api/           ← the project package
    ├── settings.py         ← MIDDLEWARE (ours on top) + INSTALLED_APPS: "menu", "orders"
    ├── middleware.py       ← RequestId + KitchenOnly (placeholder guard)
    ├── validation.py       ← the door; ValidationFailed now an AppError (kind invalid)
    ├── errors.py           ← NEW: AppError kinds + helpers, no statuses yet
    ├── wiring.py           ← build_menu_service + build_orders_service
    ├── urls.py             ← open_shop (old shape until next lesson) + handler404
    └── wsgi.py             ← untouched
menu/                       ← the app, at the project root
    ├── urls.py             ← specials, item, collection patterns
    ├── views.py            ← envelope successes; DishNotFound catch gone (interim)
    ├── services.py         ← raises not_found kinds, no Django imports
    └── repositories.py     ← InMemoryMenuRepository over SEED_DISHES
orders/                     ← NEW app: service + repository, no urls or views yet
    ├── services.py         ← OrdersService.place/get raising kinds
    └── repositories.py     ← InMemoryOrdersRepository
```

Pin unchanged: 7 operations, 7 public + 0 login + 0 permission. Shapes are chosen and services throw kinds; one handler to turn kinds into problems is next.

## Before moving on
<!-- bite: fb8acdd3-ca57-4b93-acd6-da0380d7bca0 -->

**Done when** menu successes answer `{data}` and `{data, meta}`, `ValidationFailed` rides in as kind `invalid`, the orders service raises all three kinds from worked example 1 in a runnable script, and no service file mentions a status code.

**Next:** [[backend/frameworks/django/02-the-core-backend/010-errors-2|010 — Errors and Structured Responses 2: One Error Handler]]. Request IDs minted on the way in, one handler with three doors, and `{data}` on every success including the root.

## Related
<!-- bite: 504d24e1-4560-4983-9f30-24c761c93a9b -->

- [[backend/frameworks/django/02-the-core-backend/008-validation-2|Previous: Input Validation 2]]
- [[backend/frameworks/flask/02-the-core-backend/009-errors-1|Errors and Structured Responses 1 in Flask]] — the same shapes over a Flask error class
- [[backend/frameworks/spring-boot/02-the-core-backend/010-errors-1|Errors and Structured Responses 1 in Spring Boot]] — the kind vocabulary as a Java enum
- [[backend/04-structuring-a-backend/01-layers-1/index|Layers: Controllers, Services, Repositories]] — kinds keep the service layer HTTP-free

## About this lesson
<!-- bite: c7d79c04-1d52-4b6f-ad6d-f81947f13aa9 -->

- **Not run yet:** written from the stub on 2026-12-15, with Django absent on the authoring machine, so `startapp orders`, the `INSTALLED_APPS` registration and the envelope answers over HTTP are written-not-run and queued on LIVE 171. The error class, services and in-memory repositories printed here import no Django beyond the project package and were run verbatim in scratch while writing (all three refusal kinds and codes, the success total, envelope bodies), and the shape and kind-to-status claims are asserted by `scripts/diagrams/django_batch2.py`. Status codes appear in no service by design; the interim 500 for a missing dish is stated in-lesson and fixed by the next lesson's handler.
- **Level:** Beginner → Intermediate. Part of [[backend/frameworks/django/index|Django]], part 1 of 2 on errors and structured responses. Covers the `{ data, meta }` envelope, problem details fields, services raising app errors with kinds instead of statuses — including Django's own exception types considered at the boundary — the orders service arriving without a route, and the pin re-derived unchanged at 7. Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order.
