---
id: 2b8efaea-9fb9-4606-ba85-361678edf239
---

# Errors and Structured Responses 1: One Shape, in Business Words

**A structured response means every answer your API gives, good or bad, has the same predictable shape, so a client can handle all of them with one piece of code.**

## Before you start
<!-- bite: 0f52c6fd-78fe-4596-b642-5d300406e9b6 -->

You should have validation from [[backend/frameworks/fastapi/02-the-core-backend/008-validation-2|Input Validation 2]]: tightened models, and one handler dressing every door refusal as a 422 problem document.

After this lesson you will be able to:

1. Design one response shape for success and one for errors, and say why you'd choose each field.
2. Replace "result tuples" in services with one error class that says what went wrong in business words.
3. Keep HTTP status codes out of services entirely.

## What structured responses are
<!-- bite: 81a90051-21cf-4f54-8897-1a781c506b1b -->

Every route now checks its input, but our app says "something went wrong" in several different ways. So how should every answer look, good or bad, and how does a service say what went wrong without knowing about HTTP? Error handling is the part of that for bad answers: deciding what each problem is called, which status it gets, what the client is told, and what *only you* get to see in the logs.

This is part 1 of 2. Here we choose the two shapes and teach the services to throw errors in business words. In part 2 one handler system turns those errors into the shapes.

## Where we stopped
<!-- bite: 956eec88-9698-437b-b5db-ab5b14f5501c -->

Input Validation 2 ended with this list of how our app answers when something goes wrong:

| Situation | What the client gets now |
|---|---|
| bad input | `422` problem document with `errors` (part 2's handler) |
| dish missing | `404 {"error": "Dish not found"}` (the old handler) |
| dish finished | `422 {"detail": "dish-unavailable"}` (route unpacks the tuple) |
| no route | `404 {"error": "Not found"}` (the old handler) |
| our bug | `500 {"error": "Something went wrong"}` |

And success is a bare array here, a bare object there. Put yourself in the shoes of the person building Mama Put's phone app. For every request they must guess which shape is coming back. That's how bugs are born in the app, not in the API.

Then look inside `orders/routes.py`:

```python
order, reason = await orders_service.place(new_order)
if reason == "dish-not-found":
    raise HTTPException(status_code=404, detail="Dish not found")
if reason is not None:
    raise HTTPException(status_code=422, detail=reason)
```

Every route that calls a service has to unpack a result and pick a status. Forget one `if`, and a failure is sent as success.

## Think of it like this
<!-- bite: 533e376c-6e84-487e-9713-e10a15adaf5a -->

When a customer's order can't be served, Mama's helpers used to each say it their own way. One says "e don finish". Another just shakes her head. Another writes "NO" on a paper. Customers got confused.

So Mama made a rule: every problem is told the same way. "Sorry, [what happened]. [What you can do]." And she keeps a notebook behind the counter where she writes the full story ("the gas finished at 2pm because the cylinder was faulty"), which the customer never needs to hear.

The same rule for the API: one polite shape for the client, the full details in your logs.

**Where the picture stops working.** Mama can see the customer's face and explain more if they look lost. An API can't, so the shape must carry enough for a program to decide what to do, like a code it can check, not just words for a human.

## Terms used in error handling
<!-- bite: 90a714ec-45cb-4c6b-bc61-988f78f44118 -->

1. **Response envelope**: This is a fixed outer shape that wraps every successful answer, like `{ "data": ... }`. The real content always sits in the same place, and there's room next to it for extras such as paging information (`meta`), which we need in [[backend/frameworks/fastapi/03-designing-the-api-properly/017-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1]].
2. **Problem details**: This is a standard shape for error answers, written down in an internet standard called RFC 9457. It has fields like `type`, `title`, `status` and `detail`, and its own content type, `application/problem+json`. Using a standard means clients and tools already know how to read it. (Input Validation 2 already used it for the door.)
3. **Operational error**: This is a failure you expected could happen: bad input, a missing dish, a finished pot. It's part of normal life, and the client should be told clearly.
4. **Programmer error**: This is also called a **bug**. It's a failure you didn't expect: a typo, a `None` you forgot about, a database that's down. The client gets a plain 500; you get the full details in the log.
5. **Stack trace**: This is the list of function calls that were running when an error happened. It's gold for you when debugging, and it must never reach a client, because it shows the inside of your code to anyone who asks.

## Step 1: choose the shapes
<!-- bite: 04868fc5-f659-45f6-9404-05134d84513b -->

**Success** always looks like this:

```json
{ "data": { "id": 1, "name": "Jollof rice", "price_naira": 1500, "available": true } }
```

and lists look like this, with room for extras:

```json
{ "data": [ { "id": 1, "...": "..." } ], "meta": { "count": 2 } }
```

**Errors** follow problem details (the door already speaks this; now everything will):

```json
{
  "type": "https://mamaput.example/problems/dish-unavailable",
  "title": "Dish unavailable",
  "status": 422,
  "detail": "Pounded yam and egusi is finished for today.",
  "code": "dish-unavailable"
}
```

1. `type` is a link that names the kind of problem. It doesn't have to be a real page, but it can be one later, with docs.
2. `title` is short and the same for every problem of that kind.
3. `status` repeats the HTTP status, so the body makes sense on its own (in a log, say).
4. `detail` is the human explanation for *this* case.
5. `code` is our own extra field, a short word a program can check with `if problem["code"] == "dish-unavailable":`. The standard allows extra fields like this.
6. Validation failures add one more field, `errors`, with the issue list from Input Validation 2 — which is why that handler already builds this shape.

One field joins in Errors 2, not here: `requestId`, added when every request gets an ID. The shapes above are the part-1 versions; part 2 extends the problem document, it doesn't replace it.

Is an envelope the only right way? No. Many good APIs send bare objects for success and only use a standard shape for errors. We choose the envelope because it gives us a fixed place for `meta` when we paginate, and because "it's always in `data`" is one less thing for the app developer to remember. Whichever you choose, the rule is the same: **choose once, and never mix**.

## Seeing the two shapes
<!-- bite: bba39327-c7c9-45a1-b3f0-45e61370846a -->

Both shapes side by side. The client always checks the status first, then reads `data` on success or the problem's `code` on failure.

![One shape for every answer: success is { data, meta } and every error is a problem details object (application/problem+json) with type, title, status, detail and code, plus errors for a validation failure; the phone app checks the status, then reads data or problem.code](../../../images/fa-envelope.svg)

## Step 2: one error class, in business words
<!-- bite: ca509f1b-94bb-409f-8107-b76cbd980cca -->

`app/shared/errors.py` grows a second job. (Its existing `not_found` *handler* from Middleware is renamed `not_found_handler` as part of this step, so the helper below can take the name; part 2 replaces that handler entirely.)

```python
from typing import Literal

ErrorKind = Literal["unauthenticated", "forbidden", "not_found", "conflict", "rule_broken"]

class AppError(Exception):
    def __init__(self, kind: ErrorKind, code: str, message: str, details=None):
        super().__init__(message)
        self.kind = kind
        self.code = code
        self.details = details

def not_found(what: str, ident: int) -> AppError:
    return AppError("not_found", f"{what.lower()}-not-found", f"{what} {ident} was not found.")

def rule_broken(code: str, message: str) -> AppError:
    return AppError("rule_broken", code, message)

def conflict(code: str, message: str) -> AppError:
    return AppError("conflict", code, message)
```

Notice what's missing: **status codes**. A service will raise `rule_broken("dish-unavailable", ...)`, which is business language. It has no idea that this means 422 over HTTP. The handler in part 2 does that translation, in one place. This keeps the rule from [[backend/frameworks/fastapi/02-the-core-backend/005-structuring-a-fastapi-app|Structuring a FastAPI App]]: services don't know about HTTP.

And notice which kind is **not** here: there is no `"invalid"` kind, and no `ValidationError` class. Express needed one because its `validate()` helper threw its own error. In FastAPI the door's failures are born inside the framework as `RequestValidationError` and are already answered by part 2's handler (registered last lesson). Our kinds cover only failures *our code* raises. The status table in part 2 will say so pinned in one place, so nobody has to guess whether a validation problem can arrive as an `AppError`. It can't.

## Seeing kinds become statuses
<!-- bite: ca0a9782-0045-4a6e-b66e-a9cf7818b4ed -->

Services raise a **kind**; only the error handler (part 2) turns it into a status. Here is the whole table.

![Services throw error kinds in business words; the error handler looks up STATUS by kind: unauthenticated 401, forbidden 403, not_found 404, conflict 409, rule_broken 422; validation failures arrive separately from FastAPI as 422](../../../images/fa-error-kinds.svg)

## Step 3: services raise instead of returning results
<!-- bite: 17cd377b-1ead-427c-ae5e-bee9a6d76e18 -->

`app/orders/service.py` gets shorter and clearer:

```python
from app.menu.service import MenuService
from app.orders.models import NewOrder, Order, OrderStatus
from app.orders.repository import OrdersRepository
from app.shared.errors import not_found, rule_broken

class OrdersService:
    def __init__(self, orders_repository: OrdersRepository, menu_service: MenuService):
        self._orders_repository = orders_repository
        self._menu_service = menu_service

    async def place(self, new_order: NewOrder) -> Order:
        if new_order.quantity > 20:
            raise rule_broken("too-many-plates", "You can order at most 20 plates at once.")
        dish = await self._menu_service.get(new_order.dish_id)   # raises not_found for us
        if not dish.available:
            raise rule_broken("dish-unavailable", f"{dish.name} is finished for today.")
        return await self._orders_repository.create(
            dish_id=new_order.dish_id,
            quantity=new_order.quantity,
            total_naira=dish.price_naira * new_order.quantity,
        )

    async def get(self, order_id: int) -> Order:
        order = await self._orders_repository.find_by_id(order_id)
        if order is None:
            raise not_found("Order", order_id)
        return order

    async def change_status(self, order_id: int, status: OrderStatus) -> Order:
        # ...the transition rule from Structuring a FastAPI App's practice,
        # raising conflict("bad-status-change", ...) when it would go backwards...
        ...
```

`place` now promises an `Order`, full stop. If it can't keep that promise, it raises. No `(None, reason)` tuple to unpack. (The `quantity > 20` check no longer also tests `< 1`: the door's `Field(gt=0)` owns that for HTTP calls, and a direct service call with `0` is a programming error, not a client one.)

