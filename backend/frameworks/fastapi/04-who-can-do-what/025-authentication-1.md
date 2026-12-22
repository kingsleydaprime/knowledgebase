---
id: f2442248-302a-4e57-8478-e725a4914262
---

# Authentication 1: Passwords, Sessions and Tokens

**Authentication is how your backend finds out *who* is making a request: the customer proves who they are once, by logging in, and from then on every request carries proof that it comes from them.**

## Before you start
<!-- bite: b7a06bb5-1db5-4171-84f3-0a79eb91e4ce -->

You should have the documented v1 and v2 API from [[backend/frameworks/fastapi/03-designing-the-api-properly/024-api-docs-2|API Docs with OpenAPI 2]], on Postgres, with migrations through `005_orders_created_index.sql`.

After this lesson you will be able to:

1. Store passwords safely, so even a stolen database doesn't give away anyone's password.
2. Explain sessions and tokens, and choose between them for a given client.
3. Create the users and refresh-token tables that the rest of authentication needs.

## What authentication is
<!-- bite: 6d98b9f4-a0a4-45fc-8309-2ba8b013a96d -->

Our API's only lock is one shared key, `jollof123`, that every cook knows and that never expires. So how does a backend find out *who* is calling, and keep passwords safe even if the database is stolen? Every app you've ever logged into does this. You type your email and password once, and after that the app just *knows* it's you, on every screen, for days, until you log out or it asks you to log in again.

This is part 1 of 3. Here we store passwords properly, choose between sessions and tokens, and create the tables. Part 2 signs and refreshes tokens; part 3 puts the logged-in user on every request — in FastAPI, as a dependency.

## Where we stopped
<!-- bite: 799bde4a-791e-40a1-9850-98b0f21a5232 -->

API Docs with OpenAPI 2 ended by looking at our only "security": `X-Staff-Key: jollof123`.

1. It's **one shared secret**. Every cook knows it. When a cook leaves, every other cook needs a new key.
2. It **never expires**. Anyone who sees it once, in a log or over a shoulder, has it forever.
3. **Customers have no accounts.** Anyone can place an order, and nothing records whose order it is.

