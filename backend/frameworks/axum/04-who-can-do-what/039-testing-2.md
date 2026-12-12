---
id: 0341c198-2870-4c25-ba49-aed1dc27889c
---

# Testing 2: Permissions, Contracts and a Real Database

[[backend/frameworks/axum/04-who-can-do-what/038-testing-1|Testing 1]] built the harness. But a harness proves nothing alone. How do the promises from auth, authorization, security, idempotency and versioning each get tested through the real routes — and how do you know a test can fail at all?

## Before you start
<!-- bite: 4fd48fc3-2d1a-463f-9e3b-51108d8b3c27 -->

You should have:

1. Finished [[backend/frameworks/axum/04-who-can-do-what/038-testing-1|Testing 1]], so `TestApp`, `Call` and `assert_problem` exist in `tests/common/mod.rs` and `cargo test` passes.

After this lesson you will be able to:

1. Test the auth promises through the routes: identical login failures, 401s, and a stolen refresh token ending every session.
2. Check the permission table route by route, and prove a test can fail with a mutation check.
3. Race ten customers at the last plate with `join_all`, and check idempotency from both sides.
4. Test security headers, CORS, the login limit and both version shapes — including v1 gone after its sunset — and say what makes a test worth trusting.

## What proving a promise through the routes is
<!-- bite: 7d8c5ad8-3eb6-4162-bed9-13bf11bad38e -->

**Proving a promise through the routes means sending the request exactly as a phone would — through every layer, extractor and header — and checking exactly what the phone would see.** The service tests already proved the rules inside. This lesson proves the *enforcement*: that the route remembered its permission, that the refusal has the promised shape, that ten racers make one order, and that a date in June 2027 turns v1 off — all with the clock as an input, never the wall clock.

This is part 2 of 2 on testing, and the last lesson of Part 3. [[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|Payments and Webhooks 1]] starts Part 4, and every promise from here comes with its test in this harness.

## Where we stopped
<!-- bite: 7f9a4401-559b-490f-8556-e8093ea64322 -->

`TestApp` can send any request and check any problem response — and so far it has checked nothing. The auth, authorization, security, idempotency and versioning promises are each tested somewhere (a service, a unit test, two hand-built whole-app tests), but not through the routes a client actually uses.

## Terms used in this lesson
<!-- bite: 5a6c8e91-10d2-4510-8c59-4709d4198269 -->

1. **Mutation check**: This is breaking the code on purpose to see that a test fails. A test that still passes was never testing anything.
2. **Permission table**: This is a list of routes down one side and roles across the top, with the status each role should get on each route — checked cell by cell through the real routes.

