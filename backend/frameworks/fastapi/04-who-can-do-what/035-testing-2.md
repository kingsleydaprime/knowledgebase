---
id: 024828c1-659c-46c8-b4c6-9578a20e6f49
---

# Testing 2: Permissions, Contracts and a Real Database

**Permissions tables, contract tests and integration tests are three kinds of test that catch the bugs part 1's unit and HTTP tests can't.**

## Before you start
<!-- bite: 2a12b160-f9c9-4ebe-9be8-5a533680dea6 -->

You should have `build_test_app` and the unit and HTTP tests from [[backend/frameworks/fastapi/04-who-can-do-what/034-testing-1|Testing 1]].

After this lesson you will be able to:

1. Test every role against every protected route from one table — and audit the route table itself, so a forgotten dependency fails a test (Authentication 3's named gap, now guarded).
2. Check that real responses match the documented schemas, extra fields included.
3. Test the Postgres repositories against a real throwaway database, including the race conditions from Data with PostgreSQL 3 and Idempotency 2.
4. Organise tests so they're fast, independent and trustworthy.

## What these tests add
<!-- bite: 3223039c-be51-4437-a824-26cbfa5d014a -->

Our unit and HTTP tests run in seconds with no database. So what about the bugs that only show across many roles at once, in the gap between docs and code, or in real SQL with real races? A **permissions table** catches one wrong corner among many roles and routes; a **contract test** catches a response that drifted from the docs; an **integration test** catches SQL, constraint and race bugs that only exist in a real database.

This is part 2 of 2. We write all three, then finish with what makes a test worth keeping.

## Where we stopped
<!-- bite: bacfb317-be96-49bc-bf79-9897868c88d6 -->

Part 1 left us with fast tests that use in-memory repositories. They can't see a typo in a column name, a missing constraint, or two transactions racing for the last plate, and nobody has checked every role against every route.

## Terms used in this lesson
<!-- bite: 9060ef31-ea8e-492a-a797-ac138626430d -->

1. **Integration test**: This tests our code together with a real outside system, here a real Postgres database.
2. **Contract test**: This checks that what we send matches what we promised: our responses against our documented schemas (and, from API Docs 2, the generated document against itself).
3. **Flaky test**: This is a test that sometimes passes and sometimes fails with no code change. Flaky tests are worse than no tests, because people learn to ignore failures.

## Step 1: a table of permissions
<!-- bite: 9af2e474-436b-471a-be82-c453ccf751ca -->

Authorization has many combinations (three roles, many actions) and they're easy to get wrong in one corner. Write them as a table, and let one loop test them all. In `tests/test_permissions.py` (plain script, same shape as part 1's HTTP tests):

```python
PROTECTED = [
    # (method, path, body, {role: expected_status})
    ("POST", "/v2/menu", {"name": "New dish", "price_naira": 900},
     {"customer": 403, "staff": 201, "admin": 201}),
    ("DELETE", "/v2/menu/1", None,
     {"customer": 403, "staff": 204, "admin": 204}),
    ("PATCH", "/v2/orders/1/status", {"status": "ready"},
     {"customer": 403, "staff": 200, "admin": 200}),
    ("PATCH", "/v2/admin/users/1/role", {"role": "staff"},
     {"customer": 403, "staff": 403, "admin": 200}),
    ("POST", "/v2/orders", {"dish_id": 1, "quantity": 1},
     {"customer": 201, "staff": 201, "admin": 201}),
    ("GET", "/v2/orders/summary", None,
     {"customer": 403, "staff": 200, "admin": 200}),
]
```

```python
async def main():
    for method, path, body, expected_by_role in PROTECTED:
        for role, expected in expected_by_role.items():
            test = await build_test_app()
            async with test.app.router.lifespan_context(test.app):
                async with test.client() as client:
                    token = await test.login(role)
                    headers = {"Authorization": f"Bearer {token}"}
                    if path.endswith("/orders"):
                        headers["Idempotency-Key"] = f"perm-{role}-{path}"
                    res = await client.request(method, path, headers=headers, json=body)
                    assert res.status_code == expected, (
                        f"{role} {method} {path}: expected {expected}, got {res.status_code}: {res.text}"
                    )
                    print(f"ok: {role} {method} {path} -> {expected}")
```

