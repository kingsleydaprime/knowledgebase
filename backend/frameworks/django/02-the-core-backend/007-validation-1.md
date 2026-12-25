---
id: 38207e00-e01d-476e-9825-0c670a76fdc2
---

# Input Validation 1: Describing Good Input

**Describing good input means writing down, in code, the exact shape a request must have before any view is allowed to touch it.**

## Before you start
<!-- bite: 42feb84a-aea3-4a31-ac5e-18f744a84bed -->

You should have the wired-up app from [[backend/frameworks/django/02-the-core-backend/006-wiring-dependencies|006 — Wiring Dependencies]]: `menu/views.py` receiving the built service from `mama_put_api/wiring.py`, `menu/services.py` holding the rules, and the holes Routing left open — `?available=maybe` falling through unfiltered, a nameless dish stored at 201, a price of −5 saved happily. Pin at 7.

After this lesson you will be able to:

1. Say which validation door this subject uses, and why not the other three obvious choices.
2. Describe good input with plain functions that return a clean dict or list every problem at once.
3. Strip unknown fields, refuse a text or boolean price, and coerce query text into a real boolean on purpose.
4. Re-derive the pin: still 7, because a door changes answers, not pairs.

## What describing good input is
<!-- bite: 08af0f41-c09e-4340-89b4-5e82296ff90f -->

Input validation is checking everything a client sends — body, query string, path — against a written description of what good looks like, *before* the code uses it. The description here is not documentation. It is three functions that read the raw request and hand back trusted values: a trimmed name, a real integer price, a real boolean. Anything that does not match the description is refused whole, with every problem named in one answer.

The path needs no description of its own: `<int:dish_id>` already guarantees an integer reaches the view, and `specials` or `abc` match no pattern at all. The body and the query string arrive as raw JSON text and raw text respectively. Those two are the door's work.

## Think of it like this
<!-- bite: c1b6de8f-99a8-4dff-adbe-64d0b50d60f0 -->

Think of the helper at Mama Put's counter. Before an order goes to the kitchen she reads it back: "One plate of jollof, two meat, no pepper. Is that right?" If the customer says "something nice, whatever it costs", she does not send that to the kitchen. She asks which food, and waits.

The door is that helper. The kitchen — the service — only ever sees orders that make sense.

**Where the picture stops working.** The helper can ask follow-up questions. An API answers once. So a refusal must say *everything* that is wrong in a single answer, not just the first problem, or the client fixes one thing per round trip.

## Where we stopped
<!-- bite: 5b0c5737-0008-4525-9033-bc922503b822 -->

The views still believe every word. `menu/services.py`'s `add_dish` copies whatever it is handed:

```python
# menu/services.py (006's state, the add_dish body)
dish = {
    "name": data.get("name"),
    "price_naira": data.get("price_naira"),
    "available": data.get("available", True),
}
```

Three holes ride in on that one block: a missing name becomes `None` and is stored at 201, a price of `"free"` or `-5` is stored as sent, and a client-supplied `"id": 999` is ignored only by luck — `add_dish` happens to name the fields it copies. The query string has the matching hole: `list_menu` compares the text `"true"` and `"false"` by hand, so `available=maybe` matches neither and lists everything, as if no filter had been asked for.

## Terms used in describing good input
<!-- bite: d18b03be-024a-4bd3-bbd3-1f7041e2f13d -->

1. **Door**: The door is the one place raw request data is checked and turned into trusted values before any view uses them. Here it is a module of plain functions, `mama_put_api/validation.py`, in the project package because every feature will use it.
2. **Clean dict**: A clean dict is the dict the door hands back: known fields only, checked types, trimmed text. Views and services trust it because it could only have been built by passing.
3. **Strict int**: A strict int is a JSON number that arrives as a real integer. The text `"2000"`, the float `1500.75` and the boolean `true` all fail, even though Python's `int()` could coerce some of them. Bodies carry real types, so bodies are strict.
4. **Coercion**: Coercion is turning text into a typed value on purpose, like `"true"` from a query string becoming the boolean `True`. Query text always arrives as text, so coercion belongs there — and only `"true"` and `"false"` are honest spellings.
5. **Stripping**: Stripping is dropping fields the door does not describe. A sent `"id": 999` or `"role": "admin"` never reaches the service. That attack — a client setting fields it was never offered — is called **mass assignment**, and stripping shuts it down as a side effect.
6. **Issue**: An issue is one named problem: where it is (`in`), which field (`path`), and what is wrong (`message`). A failed check raises one `ValidationFailed` carrying every issue found, not just the first.

