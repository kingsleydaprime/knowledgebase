---
id: c54ec047-409f-4f79-8b03-a3f65ae9e495
---

# Testing 1: Unit and HTTP Tests

For fifteen lessons we've checked Mama Put API by hand with `curl`. Change one line tomorrow and you'd have to run a hundred of those checks again. So how do we hand that checking to the computer?

## Before you start
<!-- bite: 44cbc077-29e6-445f-a7b4-400500a21e36 -->

You should have idempotent orders from [[backend/frameworks/express/04-who-can-do-what/032-idempotency-2|Idempotency 2]]. You've already written one test, in [[backend/frameworks/express/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]], with a fake menu.

After this lesson you will be able to:

1. Choose the right kind of test for each thing: unit, HTTP, integration, and contract.
2. Write unit tests for the business rules with Node's built-in runner.
3. Test the whole Express app, middleware and all, without starting a server or opening a port.

## What a test is
<!-- bite: 4c0e4ed2-39de-40e6-b8d6-2f9cf6513dab -->

**A test is a small program that runs a piece of your code with known inputs and checks the result, so the computer, not you, does the "did I break anything?" checking, every time you change something.** This lesson and the next turn our `curl` checks into tests that run in seconds, so you can change code without being afraid of it.

This is part 1 of 2. Here we choose which tests to write, set up the runner, and write unit and HTTP tests. Part 2 adds a permissions table, contract tests and integration tests on a real database.

## Where we stopped
<!-- bite: 279118ce-a094-460c-81b1-9628a83e5501 -->

Count the `curl` checks from the last fifteen lessons: wrong passwords, refresh token reuse, Ada reading Bayo's order, the last plate, 20 orders for 5 portions, replayed idempotency keys, too-big photos, deprecated v1 headers. Easily a hundred.

Tomorrow you change one line in the auth service. Which of those hundred checks might it break? You don't know, so either you run them all by hand (you won't), or you ship and hope. Tests end that choice.

## Think of it like this
<!-- bite: 09344448-5d4b-40f0-b7ae-bcf6787147cc -->

Before Mama Put opens each morning, Mama tastes every pot. Not a whole plate, just a spoon from each. If the stew is too salty, she finds out now, not from a customer at lunch.

Tests are those spoons. A quick taste of every important thing, every time anything changes, before customers find the problem.

**Where the picture stops working.** Mama tastes what she cooked today. Tests also taste what you cooked *last month*: every old bug you fixed gets a test, so it can never quietly come back.

## Terms used in testing
<!-- bite: 808d1f72-c5ce-494a-a3c2-3e28946462b1 -->

1. **Unit test**: This tests one small piece, like the orders service, on its own, with fakes standing in for what it depends on. It runs in milliseconds.
2. **HTTP test**: This sends real requests through the whole Express app (routing, middleware, validation, error handling) but with in-memory repositories. Ours use **supertest**, which calls the app directly, with no port.
3. **Fixture**: This is the data a test starts from, like "a dish with 1 portion left and a customer called Ada".

## Step 1: which tests, how many
<!-- bite: 72cd8023-e423-47d9-9c61-c8d91fd59b2c -->

Different tests catch different bugs, at different costs:

| Kind | Example | Speed | Catches |
|---|---|---|---|
| Unit | "21 plates is `too-many-plates`" | ~1 ms | wrong business rules |
| HTTP | "`POST /v2/orders` without a token is 401 with the problem shape" | ~5 ms | wrong routes, middleware order, status codes, response shapes |
| Integration | "20 parallel orders for 5 portions give exactly 5" | ~50 ms | wrong SQL, missing constraints, races |
| Contract | "every dish in `GET /v2/menu` matches `DishV2Schema`" | ~5 ms | docs and code drifting apart |

Write **many** unit and HTTP tests, because they're fast and pinpoint the problem. Write **fewer** integration tests, for the things only a real database can show: SQL, constraints, transactions and races. That's the usual shape, sometimes drawn as a pyramid: lots at the bottom, fewer at the top.

## Seeing the four kinds
<!-- bite: fc2241b9-56a4-41b2-b0e0-8768f01bd096 -->

The same four kinds as the table, from cheapest at the top to slowest at the bottom.

![Four kinds of test for Mama Put: many unit tests (about 1 ms, wrong business rules) and HTTP tests (about 5 ms, routes, middleware order, statuses and shapes), contract tests (about 5 ms, docs and code drifting apart), and fewer integration tests (about 50 ms, wrong SQL, constraints and races)](../../../images/ex-test-kinds.svg)

## Step 2: the test runner
<!-- bite: fe41f2db-740c-43be-b9b7-fc8974dd99f3 -->

