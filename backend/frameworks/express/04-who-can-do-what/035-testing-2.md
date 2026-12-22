---
id: b3227b4a-ac61-4b29-92d8-d335abc93397
---

# Testing 2: Permissions, Contracts and a Real Database

**Permissions tables, contract tests and integration tests are three kinds of test that catch the bugs part 1's unit and HTTP tests can't.**

## Before you start
<!-- bite: d9b94cf5-63f9-46b4-adf8-05529198f936 -->

You should have `buildTestApp` and the unit and HTTP tests from [[backend/frameworks/express/04-who-can-do-what/034-testing-1|Testing 1]].

After this lesson you will be able to:

1. Test every role against every route from one table.
2. Check that real responses match the documented schemas.
3. Test the Postgres repositories against a real throwaway database, including the race conditions from Data with PostgreSQL 3 and Idempotency 2.
4. Organise tests so they're fast, independent and trustworthy.

## What these tests add
<!-- bite: 0a300620-f7ee-4a44-b119-896b9d46c226 -->

Our unit and HTTP tests run in seconds with no database. So what about the bugs that only show across many roles at once, in the gap between docs and code, or in real SQL with real races? A **permissions table** catches one wrong corner among many roles and routes; a **contract test** catches a response that drifted from the docs; an **integration test** catches SQL, constraint and race bugs that only exist in a real database.

This is part 2 of 2. We write all three, then finish with what makes a test worth keeping.

## Where we stopped
<!-- bite: 60f67859-0865-4424-8011-43efb4a252c4 -->

Part 1 left us with fast tests that use in-memory repositories. They can't see a typo in a column name, a missing constraint, or two transactions racing for the last plate, and nobody has checked every role against every route.

## Terms used in this lesson
<!-- bite: 950f5238-5387-40d7-906a-6e35b7a18836 -->

1. **Integration test**: This tests our code together with a real outside system, here a real Postgres database.
2. **Contract test**: This checks that what we send matches what we promised: our responses against our documented schemas.
3. **Flaky test**: This is a test that sometimes passes and sometimes fails with no code change. Flaky tests are worse than no tests, because people learn to ignore failures.

## Step 1: a table of permissions
<!-- bite: fd743109-081f-48ec-a975-85d6c17fb44a -->

Authorization has many combinations (three roles, many actions) and they're easy to get wrong in one corner. Write them as a table, and let one loop test them all:

```ts
// src/auth/permissions.routes.test.ts
const cases = [
  { role: "customer", method: "post",   path: "/v2/menu",   status: 403 },
  { role: "staff",    method: "post",   path: "/v2/menu",   status: 201 },
  { role: "customer", method: "delete", path: "/v2/menu/1", status: 403 },
  { role: "staff",    method: "patch",  path: "/v2/orders/1/status", status: 200 },
  { role: "customer", method: "patch",  path: "/v2/orders/1/status", status: 403 },
  { role: "staff",    method: "patch",  path: "/v2/admin/users/1/role", status: 403 },
  { role: "admin",    method: "patch",  path: "/v2/admin/users/1/role", status: 200 },
] as const;

for (const c of cases) {
  it(`${c.role} ${c.method.toUpperCase()} ${c.path} → ${c.status}`, async () => {
    const { app, login, seed } = await buildTestApp();
    await seed.anOrder();
    const { token } = await login(c.role);
    const res = await request(app)[c.method](c.path)
      .set("Authorization", `Bearer ${token}`)
      .send(validBodyFor(c.path));
    assert.equal(res.status, c.status);
  });
}
```

Each row becomes its own test, with a readable name like `customer DELETE /v2/menu/1 → 403`. The table *is* the policy from Authorization 1, checked against the running app. Add a route, add a row. (`validBodyFor` returns a sensible body for each path, so the test checks permission, not validation.)

## Step 2: contract tests against the documented schemas
<!-- bite: dd28fc5f-dbc5-4cd4-971f-23359505b4c2 -->

API Docs with OpenAPI 1 generated our docs from zod schemas. So the simplest way to test "does the API match its docs?" is to check real responses against those same schemas:

```ts
import { DishV2Schema } from "../menu/menu.versions.ts";
import { z } from "zod";

it("GET /v2/menu matches the documented shape", async () => {
  const { app } = await buildTestApp();
  const res = await request(app).get("/v2/menu?limit=5");
  assert.equal(res.status, 200);
  z.array(DishV2Schema.strict()).parse(res.body.data);
  assert.equal(typeof res.body.meta.total, "number");
});
```

`.strict()` makes the check fail if the response has **extra** fields the docs don't mention, not just missing ones. That catches the quiet leak where a new column (say, an internal note) starts appearing in every response because someone spread a whole row into a presenter.

## Step 3: integration tests on a real database
<!-- bite: bd7b7c8e-6dda-4b3a-b54c-ae4c3f1a20fe -->

Some bugs only exist in SQL: a typo in a column name, a missing constraint, a race. For those, nothing replaces a real Postgres.

Make a separate test database, so tests can't touch your development data:

```bash
docker exec -it mama-put-db createdb -U postgres mama_put_test
```

`.env.test`:

```text
DATABASE_URL=postgres://postgres:mamaput@localhost:5432/mama_put_test
```

A helper prepares it, `test/integration/db.ts`:

```ts
import pg from "pg";
import { execFileSync } from "node:child_process";

export const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });

export function migrate() {
  execFileSync("node", ["--env-file=.env.test", "src/db/migrate.ts"], { stdio: "inherit" });
}

export async function resetData() {
  await pool.query(
    "TRUNCATE idempotency_keys, refresh_tokens, orders, users, dishes RESTART IDENTITY CASCADE",
  );
}
```

