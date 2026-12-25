---
id: aab0cd19-355e-40a5-8281-196109b1e700
---

# Input Validation 1: Describing Good Input

**Input validation means checking everything a client sends (the body, the path parameters and the query string) before your code uses it, and refusing the request if it's wrong.**

## Before you start
<!-- bite: d68c484c-57b4-4d64-b844-7d44db79c0c6 -->

You should have the wired-up app from [[backend/frameworks/fastapi/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]]: factories, `create_app(menu_service, orders_service)` in `app/factory.py`, `build_services()` in `app/main.py`, and the staff key arriving through your practice's `create_kitchen_only(staff_key)`.

After this lesson you will be able to:

1. Describe the shape of good input with a Pydantic model: fields, types and limits.
2. Read what parsing gives back: a clean typed model, or a list of every problem at once.
3. Say why one model is both the schema and the type, with nothing to keep in step.
4. Coerce text from the URL into a real boolean or number, on purpose.

## What input validation is
<!-- bite: 32d01382-a2f7-463b-9ab8-effa181c155c -->

Our app is wired up cleanly inside, but it still believes most of what a client sends. So how do we describe what good input looks like, so a program can check it? With a model. Every form you've filled online that said "please enter a valid email" was doing a small part of this. The backend has to do it too, and more strictly, because anyone can send a request straight to your API without going through any form at all.

This is part 1 of 2. Here we strengthen the **models**, the descriptions of good input, and try them on their own. In part 2 we give the refusal Mama Put's own shape, and draw the line between validation and business rules.

## Where we stopped
<!-- bite: 0501d136-3992-407f-b234-1fd74ad81d44 -->

Back in [[backend/frameworks/fastapi/02-the-core-backend/003-routing|Routing]] we left a hole on purpose, and it is still there. FastAPI's first models already refuse a missing `name` or a text price (the door exists), but they let nonsense values sail through:

```bash
curl -X POST http://127.0.0.1:8000/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: jollof123" \
  -d '{"name":"   ","price_naira":-5,"id":999}'
```

Predict what's on the menu afterwards, then run `curl http://127.0.0.1:8000/menu` and look.

There's a dish with a three-spaces name and a price of −5 naira. Our code believed every word that arrived in the right *shape*. Now imagine that dish reaching a receipt, or a Paystack payment for −5 naira. Wiring made the inside of the app clean. Validation guards the door.

## Think of it like this
<!-- bite: bfd62a77-8edc-4887-91cf-4ff78072f61b -->

Mama Put has a rule at the counter: before an order goes to the kitchen, the helper reads it back. "One plate of jollof, two meat, no pepper. Is that right?" If the customer says "one plate of... something nice", the helper doesn't send that to the kitchen. She says "please, which food?" and waits for a proper order.

Validation is that helper. The kitchen (your services) only ever sees orders that make sense.

**Where the picture stops working.** The helper can ask follow-up questions. An API can't; it answers once. So when it refuses, it must say *everything* that's wrong in one go, not just the first problem, or the client has to try again and again.

## Terms used in validation
<!-- bite: 0d3de71c-8c49-4c90-849e-5347174246c6 -->

1. **Model**: This is also called a **schema**. It is a description of what good input looks like: which fields, what type each one is, and any limits like "at least 1 character". We write models with a library called **Pydantic**, and in FastAPI the model is the schema.
2. **Parsing**: This is checking a value against a model and, if it passes, getting back a clean typed object. Pydantic parses rather than just checks: it gives you back *new* data you can trust, not a yes or no.
3. **Coercion**: This is turning a value from one type into another on purpose, like the text `"true"` from a query string into the boolean `True`, or the text `"2000"` from a query string into the integer `2000`.
4. **Stripping**: This is dropping fields the model doesn't mention. If a client sneaks in `"id": 999`, it never reaches your handler, because the handler only receives the declared fields. (Keeping the field and refusing would also work; Mama Put strips, as Pydantic does by default.)
5. **Issue**: This is one thing that's wrong with the input, like "name: field required". A failed parse gives a list of issues, every one of them, at once.
6. **422 Unprocessable Content**: This is the status for "your request was well-formed, but the content doesn't pass". It is FastAPI and Pydantic's native answer for input that fails validation, and the next section says why Mama Put keeps it.

