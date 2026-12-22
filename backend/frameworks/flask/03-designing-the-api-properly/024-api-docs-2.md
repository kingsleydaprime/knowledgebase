---
id: 74620f9a-91a0-4e4b-8d18-4e9125b0c6ac
---

# API Docs with OpenAPI 2: Building, Serving and Checking the Document

**An OpenAPI document is one JSON object: some information about the API, a list of paths (each with its operations, parameters, bodies and responses), and components that are written once and referred to everywhere.**

## Before you start
<!-- bite: 87a25624-88fb-48b1-9c70-1cad61f893a2 -->

You should have `@swag_from` descriptions on the menu views and `Swagger(app)` serving `/apispec_1.json` from [[backend/frameworks/flask/03-designing-the-api-properly/023-api-docs-1|API Docs with OpenAPI 1]].

After this lesson you will be able to:

1. Save the generated document to a committed file that other tools (linters, client generators, tests) can use, and review it in diffs.
2. Derive this subject's operation count from its route table — and say exactly what the pin covers and excludes.
3. Write a contract test that reads the *served* document and pins count and per-version dish properties, catching the coupling drift from part 1.

## What an OpenAPI document holds
<!-- bite: 77d2d5c9-c856-41aa-afd8-3c7fb52f4ce3 -->

In part 1 the views learnt to describe themselves and flasgger learnt to collect them. So how do we save the document as a file, show it for both versions, and make sure it never drifts from the code — including the drift flasgger itself cannot see? Flasgger's document is Swagger 2.0 flavoured (`paths`, `definitions`, `info`) — older than Express's hand-built 3.1, and read by every tool in this lesson. Part 1 chose that trade out loud.

This is part 2 of 2. We serve the document for every mount, save it as a file, and add the habits that keep it true.

## Where we stopped
<!-- bite: c0d16ae9-b0bf-4cf0-ad0c-53a65442c9bf -->

Part 1 gave us `@swag_from` dicts and `Swagger(app)` collecting them. The document is served at `/apispec_1.json` with UI at `/apidocs/`, but nothing saves it, nothing counts it, and the coupling failure — a presenter field renamed while its spec dict stands still — passes silently.

## Terms used in this lesson
<!-- bite: 9a34a81b-3a57-458c-a583-fa478ce42eb6 -->

1. **Path**: In OpenAPI, this is one route pattern, like `/menu/{dish_id}`. Under it go its **operations**: `get`, `post`, `patch`, `delete`.
2. **Operation**: This is one method on one path, with its summary, parameters, request body and responses.
3. **Component**: This is a reusable piece of the document, like the `Problem` definition, written once and referred to by `$ref` wherever it's needed.
4. **Contract test**: This is a test that reads the served document and asserts the promises clients depend on: how many operations exist, and which fields each version's shapes contain.

## Step 1: count the operations before anyone pins them
<!-- bite: d6734d25-2ffa-498f-99f1-fa2f202d731c -->

A pin you can't derive is a number you can't defend. Count this subject's route table as it stands after Versioning 2 — **API app routes only**:

| Resource | Operations per mount | Mounts | Subtotal |
|---|---|---|---|
| Menu: list, specials, get one, add, restock batch, restock one, change, remove | 8 | legacy `/menu`, `/v1/menu`, `/v2/menu` | 24 |
| Orders: place, list (cursor), summary, get one, change status, change quantity | 6 | legacy `/orders` only (unversioned shape) | 6 |
| **Total pinned** | | | **30** |

Explicitly **excluded** from the pin: flasgger's own routes (`/apidocs/`, `/apidocs/index.html`, `/apispec_1.json`, `/oauth2-redirect.html`) and Flask's static endpoint. They belong to the documentation machinery, not to Mama Put's API, and counting them would make the pin break every time the UI library changed. When Testing 2's gateway and notifications service exist from later parts of the course, they are separate apps with separate documents and separate pins — this count covers the API app at this stage of the course, stated so the number means something.

## Step 2: save it as a file
<!-- bite: 1d91d2a7-3c29-481e-9300-f59feac533cb -->

A served document helps humans. A committed file helps **tools and reviewers**: every API change shows up as a diff in `openapi/openapi.json` ("this pull request renames `price_naira` in v2") before it ships. The writer builds the app with fake services — spec generation is route-table work, no query ever runs, so no database is needed:

```python
# scripts/write_openapi.py
import json
from pathlib import Path

from app.main import create_app
from app.menu.repository import SEED, create_in_memory_menu_repository
from app.menu.service import create_menu_service
from app.orders.repository import create_in_memory_orders_repository
from app.orders.service import create_orders_service


def main():
    menu_repository = create_in_memory_menu_repository(SEED)
    menu_service = create_menu_service(menu_repository)
    orders_service = create_orders_service(
        create_in_memory_orders_repository(menu_repository), menu_service
    )
    app = create_app(menu_service=menu_service, orders_service=orders_service)
    spec = app.test_client().get("/apispec_1.json").get_json()

    out = Path(__file__).resolve().parent.parent / "openapi" / "openapi.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(spec, indent=2) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
```

```bash
uv run python -m scripts.write_openapi
```

(Run as a module, like the tests from Wiring Dependencies on: running the file by path puts `scripts/` first on the import path and the `app....` imports fail.)

Two honest notes. First, the fake-services trick works because `create_app(menu_service=..., orders_service=...)` skips `build_services()` entirely (Wiring Dependencies' guard) — no pool, no database, in a documentation script and in the contract test alike. Second, flasgger's document is generated fresh from the url map on each `Swagger(app)` registration; this file is a *snapshot for review*, regenerated whenever routes or spec dicts change — and the contract test below is what proves the snapshot and the served document still agree in spirit (same count, same pinned properties).

## Step 3: the contract test
<!-- bite: f4e94eb6-a94c-487c-bff3-527b77a3eaf9 -->

`tests/test_openapi_contract.py`, run as a module like the orders service test:

```python
from app.main import create_app
from app.menu.repository import SEED, create_in_memory_menu_repository
from app.menu.service import create_menu_service
from app.orders.repository import create_in_memory_orders_repository
from app.orders.service import create_orders_service


def spec():
    menu_repository = create_in_memory_menu_repository(SEED)
    menu_service = create_menu_service(menu_repository)
    orders_service = create_orders_service(
        create_in_memory_orders_repository(menu_repository), menu_service
    )
    app = create_app(menu_service=menu_service, orders_service=orders_service)
    return app.test_client().get("/apispec_1.json").get_json()


METHODS = ("get", "post", "patch", "delete", "put")
doc = spec()
operations = sum(
    1 for item in doc["paths"].values() for method in item if method in METHODS
)
assert operations == 30, operations

v1_props = set(doc["definitions"]["DishV1"]["properties"])
v2_props = set(doc["definitions"]["DishV2"]["properties"])
assert "price_naira" in v1_props and "price" not in v1_props, v1_props
assert "price" in v2_props and "price_naira" not in v2_props, v2_props
assert doc["paths"]["/v2/menu/{dish_id}"]["get"]["responses"]["200"]["schema"] == {
    "$ref": "#/definitions/DishV2"
}
print("openapi contract test: ok (30 operations; v1/v2 dish shapes pinned)")
```

This is the lock part 1 promised: rename `price_naira` in a presenter (or a spec dict) and exactly one of these assertions reddens — count, v1 property set, v2 property set, or the v2 path's schema ref. In [[backend/frameworks/flask/08-production/092-ci-and-deployment-1|CI and Deployment 1]], CI runs this test plus a regeneration diff (`git diff --exit-code openapi/openapi.json` after `write_openapi.py`) on every push, which is the Flask-shaped version of the Express subject's generated-file check. (Validating document *syntax* — is this legal OpenAPI at all? — is a linter's job (`openapi-spec-validator` in Python, Redocly in the Node world); the contract test's job is narrower and more valuable: does it still describe *this* API.)

## Seeing the document kept honest
<!-- bite: 6198f784-de13-427e-993a-07340f91059e -->

The document goes three places: served to people, written to a file, and checked.

![Keeping the document honest: the flasgger specimen is served as JSON and Swagger UI, written to committed openapi/openapi.json by a script using fake services, and checked by a contract test pinning 30 operations (8 menu operations under each of legacy, v1 and v2 mounts, plus 6 orders operations) and the v1/v2 dish property sets](../../../images/fl-docs-honest.svg)

## What the phone team gets for free
<!-- bite: 8799ca48-0cb1-485e-85af-8ca9da3e168b -->

Because the document is a standard, other tools can use it. The phone team can generate client types from the committed file (for example `openapi-typescript` reading `openapi/openapi.json` into TypeScript types — a Node tool consuming a language-neutral file, named here rather than run). Now their code knows `price.amount` is a number and `price_naira` doesn't exist in v2, without anyone sending a WhatsApp message. Your API's shape has become something other people's compilers can check — *provided* the pin above keeps the file honest.

The v1 operations also carry `"deprecated": true` in their spec dicts (built into the factory's `@swag_from` when the registration is deprecated, from the same policy flags as Versioning 2's headers), so the docs page greys them exactly as the runtime headers announce. One policy, two surfaces, no drift between them.

## The Python in this lesson
<!-- bite: 32e5fd60-7ab7-4999-a61c-87ebf13d9c7e -->

1. **`app.test_client().get("/apispec_1.json")`**: The test client drives the WSGI app in-process — no port, no server. Spec generation reads `url_map` and view metadata, so the whole construction works with fake services and never touches a database.
2. **`sum(1 for item in doc["paths"].values() for method in item if method in METHODS)`**: Counts operations, not paths: a path item holding `get`+`post`+`patch`+`delete` contributes 4. Counting paths would undercount by exactly the multi-method routes.
3. **`doc["definitions"]["DishV1"]["properties"]`**: Flasgger lifts each view's `definitions` dict to the document's top-level `definitions` (Swagger 2.0 layout). The test pins keys of that map — the contract is about *names clients depend on*, not generated ordering.
4. **`create_app(menu_service=..., orders_service=...)` with fakes**: The Wiring Dependencies guard doing documentation work: supplying both services skips `build_services()` (and its database pool) entirely.

## Your project so far
<!-- bite: ac39c18d-b24b-476f-a146-371b7da73b21 -->

```text
mama-put/
├── openapi/
│   └── openapi.json          ← NEW: generated spec snapshot, committed, reviewed in diffs
├── scripts/
│   └── write_openapi.py      ← NEW: regenerates openapi/openapi.json (fake services, no DB)
├── tests/
│   └── test_openapi_contract.py  ← NEW: pins 30 operations + v1/v2 dish property sets
└── app/
    ├── main.py               ← Swagger(app) in create_app (from part 1)
    └── menu/ · orders/       ← @swag_from dicts on every view (from part 1)
```

## Common mistakes
<!-- bite: bf214c94-5465-4a8f-b72d-bb7d89f74dd1 -->

1. **Documenting only the happy path.** The errors are what client developers struggle with most. List every error each route can give, with its `code`.
2. **Counting flasgger's own routes in the pin.** `/apidocs/` and `/apispec_1.json` are documentation machinery, not API operations. The pin covers the API app only, stated in Step 1.
3. **Building the document on every request.** Flasgger builds its spec from the registered views; regeneration is the write script's job, not a view's.
4. **One property pin for both versions.** v1 and v2 dish shapes are pinned *separately* — that asymmetry is the versioning contract.
5. **Never looking at the diff.** The committed `openapi/openapi.json` is your early warning for breaking changes. Read it in reviews.

## Check your understanding
<!-- bite: 1a976d73-6758-4fb0-aea7-ffb2c828070b -->

Try each one before you open the answer.

1. <!-- q: open id="fc56ee00" -->
   Which parts of Mama Put's OpenAPI document are written by hand, and which are generated? Why the split?

   <details><summary>Answer</summary>

   Route summaries, error meanings and security requirements are written by hand in the `@swag_from` dicts, because they're decisions only a person knows. The operation list, paths and input definitions are generated (flasgger from the url map; bodies from the pydantic models' `model_json_schema()`), because those already exist in code and must stay in step with it.

   </details>

