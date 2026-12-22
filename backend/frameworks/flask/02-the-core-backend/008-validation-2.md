---
id: eea9e9c0-bf69-4929-9ae5-abf06f3b08f8
---

# Input Validation 2: Checking Every Request

**Checking a request means running each piece of it (the body and the query string; path parameters are already handled below) through its model before the view does anything else, and stopping with a 400 if any piece fails.**

## Before you start
<!-- bite: 540148c2-aa88-4863-9cb9-0d6d0921421e -->

You should have the models from [[backend/frameworks/flask/02-the-core-backend/007-validation-1|Input Validation 1]]: `NewDish`, `DishChanges` and `ListMenuQuery` in `app/menu/schemas.py` (plus `max_price` from its practice).

After this lesson you will be able to:

1. Check the body and the query string of a request, and answer 400 with a clear list of what's wrong.
2. Get a properly typed value out of validation, so the rest of your code can trust it.
3. Tell apart a validation problem (400) from a broken business rule (422).

## What checking a request means
<!-- bite: 39d9496f-5001-4f1b-bf26-cc1289666707 -->

In part 1 we wrote the menu models, but no route uses them yet. So how does every route check its input in one line, and what should the client hear when it's wrong?

This is part 2 of 2 on validation. We write one small helper per piece, use it in every route, and then draw the line between a request that's badly formed and one that's fine but breaks a business rule.

## Where we stopped
<!-- bite: d8cc8f05-dbe6-4817-9572-576c04ccc195 -->

Part 1 ended with models that protect nothing yet. This request still gets a dish with no name and a price of `"free"` onto the menu:

```bash
curl -X POST http://127.0.0.1:5000/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: jollof123" \
  -d '{"price_naira": "free", "available": "maybe", "id": 999}'
```

By the end of this lesson it gets a 400 that names both problems, and nothing reaches the service.

## A small validation helper
<!-- bite: 98b0e4a2-f340-4719-9166-39ff3b9b224b -->

We'll check input in many routes, and every time a check fails the answer is the same: 400 with the list of issues. So write it once. `app/shared/validate.py`:

```python
from flask import request
from pydantic import BaseModel, ValidationError as PydanticValidationError


class ValidationFailed(Exception):
    """The request did not match its model. Carries every issue."""

    def __init__(self, issues):
        super().__init__("The request is not valid")
        self.issues = issues


def validate(model: type[BaseModel], value, where: str):
    try:
        return model.model_validate(value)
    except PydanticValidationError as exc:
        raise ValidationFailed(
            [
                {
                    "in": where,
                    "path": ".".join(str(part) for part in issue["loc"]),
                    "message": issue["msg"],
                }
                for issue in exc.errors()
            ]
        ) from exc


def parse_body(model: type[BaseModel]):
    return validate(model, request.get_json(), "body")


def parse_query(model: type[BaseModel]):
    return validate(model, request.args.to_dict(), "query")
```

It does one thing per call: parse, and either give back the clean typed value or **raise** a `ValidationFailed` that carries every issue and says where it was (`body` or `query`).

Two deliberate choices to notice. First, `parse_body` calls `request.get_json()` *without* `silent=True`, on purpose: malformed JSON and a wrong content type then raise Flask's own 400 and 415 HTTPExceptions, which Errors and Structured Responses 2 will shape into the problem format through the same error handler. Inside this lesson they still surface as Flask's default HTML — that wart is named here and fixed there, not hidden. Second, there is no `parse_params`: Flask's `<int:dish_id>` converter already guarantees an integer argument, so `/menu/abc` simply matches no int route. Express needed a regex schema for ids because its router hands over raw text; Werkzeug's converters do that job here, and pretending otherwise would duplicate the check.

Why raise instead of answering 400 right there? Because `parse_body` is called from inside views, and raising lets us answer in one place. Flask routes any exception a view raises to a registered error handler, so teach the app about this one kind of error inside `create_app()` in `app/main.py`:

```python
    @app.errorhandler(ValidationFailed)
    def handle_validation_failed(exc):
        return jsonify(error="The request is not valid", issues=exc.issues), 400
```

## Using it in the menu routes
<!-- bite: c697d7f6-c6b6-4692-b646-2fc8581c8c17 -->

Inside `create_menu_blueprint` in `app/menu/routes.py`, the views gain one line each and read only the clean result:

```python
    @menu_bp.get("")
    def list_menu():
        query = parse_query(ListMenuQuery)
        wanted = query.available
        dishes = menu_service.list(wanted)
        if query.max_price is not None:
            dishes = [dish for dish in dishes if dish["price_naira"] <= query.max_price]
        return dishes
```

