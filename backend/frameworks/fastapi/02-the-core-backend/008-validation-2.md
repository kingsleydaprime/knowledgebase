---
id: 88318fb1-e186-46a7-8437-f6d27f126e86
---

# Input Validation 2: Checking Every Request

**Checking a request means running each piece of it (the body, the path parameters, the query string) through its model before the handler does anything else, and stopping with a 422 if any piece fails.**

## Before you start
<!-- bite: 13a190ff-78d3-4b94-85d8-eca8a7ce74f2 -->

You should have the strengthened models from [[backend/frameworks/fastapi/02-the-core-backend/007-validation-1|Input Validation 1]] in `app/menu/models.py`, and `max_price` working on the menu list route from its practice.

After this lesson you will be able to:

1. Give every door refusal — body, path or query — one problem shape with a 422 status, from one handler.
2. Keep the rest of your code holding typed models only, never raw request data.
3. Tell apart a validation problem (422, code `validation_failed`) from a broken business rule (422, its own code) and a missing thing (404).

## What checking a request means
<!-- bite: ad6898eb-5137-448b-9d8c-94b202e267dd -->

In part 1 we tightened the models, but the refusal still wears FastAPI's stock shape. So how does every route's refusal get Mama Put's shape in one place, and what should the client hear when it's wrong? In FastAPI that checking is not a step you call in each handler: it is what happens to a typed parameter before the handler is invoked at all.

This is part 2 of 2 on validation. We write one small handler that dresses every refusal in Mama Put's shape, confirm every route's parameters already trigger it, and then draw the line between a request that fails the door and one that breaks a business rule.

## Where we stopped
<!-- bite: 164fd54d-6721-4458-8594-f6dc5d24ba71 -->

Part 1 ended with tightened models protecting nothing about *shape*. This request now gets refused — but in FastAPI's own words:

```bash
curl -s -X POST http://127.0.0.1:8000/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: jollof123" \
  -d '{"price_naira": "free", "available": "maybe", "id": 999}'
```

```json
{"detail":[{"type":"missing","loc":["body","name"],"msg":"Field required","input":{"price_naira":"free"}},{"type":"int_parsing","loc":["body","price_naira"],"msg":"Input should be a valid integer, unable to parse string as an integer","input":"free"}]}
```

A 422, both problems listed, nothing reached the service — but the body is FastAPI's stock `{"detail": [...]}`, with framework wording and an `input` echo of what was sent. Every other error in this API will wear problem details ([[backend/frameworks/fastapi/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]). The door's refusal joins them now.

## Step 1: the decision restated, and one handler for it
<!-- bite: ab3e3997-652d-4f41-b1fb-81bbd5a68224 -->

Input Validation 1 made the choice; here it is briefly, because everything after this lesson depends on it. **The status is FastAPI's 422. The shape is Mama Put's.** A client of this API gets the same problem document for a door refusal as for a finished dish — only the `code` differs (`validation_failed` here, `dish-unavailable` there). Nobody writes authentication, error rendering or client code twice for two refusal dialects.

In `app/shared/errors.py`, beside the handlers from Middleware:

```python
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

PROBLEMS = "https://mamaput.example/problems/"

async def validation_problem(request: Request, exc: RequestValidationError):
    errors = []
    for err in exc.errors():
        loc = err["loc"]
        errors.append({
            "in": loc[0] if loc else "body",
            "path": ".".join(str(part) for part in loc[1:]),
            "message": err["msg"],
        })
    return JSONResponse(
        status_code=422,
        media_type="application/problem+json",
        content={
            "type": PROBLEMS + "validation_failed",
            "title": "Validation failed",
            "status": 422,
            "detail": "The request is not valid.",
            "code": "validation_failed",
            "errors": errors,
        },
    )
```

Read the `loc` handling slowly, because it is the whole translation. Pydantic's issues arrive with a location tuple whose first item says *where* the value came from — `"body"`, `"query"` or `"path"` — and whose remaining items say *which field*. `("body", "price_naira")` becomes `{"in": "body", "path": "price_naira", "message": ...}`. A broken-JSON body arrives as one issue with `loc == ("body",)`, so `path` is `""` and the `in` is `"body"`: a malformed body is a validation failure here, not a separate case (Express needed a whole door for its body parser; FastAPI folds this into the same refusal, which is exactly the kind of difference this subject exists to show).