And `MenuService.get` raises too, in `app/menu/service.py`:

```python
async def get(self, dish_id: int) -> Dish:
    dish = await self._menu_repository.find_by_id(dish_id)
    if dish is None:
        raise not_found("Dish", dish_id)
    return dish
```

Do you see what happened to `load_dish`? It was only there to say "find it or 404". Now `menu_service.get` raises `not_found` by itself, so the dependency can go. `GET /menu/{dish_id}` becomes:

```python
@menu_router.get("/{dish_id}")
async def get_dish(dish_id: int):
    return await menu_service.get(dish_id)
```

(`change` and `remove` on the menu service raise `not_found` the same way when the repository answers nothing; the practice tidies the test that still expects tuples.)

The orders route shrinks to its real job:

```python
@orders_router.post("", status_code=201)
async def place_order(new_order: NewOrder, response: Response):
    order = await orders_service.place(new_order)
    response.headers["Location"] = f"/orders/{order.id}"
    return order
```

No `if`. If anything goes wrong, the exception propagates to the handler FastAPI registered for it. One FastAPI gift to notice: an exception raised in an async handler (or in a dependency) reaches the registered handler on its own — no wrapper, no `next(err)`, nothing for the route to remember. (Until Errors 2, an `AppError` lands in the old generic `Exception` handler and comes out as a 500. Part 2 fixes that; until then, don't be alarmed by it in testing.)

## The Python in this lesson
<!-- bite: dc2ecc08-44a7-4c49-b1de-dd453ee2ec48 -->

1. **`class AppError(Exception)`**: Subclassing `Exception` is how Python defines its own error types. `super().__init__(message)` hands the message to `Exception`, so `str(err)` reads naturally, and `raise rule_broken(...)` reaches handlers registered for `AppError` as this type.
2. **`ErrorKind = Literal["unauthenticated", ...]`**: A type alias built from `Literal`: a variable whose value is a *type* made of exact strings. Annotating `kind: ErrorKind` says "one of these five words, never anything else", and tools check it.
3. **`details=None`**: An optional extra with a default. Most `AppError`s carry no details; the annotation is implicit here, and part 2 reads `err.details` for the `errors` field when present.
4. **`def not_found(what: str, ident: int) -> AppError`**: A small factory function that builds an error. Raising `not_found("Dish", dish_id)` reads better than spelling out the whole `AppError(...)` every time.
5. **`f"{what.lower()}-not-found"`**: An f-string with a method call inside: `"Dish"` becomes `"dish-not-found"`, the code clients branch on.

## Your project so far
<!-- bite: 5245c43c-8945-4431-8a06-0b82e9207421 -->

```text
mama-put/
└── app/
    ├── menu/
    │   ├── service.py       ← get() raises not_found instead of returning None;
    │   │                      change()/remove() do the same (via the practice below)
    │   └── routes.py        ← no more load_dish dependency
    ├── orders/
    │   ├── service.py       ← place() returns an Order or raises; no result tuples
    │   └── routes.py        ← no status picking
    └── shared/
        ├── errors.py        ← NEW: ErrorKind, AppError, not_found, rule_broken,
        │                      conflict (and the old 404 handler renamed)
        └── ...
```

Only the changed files are shown. The handler registrations are still the old ones, so for now a raised `AppError` comes out as a 500 from the generic handler. Part 2 fixes that.

## Common mistakes
<!-- bite: f9092709-db56-4890-bd8d-0e8be21239bd -->

1. **Status codes inside services.** Services raise kinds; the handler picks statuses.
2. **Catching an exception and doing nothing.** `except Exception: pass` hides bugs. Catch only when you can do something useful, otherwise let it reach the handler.
3. **Mixing shapes.** One route that returns a bare object breaks every client that expects `{ data }` (the envelope itself lands next lesson — but the direction is set here: services promise values, not HTTP).

## Check your understanding
<!-- bite: 76852c6d-c5d3-4fce-82d7-64aa0b3edd80 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c137ca53" -->
   Why doesn't an `AppError` store an HTTP status code?

   - [x] Services raise it, and services don't know about HTTP; the handler picks the status
   - [ ] Python exceptions can't store numbers
   - [ ] Every `AppError` is answered with 500
   - [ ] The client chooses the status

   <details><summary>Answer</summary>

   The kind says *what* went wrong. The same error could be raised in a background job, where there's no status at all.

   </details>

2. <!-- q: exact id="04925c86" answer="409" -->
   A handler maps kinds to statuses like this: unauthenticated 401, forbidden 403, not_found 404, conflict 409, rule_broken 422. A service raises `conflict("bad-status-change", ...)`. What status does the client get?

   <details><summary>Answer</summary>

   409 Conflict: the request clashes with the current state of the order.

   </details>

3. <!-- q: mcq id="2ff98230" -->
   A problem details body has `type`, `title`, `status`, `detail` and `code`. Which field is meant for a *program* to check with an `if`?

   - [x] `code`, such as `"dish-unavailable"`
   - [ ] `detail`
   - [ ] `title`
   - [ ] `type`

   <details><summary>Answer</summary>

   `detail` is words for a human and can change. `code` is a short, fixed word a client can branch on.

   </details>

4. <!-- q: open id="e71fb813" -->
   Before this lesson, every route unpacked `(order, reason)` from the service and picked a status. What's the risk in that, and how does raising fix it?

   <details><summary>Answer</summary>

   Forget one `if` in one route and a failure is sent as success. When the service raises, there's nothing to unpack: the exception reaches the registered handler on its own, and the route only handles the happy path.

   </details>

5. <!-- q: gap id="84bd8d08" answers="data" -->
   In Mama Put API, every successful answer puts its content in the same field of the envelope: `{ "___": ... }`.

   <details><summary>Answer</summary>

   `data`, with `meta` beside it for extras such as a count or paging.

   </details>

## Practice
<!-- bite: 01969522-7bed-43ac-8a81-729e17269b84 -->

1. Make `MenuService.change` and `MenuService.remove` raise `not_found("Dish", dish_id)` when the repository answers `None`/`False`, instead of returning them.
2. Update `tests/test_orders_service.py`: the "finished dish" test should now check that `place` **raises** an `AppError` with code `dish-unavailable`. (Hint: `try` the call, `except AppError as err:` assert `err.code`, and raise `AssertionError` in the `else`.)
3. Add a test that ordering 21 plates raises with code `too-many-plates` — and that the fake menu's `calls` is still `0`, because the quantity check runs first.

**Done when** `uv run python -m tests.test_orders_service` passes both tests, and `grep -rn "load_dish\|reason ==" app` finds nothing.

## Before moving on
<!-- bite: 17a93575-87fe-4c12-9402-d03b69566252 -->

Services now speak in business words: they return what they promised, or raise an `AppError` with a kind and a code. And we've chosen the two shapes every answer will take.

But nothing turns those errors into the shapes yet. A finished dish still comes out as a 500 from the old generic handler, an unknown route still answers in the old handler's shape, and nothing carries a request ID.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/010-errors-2|Errors and Structured Responses 2: One Error Handler]]. A request ID on every request, one handler system with three doors, and `{ data }` on every success.

## Related
<!-- bite: 1f03bac2-25b4-4d76-9a35-a290492be239 -->

- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] — the idea in any framework
- [[backend/frameworks/fastapi/02-the-core-backend/008-validation-2|Previous: Input Validation 2]]

## About this lesson
<!-- bite: a1a72613-419e-4e2a-b5d2-ac71dc0adbbd -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]] in FastAPI idiom, and not run. Two deliberate differences from Express are pinned: the kind map has no `invalid` (door failures are FastAPI's own exception, handled since Input Validation 2), and problem bodies join the `requestId` field only in Errors 2. Live-check risks: `Literal` alias usage as written, and unhandled `AppError`s reaching the generic handler as 500 until Errors 2.
- **Level:** Intermediate. Lesson 09, part 1 of 2 on errors, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers the `{ data, meta }` envelope choice, problem details (RFC 9457) with a machine-readable `code`, an `AppError` with kinds instead of statuses, and services that raise instead of returning result tuples.