```python
    @menu_bp.post("")
    @kitchen_only
    def add_dish():
        dish_in = parse_body(NewDish)
        dish = menu_service.add(dish_in.name, dish_in.price_naira)
        return jsonify(dish), 201, {"Location": f"/menu/{dish['id']}"}
```

```python
    @menu_bp.patch("/<int:dish_id>")
    @kitchen_only
    @load_dish
    def change_dish(dish_id):
        changes = parse_body(DishChanges)
        menu_service.change(g.dish["id"], changes.model_dump(exclude_unset=True))
        return g.dish
```

Look at the POST view. `dish_in` is a `NewDish`: its `name` is trimmed text, its `price_naira` is a strict int. After that one line, the view is holding clean data, and so is the service it passes fields to. The raw `request.get_json()` dict is never read again — using it after validating would throw away the trimming and the stripping, which is the whole point.

Now send the bad request from the start of the lesson again:

```bash
curl -s -X POST http://127.0.0.1:5000/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: jollof123" \
  -d '{"price_naira": "free", "available": "maybe", "id": 999}'
```

```json
{
  "error": "The request is not valid",
  "issues": [
    { "in": "body", "path": "name", "message": "Field required" },
    { "in": "body", "path": "price_naira", "message": "Input should be a valid integer" }
  ]
}
```

400, both problems listed, and nothing reached the service. `available` and `id` were simply dropped. (The exact wording of pydantic's messages can change between versions. The shape won't.) And the Routing hole from [[backend/frameworks/flask/02-the-core-backend/003-routing|Routing]] closes in the same breath: `GET /menu?available=maybe` now answers this same 400 shape with one issue at `available` in the `query`, instead of silently listing unavailable dishes. Forgetting the body entirely also gets one clear 400 — an absent or empty JSON body fails the model's required fields (or, with no JSON content type at all, Flask's own 415 from `get_json()`, which part 2 of Errors shapes properly).

## Validation is not business rules
<!-- bite: 3bc1a826-f851-4978-b00c-bd8b3506660f -->

Now the orders. Here's the model:

```python
# app/orders/schemas.py
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt


class PlaceOrder(BaseModel):
    model_config = ConfigDict(extra="ignore")

    dish_id: StrictInt = Field(gt=0)
    quantity: StrictInt = Field(gt=0)
```

Notice what's **not** there: "no more than 20 plates". That rule lives in `orders/service.py` (`place` returns `"bad-quantity"` above 20), and it should stay there — in this subject's current shape the routes still turn the service's reasons into statuses, as they have since Structuring a Flask App. Why keep the limit out of the schema?

1. **Validation asks: is this a sensible request?** Is `quantity` a whole number? Is `dish_id` there? Anyone could answer that by looking at the request alone.
2. **Business rules ask: can we do this, right now?** Is the dish available? Is 20 plates our limit? Answering needs knowledge of the business, and sometimes the database.

Rules change for business reasons. When Mama says "for owambe season, 50 plates", that's one line in the service, not a hunt through models. And the rule still holds if orders ever come from somewhere other than this route, like a background job or the GraphQL API in [[backend/frameworks/flask/06-other-ways-to-talk/052-graphql-1|GraphQL 1]].

That's also why the answers differ:

| Problem | Example | Status |
|---|---|---|
| Malformed input | `quantity: "two"`, `?available=maybe` | 400 Bad Request |
| Breaks a business rule | 25 plates, or a finished dish | 422 Unprocessable Content |
| Thing doesn't exist | dish 999 | 404 Not Found |

A client reading 400 knows "my code sent garbage, fix the code". A client reading 422 knows "the request was fine, but the answer is no, show the user why".

## Seeing which status
<!-- bite: 512d9a32-c49d-460e-a066-57f5cd3ec5b2 -->

Here is the order Mama Put's code checks things for `POST /orders`, and the status each failure gets. The door checks the shape; everything after it is the service.

![Choosing the status for POST /orders in the order the code checks: malformed input is 400 at the door; in the service more than 20 plates is 422 too-many-plates, a dish that does not exist is 404, a finished dish is 422 dish-unavailable; otherwise 201 Created](../../../images/fl-status-choice.svg)

## The Python in this lesson
<!-- bite: 3dec0b4b-d42f-450d-b368-b09c607af7d0 -->