We use Node's built-in test runner, `node:test`. No extra packages to install for it, and it runs our `.ts` files directly, like everything else.

```bash
npm install --save-dev supertest @types/supertest
```

In `package.json`:

```json
"scripts": {
  "test": "node --test \"src/**/*.test.ts\"",
  "test:integration": "node --env-file=.env.test --test --test-concurrency=1 \"test/integration/**/*.test.ts\"",
  "test:watch": "node --test --watch \"src/**/*.test.ts\""
}
```

1. **`npm test`** runs the fast tests: unit, HTTP and contract. They need nothing running.
2. **`npm run test:integration`** runs the database tests, one file at a time (`--test-concurrency=1`), because they share one database.
3. **`--watch`** reruns the tests every time you save.

Tests live next to the file they test (`orders.service.test.ts` beside `orders.service.ts`), except the integration tests, which get their own `test/integration/` folder because they need a database.

## Step 3: unit tests for the rules
<!-- bite: e7282cb9-4b7d-444b-80d9-3570a3424bc9 -->

You wrote one in Wiring Dependencies. Here's the orders service properly, using the in-memory repositories (which is why we kept them):

```ts
// src/orders/orders.service.test.ts
import { describe, it, beforeEach } from "node:test";
import assert from "node:assert/strict";
import { createOrdersService } from "./orders.service.ts";
import { createInMemoryOrdersRepository } from "./orders.repository.ts";
import { createInMemoryMenuRepository } from "../menu/menu.repository.ts";
import { createMenuService } from "../menu/menu.service.ts";
import type { AuthUser } from "../auth/auth.types.ts";

const ada: AuthUser = { id: "1", role: "customer" };
const bayo: AuthUser = { id: "2", role: "customer" };
const cook: AuthUser = { id: "3", role: "staff" };

describe("orders service", () => {
  let orders: ReturnType<typeof createOrdersService>;

  beforeEach(() => {
    const menuRepository = createInMemoryMenuRepository([
      { id: "1", name: "Jollof rice", priceKobo: 150000, available: true, portionsLeft: 3 },
      { id: "2", name: "Egusi", priceKobo: 250000, available: false, portionsLeft: 0 },
    ]);
    const menuService = createMenuService({ menuRepository });
    orders = createOrdersService({
      ordersRepository: createInMemoryOrdersRepository(menuRepository),
      menuService,
    });
  });

  it("charges price × quantity", async () => {
    const order = await orders.place(ada, "1", 2);
    assert.equal(order.totalKobo, 300000);
  });

  it("refuses more than 20 plates", async () => {
    await assert.rejects(orders.place(ada, "1", 21), { code: "too-many-plates" });
  });

  it("refuses a finished dish", async () => {
    await assert.rejects(orders.place(ada, "2", 1), { code: "dish-unavailable" });
  });

  it("refuses when there aren't enough portions", async () => {
    await assert.rejects(orders.place(ada, "1", 4), { code: "not-enough-portions" });
  });

  it("hides other customers' orders as not found", async () => {
    const bayos = await orders.place(bayo, "1", 1);
    await assert.rejects(orders.get(ada, bayos.id), { code: "order-not-found" });
    assert.equal((await orders.get(cook, bayos.id)).id, bayos.id);
  });
});
```

Look at the shape every test has:

1. **Arrange**: `beforeEach` builds a fresh menu and service for **every** test, so no test can leave dishes or orders behind for the next one. Tests that depend on each other's leftovers are the biggest cause of flaky tests.
2. **Act**: one call, like `orders.place(ada, "1", 21)`.
3. **Assert**: check the result, here with `assert.rejects(..., { code })`, which passes only if the promise fails with an error whose `code` matches.

The test names read as the rules: "charges price × quantity", "refuses more than 20 plates". A failing test tells you which rule broke, in words.

## Step 4: HTTP tests, through the whole app
<!-- bite: 48dcf7a7-3b54-4e4f-8eda-c3bfc0f38884 -->

Unit tests can't see a mistake like "the error handler is above the routes" or "POST /orders forgot `requireUser`". For that, send real requests through the real app.

This is where Structuring an Express App's `app.ts` / `server.ts` split and Wiring Dependencies's `createApp(deps)` pay off. A test can build the whole app with in-memory pieces:

```ts
// src/test-support/test-app.ts
import { createApp } from "../app.ts";
import { createAccessTokens } from "../auth/tokens.ts";
import type { PasswordHasher } from "../auth/password.ts";
// ...the in-memory repositories and the factories

export const fastHasher: PasswordHasher = {
  hash: async (password) => `plain:${password}`,
  verify: async (hash, password) => hash === `plain:${password}`,
};

export async function buildTestApp() {
  const accessTokens = createAccessTokens("test-secret-that-is-long-enough-for-hs256");
  const users = createInMemoryUsersRepository();
  // ...build every repository and service exactly like server.ts, but in memory
  const app = createApp({ /* all the deps */ });

  async function login(role: "customer" | "staff" | "admin" = "customer") {
    const user = await users.create({ email: `${role}-${users.size()}@test.example`, name: role, passwordHash: "x" });
    await users.updateRole(user.id, role);
    return { user, token: await accessTokens.sign({ id: user.id, role }) };
  }

  return { app, login, users };
}
```

Two shortcuts make these tests fast and focused. The **fast hasher** skips argon2 (which is slow on purpose; 50 ms per hash adds up over hundreds of tests). And **`login`** signs a token directly instead of going through `/auth/login`. The auth routes have their own tests; every other test just needs "a logged-in customer".

The fast hasher is fine *because* it's only ever built in test files. The composition root in `server.ts` is the only place that picks the real one.

Now, real requests:

```ts
// src/orders/orders.routes.test.ts
import { describe, it } from "node:test";
import assert from "node:assert/strict";
import request from "supertest";
import { buildTestApp } from "../test-support/test-app.ts";

describe("POST /v2/orders", () => {
  it("needs a login", async () => {
    const { app } = await buildTestApp();
    const res = await request(app)
      .post("/v2/orders")
      .set("Idempotency-Key", "test-key-0001")
      .send({ dishId: "1", quantity: 1 });

    assert.equal(res.status, 401);
    assert.equal(res.body.code, "login-required");
    assert.match(res.headers["content-type"], /application\/problem\+json/);
    assert.ok(res.headers["www-authenticate"]);
  });

  it("places an order and replays it for the same key", async () => {
    const { app, login } = await buildTestApp();
    const { token } = await login();
    const send = () =>
      request(app)
        .post("/v2/orders")
        .set("Authorization", `Bearer ${token}`)
        .set("Idempotency-Key", "test-key-0002")
        .send({ dishId: "1", quantity: 2 });

    const first = await send();
    const second = await send();

    assert.equal(first.status, 201);
    assert.equal(second.status, 201);
    assert.equal(second.headers["idempotent-replayed"], "true");
    assert.equal(second.body.data.id, first.body.data.id);
  });

  it("lists every problem in a bad body", async () => {
    const { app, login } = await buildTestApp();
    const { token } = await login();
    const res = await request(app)
      .post("/v2/orders")
      .set("Authorization", `Bearer ${token}`)
      .set("Idempotency-Key", "test-key-0003")
      .send({ quantity: "two" });

    assert.equal(res.status, 400);
    assert.deepEqual(res.body.errors.map((e: { path: string }) => e.path).sort(), ["dishId", "quantity"]);
  });
});
```

`request(app)` hands each request straight to the Express app in memory. Nothing listens on a port, so tests never fight over port 3000 and run in parallel safely.