Register it in `app/factory.py`'s `create_app`, beside the other handlers:

```python
from fastapi.exceptions import RequestValidationError
from app.shared.errors import not_found, server_error, validation_problem

def create_app(menu_service, orders_service):
    app = FastAPI(title="Mama Put API")
    # ...middleware and routers as before...
    app.exception_handler(RequestValidationError)(validation_problem)
    app.exception_handler(404)(not_found)
    app.exception_handler(Exception)(server_error)
    return app
```

Registration is by exception *type*: whenever FastAPI's validation raises `RequestValidationError` — in any route, for any parameter source — this one function answers. No route writes refusal code, and none can forget to. Send the bad request from the top of the lesson again and the answer is now:

```json
{"type":"https://mamaput.example/problems/validation_failed","title":"Validation failed","status":422,"detail":"The request is not valid.","code":"validation_failed","errors":[{"in":"body","path":"name","message":"Field required"},{"in":"body","path":"price_naira","message":"Input should be a valid integer, unable to parse string as an integer"}]}
```

422, both problems listed in our shape, nothing reached the service. `available` and `id` were simply dropped by the model, as part 1 arranged. (The `msg` wording is Pydantic's and can drift between versions; `in`, `path` and `code` are ours and won't.)

Notice what is *not* in the body: no `requestId` yet, and no `input` echo. The ID joins in [[backend/frameworks/fastapi/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]], when every error gets one handler system.

## Step 2: every route already checks — orders included
<!-- bite: 1d120bb3-fe8a-462a-8a9a-adeb8c0101eb -->

There is no `validate(...)` call to sprinkle through handlers, the way Express did in its part 2. In FastAPI the typed parameter **is** the check, and strangely-shaped requests never reach your code. What part 2 owes each route is simply: a model or annotation that says what good looks like. The menu routes have theirs from Routing and part 1. Tighten the orders models now, in `app/orders/models.py`:

```python
from pydantic import BaseModel, Field

class NewOrder(BaseModel):
    dish_id: int
    quantity: int = Field(gt=0)
```

