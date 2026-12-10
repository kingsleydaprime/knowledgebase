---
id: ed27dceb-7ace-4dd7-8794-516a31691f60
---

# Authentication 3: The Current User and the Routes

**This lesson carries on from [[backend/frameworks/axum/04-who-can-do-what/025-authentication-2|Authentication 2: Access and Refresh Tokens]].**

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
3. **A missing or bad token is a 401** with lesson 7's problem shape, code `unauthenticated`.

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

That difference goes where lesson 10 put the others: in the version's trait. A new file, `src/version.rs`, holds what every version says about itself. `V1` and `V2` move here, with the prefix, and `MenuVersion` and `OrderVersion` both build on it (`pub trait MenuVersion: ApiVersion`):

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

## The Rust in this lesson
<!-- bite: ff370840-47af-4da5-8400-3bfcedb22500 -->

1. **`tokio::task::spawn_blocking(move || ...)`**: run slow, blocking work on Tokio's blocking threads, and `.await` the result.
2. **`std::sync::LazyLock`**: a value made once, the first time it's used.
3. **`Option::is_ok_and` on a `Result`**: `true` if it's `Ok` and the value passes a test.
4. **An extractor that reads state, with `Keys: FromRef<S>` and `Keys::from_ref(state)`**.
5. **`str::strip_prefix("Bearer ")`**: the rest of the text if it starts with that, else `None`.
6. **`std::convert::Infallible`**: a type with no values, for "can't fail".
7. **An associated type that's an extractor, `type Customer: Customer + Send`**, and the bound **`V::Customer: FromRequestParts<S>`** in the router.
8. **Supertraits across files, `pub trait MenuVersion: ApiVersion`**.
9. **`[0u8; 32]`**: an array of 32 zero bytes, filled in place by `getrandom::fill(&mut bytes)`.
10. **Raw byte strings, `br#"..."#`**.
11. **`#[validate(email(...))]`**, and two validators on one field.
12. **`jsonwebtoken`'s `encode`, `decode` and `Validation`**, with the algorithm pinned.

## Your project so far
<!-- bite: f1764d9c-d00b-4637-8ab7-37651c507e33 -->

```text
mama-put/
├── .env                   ← + JWT_SECRET
├── Cargo.toml             ← + argon2, jsonwebtoken (rust_crypto), sha2, hex, getrandom
├── migrations/
│   └── 0005_users_and_tokens.sql   ← users, refresh_tokens, orders.customer_id
└── src/
    ├── main.rs            ← Keys::from_env, AuthService
    ├── lib.rs             ← + pub mod auth, version; AppState.auth and .keys; auth routes in v2
    ├── version.rs         ← ApiVersion (PREFIX, Customer), V1, V2, Customer, Anyone
    ├── db.rs              ← + is_unique_violation
    ├── docs.rs            ← + bearer scheme, five auth routes; the test checks 14
    ├── auth/
    │   ├── mod.rs
    │   ├── model.rs       ← Role, Identity, User
    │   ├── password.rs    ← hash and verify with argon2id on spawn_blocking; DUMMY_HASH; 2 tests
    │   ├── tokens.rs      ← Keys (HS256 pinned), access tokens, refresh tokens and their hash; 4 tests
    │   ├── store.rs       ← PgAuthStore: users, use_refresh in one guarded UPDATE, revoke_all
    │   ├── service.rs     ← AuthError, AuthService: sign up, log in, rotating refresh with reuse detection; 2 tests
    │   ├── extract.rs     ← AuthUser
    │   └── handlers.rs    ← /auth/signup, login, refresh, logout, me
    ├── menu/versions.rs   ← MenuVersion: ApiVersion
    └── orders/
        ├── versions.rs    ← OrderVersion: ApiVersion
        ├── handlers.rs    ← place takes V::Customer
        └── ...            ← customer_id through service and store
```

## Common mistakes
<!-- bite: 51bbd056-e597-48ab-93b6-e335145af03f -->

1. **Storing passwords, or hashing them with SHA-256.** Use a slow password hash: argon2id.
2. **Hashing on an async thread.** One login stalls a worker for tens of milliseconds. `spawn_blocking`.
3. **Different answers, or different timings, for "no such email" and "wrong password".** You've built an account finder.
4. **Trusting the JWT header's algorithm.** Pin it, so `"alg": "none"` is refused.
5. **Secrets in JWT claims.** Anyone can read them. Only ids and roles.
6. **Long-lived access tokens.** They can't be cancelled. Keep them short and refresh.
7. **Refresh tokens that work more than once.** A stolen one works forever. Rotate, and treat a reused one as theft.
8. **Storing refresh tokens as they are.** Store their hash, like passwords.
9. **A middleware that "attaches the user" and handlers that might forget to look.** Make the user an extractor; then there's nothing to forget.
10. **Requiring a login on a frozen version.** It's a breaking change. v1 stays open until its sunset.

## Check your understanding
<!-- bite: a8aa2a60-5781-4fd4-bc12-7e9eefcfef12 -->

1. Why argon2id and not SHA-256 for passwords, and why is SHA-256 fine for refresh tokens?
2. What would go wrong if `hash` ran argon2 directly in the `async fn`, without `spawn_blocking`?
3. Why does logging in with an unknown email still check a hash?
4. Anyone can read a JWT's claims. What stops a customer changing `"role":"customer"` to `"admin"`?
5. Why 15 minutes for access tokens, and what makes that bearable for the customer?
6. A refresh token comes back that was already used. Why end every session for that account, not just refuse that token?
7. Why can't a handler that takes `AuthUser` run for someone who isn't logged in?
8. How do v1 and v2 differ on placing orders, and where in the code does the difference live?