`TRUNCATE ... RESTART IDENTITY` empties the tables and resets the ids to 1, so every test starts from the same clean state. (It's also why `.env.test` must point at the *test* database. Run this against your real one and the data is gone. Some teams add a check that refuses to run unless the database name ends in `_test`. Do it.)

Now the test that matters most, the last plate from Data with PostgreSQL 3:

```ts
// test/integration/orders.race.test.ts
import { describe, it, before, beforeEach, after } from "node:test";
import assert from "node:assert/strict";
import { pool, migrate, resetData } from "./db.ts";
import { createPgOrdersRepository } from "../../src/orders/orders.pg-repository.ts";

describe("placing orders against Postgres", () => {
  before(migrate);
  beforeEach(resetData);
  after(() => pool.end());

  it("sells exactly 5 plates when 20 customers race for 5 portions", async () => {
    await pool.query(
      "INSERT INTO dishes (name, price_kobo, portions_left) VALUES ('Jollof rice', 150000, 5)",
    );
    await pool.query(
      "INSERT INTO users (email, name, password_hash) VALUES ('ada@test.example', 'Ada', 'x')",
    );
    const orders = createPgOrdersRepository(pool);

    const results = await Promise.all(
      Array.from({ length: 20 }, (_, i) => orders.placeTakingPortions("1", 1, "1", `race-${i}`)),
    );

    const placed = results.filter((order) => order !== null);
    assert.equal(placed.length, 5);
    const { rows } = await pool.query("SELECT portions_left FROM dishes WHERE id = 1");
    assert.equal(rows[0].portions_left, 0);
  });
});
```

`Promise.all` starts all 20 at once, so they really do race inside Postgres. If anyone ever "simplifies" `placeTakingPortions` back into "read, check, then update", this test fails. That's what tests are for: they remember *why* the code looks the way it does, after everyone has forgotten.

A neat extra: write one set of tests for "what a menu repository must do", and run it against **both** the in-memory and the Postgres repository. Then the in-memory one, which all the fast tests rely on, can never quietly behave differently from the real one.

## Seeing the test database
<!-- bite: ee980f7c-0abf-4421-8c37-8bd0a785868d -->

How the integration tests keep away from your real data, and from each other.

![Integration tests on their own database: .env.test points at mama_put_test, the migrations run once before all tests, every test starts with TRUNCATE ... RESTART IDENTITY on a database whose name must end in _test, and the files run one at a time with --test-concurrency=1 because they share it](../../../images/ex-test-db.svg)

## Step 4: what makes tests trustworthy
<!-- bite: bc578a74-15d4-489c-b204-a38a1e73b407 -->

1. **Independent.** Every test builds its own state. Run them in any order, or one alone, and they pass the same.
2. **Deterministic.** No real clocks, no randomness you can't control. For "refresh tokens expire after 30 days", don't wait 30 days: `node:test` can fake time with `mock.timers`, or let the code take a "now" function as a dependency.
3. **Testing behaviour, not wiring.** "Placing 21 plates is refused" survives a refactor. "The service called `findById` exactly once" breaks every time you tidy the code, while the behaviour stays the same.
4. **One reason to fail.** A test that checks ten things tells you less when it fails than ten small tests.
5. **A test for every bug.** When something breaks in production, first write the test that fails *because* of the bug, then fix it. That bug can never come back silently.

How much is enough? Don't chase a coverage number. `node --test --experimental-test-coverage` shows which lines never ran; look at the list and ask "is any of this a rule or a security check?". An untested error branch in the auth service matters far more than an untested log line.

## The TypeScript in this lesson
<!-- bite: f9fb5744-7d88-4684-895e-fdac99e71d19 -->

1. **`request(app)[c.method](c.path)`**: `c.method` is `"post"`, `"patch"` or `"delete"`, and `request(app)` has a method for each. Square brackets call the method whose name is in the variable.
2. **`as const` on the `cases` array**: Keeps each `role` and `method` as its exact word instead of `string`, so `login(c.role)` and `[c.method]` type-check.
3. **`` it(`${c.role} ${c.method.toUpperCase()} ...`) ``**: Test names can be built with template strings, so each generated test has a clear name.
4. **`Array.from({ length: 20 }, (_, i) => ...)`**: Makes an array of 20 items by calling the function with each index. `_` is a common name for a parameter you don't use.

## The TypeScript in this lesson, continued
<!-- bite: b2f99d9a-3426-4ab8-8a8b-a6be86980839 -->

The rest of the TypeScript this lesson used.

5. **`Promise.all([...])`**: Starts every promise at once and waits until all of them finish, giving their results in order.
6. **`results.filter((order) => order !== null)`**: Keeps the successful orders. (TypeScript 5.5 and later understands that the result has no `null`s in it.)
7. **`execFileSync("node", [...], { stdio: "inherit" })`**: Runs another program and waits for it, showing its output. Here, our own migration runner, against the test database.

## Your project so far
<!-- bite: 304aac39-ac1a-478d-8aa0-1c79d8d01e7c -->

```text
mama-put-api/
├── .env · .env.example · .gitignore · tsconfig.json
├── .env.test                     ← NEW: points at mama_put_test (never your real database)
├── package.json                  ← supertest; test, test:integration, test:watch scripts
├── migrations/   001 … 012
├── uploads/photos/ · openapi/
├── test/
│   └── integration/
│       ├── db.ts                 ← NEW: pool, migrate(), resetData() with TRUNCATE
│       ├── orders.race.test.ts   ← NEW: 20 customers, 5 portions, exactly 5 orders
│       └── repositories.test.ts  ← NEW: the same repository tests, run on in-memory and Postgres
└── src/
    ├── test-support/
    │   └── test-app.ts           ← NEW: buildTestApp(), fastHasher, login(role), seed helpers
    ├── auth/
    │   ├── auth.routes.test.ts   ← NEW: signup, wrong password, refresh reuse
    │   └── permissions.routes.test.ts ← NEW: the role × route table
    ├── menu/
    │   └── menu.routes.test.ts   ← NEW: listing, contract test against DishV2Schema
    ├── orders/
    │   ├── orders.service.test.ts ← the rules (from Wiring Dependencies, grown up)
    │   └── orders.routes.test.ts ← NEW: 401, idempotent replay, every problem listed
    ├── shared/
    │   └── idempotency.memory-store.ts ← NEW: the Map-based store for tests
    └── server.ts · app.ts · api.ts · types/ · admin/ · docs/ · db/
```

## Common mistakes
<!-- bite: 99e36e15-d50b-467e-9f83-a87ce36e9974 -->

1. **Integration tests against your development database.** `TRUNCATE` will empty it. Use a separate `_test` database, and check the name.
2. **Ignoring a flaky test.** Find out why it's flaky. It's often a real race in your code.
3. **No test for a bug you fixed.** Then it comes back.

## Check your understanding
<!-- bite: 102028f1-c888-4ff2-9db1-a206f745329d -->

Try each one before you open the answer.

1. <!-- q: mcq id="55f30b15" -->
   `placeTakingPortions` was rewritten as "read, check, update". Which kind of test catches it?

   - [x] The integration race test on a real database
   - [ ] A unit test with in-memory repositories
   - [ ] An HTTP test
   - [ ] A contract test

   <details><summary>Answer</summary>

   The race only shows with real concurrent transactions, so only the integration race test fails.

   </details>

2. <!-- q: mcq id="b6e4e183" -->
   A presenter starts sending `password_hash`. Which kind of test catches it?

   - [x] A contract test with .strict()
   - [ ] A unit test
   - [ ] The permissions table
   - [ ] None; extra fields are harmless

   <details><summary>Answer</summary>

   A contract test with `.strict()` fails on fields the schema doesn't list.

   </details>

3. <!-- q: open id="2ff480b7" -->
   Why do the integration tests run one file at a time, while the HTTP tests can run in parallel?

   <details><summary>Answer</summary>

   The integration tests share one real database and empty it between tests, so two at once would wipe each other's data. HTTP tests each build their own in-memory app, so nothing is shared.

   </details>

4. <!-- q: exact id="6f8f8f85" answer="18" -->
   The permissions table tests 3 roles (customer, staff, admin) against 6 protected routes. How many generated tests is that?

   <details><summary>Answer</summary>

   3 × 6 = 18, one per role and route.

   </details>

5. <!-- q: open id="7ec77629" -->
   Why must the integration test database's name end in `_test`, and why does the setup check it?

   <details><summary>Answer</summary>

   Every test starts with `TRUNCATE`, which empties the tables. Pointed at your development database by mistake, it would wipe your data. Checking the name refuses to run against anything else.

   </details>

## Practice
<!-- bite: 63063017-16c8-4ed2-b0c8-cfef15a4991c -->

1. Add rows to the permissions table for every route you have, including the photo upload and order cancel.
2. Write an integration test for refresh-token reuse: use a refresh token twice, in parallel, and check that exactly one succeeds and that afterwards *no* refresh token for that user works.

**Done when** `npm test` passes in a few seconds with no database running, `npm run test:integration` passes against `mama_put_test`, and every `curl` check from Input Validation 1 to Idempotency 2 has a test that would catch it breaking.

## Before moving on
<!-- bite: bd155695-469d-4a24-a60c-1aa4833fdcf9 -->

Mama Put API is now tested at every level: the rules, every route through the real middleware, the permissions table, the documented shapes, and the races, on a real database.

Which means we can finally build the scary things with confidence. And the scariest is money. So far, "placing an order" just writes a row. Mama wants to be *paid*. That means talking to Paystack: sending customers to pay, and then believing Paystack, and only Paystack, when it calls *us* back to say "Ada paid ₦3,000". That's payments and webhooks.

**Next:** [[backend/frameworks/express/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks]]. Paystack checkout, receiving and verifying webhooks, and sending signed webhooks to a delivery partner.

## Related
<!-- bite: 07fca867-5dc1-49a2-b59f-49e97dd6c800 -->

- [[backend/frameworks/express/04-who-can-do-what/034-testing-1|Previous: Testing 1]]
- [[backend/15-testing-and-hardening/02-testing-a-backend/index|Testing a Backend]] — the idea in any framework
- [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load and Performance Testing]] — the tests that ask "how many customers before it falls over?"

## About this lesson
<!-- bite: dc2b53e1-2801-4efc-b924-1ec6d4ffd170 -->

**Level:** Intermediate → Advanced. Lesson 35, part 2 of 2 on testing, in [[backend/frameworks/express/index|Express]]. Covers table-driven permission tests, contract tests with strict zod schemas, integration tests on a separate Postgres database with `TRUNCATE … RESTART IDENTITY`, testing a real race with `Promise.all`, shared repository tests for both implementations, and what makes tests independent, deterministic and worth keeping. Split from the single "Testing" lesson on 2026-12-09.
