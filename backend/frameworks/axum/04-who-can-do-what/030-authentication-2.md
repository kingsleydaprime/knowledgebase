---
id: 9df2f625-3504-483d-a25f-21e22bb3d670
---

# Authentication 2: Access and Refresh Tokens

[[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1]] stored the password safely and wrote the tables. Now Ada logs in — and the server must hand her a proof she can send with every request that is checkable in microseconds, but worthless to a thief within minutes. How is that proof signed, and how does its long-lived half catch the thief who copies it?

## Before you start
<!-- bite: 5d700b84-22ba-4cb2-ac0d-7f791cee92f1 -->

You should have:

1. Finished [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1]], so passwords are argon2id hashes, the `users` and `refresh_tokens` tables exist, and `JWT_SECRET` is in `.env`.

After this lesson you will be able to:

1. Sign and check short-lived JWTs with the algorithm pinned to HS256, and say why anyone can read a token's claims but nobody can change them.
2. Store refresh tokens as hashes, rotate them so each works once, and end every session when a used one comes back.
3. Build the auth store and service — sign-up, log-in and refresh — and say why this store has no trait.

## What signing a token is
<!-- bite: 68185e87-7547-4b37-badd-031ad2b78ace -->

**Signing a token means wrapping facts about Ada — her id, her role, when this stops being true — in a signature only our secret could have made, so any later request presenting it can be believed without a database trip.** That is the access token. Its weakness is built in: it cannot be cancelled, only outlived. So it lives 15 minutes, and a second, stored, cancellable refresh token swaps it for a new pair — once.

This is part 2 of 3 on authentication. Here the tokens are signed and checked, and the store and service behind login and refresh are built. [[backend/frameworks/axum/04-who-can-do-what/031-authentication-3|Authentication 3]] turns the check into the `AuthUser` extractor and serves the five auth routes.

## Where we stopped
<!-- bite: b2106f7b-78fc-4c57-bf75-60177286c381 -->

Password hashing works, the migration is in, and `Role`, `Identity` and `User` describe who is calling. But `JWT_SECRET` is still just a line in `.env`: nothing signs a token, nobody can log in, and there is no service to ask. Steps 5 and 6 change that.

## Terms used in this lesson
<!-- bite: a6ed35e9-c527-473f-bc4f-47b5d6d22f26 -->

1. **Claims**: These are the facts inside a JWT — here `sub` (the user id, as text), `role`, `iat` (issued at) and `exp` (expires at). Anyone can read them; the signature is what stops anyone changing them.
2. **HS256**: This is a JWT signed with one shared secret: whoever holds `JWT_SECRET` can both make tokens and check them.
3. **Refresh-token rotation**: This is swapping a refresh token for a new pair on every use, so each refresh token works exactly once.
4. **Reuse detection**: This is treating a refresh token that comes back after being used as proof a copy exists, and ending every session for that account.

## Step 5: signing and checking access tokens
<!-- bite: c2e28817-c9f8-4639-aed4-48bf81db8123 -->

`src/auth/tokens.rs`:

```rust
/// How long an access token works. Short, because it can't be cancelled.
pub const ACCESS_SECONDS: i64 = 15 * 60;

/// What's inside an access token. Anyone can read it (it's only signed, not secret); nobody can change it.
#[derive(Debug, Serialize, Deserialize)]
struct Claims {
    /// The user's id, as text: JWT's "subject".
    sub: String,
    role: Role,
    iat: i64,
    exp: i64,
}

/// The secret that signs access tokens. Cheap to clone; never printed.
#[derive(Clone)]
pub struct Keys(Arc<KeysInner>);

struct KeysInner {
    encoding: EncodingKey,
    decoding: DecodingKey,
    validation: Validation,
}

impl Keys {
    pub fn new(secret: &[u8]) -> Result<Self, jsonwebtoken::errors::Error> {
        // Only HS256 is accepted. A token that says it uses another algorithm (or "none") is refused.
        let mut validation = Validation::new(Algorithm::HS256);
        validation.set_required_spec_claims(&["exp", "sub"]);
        Ok(Keys(Arc::new(KeysInner {
            encoding: EncodingKey::from_secret(secret)?,
            decoding: DecodingKey::from_secret(secret)?,
            validation,
        })))
    }
```

A JWT is three pieces of base64 joined by dots: a header (`{"alg":"HS256"}`), the claims, and a signature over both. **HS256** signs with a shared secret: whoever has `JWT_SECRET` can make tokens and check them.

