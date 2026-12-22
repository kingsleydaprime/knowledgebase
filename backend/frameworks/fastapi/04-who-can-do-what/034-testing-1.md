---
id: 5a328859-1e2a-4a44-82c1-e06c44e1440b
---

# Testing 1: Unit and HTTP Tests

**A test is a small program that runs a piece of your code with known inputs and checks the result, so the computer, not you, does the "did I break anything?" checking, every time you change something.**

## Before you start
<!-- bite: 363bab4e-22eb-4f59-8ace-dd4fd78b4e22 -->

You should have idempotent orders from [[backend/frameworks/fastapi/04-who-can-do-what/033-idempotency-2|Idempotency 2]]. You've already written tests twice: the fake-menu service check in [[backend/frameworks/fastapi/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] and `tests/test_openapi_contract.py` in [[backend/frameworks/fastapi/03-designing-the-api-properly/024-api-docs-2|API Docs with OpenAPI 2]].

After this lesson you will be able to:

1. Choose the right kind of test for each thing: unit, HTTP, integration, and contract.
2. Write unit tests for the business rules as plain async test scripts.
3. Test the whole FastAPI app — lifespan, middleware, dependencies and all — without starting a server or opening a port, using `httpx.ASGITransport`.
4. Inject fakes where FastAPI's mechanisms genuinely allow it (constructor parameters for the clock and stores, `dependency_overrides` for the auth dependency), and say which is which.

## What a test is
<!-- bite: 0d33975b-ee55-4390-8f7f-f7da01728286 -->

For sixteen lessons we've checked Mama Put API by hand with `curl`. Change one line tomorrow and you'd have to run a hundred of those checks again. So how do we hand that checking to the computer? This lesson and the next turn our `curl` checks into tests that run in seconds, so you can change code without being afraid of it.

This is part 1 of 2. Here we choose which tests to write, set up the transport, and write unit and HTTP tests. Part 2 adds the route-protection table, contract checks against real responses, and integration tests on a real database.

## Where we stopped
<!-- bite: 7c0408f1-d079-48a3-aabd-22c30098bdd7 -->

Count the `curl` checks from the last sixteen lessons: wrong passwords, refresh token reuse, Ada reading Bayo's order, the last plate, 20 orders for 5 portions, replayed idempotency keys, too-big photos, deprecated v1 headers. Easily a hundred.

Tomorrow you change one line in the auth service. Which of those hundred checks might it break? You don't know, so either you run them all by hand (you won't), or you ship and hope. Tests end that choice.

## Think of it like this
<!-- bite: 80c50aca-07e6-4ed0-b39b-016705d822e7 -->

Before Mama Put opens each morning, Mama tastes every pot. Not a whole plate, just a spoon from each. If the stew is too salty, she finds out now, not from a customer at lunch.

Tests are those spoons. A quick taste of every important thing, every time anything changes, before customers find the problem.

**Where the picture stops working.** Mama tastes what she cooked today. Tests also taste what you cooked *last month*: every old bug you fixed gets a test, so it can never quietly come back.

## Terms used in testing
<!-- bite: 8125882c-30d3-4fea-8d70-842ace82e229 -->

1. **Unit test**: This tests one small piece, like the orders service, on its own, with fakes standing in for what it depends on. It runs in milliseconds.
2. **HTTP test**: This sends real requests through the whole FastAPI app (routing, middleware, dependencies, validation, error handling) but with in-memory repositories. Ours use **httpx's ASGITransport**, which calls the app directly, with no port.
3. **Fixture**: This is the data a test starts from, like "a dish with 1 portion left and a customer called Ada".
4. **Fake**: This is a small stand-in for a real dependency, used in tests — a fast hasher, an in-memory store, a clock that only moves when told.

## Step 1: which tests, how many
<!-- bite: fbe90172-e13c-49d5-854f-e2841a00d6f7 -->

Different tests catch different bugs, at different costs:

| Kind | Example | Speed | Catches |
|---|---|---|---|
| Unit | "21 plates is `too-many-plates`" | ~1 ms | wrong business rules |
| HTTP | "`POST /v2/orders` without a token is 401 with the problem shape" | ~5 ms | wrong routes, middleware order, dependency wiring, status codes, response shapes |
| Integration | "20 parallel orders for 5 portions give exactly 5" | ~50 ms | wrong SQL, missing constraints, races |
| Contract | "every dish in `GET /v2/menu` matches `DishOutV2`" | ~5 ms | docs and code drifting apart |