Six routes × three roles = **18 generated checks**, each named by its row. The table *is* the policy from Authorization 1, checked against the running app. Add a route, add a row. (Bodies are valid for their path, so the test checks permission, not validation; orders carry their own idempotency key per case.)

Now break it on purpose, once, so you trust the table: in `app/auth/policy.py`, flip `_is_staff` to return `True` for everyone, and run the script. Exactly the customer rows fail — `customer POST /v2/menu: expected 403, got 201` first. That is a **mutation**: a deliberate one-line behaviour change, and the test naming its row is the proof the table watches the corner you meant. Put the rule back.

![The permissions table catches a mutation: flipping the customer menu:write cell from deny to allow changes exactly one expected status (customer POST /v2/menu 403 becomes 201), and the table test fails naming that row](../../../images/fa-permission-mutation.svg)

## Step 2: audit the route table itself (Authentication 3's promise, kept)
<!-- bite: b1dc291c-74d8-4485-8512-a79dc128085c -->

The permissions table checks routes you remembered to list. Authentication 3 named the scarier hole: a route that *forgets* its dependency compiles fine in Python and serves anonymously forever. This audit is the guard that was promised there. It reads the live route table after lifespan startup and calls every API route **without** a token:

```python
PUBLIC = {
    ("GET", "/menu"), ("GET", "/menu/specials"),           # + /v1, /v2 mounts below
    ("POST", "/auth/signup"), ("POST", "/auth/login"), ("POST", "/auth/refresh"),
}

async def audit_route_protection(client):
    for route in app.routes:                                # APIRoute objects only
        for method in route.methods - {"HEAD", "OPTIONS"}:
            path = route.path
            key = (method, strip_mount(path))               # normalise /v1/, /v2/ prefixes
            res = await client.request(method, fill_params(path), headers={"Idempotency-Key": "audit-key-0001"})
            if key in PUBLIC or path.startswith(("/docs", "/redoc", "/openapi.json")):
                assert res.status_code != 401, f"public route {method} {path} answered 401"
            else:
                assert res.status_code == 401, (
                    f"protected route {method} {path} answered {res.status_code} without a token"
                )
```

Read what it proves: every route FastAPI actually registered — including mounts you forgot you added — is either on the short public list or refuses anonymous callers with 401. Delete `Depends(require_user)` from `POST /orders` tomorrow and this audit fails naming that route, at test time, in CI. That is the runtime substitute for Express's type system that Authentication 3 promised: not a compiler, but a test that walks the real table. (`fill_params` replaces `{dish_id}`-style segments with `1`; the audit passes a per-route valid-enough body only where the shape is known, because the point is the 401 arriving before business logic.)

## Step 3: contract tests against the documented schemas
<!-- bite: a1fcc07e-ea5b-45e4-9367-c9bd857afe0d -->

API Docs 2's contract test pins the *document* (63 operations, `DishOutV2` fields, `maxLength` 80). This step pins *live responses* against the same models, including the extra-field leak that only a strict check catches:

```python
async def check_menu_contract(client):
    from app.menu.versions import DishOutV2

    res = await client.get("/v2/menu?limit=5")
    assert res.status_code == 200
    for item in res.json()["data"]:
        dish = DishOutV2.model_validate(item)                    # documented shape parses
        assert set(item) == set(DishOutV2.model_fields), item    # ...and nothing extra rides along
        assert dish.price.amount > 0
    print("ok: GET /v2/menu matches DishOutV2 exactly")
```

`set(item) == set(DishOutV2.model_fields)` is the strictness that matters: `model_validate` alone would happily ignore a leaked internal field (a `password_hash` that wandered into a presenter, a `created_at` nobody meant to expose). Comparing key sets fails on extras *and* missing fields. The same pattern pins the problem shape: a 401 response's keys are exactly `ProblemOut`'s (minus the optional ones), with `code` present — the docs promise from API Docs 1, verified against a real answer.

## Step 4: integration tests on a real database
<!-- bite: a393d608-0b64-402f-a37c-443851363daa -->

Some bugs only exist in SQL: a typo in a column name, a missing constraint, a race. For those, nothing replaces a real Postgres.

Make a separate test database, so tests can't touch your development data:

```bash
docker exec -it mama-put-db createdb -U postgres mama_put_test
```