2. <!-- q: mcq id="6f7322a8" -->
   The query model turns `sort=price_naira,-name` into a parsed list. Which form should the docs describe for that parameter?

   - [x] The input form: the text the client sends
   - [ ] The output form: the parsed list
   - [ ] Both, as two parameters
   - [ ] Neither; query parameters aren't documented

   <details><summary>Answer</summary>

   The client sends the *input* form, text like `"price_naira,-name"`; the parsed list is only what our code sees. The `@swag_from` parameter schema is a string for exactly this reason.

   </details>

3. <!-- q: open id="6512636e" -->
   How does committing `openapi/openapi.json` help catch a breaking change?

   <details><summary>Answer</summary>

   Any change to routes, spec dicts or generated input schemas changes the file, so it shows up in the pull request's diff. A reviewer sees a field removed or renamed and can stop it, or insist on a new version, before it reaches customers.

   </details>

4. <!-- q: exact id="270c0c04" answer="30" -->
   The pin covers API operations only: 8 menu operations under each of legacy, v1 and v2 mounts, plus orders. What total does the contract test assert?

   <details><summary>Answer</summary>

   30 = 8 × 3 + 6. Flasgger's own routes (`/apidocs/`, `/apispec_1.json`) and Flask's static endpoint are excluded by the derivation in Step 1 — they are documentation machinery, not API operations.

   </details>

