---
id: ed27dceb-7ace-4dd7-8794-516a31691f60
---

# Authentication 3: The Current User and the Routes

[[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2]] can sign Ada in and refresh her tokens, in tests. But no request can reach that service, and still anyone can place a v2 order. How does a handler come to *know* who is calling — in a way that cannot be forgotten on one route out of twelve?

## Before you start
<!-- bite: 10fb9d58-6b7d-4e19-835c-8516acc9e683 -->

You should have:

1. Finished [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2]], so `Keys`, `PgAuthStore` and `AuthService` sign up, log in and rotate refresh tokens, and `cargo test` passes.

After this lesson you will be able to:

1. Write an `AuthUser` extractor that refuses with a 401 before the handler runs, and needs no database trip.
2. Serve the five auth routes in v2, and read the current user in a handler.
3. Make "v2 needs a login to order" a type — `AuthUser` for v2, the never-refusing `Anyone` for v1 — through the version trait's `Customer`.

## What an extractor that logs you in is
<!-- bite: 8ff6745e-5301-4a3d-8b31-04b9a08811fc -->

**An extractor that logs you in is a type a handler asks for by name in its arguments, which Axum fills in by checking the request's access token first — and if there is no valid token, the handler is never called at all.** There is no "attach the user and hope every handler looks". Asking for the user and getting one are the same event.

This is part 3 of 3 on authentication. Here the check becomes the `AuthUser` extractor, the auth routes go live, and the version trait learns who may order.

## Where we stopped
<!-- bite: f5f44825-16aa-4ed3-9819-faa73284c58c -->

Sign-up, log-in and refresh all work — in `#[sqlx::test]`s. Over HTTP there is still nothing: no `/auth` routes, no token checked anywhere, and `place` takes no customer at all, so v2 orders belong to nobody.

## Terms used in this lesson
<!-- bite: e68e6e75-87d5-408d-afb1-32422cbaeacb -->

1. **`AuthUser`**: This is a logged-in user, as an extractor. A handler that takes one can't run for anyone else: without a valid `Authorization: Bearer <token>`, the request is refused before the handler starts.
2. **`Anyone`**: This is v1's customer: an extractor that never refuses, so v1 keeps taking orders from anybody, logged in or not.
3. **`Customer`**: This is the associated type in `ApiVersion` that says who may place an order for that version — `AuthUser` for v2, `Anyone` for v1.
4. **`Infallible`**: This is the standard library's type for "this can't happen": an enum with no variants, so no value of it can exist. As an extractor's rejection type, it says `Anyone` always succeeds.

## Step 7: the user, as an extractor
<!-- bite: 58935cbf-18f4-43fb-8644-1c43613497de -->

Here's the promise from the [[backend/frameworks/axum/index|Axum index]], kept. `src/auth/extract.rs`:

```rust
/// A logged-in user. A handler that takes one can't run for anyone else:
/// without a valid `Authorization: Bearer <token>`, the request is refused before the handler starts.
#[derive(Clone, Copy, Debug)]
pub struct AuthUser(pub Identity);

impl<S> FromRequestParts<S> for AuthUser
where
    S: Send + Sync,
    Keys: FromRef<S>,
{
    type Rejection = ApiError;

    async fn from_request_parts(parts: &mut Parts, state: &S) -> Result<Self, Self::Rejection> {
        let token = parts
            .headers
            .get(header::AUTHORIZATION)
            .and_then(|v| v.to_str().ok())
            .and_then(|v| v.strip_prefix("Bearer "))
            .ok_or_else(|| unauthenticated("Send an access token: `Authorization: Bearer <token>`."))?;
        let identity = Keys::from_ref(state)
            .check_access(token)
            .ok_or_else(|| unauthenticated("That access token isn't valid, or it has expired. Refresh it."))?;
        Ok(AuthUser(identity))
    }
}
```

1. **`Keys: FromRef<S>`**: the extractor finds the signing key in the app state, the way `State<MenuService>` finds the menu. `AppState` gets two fields, `auth: AuthService` and `keys: Keys`, and `#[derive(FromRef)]` does the rest.
2. **No database trip.** The token is checked with the key alone. That's the whole point of a JWT.
3. **A missing or bad token is a 401** with [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors 1]]'s problem shape, code `unauthenticated`.

