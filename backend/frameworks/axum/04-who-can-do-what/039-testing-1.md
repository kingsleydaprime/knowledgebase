---
id: 704e4f63-2487-4132-95b2-bb5c55407469
---

# Testing 1: Unit and HTTP Tests

**Testing a backend means writing code that checks the backend keeps its promises: a rule holds, a route refuses who it should, a retried order happens once — run on every change, so a broken promise is caught by you in seconds, not by a customer at lunch.**

## Before you start
<!-- bite: 9b377f7c-8cc3-4802-9262-ac2edc0d5397 -->

You should have:

1. Finished [[backend/frameworks/axum/04-who-can-do-what/038-idempotency-2|Idempotency 2]], so `cargo test` runs 25 tests and passes.
2. Read [[backend/15-testing-and-hardening/index|Practices]] if you want the general ideas about kinds of tests first. Not required.

After this lesson you will be able to:

1. Choose what to test at each level: a function, a service on a database, the whole app.
2. Write integration tests in `tests/`, using only the library's public API.
3. Build one `TestApp` that every whole-app test shares, with the clock under the test's control.
4. Send requests through the whole router with `oneshot`, and check problem responses in one line.

## What a whole-app test is
<!-- bite: 571d4975-714a-4b39-bc4f-56ba7b8a71be -->

There are 25 tests, grown one lesson at a time, and each whole-app test builds the same twelve-field `AppState` by hand. How does one shared `TestApp` let every test talk to the whole app exactly as a phone would — clock stopped, no network, no port — and check a refusal in one line? In Axum a `Router` is a Tower service, so a test can send it a request and read the response with no network and no port. With sqlx giving each test its own database, that test checks the *whole app* exactly as a phone would use it, and still runs in milliseconds.

This is part 1 of 2 on testing. Here the levels are chosen, and the one `TestApp` every whole-app test shares is built. [[backend/frameworks/axum/04-who-can-do-what/040-testing-2|Testing 2]] holds the auth, permission, race, security and version promises to that harness — and watches one of them fail on purpose.

## What to install
<!-- bite: 5ab414e6-d9bd-48b9-94b5-5208c3c5bd33 -->

```bash
cargo add --dev futures
```

**`--dev`** adds it to `[dev-dependencies]`: crates used only by tests and examples, never compiled into the real program. **`futures`** gives `join_all`, to run many requests at once ([[backend/frameworks/axum/04-who-can-do-what/040-testing-2|Testing 2]], step 6).

## Where we stopped
<!-- bite: 70c17658-2083-424d-96ec-b1493c9ec18f -->

There are 25 tests, and they grew one lesson at a time. Some test a function (`camel_case`, the policy), some a service on a real database (the last plate), two test the whole app with `oneshot` (the docs, the sunset). Each whole-app test built its own `AppState` by hand, and after [[backend/frameworks/axum/04-who-can-do-what/030-authentication-1|lesson 030]] to [[backend/frameworks/axum/04-who-can-do-what/038-idempotency-2|lesson 038]] that's twelve fields. Nothing checks, through the actual routes, that Ada gets a 403 on the kitchen's routes, that a reused refresh token ends her sessions, or that a retried order is the same order.

## Think of it like this
<!-- bite: a4198271-390b-4ada-81a5-d18e47c03782 -->

Mama doesn't taste every grain of rice. She tastes the stew at the end of cooking, because that's what customers eat. But she also checks the salt before it goes in, because a whole pot of salty stew is expensive to throw away.

Tests are the same. A few small checks of the ingredients (unit tests: is `camel_case` right? is the policy right?). And a good number of tastes of the finished stew (whole-app tests: does a customer ordering the last plate get it?). Not one or the other: both, each for what it's best at.

**Where the picture stops working.** Mama can only taste the stew once it's cooked, and then it's eaten. Our tests cook a fresh pot each time, in a fresh kitchen (a new database), in a few milliseconds, as many times as we like.

## Terms used in this lesson
<!-- bite: 28733a5f-e573-4b51-85fa-065cccca8ae8 -->

1. **Unit test**: This is a test of one small piece on its own, like a function. Fast and exact, but it can't show that the pieces work together.
2. **Integration test**: This is a test of pieces working together. In Rust, it also means a test in the `tests/` folder, which is compiled as a separate crate and sees only the library's public API.
3. **Whole-app test**: This is our name for a test that sends a real HTTP request through every layer of the router and checks the response, as a client would see it.
4. **Test harness**: This is the shared code tests use to set things up and check results, here `TestApp` and its helpers.
5. **Flaky test**: This is a test that sometimes passes and sometimes fails with no change to the code. A flaky test teaches people to ignore failures.