From this lesson, every order belongs to a customer, and the API knows which customer is calling. (Who is *allowed* to do what, like "only staff can change the menu" and "you can only see your own orders", is authorization, next two lessons. Here we first need to know who's who.)

## Think of it like this
<!-- bite: 16c8ffda-d228-4583-8cfe-610895c4d205 -->

When you first join Mama Put's regulars, you show your face and give your name (signing up). She writes you in her book. Next time, you show your face again and she checks the book (logging in).

But showing your face for every single plate would be slow. So once she recognises you, she gives you a **wristband** for the day. Every time you order, you just show the wristband. It's only good until evening (it **expires**), so if you lose it, nobody can use it for long.

At the end of the day, you can trade your wristband for a fresh one without showing your face again, as long as you also hand in a special **token card** she gave you. Each card can only be traded once.

The wristband is an **access token**. The card is a **refresh token**.

**Where the picture stops working.** Mama can see if someone else is wearing your wristband. A server can't: whoever holds a valid token *is* you, as far as the server knows. That's why tokens expire quickly and must be kept secret.

## Terms used in authentication
<!-- bite: dcedc2c9-f71c-43dd-a533-d36a1f4bb97c -->

1. **Authentication**: This is also written **authn**. It's proving who you are. Logging in is authentication.
2. **Authorization**: This is also written **authz**. It's deciding what you're allowed to do, once we know who you are. That's Authorization 1 and 2.
3. **Credential**: This is the thing you prove yourself with. Here, an email and a password.
4. **Password hash**: This is a scrambled version of a password, made by a one-way function. You can check a password against it, but you can't turn it back into the password. We store hashes, **never** passwords.
5. **Salt**: This is a random value mixed into each password's hash and stored inside the hash text, so two people with the same password get different hashes and precomputed guess lists are useless.
6. **Session**: This is a record the *server* keeps saying "this browser belongs to Ada", with a random session ID that the browser sends back, usually in a cookie.
7. **Token**: This is a piece of text the *client* keeps and sends with every request, usually in the `Authorization: Bearer <token>` header.

## Step 1: never store passwords
<!-- bite: d08ae38e-1ad7-4df5-bcbe-bd7c8154dd15 -->

Here's the rule everything else rests on: **if your database is stolen, nobody's password should come with it.** People reuse passwords. If Ada's Mama Put password is also her email password, a leak from us empties her bank account.

So we store a **hash**. And not just any hash: a *slow* one designed for passwords. Fast hashes like SHA-256 are built to run billions of times a second, which is exactly what an attacker guessing passwords wants. Password hashes like **argon2** are deliberately slow and memory-hungry, so each guess costs real time and real memory, and they add a random **salt** to each hash, so two people with the same password get different hashes.

Install the hasher — a decision worth making aloud: Python's old wrapper library, `passlib`, is effectively unmaintained (its last release predates current `bcrypt`/`argon2` releases, and it breaks against modern versions in ways that surface at runtime). The maintained path is the reference implementation's own binding, **`argon2-cffi`**, used directly. We wrap it in a two-method class of our own, which is all the auth service will ever see:

```bash
uv add argon2-cffi
```

`app/auth/password.py`:

```python
from typing import Protocol

from argon2 import PasswordHasher as _Argon2Hasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from argon2.low_level import Type


class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...
    def verify(self, hashed: str, password: str) -> bool: ...


class Argon2PasswordHasher:
    def __init__(self):
        self._hasher = _Argon2Hasher(type=Type.ID)

    def hash(self, password: str) -> str:
        return self._hasher.hash(password)

    def verify(self, hashed: str, password: str) -> bool:
        try:
            return self._hasher.verify(hashed, password)
        except (VerifyMismatchError, InvalidHashError):
            return False
```

One FastAPI-specific twist to file away now, because everything in this subject so far was `async`: argon2-cffi's work is **synchronous CPU work** (deliberately ~50–100 ms of it). Calling it directly inside an `async def` handler would freeze the event loop for that long on every login — the blocking bug from Your First FastAPI Server, wearing a security costume. The auth service in part 2 therefore runs the hasher through `asyncio.to_thread(...)`: the work happens on a worker thread, the loop keeps serving, and the login still takes its deliberate tenth of a second. Note where the wrap lives — inside the service's calls, not hidden in the hasher — so tests can pass a fast fake hasher with the same sync shape.

Try it in a scratch run (`uv run python scratch.py` at the project root, deleted afterwards):

```python
import time

from app.auth.password import Argon2PasswordHasher

hasher = Argon2PasswordHasher()
started = time.perf_counter()
first = hasher.hash("jollof-is-life")
print(first)
# $argon2id$v=19$m=65536,t=3,p=4$<random salt>$<hash>
print(hasher.verify(first, "jollof-is-life"))   # True
print(hasher.verify(first, "jollof-is-lyf"))    # False
second = hasher.hash("jollof-is-life")
print(f"two hashes took {time.perf_counter() - started:.2f}s; equal: {first == second}")
```

Run the hash line twice. Predict: are the two hashes the same? They're different every time, because the salt is random. Yet `verify` works for both, because the salt and the settings are stored *inside* the hash text (`m=65536,t=3,p=4` means 64 MB of memory, 3 passes, 4 lanes — argon2-cffi's defaults; record what your installed version prints). That's also why a hasher is a dependency: in tests we can pass a fast fake.

## Seeing a password stored
<!-- bite: 4b01289f-334e-4c16-9787-4a6b3f3c72d0 -->

Sign-up and login side by side. The password goes in on both sides; it is never stored.

![Storing passwords: at sign-up argon2id mixes the password with a random salt into a slow one-way hash whose settings and salt are stored inside the hash text in users.password_hash; at login verify checks the typed password against that hash and gives true or false](../../../images/fa-password-hash.svg)

## Step 2: sessions or tokens?
<!-- bite: 8aed8bfa-e01f-4ce7-875c-170e674db44a -->

Once Ada has logged in, how does the next request prove it's her? Two main ways:

**Sessions.** The server creates a record ("session `a8f3...` belongs to user 42"), stores it (in Postgres or Redis), and gives the browser the random ID in a cookie. Every request sends the cookie, and the server looks the session up.

1. Easy to end: delete the record and that login is over, immediately.
2. Needs a lookup on every request.
3. Fits websites best, because browsers send cookies automatically.

**Tokens (JWTs).** The server signs a small message ("user 42, customer, expires 15:00") and gives it to the client. Every request sends it in a header. The server checks the signature, with no lookup.