Now compare two ways of writing a handler that needs a user. In many frameworks, a middleware puts the user in the request, and the handler fetches it: `let user = req.user()`. Forget the middleware on one route, and `user` is empty, or the check is skipped. With an extractor:

```rust
async fn me(State(auth): State<AuthService>, AuthUser(who): AuthUser) -> Result<Data<UserV2>, ApiError> {
    Ok(Data(auth.me(who).await?.into()))
}
```

`who` exists only if the token was valid. There is no way into the function's body without it. Authorization bugs, "this endpoint forgot the check", are one of the most common causes of real breaches. Here, forgetting the check means not writing `AuthUser` in the arguments, and then there's no `who` to use, so the code that needs it doesn't compile.

## Step 8: the routes, and v2 needs a login to order
<!-- bite: a162a6ba-b034-4fe9-b7aa-3fcd9bd18ef2 -->

`src/auth/handlers.rs` serves five routes, v2 only (accounts are new; there's no v1 of them):

```rust
pub fn router<S>() -> Router<S>
where
    S: Clone + Send + Sync + 'static,
    AuthService: FromRef<S>,
    Keys: FromRef<S>,
{
    Router::new()
        .route("/auth/signup", post(sign_up))
        .route("/auth/login", post(log_in))
        .route("/auth/refresh", post(refresh))
        .route("/auth/logout", post(log_out))
        .route("/auth/me", get(me))
}
```

merged into the v2 router in `app` with `.merge(auth::router())`. The wire types are the usual: `SignUp` with `#[validate(email(...))]` and a password of 12 to 128 characters (long beats clever, and 128 caps how much we'll hash), `LogIn`, `RefreshToken`, and `TokensV2` going out:

```rust
#[derive(Serialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct TokensV2 {
    access_token: String,
    refresh_token: String,
    token_type: &'static str,
    /// Seconds until the access token stops working.
    expires_in: i64,
}
```

### Who may order: a type per version

Placing an order is where v1 and v2 differ. Requiring a login in v1 would be a **breaking change**: every v1 app in customers' pockets would stop being able to order, and v1 is frozen until its sunset. So v1 keeps taking orders from anyone, with no customer, and v2 needs a login.

That difference goes where [[backend/frameworks/axum/03-designing-the-api-properly/025-versioning-2|Versioning 2]] put the others: in the version's trait. A new file, `src/version.rs`, holds what every version says about itself. `V1` and `V2` move here, with the prefix, and `MenuVersion` and `OrderVersion` both build on it (`pub trait MenuVersion: ApiVersion`):

```rust
/// What every API version says about itself. `MenuVersion` and `OrderVersion` build on it.
pub trait ApiVersion: Send + Sync + 'static {
    /// Where this version's routes live: `/v1` or `/v2`.
    const PREFIX: &'static str;
    /// Who may place an order: anyone at all (v1), or a logged-in customer (v2).
    /// It's an extractor, so a v2 order can't be placed without a login: the handler never runs.
    type Customer: Customer + Send;
}

/// The person placing an order, if we know who they are.
pub trait Customer {
    fn customer_id(&self) -> Option<i64>;
}

impl ApiVersion for V1 {
    const PREFIX: &'static str = "/v1";
    type Customer = Anyone;
}

impl ApiVersion for V2 {
    const PREFIX: &'static str = "/v2";
    type Customer = AuthUser;
}
```

`Anyone` is an extractor that never refuses:

```rust
/// v1's customer: nobody in particular. Never refuses.
pub struct Anyone;

impl<S: Send + Sync> FromRequestParts<S> for Anyone {
    type Rejection = Infallible;

    async fn from_request_parts(_: &mut Parts, _: &S) -> Result<Self, Self::Rejection> {
        Ok(Anyone)
    }
}
```

**`Infallible`** is the standard library's type for "this can't happen": an enum with no variants, so no value of it can exist. As a rejection, it says, in the type, that `Anyone` always succeeds.

And `place` asks for the version's customer:

```rust
async fn place<V: OrderVersion>(
    State(orders): State<OrderService>,
    customer: V::Customer,
    ValidatedJson(new): ValidatedJson<NewOrder>,
) -> Result<impl IntoResponse, ApiError> {
    let order = orders.place(new, customer.customer_id()).await?;
```

with one more line in the orders router's `where`, `V::Customer: FromRequestParts<S>`, promising Axum that whatever the version's customer type is, it can be extracted. For `place::<V2>`, `customer` is an `AuthUser`: no token, no order, and the handler never runs. For `place::<V1>`, it's `Anyone`. Same handler, and the rule is in the types.

The service and store pass `customer_id` through to the `INSERT`, and `Order` gains `customer_id: Option<i64>`. In docs.rs, a `bearer` security scheme joins `staff_key` (`HttpBuilder::new().scheme(HttpAuthScheme::Bearer).bearer_format("JWT")`), `place_order` gains `security(("bearer" = []))` and a 401, and the five auth routes are described, so the docs test now checks 14 operations.

### Wiring

In `main`:

```rust
    let keys = Keys::from_env()?;
```

```rust
    let auth = AuthService::new(PgAuthStore::new(pool), keys.clone(), Clock::system());
```

and `auth` and `keys` go into `AppState`.

## Trying it
<!-- bite: 5f002fd6-5377-4fa2-a7c7-8bf4036fe6af -->

From a run of this lesson's code:

```bash
curl -s -X POST localhost:8080/v2/auth/signup -H 'content-type: application/json' \
  -d '{"email":"ada@example.com","name":"Ada","password":"short"}'
# 400 ..."errors":[{"field":"password","message":"must be 12 to 128 characters"}]

curl -s -X POST localhost:8080/v2/auth/signup -H 'content-type: application/json' \
  -d '{"email":"ada@example.com","name":"Ada","password":"correct horse battery"}'
# 201 {"data":{"id":1,"email":"ada@example.com","name":"Ada","role":"customer"}}

curl -s -X POST localhost:8080/v2/auth/login -H 'content-type: application/json' \
  -d '{"email":"Ada@Example.com","password":"correct horse battery"}'
# {"data":{"accessToken":"eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIiwicm9sZSI6ImN1c3RvbWVyIi...",
#          "refreshToken":"oyllwT9jFEGby3GCWaZQ497CB4IpSFCsnUm8bUaX_LE","tokenType":"Bearer","expiresIn":900}}
```

(`Ada@Example.com` worked: same account, any capitals.) With the access token:

```bash
curl -s localhost:8080/v2/auth/me -H "authorization: Bearer $ACCESS"
# {"data":{"id":1,"email":"ada@example.com","name":"Ada","role":"customer"}}

curl -s -X POST localhost:8080/v2/orders -H 'content-type: application/json' -d '{"dishId":2,"quantity":1}'
# 401 {"type":".../problems/unauthenticated","title":"Log in first",...}

curl -s -X POST localhost:8080/v2/orders -H 'content-type: application/json' -H "authorization: Bearer $ACCESS" \
  -d '{"dishId":2,"quantity":1}'
# 201 {"data":{"id":6,"dishId":2,"quantity":1,"total":{"amount":120000,"currency":"NGN"},"status":"pending"}}

curl -s -X POST localhost:8080/v1/orders -H 'content-type: application/json' -d '{"dishId":2,"quantity":1}'
# 201 {"data":{"id":7,...}}      ← v1 still lets anyone order
```

and in the database, order 6 has `customer_id` 1, and order 7 has none. Then the theft:

```bash
curl -s -X POST localhost:8080/v2/auth/refresh -H 'content-type: application/json' -d "{\"refreshToken\":\"$REFRESH\"}"
# 200, a new pair
curl -s -X POST localhost:8080/v2/auth/refresh -H 'content-type: application/json' -d "{\"refreshToken\":\"$REFRESH\"}"
# 401 {"code":"refresh-reused","detail":"that refresh token was already used, so every session for this account has been ended; log in again",...}
```

```text
WARN request{method=POST path="/v2/auth/refresh" ...}: mama_put::auth::service: a used refresh token came back; revoking every session user_id=1
```

`cargo test` runs 20 now: the password, token and service tests are new.

## Seeing the extractor refuse first
<!-- bite: b3c647fa-920a-4005-83cf-38c410dfd006 -->

No token on a v2 order, and the handler never wakes up. With one, the order belongs to Ada. On v1, the same handler takes `Anyone` and lets the order through with no customer at all.

![The AuthUser extractor runs before the handler: no valid Bearer token is a 401 and the handler never runs, while the version Customer type makes that same handler take AuthUser for v2 and the never-refusing Anyone for v1)](../../../images/ax-auth-extractor.svg)

## The Rust in this lesson
<!-- bite: ff370840-47af-4da5-8400-3bfcedb22500 -->

1. **An extractor that reads state, with `Keys: FromRef<S>` and `Keys::from_ref(state)`**.
2. **`str::strip_prefix("Bearer ")`**: the rest of the text if it starts with that, else `None`.
3. **`std::convert::Infallible`**: a type with no values, for "can't fail".
4. **An associated type that's an extractor, `type Customer: Customer + Send`**, and the bound **`V::Customer: FromRequestParts<S>`** in the router.
5. **Supertraits across files, `pub trait MenuVersion: ApiVersion`**.
6. **`#[validate(email(...))]`**, and two validators on one field.

(`spawn_blocking`, `LazyLock` and PHC strings are [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1]]'s list; `jsonwebtoken`'s `encode`/`decode`/`Validation`, `[0u8; 32]` and raw byte strings are [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2]]'s.)

