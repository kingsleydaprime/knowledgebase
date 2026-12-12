---
id: cf2584ff-1436-470f-8fad-51ebbb38dad0
---

# Authentication 1: Passwords, Sessions and Tokens

There are no customers in Mama Put yet — only requests, and one staff key the whole kitchen shares. Anyone can order, and anyone can read any order by guessing its number. How does a customer prove she is Ada, once — and how does the server check that proof on every request after, without trusting her word for it?

## Before you start
<!-- bite: 581f263f-11cb-4736-9819-6535dc1041c4 -->

You should have:

1. Finished [[backend/frameworks/axum/03-designing-the-api-properly/027-api-docs-1|API Docs 1]], so v2 is documented and the docs test passes.
2. Read [[backend/07-auth/index|Authentication and Authorization]] if you want the ideas first: hashing, sessions and tokens. Not required.

After this lesson you will be able to:

1. Store passwords with argon2id, off the async threads, so even a stolen database gives away no passwords.
2. Choose between sessions and tokens, and say what each costs.
3. Write the users and refresh-token tables, and say who a user is (`Role`, `Identity`, `User`) before any token exists.

## What authentication is
<!-- bite: 9d607e8f-b5d4-473b-afe4-0d199de1c3f0 -->

**Authentication means finding out who is making a request: a customer proves they're Ada, once, with a password, and from then on every request carries proof that it's still Ada.** In Rust and Axum, that proof will be checked by an **extractor**, `AuthUser` — a handler that takes one can't run for anyone who isn't logged in, because the request is refused before the handler starts. Forgetting the check isn't a bug you can write: the compiler won't build a handler that uses the user without asking for one.

This is part 1 of 3. Here passwords learn to be stored safely, sessions and tokens are weighed, and the tables are written. [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2]] signs short-lived JWTs and builds the rotating refresh-token service; [[backend/frameworks/axum/04-who-can-do-what/031-authentication-3|Authentication 3]] makes the proof an extractor and puts it on the routes.

## What to install
<!-- bite: f14772a6-529a-4314-b991-f10dc330db1b -->

```bash
cargo add argon2 sha2 hex getrandom
cargo add jsonwebtoken --no-default-features --features rust_crypto
```

1. **`argon2`** hashes passwords with argon2id, the algorithm OWASP recommends, and writes the result in the standard text format.
2. **`jsonwebtoken`** signs and checks JWTs. Version 12 makes you choose the cryptography underneath it; `rust_crypto` is the pure-Rust choice.
3. **`sha2`** and **`hex`** hash refresh tokens before they're stored.
4. **`getrandom`** asks the operating system for random bytes, for refresh tokens.

And one more secret, in `.env`:

```text
JWT_SECRET=local-only-secret-change-me-0123456789abcdef
```

In production it must be at least 32 truly random bytes: `openssl rand -base64 32` makes one.

## Where we stopped
<!-- bite: 6ccd8afe-028b-4b16-8d3c-d61d327e3984 -->

There are no customers, only requests. The kitchen shares one staff key between everyone. And anyone can order anything, and read any order by guessing its number. A phone app can't show "my orders", because the API has no idea whose they are.

## Think of it like this
<!-- bite: 1717e63e-18de-4cfd-af9b-e1d1e2a66dcc -->

At a party, you show your ticket at the gate once. The bouncer checks it properly, against the guest list, and puts a wristband on you. From then on, every bar just glances at the wristband. Nobody phones the gate.

The wristband expires at midnight. If you're staying all weekend, you also get a card. At midnight you take the card back to the gate, and they swap it for a new card and a new wristband. Each card works once.

The wristband is an **access token**. The card is a **refresh token**.

**Where the picture stops working.** A wristband can be copied. So ours lasts 15 minutes, not until midnight, and a card that comes back to the gate a second time means somebody copied it, so the gate cancels every card that person has.

## Terms used in this lesson
<!-- bite: d3d1a242-6a60-4766-bf91-fe9419276f5f -->