## Step 1: one decision, said out loud: 422, in our shape
<!-- bite: 2827771d-a82a-4c8c-8a6b-b234ec27fa3f -->

Here is a choice every framework subject makes differently, and Mama Put makes it once, on purpose.

When the door refuses input, **Express answers 400** (its own handler maps the failure there). **FastAPI answers 422**, natively, before your handler runs — that is the status its OpenAPI document publishes, the one generated clients expect, and the one Pydantic's errors are phrased for.

Mama Put's rule in this subject: **keep the 422, take the shape.** The status stays FastAPI's; the body becomes ours in Input Validation 2, where a custom exception handler rewrites FastAPI's stock refusal into the same problem-details shape every other error in this API will wear. The door and the services will then both answer 422 — distinguished not by status but by `code`: `validation_failed` at the door, `too-many-plates` and friends in the services. Validation 2 draws that line properly.

Why not remap 422 to 400 to match Express? Because the status is part of the published contract (the `/docs` page and any generated client would say 422 while the server answered 400), and because 422 is honestly the better fit here: the request was readable JSON, well-formed — its *content* failed the rules for what a dish is. What must be consistent is the shape a client parses, not which framework's default status won. One shape, chosen once, stated here so nothing later quietly disagrees.

## Why validate at the door, and only there
<!-- bite: e45610a0-2263-4b13-8b03-36b5b2a52320 -->

You could check fields inside the service, or inside the repository, or everywhere. Don't. Check **once, at the edge**, as the request comes in, and then trust the data everywhere inside.

That's the same idea as the helper at the counter. If the kitchen had to double-check every order too, nobody would cook. And because the model gives back a *typed* value, the trust carries inward for you: once something is a `NewDish`, every function that receives it knows the name is text and the price is a positive number.

![Validation at the door: the request body becomes a clean typed NewDish model, or FastAPI refuses it with every problem listed at once and the handler never runs](../../../images/fa-validation-door.svg)

This lesson strengthens the models in the yellow box. Part 2 gives the refusal Mama Put's shape.

## Step 2: strengthen the menu models
<!-- bite: 3481add9-a55d-4263-9fab-09dd0a8971e0 -->

Our models already exist — Routing declared them and Structuring a FastAPI App moved them into `app/menu/models.py`. They need limits. Replace `NewDish` and `DishPatch` there:

```python
from pydantic import BaseModel, ConfigDict, Field, model_validator

class NewDish(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=80)
    price_naira: int = Field(gt=0, le=100_000)

class DishPatch(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=80)
    price_naira: int | None = Field(default=None, gt=0, le=100_000)
    available: bool | None = None

    @model_validator(mode="after")
    def at_least_one_field(self):
        if not self.model_fields_set:
            raise ValueError("Send at least one field to change")
        return self
```

(`Dish` itself — the stored dish — keeps its plain fields. It describes what we *send*, and a stored dish that somehow broke these rules should blow up in testing, not be silently re-validated on every read.)

Read it like a sentence: "a new dish has a `name`, text with spaces trimmed off, at least 1 and at most 80 characters after trimming, and a `price_naira`, a whole positive number no bigger than 100,000".

Every limit is there for a reason. `str_strip_whitespace` plus `min_length=1` stops `"   "` counting as a name — it trims to `""`, then fails the minimum. `max_length=80` stops someone sending a 10-megabyte name that fills your database. `gt=0` refuses the −5 from this lesson's first curl. `le=100_000` catches a typo like `1500000` before a customer sees it. The underscore in `100_000` is only for your eyes; it's the number 100000, written so you can count the zeros.