(Mutation check is [[backend/frameworks/axum/04-who-can-do-what/040-testing-2|Testing 2]]'s term, where a test is broken on purpose.)

## Step 1: which tests, how many
<!-- bite: c1b1799d-00a3-4d3d-9791-3a785ce0903c -->

Every level of test has a job it does best.

| Level | Example | Good at | Bad at |
|---|---|---|---|
| **Unit** | `ImageKind::sniff`, the policy, `camel_case` | exact cases, edge cases, speed | anything about how the pieces join |
| **Service on a database** | the last plate, refresh reuse | the SQL and the rules together | HTTP: status codes, headers, extractors |
| **Whole app** | "Ada gets 403 on `POST /v2/menu`" | what clients actually see | pinning down *which* piece broke |

The usual advice is a pyramid: many unit tests, fewer service tests, fewest whole-app tests, because whole-app tests used to be slow. In Axum they aren't. `oneshot` needs no network, and `#[sqlx::test]` makes a database in milliseconds. So Mama Put leans on whole-app tests for every promise a client depends on, and keeps unit tests for logic with many cases. [[backend/frameworks/axum/04-who-can-do-what/040-testing-2|Testing 2]]'s test run shows the cost: 16 whole-app tests, each with a fresh database, in about 20 seconds.

## Step 2: what `cargo test` gives you
<!-- bite: bfdc27b3-beaa-4ac4-ac00-fd66a92ec4b1 -->

You've used most of it already:

1. **`#[test]`** for plain functions, **`#[tokio::test]`** for async ones, **`#[sqlx::test]`** for async ones that get a fresh database.
2. **Tests in `src/`, in `#[cfg(test)] mod tests`**, can see private items. That's where unit tests go.
3. **Tests in `tests/`** are separate crates. Each file is its own test program, and it can only use what `lib.rs` makes `pub`, exactly like `main.rs`. That's where whole-app tests go: if the test can do it, a real program can too.
4. **Tests run at the same time**, on several threads. They must not share anything that changes: no shared database, no shared files, no fixed port. sqlx's fresh database per test is what makes that easy here.
5. **`cargo test name`** runs only tests whose names contain `name`; **`cargo test --test permissions`** runs one file in `tests/`.

## Step 3: one `TestApp` for every whole-app test
<!-- bite: 4f91d0b9-5d5a-4476-bb8c-456088d3288c -->

`tests/common/mod.rs` is the harness. It's `common/mod.rs`, not `common.rs`, on purpose: Cargo treats every `.rs` file directly in `tests/` as a test program, but a folder is just a module the test files can share with `mod common;`.

```rust
/// The real app, on the test's own database, with the clock stopped at noon in Lagos,
/// so the shop is open whatever time the tests run.
pub struct TestApp {
    pub router: Router,
    pub pool: PgPool,
}

/// How a `TestApp` differs from the real thing, when a test needs it to.
pub struct Settings {
    pub now: &'static str,
    pub logins_per_burst: u32,
}

impl Default for Settings {
    fn default() -> Self {
        Settings { now: "2026-11-21T11:00:00Z", logins_per_burst: 1000 } // 11:00 UTC is noon in Lagos
    }
}
```

`TestApp::with` builds the real `AppState`, field by field, exactly as `main` does, with three differences:

```rust
    pub fn with(pool: PgPool, settings: Settings) -> TestApp {
        let clock = Clock::fixed(settings.now.parse().unwrap());
        let keys = Keys::new(b"a test secret that is long enough!!").unwrap();
        let menu = MenuService::new(Arc::new(PgMenuStore::new(pool.clone())));
        let orders = OrderService::new(Arc::new(PgOrderStore::new(pool.clone())), menu.clone(), clock.clone()).unwrap();
        let state = AppState {
            menu,
            orders,
            staff_key: StaffKey::new(STAFF_KEY),
            v1: Deprecation {
                version: "v1",
                deprecated_at: "2026-12-01T00:00:00Z".parse().unwrap(),
                sunset_at: "2027-06-01T00:00:00Z".parse().unwrap(),
                guide: "https://mamaput.example/docs/moving-to-v2",
                clock: clock.clone(),
            },
            // Tokens are checked against the real clock, so they're signed with it too.
            auth: AuthService::new(PgAuthStore::new(pool.clone()), keys.clone(), Clock::system()),
            idempotency: Idempotency { store: IdempotencyStore::new(pool.clone()), keys: keys.clone() },
            keys,
            http: HttpConfig { allowed_origins: vec!["http://localhost:5173".parse().unwrap()], behind_proxy: false },
            photos: Photos::new(std::env::temp_dir()),
            login_limiter: RateLimiter::new(settings.logins_per_burst, Duration::from_secs(60), false),
        };
        TestApp { router: mama_put::app(state), pool }
    }
```

1. **The clock is stopped.** Without this, the order tests would pass at noon and fail after 9pm, when [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]]'s shop-hours rule kicks in. A test that depends on when you run it is flaky. That lesson made the clock a dependency for exactly this moment. The default is noon in Lagos; a test that wants night says so ([[backend/frameworks/axum/04-who-can-do-what/040-testing-2|Testing 2]]'s night test).
2. **The auth clock is the real one.** jsonwebtoken checks a token's expiry against the computer's real time. A token signed "at" a stopped time in the past would already be expired. So the one place that signs tokens uses the real clock.
3. **The login limit is huge by default**, so a test that logs in ten users isn't rate-limited. The rate-limit test asks for a small one.

