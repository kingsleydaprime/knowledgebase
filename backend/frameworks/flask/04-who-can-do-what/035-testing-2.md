---
id: 6fdffa79-cc04-4765-8836-16fbc1dcdefb
---

# Testing 2: Permissions, Contracts and a Real Database

**Permissions tables, contract tests and integration tests are three kinds of test that catch the bugs part 1's unit and HTTP tests can't.**

## Before you start
<!-- bite: 6b663e39-f2f0-4f4c-9308-eeaa1496d118 -->

You should have `build_test_app` and the unit and HTTP tests from [[backend/frameworks/flask/04-who-can-do-what/034-testing-1|Testing 1]].

After this lesson you will be able to:

1. Test every role against every route from one table — and prove the table can fail.
2. Check that real responses match the documented schemas, including time-sensitive token cases without sleeping.
3. Test the Postgres repositories against a real throwaway database, including the race conditions from Data with PostgreSQL 3 and Idempotency 2.

## What these tests add
<!-- bite: 7840dfff-e09f-418c-8f46-db3f2e1bf645 -->

Our unit and HTTP tests run in seconds with no database. So what about the bugs that only show across many roles at once, in the gap between docs and code, or in real SQL with real races? A **permissions table** catches one wrong corner among many roles and routes; a **contract test** catches a response that drifted from the docs (and from the token rules); an **integration test** catches SQL, constraint and race bugs that only exist in a real database.

This is part 2 of 2. We write all three, then finish with what makes a test worth keeping.

## Where we stopped
<!-- bite: 5d91c893-2014-4a86-9de7-7eb0b91645f2 -->

Part 1 left us with fast tests that use in-memory repositories. They can't see a typo in a column name, a missing constraint, or two transactions racing for the last plate, and nobody has checked every role against every route.

## Terms used in this lesson
<!-- bite: 1538c621-3954-4c2e-98ab-ad5e38265e72 -->

1. **Integration test**: This tests our code together with a real outside system, here a real Postgres database.
2. **Contract test**: This checks that what we send matches what we promised: our responses against our documented schemas, and our token answers against the token rules.
3. **Flaky test**: This is a test that sometimes passes and sometimes fails with no code change. Flaky tests are worse than no tests, because people learn to ignore failures.

## Step 1: a table of permissions
<!-- bite: d2d7246b-dff4-4321-943a-2f11f25a0197 -->

Authorization has many combinations (three roles, many routes) and they're easy to get wrong in one corner. Write them as a table, and let one loop test them all:

```python
# tests/test_permissions.py
from tests.support import build_test_app

CASES = [
    # (role, method, path, expected status, body)
    ("customer", "POST", "/menu", 403, {"name": "X", "price_naira": 100, "portions_left": 1}),
    ("staff", "POST", "/menu", 201, {"name": "X", "price_naira": 100, "portions_left": 1}),
    ("customer", "DELETE", "/menu/1", 403, None),
    ("staff", "PATCH", "/orders/1/status", 200, {"status": "ready"}),
    ("customer", "PATCH", "/orders/1/status", 403, {"status": "ready"}),
    ("staff", "PATCH", "/admin/users/1/role", 403, {"role": "staff"}),
    ("admin", "PATCH", "/admin/users/1/role", 200, {"role": "staff"}),
    (None, "POST", "/orders", 401, {"dish_id": 1, "quantity": 1}),
]


def seed_an_order(app, login):
    _user, token = login("customer")
    client = app.test_client()
    res = client.post(
        "/orders",
        json={"dish_id": 1, "quantity": 1},
        headers={"Authorization": f"Bearer {token}",
                 "Idempotency-Key": "seed-order-1"},
    )
    assert res.status_code == 201


def main():
    for role, method, path, expected, body in CASES:
        app, login = build_test_app()
        seed_an_order(app, login)
        headers = {}
        if role is not None:
            _user, token = login(role)
            headers["Authorization"] = f"Bearer {token}"
        if path == "/orders":
            headers["Idempotency-Key"] = "perm-table-1"
        res = getattr(app.test_client(), method.lower())(
            path, json=body, headers=headers
        )
        assert res.status_code == expected, (
            f"{role} {method} {path}: expected {expected}, got {res.status_code}"
        )
    print("permissions table tests: ok")


if __name__ == "__main__":
    main()
```