## Your project so far
<!-- bite: f1764d9c-d00b-4637-8ab7-37651c507e33 -->

```text
mama-put/
└── src/
    ├── main.rs            ← Keys::from_env, AuthService
    ├── lib.rs             ← + pub mod auth, version; AppState.auth and .keys; auth routes in v2
    ├── version.rs         ← ApiVersion (PREFIX, Customer), V1, V2, Customer, Anyone
    ├── docs.rs            ← + bearer scheme, five auth routes; the test checks 14
    ├── auth/
    │   ├── extract.rs     ← AuthUser
    │   └── handlers.rs    ← /auth/signup, login, refresh, logout, me
    ├── menu/versions.rs   ← MenuVersion: ApiVersion
    └── orders/
        ├── versions.rs    ← OrderVersion: ApiVersion
        ├── handlers.rs    ← place takes V::Customer
        └── ...            ← customer_id through service and store
```

Only the new or changed files are shown. Passwords, tables and models are [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1]]'s tree; tokens, store and service are [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2]]'s.

## Common mistakes
<!-- bite: 51bbd056-e597-48ab-93b6-e335145af03f -->

1. **A middleware that "attaches the user" and handlers that might forget to look.** Make the user an extractor; then there's nothing to forget.
2. **Requiring a login on a frozen version.** It's a breaking change. v1 stays open until its sunset.
3. **An unbounded password.** The 12-to-128-character rule is the cap as well as the floor: long beats clever, and 128 caps how much one login makes us hash.