Every whole-app test starts with `TestApp::new(pool)`. When `AppState` gains a field in [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-1|Payments and Webhooks 1]], there's one place to add it.

### Talking to it

```rust
    pub fn get(&self, path: &str) -> Call<'_> {
        self.call(Method::GET, path)
    }
```

(and `post`, `patch` and `delete`.) A `Call` builds one request, a step at a time:

```rust
impl Call<'_> {
    pub fn json(mut self, body: Value) -> Self {
        self.request = self.request.header(header::CONTENT_TYPE, "application/json");
        self.body = Body::from(body.to_string());
        self
    }

    pub fn bearer(mut self, token: &str) -> Self {
        self.request = self.request.header(header::AUTHORIZATION, format!("Bearer {token}"));
        self
    }
```

```rust
    /// Sends it through the whole app: every layer, every extractor, no network.
    pub async fn send(self) -> Reply {
        let response = self.app.router.clone().oneshot(self.request.body(self.body).unwrap()).await.unwrap();
        let status = response.status();
        let headers = response.headers().clone();
        let bytes = to_bytes(response.into_body(), usize::MAX).await.unwrap();
        let body = serde_json::from_slice(&bytes).unwrap_or(Value::Null);
        Reply { status, headers, body }
    }
}
```

1. **Each method takes `mut self` and returns `Self`**: the **builder** pattern. `app.post("/v2/orders").bearer(&ada).json(...).send()` reads like a sentence.
2. **`Call<'_>`** holds a borrowed `&TestApp`; `'_` lets Rust work out how long.
3. **`self.app.router.clone().oneshot(...)`**: `oneshot` uses the router up, and cloning a `Router` is cheap (its routes are shared), so each call gets its own.
4. **`json!({...})`** from serde_json writes JSON inline in Rust, which makes tests read like the requests they send.

And the reply, with the check every error test needs:

```rust
    /// Checks this is a problem response with this status and code, the way Errors 1 promised.
    #[track_caller]
    pub fn assert_problem(&self, status: StatusCode, code: &str) {
        assert_eq!(self.status, status, "status, for {}", self.body);
        assert_eq!(self.headers[header::CONTENT_TYPE], "application/problem+json");
        assert_eq!(self.code(), code, "code, for {}", self.body);
        assert!(self.body["requestId"].as_str().is_some_and(|id| !id.is_empty()), "every problem has a request id");
    }
```

One line in a test now checks the status, the content type, the error code *and* that a request id is there. Every refusal in the app is held to [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors 1]]' shape. **`#[track_caller]`** makes a failure report the line in the *test* that called `assert_problem`, not a line inside the helper, so you see which check failed.

Two more helpers set up the world:

```rust
    /// Signs up, sets the role straight in the database, and logs in. Returns an access token.
    pub async fn user(&self, email: &str, role: &str) -> String {
        let made = self.post("/v2/auth/signup").json(json!({"email": email, "name": "Test", "password": PASSWORD})).send().await;
        assert_eq!(made.status, StatusCode::CREATED, "signing up {email}: {}", made.body);
        sqlx::query!("UPDATE users SET role = $2 WHERE email = $1", email, role).execute(&self.pool).await.unwrap();
        let login = self.post("/v2/auth/login").json(json!({"email": email, "password": PASSWORD})).send().await;
        login.body["data"]["accessToken"].as_str().unwrap().to_owned()
    }
```

