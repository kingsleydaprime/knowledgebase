---
id: 0fad6d7b-e010-4824-ae13-8f64e482c073
---

# Testing 1: Unit and HTTP Tests

**A test is a small program that runs a piece of your code with known inputs and checks the result, so the computer, not you, does the "did I break anything?" checking, every time you change something.**

## Before you start
<!-- bite: 99562ec0-cd55-4d10-ad9b-aa05bce47bcf -->

You should have idempotent orders from [[backend/frameworks/flask/04-who-can-do-what/033-idempotency-2|Idempotency 2]]. You've already written tests twice without noticing: the fake-menu service test in [[backend/frameworks/flask/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] and every `curl` walk since.

After this lesson you will be able to:

1. Choose the right kind of test for each thing: unit, HTTP, integration, and contract.
2. Write unit tests for the business rules as plain scripts run as modules — this subject's runner, stated plainly (no pytest, by choice).
3. Test the whole Flask app, WSGI middleware and hooks and all, through `app.test_client()` with fakes injected through `create_app(...)` — the factory *is* the override mechanism.

## What a test is
<!-- bite: 814523aa-60a9-455a-8e0f-4d2c8aed88bb -->

For thirty lessons we've checked Mama Put API by hand with `curl`. Change one line tomorrow and you'd have to run a hundred of those checks again. So how do we hand that checking to the computer — in Flask's own shape? This lesson and the next turn our `curl` checks into tests that run in seconds, so you can change code without being afraid of it.

This is part 1 of 2. Here we choose which tests to write, set up the (deliberately boring) runner, and write unit and HTTP tests. Part 2 adds a permissions table, contract tests and integration tests on a real database.

## Where we stopped
<!-- bite: 676c8904-f696-40dc-9c72-51667df3b60a -->

Count the `curl` checks from the last fifteen lessons: wrong passwords, refresh token reuse, Ada reading Bayo's order, the last plate, 20 orders for 5 portions, replayed idempotency keys, too-big photos, deprecated v1 headers. Easily a hundred.

Tomorrow you change one line in the auth service. Which of those hundred checks might it break? You don't know, so either you run them all by hand (you won't), or you ship and hope. Tests end that choice.

## Think of it like this
<!-- bite: 1e355e51-f1f4-4caa-b65d-f9c893999556 -->

Before Mama Put opens each morning, Mama tastes every pot. Not a whole plate, just a spoon from each. If the stew is too salty, she finds out now, not from a customer at lunch.

Tests are those spoons. A quick taste of every important thing, every time anything changes, before customers find the problem.

**Where the picture stops working.** Mama tastes what she cooked today. Tests also taste what you cooked *last month*: every old bug you fixed gets a test, so it can never quietly come back.

## Terms used in testing
<!-- bite: 033d2960-dbea-41bc-adb3-1a463cad8c26 -->

1. **Unit test**: This tests one small piece, like the orders service, on its own, with fakes standing in for what it depends on. It runs in milliseconds.
2. **HTTP test**: This sends real requests through the whole Flask app (WSGI middleware, routing, hooks, validation, error handling) but with in-memory repositories. Ours use Flask's built-in **`test_client()`**, which calls the WSGI app directly, with no port and no server process.
3. **Fixture**: This is the data a test starts from, like "a dish with 1 portion left and a customer called Ada".
4. **Fake clock**: This is an injected controllable "now" — or, in this subject's time-sensitive cases, crafted inputs (an already-expired token claim, an already-drained bucket with `take(now=...)`) — so tests never sleep. Part 2 adapts this properly; the shape is introduced here because the bucket already takes `now`.

## Step 1: which tests, how many
<!-- bite: 86eb9156-0ba0-4fb7-ac47-a803e3397de6 -->

Different tests catch different bugs, at different costs:

| Kind | Example | Speed | Catches |
|---|---|---|---|
| Unit | "21 plates is `too-many-plates`" | ~1 ms | wrong business rules |
| HTTP | "`POST /orders` without a token is 401 with the problem shape" | ~5 ms | wrong routes, hook order, status codes, response shapes |
| Integration | "20 parallel orders for 5 portions give exactly 5" | ~50 ms | wrong SQL, missing constraints, races |
| Contract | "every dish in `GET /v2/menu` matches the documented `DishV2` set" | ~5 ms | docs and code drifting apart |

Write **many** unit and HTTP tests, because they're fast and pinpoint the problem. Write **fewer** integration tests, for the things only a real database can show: SQL, constraints, transactions and races. That's the usual shape, sometimes drawn as a pyramid: lots at the bottom, fewer at the top.

![Four kinds of test for Mama Put: many unit tests (about 1 ms, wrong business rules) and HTTP tests through app.test_client (about 5 ms, routes, hooks, statuses and shapes), contract tests (about 5 ms, docs and code drifting apart), and fewer integration tests (about 50 ms, wrong SQL, constraints and races)](../../../images/fl-test-kinds.svg)

## Step 2: the runner — plain scripts, run as modules
<!-- bite: c58b9ed3-f03f-4494-b3b6-8a2ca0ef948c -->

