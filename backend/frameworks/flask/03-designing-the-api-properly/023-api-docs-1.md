---
id: b0b75c69-e0a3-4987-b6ff-84d77b4a73ff
---

# API Docs with OpenAPI 1: Schemas That Describe Themselves

**API documentation tells the people who use your API what it can do: every route, what to send, what comes back, and what each error means.**

## Before you start
<!-- bite: 0a8ad199-6378-4acd-82f1-6559924a0375 -->

You should have v1 and v2 running side by side from [[backend/frameworks/flask/03-designing-the-api-properly/022-versioning-2|Versioning 2]], including its first practice task, which stores prices in kobo (`price_kobo`). The code below uses the pre-practice shapes (naira storage, presenters as in Versioning 1) so the field names stay in one place; the mechanism is identical after the migration.

After this lesson you will be able to:

1. Say what an OpenAPI document holds, and which parts can be generated in Flask at all.
2. Choose this subject's docs generator out loud — flasgger — and generate the input definitions from the pydantic door models.
3. Name the coupling failure mode of docstring-driven docs, and the contract test (part 2) that catches it.

## What API docs and OpenAPI are
<!-- bite: cf799299-267f-4dd7-9715-d074e3a5138e -->

The phone team keeps asking on WhatsApp what v2 looks like. Every answer already exists, scattered across our routes, door models and presenters. So how do we turn that into documentation that can never fall out of date — in a framework that generates none of it for you? **OpenAPI is the standard file format for that description, so tools can read it too: they can draw a docs website, let you try requests in the browser, and even write client code for you.** If you've ever used a "Try it out" button on a developer website, or seen a page with every endpoint listed in green and blue boxes, that was almost certainly drawn from an OpenAPI file.

This is part 1 of 2. Here we choose how Flask gets a document at all, and describe the views. Part 2 serves it, saves it, and pins it with a contract test — because in Flask the last lock is not free.

## Where we stopped
<!-- bite: 2dfefeac-3fc0-443f-9fbd-0fa89040a865 -->

Versioning 2 ended with the phone app team asking us on WhatsApp what v2 looks like. Count what they'd have to know, just for the menu:

1. The menu routes in three mounts (legacy, `/v1`, `/v2`), eight operations each.
2. Eight query parameters on `GET /menu`, each with its own type, default and maximum.
3. Two body shapes for creating a dish (naira in v1, money object in v2).
4. The `{ data, meta }` envelope and the problem shape for errors.
5. Which routes need `X-Staff-Key`.
6. Every error `code` they might want to check.

All of that exists already, just scattered across `schemas.py`, `presenters.py` and `routes.py`. The danger, as ever, isn't writing docs down once. It's the code changing on Tuesday and the docs still saying Monday's thing.

## Think of it like this
<!-- bite: b58a9614-b582-4e2e-9086-527b6fe5cd94 -->

Mama Put's new menu card is printed from her notebook. When she adds ofada rice to the notebook, the next card printed has ofada rice on it. She never writes the card by hand, so the card is never wrong.

OpenAPI is the card. Our routes and models are the notebook. We'll print the card from the notebook.

**Where the picture stops working.** A schema says what the data *looks like*, but not what a route is *for*, or when to use it. So summaries and error meanings are still written by a person. Only the shapes print themselves — and in Flask, as the next section shows, even that needs a chosen machine.

## Terms used in API docs
<!-- bite: 43ecf875-f2d2-4869-8f5b-44e2933cffd9 -->

1. **OpenAPI**: This is a standard way to describe an HTTP API in one JSON or YAML document. It was once called **Swagger**, and you'll still hear that name — flasgger's own document is a Swagger 2.0 document, OpenAPI's older sibling, which every tool in this lesson still reads.
2. **JSON Schema**: This is a standard way to describe the shape of JSON data: "an object with a `name` that's a string of at most 80 characters". OpenAPI uses it for every body and parameter. Pydantic can write JSON Schema for us with `model_json_schema()`.

## Choosing the generator, out loud
<!-- bite: f8575aba-8dc7-4458-b157-1488ca7b61f6 -->

Flask generates **no** OpenAPI document. FastAPI's subject got one free from type hints; here every route of that document is a choice. The three honest options:

