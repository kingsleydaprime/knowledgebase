---
id: 34cca3a3-2d70-4848-a995-2296cb39a9a4
---

# Errors and Structured Responses 1: One Shape, in Business Words

**A structured response means every answer your API gives, good or bad, has the same predictable shape, so a client can handle all of them with one piece of code.**

## Before you start
<!-- bite: 039d56ac-e1d0-46a3-80fe-9a120044cea3 -->

You should have validation from [[backend/frameworks/flask/02-the-core-backend/008-validation-2|Input Validation 2]]: pydantic models, the `parse_body`/`parse_query` helpers, and `ValidationFailed` answered as 400 in the error handler.

After this lesson you will be able to:

1. Design one response shape for success and one for errors, and say why you'd choose each field.
2. Replace `(None, reason)` result tuples in services with an error class that says what went wrong in business words.
3. Keep HTTP status codes out of services entirely.

## What structured responses are
<!-- bite: e859a68d-8723-4263-b191-5da7e979d47d -->

Every route now checks its input, but our app says "something went wrong" in five different ways. So how should every answer look, good or bad, and how does a service say what went wrong without knowing about HTTP? Error handling is the part of that for bad answers: deciding what each problem is called, which status it gets, what the client is told, and what *only you* get to see in the logs.

This is part 1 of 2. Here we choose the two shapes and teach the services to throw errors in business words. In part 2 one handler turns those errors into the shapes — including the errors Flask itself raises before your view ever runs.

## Where we stopped
<!-- bite: e147e706-1e88-4fc2-a8dd-48b6d28241ae -->

Input Validation 2 ended with this list of how our app answers when something goes wrong:

| Situation | What the client gets now |
|---|---|
| bad input | `400 { error, issues }` |
| dish missing | `404 { error: "Dish not found" }` (from `abort` + the 404 handler) |
| dish finished | `422 { error: "dish-unavailable" }` |
| no route | `404 { error: "<Werkzeug's long sentence>" }` |
| our bug | `500 { error: "Something went wrong" }` |
| broken JSON body | Flask's own HTML error page |

And success is a bare array here, a bare object there. Put yourself in the shoes of the person building Mama Put's phone app. For every request they must guess which shape is coming back. That's how bugs are born in the app, not in the API.

Then look inside `orders_service.place` and its route:

```python
order, reason = orders_service.place(dish_id, quantity)
if reason == "dish-not-found":
    return jsonify(error="Dish not found"), 404
if reason is not None:
    return jsonify(error=reason), 422
return jsonify(order), 201, {"Location": f"/orders/{order['id']}"}
```

Every route that calls a service has to unpack a tuple and pick a status. Forget one `if`, and a failure is sent as success.

## Think of it like this
<!-- bite: 185c4048-4f75-4c10-85df-937f71af5a29 -->

When a customer's order can't be served, Mama's helpers used to each say it their own way. One says "e don finish". Another just shakes her head. Another writes "NO" on a paper. Customers got confused.

So Mama made a rule: every problem is told the same way. "Sorry, [what happened]. [What you can do]." And she keeps a notebook behind the counter where she writes the full story ("the gas finished at 2pm because the cylinder was faulty"), which the customer never needs to hear.

The same rule for the API: one polite shape for the client, the full details in your logs.

**Where the picture stops working.** Mama can see the customer's face and explain more if they look lost. An API can't, so the shape must carry enough for a program to decide what to do, like a code it can check, not just words for a human.

## Terms used in error handling
<!-- bite: 2db13c9e-7c76-4e5a-8e57-b00dbbc864b2 -->

