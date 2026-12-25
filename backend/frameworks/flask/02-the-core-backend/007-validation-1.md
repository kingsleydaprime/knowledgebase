---
id: 241c790e-8ae8-4a8a-8086-46ecdba79396
---

# Input Validation 1: Describing Good Input

**Input validation means checking everything a client sends (the body, the path parameters and the query string) before your code uses it, and refusing the request if it's wrong.**

## Before you start
<!-- bite: 5b819750-d460-462a-87b5-788e7f33f16f -->

You should have the wired-up app from [[backend/frameworks/flask/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]]: factories, `create_app(menu_service, orders_service)` and `build_services()` in `app/main.py`, sync repositories behind protocols, and routes that still read bodies with `request.get_json()` and trust what they find.

After this lesson you will be able to:

1. Say which validation library this subject uses, and why not the other two obvious choices.
2. Describe good input with a pydantic model, and read what `model_validate` gives back: clean typed data, or a list of every issue.
3. State Mama Put's door status for bad input — 400 — and argue why it's 400 here (and 422 in the FastAPI subject).
4. Coerce URL text into a real boolean on purpose, closing Routing's `?available=maybe` hole.

## What input validation is
<!-- bite: 32821857-5644-4ee3-bc22-60b5cb18c091 -->

Our app is wired up cleanly inside, but it still believes every word a client sends. So how do we describe what good input looks like, so a program can check it? With a schema. Flask itself gives you none — so the first job is choosing one, out loud. Every form you've filled online that said "please enter a valid email" was doing a small part of this. The backend has to do it too, and more strictly, because anyone can send a request straight to your API without going through any form at all.

This is part 1 of 2. Here we choose the guard and write the **models** — the descriptions of good input — and try them on their own. In part 2 we plug them into every route. One Flask-honest point up front: unlike FastAPI, where your type hints become the validation rules automatically, Flask declares nothing. The guard below is **our choice**, written and owned by this codebase, and everything it catches is a rule we chose to state.

## Where we stopped
<!-- bite: 66947cde-8ff6-420c-a946-12c88766a871 -->

Back in [[backend/frameworks/flask/02-the-core-backend/003-routing|Routing]] we left holes on purpose. This request still works today:

```bash
curl -X POST http://127.0.0.1:5000/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: jollof123" \
  -d '{"price_naira": "free", "available": "maybe", "id": 999}'
```

Predict what's on the menu afterwards, then run `curl http://127.0.0.1:5000/menu` and look.

There's a dish with no name, a price of `"free"`, and depending on how the repository copies fields, maybe a strange `id` too. And `GET /menu?available=maybe` silently lists the *unavailable* dishes, because Routing compared the text to `"true"` and moved on. Our code believed every word. Now imagine that dish reaching a database, a receipt, a Paystack payment for "free" naira. Wiring made the inside of the app clean. Validation guards the door.

## Think of it like this
<!-- bite: f58427f5-8d47-4214-a9de-e4cdefaefe95 -->

Mama Put has a rule at the counter: before an order goes to the kitchen, the helper reads it back. "One plate of jollof, two meat, no pepper. Is that right?" If the customer says "one plate of... something nice", the helper doesn't send that to the kitchen. She says "please, which food?" and waits for a proper order.

Validation is that helper. The kitchen (your services) only ever sees orders that make sense.

**Where the picture stops working.** The helper can ask follow-up questions. An API can't; it answers once. So when it refuses, it must say *everything* that's wrong in one go, not just the first problem, or the client has to try again and again.

## Terms used in validation
<!-- bite: d103e8aa-69ea-4e96-a569-6599209fc046 -->

1. **Model**: This is a description of what good input looks like: which fields, what type each one is, and any limits like "at least 1 character". We write models with a library called **pydantic**. (Other Python shops say "schema" for the same job — marshmallow's word.)
2. **Parsing**: This is checking a value against a model and, if it passes, getting back a clean typed copy. Pydantic parses rather than just checks: it gives you back *new* data you can trust, not a yes or no.
3. **Strict int**: This is pydantic's `StrictInt`, an integer field that accepts only a real JSON integer — not the text `"2000"`, not `True` (which Python would otherwise happily read as the number 1), not `1500.75`. JSON bodies carry real types, so body numbers are strict; coercion is saved for URL text, where everything arrives as text.
4. **Coercion**: This is turning a value from one type into another on purpose, like the text `"true"` from a query string into the boolean `True`. Pydantic's boolean field does this for URL values and rejects anything it can't honestly read, like `"maybe"`.
5. **Stripping**: This is dropping fields the model doesn't mention (pydantic's `extra="ignore"`, its default, made explicit here). If a client sneaks in `"id": 999`, it's removed before your code sees it.
6. **Issue**: This is one thing that's wrong with the input, like "name: field required". A failed parse gives a list of issues, one per problem, all at once.
7. **400 Bad Request**: This is the status for "your request is malformed; fix it before sending again". It is Mama Put's door status in this subject, for the reasons under "Choosing the guard".