1. **Flasgger (this subject's choice).** Flask's ecosystem incumbent: `@swag_from({...})` dicts (or YAML docstrings) on views, collected by `Swagger(app)` into one served spec plus a Swagger UI page. It is generation *from the route table* — add a route, the document grows it — which is the property that matters. Its costs are real and named below: the spec dicts live beside views as a second copy of the shapes, and the class in current flasgger (0.9.x) is `Swagger`, not the `APIDocs` name older tutorials use (that alias is gone; verified while writing).
2. **Hand-maintained spec dict** (a `build_openapi()` function returning the whole document, as the Express subject does). Total control, no dependency — and every shape is a second copy maintained by memory. It has one virtue flasgger lacks: the document is one readable file. It loses on the property above: nothing connects it to the url map, so a forgotten route is a silently missing page.
3. **Pydantic-model-driven generation.** Tempting, because our door models already exist — and wrong as the *whole* answer: our pydantic models describe **inputs**. Responses are presenter dicts (Versioning 1 chose them aloud), so generation from models would misdescribe every response shape, including v2's money object. We use the generation where it's honest — input definitions from `model_json_schema()` — inside option 1.

**The coupling failure mode, named now because part 2 exists to catch it:** flasgger spec dicts sit *next to* the views that implement them. Rename `price_naira` in a presenter and forget the `@swag_from` definitions, and the served document happily keeps describing the old field. Nothing at runtime notices. The contract test in part 2 reads the *served* document and pins the property sets, so the drift becomes a red test instead of a wrong WhatsApp answer. Generated-from-routes narrows the gap; it does not close it. Anyone who tells you their docs "can't drift" is selling something.

## Step 1: describe a view
<!-- bite: 08267303-6e36-405b-854d-a35aa40d8f14 -->

Install flasgger alongside the other project packages:

```bash
uv add flasgger
```

One view, fully described. `@swag_from` takes a dict in OpenAPI shape; `definitions` entries become reusable components (`#/definitions/DishV1` in the served document):

```python
from flasgger import swag_from

DISH_V1 = {
    "type": "object",
    "properties": {
        "id": {"type": "integer", "example": 1},
        "name": {"type": "string", "example": "Jollof rice"},
        "price_naira": {"type": "integer", "example": 1500},
        "available": {"type": "boolean", "example": True},
        "portions_left": {"type": "integer", "example": 40},
    },
}


@menu_bp.get("/<int:dish_id>")
@swag_from({
    "tags": ["Menu"],
    "summary": "Get one dish",
    "parameters": [
        {"name": "dish_id", "in": "path", "required": True,
         "schema": {"type": "integer"}}
    ],
    "responses": {
        200: {
            "description": "The dish",
            "schema": {"$ref": "#/definitions/DishV1"},
        },
        404: {"description": "No dish with that id"},
    },
    "definitions": {"DishV1": DISH_V1},
})
def get_dish(dish_id):
    return ok(present(menu_service.get(dish_id)))
```

Read what's hand-written and what isn't. The summary, the error meanings, the tag: decisions, written by a person. The `DishV1` definition: a copy of the presenter's field list — *the* coupling point from the section above, one dict per version, sitting directly over the view that uses it so the eye meets both at once.

The input side can be generated honestly, because those shapes *are* pydantic models. `NewDish.model_json_schema()` produces JSON Schema from the door model you already wrote:

```text
NewDish.model_json_schema()
# {
#   "properties": {
#     "name": {"minLength": 1, "maxLength": 80, "title": "Name", "type": "string"},
#     "price_naira": {"exclusiveMinimum": 0, "maximum": 100000, "title": "Price Naira", "type": "integer"},
#     "portions_left": {"minimum": 0, "maximum": 500, "title": "Portions Left", "type": "integer"}
#   },
#   "required": ["name", "price_naira", "portions_left"],
#   "title": "NewDish", "type": "object"
# }
```

Every rule you wrote for validation is there: limits, required fields. Feed that dict into the POST view's `requestBody` definition and the create-body documentation is *generated* from the guard model — change `max_length` tomorrow and the docs follow. Response shapes stay hand dicts (presenters are functions, not models), which is precisely the asymmetry the contract test watches.

## Step 2: let flasgger collect them
<!-- bite: 6f2fdbbb-1909-43d3-a2f1-b0608e4d310b -->

In `create_app()`, before the blueprints register (order is courtesy, not necessity — Werkzeug ranks these paths distinctly):

```python
from flasgger import Swagger

def create_app(...):
    app = Flask(__name__)
    Swagger(app)   # serves GET /apispec_1.json and the UI at /apidocs/
    ...
```

`Swagger(app)` with defaults registers its own routes: the spec JSON at `/apispec_1.json` and Swagger UI at `/apidocs/`. It walks `app.url_map`, reads each view's `@swag_from` dict (or YAML docstring), and assembles one document. Views without a spec still appear — with whatever flasgger can infer — which is convenient and a little dangerous, and part 2's count pin is how you'll know if one was forgotten.

![Docs printed from the notebook: flasgger collects @swag_from dicts on the views plus definitions into one served OpenAPI document at /apispec_1.json with Swagger UI at /apidocs; the failure mode is a renamed presenter field whose spec dict was not updated, caught by the contract test in part 2](../../../images/fl-schema-to-docs.svg)

**This lesson built the first two boxes: local spec dicts per view, generation by Swagger(app). Part 2 serves, saves and pins.**

## The Python in this lesson
<!-- bite: 77c0e0fe-23bb-49d6-9339-ab2804692b7c -->

1. **`@swag_from({...})`**: A decorator that attaches a spec dict to the view function. It changes nothing at runtime — the view behaves identically without it — which is both its appeal and the drift risk: the code never *needs* the dict to be right.
2. **`Swagger(app)`**: Flasgger's entry point in current versions (the `APIDocs` alias in older tutorials no longer exists in flasgger 0.9.x — one of those names that silently breaks copy-paste). Registering it adds the spec endpoint and the UI as ordinary routes.
3. **`model_json_schema()`**: Pydantic's built-in JSON Schema export for a model class. Limits, required fields and types come from the same declarations the door enforces — this is the generation step that cannot drift from the guard.
4. **`#/definitions/DishV1`**: A `$ref` into the document's definitions section. Flasgger lifts each view's `definitions` dict into the top-level `definitions` map, so the same component is written once and referenced everywhere.

## Your project so far
<!-- bite: 37ea7434-f19f-407a-bff5-d4c93602a7b8 -->

```text
mama-put/
├── pyproject.toml                  ← now also depends on flasgger
├── uv.lock
└── app/
    ├── main.py                     ← Swagger(app) registered in create_app
    └── menu/
        ├── routes.py               ← @swag_from dicts on the views (DishV1/DishV2 definitions)
        ├── schemas.py              ← input definitions generated from these models
        └── presenters.py           ← the field lists the spec dicts must mirror
```

Only the changed files are shown. The document is served; nothing yet saves or pins it.

## Common mistakes
<!-- bite: 211ae614-02ae-4d27-9139-db37ec9a12e4 -->

1. **Copying `APIDocs` from an old tutorial.** Current flasgger's class is `Swagger`; the alias is gone. `ImportError` at startup is the tell.
2. **Documenting only the happy path.** The errors are what client developers struggle with most. List every error each route can give, with its `code` (part 2's Problem component does this once for all).
3. **Letting spec dicts become the schema.** The presenter is the truth for responses; the dict mirrors it. When they disagree, fix the dict — and let part 2's test be the thing that notices first.
4. **Forgetting a view entirely.** Flasgger still lists the route (with a thin inferred operation), so the page looks complete while saying nothing. The operation-count pin in part 2 is the antidote.

## Check your understanding
<!-- bite: dfdb8735-c751-4deb-8a6e-d3f0f0579c53 -->

Try each one before you open the answer.

1. <!-- q: open id="c266cdd2" -->
   You rename `price_naira` to `price_kobo` in `present_dish_v1` and ship it. The docs page still shows `price_naira`. What mechanism failed, and what catches it later?

   <details><summary>Answer</summary>

   The `@swag_from` definition dict is a hand copy of the presenter's fields; nothing at runtime connects them, so the spec served stale fields happily. Part 2's contract test reads the served spec and pins the v1 dish property set (`price_naira` present, `price` absent), turning the drift into a failing test.

   </details>

2. <!-- q: mcq id="5367bc4a" -->
   Why not generate the whole document from the pydantic models, as FastAPI does from its type hints?

   - [x] Our pydantic models describe inputs only; responses are presenter dict functions, so model-driven generation would misdescribe every response shape (including v2's money object)
   - [ ] Pydantic cannot emit JSON Schema
   - [ ] Flasgger forbids generated schemas
   - [ ] Flask routes have no functions to attach specs to

   <details><summary>Answer</summary>

   Generation is used where it's honest — input definitions via `model_json_schema()` — inside the flasgger path. The response side has no model to generate *from*, so its dicts are hand-written mirrors guarded by the contract test.

   </details>

3. <!-- q: mcq id="38464264" -->
   A view has no `@swag_from` dict at all. What does the served document contain for it?

   - [x] An operation still appears (flasgger infers a thin entry from the route), just without your summary, parameters or responses
   - [ ] Nothing: the route is omitted from the document entirely
   - [ ] The app refuses to start
   - [ ] The docstring is used as the full body schema

   <details><summary>Answer</summary>

   Flasgger collects from the url map, so undocumented routes show up thin rather than missing. That's convenient and dangerous in equal measure — the operation-count pin counts them either way, so a forgotten view is visible as a count change only if you also assert summaries exist, which part 2's test does for the pinned paths.

   </details>

4. <!-- q: gap id="27531eb7" answers="apispec_1.json" -->
   With default `Swagger(app)` registration, the generated document is served as JSON at `/___`.

   <details><summary>Answer</summary>

   `/apispec_1.json`. The UI sits at `/apidocs/`. Both exclusions matter for part 2's operation count: flasgger's own routes are not API operations and are never counted.

   </details>

5. <!-- q: open id="8ddac3c8" -->
   What does `@swag_from` change about how the view *runs*?

   <details><summary>Answer</summary>

   Nothing. It attaches documentation metadata to the function; the view's behaviour, status codes and bodies are identical with or without it. That runtime invisibility is exactly why drift is possible — and why the check has to come from a test reading the served document, not from the running code.

   </details>

6. <!-- q: mcq id="1512c12a" -->
   An old tutorial says `from flasgger import APIDocs`. On a current install this fails. The current entry point is:

   - [x] `Swagger(app)` from flasgger 0.9.x
   - [ ] `FlaskSwagger(app)`
   - [ ] `OpenAPI(app)` built into Flask
   - [ ] `APIDocs` moved to `flask_apispec`

   <details><summary>Answer</summary>

   `Swagger(app)`, which registers `/apispec_1.json` and the `/apidocs/` UI with defaults. Import errors against old tutorial names are the tell that the ecosystem moved; the lesson pins the installed behaviour (verified on flasgger 0.9.7.1) rather than the folklore.

   </details>

## Practice
<!-- bite: f53b33d8-3d47-4851-8c50-dd531e1df162 -->

1. Add `@swag_from` dicts to the two remaining menu write views (`add_dish` with the generated `NewDish` JSON Schema as its body definition, `change_dish` with `DishChanges`), each listing its 400/401/404 problems.
2. Rename a field in `present_dish_v1` only (not the spec dict), fetch `/apispec_1.json`, and confirm the document still describes the old field. Revert.

**Done when** `/apidocs/` shows the menu operations with summaries, and you can point at the stale field in the fetched JSON from step 2.

## Before moving on
<!-- bite: 1f67038d-458a-48b0-8bc8-888db8f7d441 -->

The views now describe themselves, flasgger collects them into one served document, and the coupling failure mode has a name and a shape.

But that's still just serving. The phone team needs the document as a *file* other tools can consume, and someone has to prove it still matches the running app next month. That's part 2: save it, count it, pin it.

**Next:** [[backend/frameworks/flask/03-designing-the-api-properly/024-api-docs-2|API Docs with OpenAPI 2: Building, Serving and Checking the Document]]. The committed spec file, Swagger UI over both versions, and a contract test pinning 30 operations.

## Related
<!-- bite: 131da616-ad95-4eb8-a3dc-21ac3aa2c50e -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]]: what makes an API easy to document in the first place
- [[backend/frameworks/flask/03-designing-the-api-properly/022-versioning-2|Previous: Versioning 2]]
- [[backend/frameworks/fastapi/index|FastAPI]] — generates OpenAPI from type hints automatically, for comparison

## About this lesson
<!-- bite: 6018f369-d7b0-4ff9-a57f-8428ed13099c -->

- **Not run yet:** written from [[backend/frameworks/express/03-designing-the-api-properly/023-api-docs-1|API Docs with OpenAPI 1]] in Flask idiom (flasgger chosen aloud over a hand-maintained spec dict and over pydantic-only generation, with its docstring-coupling failure mode named), and not run as a whole. Verified in scratch while writing against flasgger 0.9.7.1: `Swagger(app)` defaults serve `/apispec_1.json` and the `/apidocs/` UI, `@swag_from` definitions land under `definitions`, route paths template as `/menu/{dish_id}`, and the old `APIDocs` import indeed no longer exists. `uv add flasgger` and the full 30-operation collection are on this batch's live-check list.
- **Level:** Intermediate. Lesson 23, part 1 of 2 on API docs, in [[backend/frameworks/flask/index|Flask]]. Covers what OpenAPI and JSON Schema are, choosing flasgger out loud (options, rejection reasons, coupling failure mode), `@swag_from` view descriptions, generating input definitions from the pydantic door models, and serving the collected document.