(Password storage's mistakes are [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1]]'s; token mistakes are [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2]]'s.)

## Check your understanding
<!-- bite: a8aa2a60-5781-4fd4-bc12-7e9eefcfef12 -->

Try each one before you open the answer. (The password and token questions are [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1]]'s and [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2]]'s quizzes now.)

1. <!-- q: open id="d9cfde0b" -->
   Why can't a handler that takes `AuthUser` run for someone who isn't logged in?

   <details><summary>Answer</summary>

   Because Axum runs the extractor before the handler. If there's no valid token, `AuthUser::from_request_parts` returns a 401 and the handler is never called; and inside the handler, the user only exists as the `AuthUser` argument.

   </details>

2. <!-- q: mcq id="571275d4" -->
   Someone posts to `POST /v2/orders` with no `Authorization` header. What happens?

   - [ ] The handler runs with no customer, like v1
   - [x] 401, and the handler never runs
   - [ ] 403, because ordering is forbidden for them

   <details><summary>Answer</summary>

   401, and the handler never runs. `place::<V2>` takes `V2::Customer`, which is `AuthUser`; its extractor refuses first, so there is no code path into the handler without a valid token. (v1 is the other copy: `Anyone` never refuses.)

   </details>

3. <!-- q: open id="736419bc" -->
   How do v1 and v2 differ on placing orders, and where in the code does the difference live?

   <details><summary>Answer</summary>

   v1 lets anyone order, with no customer; v2 needs a login. The difference is the `Customer` associated type in `ApiVersion`: `Anyone` for `V1`, `AuthUser` for `V2`. The `place` handler takes `V::Customer`, so each version's copy extracts its own.

   </details>

