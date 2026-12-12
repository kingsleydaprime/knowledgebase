---
id: 9df2f625-3504-483d-a25f-21e22bb3d670
---

# Authentication 2: Access and Refresh Tokens

**This lesson carries on from [[backend/frameworks/axum/04-who-can-do-what/025-authentication-1|Authentication 1: Passwords, Sessions and Tokens]].**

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

Refresh tokens aren't JWTs. They're just 32 random bytes, a number too big to guess, and the server looks them up. Why SHA-256 here, when lesson 1 said fast hashes are bad for passwords? Because a password is something a person chose, from a small space of likely guesses. A refresh token is 256 random bits: nobody can guess it, however fast the hash, so the hash only has to stop a leaked table being used directly.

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

Lesson 5 put stores behind traits so they could be swapped. Lesson 8 then showed tests can use a real database just as well. For a new store with one implementation, a trait would be a promise nobody needs yet. That's a judgement call, and saying it out loud in the code is better than leaving the reader to wonder.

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

It's lesson 8's last plate again: look and take in one guarded statement. And `now() + interval '30 days'` in `add_refresh` lets Postgres do the date maths, so Rust never handles a `timestamptz` (sqlx has no jiff support, lesson 8).

The rest of the store is `create_user`, `find_by_email` (with `lower(email) = lower($1)`, to match the index), `find`, `add_refresh`, `owner_of_used`, `revoke` and `revoke_all`. `StoreError` gains `is_unique_violation()`, beside lesson 8's foreign-key check, for "that email is taken".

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

**Refresh tokens rotate.** Every refresh uses up the old token and gives a new one. So if a thief copies Ada's refresh token, one of two things happens: the thief uses it first, and then Ada's phone sends it and finds it used; or Ada's phone uses it first, and then the thief does. Either way, *a used token comes back*. We can't tell which of them is the thief, so we end every session for the account. Ada logs in again; the thief has nothing. The role is read fresh from the database on every refresh, so a promotion (lesson 13) reaches the token within 15 minutes.

`issue` makes a refresh token, stores its hash, and signs an access token with the clock from lesson 5. `sign_up` hashes the password and turns a unique violation into `EmailTaken`.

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

**Next:** [[backend/frameworks/axum/04-who-can-do-what/027-authentication-3|Authentication 3: The Current User and the Routes]].

## About this lesson
<!-- bite: 8aa45062-a46c-480c-b000-35e2b193127c -->

Part 2 of 3 of the old lesson *Authentication*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/04-who-can-do-what/027-authentication-3|Authentication 3: The Current User and the Routes]] until it is brought to the standard.