Notice what did **not** change: `NewDish` is still the class `menu_service.add()` takes. The strengthened model is the same name in the same file, so no service or routes file changes at all. That is the quiet win of "one schema, one type" in Python: the Pydantic model *is* the type. There is no second copy to drift away from it, the way Express had to infer a type from a schema. Change a limit here and every annotation that says `NewDish` means the new thing, everywhere, instantly.

## Step 3: try the models on their own
<!-- bite: 54b61563-ea2a-49f1-a36f-8e45b22a13f8 -->

Before trusting them in routes, parse some bodies in a scratch run (`uv run python scratch.py` in the project root, deleted afterwards):

```python
from pydantic import ValidationError

from app.menu.models import NewDish

good = NewDish.model_validate({"name": "  Ofada rice ", "price_naira": 2000, "id": 999})
print(good.model_dump())
# {'name': 'Ofada rice', 'price_naira': 2000}

try:
    NewDish.model_validate({"price_naira": "free"})
except ValidationError as err:
    print(err.errors())
# [ {'type': 'missing', 'loc': ('name',), 'msg': 'Field required', 'input': {'price_naira': 'free'}},
#   {'type': 'int_parsing', 'loc': ('price_naira',), 'msg': 'Input should be a valid integer, unable to parse string as an integer', 'input': 'free'} ]
```

Look closely at the first result. The name came back trimmed. And `id` is **gone**: a Pydantic model keeps only its declared fields, so a client can't set fields you never meant them to set, like an `id`, or later a `role: "admin"`. That kind of attack has a name, **mass assignment**, and declared-fields-only shuts it down for free.

The second result lists **both** problems at once, each with where it is (`loc`), what happened (`type`, `msg`) and what was sent (`input`). That's the helper saying everything that's wrong in one go. (The exact wording of Pydantic's `msg` strings can change between versions. The `loc`/`type` shape won't, and part 2 builds our answer from those.)

One more check worth running in the scratch file: `NewDish.model_validate({"name": "Suya", "price_naira": "1500"})`. It succeeds with `price_naira` as the **integer** 1500 — Pydantic coerces a numeric text in lax mode. For a JSON body that's a kindness clients rarely need; for query strings (next section) coercion is the whole job, because everything in a URL is text.

## Step 4: coercion for path and query values
<!-- bite: a83b24d2-21cd-4610-85f7-5cc3c04eae76 -->

Models check bodies. Path and query values arrive as **text**, and FastAPI's annotations coerce them before your handler runs — Routing already used the first two of these, and now you can name what they were:

1. **`dish_id: int`** — the path slot becomes the `int` *converter*: `/menu/2` hands you the number `2`, and `/menu/abc` never matches the route at all.
2. **`available: bool | None = None`** — the query text `"true"` becomes the boolean `True`; `?available=maybe` is refused at the door (422) and the handler never runs.
3. **`max_price: int | None = Query(default=None, gt=0)`** — the same coercion for a number, with a limit attached: `?max_price=2000` hands you the integer `2000`, and `?max_price=cheap` (or `0`, or `-5`) is a 422 naming `max_price`.

The pattern to remember: **the annotation is the coercion instruction.** You never call `int(...)` or compare against the text `"true"` in a handler again. If a value can't convert, or converts but breaks its `Field` limits, the refusal happens at the door by 422 — part 2's job is only to dress that refusal in Mama Put's shape.

## The Python in this lesson
<!-- bite: 671dc4a9-e86f-4603-b68a-988a348bcae1 -->