1. **The claims are readable by anyone.** Paste a token into jwt.io and you'll see `{"sub":"1","role":"customer",...}`. Never put anything secret in a JWT. What the signature gives is that nobody can *change* it.
2. **`Validation::new(Algorithm::HS256)`** pins the algorithm. The classic JWT attack is a token whose header says `"alg": "none"` (no signature at all) or a different algorithm, hoping the server believes the header. Ours only accepts HS256, whatever the token says.
3. **`set_required_spec_claims(&["exp", "sub"])`**: a token without an expiry or a subject is refused. `exp` is checked against the clock automatically (with a minute of leeway for clocks that disagree slightly).
4. **`Keys` wraps an `Arc`**, like `StaffKey`, and has no `Debug`, so it can't be printed into a log.

Issuing and checking:

```rust
    pub fn issue_access(&self, who: Identity, now: Timestamp) -> String {
        let claims = Claims {
            sub: who.user_id.to_string(),
            role: who.role,
            iat: now.as_second(),
            exp: now.as_second() + ACCESS_SECONDS,
        };
        encode(&Header::new(Algorithm::HS256), &claims, &self.0.encoding).expect("signing our own claims works")
    }

    /// The identity in a token, if the signature is ours and it hasn't expired.
    pub fn check_access(&self, token: &str) -> Option<Identity> {
        let data = decode::<Claims>(token, &self.0.decoding, &self.0.validation).ok()?;
        Some(Identity { user_id: data.claims.sub.parse().ok()?, role: data.claims.role })
    }
```

`check_access` returns an `Option` on purpose: a bad signature, an expired token and nonsense are all "no", and the caller shouldn't treat them differently. `from_env` reads `JWT_SECRET` and refuses anything shorter than 32 bytes.

Four tests in the same file make the guarantees concrete:

```rust
    #[test]
    fn a_changed_token_is_refused() {
        let token = keys().issue_access(Identity { user_id: 42, role: Role::Customer }, Timestamp::now());
        // Swap the payload for one that says "admin", keeping the old signature.
        let parts: Vec<&str> = token.split('.').collect();
        let admin = URL_SAFE_NO_PAD.encode(br#"{"sub":"42","role":"admin","iat":0,"exp":9999999999}"#);
        let forged = format!("{}.{}.{}", parts[0], admin, parts[2]);
        assert_eq!(keys().check_access(&forged), None);
    }
```

That's the attack a customer would actually try: make themselves admin. The signature no longer matches the claims, so it's refused. The others check a round trip, an expired token, and a token signed by somebody else's secret. (`br#"..."#` is a raw byte string: bytes, with quotes inside, no escaping.)

### Refresh tokens

```rust
/// A new refresh token: 32 random bytes, as URL-safe text. Only its hash is stored.
pub fn new_refresh_token() -> String {
    let mut bytes = [0u8; 32];
    getrandom::fill(&mut bytes).expect("the operating system gives random bytes");
    URL_SAFE_NO_PAD.encode(bytes)
}

/// What's stored for a refresh token. SHA-256 is enough here: the token is random, so there's nothing to guess.
pub fn hash_refresh_token(token: &str) -> String {
    hex::encode(Sha256::digest(token.as_bytes()))
}
```

Refresh tokens aren't JWTs. They're just 32 random bytes, a number too big to guess, and the server looks them up. Why SHA-256 here, when [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1]] said fast hashes are bad for passwords? Because a password is something a person chose, from a small space of likely guesses. A refresh token is 256 random bits: nobody can guess it, however fast the hash, so the hash only has to stop a leaked table being used directly.

## Step 6: the store and the service
<!-- bite: 155324db-ac28-4fb5-9d68-9b25cf999352 -->

`src/auth/store.rs` has no trait, unlike the menu's and orders' stores:

```rust
/// Users and refresh tokens in PostgreSQL. No trait: there's no second kind of store in sight,
/// and `#[sqlx::test]` tests this one for real. Add the trait the day a second one appears.
#[derive(Clone)]
pub struct PgAuthStore {
    pool: PgPool,
}