1. **`class ValidationFailed(Exception)`**: A class extending Python's base `Exception`. Raising it with `raise ... from exc` chains it to the pydantic error that caused it, so a traceback shows both. Views never catch it; Flask's error handler does.
2. **`def validate(model: type[BaseModel], ...)`**: One function for every model. `type[BaseModel]` says "a model class" — the class itself is passed in, and `model.model_validate(...)` is called on it. The return value is an instance of *that* class, whichever one you passed.
3. **`".".join(str(part) for part in issue["loc"])`**: Pydantic reports where a problem is as a tuple like `("price_naira",)`. Joining its parts with dots gives the flat path string clients can read: `"price_naira"` here, `"items.0.quantity"` for a nested one.
4. **`request.get_json()` vs `request.get_json(silent=True)`**: Without `silent`, malformed JSON raises Flask's 400 and a wrong content type raises 415 — the door helper *wants* those raised, because the errors lesson shapes them centrally. `silent=True` (Routing's PATCH) swallows them into `None` instead.
5. **`request.args.to_dict()`**: The query string as a plain dict of text values — exactly the shape `model_validate` consumes. Coercion (text `"true"` → `True`) happens inside the model, not in your view.
6. **`@app.errorhandler(ValidationFailed)`**: Registration by exception class. Flask looks handlers up by the raised exception's class (and its parents), so this catches `ValidationFailed` from any view or blueprint, with no decorators needed on the views themselves.

## Your project so far
<!-- bite: 73afeff7-5a2d-400e-b5e9-cce24e290747 -->

```text
mama-put/
├── pyproject.toml                  ← also depends on pydantic
├── uv.lock
└── app/
    ├── main.py                     ← create_app now registers the ValidationFailed handler
    ├── menu/
    │   ├── schemas.py              ← NewDish, DishChanges, ListMenuQuery (+ max_price)
    │   ├── repository.py
    │   ├── service.py
    │   └── routes.py               ← every route validates query or body first
    ├── orders/
    │   ├── schemas.py              ← NEW: PlaceOrder (shape only; the 20-plate rule stays in the service)
    │   ├── repository.py
    │   ├── service.py
    │   └── routes.py               ← validates the body before calling the service
    └── shared/
        ├── validate.py             ← NEW: validate(), parse_body(), parse_query(), ValidationFailed
        ├── hooks.py
        ├── kitchen_only.py
        └── errors.py               ← unchanged until the errors lessons
```

## Common mistakes
<!-- bite: f152db4b-73ac-4dec-954e-ba3b9cc9d613 -->

1. **Validating in the service as well as at the door.** Pick the door. Inside, trust the model.
2. **Using the raw `request.get_json()` after validating.** The clean data is what `parse_body` *returned*. The raw dict still has the untrimmed name and the sneaky `id`.
3. **Stopping at the first problem.** Pydantic collects all issues; make sure your 400 sends all of them.
4. **Putting business rules in models.** Shape at the door, rules in the service.
5. **Catching `ValidationFailed` in views.** Let it fly to the one handler. A view that catches and answers it itself is a second 400 shape waiting to drift.

## Check your understanding
<!-- bite: f8c90a83-0550-4d9d-8633-63cd8bcd3591 -->

Try each one before you open the answer.

1. <!-- q: mcq id="03f9373a" -->
   Mama Put limits an order to 20 plates. A customer orders 30 plates of jollof. Which part refuses it, and with which status?

   - [x] `orders/service.py` (`place`), with 422
   - [ ] The `PlaceOrder` model at the door, with 400
   - [ ] The `PlaceOrder` model at the door, with 422
   - [ ] `orders/service.py` (`place`), with 400

   <details><summary>Answer</summary>

   30 is a sensible, whole, positive number, so it passes the strict-int model. The 20-plate limit is a business rule, so the service refuses it with reason `"bad-quantity"`, which the route answers 422 — for now. Errors and Structured Responses 1 turns that reason into a thrown error class.

   </details>

2. <!-- q: exact id="48f143e0" answer="400" -->
   The same order arrives with `"quantity": -3`. What status does the client get?

   <details><summary>Answer</summary>

   400. A negative quantity isn't a sensible request at all, so the model (`StrictInt` with `gt=0`) refuses it at the door, before the service ever sees it.

   </details>

3. <!-- q: mcq id="acacf5f4" -->
   After `dish_in = parse_body(NewDish)`, a view passes the raw `request.get_json()` dict to the service instead of `dish_in`. What goes wrong?

   - [x] The clean data is what `parse_body` returned; the raw dict still has the untrimmed name and any sneaky extra fields such as `id`, so the trimming and stripping were for nothing
   - [ ] Nothing; `parse_body` mutates the dict in place
   - [ ] Flask refuses to hand out the raw dict twice
   - [ ] The service only accepts model instances and raises a type error

   <details><summary>Answer</summary>

   Validation replaces the value, it doesn't repair it. The dict still holds exactly what the client sent. Passing it on is the same as not validating.

   </details>