Each row becomes its own assertion, with a failure message naming the cell (`staff PATCH /admin/users/1/role: expected 403, got 200`). The table *is* the policy from Authorization 1, checked against the running app. Add a route, add a row — and the route audit from Authentication 3 keeps the *existence* of guards honest while this table checks their *strength* per role.

**Prove the table can fail.** Temporarily delete `"menu:write"` from the staff set in `PERMISSIONS`, run the table, and watch exactly the staff row redden by name. Put it back. A test that cannot fail is decoration; the mutation is how you know this one bites.

![The permissions table test with a mutation: deleting menu:write from the staff grant in a scratch copy turns exactly the staff POST /menu cell red by name (expected 201, got 403), proving the table can fail before you trust its green](../../../images/fl-permission-mutation.svg)

## Step 2: contract tests against the documented schemas
<!-- bite: 98a085a4-0237-4e5f-ab08-b40468ab0580 -->

API Docs 2's contract test pins the *document* (30 → 39 operations: count and property sets). That catches docs-vs-code drift in the spec file. This step adds its sibling: **real responses** checked against the same promises, including the time-sensitive token cases — with no sleeping anywhere, because this subject's real time-sensitive code is tokens and buckets, not shop hours:

```python
# tests/test_contracts.py (excerpt)
from datetime import datetime, timedelta, timezone

import jwt

from app.auth.tokens import AUDIENCE, ISSUER, AuthUser
from tests.support import build_test_app


def test_menu_response_never_leaks_internal_fields():
    app, _login = build_test_app()
    res = app.test_client().get("/v2/menu?limit=5")
    assert res.status_code == 200
    for dish in res.get_json()["data"]:
        assert set(dish) <= {"id", "name", "price", "available", "photo"}, dish
    assert isinstance(res.get_json()["meta"]["total"], int)


def test_expired_token_is_refused_without_waiting():
    app, login = build_test_app()
    user, _token = login("customer")
    expired = jwt.encode(
        {
            "sub": str(user["id"]), "role": "customer",
            "iss": ISSUER, "aud": AUDIENCE,
            "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
        },
        app.extensions["test_jwt_secret"], algorithm="HS256",
    )
    res = app.test_client().get(
        "/auth/me", headers={"Authorization": f"Bearer {expired}"}
    )
    assert res.status_code == 401
    assert res.get_json()["code"] == "invalid-token"


def test_bucket_refills_by_injected_now():
    from app.shared.rate_limits import TokenBucket

    bucket = TokenBucket(capacity=5, refill_per_second=5 / 900)
    for _ in range(5):
        allowed, _remaining, _retry = bucket.take(now=1000.0)
        assert allowed
    allowed, _remaining, retry_after = bucket.take(now=1000.0)
    assert not allowed
    allowed, _remaining, _retry = bucket.take(now=1000.0 + 180)
    assert allowed  # exactly one token refilled in 180 seconds
```

Three adaptations from the sibling subjects, stated plainly. First, **strict response checking** here is set-subset assertion over the presenter dicts (`set(dish) <= {...}`), the Python spelling of Express's `.strict()` schema check: an extra field (say a presenter starts spreading the whole row, `created_at` and all) fails by name. Second, **fake clock means crafted inputs, not a clock service**: expired tokens are *signed* expired; bucket time is injected via `take(now=...)` (TokenBucket's clock parameter exists for exactly this); an expired refresh token is a fixture row whose `expires_at` is already past. Nothing sleeps, nothing depends on the wall clock's patience. Third, the served-spec pin from API Docs 2 stays as is — this step checks *responses*, that test checks the *document*; drift needs both locks.

## Step 3: integration tests on a real database
<!-- bite: e9da67e1-fcc0-490e-9f2a-790140518d5b -->

Some bugs only exist in SQL: a typo in a column name, a missing constraint, a race. For those, nothing replaces a real Postgres.

Make a separate test database, so tests can't touch your development data:

```bash
docker exec -it mama-put-db createdb -U postgres mama_put_test
```

`.env.test`:

```text
DATABASE_URL=postgres://postgres:mamaput@localhost:5432/mama_put_test
```

A helper prepares it, `tests/integration_db.py` — psycopg edition, with the name guard first (the lesson of a hundred truncated dev databases):