(Unit test, integration test, whole-app test, test harness and flaky test are [[backend/frameworks/axum/04-who-can-do-what/038-testing-1|Testing 1]]'s Terms.)

## Step 4: the auth promises
<!-- bite: e96049bf-aa55-4429-8474-a1c6e996838e -->

`tests/auth.rs`:

```rust
#[sqlx::test]
async fn wrong_password_and_no_account_look_the_same(pool: PgPool) {
    let app = TestApp::new(pool);
    app.user("ada@example.com", "customer").await;

    let wrong = app.post("/v2/auth/login").json(json!({"email": "ada@example.com", "password": "not it at all"})).send().await;
    let nobody = app.post("/v2/auth/login").json(json!({"email": "bayo@example.com", "password": PASSWORD})).send().await;
    wrong.assert_problem(StatusCode::UNAUTHORIZED, "invalid-credentials");
    nobody.assert_problem(StatusCode::UNAUTHORIZED, "invalid-credentials");
    assert_eq!(wrong.body["detail"], nobody.body["detail"]);
}
```

That's [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1]]' "don't tell an attacker which emails exist", as a test: the two answers must be identical. The others check sign-up and `/me` (and that no `passwordHash` ever appears), the 401 for no token or a bad one, and the stolen refresh token:

```rust
    let adas_phone = app.post("/v2/auth/refresh").json(json!({"refreshToken": stolen})).send().await;
    assert_eq!(adas_phone.status, StatusCode::OK);
    let thief = app.post("/v2/auth/refresh").json(json!({"refreshToken": stolen})).send().await;
    thief.assert_problem(StatusCode::UNAUTHORIZED, "refresh-reused");

    let new_one = adas_phone.body["data"]["refreshToken"].as_str().unwrap();
    app.post("/v2/auth/refresh").json(json!({"refreshToken": new_one})).send().await.assert_problem(StatusCode::UNAUTHORIZED, "invalid-refresh");
```

[[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2]] tested this in the service. This tests it as a phone and a thief would see it, through the routes, the JSON and the problem codes.

## Step 5: a table of permissions
<!-- bite: 1a634a53-4b78-4591-aaa2-92fc290a2694 -->

[[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Authorization 1]]' policy has a unit test for every cell of the table. But the table is only half the story: a route could forget its `Can<...>`, or take the wrong one. So the table is checked again, through the real routes, in `tests/permissions.rs`:

```rust
    // (method, path, body, what each of nobody / customer / staff / admin gets)
    let routes = [
        ("POST", "/v2/menu".to_string(), json!({"name": "Akara", "price": {"amount": 50000, "currency": "NGN"}}), [401, 403, 201, 201]),
        ("PATCH", format!("/v2/menu/{dish}"), json!({"portionsLeft": 30}), [401, 403, 200, 200]),
        ("GET", "/v2/orders".to_string(), json!(null), [401, 200, 200, 200]),
        ("PATCH", "/v2/admin/users/1/role".to_string(), json!({"role": "customer"}), [401, 403, 403, 200]),
    ];
```

Each row is a route, and the four numbers are what nobody, a customer, staff and an admin should get. The loop sends every route as every role and compares:

```rust
            let got = call.send().await;
            assert_eq!(got.status.as_u16(), want, "{who:?} {method} {path}: {}", got.body);
```

Sixteen checks from four lines of table. Adding a route means adding a row, and a reviewer can read the row and ask Mama "is that right?".

**And it can fail.** I broke the policy on purpose, letting customers change the menu (`Action::MenuWrite => true`), and ran it:

```text
thread 'every_role_on_every_protected_route' panicked at tests/permissions.rs:58:13:
assertion `left == right` failed: Customer POST /v2/menu: {"data":{"id":2,"name":"Akara",...}}
  left: 201
 right: 403
```

It names the cell. That's a **mutation check**, and it's worth doing for every test that guards something important: break the code, watch the test fail, put the code back. A test you've never seen fail might not be testing what you think.

The same file checks ownership through the routes: Ada reads her order (200), Bayo gets a 404 problem for it, the cook gets 200, and Bayo's list is empty.

## Seeing every role on every route
<!-- bite: 2a3caa93-57d8-4d17-9b98-e856c2685d70 -->

Four routes, four roles, sixteen expected statuses — one table, read by a reviewer, sent as every role by a loop. Break the policy on purpose (let customers write the menu) and the failure names its cell: `Customer POST /v2/menu`, 201 instead of 403. That is the mutation check: a test you have watched fail is a test you can trust.

![The permission table checked through the real routes: four protected routes by nobody, customer, staff and admin (401/403/201-style cells), sixteen checks from four lines of table, and a mutation check that fails naming Customer POST /v2/menu at 201 instead of 403](../../../images/ax-route-permissions.svg)

## Step 6: orders, and things at the same time
<!-- bite: fd6ca385-5959-4370-a7a7-e2bc71b50b65 -->

`tests/orders.rs` checks the price comes from the menu (and that sending `"total": 1` is refused), and the shop's hours, with a `TestApp` whose clock says night:

```rust
#[sqlx::test]
async fn the_shop_is_closed_at_night(pool: PgPool) {
    let app = TestApp::with(pool, Settings { now: "2026-11-21T21:30:00Z", ..Settings::default() }); // 22:30 in Lagos
    let ada = app.user("ada@example.com", "customer").await;
    let dish = app.dish("Jollof rice", 1500, 40).await;

    app.post("/v2/orders").bearer(&ada).json(json!({"dishId": dish, "quantity": 1})).send().await.assert_problem(StatusCode::CONFLICT, "shop-closed");
}
```

`..Settings::default()` keeps every other setting. This test passes at any hour of any day, because the time is part of the test.

The last plate, through the whole app, with ten customers at once:

```rust
#[sqlx::test]
async fn ten_customers_one_last_plate(pool: PgPool) {
    let app = TestApp::new(pool);
    let dish = app.dish("Jollof rice", 1500, 1).await;
    let mut customers = Vec::new();
    for i in 0..10 {
        customers.push(app.user(&format!("customer{i}@example.com"), "customer").await);
    }

    let orders = customers.iter().map(|token| app.post("/v2/orders").bearer(token).json(json!({"dishId": dish, "quantity": 1})).send());
    // All ten at once: `join_all` polls them together, so their requests really overlap.
    let replies = join_all(orders).await;
    let won = replies.iter().filter(|r| r.status == StatusCode::CREATED).count();
    assert_eq!(won, 1);
    assert!(replies.iter().filter(|r| r.status != StatusCode::CREATED).all(|r| r.code() == "not-enough-portions"));
}
```

**`join_all`** takes many futures and waits for all of them, driving them together. While one request waits for Postgres, the others make progress, so the ten guarded `UPDATE`s really do arrive together. ([[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] used `tokio::spawn`; that needs each task to own its data, and `send` borrows the app. `join_all` runs them on the test's own task, so borrowing is fine.)

And [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-2|Idempotency 2]]' promise:

```rust
    let first = order().send().await;
    let retry = order().send().await;
    assert_eq!(first.status, StatusCode::CREATED);
    assert_eq!(retry.status, StatusCode::CREATED);
    assert_eq!(retry.headers["idempotent-replayed"], "true");
    assert_eq!(first.body, retry.body);

    let left = sqlx::query_scalar!("SELECT portions_left FROM dishes WHERE id = $1", dish).fetch_one(&app.pool).await.unwrap();
    assert_eq!(left, 3, "two plates taken, once");
```

Checked from both sides: what the client sees (the same body, marked as a replay) and what really happened (two plates taken, not four).

## Step 7: security and versions
<!-- bite: c3c1458a-d1d8-438a-a5a3-d2c57e793f68 -->

`tests/security.rs` checks that the security headers are on every response, including a 404 from the fallback:

```rust
    for reply in [app.get("/v2/menu").send().await, app.get("/nowhere").send().await] {
        assert_eq!(reply.headers["x-content-type-options"], "nosniff");
        assert_eq!(reply.headers["x-frame-options"], "DENY");
        assert_eq!(reply.headers["content-security-policy"], "default-src 'none'; frame-ancestors 'none'");
    }
```

and that CORS answers our web app and not evil.example, and that the fourth login guess is a 429 with `Retry-After`, even when it claims a different `X-Forwarded-For`.

`tests/versions.rs` checks one dish's two shapes (₦200.50 is `200` in v1 and `20050` kobo in v2; v1 has `Sunset`, v2 doesn't), that v1 still takes orders without a login and still accepts the staff key while v2 refuses it, and that after the sunset every v1 path is gone:

```rust
#[sqlx::test]
async fn after_the_sunset_v1_is_gone(pool: PgPool) {
    let app = TestApp::with(pool, Settings { now: "2027-06-02T11:00:00Z", ..Settings::default() });
    app.get("/v1/menu").send().await.assert_problem(StatusCode::GONE, "version-retired");
    app.get("/menu").send().await.assert_problem(StatusCode::GONE, "version-retired");
    assert_eq!(app.get("/v2/menu").send().await.status, StatusCode::OK);
}
```

A test from June 2027, run today.

## Step 8: what makes tests trustworthy
<!-- bite: 57402183-0c6a-4a36-85d6-cd08ba0b4ec2 -->

```bash
cargo test
```

```text
     Running unittests src/lib.rs
test result: ok. 25 passed; 0 failed; ...
     Running tests/auth.rs
test result: ok. 4 passed; 0 failed; ...
     Running tests/orders.rs
test result: ok. 4 passed; 0 failed; ...
     Running tests/permissions.rs
test result: ok. 2 passed; 0 failed; ...
     Running tests/security.rs
test result: ok. 3 passed; 0 failed; ...
     Running tests/versions.rs
test result: ok. 3 passed; 0 failed; ...
```

41 tests. Five habits keep them worth running:

1. **Every test owns its world.** Its own database, its own app, its own clock. Nothing one test does can change another's result.
2. **Time is an input.** Never `Timestamp::now()` in a rule; always the clock. A test about 10pm says "it's 10pm".
3. **Test promises, not code.** "A customer gets 403 on `POST /v2/menu`" survives any rewrite of how the check is done. "`Can::from_request_parts` calls `allows`" breaks the moment you improve it.
4. **Watch each important test fail once.** The mutation check from step 5.
5. **A failure says what broke.** `"Customer POST /v2/menu"` in the assertion message, the body printed beside the status, `#[track_caller]` on helpers. You should rarely need a debugger to read a failing test.

And three things these tests don't do, on purpose: they don't check log lines ([[backend/frameworks/axum/08-production/081-observability-1|Observability 1]] has better tools), they don't measure speed ([[backend/frameworks/axum/08-production/085-load-testing-1|Load Testing 1]]), and they don't hit real Paystack ([[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|Payments and Webhooks 1]] fakes it, the way [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]] faked the clock). **`cargo llvm-cov`** (`cargo install cargo-llvm-cov`) shows which lines no test ever runs; it's a good way to find a rule nobody tests, and a bad target to chase to 100%.