(The idempotency store needs an in-memory version for these tests too. It's a `Map` with the same three methods; write it in the practice.)

## The TypeScript in this lesson
<!-- bite: 9d38551c-1f0c-40f5-8c66-fb65de61f411 -->

1. **`import { describe, it, beforeEach } from "node:test"`**: `describe` groups tests under a name, `it` is one test, and `beforeEach` runs before every test in its group. `before` and `after` run once, around the whole group.
2. **`import assert from "node:assert/strict"`**: Node's checking functions. `assert.equal(a, b)` checks `a === b`; `assert.deepEqual` compares contents; `assert.match` checks text against a pattern; `assert.ok` checks something is truthy; `assert.rejects` checks a promise fails.
3. **`let orders: ReturnType<typeof createOrdersService>`**: Declared without a value, then assigned fresh in `beforeEach`. The type is worked out from the factory.
4. **`res.body.errors.map((e: { path: string }) => e.path)`**: `res.body` is `any` in supertest, so we say what each error looks like where we use it.

## Your project so far
<!-- bite: bb3cdd17-069e-44b8-b9c0-958ddf50378f -->

```text
mama-put-api/
├── package.json                  ← supertest; test and test:watch scripts
└── src/
    ├── test-support/
    │   └── test-app.ts           ← NEW: buildTestApp(), fastHasher, login(role), seed helpers
    ├── auth/
    │   └── auth.routes.test.ts   ← NEW: signup, wrong password, refresh reuse
    ├── orders/
    │   ├── orders.service.test.ts ← the rules (from Wiring Dependencies, grown up)
    │   └── orders.routes.test.ts ← NEW: 401, idempotent replay, every problem listed
    └── shared/
        └── idempotency.memory-store.ts ← NEW: the Map-based store for tests
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 12f99a10-d43b-403b-9fe0-a38880196b82 -->

1. **Tests that share state.** One test's leftover dish makes another pass or fail. Fresh state for every test.
2. **Real argon2 in every HTTP test.** Hundreds of tests at 50 ms each. Use the fast hasher in tests, and test the real one once.
3. **Testing how, not what.** Checking which functions were called breaks on every refactor. Check what the caller sees.
4. **Only the happy path.** Most bugs live in errors and edge cases: the 401, the 404 for someone else's order, the 21st plate.

## Check your understanding
<!-- bite: 98839f85-aed6-4a72-a75a-1aa82f40d009 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d82ba1b9" -->
   Which kind of test catches "the error handler was moved above the routes"?

   - [x] An HTTP test
   - [ ] A unit test of the orders service
   - [ ] An integration test
   - [ ] A contract test

   <details><summary>Answer</summary>

   Only a request through the whole app, middleware and all, sees errors coming back in the wrong shape.

   </details>

2. <!-- q: mcq id="42630c39" -->
   Which kind of test catches "the 20-plate limit was changed to 2,000 by mistake"?

   - [x] A unit test of the orders service
   - [ ] An HTTP test only
   - [ ] An integration test only
   - [ ] None; it needs a manual check

   <details><summary>Answer</summary>

   It's a business rule in the service, so a fast unit test with in-memory repositories catches it.

   </details>

3. <!-- q: open id="e6d0dd75" -->
   Why does `buildTestApp` sign test tokens directly instead of calling `/auth/login` in every test?

   <details><summary>Answer</summary>

   The auth routes have their own tests. Every other test just needs a logged-in user; logging in each time would be slower and would make every test fail when login breaks, hiding where the real problem is.

   </details>

4. <!-- q: exact id="9ca819c4" answer="15" -->
   An HTTP test suite has 300 tests, and each one hashes a password with real argon2 at 50 ms. How many seconds does hashing alone add to the run?

   <details><summary>Answer</summary>

   300 × 50 ms = 15,000 ms = 15 seconds. That's why tests use a fast hasher, and the real one is tested once.

   </details>

5. <!-- q: open id="112fee2f" -->
   A test checks "the service called `findById` exactly once". Why is that a weaker test than "placing 21 plates is refused"?

   <details><summary>Answer</summary>

   It tests *how* the code works, not *what* the caller sees. Tidy the code without changing behaviour and it breaks; meanwhile it says nothing about whether the rule holds.

   </details>

## Practice
<!-- bite: 923b1253-e986-461d-8ecc-d9a395ca6406 -->

1. Write the in-memory idempotency store (a `Map` keyed by `` `${userId}:${key}` ``) and make the idempotent-replay HTTP test pass.
2. Break something on purpose (swap `>` for `>=` in the 20-plate rule), run `npm test`, then put it back.

**Done when** `npm test` passes in a few seconds with no database running, and the broken rule made exactly one test fail, with a name that tells you what's wrong.

## Before moving on
<!-- bite: 5e00dd4a-5faf-454d-8304-7f2989ebbdb8 -->

The rules have unit tests and every route can be tested through the real app with no port and no database, in seconds.

But three kinds of bug still slip through: a role that can do one thing too many, a response that no longer matches the docs, and SQL that only fails on a real database.

**Next:** [[backend/frameworks/express/04-who-can-do-what/034-testing-2|Testing 2: Permissions, Contracts and a Real Database]]. A table that tests every role against every route, contract tests, and integration tests that race real transactions.

## Related
<!-- bite: f350a976-d7a7-480b-80f0-4b450ebf9eb4 -->

- [[backend/15-testing-and-hardening/02-testing-a-backend/index|Testing a Backend]]: the idea in any framework
- [[backend/frameworks/express/04-who-can-do-what/032-idempotency-2|Previous: Idempotency 2]]

## About this lesson
<!-- bite: 1aa5bce1-0839-4ef7-9252-edc36f0d739e -->

**Level:** Intermediate → Advanced. Lesson 33, part 1 of 2 on testing, in [[backend/frameworks/express/index|Express]]. Covers unit, HTTP, integration and contract tests and how many of each, `node:test` with `describe`, `it`, hooks and `assert`, arrange-act-assert, a `buildTestApp` built from in-memory dependencies with a fast hasher and signed test tokens, and supertest without a port. Split from the single "Testing" lesson on 2026-12-09.