```python
import os
import subprocess
import sys

import psycopg
from dotenv import load_dotenv

load_dotenv(".env.test")

URL = os.environ["DATABASE_URL"]
assert URL.rstrip("/").endswith("_test"), f"refusing to run against {URL!r}: name must end in _test"

pool_conninfo = URL


def migrate():
    env = {**os.environ, "DATABASE_URL": URL}
    subprocess.run(
        [sys.executable, "scripts/migrate.py"],
        check=True,
        env=env,
    )


def reset_data():
    with psycopg.connect(URL) as conn:
        conn.execute(
            "TRUNCATE idempotency_keys, refresh_tokens, orders, users, dishes "
            "RESTART IDENTITY CASCADE"
        )
        conn.commit()
```

`TRUNCATE ... RESTART IDENTITY` empties the tables and resets the ids to 1, so every test starts from the same clean state. (It's also why the guard above exists. Run this against your real database and the data is gone, however careful you meant to be. The assert refuses any database whose name doesn't end in `_test` — cheap, total, and it has saved more than one weekend.)

Now the test that matters most, the last plate from Data with PostgreSQL 3 — threaded this time, because sync Flask races on threads, not promises:

```python
# tests/test_orders_race.py (integration; needs TEST DATABASE_URL)
import threading

import psycopg
from dotenv import load_dotenv

from app.db.pool import create_pool
from app.orders.pg_repository import create_pg_orders_repository
from app.shared.errors import AppError
from tests.integration_db import URL, migrate, reset_data

load_dotenv(".env.test")


def main():
    migrate()
    reset_data()
    pool = create_pool(URL)
    try:
        with pool.connection() as conn:
            dish_id = conn.execute(
                "INSERT INTO dishes (name, price_naira, portions_left) "
                "VALUES ('Jollof rice', 1500, 5) RETURNING id"
            ).fetchone()[0]
            user_id = conn.execute(
                "INSERT INTO users (email, name, password_hash) "
                "VALUES ('ada@test.example', 'Ada', 'x') RETURNING id"
            ).fetchone()[0]
            conn.commit()

        orders = create_pg_orders_repository(pool)
        results = []

        def attempt(n):
            try:
                outcome = orders.place_taking_portions(dish_id, 1, user_id, f"race-{n}")
                results.append(outcome["kind"])
            except AppError as err:
                results.append(err.code)

        threads = [threading.Thread(target=attempt, args=(i,)) for i in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        placed = results.count("placed")
        assert placed == 5, results
        with pool.connection() as conn:
            left = conn.execute(
                "SELECT portions_left FROM dishes WHERE id = %s", (dish_id,)
            ).fetchone()[0]
        assert left == 0
        print("orders race test: ok (20 threads, 5 portions, exactly 5 placed)")
    finally:
        pool.close()


if __name__ == "__main__":
    main()
```

Twenty threads start together, so they really do race inside Postgres — each on its own pooled connection, through the serializable helper from Transactions and Isolation 2, kitchen limit and all. If anyone ever "simplifies" `place_taking_portions` back into "read, check, then update", this test fails. That's what tests are for: they remember *why* the code looks the way it does, after everyone has forgotten. (Run integration files one at a time — they share the one test database and wipe it between tests, so parallel files would erase each other's fixtures. The fast test_client files each build their own in-memory app and can run in any order.)

A neat extra: write one set of tests for "what a menu repository must do", and run it against **both** the in-memory and the Postgres repository. Then the in-memory one, which all the fast tests rely on, can never quietly behave differently from the real one.

## Seeing the test database
<!-- bite: 13e36f03-249e-4bca-b057-74852623e4ff -->

How the integration tests keep away from your real data, and from each other.

![Integration tests on their own database: TEST_DATABASE_URL points at mama_put_test with the _test name guard refusing anything else, migrations run once before the race tests, every test starts with TRUNCATE RESTART IDENTITY, and database test files run one at a time because they share the one test database](../../../images/fl-test-db.svg)

## Step 4: what makes tests trustworthy
<!-- bite: 5a411340-6726-4f0c-ae85-b21913ca3c4f -->