## The Rust in this lesson
<!-- bite: 0b431ec9-3ef0-4742-a6b4-c63449868ad4 -->

1. **`Default` for test settings, and `..Settings::default()`**: change one field, keep the rest.
2. **`futures::future::join_all`**: drive many futures together, on the test's own task.

(`[dev-dependencies]`, the `tests/` folder and `tests/common/mod.rs`, the builder pattern and `Call<'_>`, `json!`, `#[track_caller]` and `cargo test --test name` are [[backend/frameworks/axum/04-who-can-do-what/038-testing-1|Testing 1]]'s list. `#![allow(dead_code)]` at the top of a module, for helpers a given test file doesn't use, came with the harness there too.)

## Your project so far
<!-- bite: 8b19edba-de97-4079-8a59-fad69967afa0 -->

```text
mama-put/
└── tests/
    ├── auth.rs            ← 4: sign up and /me, identical login failures, 401s, stolen refresh token
    ├── permissions.rs     ← 2: the role table on every protected route; someone else's order is 404
    ├── orders.rs          ← 4: priced by the menu, closed at night, ten customers one plate, a retry is the same order
    ├── security.rs        ← 3: headers on everything, CORS, the login limit
    └── versions.rs        ← 3: two shapes, v1's orders and staff key, v1 gone after the sunset
```