## Choosing the guard, out loud
<!-- bite: 19da503a-4fd6-46f3-821e-200f28e5f449 -->

Flask gives you three honest options for what sits at the door, and this subject picks the first. Slow down here, because in a real Flask codebase this choice is yours to make and defend:

1. **Pydantic v2, standalone (this subject's choice).** You declare `BaseModel` classes and call `model_validate(...)` on the parsed JSON yourself — no FastAPI anywhere. You get typed objects downstream (a validated `NewDish` really has a text name and an integer price), every problem listed at once, and the same models would read naturally next to the FastAPI subject. The cost: it's a dependency Flask doesn't need for anything else, and its error messages are pydantic's dialect.
2. **Marshmallow (the Flask-ecosystem standard).** Marshmallow schemas are what Flask shops historically reach for, and its error shape reflects that age — a dict of field to message list:

   ```python
   {"name": ["Missing data for required field."],
    "price_naira": ["Not a valid integer."]}
   ```

   Two honest differences from pydantic: by default marshmallow *raises* on unknown fields (`{'id': ['Unknown field.']}`) instead of stripping them, unless you configure `unknown=EXCLUDE`; and it returns plain dictionaries, so "typed downstream" is a convention, not an object with fields. Perfectly respectable — not what we chose, because the typed-object handover is the teaching point.
3. **Manual helpers (what Routing did).** `data.get("name")`, `available == "true"`, `if quantity > 20`. Zero dependencies, total control — and every rule re-implemented per route, with silent failures like `?available=maybe` meaning "false". Fine for one check; at the door of a whole API it's how holes like Routing's are born.

**And the door status: 400, pinned.** Mama Put's validation failures answer **400 Bad Request** in this subject, in Input Validation 2 and in the error lessons after it. Why 400 here when the FastAPI subject answers 422 for the same failures? Three reasons, all Flask-shaped. First, Flask's own JSON reading already speaks in these codes: malformed JSON is a 400 and a missing JSON content type is a 415 before your code runs, so a 400 at the validation door keeps one dialect for "your request is not even well-formed." Second, FastAPI's 422 exists because its schemas *are* the published contract — the OpenAPI document promises them, so a mismatch is "unprocessable against the contract." Flask writes no such document; there is no contract to contradict. Third, the sibling Express subject, the other framework that hands you raw bodies, also doors at 400, and one client should not need two dictionaries for the same Mama Put API. When input is well-formed but a *business rule* refuses it — 25 plates, a finished dish — that's still 422, in Input Validation 2. The line is the same everywhere; only the door's answer to malformed input is 400.

## Why validate at the door, and only there
<!-- bite: 6b702c69-2284-4338-9271-56393c027ffc -->

You could check fields inside the service, or inside the repository, or everywhere. Don't. Check **once, at the edge**, as the request comes in, and then trust the data everywhere inside.

That's the same idea as the helper at the counter. If the kitchen had to double-check every order too, nobody would cook. And because the model gives back a *typed* value, the trust carries inward: once a route holds a `NewDish`, everything it passes on knows the name is text and the price is a whole number — not because Python enforces annotations (Installing and Setting Up Flask's `check.py` proved it doesn't), but because this object could only have been *built* by passing the model.

![Validation at the door: the raw JSON body arrives unknown; the pydantic NewDish model either answers 400 with every issue, or returns a clean trimmed typed NewDish with unknown fields like id stripped, which the service can trust](../../../images/fl-validation-door.svg)

This lesson writes the models in the guard box. Part 2 writes the helper that runs them in every route, and the 400 answer.

## Step 1: add pydantic and write the first model
<!-- bite: 8580d3a7-293f-491b-b12c-dcf305682932 -->

```bash
uv add pydantic
```

Create `app/menu/schemas.py`:

```python
from pydantic import BaseModel, ConfigDict, Field, StrictInt


class NewDish(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=80)
    price_naira: StrictInt = Field(gt=0, le=100_000)
```

Read it like a sentence: "a new dish is an object with a `name`, which is text with spaces trimmed off, at least 1 and at most 80 characters, and a `price_naira`, which is a whole number strictly typed, above 0 and no bigger than 100,000".

Every limit is there for a reason. Stripping stops `"   "` counting as a name (it becomes `""`, then fails `min_length`). `max_length=80` stops someone sending a 10-megabyte name that fills your database. The strict int stops `1500.75` naira, which Mama can't give change for, stops the text `"2000"` (a JSON body should carry a real number), and stops `True` sneaking in as the number 1. `le=100_000` catches a typo like `15000000` before a customer sees it. And `extra="ignore"` — pydantic's default, written out loud because the choice matters — drops any field the model doesn't mention.

Try it on its own, in a scratch file `check_door.py` at the project root, before plugging it into Flask:

```python
from app.menu.schemas import NewDish

print(NewDish.model_validate({"name": "  Ofada rice ", "price_naira": 2000, "id": 999}))
# name='Ofada rice' price_naira=2000

try:
    NewDish.model_validate({"price_naira": "free", "available": "maybe", "id": 999})
except Exception as exc:
    for issue in exc.errors():
        print(issue["loc"], issue["msg"])
# ('name',) Field required
# ('price_naira',) Input should be a valid integer
```

```bash
uv run python check_door.py
```

Look closely at the first result. The name came back trimmed. And `id` is **gone**: the model stripped a field it doesn't know about. That stops a client from setting fields you never meant them to set, like an `id`, or later a `role: "admin"`. That kind of attack has a name, **mass assignment**, and stripping shuts it down for free.

The second result lists **both** problems at once — the missing name and the text price. (`available` was stripped, not an issue; unknown fields are dropped, not refused.) That's the helper saying everything that's wrong in one go. Note the messages are pydantic's wording; Input Validation 2 forwards them as they come, because clients branch on the field paths, not the prose.

**Done when** the good body prints the trimmed dish with no `id`, and the bad body prints exactly two issue lines.

## One model, one type
<!-- bite: 8651b941-fa45-45e8-8559-1173d1e1c1cd -->

Here's a quiet win, in Python's accent. There is no second copy of the shape to keep in step: the model class **is** the type. A route annotates what it holds — `dish: NewDish` — and anyone reading the annotation knows exactly which model vetted it, because a `NewDish` instance can only exist by passing `NewDish`'s rules. Change a limit in the model and every annotation downstream means the new thing, with no `z.infer` equivalent to forget.

The honest limit, stated once: Python annotations are not enforced at runtime (Installing and Setting Up Flask again). The guarantee here is not "the annotation checked it" — it's "this object was constructed by `model_validate`, so its fields are what the model said." Anything built any other way — `NewDish(name=..., price_naira=...)` called directly, or a plain dict — carries no such promise. That is exactly why the door helper in part 2 is the *only* place routes obtain these objects.

## The rest of the menu's models
<!-- bite: 03cf0531-0028-4126-94f3-7e5bd1f23581 -->

`app/menu/schemas.py`, continued:

```python
from pydantic import model_validator


class DishChanges(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=80)
    price_naira: StrictInt | None = Field(default=None, gt=0, le=100_000)
    available: bool | None = None

    @model_validator(mode="after")
    def at_least_one_field(self):
        if self.model_dump(exclude_unset=True) == {}:
            raise ValueError("Send at least one field to change")
        return self


class ListMenuQuery(BaseModel):
    model_config = ConfigDict(extra="ignore")

    available: bool | None = None
```

1. **`DishChanges`** is the PATCH body: every field optional, because a PATCH can change any of them. The `model_validator` adds one rule a field list can't express by itself: an empty `{}` changes nothing, so refuse it. `exclude_unset=True` is what makes "sent" visible — it dumps only the fields the client actually provided, so "price sent, name not sent" is distinguishable from "both sent as nothing".
2. **`ListMenuQuery`** is the query string, and here coercion *is* the point: everything in a URL is text, so `available` is a plain (lax) `bool`, which pydantic reads from `"true"`/`"false"` (and `"1"`/`"yes"` if you ever want them). `"maybe"` — Routing's silent hole — is now a failed parse with an issue at `available`, not a quiet `False`. In part 2 the route runs this model over `request.args` and the hole closes: `?available=maybe` gets the door's 400, in the same breath as a bad body.

Notice there is no path-parameter model in this subject, where Express needed a `DishIdSchema` regex. Flask's `<int:dish_id>` converter already guarantees an integer reaches the view — `/menu/abc` matches no int route at all. The converter *is* the path check; the models own the query and the body. (The Python in this lesson, below, says this plainly because it surprises people coming from Express.)

## The Python in this lesson
<!-- bite: b0164f9c-c8c1-48a9-a8fd-15d0d215c0d4 -->

1. **`class NewDish(BaseModel)`**: A **model class**. Each annotated line is a field; calling `model_validate` checks a value against all of them and builds an instance whose attributes are the cleaned data (`dish.name`, `dish.price_naira`).
2. **`model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)`**: One class-level setting controls two behaviours: unknown fields are dropped (`extra="ignore"`), and string fields are stripped of surrounding whitespace before limits apply. Written out loud because both choices are ours, not Flask's.
3. **`Field(min_length=1, max_length=80)`**: Constraints declared at the field. `Field(...)` is how a plain annotation gains rules; a bare `name: str` would accept any text of any length.
4. **`StrictInt`**: An int that must arrive as an int. In lax mode pydantic would coerce `"2000"` to `2000` and `True` to `1`; strict mode refuses both, which is what a JSON body should demand.
5. **`str | None = None`**: "Text, or `None`, defaulting to `None`". In `DishChanges` this is how "not sent" is represented, and `exclude_unset` is how sent-vs-unsent is told apart.
6. **`@model_validator(mode="after")`**: A method that runs after the fields validate, receiving the built instance. It raises `ValueError` to add a whole-object issue — here, the empty PATCH.

## Your project so far
<!-- bite: 570bfe0c-c9d7-4ae8-8b9e-5b7161024cf1 -->

```text
mama-put/
├── pyproject.toml                  ← now also depends on pydantic
├── uv.lock
├── check_door.py                   ← throwaway scratch try-out (delete it)
└── app/
    ├── main.py
    ├── menu/
    │   ├── schemas.py              ← NEW: NewDish, DishChanges, ListMenuQuery models
    │   ├── repository.py
    │   ├── service.py
    │   └── routes.py               ← unchanged until part 2
    ├── orders/                     ← unchanged
    └── shared/                     ← unchanged
```

The models exist, but no route uses them yet. Part 2 does that.

## Common mistakes
<!-- bite: 758c06de-0c0d-4d42-9149-ed9c2d6b8d2b -->

1. **A lax int in a JSON body.** Without `StrictInt`, `"price_naira": "2000"` coerces happily and `True` becomes 1. Bodies carry real JSON types; be strict there, and save coercion for URL text.
2. **No limits on text.** A model with a bare `str` and no `max_length` lets someone post a novel. Every text field gets a maximum.
3. **Refusing unknown fields by reflex (`extra="forbid"`).** Stripping is what stops mass assignment without punishing clients for harmless extras. Forbid only where an extra field *means* something.
4. **Trusting the frontend's checks.** The frontend checks are for a nice experience. Anyone can skip them with `curl`. The backend checks are the real ones.

## Check your understanding
<!-- bite: 7eca30cd-f7b0-4253-b0ee-3154b0b99952 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c5194735" -->
   A body is `{"name": " Suya ", "price_naira": 800, "available": false}` checked against `NewDish` (`name` stripped 1..80, `price_naira` strict int). What does the validated model hold?

   - [x] `name="Suya"`, `price_naira=800` — and no `available` at all
   - [ ] `name=" Suya "`, `price_naira=800`, `available=False`
   - [ ] `name="Suya"`, `price_naira=800`, `available=False`
   - [ ] Nothing: the parse fails because of `available`

   <details><summary>Answer</summary>

   The name is stripped, and `available` is dropped because the model doesn't mention it. Stripping unknown fields is what stops mass assignment.

   </details>

2. <!-- q: mcq id="b70db821" -->
   `ListMenuQuery.available` is a plain `bool`, but `NewDish.price_naira` is a `StrictInt`. Why the different treatment?

   - [x] Query values always arrive as text and must be coerced to be usable; JSON body values already carry real types, so body ints can — and should — refuse text like `"2000"` and `True`
   - [ ] Pydantic booleans can't be strict
   - [ ] StrictInt is faster
   - [ ] Flask converts query strings to booleans already

   <details><summary>Answer</summary>

   Everything in a URL is text, so the query model coerces `"true"` to `True` and rejects `"maybe"`. A JSON body has no such excuse: a strict int insists the client sent a real integer.

   </details>

3. <!-- q: exact id="7d3363b2" answer="2" -->
   `NewDish` parses `{"price_naira": "free"}`. How many issues are in the failed result?

   <details><summary>Answer</summary>

   Two: `name` is missing, and `price_naira` is not a strict integer. Pydantic reports every problem at once, not just the first.

   </details>

4. <!-- q: gap id="b6b411ae" answers="validate" -->
   `NewDish.model___({...})` checks a raw dictionary against the model and builds the typed instance, or raises with every issue.

   <details><summary>Answer</summary>

   `model_validate`. It is the one constructor this subject trusts at the door; routes in part 2 will only ever obtain models through it (via the helper).

   </details>

5. <!-- q: mcq id="28f7be5b" -->
   Mama Put's validation door answers 400. Why not 422, the way the FastAPI subject does it?

   - [x] Flask's own JSON errors already speak 400 (malformed) and 415 (wrong content type), there is no generated OpenAPI contract for a 422 to point at, and the sibling Express door is also 400 — one dialect for "malformed request" across the framework subjects
   - [ ] Flask cannot return 422
   - [ ] Pydantic only produces 400s
   - [ ] 422 is reserved for business rules only, everywhere

   <details><summary>Answer</summary>

   422 in FastAPI means "against the published schema contract." Flask here publishes no contract, and its own body-parsing errors are 400/415 HTTPExceptions. So malformed input — bad JSON shape, bad types, bad query text — is 400 at this door, consistently through the errors lessons. Business-rule refusals (too many plates, finished dish) stay 422.

   </details>

6. <!-- q: open id="c26121a0" -->
   A client sends `{"id": 999, ...valid fields...}`. What does each guard candidate do with the `id`, and which behaviour stops mass assignment best here?

   <details><summary>Answer</summary>

   Pydantic with `extra="ignore"` (this subject) and marshmallow with `unknown=EXCLUDE` strip it silently — the client never sets the id. Marshmallow at its default instead *raises* `{'id': ['Unknown field.']}`, refusing the whole request, and manual `data.get(...)` code only strips it if the author remembered not to copy the whole dict. Stripping is the friendliest safe default: the request proceeds, and `id` never reaches the service either way.

   </details>

## Practice
<!-- bite: ab7acc5f-1ff0-4848-acd3-ccc12746ee7b -->

1. Add `max_price` to `ListMenuQuery`: an optional whole positive number. Query values are text, so model it as a lax `int` field (`int | None = Field(default=None, gt=0)`) — coercion is exactly right here.
2. In `check_door.py`, parse these four queries with the updated model and print the results: `{}`, `{"available": "true"}`, `{"max_price": "2000"}`, `{"max_price": "cheap"}`.

**Done when** the first three succeed (with `max_price` as the *integer* 2000 in the third), and the fourth fails with one issue at `max_price`. Delete `check_door.py` afterwards.

## Before moving on
<!-- bite: df0a0d8f-c09d-4ec8-848d-1ee07aa3df2a -->

You can describe good input as a model, read what `model_validate` gives back, and turn URL text into real types on purpose — and you know which guard this subject chose and what its door says.

But a model in a file protects nothing. The bad request from the start of this lesson still gets through, because no route calls the models yet.

**Next:** [[backend/frameworks/flask/02-the-core-backend/008-validation-2|Input Validation 2: Checking Every Request]]. A small `parse_body`/`parse_query` helper, a 400 that lists every problem, and the line between bad input and a broken business rule.

## Related
<!-- bite: 142cb975-19ab-4699-84eb-15bbc2338058 -->

- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]]: the idea in any framework
- [[backend/frameworks/flask/02-the-core-backend/006-wiring-dependencies|Previous: Wiring Dependencies]]

## About this lesson
<!-- bite: 206e7df1-a21a-4431-b5ab-470c886ce9f1 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/007-validation-1|Input Validation 1: Schemas with zod]] in Flask idiom (pydantic v2 standalone models, 400 door pinned), and not run as a whole. The model behaviours shown (trimming, stripping, strict-int refusals, query coercion, two-issue reporting) were checked against pydantic 2.14 while writing; the marshmallow comparison against marshmallow 4.4. The `uv add pydantic` command and the scratch run are on the live-check list for this batch.
- **Level:** Intermediate. Part 1 of 2 on input validation, in [[backend/frameworks/flask/index|Flask]]. Covers choosing the guard (pydantic over marshmallow and manual checks), pydantic models, parsing versus checking, stripping unknown fields, strict body ints, coercion for query text, and the pinned 400 door status.