1. **Response envelope**: This is a fixed outer shape that wraps every successful answer, like `{ "data": ... }`. The real content always sits in the same place, and there's room next to it for extras such as paging information (`meta`), which we need in Pagination, Filtering, Searching, Sorting and Field Selection 1.
2. **Problem details**: This is a standard shape for error answers, written down in an internet standard called RFC 9457. It has fields like `type`, `title`, `status` and `detail`, and its own content type, `application/problem+json`. Using a standard means clients and tools already know how to read it.
3. **Operational error**: This is a failure you expected could happen: bad input, a missing dish, a finished pot. It's part of normal life, and the client should be told clearly.
4. **Programmer error**: This is also called a **bug**. It's a failure you didn't expect: a typo, a `null` you forgot about, a database that's down. The client gets a plain 500 and an ID; you get the full details in the log.
5. **Stack trace**: This is the list of function calls that were running when an error happened. It's gold for you when debugging, and it must never reach a client, because it shows the inside of your code to anyone who asks.
6. **Kind**: This is a small set of business categories for failures — `invalid`, `not_found`, `conflict`, `rule_broken` and friends. A service throws a kind; only HTTP code ever translates a kind into a status number.

## Step 1: choose the shapes
<!-- bite: 6d0b9351-9829-4a68-ad3b-765ad872bfd9 -->

**Success** always looks like this:

```json
{ "data": { "id": 1, "name": "Jollof rice", "price_naira": 1500, "available": true } }
```

and lists look like this, with room for extras:

```json
{ "data": [ { "id": 1, "...": "..." } ], "meta": { "count": 2 } }
```

**Errors** follow problem details:

```json
{
  "type": "https://mamaput.example/problems/dish-unavailable",
  "title": "Dish unavailable",
  "status": 422,
  "detail": "Pounded yam and egusi is finished for today.",
  "code": "dish-unavailable",
  "requestId": "6f1c2e3a-0b4d-4c8e-9a7f-2d5e6b8c1a90"
}
```

1. `type` is a link that names the kind of problem. It doesn't have to be a real page, but it can be one later, with docs.
2. `title` is short and the same for every problem of that kind.
3. `status` repeats the HTTP status, so the body makes sense on its own (in a log, say).
4. `detail` is the human explanation for *this* case.
5. `code` is our own extra field, a short word a program can check with `if problem["code"] == "dish-unavailable"`. The standard allows extra fields like this.
6. `requestId` is our other extra, so support can find the log line. Part 2 mints it on every request; the shape is chosen now so nothing has to change then.

Validation errors add one more field, `errors`, with the list of issues from Input Validation 2.

Is an envelope the only right way? No. Many good APIs send bare objects for success and only use a standard shape for errors. We choose the envelope because it gives us a fixed place for `meta` when we paginate, and because "it's always in `data`" is one less thing for the app developer to remember. Whichever you choose, the rule is the same: **choose once, and never mix**.

## Seeing the two shapes
<!-- bite: 02e9076b-9e97-4143-8cbd-83b90aca80a0 -->

Both shapes side by side. The client always checks the status first, then reads `data` on success or the problem's `code` on failure.

![One shape for every answer: success is data with meta beside it on lists, and every error is a problem details object (application/problem+json) with type, title, status, detail, code and requestId, plus errors on a 400; the phone app checks the status, then reads data or problem.code](../../../images/fl-envelope.svg)

## Step 2: one error class, in business words
<!-- bite: 4f521c8c-5ac9-4b39-bb21-31428b9e2da5 -->

`app/shared/errors.py` grows the pieces the 404/500 handlers have been doing by hand into one vocabulary. (The two handler functions from Middleware stay until part 2 rewires them; this lesson adds the class beside them.)

```python
from typing import Literal

ErrorKind = Literal[
    "invalid",          # the request is malformed
    "unauthenticated",  # we don't know who you are
    "forbidden",        # we know who you are, and the answer is no
    "not_found",        # the thing doesn't exist
    "conflict",         # it clashes with the current state
    "rule_broken",      # it breaks a business rule
]


class AppError(Exception):
    def __init__(self, kind: ErrorKind, code: str, message: str, details=None):
        super().__init__(message)
        self.kind = kind
        self.code = code
        self.message = message
        self.details = details


def not_found(what: str, id) -> AppError:
    return AppError("not_found", f"{what.lower()}-not-found", f"{what} {id} was not found.")


def rule_broken(code: str, message: str) -> AppError:
    return AppError("rule_broken", code, message)


def conflict(code: str, message: str) -> AppError:
    return AppError("conflict", code, message)


def unauthenticated(code: str, message: str) -> AppError:
    return AppError("unauthenticated", code, message)
```