Write **many** unit and HTTP tests, because they're fast and pinpoint the problem. Write **fewer** integration tests, for the things only a real database can show: SQL, constraints, transactions and races. That's the usual shape, sometimes drawn as a pyramid: lots at the bottom, fewer at the top.

## Step 2: the transport — ASGITransport, and the lifespan it doesn't run for you
<!-- bite: 99c66213-e49b-4f51-949b-062da9a0e1bd -->

Two ways to send requests to a FastAPI app without a port exist, and the choice is worth making aloud:

- **`TestClient`** (starlette): a synchronous client that runs the app on an anyio portal thread. It works, and it *does* run the lifespan for you. Its costs: tests are written against a sync API (every request blocks a thread), which fights our async-everything code and makes concurrent-request tests (the race tests in part 2) awkward to express honestly.
- **`httpx.ASGITransport`** (httpx): `httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")` calls the ASGI app directly, in your own event loop, with the async API our code already speaks. Its one honest gap: **it does not run the lifespan.** Our app builds its pool and services in the lifespan (Data with PostgreSQL 3), so a bare ASGITransport client would talk to an app whose `build_services` never ran. You enter the lifespan yourself — one context manager, written once in the test helper below.

Mama Put picks **ASGITransport**: async-native tests, parallel requests that really are parallel (Testing 2's races need that), and the lifespan made explicit in one place instead of hidden inside a sync portal. Install it as a dev dependency:

```bash
uv add --dev httpx
```

(`--dev` keeps test-only packages out of the deployed environment; `uv run` includes the dev group by default.)

Where do fakes enter? Two mechanisms, and knowing which is which is half of FastAPI testing:

1. **Constructor parameters** for things the lifespan *builds*: the clock, the hasher, and the stores. `create_app` grows optional keyword parameters for them (below). Middleware factories capture the clock at registration time — no `dependency_overrides` can reach inside a middleware, because overrides only rewrite the *dependency graph inside routing*.
2. **`dependency_overrides`** for things routing *solves*: the auth dependency chain. The lifespan stores its built `require_user` callable on `app.state`, and tests replace exactly that object.

Test files are plain async scripts run as modules (`uv run python -m tests.test_http_orders`), the same shape as `tests/test_orders_service.py` from Wiring Dependencies — each with `asyncio.run(main())` and asserts. (pytest is the usual next step in larger FastAPI codebases; this subject stays dependency-light and script-shaped, which keeps every lesson runnable by the same one command.)

## Step 3: unit tests for the rules
<!-- bite: bb5f2f7f-496a-4d0e-be5e-952e7a3fe6ab -->

Grow `tests/test_orders_service.py` from Wiring Dependencies' single check into the service's rulebook, using the in-memory repositories (which is why we kept them). One small helper replaces Node's `assert.rejects`:

```python
from app.shared.errors import AppError


async def assert_app_error(coro, code: str) -> AppError:
    try:
        await coro
    except AppError as err:
        assert err.code == code, f"expected code {code}, got {err.code}"
        return err
    raise AssertionError(f"expected AppError {code}, but the call succeeded")
```

And the fixture function every test shares (fresh state per test — the arrange step, as a function instead of a framework hook):

```python
def build_orders():
    menu_repository = create_in_memory_menu_repository([
        Dish(id=1, name="Jollof rice", price_naira=1500, portions_left=3),
        Dish(id=2, name="Pounded yam and egusi", price_naira=2500, available=False, portions_left=0),
    ])
    menu_service = create_menu_service(menu_repository)
    orders_repository = create_in_memory_orders_repository(menu_repository)
    orders = create_orders_service(orders_repository, menu_service)
    return orders


async def main():
    ada = AuthUser(id=1, role="customer")
    bayo = AuthUser(id=2, role="customer")
    cook = AuthUser(id=3, role="staff")

    orders = build_orders()
    placed = await orders.place(ada, NewOrder(dish_id=1, quantity=2))
    assert placed.total_naira == 3000, placed
    print("ok: charges price x quantity")

    orders = build_orders()
    await assert_app_error(orders.place(ada, NewOrder(dish_id=1, quantity=21)), "too-many-plates")
    print("ok: refuses more than 20 plates")

    orders = build_orders()
    await assert_app_error(orders.place(ada, NewOrder(dish_id=2, quantity=1)), "dish-unavailable")
    print("ok: refuses a finished dish")

    orders = build_orders()
    await assert_app_error(orders.place(ada, NewOrder(dish_id=1, quantity=4)), "not-enough-portions")
    print("ok: refuses when there aren't enough portions")

    orders = build_orders()
    bayos = await orders.place(bayo, NewOrder(dish_id=1, quantity=1))
    await assert_app_error(orders.get(ada, bayos.id), "order-not-found")
    assert (await orders.get(cook, bayos.id)).id == bayos.id
    print("ok: hides other customers' orders as not found")
```

Look at the shape every test has:

1. **Arrange**: `build_orders()` makes a fresh menu and service for **every** test, so no test can leave dishes or orders behind for the next one. Tests that depend on each other's leftovers are the biggest cause of flaky tests.
2. **Act**: one call, like `orders.place(ada, NewOrder(dish_id=1, quantity=21))`.
3. **Assert**: check the result, here by code — `assert_app_error(..., "too-many-plates")` passes only if the call fails with that exact `code`.

The printed lines read as the rules: "refuses more than 20 plates". A failing test tells you which rule broke, in words.

## Step 4: teach `create_app` to accept fakes
<!-- bite: 89753efe-e224-405c-9b3c-d0f1f60131e1 -->

HTTP tests need the *whole app* — lifespan, middleware, versions — but with in-memory stores and a fake clock. The lifespan currently builds Postgres repositories from its pool unconditionally. Give `create_app` the three seams, with production defaults exactly as today:

```python
# app/shared/clock.py
from datetime import datetime, timezone
from typing import Protocol


class Clock(Protocol):
    def now(self) -> datetime: ...


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(timezone.utc)


class FakeClock:
    def __init__(self, start: datetime):
        self._now = start

    def now(self) -> datetime:
        return self._now

    def advance(self, **kwargs) -> None:
        from datetime import timedelta
        self._now += timedelta(**kwargs)
```

```python
# app/factory.py (the signature and the lifespan's store selection)
def create_app(staff_key: str, *, clock: Clock | None = None, hasher=None, stores=None) -> FastAPI:
    clock = clock or SystemClock()
    ...
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.clock = clock
        if stores is None:
            pool = await create_pool(os.environ["DATABASE_URL"])
            app.state.pool = pool
            menu_repository = PgMenuRepository(pool)
            # ...orders/users/refresh/idempotency on the pool, as before...
        else:
            app.state.pool = None
            menu_repository = stores["menu"]
            # ...the other stores from the dict, same shapes...
        # services, auth chain, routers: built from whichever stores won the branch above
        app.state.require_user = require_user
        yield
        ...
```

The deprecated middleware takes the same clock (`create_deprecated_middleware(clock)` — its `datetime.now(...)` sunset check becomes `clock.now() >= SUNSET_AT`), because middleware factories capture constructor parameters at registration; there is no dependency to override there. That is the design rule from Step 2, applied: **middleware-time things are constructor-injected, routing-time things are overrideable.**

`app.state.require_user` is Authentication 3's honesty, cashed in: tests reach the exact closure the routes captured and replace it in `app.dependency_overrides` — or, more often, just mint real tokens (Step 5) and leave the chain alone.

## Step 5: HTTP tests, through the whole app
<!-- bite: f9b68b3d-a61b-49c9-8c17-bbda8f16f8f6 -->

Unit tests can't see a mistake like "the error handler is above the routes" or "`POST /orders` forgot `require_user`". For that, send real requests through the real app. `tests/common.py` builds it once, in memory:

```python
import httpx

from app.auth.password import PasswordHasher
from app.auth.tokens import create_access_tokens
from app.factory import create_app
# ...in-memory repository imports...


class FastHasher:
    """Sync-shaped like Argon2PasswordHasher, but instant. Test-only."""

    def hash(self, password: str) -> str:
        return f"fake:{password}"

    def verify(self, hashed: str, password: str) -> bool:
        return hashed == f"fake:{password}"


class TestApp:
    def __init__(self, app):
        self.app = app
        self.tokens = create_access_tokens("test-secret-that-is-long-enough-for-hs256")

    async def login(self, role: str = "customer"):
        user = await self.users.create(f"{role}-{next(self._counter)}@test.example", role, "x")
        await self.users.update_role(user.id, role)
        return self.tokens.sign(AuthUser(id=user.id, role=role))

    def client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            transport=httpx.ASGITransport(app=self.app), base_url="http://test"
        )


async def build_test_app(clock=None) -> TestApp:
    stores = {
        "menu": create_in_memory_menu_repository(SEED_DISHES),
        "orders": ...,   # in-memory, wired to the same menu repository
        "users": ...,    # in-memory users store
        "refresh_tokens": ...,
        "idempotency": ...,   # in-memory Map-equivalent store
    }
    app = create_app(
        staff_key="test",
        clock=clock,
        hasher=FastHasher(),
        stores=stores,
    )
    return TestApp(app)
```

Two shortcuts make these tests fast and focused. The **fast hasher** skips argon2 (which is slow on purpose; 50–100 ms per hash adds up over hundreds of tests). And **`login`** signs a token directly instead of going through `/auth/login`. The auth routes have their own tests; every other test just needs "a logged-in customer". The fast hasher is fine *because* it's only ever built in test files: the lifespan's default is the real `Argon2PasswordHasher`, chosen in exactly one place.

Now, real requests — through the lifespan, which ASGITransport will not run for you:

```python
# tests/test_http_orders.py
import asyncio

from tests.common import build_test_app


async def main():
    test = await build_test_app()
    async with test.app.router.lifespan_context(test.app):
        async with test.client() as client:
            # needs a login
            res = await client.post(
                "/v2/orders",
                headers={"Idempotency-Key": "test-key-0001"},
                json={"dish_id": 1, "quantity": 1},
            )
            assert res.status_code == 401, res.text
            assert res.json()["code"] == "login-required"
            assert res.headers["www-authenticate"]
            print("ok: POST /v2/orders needs a login")

            # places an order and replays it for the same key
            token = await test.login()
            headers = {"Authorization": f"Bearer {token}", "Idempotency-Key": "test-key-0002"}
            first = await client.post("/v2/orders", headers=headers, json={"dish_id": 1, "quantity": 2})
            second = await client.post("/v2/orders", headers=headers, json={"dish_id": 1, "quantity": 2})
            assert first.status_code == 201, first.text
            assert second.status_code == 201
            assert second.headers["idempotent-replayed"] == "true"
            assert second.json()["data"]["id"] == first.json()["data"]["id"]
            print("ok: places an order and replays it for the same key")

            # lists every problem in a bad body
            res = await client.post(
                "/v2/orders",
                headers={"Authorization": f"Bearer {token}", "Idempotency-Key": "test-key-0003"},
                json={"quantity": "two"},
            )
            assert res.status_code == 422, res.text
            paths = sorted(e["path"] for e in res.json()["errors"])
            assert paths == ["dish_id", "quantity"], paths
            print("ok: lists every problem in a bad body")


asyncio.run(main())
```

```bash
uv run python -m tests.test_http_orders
```

`ASGITransport(app=...)` hands each request straight to the app in memory. Nothing listens on a port, so tests never fight over port 8000. And the lifespan line is load-bearing: without `app.router.lifespan_context(app)`, the pool/services build never runs and every request 500s on a missing service — the one ASGITransport sharp edge, stated so you recognise it.

(The in-memory idempotency store the `stores` dict needs is a dict keyed by `(user_id, key)` with the same `claim`/`complete`/`release` shape as the Postgres one; write it in the practice if your `tests/common.py` borrowed the sketch above.)

## Step 6: the clock, doing work
<!-- bite: 74f1624e-6748-4a24-ad28-4469476d531a -->

The clock seam earns its keep immediately, on Versioning 2's sunset: with `FakeClock` held at 31 May 2027 the v1 route answers 200 with its deprecation headers; advanced to 1 June 2027 it answers 410 — no sleeping, no monkeypatching `datetime`, no waiting years. A token case rides along: mint at fake noon, advance the clock 16 minutes, and a `verify` that consults... — careful: PyJWT checks `exp` against the *real* wall clock, not ours. The honest token-expiry test crafts an already-expired token directly (`jwt.encode` with a past `exp`, signed with the test secret). The clock fake governs *our* code (the sunset middleware); library time is tested by crafting inputs. Knowing which clock a check consults is part of knowing what a test proves.

![Fake-clock test cases: with the clock held at 31 May 2027 the v1 route answers 200 with deprecation headers, held at 1 June 2027 it answers 410; a token issued at fake noon is expired when the fake clock advances 16 minutes (crafted-exp tests cover library time)](../../../images/fa-testapp-clock.svg)

## The Python in this lesson
<!-- bite: 17541a13-8dde-40c1-aebe-7b8ec6baf3d0 -->

1. **`httpx.ASGITransport(app=app)`**: An httpx transport that dispatches requests directly to the ASGI callable in-process. No socket, no port, no uvicorn — the same protocol objects, minus the network.
2. **`app.router.lifespan_context(app)`**: Starlette's public way to run the lifespan startup/shutdown around a block of async code. ASGITransport deliberately does not do this for you; the test owns the lifecycle.
3. **`asyncio.run(main())` in test scripts**: The same one-event-loop-per-script shape as the service tests from Wiring Dependencies — no pytest plugin machinery needed to run coroutines.
4. **`Protocol` for `Clock`**: `SystemClock` and `FakeClock` share nothing but a `now()` method; the protocol is the type, both satisfy it structurally, no inheritance ceremony.
5. **`app.state.require_user = require_user`**: Storing lifespan-built callables where tests can reach the *identical object* the routes captured — the prerequisite for `dependency_overrides` to bite on factory closures.

## Your project so far
<!-- bite: 3c1b9f11-920f-4456-aaf0-a096c653ee7e -->

```text
mama-put/
├── pyproject.toml                ← httpx added as a dev dependency
└── app/
    ├── factory.py                ← create_app(staff_key, *, clock, hasher, stores);
    │                                 lifespan branches stores-vs-pool, stores handles on state
    ├── shared/
    │   ├── clock.py              ← NEW: Clock protocol, SystemClock, FakeClock
    │   └── deprecated.py         ← sunset check reads clock.now()
    └── ... (routes/services unchanged)
tests/
├── common.py                     ← NEW: build_test_app(), FastHasher, login(role)
├── test_orders_service.py        ← grown: the rules, with assert_app_error
└── test_http_orders.py           ← NEW: 401, idempotent replay, every problem listed
```

## Common mistakes
<!-- bite: 2a07bb4a-e1e4-4abd-a1f9-a78939114186 -->

1. **Tests that share state.** One test's leftover dish makes another pass or fail. Fresh fixture per test (`build_orders()`, a fresh `build_test_app()`).
2. **Real argon2 in every HTTP test.** Hundreds of tests at 50–100 ms each. Use the fast hasher in tests, and test the real one once.
3. **Testing how, not what.** Checking which functions were called breaks on every refactor. Check what the caller sees.
4. **Only the happy path.** Most bugs live in errors and edge cases: the 401, the 404 for someone else's order, the 21st plate.
5. **Forgetting the lifespan line.** ASGITransport without `lifespan_context` gives an app with no services — every request 500s, and the failure looks like routing's fault. It isn't.

## Check your understanding
<!-- bite: d678ddd0-1fd9-4e33-83d1-84c3cbc02cbb -->

Try each one before you open the answer.

1. <!-- q: mcq id="15d42868" -->
   Which kind of test catches "the error handler was moved above the routes"?

   - [x] An HTTP test
   - [ ] A unit test of the orders service
   - [ ] An integration test
   - [ ] A contract test

   <details><summary>Answer</summary>

   Only a request through the whole app, middleware and all, sees errors coming back in the wrong shape.

   </details>

2. <!-- q: mcq id="3b1bf1ce" -->
   Which kind of test catches "the 20-plate limit was changed to 2,000 by mistake"?

   - [x] A unit test of the orders service
   - [ ] An HTTP test only
   - [ ] An integration test only
   - [ ] None; it needs a manual check

   <details><summary>Answer</summary>

   It's a business rule in the service, so a fast unit test with in-memory repositories catches it.

   </details>

3. <!-- q: open id="2805d41e" -->
   Why does `build_test_app` sign test tokens directly instead of calling `/auth/login` in every test?

   <details><summary>Answer</summary>

   The auth routes have their own tests. Every other test just needs a logged-in user; logging in each time would be slower (real hashing, rate limits) and would make every test fail when login breaks, hiding where the real problem is. `dependency_overrides` on `require_user` is the even cheaper variant when the token itself isn't under test.

   </details>

4. <!-- q: exact id="fe3a0003" answer="15" -->
   An HTTP test suite has 300 tests, and each one hashes a password with real argon2 at 50 ms. How many seconds does hashing alone add to the run?

   <details><summary>Answer</summary>

   300 × 50 ms = 15,000 ms = 15 seconds. That's why tests use a fast hasher, and the real one is tested once.

   </details>

5. <!-- q: open id="e29d11cc" -->
   A test checks "the service called `find_by_id` exactly once". Why is that a weaker test than "placing 21 plates is refused"?

   <details><summary>Answer</summary>

   It tests *how* the code works, not *what* the caller sees. Tidy the code without changing behaviour and it breaks; meanwhile it says nothing about whether the rule holds.

   </details>

## Practice
<!-- bite: 4464830b-4429-45b5-bacc-40aab8cfbd8d -->

1. Write the in-memory idempotency store (a dict keyed by `(user_id, key)` with the same `claim`/`complete`/`release` outcomes as the Postgres one) and make the idempotent-replay HTTP test pass against it — it is already in the `stores` dict sketch above.
2. Break something on purpose (swap `>` for `>=` in the 20-plate rule), run both test scripts, then put it back.

**Done when** both scripts pass in a few seconds with no database running, and the broken rule made exactly one check fail, with a printed line that tells you what's wrong.

## Before moving on
<!-- bite: 1bca6bb8-695e-459f-ab05-aee5cc04b192 -->

The rules have unit tests and every route can be tested through the real app with no port and no database, in seconds.

But three kinds of bug still slip through: a role that can do one thing too many (and a route that forgot its dependency entirely — Authentication 3's named gap), a response that no longer matches the docs, and SQL that only fails on a real database.

**Next:** [[backend/frameworks/fastapi/04-who-can-do-what/035-testing-2|Testing 2: Permissions, Contracts and a Real Database]]. A table that tests every role against every route, the route-protection audit, contract tests against the generated document, and integration tests that race real transactions.

## Related
<!-- bite: eaf51d85-3981-478b-b88f-36b5a8dc5f77 -->

- [[backend/15-testing-and-hardening/02-testing-a-backend/index|Testing a Backend]] — the idea in any framework
- [[backend/frameworks/fastapi/04-who-can-do-what/033-idempotency-2|Previous: Idempotency 2]]
- [[backend/frameworks/fastapi/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] — where the first fake-menu test lived

## About this lesson
<!-- bite: e3e4aad4-9277-40cd-a641-962d795804d5 -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/034-testing-1|Testing 1]] in FastAPI idiom, and not run. Transport decision made aloud: **httpx ASGITransport + AsyncClient** (async-native, parallel requests stay parallel) with the lifespan entered explicitly via `app.router.lifespan_context(app)` — the sharp edge ASGITransport leaves to you, stated in Step 2. `TestClient`'s sync portal is rejected for this subject's async tests. Fake injection splits by mechanism, taught as a rule: constructor parameters (`clock`, `hasher`, `stores` on `create_app`) for lifespan/middleware-built things, `dependency_overrides` (keyed by the `app.state.require_user` handle) for routing-solved dependencies. No shop-hours rule exists in this subject, so the fake-clock cases are the sunset flip and crafted token expiry, pinned as such. Live-check risks: `ASGITransport` + lifespan interplay in the installed httpx/FastAPI, `stores` branching in the lifespan (pool skipped only when all stores supplied), override identity for factory closures, and dev-dependency group behaviour under `uv run`.
- **Level:** Intermediate → Advanced. Lesson 34, part 1 of 2 on testing, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers unit, HTTP, integration and contract tests and how many of each, plain async test scripts with arrange-act-assert, a `build_test_app` built from in-memory stores with a fast hasher and signed test tokens, ASGITransport without a port (lifespan entered explicitly), and fake-clock injection where middleware captures time.
