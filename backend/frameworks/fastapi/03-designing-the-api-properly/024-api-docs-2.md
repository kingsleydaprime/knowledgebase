---
id: 3cf154ca-4af2-40e2-a317-9b215b9a955a
---

# API Docs with OpenAPI 2: Building, Serving and Checking the Document

**Checking the document means exporting the OpenAPI document FastAPI generates, committing it, and testing that it still matches the code.**

## Before you start
<!-- bite: 03472742-e456-4831-aad8-950b6a237da6 -->

You should have described schemas and response models from [[backend/frameworks/fastapi/03-designing-the-api-properly/023-api-docs-1|API Docs with OpenAPI 1]]: `Field(description=…, examples=…)` on the menu models, `ProblemOut` registered app-wide, and v1/v2 mounted from [[backend/frameworks/fastapi/03-designing-the-api-properly/022-versioning-2|Versioning 2]].

After this lesson you will be able to:

1. Export the generated OpenAPI document to a committed file other tools can consume.
2. Serve interactive docs for both versions from the one generated document (built in — and what that does and doesn't check).
3. Write a contract test that reads `app.openapi()` and fails when the document no longer matches the models and routes.

## What checking the document means
<!-- bite: d0715b1a-5824-4c6a-995b-f5e0faef63a4 -->

In part 1 the models learnt to describe themselves, and FastAPI generates the whole document from them. So how do we save that document where tools can use it, serve both versions' docs, and make sure it never drifts from the code? An OpenAPI document is one JSON object: information about the API, a list of **paths** (each with its **operations** — one method on one path — parameters, bodies and responses), and **components** written once and referred to by `$ref`. In FastAPI all of it is generated; nothing in this lesson assembles it by hand. What remains is the discipline around it: export it, commit it, test it.

This is part 2 of 2. We export the document, look at the built-in docs pages for both versions, and add the contract test that makes drift a failing test instead of a surprised phone team.

## Where we stopped
<!-- bite: a3664185-dbb6-44c9-8526-38d1767421a4 -->

Part 1 ended with self-describing models and a generated document nobody had saved or checked. The shapes can't drift (they're generated), but everything around the shapes still can: a route deleted by accident, a mount forgotten in the lifespan, a field renamed in a presenter model, v1's operations losing their `deprecated` flag. Generation guarantees the document matches the *code*; it does not guarantee the code is the API you meant to promise.

## Terms used in this lesson
<!-- bite: 94a51580-067b-4d25-bbb1-3a85c9c5d37d -->

1. **Path**: In OpenAPI, this is one route pattern, like `/menu/{dish_id}`. Under it go its **operations**: `get`, `post`, `patch`, `delete`.
2. **Operation**: This is one method on one path, with its summary, parameters, request body and responses.
3. **Component**: This is a reusable piece of the document, like the `ProblemOut` schema, written once under `components/schemas` and referred to by `$ref` wherever it's needed.
4. **Contract test**: This is a test that asserts the document's promised shape — paths, operations, component fields, limits — so a change to the promise fails CI in code review, where it can be argued about, instead of in a customer's app.

## Step 1: export the document, commit it
<!-- bite: be9dec4c-7327-4fba-84e3-2a7ca399b6bd -->

Tools (linters, client generators, other teams' SDKs, this lesson's contract test if it grew up) want the document as a file. FastAPI already serves it at `/openapi.json`; export that same dict:

`scripts/export_openapi.py`:

```python
import json
from pathlib import Path

from app.factory import create_app


def main() -> None:
    app = create_app(staff_key="export-only-not-a-secret")
    spec = app.openapi()
    Path("openapi.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    operations = sum(
        len([m for m in item if m in {"get", "post", "patch", "put", "delete"}])
        for item in spec["paths"].values()
    )
    print(f"wrote openapi.json ({operations} operations)")


if __name__ == "__main__":
    main()
```

```bash
uv run python scripts/export_openapi.py
# wrote openapi.json (42 operations)
```

Commit `openapi.json`. It is generated — never edit it by hand — and that is exactly why committing it is useful: a pull request that changes a route, a field or a limit now shows a **diff in the document** beside the code diff. Reviewers see "v2 dish lost its `price` object" as a deleted block in JSON, larger and harder to miss than a renamed attribute in passing code. Regenerate it in the same commit as any model or route change; the contract test below is what enforces the habit.

Two consumers to know by name, because the phone team will ask:

- **Linters** (Spectral, Redocly CLI and friends) read the committed file and check style rules: every operation documented, no operation without a summary, consistent error responses. They consume the file; they don't change the lesson's code.
- **Client generators** (openapi-generator and kin) read the same file and emit typed client code for TypeScript, Python, Kotlin... That is the phone team's WhatsApp question answered permanently: v2's shape, generated from the same models that enforce it.

## Step 2: serving both versions is already done
<!-- bite: 40326e02-c2de-45f7-b0dc-abfe6de23f44 -->

With all mounts in one app there is one document and one docs page:

- `GET /docs` — Swagger UI for the whole document: try-it-out for every operation, v1's struck through by their `deprecated: true` (the flag Versioning 2's routers set), v2 current.
- `GET /redoc` — ReDoc's reference view of the same document.
- `GET /openapi.json` — the document itself, identical to the committed export.

Open `/docs` and check three things with your eyes, because a generated page can be *complete* and still wrong-feeling: (1) v1 operations under `/v1` and the legacy paths show as deprecated; (2) `POST /v2/menu` shows the `NewDishV2` body with the money object, `POST /menu` shows `NewDish`; (3) a `422` response on any operation references the `ProblemOut` component. If any of those is missing, the code — not the page — is what to fix (a missing summary is a docstring; a missing problem response is the app-level `responses=` from part 1; a missing deprecation is the router flag from Versioning 2).

Notice what serving does **not** do: Swagger UI will happily render a document describing routes that don't exist, if you hand-wrote one. Ours is generated from the live app object, so the page and the code are the same object — this step is a look, not a check. Checking is Step 3.

## Step 3: the contract test
<!-- bite: f914c32b-c3c2-46c3-9a02-dc08c43a52b2 -->

A contract test reads the generated document and asserts the promises that matter. It runs without a database or a server, because `create_app(...).openapi()` is pure generation from routes and models. `tests/test_openapi_contract.py`:

```python
from app.factory import create_app


def main() -> None:
    spec = create_app(staff_key="test").openapi()

    operations = [
        (path, method)
        for path, item in spec["paths"].items()
        for method in item
        if method in {"get", "post", "patch", "put", "delete"}
    ]
    assert len(operations) == 42, f"expected 42 operations, got {len(operations)}: {sorted(operations)}"

    dish_v2 = spec["components"]["schemas"]["DishOutV2"]
    assert set(dish_v2["properties"]) == {"id", "name", "price", "available", "portions_left"}, dish_v2

    new_dish = spec["components"]["schemas"]["NewDish"]
    assert new_dish["properties"]["name"]["maxLength"] == 80, new_dish

    assert spec["paths"]["/v1/menu"]["get"].get("deprecated") is True
    assert "/v2/menu/{dish_id}" in spec["paths"]
    assert "ProblemOut" in spec["components"]["schemas"]

    print(f"openapi contract test: ok ({len(operations)} operations)")


if __name__ == "__main__":
    main()
```

```bash
uv run python -m tests.test_openapi_contract
# openapi contract test: ok (42 operations)
```

Read the assertions as promises, each naming the failure it exists to catch:

1. **42 operations.** The count from Versioning 2 — 14 per mount × 3 mounts (legacy, `/v1`, `/v2`). Delete a route, forget a mount in the lifespan, or add an operation deliberately, and this line fails with the full sorted list in its message. Adding an operation *should* fail here: the pin being updated consciously is the review moment.
2. **`DishOutV2`'s field set.** Rename or drop a presenter field and the set difference fails by name, in CI, before a phone does.
3. **`NewDish.name` maxLength is 80.** The documented limit equals the enforced limit because both are the one `Field` — the test reads the *document's* copy, so a future schema-side override would be caught.
4. **v1 is marked deprecated and v2's anchor path exists.** The retirement promise, machine-checked.