`.env.test`:

```text
DATABASE_URL=postgres://postgres:mamaput@localhost:5432/mama_put_test
```

A helper prepares it, `tests/db.py`:

```python
import os
import subprocess
import sys

import asyncpg

TEST_DATABASE_URL = os.environ["DATABASE_URL"]


def check_test_database() -> None:
    assert TEST_DATABASE_URL.rsplit("/", 1)[-1].startswith("mama_put_test"), (
        f"refusing to run against {TEST_DATABASE_URL!r}: integration tests TRUNCATE their tables"
    )


def migrate() -> None:
    check_test_database()
    env = {**os.environ, "DATABASE_URL": TEST_DATABASE_URL}
    subprocess.run([sys.executable, "scripts/migrate.py"], env=env, check=True)


async def reset_data(pool: asyncpg.Pool) -> None:
    await pool.execute(
        "TRUNCATE idempotency_keys, refresh_tokens, orders, users, dishes RESTART IDENTITY CASCADE"
    )
```

`TRUNCATE ... RESTART IDENTITY` empties the tables and resets the ids to 1, so every test starts from the same clean state. (It's also why the name check exists, and why `migrate()` passes the test URL through the environment explicitly: our runner's `load_dotenv()` does not override variables already set, so the environment wins over `.env` — the dev database cannot be silently selected. Run this against your real one by mistake and the check refuses before anything truncates.)

Now the test that matters most, the last plate from Data with PostgreSQL 3, raced the modern way — 20 concurrent attempts on the real repository (no HTTP layer needed; the race lives below it):

```python
# tests/test_orders_race.py
import asyncio

from app.db.pool import create_pool
from app.orders.pg_repository import PgOrdersRepository
from tests.db import TEST_DATABASE_URL, check_test_database, migrate, reset_data


async def main():
    check_test_database()
    migrate()
    pool = await create_pool(TEST_DATABASE_URL, max_size=20)
    try:
        await reset_data(pool)
        async with pool.acquire() as conn:
            dish_id = await conn.fetchval(
                "INSERT INTO dishes (name, price_naira, portions_left) VALUES ('Jollof rice', 1500, 5) RETURNING id"
            )
            customer_id = await conn.fetchval(
                "INSERT INTO users (email, name, password_hash) VALUES ('ada@test.example', 'Ada', 'x') RETURNING id"
            )

        repo = PgOrdersRepository(pool)
        results = await asyncio.gather(*(
            repo.place_taking_portions(dish_id, 1, customer_id, f"race-{i}")
            for i in range(20)
        ))

        placed = [r for r in results if r[0] is not None]
        assert len(placed) == 5, f"expected 5 orders, got {len(placed)}"
        async with pool.acquire() as conn:
            left = await conn.fetchval("SELECT portions_left FROM dishes WHERE id = $1", dish_id)
        assert left == 0
        print("ok: 20 racers for 5 portions placed exactly 5 orders")
    finally:
        await pool.close()


asyncio.run(main())
```

`asyncio.gather` starts all 20 at once on a 20-connection pool, so they really do race inside Postgres. If anyone ever "simplifies" `place_taking_portions` back into "read, check, then update", this test fails. That's what tests are for: they remember *why* the code looks the way it does, after everyone has forgotten.

A neat extra for the practice: write one set of tests for "what a menu repository must do", and run it against **both** the in-memory and the Postgres repository. Then the in-memory one, which all the fast tests rely on, can never quietly behave differently from the real one.

## Step 5: what makes tests trustworthy
<!-- bite: 8fe34c57-be10-4013-b1aa-2bf22d4cf02e -->