/// A user, with the hash only the login check may see.
pub struct UserWithHash {
    pub user: User,
    pub password_hash: String,
}
```

[[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]] put stores behind traits so they could be swapped. [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] then showed tests can use a real database just as well. For a new store with one implementation, a trait would be a promise nobody needs yet. That's a judgement call, and saying it out loud in the code is better than leaving the reader to wonder.

The one query worth slowing down for:

```rust
    /// Marks a refresh token used, if it's still good, and says whose it was. One statement, so two
    /// requests with the same token can't both succeed: the second finds `used_at` already set.
    pub async fn use_refresh(&self, token_hash: &str) -> Result<Option<i64>, StoreError> {
        let user_id = sqlx::query_scalar!(
            "UPDATE refresh_tokens SET used_at = now()
             WHERE token_hash = $1 AND used_at IS NULL AND revoked_at IS NULL AND expires_at > now()
             RETURNING user_id",
            token_hash
        )
        .fetch_optional(&self.pool)
        .await?;
        Ok(user_id)
    }
```

It's [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]'s last plate again: look and take in one guarded statement. And `now() + interval '30 days'` in `add_refresh` lets Postgres do the date maths, so Rust never handles a `timestamptz` (sqlx has no jiff support, [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]).

The rest of the store is `create_user`, `find_by_email` (with `lower(email) = lower($1)`, to match the index), `find`, `add_refresh`, `owner_of_used`, `revoke` and `revoke_all`. `StoreError` gains `is_unique_violation()`, beside [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]'s foreign-key check, for "that email is taken".

### The service

`src/auth/service.rs`:

```rust
#[derive(Debug, thiserror::Error)]
pub enum AuthError {
    #[error("there's already an account with that email")]
    EmailTaken,
    #[error("that email and password don't match an account")]
    InvalidCredentials,
    #[error("that refresh token isn't valid; log in again")]
    InvalidRefresh,
    #[error("that refresh token was already used, so every session for this account has been ended; log in again")]
    RefreshReused,
    #[error("there's no account {0}")]
    NoSuchUser(i64),
    #[error("password hashing failed: {0}")]
    Hashing(String),
    #[error(transparent)]
    Store(#[from] StoreError),
}
```

**`InvalidCredentials` doesn't say which was wrong.** "No such email" would tell an attacker which emails have accounts. One message for both, and the same time for both.

```rust
    pub async fn log_in(&self, email: &str, password: String) -> Result<Tokens, AuthError> {
        let Some(found) = self.store.find_by_email(email.trim()).await? else {
            // Check a dummy hash anyway, so a missing account takes as long as a wrong password.
            password::verify(password, password::DUMMY_HASH.clone()).await;
            return Err(AuthError::InvalidCredentials);
        };
        if !password::verify(password, found.password_hash).await {
            return Err(AuthError::InvalidCredentials);
        }
        self.issue(Identity { user_id: found.user.id, role: found.user.role }).await
    }

    /// Swaps a refresh token for a new pair. Each refresh token works once.
    pub async fn refresh(&self, refresh_token: &str) -> Result<Tokens, AuthError> {
        let hash = tokens::hash_refresh_token(refresh_token);
        if let Some(user_id) = self.store.use_refresh(&hash).await? {
            let user = self.store.find(user_id).await?.ok_or(AuthError::NoSuchUser(user_id))?;
            return self.issue(Identity { user_id, role: user.role }).await;
        }
        // Not usable. If it was used before, someone has a copy: end every session for that account.
        if let Some(user_id) = self.store.owner_of_used(&hash).await? {
            tracing::warn!(user_id, "a used refresh token came back; revoking every session");
            self.store.revoke_all(user_id).await?;
            return Err(AuthError::RefreshReused);
        }
        Err(AuthError::InvalidRefresh)
    }
```

**Refresh tokens rotate.** Every refresh uses up the old token and gives a new one. So if a thief copies Ada's refresh token, one of two things happens: the thief uses it first, and then Ada's phone sends it and finds it used; or Ada's phone uses it first, and then the thief does. Either way, *a used token comes back*. We can't tell which of them is the thief, so we end every session for the account. Ada logs in again; the thief has nothing. The role is read fresh from the database on every refresh, so a promotion ([[backend/frameworks/axum/04-who-can-do-what/033-authorization-2|Authorization 2]]) reaches the token within 15 minutes.

`issue` makes a refresh token, stores its hash, and signs an access token with the clock from [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]]. `sign_up` hashes the password and turns a unique violation into `EmailTaken`.

Two `#[sqlx::test]`s check the flow end to end, including the theft:

```rust
    #[sqlx::test]
    async fn a_refresh_token_works_once_and_a_reused_one_ends_everything(pool: PgPool) {
        let auth = service(pool);
        auth.sign_up("ada@example.com", "Ada", "correct horse battery".into()).await.unwrap();
        let first = auth.log_in("ada@example.com", "correct horse battery".into()).await.unwrap();

        let second = auth.refresh(&first.refresh).await.unwrap(); // Ada's phone refreshes
        // A thief replays the old token: refused, and Ada's new token stops working too.
        assert!(matches!(auth.refresh(&first.refresh).await, Err(AuthError::RefreshReused)));
        assert!(matches!(auth.refresh(&second.refresh).await, Err(AuthError::InvalidRefresh)));
    }
```

## Seeing a refresh token work exactly once
<!-- bite: dfaf4339-20d1-433e-b222-ce3ecf895ec6 -->

Log in, refresh once, and the old card is spent. Present it again — Ada's phone is nothing special, it is just behind — and the server treats the copy as theft and ends every session, the thief's and Ada's new pair alike.

![Login issues a 15-minute access token plus a stored, hashed refresh token; each refresh marks the old token used in one guarded UPDATE and issues a new pair, so a used token coming back means a copy exists and every session for the account is revoked)](../../../images/ax-refresh-rotation.svg)