1. **Authentication**: This is finding out who someone is. **Authorization** ([[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Authorization 1]]) is deciding what they may do.
2. **Password hash**: This is the result of putting a password through a deliberately slow, one-way function. It can check a password, but can't be turned back into one.
3. **Salt**: This is random bytes mixed into each password before hashing, so the same password hashes differently for every user.
4. **argon2id**: This is the password hash OWASP recommends, made slow and memory-hungry on purpose.
5. **Session**: This is a random id stored on the server, sent by the client on every request. The server looks it up.
6. **JWT**: This stands for **JSON Web Token**. It carries facts ("user 42, customer, until 3:15pm") and a signature, so the server can check it without looking anything up.
7. **Access token**: This is a short-lived token sent with every request, in the `Authorization: Bearer ...` header.
8. **Refresh token**: This is a long-lived, single-use token used only to get a new access token.
9. **Identity**: This is our name for "who is calling": a user id and a role, read from the access token.

## Step 1: never store passwords
<!-- bite: a343e8e9-45d7-4d18-bd01-80c363efef9c -->

If the `users` table ever leaks (a backup left public, an SQL injection somewhere, a careless employee), every password in it leaks too. And people reuse passwords, so Ada's Mama Put password is probably her email password.

So we store a **hash**. And not just any hash: a *slow* one, made for passwords. Fast hashes like SHA-256 are built to run billions of times a second, which is exactly what an attacker guessing passwords wants. **argon2id** is deliberately slow and memory-hungry, so each guess costs real time and real memory, and it mixes in a random salt, so a table of pre-computed hashes is useless.

`src/auth/password.rs`:

```rust
//! Passwords are never stored. A slow, salted hash of each one is.

use std::sync::LazyLock;

use argon2::{
    Argon2,
    password_hash::{PasswordHasher, PasswordVerifier, phc::PasswordHash},
};

/// argon2id with OWASP's settings (19 MiB, 2 passes, 1 lane), which are the crate's defaults.
/// Returns the PHC string: `$argon2id$v=19$m=19456,t=2,p=1$<salt>$<hash>`.
pub async fn hash(password: String) -> Result<String, argon2::password_hash::Error> {
    // Deliberately slow work: off the async threads, so other requests keep moving.
    tokio::task::spawn_blocking(move || Ok(Argon2::default().hash_password(password.as_bytes())?.to_string()))
        .await
        .expect("the hashing task doesn't panic")
}

/// True if `password` matches the stored hash. Uses the settings stored inside the hash.
pub async fn verify(password: String, stored: String) -> bool {
    tokio::task::spawn_blocking(move || {
        PasswordHash::new(&stored).is_ok_and(|parsed| Argon2::default().verify_password(password.as_bytes(), &parsed).is_ok())
    })
    .await
    .expect("the checking task doesn't panic")
}
```

1. **`Argon2::default()`** is argon2id with 19 MiB of memory, 2 passes and 1 lane: exactly OWASP's recommended minimum. The crate chose well, so we don't override it.
2. **`hash_password`** makes a fresh random salt, hashes, and gives back a **PHC string**: one line of text with the algorithm, its version, the settings, the salt and the result. `verify_password` reads the settings back out of that string, so if we raise the memory one day, old hashes still say what *they* were made with.
3. **`spawn_blocking`** is the most important line here. Hashing takes tens of milliseconds of solid CPU work, and an `async fn` that does solid work holds a Tokio worker thread the whole time. Tokio has one worker per CPU core; a few logins at once and nothing else gets served. `spawn_blocking` runs the closure on Tokio's separate pool of threads made for blocking work, and the request `.await`s it. (The old [[backend/frameworks/axum/08-production/084-async-pitfalls-in-production|Async Pitfalls]] note is all about this.)
4. **`move ||`** gives the closure its own copy of `password`: the blocking thread may outlive the borrow, so it must own what it uses. That's why `hash` takes a `String`, not a `&str`.

From a real sign-up, the start of what Postgres stores:

```text
$argon2id$v=19$m=19456,t=2,p=1$0...
```

**Why only 19 MiB?** Because it's *per login, at the same time*. Twenty logins at once at 64 MiB each is 1.3 GB, the whole of a small server. 19 MiB still makes guessing very expensive, and [[backend/frameworks/axum/04-who-can-do-what/034-security-1|Security 1]] rate-limits the login route, so nobody can make us hash all day.

### Checking a missing account takes as long as a wrong password

At the bottom of `password.rs`:

```rust
/// A real hash of nothing in particular, checked when the email isn't found,
/// so "no such account" takes as long as "wrong password" and can't be told apart by timing.
pub static DUMMY_HASH: LazyLock<String> = LazyLock::new(|| {
    Argon2::default().hash_password(b"not anyone's password").expect("hashing a constant works").to_string()
});
```

If a missing email answered instantly and a wrong password took 50 ms, an attacker could find out which emails have accounts, just by timing. So a missing account checks this dummy hash anyway. **`LazyLock`** makes it once, the first time it's needed, and keeps it.

Two tests, at the bottom of the file:

```rust
    #[tokio::test]
    async fn a_hash_checks_its_own_password_and_no_other() {
        let stored = hash("correct horse battery staple".into()).await.unwrap();
        assert!(stored.starts_with("$argon2id$v=19$m=19456,t=2,p=1$"));
        assert!(verify("correct horse battery staple".into(), stored.clone()).await);
        assert!(!verify("correct horse battery stapler".into(), stored).await);
    }

    #[tokio::test]
    async fn the_same_password_hashes_differently_each_time() {
        let a = hash("jollof".into()).await.unwrap();
        let b = hash("jollof".into()).await.unwrap();
        assert_ne!(a, b); // a fresh random salt every time
    }
```

## Step 2: sessions or tokens?
<!-- bite: 25a87da8-cb3e-45a1-bca7-a81a1cbd4fe2 -->

**Sessions** store a random id in a table; the client sends it on every request, and the server looks it up. Logging out deletes the row, and it's gone at once. The cost: a database trip on every request, and every service that wants to know who's calling has to reach that table.

**Tokens** (JWTs) carry the facts and a signature. Any service with the key can check one with no lookup. The cost: you can't take one back. A stolen token works until it expires.

Mama Put's main client is a phone app, and [[backend/frameworks/axum/07-more-than-one-service/067-splitting-out-a-microservice-1|Splitting Out a Microservice 1]] adds a second service. So we use tokens, and fix their weakness by keeping them **short-lived**: an access token lasts 15 minutes. To avoid logging in every 15 minutes, the app also gets a **refresh token**, which we *do* store, so we can cancel it. That pair, a short JWT plus a stored, cancellable refresh token, gives most of the benefits of both.

## Step 3: the tables
<!-- bite: c9c64c7a-c8fd-4c05-8767-6ce5c90f3bdf -->

`migrations/0007_users_and_tokens.sql`:

```sql
CREATE TABLE users (
  id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  email         text NOT NULL,
  name          text NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
  password_hash text NOT NULL,
  role          text NOT NULL DEFAULT 'customer' CHECK (role IN ('customer', 'staff', 'admin')),
  created_at    timestamptz NOT NULL DEFAULT now()
);

-- Ada@Example.com and ada@example.com are the same person.
CREATE UNIQUE INDEX users_email_idx ON users (lower(email));

CREATE TABLE refresh_tokens (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id     bigint NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  token_hash  text NOT NULL UNIQUE,   -- a hash: a leaked table holds no usable tokens
  expires_at  timestamptz NOT NULL,
  used_at     timestamptz,
  revoked_at  timestamptz,
  created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX refresh_tokens_user_id_idx ON refresh_tokens (user_id);

-- Orders belong to whoever placed them. Old orders, and v1's, have no customer.
ALTER TABLE orders ADD COLUMN customer_id bigint REFERENCES users (id);
CREATE INDEX orders_customer_id_idx ON orders (customer_id);
```

The same tables as the Go and Express versions. The unique index is on `lower(email)`, so the same email in different capitals can't be two accounts. `refresh_tokens` stores a **hash** of each token, like passwords: a leaked table holds nothing usable. `orders.customer_id` can be `NULL`, for old orders and for v1's (step 8).

`sqlx migrate run`.

## Step 4: who is calling
<!-- bite: d01b70b1-0254-4d86-9f40-a7f8a4294757 -->

A new feature module, `src/auth/`, with `pub mod auth;` in `lib.rs`. `src/auth/model.rs`:

```rust
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize, sqlx::Type, ToSchema)]
#[serde(rename_all = "lowercase")]
#[sqlx(type_name = "text", rename_all = "lowercase")]
pub enum Role {
    Customer,
    Staff,
    Admin,
}

/// Who is calling: worked out from the access token on every request, without a database trip.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Identity {
    pub user_id: i64,
    pub role: Role,
}

#[derive(Clone, Debug)]
pub struct User {
    pub id: i64,
    pub email: String,
    pub name: String,
    pub role: Role,
}
```