`user` signs up *through the API* (so sign-up is tested on every run), but sets the role straight in the database, the same way the first admin is made in real life. `dish` inserts a dish with SQL, because how a dish was made isn't what most tests are about.

**Set up through the database, check through the API.** Setting up with SQL is fast and exact. Checking through the API means the test sees what a client sees.

## Seeing one TestApp for every test
<!-- bite: 703ed15b-b314-4117-a3f1-c46638989ffd -->

`TestApp::new(pool)` builds the real `AppState` once — clock stopped at noon in Lagos for the shop-hours rule, the real clock for token expiry, the login limit raised by default — and `oneshot` sends requests through the whole router with no network and no port. `assert_problem` then checks a refusal's status, content type, error code and request id in one line.

![TestApp builds the real AppState on the test's own database with the clock stopped at noon in Lagos (tokens still signed with the real clock), sends requests through the whole router with oneshot and no port, and checks problem responses in one line with assert_problem](../../../images/ax-test-app.svg)

## The Rust in this lesson
<!-- bite: 6debdcb4-2122-4722-adea-f3ada55548a1 -->

1. **`#[test]`, `#[tokio::test]` and `#[sqlx::test]`**, and **`cargo test name`** / **`cargo test --test permissions`** to run one file.
2. **The `tests/` folder**: each file a separate crate using only the public API; **`tests/common/mod.rs`** for shared code, with `mod common;`.
3. **The builder pattern**: methods taking `mut self` and returning `Self`.
4. **A struct borrowing another, `Call<'a>`**, written `Call<'_>` where Rust can work it out.
5. **`Router::clone().oneshot(...)`**: send a request through the whole app with no network.
6. **`serde_json::json!`** and indexing a `Value`, `body["data"]["email"]`.
7. **`#[track_caller]`**: report a failure at the caller's line.

(`[dev-dependencies]` was installed above; `Default` settings spread and `join_all` are [[backend/frameworks/axum/04-who-can-do-what/040-testing-2|Testing 2]]'s list.)

## Your project so far
<!-- bite: 618a674c-e4ef-4271-bb33-ce7af1c3fefd -->

```text
mama-put/
├── Cargo.toml             ← [dev-dependencies] futures
└── tests/
    └── common/
        └── mod.rs         ← TestApp (real AppState, fixed clock, Settings), Call, Reply, assert_problem, user, dish
```

Only the new or changed files are shown. The test files themselves are [[backend/frameworks/axum/04-who-can-do-what/040-testing-2|Testing 2]]'s tree.

## Common mistakes
<!-- bite: cef76183-b0e8-4456-bd3a-dfe7c3263907 -->

1. **Only unit tests.** Every piece works, and the route forgot its `Can<...>`. Test promises through the routes.
2. **Only whole-app tests.** A table of 40 edge cases for `camel_case` is clearer, and faster, as a unit test.
3. **Building `AppState` by hand in every test.** Twelve fields, copied, drifting. One `TestApp`.
4. **Setting up through the API when it isn't the point.** Slow, and a sign-up bug fails every test at once. Set up with SQL; check with the API.

(Shared databases, the real clock and tests never seen to fail are [[backend/frameworks/axum/04-who-can-do-what/040-testing-2|Testing 2]]'s.)

## Check your understanding
<!-- bite: 7fbf5302-b723-4d06-bff3-a30f8010a769 -->

Try each one before you open the answer. (The permission-table, race and mutation questions are [[backend/frameworks/axum/04-who-can-do-what/040-testing-2|Testing 2]]'s quiz now.)

1. <!-- q: open id="40bceaa9" -->
   What is each level of test (unit, service on a database, whole app) best at, and why can Mama Put lean on whole-app tests more than the usual pyramid suggests?

   <details><summary>Answer</summary>

   Unit tests are best at exact and edge cases of one piece, fast; service tests at the rules and the SQL together; whole-app tests at what clients actually see, through every layer. Mama Put can lean on whole-app tests because `oneshot` needs no network and `#[sqlx::test]` makes a database in milliseconds, so they're cheap.

   </details>

2. <!-- q: open id="a766de20" -->
   What's different about a test in `tests/` compared with one in `src/`?

   <details><summary>Answer</summary>

   A test in `tests/` is compiled as a separate crate and can only use what `lib.rs` makes public, like `main.rs`. A test in `src/` is a child module and can see private items. So `tests/` proves things through the public front door.

   </details>

3. <!-- q: open id="c2334d56" -->
   Why does `TestApp` stop the clock at noon in Lagos, but sign tokens with the real clock?

   <details><summary>Answer</summary>

   The clock is stopped so the shop-hours rule gives the same answer whenever the tests run; a test about the time must choose the time. Tokens use the real clock because jsonwebtoken checks expiry against the computer's real time, and a token signed at a stopped time in the past would already be expired.

   </details>

4. <!-- q: open id="f3baed4c" -->
   What does `assert_problem` check, and what does `#[track_caller]` change about a failure?

   <details><summary>Answer</summary>

   The status, the `application/problem+json` content type, the error code, and that a request id is present: [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors 1]]' whole promise about errors, in one line. `#[track_caller]` makes a failure report the line in the test that called it, not a line inside the helper.

   </details>

5. <!-- q: open id="60240b02" -->
   Why set up dishes and roles with SQL, but check results through the API?

   <details><summary>Answer</summary>

   Setting up with SQL is fast, exact, and doesn't depend on other routes working, so a bug in one route doesn't fail every test. Checking through the API means the test sees exactly what a client sees.

   </details>

6. <!-- q: mcq id="96105e69" -->
   A whole-app test here sends a request to the router. What network does it need?

   - [ ] A free port, so the test server can listen
   - [x] None: `oneshot` runs the router as a service, in the same process
   - [ ] A real phone's network path, through `curl`

   <details><summary>Answer</summary>

   None. A `Router` is a Tower service, so `oneshot` sends the request through every layer and returns the response with no network and no port — which is also why these tests run in milliseconds.

   </details>

## Practice
<!-- bite: 0a50a920-02bc-4dd7-8cef-223890576272 -->

1. Move [[backend/frameworks/axum/03-designing-the-api-properly/029-api-docs-2|API Docs 2]]' docs test into `tests/`, using `TestApp`, and delete its hand-built `AppState`.
2. Write a whole-app test that sends `GET /v2/menu` through `TestApp` and checks a 200 status and the dish you set up with SQL.

**Done when** every whole-app test starts from one `TestApp` with a stopped clock and its own database, requests go through the whole router with `oneshot`, refusals are checked with `assert_problem`, setup is SQL and checking is through the API, and `cargo test` passes.

## Before moving on
<!-- bite: 3618e7db-8b95-4d20-86b2-de1a8545c805 -->

The harness exists: one place builds the real app, the clock is the test's to choose, and a refusal is one line to check. But a harness proves nothing by itself. Now the promises themselves — sign-in answers that hide whether an account exists, every role on every protected route, ten customers on the last plate — get checked through the routes, and at least one test gets watched failing on purpose.

**Next:** [[backend/frameworks/axum/04-who-can-do-what/040-testing-2|Testing 2]]. Permissions, contracts and a real database.

## Related
<!-- bite: 085aa68b-3b2d-4865-ba25-e17b557de846 -->

- [[backend/frameworks/axum/04-who-can-do-what/038-idempotency-2|Previous: Idempotency 2]]
- [[backend/frameworks/axum/04-who-can-do-what/040-testing-2|Next: Testing 2]]
- [[backend/frameworks/net-http/04-who-can-do-what/035-testing-1|The same lesson in net/http]] — `httptest`, a fake store, and integration tests on a real database
- [[backend/15-testing-and-hardening/index|Practices]] — testing, and other habits of working software
- [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]] — why the clock could be stopped at all

## About this lesson
<!-- bite: 14276aff-c42e-44fe-8316-a5986919f129 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What a whole-app test is" bite, picture, tagged quiz split from part 2, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Intermediate → Advanced. Part 1 of 2 on testing, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, sqlx 0.9 and futures 0.3. Covers what unit, service and whole-app tests are each best at and why `oneshot` and `#[sqlx::test]` make whole-app tests cheap, what `cargo test` gives and how `tests/` differs from `src/`, the `tests/common/mod.rs` harness with a `TestApp` building the real `AppState` with a stopped clock and adjustable `Settings`, a builder for requests, `assert_problem` with `#[track_caller]`, and setting up with SQL while checking through the API.
- **Written:** split from the old lesson *Testing* on 2026-12-10 into 2 parts; this is part 1. Brought to the standard on 2026-12-12.