## The Rust in this lesson
<!-- bite: 01555bbb-d71f-4bda-a709-e0ed739f0ec2 -->

1. **`jsonwebtoken`'s `encode`, `decode` and `Validation`**, with the algorithm pinned to HS256 and `exp`/`sub` required, so a token cannot arrive without an expiry or a subject.
2. **`[0u8; 32]`**: an array of 32 zero bytes, filled in place by `getrandom::fill(&mut bytes)`.
3. **Raw byte strings, `br#"..."#`**: bytes with quotes inside, no escaping — the forged-token test's payload.
4. **`Option` as the answer to "no"**: `check_access` returns `None` for a bad signature, an expired token and nonsense alike, so callers never treat them differently.

## Your project so far
<!-- bite: 253fac52-ef74-47a2-8ae1-d1e5a16c0497 -->

```text
mama-put/
└── src/
    ├── db.rs              ← + is_unique_violation on StoreError ("that email is taken")
    └── auth/
        ├── tokens.rs      ← Keys (HS256 pinned), access tokens, refresh tokens and their hash; 4 tests
        ├── store.rs       ← PgAuthStore: users, use_refresh in one guarded UPDATE, revoke_all
        └── service.rs     ← AuthError, AuthService: sign up, log in, rotating refresh with reuse detection; 2 tests
```

Only the new or changed files are shown. Passwords and tables are [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1]]'s tree; the extractor and routes are [[backend/frameworks/axum/04-who-can-do-what/031-authentication-3|Authentication 3]]'s.

## Common mistakes
<!-- bite: 2063287e-077b-486d-ac8d-3db247388524 -->

1. **Trusting the JWT header's algorithm.** Pin it, so `"alg": "none"` is refused.
2. **Secrets in JWT claims.** Anyone can read them. Only ids and roles.
3. **Long-lived access tokens.** They can't be cancelled. Keep them short and refresh.
4. **Refresh tokens that work more than once.** A stolen one works forever. Rotate, and treat a reused one as theft.
5. **Storing refresh tokens as they are.** Store their hash, like passwords.

## Check your understanding
<!-- bite: 8d60a376-a7c3-477c-b79a-dd7be1414814 -->

Try each one before you open the answer. (The password-storage questions are [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1]]'s quiz now.)

1. <!-- q: open id="8f1bdc59" -->
   Why argon2id and not SHA-256 for passwords, and why is SHA-256 fine for refresh tokens?

   <details><summary>Answer</summary>

   Passwords come from a small space of likely guesses, so a fast hash lets an attacker try billions a second; argon2id is slow and memory-hungry on purpose, and salted. A refresh token is 256 random bits, which can't be guessed however fast the hash is, so a fast hash only has to stop a leaked table being used directly.

   </details>

2. <!-- q: mcq id="ffae6f3b" -->
   A token arrives whose header says `"alg": "none"` and whose claims say `"role":"admin"`. What happens?

   - [ ] It is accepted: the header told us how to read it
   - [x] It is refused: `Validation` is pinned to HS256, whatever the token claims
   - [ ] It is refused only if the signature bytes look wrong

   <details><summary>Answer</summary>

   Refused. `Validation::new(Algorithm::HS256)` decides what we accept; the header is attacker-controlled text and never gets to choose the algorithm — that confusion is the classic JWT attack.

   </details>