Only the new or changed files are shown. `Cargo.toml` and `tests/common/mod.rs` are [[backend/frameworks/axum/04-who-can-do-what/038-testing-1|Testing 1]]'s tree.

## Common mistakes
<!-- bite: 1ec24bd5-0c95-4305-b2df-61871ad6d328 -->

1. **Tests that share a database.** They pass alone and fail together. One database per test.
2. **Tests that read the real clock.** They pass by day and fail by night. Make time an input.
3. **Never seeing a test fail.** It might be checking nothing. Break the code once.
4. **Assertion messages that say nothing.** `assertion failed` at line 58 of a loop. Say which case.

(Only unit tests, only whole-app tests, building `AppState` by hand and setting up through the API are [[backend/frameworks/axum/04-who-can-do-what/038-testing-1|Testing 1]]'s.)

## Check your understanding
<!-- bite: 30ffb9b7-507e-4f48-96e7-cdbe19856114 -->

Try each one before you open the answer. (The levels, `tests/` folder, clock and `assert_problem` questions are [[backend/frameworks/axum/04-who-can-do-what/038-testing-1|Testing 1]]'s quiz now.)

1. <!-- q: open id="5bdb34f5" -->
   [[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Authorization 1]] already tests every cell of the policy. Why test the table again through the routes?

   <details><summary>Answer</summary>

   Because the unit test only proves `allows` is right. A route could still forget its `Can<...>`, take the wrong permission, or a layer could get in the way. The route table proves each real route enforces the policy.

   </details>

2. <!-- q: open id="568c4ac2" -->
   Why does the last-plate test use `join_all`, and why not `tokio::spawn` like [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]?

   <details><summary>Answer</summary>

   To make the ten requests really overlap: `join_all` drives them together, so while one waits for Postgres the others proceed. `tokio::spawn` needs each task to own what it uses, and `send` borrows the `TestApp`; `join_all` runs them on the test's own task, where borrowing is fine.

   </details>

3. <!-- q: open id="0b5956bc" -->
   What is a mutation check, and what did the one in this lesson show?

   <details><summary>Answer</summary>

   Breaking the code on purpose to check that a test fails. Letting customers change the menu made the permissions test fail, naming `Customer POST /v2/menu`, 201 instead of 403, which proves that test really guards that rule.

   </details>

4. <!-- q: mcq id="2fded7f9" -->
   A test sets the clock to 2 June 2027 and asks for v1's menu, the old unversioned menu path, and v2's menu. What does it get?

   - [ ] 200, 200, 200: the clock only affects shop hours
   - [x] 410 `version-retired`, 410 `version-retired`, 200: v1 died at the 1 June 2027 sunset
   - [ ] 404, 404, 200: retired paths are simply not found

   <details><summary>Answer</summary>

   410, 410, 200. After the sunset ([[backend/frameworks/axum/03-designing-the-api-properly/026-versioning-3|Versioning 3]]) every v1 path answers `version-retired` with status 410, while v2 carries on. The test runs today because the clock is an input the test chooses.

   </details>

5. <!-- q: exact id="019a1126" answer="16" -->
   Step 8's run lists `auth` 4, `orders` 4, `permissions` 2, `security` 3 and `versions` 3 whole-app tests, beside 25 unit and service tests. How many whole-app tests is that in all?

   <details><summary>Answer</summary>

   16 (4 + 4 + 2 + 3 + 3), beside the 25 earlier tests: 41 in all.

   </details>

## Practice
<!-- bite: 45c8f215-e1cb-4a18-83b0-2d7f6a2b4ed4 -->

1. Move [[backend/frameworks/axum/03-designing-the-api-properly/026-versioning-3|Versioning 3]]' sunset test into `tests/`, using `TestApp` with a future clock, and delete its hand-built `AppState`.
2. Add rows to the permissions table for `PATCH /v2/orders/{id}/status` and `DELETE /v2/menu/{id}`. What does a customer get for each?
3. Write a whole-app test for photo uploads: a real PNG gets a `photoUrl`, and HTML named `.jpg` gets `not-an-image`. (Build the multipart body by hand, or add `reqwest`'s `multipart` as a dev-dependency.)
4. Do a mutation check on [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-2|Idempotency 2]]: remove the `ON CONFLICT` from the order `INSERT`. Which tests fail, and which one should?
5. Run `cargo llvm-cov --html` and find one rule no test runs. Write the test.

**Done when** the auth, permissions, orders, security and versions promises from [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication]] through [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-2|Idempotency]] are each tested through the real routes, the permission table covers every protected route and role, you've watched at least one important test fail on purpose, and `cargo test` runs 41 tests and passes.