1. **`Field(min_length=1, max_length=80)`**: `Field` attaches extra rules to a field beyond its type: length limits for text, `gt`/`le` for numbers. The annotation (`str`) says the type; the `Field(...)` says the constraints, and Pydantic enforces both.
2. **`model_config = ConfigDict(str_strip_whitespace=True)`**: This class-level setting (a `ConfigDict` is Pydantic's settings object) tells every text field in the model to trim surrounding whitespace before checking. It applies model-wide, so each field doesn't repeat it.
3. **`str_strip_whitespace` + `min_length=1` together**: Stripping alone would turn `"   "` into `""` and accept it. The minimum length is what then refuses it. The two settings are a pair.
4. **`@model_validator(mode="after")`**: A decorator that registers a method to run after the fields are parsed. It receives the finished `self` and can refuse the whole model — here, a patch that changed nothing.
5. **`self.model_fields_set`**: The set of field names that were actually *sent*. A field present with value `None` counts as sent; a field left at its default does not. `exclude_unset` in Routing used the same set.
6. **`raise ValueError("...")` inside a validator**: Raising inside a validator is how a model-level rule says no; Pydantic collects it as an issue for the model as a whole.

## The Python in this lesson, continued
<!-- bite: 40ede481-024d-4665-9958-e1e60196d1d1 -->

The rest of the Python this lesson used.

7. **`NewDish.model_validate({...})`**: The classmethod that runs the full parse: build a `NewDish` from raw data, or raise `ValidationError`. FastAPI calls this for you on body parameters; calling it yourself is how you reuse a schema outside a route.
8. **`err.errors()`**: Returns the list of issue dictionaries (`type`, `loc`, `msg`, `input`). This is the raw material part 2 turns into our problem shape.
9. **`good.model_dump()`**: Turns the model back into a plain dictionary of its declared fields — which is also proof `id` never entered it.

## Your project so far
<!-- bite: 355dcac6-f031-4a03-817f-cb64b7836573 -->

```text
mama-put/
├── pyproject.toml                  ← unchanged (Pydantic comes with FastAPI)
└── app/
    ├── menu/
    │   ├── models.py               ← STRENGTHENED: NewDish and DishPatch now
    │   │                             carry limits, trimming and the at-least-one rule
    │   ├── repository.py · service.py · routes.py   ← unchanged: they already
    │   │                             speak in NewDish, so they inherit the rules
    │   └── ...
    └── ...                         ← unchanged until part 2
```

The models now describe good input properly, but the refusal still wears FastAPI's stock shape, and no route has the orders models tightened yet. Part 2 fixes the shape.

## Common mistakes
<!-- bite: 307031cf-9de3-41e8-87ea-197a938db8ad -->

1. **Limits on the type but not the length.** A `str` field with no `max_length` lets someone post a novel as a dish name. Every text field gets a maximum.
2. **Forgetting the trim before the minimum.** `min_length=1` alone happily accepts `"   "` (three characters). `str_strip_whitespace=True` is the other half of the rule.
3. **Trusting the frontend's checks.** The frontend checks are for a nice experience. Anyone can skip them with `curl`. The backend checks are the real ones.
4. **Hand-converting URL text in handlers.** `if raw == "true"` in every handler duplicates what the `bool` annotation already does, worse. Annotate, and let the door convert.

## Check your understanding
<!-- bite: 54289416-9152-4ec4-b093-181e07e9533f -->

Try each one before you open the answer.

1. <!-- q: mcq id="8f5ace76" -->
   A model is `NewDish` with `str_strip_whitespace=True`, `name: str = Field(min_length=1, max_length=80)` and `price_naira: int = Field(gt=0)`. A client sends `{ "name": " Suya ", "price_naira": 800, "available": false }`. What does the parsed model hold?

   - [x] `name="Suya"`, `price_naira=800` — and nothing else; `available` never enters the model
   - [ ] `name=" Suya "`, `price_naira=800`, `available=False`
   - [ ] `name="Suya"`, `price_naira=800`, `available=False`
   - [ ] Nothing: the parse fails because of `available`

   <details><summary>Answer</summary>

   The name is trimmed, and `available` is dropped because the model doesn't declare it — a handler only ever receives declared fields. That is what stops mass assignment.

   </details>

2. <!-- q: mcq id="7e3a8df4" -->
   A handler takes `available: bool | None = None` for `GET /menu?available=true`. Why does the annotation say `bool` and not `str`?

   - [x] Query values are always text; the `bool` annotation coerces `"true"` to `True` (and refuses `"maybe"` at the door)
   - [ ] FastAPI has no string query parameters
   - [ ] `bool` is faster to parse
   - [ ] `str` would make the parameter required

   <details><summary>Answer</summary>

   Everything in a URL is text. The annotation is the coercion instruction: `bool` converts `"true"`/`"false"` into real booleans and refuses anything else before the handler runs.

   </details>

3. <!-- q: exact id="473fe9fb" answer="2" accept="two" -->
   `NewDish` (required `name` and `price_naira`) parses `{ "price_naira": "free" }`. How many issues are in the failed result?

   <details><summary>Answer</summary>

   Two: `name` is missing and `price_naira` cannot be parsed as an integer. Pydantic reports every problem at once, not just the first.

   </details>

4. <!-- q: gap id="042407d9" answers="whitespace" -->
   Text fields trim themselves before any length check runs because the model sets `ConfigDict(str_strip___=True)`.

   <details><summary>Answer</summary>

   `str_strip_whitespace=True`. Paired with `min_length=1`, it makes a spaces-only name fail: trimmed to `""`, then refused by the minimum.

   </details>

5. <!-- q: open id="c3a039cc" -->
   Why does every text field in a model get a `max_length`, such as `max_length=80` on a dish name?

   <details><summary>Answer</summary>

   Without a limit, anyone can post a name megabytes long that fills the database and slows every page that shows it. A maximum costs nothing and closes that door.

   </details>

## Practice
<!-- bite: 86baf72d-110a-4013-aea9-9fe0f25a805c -->

1. Add `max_price` to the menu list route: a query parameter `max_price: int | None = Query(default=None, gt=0)`, carrying through `menu_service.list` so `GET /menu?max_price=2000` lists only dishes at or below that price. (The service's `list` gains a second optional argument; the routes file is the only other change.)
2. In a scratch run, `model_validate` these bodies with the strengthened `NewDish`/`DishPatch` and print the results or errors: `{"name": "   ", "price_naira": 100}`, `{"name": "Suya", "price_naira": 0}`, `{}`, and `{"price_naira": 1400}` against `DishPatch`.

**Done when** `?max_price=2000` filters, `?max_price=cheap` and `?max_price=0` are refused at the door naming `max_price`, the first two scratch bodies fail, the empty patch fails with “Send at least one field to change”, and `{"price_naira": 1400}` parses to a patch holding only that field.

## Before moving on
<!-- bite: ed2ca1f0-88fe-4bb5-9ea2-36225a89098a -->

You can describe good input as a model, read what parsing gives back, and turn URL text into real types on purpose. The refusal status is decided: FastAPI's 422.

But a tightened model alone still answers in FastAPI's stock shape (`{"detail": [...]}`), and every other error in the app still says things differently. The bad request from the start of this lesson now gets refused — by a shape none of our other errors wear.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/008-validation-2|Input Validation 2: Checking Every Request]]. One handler dresses every door refusal in Mama Put's problem shape, and the line between bad input (422 at the door) and a broken business rule (422 in the service, different code).

## Related
<!-- bite: 09324c68-c580-4ce8-8000-f28995571c38 -->

- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] — the idea in any framework
- [[backend/frameworks/fastapi/02-the-core-backend/006-wiring-dependencies|Previous: Wiring Dependencies]]

## About this lesson
<!-- bite: 86f0f33d-352b-4990-ae40-a629f9039033 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/007-validation-1|Input Validation 1]] in FastAPI/Pydantic idiom, against the wired-up state of [[backend/frameworks/fastapi/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]], and not run. Claims to verify on the live run: `ConfigDict(str_strip_whitespace=True)` behaviour with `min_length=1`, optional-field constraints skipping `None`, and the exact `ValidationError.errors()` message wording (the `loc`/`type` shape is the contract part 2 builds on). Live check 99 covers this batch's first lessons.
- **Level:** Intermediate. Part 1 of 2 on input validation, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers Pydantic models as schemas, parsing versus checking, stripping unknown fields (mass assignment), limits and trimming, coercion for query and path values, and the stated decision to keep FastAPI's 422 door status in Mama Put's own problem shape.