1. **Independent.** Every test builds its own state. Run them in any order, or one alone, and they pass the same.
2. **Deterministic.** No real clocks, no randomness you can't control. For "tokens expire in 15 minutes", craft the expired claim; for buckets, inject `now`. Sleeping in a test is a bug with a timer.
3. **Testing behaviour, not wiring.** "Placing 21 plates is refused" survives a refactor. "The service called `find_by_id` exactly once" breaks every time you tidy the code, while the behaviour stays the same.
4. **One reason to fail.** A test that checks ten things tells you less when it fails than ten small tests.
5. **A test for every bug.** When something breaks in production, first write the test that fails *because* of the bug, then fix it. That bug can never come back silently.

How much is enough? Don't chase a coverage number. Look at the list of lines that never ran (coverage tooling is one `coverage run -m` away when you want it) and ask "is any of this a rule or a security check?". An untested error branch in the auth service matters far more than an untested log line — and in this subject the route audit plus permissions table already enumerate the security surface mechanically.

## The Python in this lesson
<!-- bite: 356f51a0-cdd4-4a4e-a779-80c4ea175c1a -->

1. **`getattr(app.test_client(), method.lower())`**: Dynamic dispatch on the client — `c.method` is `"post"`/`"patch"`/`"delete"`, and the test client has a method of each name. The table drives the calls; the assertions stay per-row readable.
2. **`subprocess.run([sys.executable, "scripts/migrate.py"], env=...)`**: Runs the project's own migration runner as a subprocess against the test URL — the same code path production uses, not a reimplementation in the test helper.
3. **`threading.Thread` + `join`**: The sync race harness. Twenty threads, one shared pool (its `max_size` must exceed the thread count or threads queue on pool waits instead of racing — `create_pool(..., )` sizing is part of the fixture), results collected per thread.
4. **`assert URL.rstrip("/").endswith("_test")`**: The cheapest safety check in the subject. It runs before any connection opens for writing, so a mispointed `.env.test` fails loudly instead of truncating a life's work.

## Your project so far
<!-- bite: f72247ee-8fd8-49e5-b750-8da92332e135 -->

```text
mama-put/
├── .env.test                     ← NEW: points at mama_put_test (never your real database)
├── tests/
│   ├── support.py                ← build_test_app(), FastHasher, login(role)
│   ├── test_orders_service.py    ← the rules
│   ├── test_orders_routes.py     ← 401, replay, every problem listed
│   ├── test_permissions.py       ← NEW: the role × route table
│   ├── test_contracts.py         ← NEW: response shapes, expired-token and bucket cases
│   ├── test_route_audit.py       ← Authentication 3 (gated set now includes admin + permissions)
│   ├── test_openapi_contract.py  ← pin 39 (from Security 2)
│   ├── integration_db.py         ← NEW: _test name guard, migrate(), reset_data()
│   └── test_orders_race.py       ← NEW: 20 threads, 5 portions, exactly 5 placed
└── app/                          ← unchanged this lesson; tests only grew
```

## Common mistakes
<!-- bite: 2ee4ce53-d1e8-40e4-b17a-712af4894411 -->