`User` has no `password_hash`. The store returns the hash only to the one function that checks passwords, wrapped in a type of its own (step 6), so it can't end up in a response by accident.

## Seeing a password hashed properly
<!-- bite: de3f110e-5209-410e-b715-e915a687bc12 -->

The password goes in, a PHC string with a fresh salt comes out, and only that string is stored — hashed on blocking threads, so the async workers keep serving.

![A password is hashed with argon2id (19 MiB, 2 passes, 1 lane) and a fresh random salt every time, on spawn_blocking threads off the async workers, and only the PHC string is stored; verifying reads the settings back out of that string, and a missing account checks a dummy hash so it takes as long as a wrong password)](../../../images/ax-password-hash.svg)

## The Rust in this lesson
<!-- bite: 7e233474-f998-482a-b1ae-1dd6a2e01579 -->

1. **`tokio::task::spawn_blocking(move || ...)`**: run slow, blocking work on Tokio's blocking threads, and `.await` the result.
2. **PHC strings**: `$argon2id$v=19$m=19456,t=2,p=1$<salt>$<hash>` — the algorithm, its settings and the salt travel inside the stored text, so verifying reads the settings back out of the hash itself.
3. **`std::sync::LazyLock`**: a value made once, the first time it's used.
4. **`Option::is_ok_and` on a `Result`**: `true` if it's `Ok` and the value passes a test.

## Your project so far
<!-- bite: 25798368-9183-4c20-83d7-ef1fe44ea653 -->

```text
mama-put/
├── .env                   ← + JWT_SECRET (the signing secret Authentication 2 uses)
├── Cargo.toml             ← + argon2, jsonwebtoken (rust_crypto), sha2, hex, getrandom
├── migrations/
│   └── 0007_users_and_tokens.sql   ← users, refresh_tokens, orders.customer_id
└── src/
    ├── lib.rs             ← + pub mod auth;
    └── auth/
        ├── mod.rs
        ├── model.rs       ← Role, Identity, User (User carries no password_hash)
        └── password.rs    ← hash and verify with argon2id on spawn_blocking; DUMMY_HASH; 2 tests
```

Only the new or changed files are shown. Tokens, the store and the service are [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2]]'s tree; the extractor and routes are [[backend/frameworks/axum/04-who-can-do-what/031-authentication-3|Authentication 3]]'s.

## Common mistakes
<!-- bite: be755dc6-9628-4c72-aaa4-02235e4f03ef -->

1. **Storing passwords, or hashing them with SHA-256.** Use a slow password hash: argon2id.
2. **Hashing on an async thread.** One login stalls a worker for tens of milliseconds. `spawn_blocking`.
3. **Different timings for "no such email" and "wrong password".** You've built an account finder. Check a dummy hash either way.
4. **Two accounts for one email in different capitals.** The unique index is on `lower(email)`, so `Ada@Example.com` and `ada@example.com` are one person.

## Check your understanding
<!-- bite: cd1c51c8-5afb-45cb-896c-97231929d4f6 -->

Try each one before you open the answer.

1. <!-- q: open id="9dcbeac0" -->
   What would go wrong if `hash` ran argon2 directly in the `async fn`, without `spawn_blocking`?

   <details><summary>Answer</summary>

   Hashing is tens of milliseconds of solid CPU work. In an `async fn`, it holds one of Tokio's worker threads (one per core) the whole time, so a few logins at once would stop the server answering anything else.

   </details>

2. <!-- q: open id="34e4d014" -->
   Why does checking a missing account still check a hash?

   <details><summary>Answer</summary>

   So a missing account takes as long as a wrong password. If it answered instantly, timing the answers would tell an attacker which emails have accounts.

   </details>