That is the whole schema: a dish ID and a positive whole quantity. The orders routes file then needs no changes at all — `place_order(new_order: NewOrder, ...)` already refused non-integer quantities, and now refuses `0` and negatives at the door too. (`dish_id` as `int` also means `/orders`-style path mistakes are the router's business, below.)

Look at the POST handler once more with fresh eyes:

```python
@orders_router.post("", status_code=201)
async def place_order(new_order: NewOrder, response: Response):
    order, reason = await orders_service.place(new_order)
    ...
```

By the time this runs, `new_order` is a `NewOrder`: `dish_id` an integer, `quantity` a positive integer, anything else the client sent already dropped. The service receives that same typed object. There is no raw body anywhere downstream to re-check, trim or distrust — the clean data is the only data there is.

## Validation is not business rules
<!-- bite: fcb43121-3200-4323-86f3-a1d99b62739a -->

Notice what's **not** in `NewOrder`: "no more than 20 plates". That rule lives in `app/orders/service.py`, and it should stay there. Why?

1. **Validation asks: is this a sensible request?** Is `quantity` a whole number? Is `dish_id` there? Anyone could answer that by looking at the request alone.
2. **Business rules ask: can we do this, right now?** Is the dish available? Is 20 plates our limit? Answering needs knowledge of the business, and sometimes the database.

Rules change for business reasons. When Mama says "for owambe season, 50 plates", that's one line in the service, not a hunt through models. And the rule still holds if orders ever come from somewhere other than this route, like a background job or the GraphQL API in [[backend/frameworks/fastapi/06-other-ways-to-talk/052-graphql-1|GraphQL 1]].

That's also why the answers differ — and here FastAPI's choice shows: door and service both 422, told apart by `code`:

| Problem | Example | Status | Code |
|---|---|---|---|
| Fails the door | `quantity: "two"`, `quantity: 0`, missing `name` | 422 | `validation_failed` |
| Breaks a business rule | 25 plates (`too-many-plates`), a finished dish (`dish-unavailable`) | 422 | the rule's own code |
| Thing doesn't exist | dish 999 | 404 | `dish-not-found` |

A client reading `validation_failed` knows "my code sent garbage, fix the code". Reading `too-many-plates` knows "the request was fine, but the answer is no, show the user why". Same status, different machine-readable code — which is why [[backend/frameworks/fastapi/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]] makes `code` a first-class field.

## Seeing which status
<!-- bite: e87b9b07-82f3-4f33-bfc3-f7581c79ea45 -->

Here is the order Mama Put's code checks things for `POST /orders`, and the answer each failure gets. The door checks the shape; everything after it is the service.

![Choosing the status for POST /orders in the order the code checks: malformed input is 422 validation_failed at the door; in the service more than 20 plates is 422 too-many-plates, a dish that does not exist is 404, a finished dish is 422 dish-unavailable; otherwise 201 Created](../../../images/fa-status-choice.svg)

## The Python in this lesson
<!-- bite: 5fe37f78-bfb7-4944-a425-df1e0dfe2b45 -->

1. **`RequestValidationError`**: This is the exception FastAPI raises when a parameter fails validation, *before* your handler runs. Registering a handler for it is how one function answers every door refusal in the app.
2. **`exc.errors()`**: Each issue is a dictionary with `type`, `loc`, `msg` and `input`. This lesson reads `loc` and `msg` and deliberately drops `input` (echoing back what a client sent, field by field, is noise they don't need).
3. **`loc[0]` and `".".join(str(part) for part in loc[1:])`**: `loc` is a tuple like `("body", "items", 0, "quantity")`. The first item is the source; joining the rest with dots gives `"items.0.quantity"` — our `path`. Non-text parts (`0`) become text with `str(...)`.
4. **`JSONResponse(..., media_type="application/problem+json")`**: Builds a response with an explicit content type. Problem details has its own media type by standard, so clients can recognise the shape by header, not just by guessing at the body.
5. **`app.exception_handler(RequestValidationError)(validation_problem)`**: In the factory this is a call, not a decorator: `app.exception_handler(...)` returns a registrar, and calling it with the function registers it. The `@app.exception_handler(...)` decorator form works in a module that already has its `app`; the factory uses the call form, as with middleware.

## Common mistakes
<!-- bite: 451a7621-e84f-4e1c-a8d8-5e871186f09f -->

1. **Validating twice.** Parsing the body again inside the handler with `model_validate(await request.json())` re-does the door's work and can disagree with it. Take the typed parameter FastAPI hands you.
2. **Skipping validation failures in tests.** A route tested only with perfect bodies tests half the door. Send the malformed ones too; the shape is part of the contract.
3. **Putting business rules in models.** `Field(le=20)` on quantity would put Mama's owambe-season rule in the schema, where a background job calling the service directly would never see it enforced... and would also mislabel a business refusal as `validation_failed`. Shape at the door, rules in the service.
4. **Answering each route's refusals locally.** A `try`/`except RequestValidationError` in one handler gives one route a different shape from the rest. The registered handler is the one shape; routes stay refusal-free.

## Check your understanding
<!-- bite: 9bb0a8b3-7dc3-4973-a31f-16b3c5b1da94 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f1f33444" -->
   Mama Put limits an order to 20 plates. A customer orders 30 plates of jollof. Which part refuses it, and with what answer?

   - [x] `orders/service.py`, with 422 and code `too-many-plates`
   - [ ] The `NewOrder` model at the door, with 422 `validation_failed`
   - [ ] The `NewOrder` model at the door, with 400
   - [ ] `orders/service.py`, with 400

   <details><summary>Answer</summary>

   30 is a sensible positive whole number, so it passes the door. The 20-plate limit is a business rule, so the service refuses it — with 422, but code `too-many-plates`, not `validation_failed`.

   </details>

2. <!-- q: exact id="4a49a982" answer="422" -->
   The same order arrives with `"quantity": "two"`. What status does the client get, and from which part of the app?

   <details><summary>Answer</summary>

   422, from the door. Text cannot become the annotated `int`, so FastAPI refuses before the handler runs, and the registered handler answers problem details with code `validation_failed` and an `errors` entry naming `quantity` in the body.

   </details>

3. <!-- q: mcq id="d2750db8" -->
   A client sends `POST /orders` with `{"dish_id": 1, "quantity": "two"}`. What does the `place_order` handler observe?

   - [x] Nothing: it never runs. Validation refuses the request first.
   - [ ] `new_order.quantity` as the text `"two"`, to check itself
   - [ ] `new_order` as `None`, because parsing failed
   - [ ] The handler runs, and FastAPI answers 422 only if the handler also fails

   <details><summary>Answer</summary>

   In FastAPI the typed parameter is parsed before the handler is called. A failed parse means the handler is never invoked — the refusal is the door's, shaped by the one registered handler.

   </details>

4. <!-- q: open id="82232b70" -->
   Why register one `RequestValidationError` handler in the factory instead of answering refusals inside each route?

   <details><summary>Answer</summary>

   One shape, one place. Every route's door refusal gets the identical problem document, and no route can forget a case or improvise its own wording. Routes then contain only the happy path.

   </details>

5. <!-- q: open id="9ecb00b1" -->
   Both a door refusal and a too-many-plates refusal answer 422 in Mama Put API. How does a client tell them apart, and why not rely on the status alone?

   <details><summary>Answer</summary>

   By the problem's `code`: `validation_failed` (with an `errors` list) means "fix the request shape"; `too-many-plates` means "the request was fine, the answer is no". The status groups them as unprocessable input; the code carries the actionable distinction programs branch on.

   </details>

## Practice
<!-- bite: 49f160e8-7ffe-468f-8937-25d9f99b303c -->

1. Add an optional `note` to orders, text up to 200 characters, like "no pepper, please": a field on `NewOrder`, carried onto `Order`, and stored by the repositories your service already calls.
2. Confirm every orders refusal with curl: `quantity: "two"`, `quantity: 0`, a 201-character note, `status: "cooking"` on the status patch, and 25 plates.

**Done when** the first four answer 422 `validation_failed` listing the offending field (the status one naming `status` in the body), 25 plates answers 422 with code `too-many-plates`, and a valid order with a note still gets 201.

## Your project so far
<!-- bite: 79c322f7-6fd1-4c4b-b0ad-ec3c3cd8cab1 -->

```text
mama-put/
└── app/
    ├── factory.py        ← now also registers the validation handler
    ├── menu/ · orders/   ← models tightened (orders: quantity > 0 at the door)
    └── shared/
        ├── errors.py     ← NEW: validation_problem() dresses every door
        │                   refusal as a 422 problem document
        ├── log_requests.py · kitchen_only.py
        └── ...
```

Only the changed files are shown. Every refusal at the door now wears Mama Put's shape — but look at the rest of the app: services still return `(None, reason)` tuples for routes to unpack, success answers are bare objects, and the app's other errors still say things differently.

## Before moving on
<!-- bite: d1b758ed-1809-41c1-90d7-7748803356a5 -->

Nothing gets past the door now without matching a model, and what gets through is typed all the way down. Every door refusal is one 422 problem document with every problem listed.

But look at the error answers in our app. A door refusal gives a problem document. `load_dish` gives `{"error": "Dish not found"}` (until Errors 1 retires it). The orders route turns service reasons into `{ "detail": "dish-unavailable" }`. A crash gives `{ "error": "Something went wrong" }`. And successful answers are bare arrays and objects. Several kinds of failure, several ways of saying it, and a client has to know them all.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]. Every response, good or bad, gets one shape, and the "turn this problem into a status" code moves into one handler system.

## Related
<!-- bite: a51e9a7c-22cd-4594-95c0-86e512b98586 -->

- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] — the idea in any framework
- [[backend/frameworks/fastapi/02-the-core-backend/007-validation-1|Previous: Input Validation 1]]

## About this lesson
<!-- bite: a49098d7-1d42-4290-a85a-4780f9cf61e8 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/008-validation-2|Input Validation 2]] in FastAPI idiom, and not run. The decision carried from Input Validation 1 is applied here: door refusals keep FastAPI's native **422** (not Express's 400), dressed in the problem-details shape by one registered `RequestValidationError` handler. Live-check risks: the handler registration form in the factory, `loc` shapes for query/path/body sources, and malformed-JSON arriving as a validation issue.
- **Level:** Intermediate. Lesson 08, part 2 of 2 on input validation, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers the single validation handler with its 422 problem shape, typed parameters as the per-route check, and the line between validation failures (`validation_failed`) and business rules (their own codes, also 422).