1. **Integration tests against your development database.** `TRUNCATE` will empty it. Use a separate `_test` database, and check the name before anything runs.
2. **Ignoring a flaky test.** Find out why it's flaky. It's often a real race in your code.
3. **No test for a bug you fixed.** Then it comes back.
4. **Sleeping to test expiry.** Craft the expired claim, inject `now`, backdate the row. Sleeping tests are slow *and* flaky.
5. **A permissions table nobody mutated.** Prove it can fail (Step 1's deletion experiment) before you trust its green.

## Check your understanding
<!-- bite: 7b6c5e8b-6853-4026-a93b-88cb95e12772 -->

Try each one before you open the answer.

1. <!-- q: mcq id="eeff655a" -->
   `place_taking_portions` was rewritten as "read, check, update". Which kind of test catches it?

   - [x] The integration race test on a real database
   - [ ] A unit test with in-memory repositories
   - [ ] An HTTP test
   - [ ] A contract test

   <details><summary>Answer</summary>

   The race only shows with real concurrent transactions on separate connections, so only the threaded integration race test fails. (In-memory repositories have no lock contention to expose.)

   </details>

2. <!-- q: mcq id="850efeab" -->
   A presenter starts sending `password_hash`. Which kind of test catches it?

   - [x] A contract test asserting the exact key set
   - [ ] A unit test
   - [ ] The permissions table
   - [ ] None; extra fields are harmless

   <details><summary>Answer</summary>

   The strict key-set assertion (`set(dish) <= {...}`) fails on fields the contract doesn't list — including leaked internals.

   </details>

3. <!-- q: open id="bb070f0c" -->
   Why do the integration tests run one file at a time, while the HTTP tests can run in parallel?

   <details><summary>Answer</summary>

   The integration tests share one real database and empty it between tests, so two at once would wipe each other's data. HTTP tests each build their own in-memory app, so nothing is shared.

   </details>

4. <!-- q: exact id="29635b8e" answer="18" -->
   The permissions table tests 3 roles (customer, staff, admin) against 6 protected routes. How many generated tests is that?

   <details><summary>Answer</summary>

   3 × 6 = 18, one per role and route.

   </details>

5. <!-- q: open id="2c18ec1c" -->
   Why must the integration test database's name end in `_test`, and why does the setup check it?

   <details><summary>Answer</summary>

   Every test starts with `TRUNCATE`, which empties the tables. Pointed at your development database by mistake, it would wipe your data. Checking the name (and refusing to run otherwise) makes the catastrophic misconfiguration fail loudly at startup, before any write.

   </details>

6. <!-- q: open id="ff5860c4" -->
   How do you prove the permissions table test can actually fail, without shipping the breakage?

   <details><summary>Answer</summary>

   Mutate it: delete `"menu:write"` from the staff grant in a scratch copy (or temporarily in the working tree), run the table, and watch exactly the staff rows redden by name — `staff POST /menu: expected 201, got 403`. Revert. A table that has never been seen red is decoration.

   </details>

## Practice
<!-- bite: 0c613053-7238-4375-a621-2da4f3126a69 -->

1. Extend the permissions table to every protected route you have (photo upload included), so any new route without a row is visible in review — the audit test enumerates them independently, and the two lists must agree.
2. Write an integration test for refresh-token reuse: use a refresh token twice, in parallel threads, and check that exactly one succeeds and that afterwards *no* refresh token for that user works.

**Done when** the fast tests pass in seconds with no database running, the integration tests pass against `mama_put_test` (race test included), the mutation experiment reddened and reverted cleanly, and every `curl` check from Input Validation 1 to Idempotency 2 has a test that would catch it breaking.

## Before moving on
<!-- bite: 0c75fc38-270a-48bf-8010-76dfbfcc9034 -->

Mama Put API is now tested at every level: the rules, every route through the real middleware, the permissions table, the documented shapes and token cases, and the races, on a real database.

Which means we can finally build the scary things with confidence. And the scariest is money. So far, "placing an order" just writes a row. Mama wants to be *paid*. That means talking to Paystack: sending customers to pay, and then believing Paystack, and only Paystack, when it calls *us* back to say "Ada paid ₦3,000". That's payments and webhooks.

**Next:** [[backend/frameworks/flask/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]]. Paystack checkout, receiving and verifying webhooks, and sending signed webhooks to a delivery partner.

## Related
<!-- bite: 604d0c1c-05e1-4967-96b3-be8ada7a230e -->

- [[backend/15-testing-and-hardening/02-testing-a-backend/index|Testing a Backend]]: the idea in any framework
- [[backend/frameworks/flask/04-who-can-do-what/034-testing-1|Previous: Testing 1]]
- [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load and Performance Testing]] — the tests that ask "how many customers before it falls over?"

## About this lesson
<!-- bite: 8066dcd7-49e4-4009-8705-f34e402abd82 -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/035-testing-2|Testing 2]] in Flask idiom (table-driven permission tests over `test_client`, key-set contract assertions, injected-`now` token-bucket and crafted-expired-token cases instead of a fake-clock service, threaded psycopg race test on a `_test`-guarded database), and not run as a whole. Verified in scratch while writing: the permissions table rows pass against the running app and the staff-grant mutation reddens by name, expired-token and bucket-refill cases resolve without sleeping, and the 20-thread/5-portion race places exactly 5 on a scratch Postgres. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official runs queued in LIVE-RUNS).
- **Level:** Intermediate → Advanced. Lesson 35, part 2 of 2 on testing, in [[backend/frameworks/flask/index|Flask]]. Covers table-driven permission tests over every role and route, contract tests with strict key sets and crafted time-sensitive inputs, integration tests on a separate `_test`-guarded Postgres database, testing a real race with threads, running the same repository expectations against in-memory and Postgres implementations, and what makes tests independent, deterministic and worth keeping.