This subject has run its checks as plain Python scripts since Wiring Dependencies (`uv run python -m tests.test_orders_service`), with `assert` doing the checking and a printed `ok` line doing the reporting. That stays the runner here, deliberately: **no pytest**, so the test suite has zero extra dependencies to install, break, or learn — and every test file is just a small program you already know how to run. (Pytest is a fine tool and most Flask shops use it; the cost of adopting it mid-course is a second framework to explain for zero extra coverage of *this* API's behaviour. The asserts inside are real asserts either way — a failed one raises `AssertionError`, the process exits non-zero, and CI sees red.)

The discipline that makes plain scripts work:

1. **One file per subject area**, under `tests/`, each runnable as a module: `uv run python -m tests.test_orders_service`, `uv run python -m tests.test_orders_routes`, and so on. Module runs put the project root on `sys.path` (Wiring Dependencies' lesson), which is what makes `from app.... import ...` work.
2. **Fresh state per test.** Each test *function* builds its own repositories/services/app. No shared mutable fixtures between tests — that is where flaky tests are born.
3. **Print `ok` at the end, assert throughout.** A silent exit-0 with no output means the file ran nothing; the `ok` line with the rule named is the receipt (and the failure message when an assert trips).

There is no watch mode and no fancy reporter. When you want those later, pytest reads these same asserts happily — the tests themselves don't change.

## Step 3: unit tests for the rules
<!-- bite: 051cf825-093e-4dbf-ba86-f168adfeb688 -->

You wrote the shape of this in Wiring Dependencies and grew it in Authorization 2's practice. Here is the orders service properly, as a plain script over the in-memory repositories (which is why we kept them), with `AuthUser` actors from Authentication 2:

```python
# tests/test_orders_service.py
from app.auth.tokens import AuthUser
from app.menu.repository import create_in_memory_menu_repository
from app.menu.service import create_menu_service
from app.orders.repository import create_in_memory_orders_repository
from app.orders.service import create_orders_service
from app.shared.errors import AppError


def build_service():
    menu_repository = create_in_memory_menu_repository([
        {"id": 1, "name": "Jollof rice", "price_naira": 1500,
         "available": True, "portions_left": 3, "photo": None},
        {"id": 2, "name": "Egusi", "price_naira": 2500,
         "available": False, "portions_left": 0, "photo": None},
    ])
    menu_service = create_menu_service(menu_repository)
    return create_orders_service(
        create_in_memory_orders_repository(menu_repository), menu_service
    )


ADA = AuthUser(id=1, role="customer")
BAYO = AuthUser(id=2, role="customer")
COOK = AuthUser(id=3, role="staff")


def expect_code(code, fn):
    try:
        fn()
    except AppError as err:
        assert err.code == code, f"expected {code}, got {err.code}"
        return
    raise AssertionError(f"expected AppError {code}, but nothing was raised")


def test_charges_price_times_quantity():
    order = build_service().place(ADA, 1, 2)
    assert order["total_naira"] == 3000


def test_refuses_more_than_20_plates():
    expect_code("too-many-plates", lambda: build_service().place(ADA, 1, 21))


def test_refuses_a_finished_dish():
    expect_code("dish-unavailable", lambda: build_service().place(ADA, 2, 1))


def test_refuses_when_there_arent_enough_portions():
    expect_code("not-enough-portions", lambda: build_service().place(ADA, 1, 4))


def test_hides_other_customers_orders():
    service = build_service()
    bayos = service.place(BAYO, 1, 1)
    expect_code("order-not-found", lambda: service.get(ADA, bayos["id"]))
    assert service.get(COOK, bayos["id"])["id"] == bayos["id"]


if __name__ == "__main__":
    test_charges_price_times_quantity()
    test_refuses_more_than_20_plates()
    test_refuses_a_finished_dish()
    test_refuses_when_there_arent_enough_portions()
    test_hides_other_customers_orders()
    print("orders service tests: ok")
```

Look at the shape every test has:

1. **Arrange**: `build_service()` constructs a fresh menu and service for **every** test, so no test can leave dishes or orders behind for the next one. Tests that depend on each other's leftovers are the biggest cause of flaky tests.
2. **Act**: one call, like `service.place(ADA, 1, 21)`.
3. **Assert**: check the result — `expect_code` is our three-line `assert.rejects` equivalent: passes only if the call raises an `AppError` whose `code` matches.

The test names read as the rules: "refuses more than 20 plates". A failing test tells you which rule broke, in words.

## Step 4: HTTP tests, through the whole app
<!-- bite: 6f1989b5-a452-4239-8ecd-3151977c4298 -->

Unit tests can't see a mistake like "the error handler is above the routes", "a before hook that raises skips the logger", or "`POST /orders` lost its `login_required`". For that, send real requests through the real app.

This is where the `create_app()` factory pays rent a second time. Flask has no per-route dependency registry to override — there is no `dependency_overrides` table to swap a provider by name, the way FastAPI's subject does it. **The factory parameters *are* the override**: `create_app(menu_service=..., orders_service=..., auth_service=...)` with in-memory services builds the whole app — WSGI middleware, hooks, blueprints, error handlers — with no database and no port. That is the Flask shape of testability, and it is why Wiring Dependencies built the factory to accept services rather than grabbing globals.

`tests/support.py` — the test-app builder, with the two shortcuts that keep tests fast:

```python
import secrets

from app.auth.password import Argon2PasswordHasher
from app.auth.repositories import (
    InMemoryRefreshTokensRepository,
    InMemoryUsersRepository,
)
from app.auth.service import create_auth_service
from app.auth.tokens import AccessTokens, AuthUser
from app.main import create_app
from app.menu.repository import SEED, create_in_memory_menu_repository
from app.menu.service import create_menu_service
from app.orders.repository import create_in_memory_orders_repository
from app.orders.service import create_orders_service


class FastHasher:
    """Test-only hasher: same two methods, no 60 ms of deliberate cost.

    Real argon2 gets its own test in Testing 2's auth walks; hundreds of
    HTTP tests must not each pay for it.
    """

    def hash(self, password: str) -> str:
        return f"plain:{password}"

    def verify(self, stored_hash: str, password: str) -> bool:
        return stored_hash == f"plain:{password}"

    def needs_rehash(self, stored_hash: str) -> bool:
        return False


def build_test_app():
    menu_repository = create_in_memory_menu_repository(SEED)
    menu_service = create_menu_service(menu_repository)
    orders_service = create_orders_service(
        create_in_memory_orders_repository(menu_repository), menu_service
    )
    users = InMemoryUsersRepository()
    refresh_tokens = InMemoryRefreshTokensRepository()
    access_tokens = AccessTokens(secrets.token_urlsafe(48))
    auth_service = create_auth_service(
        users, refresh_tokens, access_tokens, FastHasher(), "plain:dummy"
    )
    app = create_app(
        menu_service=menu_service,
        orders_service=orders_service,
        auth_service=auth_service,
        users_repository=users,
    )

    def login(role="customer"):
        user = users.create(f"{role}-{len(users._users)}@test.example", role, "x")
        users.update_role(user["id"], role)
        token = access_tokens.sign(AuthUser(id=user["id"], role=role))
        return user, token

    return app, login
```

Two shortcuts make these tests fast and focused. The **fast hasher** skips argon2 (which is slow on purpose; 60 ms per hash adds up over hundreds of tests). And **`login`** signs a token directly instead of going through `/auth/login`. The auth routes have their own tests; every other test just needs "a logged-in customer". The fast hasher is fine *because* it's only ever built in test files — `build_services()` in `app/main.py` is the only place that picks the real Argon2 hasher, and the composition root stays the one place that names real implementations (Wiring Dependencies' rule, unchanged).

Now, real requests through `app.test_client()`:

```python
# tests/test_orders_routes.py
from tests.support import build_test_app


def test_orders_needs_a_login():
    app, _login = build_test_app()
    res = app.test_client().post(
        "/orders",
        json={"dish_id": 1, "quantity": 1},
        headers={"Idempotency-Key": "test-key-0001"},
    )
    assert res.status_code == 401
    assert res.get_json()["code"] == "login-required"
    assert "application/problem+json" in res.content_type
    assert res.headers.get("WWW-Authenticate")


def test_places_an_order_and_replays_it():
    app, login = build_test_app()
    _user, token = login()
    headers = {
        "Authorization": f"Bearer {token}",
        "Idempotency-Key": "test-key-0002",
    }
    client = app.test_client()
    first = client.post("/orders", json={"dish_id": 1, "quantity": 2}, headers=headers)
    second = client.post("/orders", json={"dish_id": 1, "quantity": 2}, headers=headers)

    assert first.status_code == 201
    assert second.status_code == 201
    assert second.headers.get("Idempotent-Replayed") == "true"
    assert second.get_json()["data"]["id"] == first.get_json()["data"]["id"]


def test_lists_every_problem_in_a_bad_body():
    app, login = build_test_app()
    _user, token = login()
    res = app.test_client().post(
        "/orders",
        json={"quantity": "two"},
        headers={"Authorization": f"Bearer {token}",
                 "Idempotency-Key": "test-key-0003"},
    )
    assert res.status_code == 400
    paths = sorted(e["path"] for e in res.get_json()["errors"])
    assert paths == ["dish_id", "quantity"]


if __name__ == "__main__":
    test_orders_needs_a_login()
    test_places_an_order_and_replays_it()
    test_lists_every_problem_in_a_bad_body()
    print("orders routes tests: ok")
```

`app.test_client()` hands each request straight to the WSGI app in memory — middleware, hooks, routing, guards, error handlers, all of it. Nothing listens on a port, so tests never fight over port 5000 and run safely in parallel files. Note what the second test exercises gratis: the idempotency WSGI middleware from Idempotency 2 runs in tests too, because it wraps `app.wsgi_app` before the test client ever sees the app — with the in-memory store. (The in-memory idempotency store itself is the practice below; the replay test is its specification.)

## The Python in this lesson
<!-- bite: b51ccd23-645b-4318-827a-519aa2a18e57 -->

1. **`app.test_client()`**: Flask's in-process WSGI client. Each `client.post(...)` runs the full request lifecycle — middleware, context push, hooks, view, error handlers — and returns a response object with `.status_code`, `.headers`, `.get_json()`. No sockets, no server thread.
2. **`create_app(menu_service=..., orders_service=..., auth_service=...)`**: Constructor injection as the *only* override mechanism. There is no registry to patch per-route (contrast FastAPI's `dependency_overrides`): to swap a service in a test, you build a different app. That is less surgical and more honest — the app under test is a real app, assembled the production way.
3. **`if __name__ == "__main__":` blocks calling each test function**: Plain-module test runners in miniature. Importing the file runs nothing; executing it as `-m tests.test_x` runs the list. Pytest would discover the same functions by name — the asserts are identical either way.
4. **`f"plain:{password}"` fake hashing**: A test double with the same interface (`hash`/`verify`/`needs_rehash`) and none of the cost. It lives only in `tests/support.py`; production wiring never sees it.

## Your project so far
<!-- bite: bd2e96ea-7ad5-4be0-9ed7-4818522cbeef -->

```text
mama-put/
└── tests/
    ├── support.py               ← NEW: build_test_app(), FastHasher, login(role)
    ├── test_orders_service.py   ← the rules (grown up from Wiring Dependencies)
    ├── test_orders_routes.py    ← NEW: 401, idempotent replay, every problem listed
    ├── test_route_audit.py      ← (from Authentication 3, still passing)
    └── test_openapi_contract.py ← (from API Docs 2; pin now 39 after Security 2)
```

Only the test files are shown; the app itself did not change in this lesson.

## Common mistakes
<!-- bite: 09d4f933-53b7-47b3-a25a-c88558845ee9 -->

1. **Tests that share state.** One test's leftover dish makes another pass or fail. Fresh repositories per test, via the builder.
2. **Real argon2 in every HTTP test.** Hundreds of tests at 60 ms each. Use the fast hasher in tests, and test the real one in the auth walks (Testing 2).
3. **Testing how, not what.** Checking which functions were called breaks on every refactor. Check what the caller sees.
4. **Only the happy path.** Most bugs live in errors and edge cases: the 401, the 404 for someone else's order, the 21st plate.
5. **Reaching for pytest magic inside plain scripts.** This subject's runner is modules + asserts, chosen aloud in Step 2 — consistency is the feature.

## Check your understanding
<!-- bite: 2ae3ad92-20df-49c7-8ee6-47dcd8ce5739 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fc5064da" -->
   Which kind of test catches "the error handler was moved above the routes" (or a before hook was reordered past a raising hook)?

   - [x] An HTTP test
   - [ ] A unit test of the orders service
   - [ ] An integration test
   - [ ] A contract test

   <details><summary>Answer</summary>

   Only a request through the whole app — WSGI middleware, hooks in order, error handlers — sees errors coming back in the wrong shape. The `Api-Version: 9` 500-vs-400 bug from Versioning 2 was exactly this class, and it's an HTTP test that locks it against regression.

   </details>

2. <!-- q: mcq id="fac7a272" -->
   Which kind of test catches "the 20-plate limit was changed to 2,000 by mistake"?

   - [x] A unit test of the orders service
   - [ ] An HTTP test only
   - [ ] An integration test only
   - [ ] None; it needs a manual check

   <details><summary>Answer</summary>

   It's a business rule in the service, so a fast unit test with in-memory repositories catches it (`test_refuses_more_than_20_plates`).

   </details>

3. <!-- q: open id="a1160079" -->
   Why does `build_test_app` sign test tokens directly instead of calling `/auth/login` in every test?

   <details><summary>Answer</summary>

   The auth routes have their own tests. Every other test just needs a logged-in user; logging in each time would be slower (real argon2 verify) and would make every test fail when login breaks, hiding where the real problem is.

   </details>

4. <!-- q: exact id="9904b331" answer="18" -->
   An HTTP test suite signs in with the real hasher: 300 logins at ~60 ms of argon2 verify each. How many seconds does hashing alone add to the run?

   <details><summary>Answer</summary>

   300 × 60 ms = 18,000 ms = 18 seconds. That's why tests use a fast hasher, and the real one is tested once, in the auth walks.

   </details>

5. <!-- q: open id="031d65d4" -->
   A test checks "the service called the menu repository exactly once". Why is that a weaker test than "placing 21 plates is refused"?

   <details><summary>Answer</summary>

   It tests *how* the code works, not *what* the caller sees. Tidy the code without changing behaviour and it breaks; meanwhile it says nothing about whether the rule holds.

   </details>

6. <!-- q: mcq id="47e81770" -->
   How does a Flask test substitute a fake menu service, with no per-route registry to override?

   - [x] It builds a new app: `create_app(menu_service=fake, ...)` — the factory parameters are the override mechanism
   - [ ] `app.dependency_overrides[menu_service] = fake`, as in FastAPI
   - [ ] Monkey-patching `request` so views see fake dishes
   - [ ] Editing the service file for the test run and back

   <details><summary>Answer</summary>

   Flask has no dependency resolver to override. The application factory taking services as constructor arguments (Wiring Dependencies) *is* the swap point: a test assembles a whole real app around its fakes, which is less surgical than FastAPI's override table and more honest — the app under test is exactly a production-shaped app.

   </details>

## Practice
<!-- bite: 484d6027-54fe-4767-bd0e-ebde58965d9d -->

1. Write the in-memory idempotency store (a dict keyed by `(user_id, key)` with the same claim/complete/release, no takeover needed) and make the idempotent-replay HTTP test pass against it.
2. Break something on purpose (swap `>` for `>=` in the 20-plate rule), run the orders service tests, then put it back.

**Done when** every test file runs green in seconds with no database running (`uv run python -m tests.test_orders_service`, `-m tests.test_orders_routes`, the audit and contract tests), and the broken rule made exactly one test fail, with a name that tells you what's wrong.

## Before moving on
<!-- bite: 7cf415ef-301c-425c-9fe8-b48b1336c756 -->

The rules have unit tests and every route can be tested through the real app — middleware, hooks and all — with no port and no database, in seconds.

But three kinds of bug still slip through: a role that can do one thing too many, a response that no longer matches the docs, and SQL that only fails on a real database.

**Next:** [[backend/frameworks/flask/04-who-can-do-what/035-testing-2|Testing 2: Permissions, Contracts and a Real Database]]. A table that tests every role against every derived route, contract tests over the served spec, and integration tests that race real transactions.

## Related
<!-- bite: 79548ba1-e306-4634-b582-5763a26f9865 -->

- [[backend/15-testing-and-hardening/02-testing-a-backend/index|Testing a Backend]]: the idea in any framework
- [[backend/frameworks/flask/04-who-can-do-what/033-idempotency-2|Previous: Idempotency 2]]

## About this lesson
<!-- bite: 4472da06-7b9d-4f5f-b5e8-8b3680641a1b -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/034-testing-1|Testing 1]] in Flask idiom (plain module scripts with asserts — no pytest, chosen aloud; `app.test_client()` with constructor-injected fakes as the override mechanism, contrasted with FastAPI's `dependency_overrides`), and not run as a whole. Verified in scratch while writing: `create_app(...)` with in-memory services builds the full app (WSGI middleware included) with no database, the replay/401/problem-list HTTP tests pass against it, and the fast-hasher/tokens shortcuts behave as described. Scratch Postgres ran on `postgres:16-alpine`; lessons pin `postgres:17` (official runs queued in LIVE-RUNS).
- **Level:** Intermediate → Advanced. Lesson 34, part 1 of 2 on testing, in [[backend/frameworks/flask/index|Flask]]. Covers unit, HTTP, integration and contract tests and how many of each, plain module test scripts with asserts (no pytest, by stated choice), arrange-act-assert, a `build_test_app` built from in-memory dependencies with a fast hasher and signed test tokens, and `app.test_client()` without a port.
