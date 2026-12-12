---
id: cf2584ff-1436-470f-8fad-51ebbb38dad0
---

# Authentication 1: Passwords, Sessions and Tokens

**Authentication means finding out who is making a request: a customer proves they're Ada, once, with a password, and from then on every request carries proof that it's still Ada.** In Rust and Axum, the proof is checked by an **extractor**, `AuthUser`. A handler that takes an `AuthUser` can't run for anyone who isn't logged in, because the request is refused before the handler starts. Forgetting the check isn't a bug you can write: the compiler won't build a handler that uses the user without asking for one.

## Before you start
<!-- bite: 581f263f-11cb-4736-9819-6535dc1041c4 -->

You should have:

1. Finished [[backend/frameworks/axum/03-designing-the-api-properly/023-api-docs-1|lesson 11]], so v2 is documented and the docs test passes.
2. Read [[backend/07-auth/index|Authentication and Authorization]] if you want the ideas first: hashing, sessions and tokens. Not required.

After this lesson you will be able to:

1. Store passwords with argon2id, off the async threads, so even a stolen database gives away no passwords.
2. Choose between sessions and tokens, and say what each costs.
3. Sign and check short-lived JWTs, closing the holes they're known for.
4. Build sign-up, log-in, refresh and log-out, with refresh tokens that work once and catch thieves.
5. Write an `AuthUser` extractor, and make "v2 needs a login to order" a type.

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

1. **Authentication**: This is finding out who someone is. **Authorization** (lesson 13) is deciding what they may do.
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
3. **`spawn_blocking`** is the most important line here. Hashing takes tens of milliseconds of solid CPU work, and an `async fn` that does solid work holds a Tokio worker thread the whole time. Tokio has one worker per CPU core; a few logins at once and nothing else gets served. `spawn_blocking` runs the closure on Tokio's separate pool of threads made for blocking work, and the request `.await`s it. (The old [[backend/frameworks/axum/08-production/080-async-pitfalls-in-production|Async Pitfalls]] note is all about this.)
4. **`move ||`** gives the closure its own copy of `password`: the blocking thread may outlive the borrow, so it must own what it uses. That's why `hash` takes a `String`, not a `&str`.

From a real sign-up, the start of what Postgres stores:

```text
$argon2id$v=19$m=19456,t=2,p=1$0...
```

**Why only 19 MiB?** Because it's *per login, at the same time*. Twenty logins at once at 64 MiB each is 1.3 GB, the whole of a small server. 19 MiB still makes guessing very expensive, and lesson 14 rate-limits the login route, so nobody can make us hash all day.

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

Mama Put's main client is a phone app, and lesson 29 adds a second service. So we use tokens, and fix their weakness by keeping them **short-lived**: an access token lasts 15 minutes. To avoid logging in every 15 minutes, the app also gets a **refresh token**, which we *do* store, so we can cancel it. That pair, a short JWT plus a stored, cancellable refresh token, gives most of the benefits of both.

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

**Next:** [[backend/frameworks/axum/04-who-can-do-what/026-authentication-2|Authentication 2: Access and Refresh Tokens]].

## About this lesson
<!-- bite: e3f9b263-0864-42cf-a387-82fc6ce35f6b -->

Part 1 of 3 of the old lesson *Authentication*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/04-who-can-do-what/027-authentication-3|Authentication 3: The Current User and the Routes]] until it is brought to the standard.