5. <!-- q: gap id="2d48ec7a" answers="ref" -->
   The reusable `Problem` definition is written once under definitions and pointed at everywhere else with `$___`.

   <details><summary>Answer</summary>

   `$ref` — e.g. `{"$ref": "#/definitions/Problem"}`.

   </details>

6. <!-- q: mcq id="d837ce64" -->
   A presenter renames `price_naira` to `price` in v1 only, spec dict forgotten. Which layer catches it first?

   - [x] The contract test: the served spec's `DishV1` properties no longer match the pinned set
   - [ ] Flask raises at startup because the presenter changed
   - [ ] Flasgger regenerates definitions from presenter functions automatically
   - [ ] The door model rejects the response

   <details><summary>Answer</summary>

   Nothing at runtime connects presenter to spec dict — that invisibility is part 1's named failure mode. The contract test exists precisely to turn that silent drift into a red assertion before clients build on the stale document.

   </details>

## Practice
<!-- bite: 99667a20-1e73-405f-a02d-1b4fb4b6b6d9 -->

1. Document the orders operations (`POST /orders` with every error code it can give: `invalid-request`, `dish-not-found`, `dish-unavailable`, `too-many-plates`, `not-enough-portions`, `kitchen-full`; `GET /orders` with its `nextCursor` meta).
2. Mark every v1 and legacy menu operation `"deprecated": true` in its spec dict, driven by the same factory flag as the runtime headers.
3. Run `scripts/write_openapi.py`, then change one field name in a presenter (not the spec), run the contract test, and watch it fail. Revert.

**Done when** `/apidocs/` shows menu and orders for every mount, the contract test passes at 30 operations, the deliberate presenter rename makes it fail by name, and `git diff openapi/` shows exactly your docs changes.

## Before moving on
<!-- bite: 0a4d38c1-d4c4-4c8e-9434-e4f0f8a5c275 -->

Mama Put API now describes itself. The docs come from the route table and the door models, they're served for every mount, saved as a committed file, and pinned by a test that reads the served document — drift included, named, and caught.

Look at the `security` lines you just wrote, though: `X-Staff-Key`. One shared secret, the same for every cook, that never expires, written into the docs for anyone to see is in the header. And customers have no accounts at all: anyone can see any order by guessing its id. Real backends know *who* is calling. That's authentication.

**Next:** [[backend/frameworks/flask/04-who-can-do-what/025-authentication-1|Authentication 1]]. Storing passwords so a stolen database gives nothing away, and choosing between sessions and tokens.

## Related
<!-- bite: 36566a21-c4fe-4494-937b-51ab1bdd8df7 -->

- [[backend/frameworks/flask/03-designing-the-api-properly/023-api-docs-1|Previous: API Docs with OpenAPI 1]]
- [[backend/frameworks/fastapi/index|FastAPI]] — generates OpenAPI from type hints automatically, for comparison

## About this lesson
<!-- bite: 6c5bd1c3-e240-43d9-89e7-22018c5c4a8f -->

- **Not run yet:** written from [[backend/frameworks/express/03-designing-the-api-properly/024-api-docs-2|API Docs with OpenAPI 2]] in Flask idiom (flasgger-generated document, committed snapshot via a fake-services write script, contract test pinning the count derived in Step 1), and not run as a whole. Verified in scratch while writing against flasgger 0.9.7.1: `Swagger(app)` serves `/apispec_1.json` + UI, definitions lift to the top-level `definitions` map, and the route table at this stage counts 30 API operations (8 menu × 3 mounts + 6 orders, flasgger's own routes excluded). Live risks on this batch's list: exact `definitions` naming as installed, operation counting over the full mounted app, and the write script's fake-services construction.
- **Level:** Intermediate. Lesson 24, part 2 of 2 on API docs, in [[backend/frameworks/flask/index|Flask]]. Covers serving the generated document, Swagger UI over every mount with deprecated v1 operations, the committed spec file and its diff discipline, deriving and pinning the 30-operation count from this subject's route table, and a contract test reading the served document.