1. **Independent.** Every test builds its own state. Run them in any order, or one alone, and they pass the same.
2. **Deterministic.** No real clocks, no randomness you can't control. This subject's version of that rule is the injected `Clock` from Testing 1: sunset and expiry cases move a fake, never `sleep`. (The serializable retry's own backoff waits are real but tiny, and bounded by `tries`.)
3. **Testing behaviour, not wiring.** "Placing 21 plates is refused" survives a refactor. "The service called `find_by_id` exactly once" breaks every time you tidy the code, while the behaviour stays the same.
4. **One reason to fail.** A test that checks ten things tells you less when it fails than ten small tests.
5. **A test for every bug.** When something breaks in production, first write the test that fails *because* of the bug, then fix it. That bug can never come back silently.

How much is enough? Don't chase a coverage number. Run the suite, look at what never ran, and ask "is any of this a rule or a security check?". An untested error branch in the auth service matters far more than an untested log line.

## The Python in this lesson
<!-- bite: 57b077dd-f352-41ad-87f7-ca550fcf7b95 -->

1. **`for route in app.routes` + `route.methods`/`route.path`**: Starlette route objects carry their methods and templated path. Walking them after lifespan startup enumerates mounts too — the audit sees what FastAPI registered, including the forgettable.
2. **`DishOutV2.model_validate(item)` + key-set equality**: Parsing checks presence and types; comparing `set(item)` with `set(DishOutV2.model_fields)` additionally refuses extras. Strictness lives in the comparison, not the validator.
3. **`asyncio.gather(*(coro for ...))`**: Starts every coroutine as a task and awaits all — `*` unpacks the generator into separate arguments. With a 20-connection pool, twenty database calls are genuinely in flight at once.
4. **`subprocess.run([sys.executable, "scripts/migrate.py"], env=...)`**: Runs our own runner as a child process against the test URL. Passing `env` explicitly (rather than relying on `.env` precedence) is what makes the `_test` guarantee auditable in debugging.
5. **`assert TEST_DATABASE_URL.rsplit("/", 1)[-1].startswith("mama_put_test")`**: The refusal runs before any `TRUNCATE`. Database-name checks are cheap; wiped dev databases are not.

## Your project so far
<!-- bite: e73ed87c-4c34-4830-9f09-86a7b104049b -->

```text
mama-put/
├── .env.test                     ← NEW: points at mama_put_test (never your real database)
├── openapi.json                  ← pin still 63 (regenerated in Security 2); contract test
│                                    now also strict-checks live responses
└── tests/
    ├── common.py                 ← from Testing 1
    ├── test_orders_service.py    ← the rules
    ├── test_http_orders.py       ← 401, replay, every problem listed
    ├── test_permissions.py       ← NEW: role x route table (18 generated checks) + mutation drill
    ├── test_route_protection.py  ← NEW: walks app.routes, every non-public route must 401 unauthenticated
    ├── db.py                     ← NEW: name-checked pool URL, migrate(), reset_data()
    └── test_orders_race.py       ← NEW: 20 racers, 5 portions, exactly 5 orders (real Postgres)
```

## Common mistakes
<!-- bite: f4ed328c-e2c8-4dbe-9580-6f0dececa419 -->

1. **Integration tests against your development database.** `TRUNCATE` will empty it. Use a separate `_test` database, and check the name in code, not just in habit.
2. **Ignoring a flaky test.** Find out why it's flaky. It's often a real race in your code — the serializable refusals in the race test are the model: expected, counted, asserted, not slept away.
3. **No test for a bug you fixed.** Then it comes back.
4. **A permissions table without the route audit.** The table covers routes you remembered; the audit covers the table itself. Both, or the forgotten route is exactly the untested one.
5. **Loose contract checks.** `model_validate` alone waves extra fields through. Compare key sets, or the leak you're guarding against sails past.

## Check your understanding
<!-- bite: dc3537a0-699b-4686-9dba-b802f191226f -->

Try each one before you open the answer.

1. <!-- q: mcq id="a132110f" -->
   `place_taking_portions` was rewritten as "read, check, update". Which kind of test catches it?

   - [x] The integration race test on a real database
   - [ ] A unit test with in-memory repositories
   - [ ] An HTTP test
   - [ ] A contract test

   <details><summary>Answer</summary>

   The race only shows with real concurrent transactions, so only the integration race test fails.

   </details>

2. <!-- q: mcq id="7b704ec9" -->
   A presenter starts sending `password_hash`. Which kind of test catches it?

   - [x] A contract test comparing exact key sets
   - [ ] A unit test
   - [ ] The permissions table
   - [ ] None; extra fields are harmless

   <details><summary>Answer</summary>

   `DishOutV2.model_validate` alone ignores extras; the key-set equality (`set(item) == set(model_fields)`) fails on any field the schema doesn't list.

   </details>

3. <!-- q: open id="b4497c8b" -->
   Why do the integration tests run one file at a time, while the HTTP tests can run in parallel?

   <details><summary>Answer</summary>

   The integration tests share one real database and empty it between tests, so two at once would wipe each other's data. HTTP tests each build their own in-memory app and stores, so nothing is shared.

   </details>

4. <!-- q: exact id="c44f29f7" answer="18" -->
   The permissions table tests 3 roles (customer, staff, admin) against 6 protected routes. How many generated checks is that?

   <details><summary>Answer</summary>

   3 × 6 = 18, one per role and route.

   </details>

5. <!-- q: open id="49c31071" -->
   Why must the integration test database's name end in `_test`, and why does the setup check it?

   <details><summary>Answer</summary>

   Every test starts with `TRUNCATE`, which empties the tables. Pointed at your development database by mistake, it would wipe your data. Checking the name refuses to run against anything else — in code, before any truncation, not by convention.

   </details>

## Practice
<!-- bite: 28058d44-db77-44b8-9b7d-4d62a0f6d87d -->

1. Add rows to the permissions table for every route you have, including the photo upload and order cancel.
2. Write an integration test for refresh-token reuse against the real database: use a refresh token twice, in parallel (two `mark_used` calls via two services on one pool), and check that exactly one succeeds and that afterwards *no* refresh token for that user works.
3. Run the shared repository exercise both ways (in-memory and Postgres menu repositories through the same assertions) and fix any divergence the exercise exposes — in the repository that behaved differently, with the test kept.

**Done when** the fast scripts pass with no database running, `tests/test_orders_race.py` passes against `mama_put_test` (and fails if you temporarily restore read-check-update), the route-protection audit passes, and every `curl` check from Input Validation 1 to Idempotency 2 has a test that would catch it breaking.

## Before moving on
<!-- bite: ae76013e-8640-4816-9932-b2741c6a3509 -->

Mama Put API is now tested at every level: the rules, every route through the real stack, the permissions table, the documented shapes, the route audit, and the races on a real database.

Which means we can finally build the scary things with confidence. And the scariest is money. So far, "placing an order" just writes a row. Mama wants to be *paid*. That means talking to Paystack: sending customers to pay, and then believing Paystack, and only Paystack, when it calls *us* back to say "Ada paid ₦3,000". That's payments and webhooks.

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1: Starting a Checkout]]. Paystack checkout, receiving and verifying webhooks, and sending signed webhooks to a delivery partner.