3. <!-- q: mcq id="819fefef" -->
   The `users` table leaks to an attacker. What does she now hold?

   - [ ] Ada's password, ready to try on her email
   - [x] argon2id PHC strings — salt and settings included — that she must guess each password against, slowly
   - [ ] her refresh tokens, ready to use
   - [ ] `JWT_SECRET`, ready to sign tokens with

   <details><summary>Answer</summary>

   Only PHC strings. The password never reaches the table, the refresh-token table holds hashes of tokens rather than the tokens, and the signing secret lives in `.env`, not in Postgres. Guessing against argon2id at 19 MiB a try is exactly the expensive work the attacker was hoping to skip.

   </details>

4. <!-- q: open id="b0a240b9" -->
   Why 19 MiB of memory per hash, and not 64 MiB, which sounds safer?

   <details><summary>Answer</summary>

   Because the cost is per login *at the same time*. Twenty logins at once at 64 MiB each is 1.3 GB — the whole of a small server. 19 MiB (OWASP's minimum) still makes guessing very expensive, and the login rate limit in [[backend/frameworks/axum/04-who-can-do-what/034-security-1|Security 1]] stops anyone making us hash all day.

   </details>

5. <!-- q: open id="c09a9289" -->
   Why does `User` have no `password_hash` field, when the table does?

   <details><summary>Answer</summary>

   So the hash can't end up in a response by accident. The store returns it only to the one function that checks passwords, wrapped in a type of its own (step 6); everything else works with a `User` that has no hash to leak.

   </details>

## Practice
<!-- bite: bb71df72-14b7-4cb7-8da8-6a58d666f803 -->

1. In `password.rs`'s tests, hash `"jollof"` twice and print both PHC strings. Split each on `$` and label what each field is: algorithm, version, settings, salt, hash. Which field makes the two strings differ?
2. Add a test that `verify("anything", "not a phc string")` is `false`, not a panic. Which line of `verify` makes that the answer?
3. Time `verify` against a real hash with a wrong password, and against `DUMMY_HASH` with any password. Are they within a few milliseconds of each other? (You are timing the dummy-hash trick at the `password` level; the login service that uses it is step 6.)

**Done when** passwords exist only as argon2id PHC strings hashed on blocking threads, the same password hashes differently every time, `verify` accepts only its own password, a malformed stored hash verifies as `false`, a missing account would cost the same hash work as a wrong password, and `cargo test` passes.

## Before moving on
<!-- bite: 938dfb50-2a8d-4633-9538-1690b6c1227b -->

Mama Put can now keep a password safely, and the tables know who a customer is. But nobody can prove who they are yet: there is no token to send, no way to log in, and no `AuthUser` for a handler to ask for. Next, the proof itself — a short-lived JWT anyone with the key can check without a database trip, and a stored refresh token that can be cancelled and catches thieves.

**Next:** [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2]]. Signing access tokens, rotating refresh tokens, and the auth service.

## Related
<!-- bite: e18ee5e4-6159-4e61-ad0e-a29b4d605fe8 -->

- [[backend/frameworks/axum/03-designing-the-api-properly/028-api-docs-2|Previous: API Docs 2]]
- [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Next: Authentication 2]]
- [[backend/frameworks/axum/08-production/084-async-pitfalls-in-production|Async Pitfalls]] — why slow work goes on `spawn_blocking`
- [[backend/07-auth/index|Authentication and Authorization]] — the ideas, across languages

## About this lesson
<!-- bite: e3f9b263-0864-42cf-a387-82fc6ce35f6b -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What authentication is" bite, picture, tagged quiz split from part 3, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Advanced. Lesson 29, part 1 of 3 on authentication, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, argon2 0.6, jsonwebtoken 12 and sqlx 0.9. Covers argon2id with OWASP's settings (19 MiB, 2 passes, 1 lane) as PHC strings, hashing on `spawn_blocking` with `move` closures owning a `String`, equal timing for unknown accounts with a `DUMMY_HASH` behind `LazyLock`, why 19 MiB and not more, sessions versus tokens and the short-lived pair that takes both benefits, the `users` and `refresh_tokens` tables with a `lower(email)` unique index and `orders.customer_id`, and the `Role`/`Identity`/`User` types with no password hash on `User`.
- **Written:** split from the old lesson *Authentication* on 2026-12-10 into 3 parts; this is part 1. Brought to the standard on 2026-12-12. Later parts: [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2: Access and Refresh Tokens]], [[backend/frameworks/axum/04-who-can-do-what/031-authentication-3|Authentication 3: The Current User and the Routes]].