Notice what's missing: **status codes**. A service will raise `rule_broken("dish-unavailable", ...)`, which is business language. It has no idea that this means 422 over HTTP. The error handler does that translation, in one place — part 2 writes it. (Flask's `abort()` knows statuses; services here deliberately don't use it any more, for the same reason Express's services don't set `res.status`.) This keeps the rule from [[backend/frameworks/flask/02-the-core-backend/005-structuring-a-flask-app|Structuring a Flask App]]: services don't know about HTTP.

And `ValidationFailed` from Input Validation 2 becomes just one more kind of `AppError`:

```python
# app/shared/validate.py
from app.shared.errors import AppError


class ValidationFailed(AppError):
    def __init__(self, issues):
        super().__init__("invalid", "invalid-request", "The request is not valid", details=issues)
        self.issues = issues
```

A `ValidationFailed` *is* an `AppError`, so the handler in part 2 needs no special case for it: kind `invalid` becomes status 400, and `details` becomes the problem's `errors` field. (The handler registered in Input Validation 2 still keys on the `ValidationFailed` class itself, which still works for now.)

## Seeing kinds become statuses
<!-- bite: 6eef6edc-e129-4b13-8ece-9e82a920d8d2 -->

Services throw a **kind**; only the error handler (part 2) turns it into a status. Here is the whole table — including both of Mama Put's 404s, which share a status but not a code.

![Services throw error kinds in business words; the error handler looks up STATUS by kind: invalid 400, unauthenticated 401, forbidden 403, not_found 404, conflict 409, rule_broken 422; both 404 kinds, dish-not-found and route-not-found, map to 404 with different codes](../../../images/fl-error-kinds.svg)

## Step 3: services throw instead of returning results
<!-- bite: 545e4878-7994-47cc-b4f0-58d84301db6f -->

`app/orders/service.py` gets shorter and clearer:

```python
from app.shared.errors import not_found, rule_broken


class OrdersService:
    def __init__(self, orders_repository, menu_service):
        self._orders_repository = orders_repository
        self._menu_service = menu_service

    def place(self, dish_id, quantity):
        if quantity > 20:
            raise rule_broken("too-many-plates", "You can order at most 20 plates at once.")
        dish = self._menu_service.get(dish_id)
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

`place` now promises an order dict, full stop. If it can't keep that promise, it raises. No `(None, reason)` tuple to unpack. And `get` raises `not_found` itself, so no route ever needs to write "if missing, 404" again. The same goes for `menu_service.get`, which you'll change in the practice.

The route shrinks to its real job:

```python
    @orders_bp.post("")
    def place_order():
        order_in = parse_body(PlaceOrder)
        order = orders_service.place(order_in.dish_id, order_in.quantity)
        return jsonify(data=order), 201, {"Location": f"/orders/{order['id']}"}
```

No `if`. If anything goes wrong, the exception flies to Flask's error handling on its own — Flask catches exceptions raised in views and routes them to a registered handler (or its default 500, for now). 

Do you see what happened to `load_dish`? It was only there to say "find it or 404". Now `menu_service.get` throws `not_found` by itself, so `load_dish` can go and the one-dish views become three lines:

```python
    @menu_bp.get("/<int:dish_id>")
    def get_dish(dish_id):
        return jsonify(data=menu_service.get(dish_id))