## Choosing the guard, out loud
<!-- bite: 0d01747d-78c9-4054-95d1-b65aaadf8ab5 -->

Django offers furnished parts for this job, and [[backend/frameworks/django/02-the-core-backend/002-django|002 — Django]] already named the subject's trade: the JSON subset, plain function views, and Django REST Framework (DRF) named but not adopted. Four doors are on the table. Slow down here, because in a real Django shop this choice is yours to make and defend:

1. **Django forms (named, not chosen).** `django.forms.Form` with `CharField`, `IntegerField` and `BooleanField` is the framework's own validation machinery, and its `cleaned_data` and per-field errors look close. It is built for HTML form posts, though: every value arrives as text from a form encoding, a bound form wants that world, and its boolean and integer coercion would happily read the text `"2000"` a JSON body should refuse. Using it means translating JSON into form-world on the way in and out, for a surface this subject deliberately does not serve.
2. **DRF serializers (named, not chosen).** A DRF `Serializer` is the JSON-shaped answer, and in a shop already running DRF it is the obvious door. Adopting it for three fields means adopting the framework: its request parsing, its exception shape, its view classes pulled in behind one door. [[backend/frameworks/django/02-the-core-backend/002-django|Lesson 002]] declined that trade in the open; three fields do not reopen it.
3. **Pydantic standalone (the Flask subject's choice, considered).** Typed models with `model_validate` give every problem at once and a typed object downstream. It works here. It is also a dependency for three fields, its error dialect becomes the API's dialect, and the subject's door has to be owned, worded and shaped by the errors lessons that follow — forwarding a library's messages makes that harder, not easier.
4. **Plain functions in `mama_put_api/validation.py` (chosen).** Raw value in, clean dict out, or one exception listing every issue. No Django imports, so the door is testable exactly the way 006's fake test is testable: as a plain script. The cost is stated plainly: every rule is ours to write, word and keep. At three fields, and with the same door needed by orders later, that cost is the smaller one.

**And the door status: 400, pinned.** Malformed input — wrong types, missing fields, unreadable JSON — answers **400 Bad Request** from the next lesson on, in the problem shape the errors lessons build. Why 400 when FastAPI answers 422 for the same failures? FastAPI's schemas *are* the published contract, so a mismatch is content unprocessable against that contract. A plain Django view publishes no contract; the request itself is malformed. The other raw-body siblings, Flask and Express, door at 400 for the same reason, and a client should not need two dictionaries for one Mama Put API. Well-formed input that breaks a *business* rule — more than 20 plates, a finished dish — is a different refusal with a different status, drawn in Input Validation 2.

## Step 1: the door module
<!-- bite: be53c27b-3d33-4065-aaf7-2f86207159e6 -->

Create `mama_put_api/validation.py`. It lives in the project package, beside `middleware.py` and `wiring.py`, because the door is the whole app's, not the menu feature's:

```python
import json

NAME_MAX = 80
PRICE_MAX = 100_000


class ValidationFailed(Exception):
    """The request did not match its description. Carries every issue."""

    def __init__(self, issues):
        super().__init__("The request is not valid")
        self.issues = issues


def decode_body(raw):
    if not raw:
        raise ValidationFailed([{"in": "body", "path": "", "message": "Send a JSON object body"}])
    try:
        data = json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValidationFailed([{"in": "body", "path": "", "message": "Body is not valid JSON"}]) from None
    if not isinstance(data, dict):
        raise ValidationFailed([{"in": "body", "path": "", "message": "Send a JSON object body"}])
    return data
```

`decode_body` replaces the views' old `json.loads(request.body) if request.body else {}` guard. An empty body is refused instead of becoming `{}`, malformed JSON becomes one issue at the body itself instead of an unhandled exception, and a JSON list or number where an object belongs is refused the same way. No view reads `request.body` again after this — the raw dict is never trusted downstream.

## Step 2: describing a new dish
<!-- bite: 6607ebac-e8b4-48bc-8fdc-71853f0766fb -->

Append the field checkers and the two menu doors to the same module:

```python
def _issue(where, path, message):
    return {"in": where, "path": path, "message": message}


def _clean_name(data, issues, required=True):
    if "name" not in data:
        if required:
            issues.append(_issue("body", "name", "name is required"))
        return None
    value = data["name"]
    if not isinstance(value, str):
        issues.append(_issue("body", "name", "name must be text"))
        return None
    name = value.strip()
    if len(name) < 1:
        issues.append(_issue("body", "name", "name must not be empty"))
        return None
    if len(name) > NAME_MAX:
        issues.append(_issue("body", "name", f"name must be at most {NAME_MAX} characters"))
        return None
    return name


def _clean_price(data, issues, required=True):
    if "price_naira" not in data:
        if required:
            issues.append(_issue("body", "price_naira", "price_naira is required"))
        return None
    value = data["price_naira"]
    if type(value) is not int:
        issues.append(_issue("body", "price_naira", "price_naira must be a whole number"))
        return None
    if value < 1:
        issues.append(_issue("body", "price_naira", "price_naira must be above 0"))
        return None
    if value > PRICE_MAX:
        issues.append(_issue("body", "price_naira", f"price_naira must be at most {PRICE_MAX}"))
        return None
    return value


def _clean_available(data, issues):
    if "available" not in data:
        return None
    value = data["available"]
    if type(value) is not bool:
        issues.append(_issue("body", "available", "available must be true or false"))
        return None
    return value


def validate_new_dish(data):
    issues = []
    name = _clean_name(data, issues)
    price = _clean_price(data, issues)
    available = _clean_available(data, issues)
    if issues:
        raise ValidationFailed(issues)
    return {
        "name": name,
        "price_naira": price,
        "available": True if available is None else available,
    }


def validate_dish_changes(data):
    issues = []
    name = _clean_name(data, issues, required=False)
    price = _clean_price(data, issues, required=False)
    available = _clean_available(data, issues)
    if issues:
        raise ValidationFailed(issues)
    cleaned = {}
    if "name" in data:
        cleaned["name"] = name
    if "price_naira" in data:
        cleaned["price_naira"] = price
    if "available" in data:
        cleaned["available"] = available
    if not cleaned:
        raise ValidationFailed([_issue("body", "", "Send at least one field to change")])
    return cleaned
```

Read the limits as sentences: a name is text, trimmed, between 1 and 80 characters; a price is a whole number above 0 and at most 100,000 — the ceiling catches a typo like `15000000` before a customer sees it. `type(value) is not int` is load-bearing: `isinstance(True, int)` is `True` in Python, so a JSON `true` would pass an `isinstance` check as the price 1. The `type(...) is` test refuses it. Stripping whitespace before the length check stops `"   "` counting as a name.

`validate_dish_changes` describes a PATCH body: every field optional, because a PATCH may change any of them, but at least one *known* field must be present — a body of `{}` or of unknown fields only changes nothing, and is refused as one issue at the body.

![The validation door: raw JSON arrives unknown, the door in mama_put_api/validation.py either returns a clean dict with trimmed text, real types and unknown fields like id stripped, or raises one ValidationFailed listing every issue; query text is coerced at the same door](../../../images/django2-validation-door.svg)

## Step 3: try the door on its own, and coerce the query string
<!-- bite: 03eeb7b0-44d0-40e5-9d8c-ea99cbf070ab -->

The query door is one function in the same module:

```python
def validate_list_query(query):
    text = query.get("available")
    if text is None:
        return None
    if text == "true":
        return True
    if text == "false":
        return False
    raise ValidationFailed([_issue("query", "available", "available must be true or false")])
```

Absent stays `None` — no filter asked for. `"true"` and `"false"` become real booleans. `"maybe"` becomes a refusal with the issue located in the `query`, closing Routing's fall-through hole at the door itself. Nothing is wired into the views yet; Input Validation 2 does that. First, prove the door in a scratch script `check_door.py` at the project root, exactly as 006 proved the service with a fake:

```python
from mama_put_api.validation import ValidationFailed, validate_new_dish

print(validate_new_dish({"name": "  Ofada rice ", "price_naira": 2000, "id": 999}))
# {'name': 'Ofada rice', 'price_naira': 2000, 'available': True}

try:
    validate_new_dish({"price_naira": "free", "available": "maybe", "id": 999})
except ValidationFailed as exc:
    for issue in exc.issues:
        print(issue)
# {'in': 'body', 'path': 'name', 'message': 'name is required'}
# {'in': 'body', 'path': 'price_naira', 'message': 'price_naira must be a whole number'}
# {'in': 'body', 'path': 'available', 'message': 'available must be true or false'}
```

```bash
python -m check_door
# {'name': 'Ofada rice', 'price_naira': 2000, 'available': True}
# ...the three issue lines above...
```

Look at the first result: the name came back trimmed, `available` defaulted to `True`, and `id` is **gone** — stripped, because the door describes three fields and a clean dict holds only described fields. The second result lists all three problems at once, and `id` was stripped rather than refused: refusing unknown fields would punish harmless extras, while stripping still stops mass assignment, because `id` never reaches the service either way.

**Done when** the good body prints the clean dict with no `id`, the bad body prints exactly three issue lines in field order, and `python -m check_door` runs with no server and no Django settings — the door imports nothing from Django.

## Counting again: a door is not a pair
<!-- bite: 5115f021-e512-4bc0-a65e-ee47b351d157 -->

$\text{new pairs} = 0$ (the door answers no (method, path) pair; it changes what existing pairs answer). $\text{public} = 7 + 0$ (put the values in). $\text{pin} = 7 + 0 + 0$ (put the values in). $\text{pin} = 7$ (add).

**Answer: 7, unchanged — 7 public + 0 login + 0 permission.** The module exists and no route uses it yet. Input Validation 2 wires it into every view and re-derives 7 again there.

## Worked example 1: a good body, stripped and trimmed
<!-- bite: 2268878b-c869-46e7-b32d-3f39fceb0094 -->

**What we know.** `validate_new_dish({"name": "  Ofada rice ", "price_naira": 2000, "id": 999})`. **What we want.** The clean dict, field by field.

1. `name`: present, text, strips to `"Ofada rice"`, length 10, within 1 to 80. Kept, trimmed.
2. `price_naira`: present, `type(2000) is int` is true, above 0, below the ceiling. Kept as the integer 2000.
3. `available`: absent. The checker returns `None`, and the clean dict defaults it to `True` — the same default the service always applied, now stated at the door.
4. `id`: not described by any checker. It is never read, so it cannot appear in the returned dict.

**Answer: `{'name': 'Ofada rice', 'price_naira': 2000, 'available': True}` — three fields, no `id`, no surrounding spaces.** A client that sent `id` meant something by it or sent it by accident; either way the service never sees a client-chosen id.

## Worked example 2: a bad body and a maybe query
<!-- bite: b84a6b3d-d5fe-4d64-98c2-b92b48334e93 -->

**What we know.** `validate_new_dish({"price_naira": "free", "available": "maybe", "id": 999})`, and separately `validate_list_query({"available": "maybe"})`. **What we want.** Every issue, in order.

1. `name`: absent and required. Issue one: `name is required`.
2. `price_naira`: present, but `type("free") is not int`. Issue two: `price_naira must be a whole number`. The range checks never run on a value of the wrong type.
3. `available`: present, but `type("maybe") is not bool`. Issue three: `available must be true or false`.
4. `id`: stripped, not an issue — as in worked example 1, unknown fields are dropped, not refused.
5. Query: `"maybe"` equals neither honest spelling, so the query door raises one issue located `in: query` at `available`.

**Answer: three body issues in field order, and one query issue — all refused before any service runs.** Contrast Routing's old behaviour on the same inputs: a dish with `None` name and price `"free"` stored at 201, and `?available=maybe` listing everything at 200. The door's whole job is those two contrasts.

## The Python in this lesson
<!-- bite: 0464676e-00b8-4884-9644-a5be24781744 -->

1. **`type(value) is not int`**: Identity against `int` refuses the boolean `True`, where `isinstance(True, int)` would pass it as 1. Bodies carry JSON types, so the door tests the type exactly.
2. **`value.strip()` before the length check**: Whitespace-only text becomes `""` and then fails the minimum length. Trimming first is what makes the check honest.
3. **`raise ValidationFailed(issues)` after collecting all three checkers**: The checkers append and continue, so one raise carries every problem. Raising on the first failure would force the client into one fix per round trip.
4. **`json.loads` inside `decode_body`, catching `UnicodeDecodeError` too**: `request.body` is bytes. Bad bytes and bad JSON are both one issue at the body, not a server error.
5. **`query.get("available")` returning `None` when absent**: Absent means no filter asked for; present-but-unmatched means refused. The two states stay distinct all the way into the service.

## Common pitfalls
<!-- bite: 7c40c96a-6a5c-4eb9-a850-d8c14f69ac68 -->

1. **Coercing body values because Python can.** `int("2000")` and `int(1500.75)` both "work". A JSON body should carry a real number; coercion is for query text, where text is all there is.
2. **Checking `isinstance(value, int)` for a price.** Booleans pass it. `type(value) is int` is the test that refuses `true` as a price.
3. **Refusing unknown fields by reflex.** Forbidding `"id": 999` punishes harmless extras and teaches clients to probe. Strip unknown fields; the service never sees them either way.
4. **Measuring name length before trimming.** `"   "` measures 3 and passes a minimum of 1. Strip first, then measure.
5. **Assuming the annotations on a clean dict are enforced downstream.** A dict built any other way — the old `data.get(...)` path — carries no promise. Trust comes from the door being the only way in, which Input Validation 2 enforces by rewiring the views.
6. **Treating an absent query key and a bad query value alike.** Absent is `None`, no filter. `"maybe"` is present and refused. Collapsing them reopens Routing's hole.

## Check your understanding
<!-- bite: 7141b65a-b98a-4539-8731-8e9b0835a246 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b493af14" -->
   Which door does this subject use for JSON validation, and why not DRF serializers?

   - [x] Plain functions in `mama_put_api/validation.py`: no new framework for three fields, and the door stays testable with no server or settings
   - [ ] DRF serializers, because Django has no other JSON validation machinery
   - [ ] Django forms, because a JSON body is a form post with different headers
   - [ ] Pydantic models, because the Flask subject proved models are the only typed option

   <details><summary>Answer</summary>

   Forms are built for HTML posts where every value is text, DRF brings a whole framework behind one door (declined in 002), and plain functions give typed clean dicts with our own messages and no dependency. Pydantic was considered and declined for the same stated cost: a library's dialect for three fields.

   </details>

2. <!-- q: mcq id="c9a9ea4b" -->
   A POST body carries `{"name": "Suya", "price_naira": true}`. What does the door do?

   - [x] Refuses it: `type(True) is not int`, so the boolean cannot pass as the price 1
   - [ ] Accepts it with price 1, because `True` is an `int` in Python
   - [ ] Strips the field and stores the dish with no price
   - [ ] Coerces it to the text `"true"` and refuses only for that reason

   <details><summary>Answer</summary>

   The strict-int test is `type(value) is int`, which `True` fails because its type is `bool`. An `isinstance` check would wave it through as 1 — that is exactly the hole the identity test closes.

   </details>

3. <!-- q: exact id="5f948ee2" answer="7" -->
   The door module is written and proved, but no view uses it yet and no pair was added or removed. The pin was 7 public, 0 login, 0 permission. What is it now?

   <details><summary>Answer</summary>

   7. A door changes what existing pairs answer, not how many exist: 7 + 0 + 0 = 7.

   </details>

4. <!-- q: gap id="8c593ba9" answers="stripped" -->
   A client sends `"id": 999` in a new-dish body. The door does not refuse the request for it; the field is ___ before the service sees anything.

   <details><summary>Answer</summary>

   Stripped. Unknown fields are dropped, not refused — a clean dict holds only described fields, so a client-chosen id never reaches the service. That is the mass-assignment defence.

   </details>

5. <!-- q: open id="19a34b13" -->
   Why does this subject answer malformed input with 400 rather than FastAPI's 422?

   <details><summary>Answer</summary>

   FastAPI's schemas are its published contract, so a mismatch is unprocessable content against that contract. A plain Django function view publishes no contract; the request itself is malformed, which is what 400 says. The raw-body siblings Flask and Express door at 400 for the same reason. Business-rule refusals (over 20 plates, a finished dish) still get 422 — drawn in Input Validation 2.

   </details>

6. <!-- q: open id="c9825094" -->
   After the door module exists but before Input Validation 2 wires it in, what does `GET /menu?available=maybe` still do, and why is that stated openly rather than hidden?

   <details><summary>Answer</summary>

   It still lists everything unfiltered at 200, because the views still compare the text by hand. The door half is proved standalone first, exactly as 006 proved the service with a fake before any view changed; wiring every view is the next lesson's whole job.

   </details>

## Check your understanding: worked problems
<!-- bite: 4a3d43b3-c811-42ed-b64c-0dbc1e0f6f0c -->

Work each one before you open the answer. Every value you need is in the question.

1. <!-- q: exact id="9c31f7a2" answer="3" -->
   `validate_new_dish({"price_naira": "free", "available": "maybe", "id": 999})` raises. How many issues does it carry?

   <details><summary>Answer</summary>

   3. Missing name, non-integer price, and non-boolean available — one each, in field order. The `id` is stripped, not an issue. Worked example 2 traces the same body.

   </details>

2. <!-- q: exact id="c8114a18" answer="10" -->
   The good body in Step 3 sends a name with two leading and one trailing space around Ofada rice. What is the length of the cleaned name?

   <details><summary>Answer</summary>

   10. Trimming removes the three surrounding spaces, leaving `Ofada rice`: O-f-a-d-a (5) + space (1) + r-i-c-e (4) = 10.

   </details>

3. <!-- q: exact id="d06cca15" answer="1" -->
   `validate_new_dish({"name": "X", "price_naira": True})` raises. How many issues carry the path `price_naira`?

   <details><summary>Answer</summary>

   1. The one strict-int issue. `type(True) is bool`, not `int`, so the price is refused before any range check — the boolean-as-1 hole, closed by the identity test.

   </details>

4. <!-- q: exact id="e8289ee8" answer="7" -->
   From the pin 7 = 7 public + 0 login + 0 permission, a validation module is added and proved standalone, with no route added, removed or re-gated. What is the pin?

   <details><summary>Answer</summary>

   7. Modules answer no (method, path) pair: 7 + 0 + 0 = 7, the same re-derivation as wiring.

   </details>

## Practice — independent task
<!-- bite: a32b60e3-8ecd-4dea-9410-ab2313a6c425 -->

Extend the scratch proof before wiring anything:

1. Add boundary cases to `check_door.py`: prices `0`, `100_000`, `100_001` and `1500.75`; a name of exactly 80 characters and one of 81; `{"available": 1}`.
2. Predict each outcome — clean dict or which issue — in a comment beside the case, then run and compare.
3. Add one changes case: `validate_dish_changes({"id": 5})` and `validate_dish_changes({})`, and confirm both refuse with the at-least-one-field issue while `{"price_naira": 1700}` passes.

**Done when** every prediction matched the printed result, the `100_000` price passed and `100_001` refused at the ceiling, and no server was running for any of it.

## Tradeoffs, limits and extensions
<!-- bite: 74317302-d2c7-4e2a-8140-608da2bc7cee -->

A hand-written door trades a dependency for ownership. Every rule, message and limit above is ours: adding a field means a checker, adding a feature means a new door function, and the messages are our wording to maintain. The gain is that the errors lessons shape *our* issues into *our* problem format with no library dialect in between, and the door can be proved with 006's plain-script style before any view touches it.

Two limits stay visible. The door describes the menu and, from Data with PostgreSQL 3, a place-order body — nothing nested, nothing with lists of objects; a body-shaped feature that outgrows that is the moment to revisit the guard choice in the open. And a clean dict is a convention, not a type: Python will not stop a future view from building its own dict and skipping the door. The wiring in Input Validation 2 makes the door the only path views take; discipline keeps it that way.

## Your project so far
<!-- bite: 29a6308f-cfe4-4b0f-92fe-3474e9aa37d1 -->

```text
mama-put-api/
├── .venv/                  ← the project's Python environment (never commit)
├── manage.py               ← python manage.py runserver / startapp
├── check_door.py           ← NEW: throwaway scratch proof (delete it when done)
├── tests/
│   └── test_menu_service.py← 006's fake test, unchanged
└── mama_put_api/           ← the project package
    ├── settings.py         ← MIDDLEWARE (ours on top) + INSTALLED_APPS includes "menu"
    ├── middleware.py       ← RequestId + KitchenOnly (placeholder guard)
    ├── validation.py       ← NEW: the door — decode_body + three menu doors
    ├── wiring.py           ← build_menu_service, the composition root
    ├── urls.py             ← open_shop + include("menu.urls") + handler404
    └── wsgi.py             ← untouched
menu/                       ← the app, at the project root
    ├── urls.py             ← specials, item, collection patterns
    ├── views.py            ← unchanged; the door is not wired in yet
    ├── services.py         ← MenuService + DishNotFound (no Django imports)
    └── repositories.py     ← InMemoryMenuRepository over SEED_DISHES
```

Pin unchanged: 7 operations, 7 public + 0 login + 0 permission. The door exists; every route still answers the old way until the next lesson rewires the views.

## Before moving on
<!-- bite: 09b1c71a-4171-434f-8dd1-f04e4ba654c1 -->

**Done when** `check_door.py` prints the clean dict with `id` stripped and the three-issue refusal, `?available=maybe` is refused by the query door in scratch, and you can say which guard was chosen, which three were declined, and why the door answers 400.

**Next:** [[backend/frameworks/django/02-the-core-backend/008-validation-2|008 — Input Validation 2: Checking Every Request]]. One helper call per view, a 400 that lists every problem, and the line between malformed input (400) and a broken business rule (422).

## Related
<!-- bite: 3504d4c4-9b0e-4f4d-94b6-4c4d3e07244a -->

- [[backend/frameworks/django/02-the-core-backend/006-wiring-dependencies|Previous: Wiring Dependencies]]
- [[backend/frameworks/flask/02-the-core-backend/007-validation-1|Input Validation 1 in Flask]] — pydantic models where Django has plain functions
- [[backend/frameworks/spring-boot/02-the-core-backend/008-validation-1|Input Validation 1 in Spring Boot]] — annotations the framework enforces, and the same 400 door
- [[backend/04-structuring-a-backend/01-layers-1/index|Layers: Controllers, Services, Repositories]] — the door is the edge layer, in every language

## About this lesson
<!-- bite: 7ccda424-b07d-4a15-bf0a-09045332bade -->

- **Not run yet:** written from the stub on 2026-12-15, with Django absent on the authoring machine, so the `python -m check_door` module spelling and project-root import of `mama_put_api.validation` are written-not-run and queued on LIVE 171. The door functions printed here import no Django and were run verbatim in scratch while writing (clean dict with `id` stripped, three-issue refusal, strict-int boolean refusal, query coercion cases), and the door cases are asserted by `scripts/diagrams/django_batch2.py`. The forms and DRF comparisons are stated from [[backend/frameworks/django/02-the-core-backend/002-django|lesson 002]]'s named-not-adopted decision; neither is adopted here.
- **Level:** Beginner → Intermediate. Part of [[backend/frameworks/django/index|Django]], part 1 of 2 on input validation. Covers choosing the guard aloud (plain functions over Django forms, DRF serializers and pydantic), describing good input at the door, stripping unknown fields, strict body types, coercing query text, and the pin re-derived unchanged at 7. Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order.