## Before moving on
<!-- bite: 69900f28-dd70-41d8-a74b-67d5e3a134cf -->

That's Part 3 done. Mama Put knows who's calling and what they may do, defends itself, makes retries safe, and now *proves* all of it on every change: 41 tests, each in its own fresh world, most of them talking to the app exactly as a phone would.

Next is Part 4, what real products need, starting with the money: Paystack checkout in kobo, receiving and verifying Paystack's webhooks, and sending signed webhooks of our own. And now that there's a harness, every new promise comes with its test.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|Payments and Webhooks 1]]. Starting a checkout, because paying spans requests.

## Related
<!-- bite: 8023687a-96ca-417b-b4c5-1678305d05f0 -->

- [[backend/frameworks/axum/04-who-can-do-what/038-testing-1|Previous: Testing 1]]
- [[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|Next: Payments and Webhooks 1]]
- [[backend/frameworks/net-http/04-who-can-do-what/035-testing-2|The same lesson in net/http]] — `httptest`, a fake store, and integration tests on a real database

## About this lesson
<!-- bite: e28cf5ef-5430-407f-acf2-eb331d09b752 -->

- **Not run yet:** brought to the standard on 2026-12-12 (Before/What/Where/Terms front matter, picture, tagged quiz split from part 1, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Intermediate → Advanced. Lesson 39, part 2 of 2 on testing, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, sqlx 0.9 and futures 0.3. Covers auth promises through the routes (identical login failures, 401s, a stolen refresh token), a role-by-route permission table with a mutation check, ten concurrent orders with `join_all`, idempotency checked from both sides, security headers, CORS and the login limit, version shapes and the sunset with a future clock, and what makes tests trustworthy.
- **Written:** split from the old lesson *Testing* on 2026-12-10 into 2 parts; this is part 2. Brought to the standard on 2026-12-12. Earlier part: [[backend/frameworks/axum/04-who-can-do-what/038-testing-1|Testing 1: Unit and HTTP Tests]].