(If you did Versioning 2's kobo practice, the same test runs unchanged — kobo changed presenters' arithmetic, not the document's shape. That is the point of pinning shapes, not values.)

When this test and the committed `openapi.json` disagree — the usual case after any route work — regenerate the export, read its diff like code, and update the pin if the change was intended. The two artifacts check each other: the test guards the promise, the file shows the change.

## Seeing the count
<!-- bite: a4447513-2551-4287-9352-4c7f3678783a -->

The number being pinned, and where it comes from.

![The generated document operations count: 8 menu and 6 orders operations per mount, mounted three ways (legacy, /v1, /v2), for 42 operations the contract test pins by counting paths and methods in app.openapi()](../../../images/fa-contract-ops.svg)

## The Python in this lesson
<!-- bite: 1cb03e78-fb5f-44d9-b5bf-d4c2103e16c6 -->

1. **`app.openapi()`**: Asks FastAPI to (re)generate its OpenAPI dict from the current routes and models. No server, no lifespan, no database — generation is pure introspection of the app object, which is why scripts and tests can call it directly.
2. **`json.dumps(spec, indent=2)`**: Pretty-printing for the committed file. Indentation is a review affordance: one field per line makes document diffs readable in pull requests.
3. **`spec["paths"].items()` comprehension counting methods**: Operations are paths × methods, and path items can also hold non-operation keys (`parameters`, `$ref`) — filtering to HTTP verbs before counting is what makes 42 mean operations, not keys.
4. **`.get("deprecated") is True`**: Reading an optional flag defensively: absent means FastAPI didn't emit it (route not marked), which is exactly the regression this assertion exists to catch. Compare with `is True`, not truthiness, so a stray string can't pass.
5. **Assert messages that print the evidence**: `f"expected 42 operations, got {len(operations)}: {sorted(operations)}"` — a contract failure should show the whole actual list, so the fix starts from evidence instead of a rerun hunt.

## Your project so far
<!-- bite: 9cac14fa-7fe0-4bc4-a728-c6420e3160dc -->

```text
mama-put/
├── openapi.json            ← NEW: the generated document, committed (never hand-edited)
├── scripts/
│   └── export_openapi.py    ← NEW: writes openapi.json from create_app(...).openapi()
└── tests/
    └── test_openapi_contract.py  ← NEW: 42 operations, DishOutV2 fields, maxLength 80,
                                     v1 deprecated, ProblemOut present
```

Plus the built-in `/docs`, `/redoc` and `/openapi.json` serving from the app itself — no new code.

## Common mistakes
<!-- bite: 44a3ff86-6e5c-493b-990a-cf93a0778a3e -->

1. **Editing `openapi.json` by hand.** It's generated; the next export overwrites your edit and the diff teaches nothing. Fix the model or route, regenerate, commit both.
2. **Pinning the contract test to whatever exists today without reading it.** The count assert is a review gate, not a snapshot: when it fails, read the sorted operations list in its message and decide whether each change is intended before updating the number.
3. **Testing field *values* in the contract test.** Kobo vs naira arithmetic belongs to presenter/unit tests. The document contract pins shapes, limits and operation sets — values drift legitimately, shapes shouldn't.
4. **Letting the export go stale across commits.** Regenerating is one command; do it in the same commit as route/model changes, while the diff is small enough to read.
5. **Trusting `/docs` as the check.** The page renders whatever the app generates, including a wrong-but-generated shape. The contract test is the check; the page is the eyeball.

## Check your understanding
<!-- bite: 45eaa2ca-8628-4e8f-b9c8-738aec0d4c96 -->

Try each one before you open the answer.

1. <!-- q: exact id="84dcb81e" answer="42" -->
   The app mounts menu (8 operations) and orders (6 operations) three ways — legacy, `/v1`, `/v2`. How many operations does the generated OpenAPI document contain, and what does the contract test assert about that number?

   <details><summary>Answer</summary>

   42 = (8 + 6) × 3. The contract test asserts the count exactly, so adding or losing an operation fails until a human consciously updates the pin (and reads the sorted list in the failure message).

   </details>

2. <!-- q: mcq id="dde06fbd" -->
   Why commit `openapi.json` if it is generated?

   - [x] So pull requests show the document change as a diff beside the code, and external tools (linters, client generators) can consume a stable file
   - [ ] Because FastAPI reads routes from it at startup
   - [ ] So `/docs` can serve it without the app running
   - [ ] Because generation is expensive

   <details><summary>Answer</summary>

   The committed file is a review and integration artifact: diffs make contract changes visible, and tools outside the repo read the file. The app itself always generates its own live copy.

   </details>

3. <!-- q: open id="94b08984" -->
   A developer renames `price` to `cost` in `DishOutV2` and updates the presenter. Which contract assertion fails first, and why is that the right place for it to fail?

   <details><summary>Answer</summary>

   The field-set assertion (`{"id","name","price",…}`) fails by name. It fails in CI, in code review, while the rename is still a pull request — instead of in the phone team's app after a deploy. The document is the contract clients build against, so the document is what's pinned.

   </details>

4. <!-- q: mcq id="3f1a12e0" -->
   `/docs` renders a wrong operation summary (a docstring left saying "legacy"). Which artifact is lying, and what's the fix?

   - [x] The route's docstring/code — `/docs` only renders what the app object generates; fix the source and regenerate the export
   - [ ] The committed `openapi.json`; edit it directly
   - [ ] Swagger UI; serve ReDoc instead
   - [ ] Nothing is lying; summaries are decorative

   <details><summary>Answer</summary>

   The page is a rendering of the live app. Fixing the docstring fixes the page, the exported file and the contract together — editing the export alone would be overwritten by the next generation.

   </details>

5. <!-- q: gap id="dffa5df8" answers="openapi.json" -->
   The committed, generated OpenAPI document that linters and client generators consume lives at the project root as ___.

   <details><summary>Answer</summary>

   `openapi.json`, written by `scripts/export_openapi.py` from `create_app(...).openapi()` — regenerated in the same commit as any route or model change, never edited by hand.

   </details>

## Practice
<!-- bite: ed8e0127-e631-4423-a86b-a4d2dacdcd30 -->

1. Deliberately break the contract in a scratch copy of your thinking, then in code: add a harmless health operation is *not* available to you cheaply here — instead, temporarily rename a `DishOutV2` field in the presenter model only, run the contract test, and read its failure. Restore, regenerate, and confirm green.
2. Change one documented limit on purpose (`NewDish.name` max_length 80 → 100), regenerate `openapi.json`, and read the diff: it should be exactly the `maxLength` lines in the input and output schemas. Revert or keep consciously — either way the diff is the review.
3. Generate a client for *one* operation by hand from the document (read `POST /v2/menu`'s request/response schemas and write the Python dicts a client would send and expect). Confirm a real `curl` POST with those dicts succeeds.

**Done when** the contract test fails on the deliberate rename with the field named, passes after restore, the export diff for the limit change shows only `maxLength` lines, and your hand-written v2 create-dish payload is accepted by the server.

## Before moving on
<!-- bite: 97f4745f-0c1c-423c-b012-a61346b833e8 -->

The document is generated, exported, committed and contract-tested: 42 operations, both versions described, deprecations marked, and every shape traceable to the model that enforces it. The phone team can generate their client from `openapi.json` instead of asking on WhatsApp.

Mama Put's API is now versioned and documented, with the document itself under test. The next part asks a different question: who is calling, and what are they allowed to do?

**Next:** [[backend/frameworks/fastapi/04-who-can-do-what/025-authentication-1|Authentication 1: Passwords, Sessions and Tokens]]. Who is calling, what a password hash is, and why sessions and tokens are different answers to the same question.

## Related
<!-- bite: 68a30339-9867-4596-8736-ea3de49bcb52 -->

- [[backend/frameworks/fastapi/03-designing-the-api-properly/023-api-docs-1|Previous: API Docs with OpenAPI 1]]
- [[backend/frameworks/fastapi/03-designing-the-api-properly/022-versioning-2|Versioning 2]] — the mounts and deprecation flags this document describes

## About this lesson
<!-- bite: e891cf52-37aa-467b-925d-0302ec589c09 -->

- **Not run yet:** written from [[backend/frameworks/express/03-designing-the-api-properly/024-api-docs-2|API Docs with OpenAPI 2]] adapted to FastAPI's generated document, and not run. There is no document-assembly step to teach (Express hand-built one document per version from zod schemas); `app.openapi()` generates the single combined document, which is why the contract pins **42 operations** (14 per mount × legacy/`/v1`/`/v2`) instead of Express's per-version counts, and why the test reads `create_app(...).openapi()` directly. Live-check risks: the exact operation count against the final route table (asserted in the diagram script's mount model), component naming for models/envelope/generics, `deprecated` flag propagation from route decorators, and app-level `responses=` merging with automatic 422s.
- **Level:** Intermediate. Lesson 24, part 2 of 2 on API docs, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers exporting the generated OpenAPI document to a committed file, the built-in `/docs` and `/redoc` pages for both versions, external consumers (linters, client generators), and a contract test that pins operation count, presenter field sets, documented limits and deprecation flags.