```

(Deleting `load_dish` and making `menu_service.get` throw are the practice below; do them together, or the views break. `load_order` on the orders side goes the same way.)

Honest interim state, stated plainly: until part 2 registers the `AppError` handler, a thrown `AppError` that isn't a `ValidationFailed` reaches Flask's default handling and comes out as a 500. The finished-dish order you could place yesterday will 500 today. That is the known cost of splitting this change over two lessons — part 2 is next, and it fixes every door at once.

## The Python in this lesson
<!-- bite: 03b7bae3-73a3-4a50-86ef-2b7de7e0e99e -->

1. **`ErrorKind = Literal["invalid", ...]`**: A **type alias** made of exact values. An `ErrorKind` can only ever be one of those strings; a typo like `"notfound"` is a type error, not a silent new kind.
2. **`class AppError(Exception)` with `self.kind = kind`**: A plain exception class carrying structured fields beside the message. `raise not_found("Dish", 9)` builds one; `except AppError as err` in a handler reads `err.kind`, `err.code`, `err.message` — no parsing strings back apart.
3. **`details=None`**: Optional structured payload. Validation puts its issue list here; most errors leave it `None`, and the handler omits the `errors` field when it is `None`.
4. **`class ValidationFailed(AppError)`**: A subclass is an `AppError`, so a handler registered for `AppError` catches it too — and a handler registered for `ValidationFailed` (Input Validation 2's, for now) catches it by its narrower class first.
5. **`f"{what.lower()}-not-found"`**: An f-string with a method call inside. `"Dish"` becomes `"dish-not-found"` inside `not_found`, so every caller spells the code the same way.

## Your project so far
<!-- bite: 6abb2034-610e-430f-91aa-438e0518060a -->

```text
mama-put/
└── app/
    ├── menu/
    │   ├── service.py        ← get() throws notFound instead of returning None (practice)
    │   └── routes.py         ← no more load_dish (practice); successors return { data }
    ├── orders/
    │   ├── service.py        ← place() returns an order or raises; no reason tuples
    │   ├── routes.py         ← no status picking
    │   └── ../tests/test_orders_service.py ← expects a thrown AppError (practice)
    └── shared/
        ├── errors.py         ← NEW: ErrorKind, AppError, not_found, rule_broken, conflict
        └── validate.py       ← ValidationFailed is now an AppError