1. No lookup per request, and any service with the key can check it, which matters when we add a second service in Splitting Out a Microservice 1.
2. Fits phone apps and other programs best — and FastAPI's own tooling: the `OAuth2PasswordBearer` security scheme in Authentication 3 reads exactly this header shape, and the `/docs` page can send tokens for you.
3. Hard to end early: a signed token stays valid until it expires, even if you change your mind.

Mama Put's main client is a **phone app**, and we'll soon have more than one service. So we use tokens, and we fix their weakness by making them **short-lived**: an access token lasts 15 minutes. To avoid logging in every 15 minutes, the app also gets a **refresh token** that we *do* store, so we can cancel it. That pair (short JWT plus stored, cancellable refresh token) gives most of the benefits of both.

(If you were building a website only, sessions with an `httpOnly` cookie are often the simpler, better choice — Starlette's session middleware exists for exactly that. Neither choice is wrong. Choose for your clients.)

## Step 3: the tables
<!-- bite: d3a795a6-9aec-4530-9e3c-7d0b79c6fada -->

Numbered after `005_orders_created_index.sql` (if you ran Versioning 2's kobo practice as a migration, your numbers start one higher — names matter, numbers follow your runner's record):

`migrations/006_create_users.sql`:

```sql
CREATE TABLE users (
  id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  email         text NOT NULL,
  name          text NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
  password_hash text NOT NULL,
  role          text NOT NULL DEFAULT 'customer' CHECK (role IN ('customer', 'staff', 'admin')),
  created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX users_email_idx ON users (lower(email));
```

The unique index is on `lower(email)`, so `Ada@Example.com` and `ada@example.com` can't be two accounts.

`migrations/007_create_refresh_tokens.sql`:

```sql
CREATE TABLE refresh_tokens (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id     bigint NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  token_hash  text NOT NULL UNIQUE,
  expires_at  timestamptz NOT NULL,
  used_at     timestamptz,
  revoked_at  timestamptz,
  created_at  timestamptz NOT NULL DEFAULT now()
);
```

`migrations/008_orders_belong_to_customers.sql`:

```sql
ALTER TABLE orders ADD COLUMN customer_id bigint REFERENCES users (id);
CREATE INDEX orders_customer_id_idx ON orders (customer_id);
```

`customer_id` can be empty because the orders placed before this lesson have no customer. Every new order will have one (Authentication 3 wires that).

Notice `refresh_tokens` stores a **hash** of the token too, not the token. If the table leaks, the tokens in it are useless.

```bash
uv run python scripts/migrate.py
```

## Your project so far
<!-- bite: 2bc9cdc1-dbaf-43ca-bc66-fbbc84ece9b5 -->

```text
mama-put/
├── pyproject.toml                ← now also depends on argon2-cffi
├── migrations/
│   ├── 001 … 005
│   ├── 006_create_users.sql          ← NEW: users, roles, unique lower(email)
│   ├── 007_create_refresh_tokens.sql ← NEW: hashed, expiring, single-use refresh tokens
│   └── 008_orders_belong_to_customers.sql ← NEW: orders.customer_id
└── app/
    └── auth/
        └── password.py           ← NEW: argon2id hasher (sync; service wraps it in to_thread)
```

Only the new files are shown. Nothing uses them yet; part 2 builds the tokens and the auth service.

## Common mistakes
<!-- bite: a71af6a1-cc36-4cc5-9d70-d5587ce6b150 -->

1. **Storing passwords, or fast hashes of them.** Use argon2id. Never MD5, SHA-1 or plain SHA-256 for passwords.
2. **No maximum password length.** A huge password makes argon2 eat your CPU. Cap it (part 2's schemas do: 128).
3. **Calling the sync hasher directly in async handlers.** It blocks the event loop for its full deliberate duration on every login. `asyncio.to_thread` is the wrap (part 2).
4. **Reaching for passlib out of habit.** Unmaintained wrappers break against current backends at runtime. argon2-cffi direct is the maintained path.

## Check your understanding
<!-- bite: cb18a688-32a3-4ad1-b936-4a8096d8fea3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b4f92636" -->
   Which of these should store Mama Put's customers' passwords?

   - [x] argon2id, via argon2-cffi
   - [ ] SHA-256
   - [ ] MD5
   - [ ] The password itself, encrypted with a key in .env

   <details><summary>Answer</summary>

   Password hashes must be slow, so each guess costs an attacker real time and memory. argon2id is built for that; MD5, SHA-1 and SHA-256 are built to be fast — and passlib, the old wrapper, is unmaintained against current backends, so we use argon2-cffi directly.

   </details>

2. <!-- q: mcq id="68410e5b" -->
   You hash the same password twice with argon2id. Are the two hashes the same?

   - [x] No; each has a different random salt, and verify works for both
   - [ ] Yes; the same password always gives the same hash
   - [ ] No, and only the first one can be verified
   - [ ] Yes, unless the server restarted

   <details><summary>Answer</summary>

   The salt is random each time, so the hashes differ. `verify` still works for both, because the salt and settings are stored inside the hash string.

   </details>

3. <!-- q: open id="8660715a" -->
   Mama Put's main client is a phone app, and a second service is coming later. Why does that point to tokens rather than sessions?

   <details><summary>Answer</summary>

   Phone apps don't send cookies the way browsers do, and a signed token can be checked by any service holding the key, without a shared session store. Tokens fit both — and FastAPI's OAuth2 security scheme and `/docs` authorize button are built around bearer tokens.

   </details>

4. <!-- q: gap id="651f1a8d" answers="15|fifteen" -->
   The weakness of a signed token is that it stays valid until it expires, so Mama Put keeps access tokens short-lived: they last ___ minutes.

   <details><summary>Answer</summary>

   15 minutes. A refresh token, which *is* stored and can be cancelled, gets a new one.

   </details>

5. <!-- q: open id="243f0c89" -->
   Why does the users table use a unique index on `lower(email)` instead of on `email`?

   <details><summary>Answer</summary>

   So `Ada@Example.com` and `ada@example.com` can't become two accounts. Emails are compared without caring about capitals — the database enforces it even if two sign-ups race past the service's friendly check.

   </details>

## Practice
<!-- bite: 3a103ad4-890d-432f-80f4-4478ca308bca -->

1. In a scratch run, hash `"jollof-is-life"` with `Argon2PasswordHasher` five times, timing with `time.perf_counter()`.
2. Then time SHA-256 (`hashlib.sha256`) over the same text 100,000 times, and work out the per-hash ratio.

**Done when** you can say roughly how many times slower argon2id is than SHA-256 on your laptop (expect thousands), and why that difference protects passwords — and why it must never run un-wrapped on the event loop.

## Before moving on
<!-- bite: c8b120a4-2be2-4e77-8df4-a083ad4750b6 -->

Passwords are hashed with argon2id, we've chosen short-lived tokens plus refresh tokens, and the tables are in place.

But nobody can log in yet. There's no token, nothing signs one, and nothing checks one.

**Next:** [[backend/frameworks/fastapi/04-who-can-do-what/026-authentication-2|Authentication 2: Access and Refresh Tokens]]. Signing and checking JWTs with PyJWT, refresh tokens that rotate and catch thieves, and the auth service behind sign-up and login.

## Related
<!-- bite: 6df0b2e0-4a95-46a6-ac6f-0cb03de7d104 -->

- [[backend/07-auth/01-authentication-1/index|Authentication Flows]] — the idea in any framework
- [[backend/frameworks/fastapi/03-designing-the-api-properly/024-api-docs-2|Previous: API Docs with OpenAPI 2]]

## About this lesson
<!-- bite: 878a16a4-c340-4327-a2e1-9cdda123d7b5 -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/025-authentication-1|Authentication 1]] in FastAPI/Python idiom, and not run. Library decision made aloud: **argon2-cffi direct** — passlib is effectively unmaintained and breaks against current backends, so the maintained reference binding is wrapped in our own two-method class instead. Two Python-specific consequences are taught in place: the hasher is synchronous CPU work (wrapped in `asyncio.to_thread` by the service in part 2, never called bare in async handlers), and PHC defaults are whatever the installed argon2-cffi ships (the lesson records the printed settings rather than pinning them sight-unseen). Migrations added: `006_create_users.sql`, `007_create_refresh_tokens.sql`, `008_orders_belong_to_customers.sql`. Live-check risks: `PasswordHasher(type=Type.ID)` import paths, default PHC parameters (`m/t/p` values in the printed hash), and `VerifyMismatchError`/`InvalidHashError` coverage of the verify wrapper.
- **Level:** Intermediate. Lesson 25, part 1 of 3 on authentication, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers password hashing with argon2id (argon2-cffi direct, and why), sessions versus tokens, and the users and refresh-token tables.