4. <!-- q: open id="1e61f8c2" -->
   Why does `Anyone`'s rejection type say `Infallible`, and what would break if v1's `Customer` were `AuthUser` too?

   <details><summary>Answer</summary>

   `Infallible` is the type with no values, so as a rejection it says in the type itself that extracting `Anyone` cannot fail. Making v1's `Customer` an `AuthUser` would require a login on the frozen version — a breaking change for every v1 app in customers' pockets, until its sunset.

   </details>

5. <!-- q: open id="7d67c543" -->
   Why does the sign-up password rule say 12 to 128 characters — what is each end doing?

   <details><summary>Answer</summary>

   12 is the floor: long beats clever, and a password nobody can guess is worth more than symbols nobody can remember. 128 is the cap: it bounds how much input one login can make us hash, so a megabyte "password" is refused at validation instead of being fed to argon2id.

   </details>

## Practice
<!-- bite: 89bd8040-523a-4fe9-b601-b6535d2a69ef -->

1. Add `PATCH /v2/auth/me` to change your name, and `POST /v2/auth/change-password`, which needs the current password and revokes every refresh token afterwards, so other phones are logged out.
2. Make the 401 responses carry `WWW-Authenticate: Bearer`, which the HTTP standard asks for. Where would that header be added, given [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors 1]]'s `write_problems`?
3. Write a `#[sqlx::test]` that places a v2 order through the whole app with `oneshot`, with and without a token.

(Deleting old refresh tokens is [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2]]'s practice; timing the dummy-hash trick is [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1]]'s and [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2]]'s.)

**Done when** passwords are stored only as argon2id hashes made on blocking threads, sign-up, log-in, refresh and log-out work, access tokens expire after 15 minutes and can't be forged, a reused refresh token ends every session, `GET /v2/auth/me` needs a token, v2 orders need a login and belong to the customer while v1 orders don't, and `cargo test` passes.

## Before moving on
<!-- bite: 3a0550a9-8d62-4cc3-8a23-b68d555a2990 -->

Mama Put knows who's calling now. Passwords are hashed the way the people who study attacks recommend, tokens are short and can't be forged, a stolen refresh token gives itself away, and "this needs a login" is a type, so it can't be forgotten.

But knowing *who* someone is doesn't say what they *may do*. Ada is logged in, so she can call `GET /v2/orders/7`, which is Bayo's order. And the kitchen still shares one staff key. Next lesson: authorization, with roles, a policy written down in one place, and permissions as extractors too.

**Next:** [[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Authorization 1]]. One policy, checked at the door — and permissions as types, like `AuthUser` but for what you may do.

## Related
<!-- bite: 04c206fd-b455-47f8-b6f8-5b1fd5a2f616 -->

- [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Previous: Authentication 2]]
- [[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Next: Authorization]]
- [[backend/frameworks/net-http/04-who-can-do-what/025-authentication-1|The same lesson in net/http]] — argon2 by hand, golang-jwt, and a user in the context
- [[backend/07-auth/index|Authentication and Authorization]] — the ideas, across languages
- [[backend/frameworks/axum/08-production/084-async-pitfalls-in-production|Async Pitfalls]] — why slow work goes on `spawn_blocking`

## About this lesson
<!-- bite: 643dc479-badb-4c39-b0a5-d447e4c402ad -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What an extractor that logs you in is" bite, Before/Where/Terms front matter it lacked, picture, tagged quiz split from the whole topic, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Advanced. Lesson 31, part 3 of 3 on authentication, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, argon2 0.6, jsonwebtoken 12 and sqlx 0.9. Covers an `AuthUser` extractor reading `Keys` from state with `FromRef` and refusing 401 before the handler runs, the five v2 auth routes and their wire types (password 12 to 128 characters), an `ApiVersion` trait whose `Customer` associated type makes v2 orders need a login while v1's take the never-refusing `Anyone` (`Infallible`), supertraits across files, `customer_id` through the orders service and store, and documenting bearer security so the docs test checks 14 operations.
- **Written:** split from the old lesson *Authentication* on 2026-12-10 into 3 parts; this is part 3. Brought to the standard on 2026-12-12. Earlier parts: [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1: Passwords, Sessions and Tokens]], [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2: Access and Refresh Tokens]].