```

Only the changed files are shown, and the tree is the interim one: the error handler is still the 404/500 pair from Middleware plus Input Validation 2's validation handler, so for now a thrown `AppError` other than `ValidationFailed` comes out as a 500. Part 2 fixes that.

## Common mistakes
<!-- bite: 41ca8c8c-09b4-485a-846e-fec4d467878f -->

1. **Status codes inside services.** Services throw kinds; the error handler picks statuses. A service calling `abort(422, ...)` has leaked HTTP into the cook's kitchen.
2. **Catching an error and doing nothing.** `try: ... except: pass` hides bugs. Catch only when you can do something useful, otherwise let it reach the error handler.
3. **Mixing shapes.** One route that returns a bare array breaks every client that expects `{ data }`.

## Check your understanding
<!-- bite: c8bc490a-9405-4690-935e-d416185a2dd3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7dd4e595" -->
   Why doesn't an `AppError` store an HTTP status code?

   - [x] Services throw it, and services don't know about HTTP; the error handler picks the status
   - [ ] Python exceptions can't store numbers
   - [ ] Every `AppError` is answered with 500
   - [ ] The client chooses the status

   <details><summary>Answer</summary>

   The kind says *what* went wrong. The same error could be thrown in a background job, where there's no status at all.

   </details>

2. <!-- q: exact id="50954853" answer="409" -->
   An error handler maps kinds to statuses like this: invalid 400, unauthenticated 401, forbidden 403, not_found 404, conflict 409, rule_broken 422. A service raises `conflict("bad-status-change", ...)`. What status does the client get?

   <details><summary>Answer</summary>

   409 Conflict: the request clashes with the current state of the order.

   </details>

3. <!-- q: mcq id="07dc8ad6" -->
   A problem details body has `type`, `title`, `status`, `detail`, `code` and `requestId`. Which field is meant for a *program* to check with an `if`?

   - [x] `code`, such as `"dish-unavailable"`
   - [ ] `detail`
   - [ ] `title`
   - [ ] `requestId`

   <details><summary>Answer</summary>

   `detail` is words for a human and can change. `code` is a short, fixed word a client can branch on.

   </details>

4. <!-- q: open id="e2018b5f" -->
   Before this lesson, every route unpacked `(None, reason)` from the service and picked a status. What's the risk in that, and how does raising fix it?

   <details><summary>Answer</summary>

   Forget one `if` in one route and a failure is sent as a success. When the service raises, there's nothing to unpack: the exception flies to Flask's error handling on its own, and the route only handles the happy path.

   </details>

5. <!-- q: gap id="2afc0e53" answers="data" -->
   In Mama Put API, every successful answer puts its content in the same field of the envelope: `{ "___": ... }`.

   <details><summary>Answer</summary>

   `data`, with `meta` beside it for extras such as a count or paging.

   </details>

6. <!-- q: mcq id="0e382d44" -->
   Both `dish-not-found` and `route-not-found` answer 404. Why keep them as different codes instead of one "not-found"?

   - [x] They are different problems — no such dish versus no such route — and a client or log reader can tell "your id is wrong" from "your URL is wrong" without guessing
   - [ ] HTTP requires a different code per problem
   - [ ] Flask forces different handler names for each
   - [ ] Codes are chosen by the client at runtime

   <details><summary>Answer</summary>

   Same status, different meaning. The kind (`not_found`) picks the status; the code carries the precise reason a program can branch on.

   </details>

## Practice
<!-- bite: 2531884f-54a4-47ed-84a7-d0f3925f1249 -->

1. Make `menu_service.get` raise `not_found("Dish", dish_id)` instead of returning `None`, remove `load_dish` from `app/menu/routes.py` (and `load_order` from orders), and have the one-item views call the services directly.
2. Update `tests/test_orders_service.py`: the "finished dish" test should now check that `place` **raises** an `AppError` with code `dish-unavailable` (try/except and assert the code).
3. Add a test that ordering 21 plates raises with code `too-many-plates`.

**Done when** `uv run python -m tests.test_orders_service` passes, and `grep -rn "load_dish\|load_order" app` finds nothing.

## Before moving on
<!-- bite: 985e0589-ec73-43bf-9937-8af48c3fa62b -->

Services now speak in business words: they return what they promised, or raise an `AppError` with a kind and a code. And we've chosen the two shapes every answer will take.

But nothing turns those errors into the shapes yet. A finished dish still comes out as a 500 from Flask's default handling, broken JSON still gets Flask's HTML page, the old 404 handler still leaks Werkzeug's long sentence, and nothing carries a request ID.

**Next:** [[backend/frameworks/flask/02-the-core-backend/010-errors-2|Errors and Structured Responses 2: One Error Handler]]. A request ID on every request, one handler with three doors, and `{ data }` on every success.

## Related
<!-- bite: a9756ec9-92f6-4b77-b131-9c50841768a0 -->

- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]]: the idea in any framework
- [[backend/frameworks/flask/02-the-core-backend/008-validation-2|Previous: Input Validation 2]]

## About this lesson
<!-- bite: ea49100c-83cf-4b3a-bd85-15e76b782bd5 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]] in Flask idiom (an `AppError` exception class services raise, where Express services throw error objects), and not run as a whole. The interim 500-for-`AppError` state is stated in the lesson and is part of the live-check list for this batch: part 2's handler is what makes these codes reach clients.
- **Level:** Intermediate. Part 1 of 2 on errors, in [[backend/frameworks/flask/index|Flask]]. Covers the `{ data, meta }` envelope, problem details (RFC 9457) with a machine-readable `code`, an `AppError` with kinds instead of statuses, `ValidationFailed` as an `AppError`, and services that raise instead of returning reason tuples.