3. <!-- q: exact id="c50ff940" answer="900" -->
   `ACCESS_SECONDS` is `15 * 60`. An access token is issued now. How many seconds does it live?

   <details><summary>Answer</summary>

   900 seconds — 15 minutes. Short on purpose: an access token can't be cancelled, so a stolen one should stop working soon, and the refresh token is what makes that bearable.

   </details>

4. <!-- q: open id="02a4c374" -->
   Anyone can read a JWT's claims. What stops a customer changing `"role":"customer"` to `"admin"`?

   <details><summary>Answer</summary>

   The signature. It's made from the header and claims with `JWT_SECRET`; change the claims and the signature no longer matches, and `check_access` refuses it. Only someone with the secret can make a valid token.

   </details>

5. <!-- q: open id="470a144e" -->
   Why 15 minutes for access tokens, and what makes that bearable for the customer?

   <details><summary>Answer</summary>

   Because an access token can't be cancelled, a stolen one should stop working soon. The refresh token makes it bearable: the app swaps it for a new pair without asking the customer to log in.

   </details>

6. <!-- q: open id="5ddfe945" -->
   A refresh token comes back that was already used. Why end every session for that account, not just refuse that token?

   <details><summary>Answer</summary>

   Because a used token coming back means someone has a copy, and we can't tell whether the request is from Ada or the thief. Ending every session is the only way to be sure the thief is out; Ada just logs in again.

   </details>

## Practice
<!-- bite: 6c7fcb9f-beea-416c-a8c9-55307c11facb -->

1. Delete expired and used refresh tokens older than 30 days: a SQL statement, and where you'd run it ([[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-2|Background Jobs 2]]'s sweeper has the pattern).
2. Time the service's `log_in` for an email that exists with the wrong password, and for one that doesn't, using [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1]]'s dummy hash. Are they within a few milliseconds of each other?
3. Write the other two token tests step 5 only names: an expired token is refused, and a token signed with somebody else's secret is refused.

**Done when** access tokens are HS256-signed with `exp` and `sub` required, live 15 minutes and can't be forged or re-algorithmed, refresh tokens are stored only as hashes and work once, a reused one ends every session, `log_in` answers one message and one timing for both failures, and `cargo test` passes.

## Before moving on
<!-- bite: 02dcfccc-97f8-4eb4-b2f2-b3716dceedc3 -->

The service can sign Ada up, log her in and refresh her tokens — but nothing on the network can reach it, and no handler yet knows who is calling. Next, the proof gets checked on every request by an extractor, the five auth routes go live, and placing an order in v2 starts to need the login this lesson issues.

**Next:** [[backend/frameworks/axum/04-who-can-do-what/031-authentication-3|Authentication 3]]. The `AuthUser` extractor, the auth routes, and v2 orders that need a login.

## Related
<!-- bite: 0e415f75-06e0-4a0a-9f05-45f52882ef13 -->

- [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Previous: Authentication 1]]
- [[backend/frameworks/axum/04-who-can-do-what/031-authentication-3|Next: Authentication 3]]
- [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]] — the trait-behind-stores rule this store deliberately skips, and why
- [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] — guarded statements and `#[sqlx::test]`, used here for real

## About this lesson
<!-- bite: 8aa45062-a46c-480c-b000-35e2b193127c -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What signing a token is" bite, Before/Where/Terms front matter it lacked, picture, tagged quiz split from part 3, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Advanced. Lesson 30, part 2 of 3 on authentication, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, argon2 0.6, jsonwebtoken 12 and sqlx 0.9. Covers HS256 JWTs with the algorithm pinned and `exp`/`sub` required, claims readable but not changeable, `Keys` behind an `Arc` with no `Debug`, `check_access` returning `None` for every refusal, random refresh tokens (32 bytes from `getrandom`) stored as SHA-256 hashes and why a fast hash is right there, a single guarded `UPDATE` for using a token, `PgAuthStore` without a trait and why, `AuthError` with one `InvalidCredentials` answer for both failures, rotation with reuse detection that revokes every session, and the role read fresh at refresh.
- **Written:** split from the old lesson *Authentication* on 2026-12-10 into 3 parts; this is part 2. Brought to the standard on 2026-12-12. Earlier part: [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1: Passwords, Sessions and Tokens]]. Later part: [[backend/frameworks/axum/04-who-can-do-what/031-authentication-3|Authentication 3: The Current User and the Routes]].