4. <!-- q: open id="6502e132" -->
   Why does `validate` raise a `ValidationFailed` instead of answering 400 itself?

   <details><summary>Answer</summary>

   So the answer is written in one place. `parse_body` is called from inside views deep in blueprints; raising lets Flask's error handler — registered once in `create_app()` — turn every validation failure into the same 400 shape, without each view writing its own response.

   </details>

5. <!-- q: mcq id="0d519508" -->
   A client requests `GET /menu/abc`. What happens in this Flask app, and how does that differ from the Express subject?

   - [x] No route matches: `<int:dish_id>` only accepts digits, so Werkzeug answers 404 — there is no path-parameter model to fail with a 400
   - [ ] The `DishChanges` model refuses it with a 400 about `dish_id`
   - [ ] The view runs with `dish_id="abc"` as text
   - [ ] `parse_query` catches it as a query issue

   <details><summary>Answer</summary>

   Flask/Werkzeug converters are the path check: non-digits never reach a view. Express hands raw text to handlers, so its subject validates params with a schema and answers 400. Same guard idea, different home — here the URL map does it.

   </details>

6. <!-- q: exact id="7f3106db" answer="2" -->
   `POST /menu` (with the staff key) sends `{"price_naira": "free"}`. How many entries are in the 400 answer's `issues` list?

   <details><summary>Answer</summary>

   Two: `name` is missing, and `price_naira` is not a strict integer. One trip through the door reports every problem at once.

   </details>

## Practice
<!-- bite: 206e279d-3e18-4458-8ea2-c5840c51e007 -->

1. Validate the rest of the orders routes: the `id` needs nothing (the int converter owns it), so validate the body of `PATCH /orders/<int:order_id>/status`, where `status` must be `"ready"` or `"collected"` — model it with `Literal["ready", "collected"]`.
2. Add an optional `note` to `PlaceOrder`, text up to 200 characters, like "no pepper, please", and carry it into the created order (schema, service, repository).
3. Use the `max_price` from Input Validation 1's practice in `GET /menu`: `?maxPrice=2000`… in this subject's spelling, `?max_price=2000`, lists only dishes at or below that price.

**Done when** each of these gets a 400 listing every problem: `quantity: "two"`, `status: "cooking"`, a 201-character note, `max_price=cheap`, `available=maybe`; and a valid order with a note still gets 201.

## Before moving on
<!-- bite: 97c5b694-f557-49fc-b326-b495e4073ce4 -->

Nothing gets past the door now without matching a model, and what gets through is typed all the way down — except malformed JSON itself, which still leaves as Flask's HTML page until the errors arc takes it in hand.

But look at the error answers in our app. Validation gives `{ error, issues }`. `load_dish` aborts with a description that becomes `{ error: "Dish not found" }`. The orders route turns service reasons into `{ error: "dish-unavailable" }`. A crash gives `{ error: "Something went wrong" }`. And successful answers are bare arrays and objects. Four kinds of failure, four ways of saying it, and a client has to know them all.

**Next:** [[backend/frameworks/flask/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]. Every response, good or bad, gets one shape, and services stop handing back reasons for routes to unpack.

## Related
<!-- bite: bdd77d87-f2c2-41b0-aecc-7250637f1455 -->

- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] — the idea in any framework
- [[backend/frameworks/flask/02-the-core-backend/007-validation-1|Previous: Input Validation 1]]

## About this lesson
<!-- bite: 80ce4b16-6b2e-4ef4-b832-999955e81959 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/008-validation-2|Input Validation 2]] in Flask idiom (one raising helper + a Flask error handler, where Express throws to its error middleware), and not run as a whole. Claims to verify on the live run, on this batch's live-check list: the interim 400 body shown (pydantic 2.14 issue wording), `request.args.to_dict()` feeding the query model, and Flask's own 400/415 HTML for malformed or untyped bodies until Errors 2 shapes them.
- **Level:** Intermediate. Lesson 08, part 2 of 2 on input validation, in [[backend/frameworks/flask/index|Flask]]. Covers the `validate`/`parse_body`/`parse_query` helpers with a raising `ValidationFailed`, validating query and body in every route (int converters owning path params), and the line between validation (400) and business rules (422).