<details>
<summary>Answers, after your attempt</summary>

1. Passwords come from a small space of likely guesses, so a fast hash lets an attacker try billions a second; argon2id is slow and memory-hungry on purpose, and salted. A refresh token is 256 random bits, which can't be guessed however fast the hash is, so a fast hash only has to stop a leaked table being used directly.
2. Hashing is tens of milliseconds of solid CPU work. In an `async fn`, it holds one of Tokio's worker threads (one per core) the whole time, so a few logins at once would stop the server answering anything else.
3. So a missing account takes as long as a wrong password. If it answered instantly, timing the answers would tell an attacker which emails have accounts.
4. The signature. It's made from the header and claims with `JWT_SECRET`; change the claims and the signature no longer matches, and `check_access` refuses it. Only someone with the secret can make a valid token.
5. Because an access token can't be cancelled, a stolen one should stop working soon. The refresh token makes it bearable: the app swaps it for a new pair without asking the customer to log in.
6. Because a used token coming back means someone has a copy, and we can't tell whether the request is from Ada or the thief. Ending every session is the only way to be sure the thief is out; Ada just logs in again.
7. Because Axum runs the extractor before the handler. If there's no valid token, `AuthUser::from_request_parts` returns a 401 and the handler is never called; and inside the handler, the user only exists as the `AuthUser` argument.
8. v1 lets anyone order, with no customer; v2 needs a login. The difference is the `Customer` associated type in `ApiVersion`: `Anyone` for `V1`, `AuthUser` for `V2`. The `place` handler takes `V::Customer`, so each version's copy extracts its own.

</details>

## Practice
<!-- bite: 89bd8040-523a-4fe9-b601-b6535d2a69ef -->

1. Add `PATCH /v2/auth/me` to change your name, and `POST /v2/auth/change-password`, which needs the current password and revokes every refresh token afterwards, so other phones are logged out.
2. Make the 401 responses carry `WWW-Authenticate: Bearer`, which the HTTP standard asks for. Where would that header be added, given lesson 7's `write_problems`?
3. Delete expired and used refresh tokens older than 30 days: a SQL statement, and where you'd run it (lesson 18 has the answer).
4. Write a `#[sqlx::test]` that places a v2 order through the whole app with `oneshot`, with and without a token.
5. Time `POST /v2/auth/login` for an email that exists with the wrong password, and for one that doesn't. Are they within a few milliseconds of each other?

**Done when** passwords are stored only as argon2id hashes made on blocking threads, sign-up, log-in, refresh and log-out work, access tokens expire after 15 minutes and can't be forged, a reused refresh token ends every session, `GET /v2/auth/me` needs a token, v2 orders need a login and belong to the customer while v1 orders don't, and `cargo test` passes.

## Before moving on
<!-- bite: 3a0550a9-8d62-4cc3-8a23-b68d555a2990 -->

Mama Put knows who's calling now. Passwords are hashed the way the people who study attacks recommend, tokens are short and can't be forged, a stolen refresh token gives itself away, and "this needs a login" is a type, so it can't be forgotten.

But knowing *who* someone is doesn't say what they *may do*. Ada is logged in, so she can call `GET /v2/orders/7`, which is Bayo's order. And the kitchen still shares one staff key. Next lesson: authorization, with roles, a policy written down in one place, and permissions as extractors too.

## Related
<!-- bite: 04c206fd-b455-47f8-b6f8-5b1fd5a2f616 -->

- [[backend/frameworks/axum/04-who-can-do-what/027-authorization-1|Next: Authorization]]
- [[backend/frameworks/net-http/04-who-can-do-what/024-authentication-1|The same lesson in net/http]] — argon2 by hand, golang-jwt, and a user in the context
- [[backend/07-auth/index|Authentication and Authorization]] — the ideas, across languages
- [[backend/frameworks/axum/08-production/079-async-pitfalls-in-production|Async Pitfalls]] — why slow work goes on `spawn_blocking`

## About this lesson
<!-- bite: 643dc479-badb-4c39-b0a5-d447e4c402ad -->

**Level:** Advanced. Lesson 12 of the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, argon2 0.6, jsonwebtoken 12 and sqlx 0.9. Covers argon2id with OWASP's settings as PHC strings, hashing on `spawn_blocking`, equal timing for unknown accounts with a dummy hash, sessions versus tokens, HS256 JWTs with the algorithm pinned and required claims, why claims are readable but not changeable, random refresh tokens stored as SHA-256 hashes, rotation with reuse detection that revokes every session, a single guarded `UPDATE` for using a token, a store without a trait and why, an `AuthUser` extractor reading `Keys` from state, an `ApiVersion` trait whose `Customer` associated type makes v2 orders need a login while v1's don't, `Infallible`, and documenting bearer security.

Split from the old lesson *Authentication* on 2026-12-10 into 3 parts, without re-checking the content; this is part 3. Earlier parts: [[backend/frameworks/axum/04-who-can-do-what/024-authentication-1|Authentication 1: Passwords, Sessions and Tokens]], [[backend/frameworks/axum/04-who-can-do-what/025-authentication-2|Authentication 2: Access and Refresh Tokens]].