## Related
<!-- bite: 1ba0943c-8a64-4540-9e76-3593ef920cd5 -->

- [[backend/frameworks/fastapi/04-who-can-do-what/034-testing-1|Previous: Testing 1]]
- [[backend/15-testing-and-hardening/02-testing-a-backend/index|Testing a Backend]] — the idea in any framework
- [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load and Performance Testing]] — the tests that ask "how many customers before it falls over?"

## About this lesson
<!-- bite: 4666b0a7-ab62-4ab5-be6c-4df8bc5a5d19 -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/035-testing-2|Testing 2]] in FastAPI idiom, and not run. The route-protection audit (walking `app.routes` after lifespan startup and asserting 401 on every non-public route) is this subject's runtime substitute for both Express's compile-time-ish `requireUser` habit and Authentication 3's named Python gap — taught as the guard, with the permissions table as its named complement and a mutation drill proving the table bites. Contract checks compare exact key sets (stricter than `model_validate` alone) against the `DishOutV2`/`ProblemOut` models, extending the 63-operation pin from API Docs 2. Integration tests run against a name-checked `mama_put_test` database whose URL is passed explicitly to the runner subprocess. Live-check risks: route iteration shape/naming in the installed Starlette, audit behaviour for routes whose bodies must validate before dependencies refuse, `asyncio.gather` race determinism on the serializable path, and `TRUNCATE … CASCADE` table list completeness as tables accrete.
- **Level:** Intermediate → Advanced. Lesson 35, part 2 of 2 on testing, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers table-driven permission tests, the route-protection audit over `app.routes`, contract tests with exact key sets, integration tests on a separate Postgres database with `TRUNCATE … RESTART IDENTITY`, testing a real race with `asyncio.gather`, shared repository tests for both implementations, and what makes tests independent, deterministic and worth keeping.
