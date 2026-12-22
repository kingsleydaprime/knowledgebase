---
id: 82ecd3c2-bea9-49f5-af05-ffbeb5f7cc91
---

# Authentication 1: Passwords, Sessions and Tokens

**Authentication is how your backend finds out *who* is making a request: the customer proves who they are once, by logging in, and from then on every request carries proof that it comes from them.**

## Before you start
<!-- bite: 0d81eb0d-bc0a-4f32-8c64-12554f46430a -->

You should have the documented v1 and v2 API from [[backend/frameworks/flask/03-designing-the-api-properly/024-api-docs-2|API Docs with OpenAPI 2]], on Postgres.

After this lesson you will be able to:

1. Store passwords safely, so even a stolen database doesn't give away anyone's password — and say why argon2-cffi direct, not passlib and not Werkzeug's built-in scrypt.
2. Explain sessions and tokens, and choose between them for this API (including what Flask's own cookie session actually is underneath).
3. Create the users and refresh-token tables that the rest of authentication needs.

## What authentication is
<!-- bite: 8c7321a4-4fc9-49a0-ae2a-838399739676 -->

Our API's only lock is one shared key, `jollof123`, that every cook knows and that never expires. So how does a backend find out *who* is calling, and keep passwords safe even if the database is stolen? Every app you've ever logged into does this. You type your email and password once, and after that the app just *knows* it's you, on every screen, for days, until you log out or it asks you to log in again.

This is part 1 of 3. Here we store passwords properly, choose between sessions and tokens, and create the tables. Part 2 signs and refreshes tokens; part 3 puts the logged-in user on every request.

## Where we stopped
<!-- bite: 94b5b1a4-933e-4115-b43e-221dc7b46ddd -->

API Docs with OpenAPI 2 ended by looking at our only "security": `X-Staff-Key: jollof123`, still guarding the menu write routes through `kitchen_only`.

1. It's **one shared secret**. Every cook knows it. When a cook leaves, every other cook needs a new key.
2. It **never expires**. Anyone who sees it once, in a log or over a shoulder, has it forever.
3. **Customers have no accounts.** Anyone can place an order, and nothing records whose order it is.

From this lesson, every order belongs to a customer, and the API knows which customer is calling. (Who is *allowed* to do what, like "only staff can change the menu" and "you can only see your own orders", is authorization. Here we first need to know who's who.)

## Think of it like this
<!-- bite: 00263669-fbd0-42d2-87ab-689994d776fa -->

When you first join Mama Put's regulars, you show your face and give your name (signing up). She writes you in her book. Next time, you show your face again and she checks the book (logging in).

But showing your face for every single plate would be slow. So once she recognises you, she gives you a **wristband** for the day. Every time you order, you just show the wristband. It's only good until evening (it **expires**), so if you lose it, nobody can use it for long.

At the end of the day, you can trade your wristband for a fresh one without showing your face again, as long as you also hand in a special **token card** she gave you. Each card can only be traded once.

The wristband is an **access token**. The card is a **refresh token**.

**Where the picture stops working.** Mama can see if someone else is wearing your wristband. A server can't: whoever holds a valid token *is* you, as far as the server knows. That's why tokens expire quickly and must be kept secret.

## Terms used in authentication
<!-- bite: 10712ca0-6ff5-47e2-9c37-e71e69e0baea -->

1. **Authentication**: This is also written **authn**. It's proving who you are. Logging in is authentication.
2. **Authorization**: This is also written **authz**. It's deciding what you're allowed to do, once we know who you are. That's Authorization 1 and 2.
3. **Credential**: This is the thing you prove yourself with. Here, an email and a password.
4. **Password hash**: This is a scrambled version of a password, made by a one-way function. You can check a password against it, but you can't turn it back into the password. We store hashes, **never** passwords.
5. **Session**: This is a record kept somewhere saying "this client belongs to Ada", with a random session ID the client sends back, usually in a cookie. Flask's built-in cookie session is the client-side kind — the data lives *in the cookie*, signed by itsdangerous, not on a server.
6. **Token**: This is a piece of text the *client* keeps and sends with every request, usually in the `Authorization: Bearer <token>` header.

## Step 1: never store passwords — and choose the hasher out loud
<!-- bite: 7e612977-af5b-49b3-91ed-3aa07766cc7b -->

Here's the rule everything else rests on: **if your database is stolen, nobody's password should come with it.** People reuse passwords. If Ada's Mama Put password is also her email password, a leak from us empties her bank account.

So we store a **hash**. And not just any hash: a *slow* one designed for passwords. Fast hashes like SHA-256 are built to run billions of times a second, which is exactly what an attacker guessing passwords wants. Password hashes like **argon2** are deliberately slow and memory-hungry, so each guess costs real time and real memory, and they add a random **salt** to each hash, so two people with the same password get different hashes.

Three Python ways to make that hash, and this subject picks the first — argued, not assumed:

1. **`argon2-cffi` direct (this subject).** The reference implementation's own binding, maintained, with the settings *inside* the PHC string and a `check_needs_rehash` upgrade path (below). This is the same choice the Express and FastAPI subjects made, and the PHC story (`$argon2id$v=19$m=65536,t=3,p=4$…`) reads identically in every subject's database.
2. **Werkzeug's built-in `generate_password_hash`/`check_password_hash` (the honest loser).** Zero new dependencies, genuinely Flask-native underneath, and its current default is **scrypt** (`scrypt:32768:8:1$…`, verified while writing) — a respectable password hash, not a toy. The transparent upgrade path exists: on a successful check you can detect the stored method prefix and re-hash with a stronger one for next time. It loses on two counts: scrypt parameters in Werkzeug's string are configurable but the *ecosystem story* (OWASP-first recommendation, PHC portability, the settings vocabulary `m/t/p` every sibling subject shares) is argon2's; and Werkzeug's API gives you `check_password_hash` returning a bool — no `check_needs_rehash` equivalent, so the upgrade detection is string-prefix homework you write yourself. In a Flask-only project with no cross-subject database, Werkzeug native is a defensible pick. Here, consistency wins.
3. **`passlib` (rejected outright).** The old wrapper library is effectively unmaintained and breaks against current bcrypt/argon2 backends at runtime. Reaching for it out of habit is how a login route becomes tomorrow's incident.

```bash
uv add argon2-cffi
```

`app/auth/password.py`:

```python
from argon2 import PasswordHasher as _Argon2Hasher
from argon2.exceptions import VerificationError


class Argon2PasswordHasher:
    """The only hasher the auth service sees. Sync by design (see the cost note)."""

    def __init__(self):
        self._hasher = _Argon2Hasher()

    def hash(self, password: str) -> str:
        return self._hasher.hash(password)

    def verify(self, stored_hash: str, password: str) -> bool:
        try:
            return self._hasher.verify(stored_hash, password)
        except VerificationError:
            return False

    def needs_rehash(self, stored_hash: str) -> bool:
        return self._hasher.check_needs_rehash(stored_hash)
```

Try it in a scratch file before wiring anything:

```python
import time

from app.auth.password import Argon2PasswordHasher

hasher = Argon2PasswordHasher()
started = time.perf_counter()
digest = hasher.hash("jollof-is-life")
print(digest)
# $argon2id$v=19$m=65536,t=3,p=4$<random salt>$<hash>
print(f"hash took {(time.perf_counter() - started) * 1000:.0f} ms")

print(hasher.verify(digest, "jollof-is-life"))  # True
print(hasher.verify(digest, "jollof-is-lyf"))   # False
print(hasher.needs_rehash(digest))              # False (defaults are current)
```

Run the hash line twice. Predict: are the two hashes the same? They're different every time, because the salt is random. Yet `verify` works for both, because the salt and the settings are stored *inside* the hash text (`m=65536,t=3,p=4` means 64 MB of memory, 3 passes, 4 lanes — argon2-cffi's defaults; record what your installed version prints). That's also why a hasher is a dependency: in tests we can pass a fast fake with the same two methods.

**The sync cost note, Flask-shaped.** argon2-cffi's work is synchronous CPU work — roughly 50–100 ms per hash/verify on a laptop like this one (63 ms measured while writing, against ~0.01 ms for SHA-256: thousands of times slower, on purpose). In FastAPI that cost had to hide in a thread pool so it wouldn't freeze the event loop. In Flask there is no loop to freeze — a login occupies one worker thread for its ~60 ms, which is honest, visible capacity arithmetic: one thread does roughly 15 hashes a second; four gunicorn workers at one thread each, roughly 60 logins a second before hashing itself becomes the bottleneck. Rate limiting (Security 1) caps attempts far below that. The cost is the defence; the job is to budget it knowingly, not to hide it.

**Upgrade path.** `check_needs_rehash` compares the stored settings against current defaults. Part 2's login uses it: after a successful verify, if the stored hash is outdated, re-hash the just-presented password and store the new one — transparent upgrade on login, no password-reset campaign needed when defaults rise.

![Storing passwords: at sign-up argon2id mixes the password with a random salt into a slow one-way PHC hash (settings and salt inside the stored text) in users.password_hash; at login verify checks the typed password against that hash and gives true or false](../../../images/fl-password-hash.svg)

## Step 2: sessions or tokens?
<!-- bite: a990dd00-49cf-43b9-916e-03f0d2c36d65 -->

Once Ada has logged in, how does the next request prove it's her? Two main ways:

**Sessions.** The server creates a record ("session `a8f3...` belongs to user 42"), stores it (in Postgres or Redis), and gives the browser the random ID in a cookie. Every request sends the cookie, and the server looks the session up.

1. Easy to end: delete the record and that login is over, immediately.
2. Needs a lookup on every request.
3. Fits websites best, because browsers send cookies automatically.

**Tokens (JWTs).** The server signs a small message ("user 42, customer, expires 15:00") and gives it to the client. Every request sends it in a header. The server checks the signature, with no lookup.

1. No lookup per request, and any service with the key can check it, which matters when we add a second service in Splitting Out a Microservice 1.
2. Fits phone apps and other programs best.
3. Hard to end early: a signed token stays valid until it expires, even if you change your mind.

A Flask-specific wrinkle belongs here, because "just use Flask sessions" sounds free until you look inside: **Flask's built-in session is a client-side cookie.** There is no server-side session store in Flask itself. The cookie's contents are serialised and signed with **itsdangerous** (the same library that signs Flask's other cookies), so the *server* remembers nothing — the client carries the data, tamper-evident but readable by its owner, size-limited by browsers, and impossible to revoke early because there is no record to delete. That is a fine tool for a server-rendered browser site holding a flash message or a cart. For this API it is the wrong shape three times over: Mama Put's main client is a **phone app**, which does not send browser cookies at all (and a phone-app-only API gains nothing from the cookie machinery except CSRF exposure to defend); a JSON API wants statelessness across the coming second service; and "revoke this login now" must be possible, which client-side cookies cannot do. So: **PyJWT bearer tokens**, short-lived access plus stored refresh — the consistent choice with the sibling subjects.

Mama Put's main client is a **phone app**, and we'll soon have more than one service. So we use tokens, and we fix their weakness by making them **short-lived**: an access token lasts 15 minutes. To avoid logging in every 15 minutes, the app also gets a **refresh token** that we *do* store, so we can cancel it. That pair (short JWT plus stored, cancellable refresh token) gives most of the benefits of both.

(If you were building a website only, sessions with an `httpOnly` cookie are often the simpler, better choice. Flask's signed cookie session is the built-in version; a server-side store is an extension. Neither choice is wrong. Choose for your clients — and in Flask, know which kind of "session" you actually invoked.)

## Step 3: the tables
<!-- bite: a90efab9-35f8-47e0-895d-427f348cc2da -->

Migrations continue this subject's sequence. `migrations/006_create_users.sql`:

```sql
CREATE TABLE users (
  id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  email         text NOT NULL,
  name          text NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
  password_hash text NOT NULL,
  role          text NOT NULL DEFAULT 'customer' CHECK (role IN ('customer', 'staff', 'admin')),
  created_at    timestamptz(3) NOT NULL DEFAULT now()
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

`customer_id` can be empty because the orders placed before this lesson have no customer. Every new order will have one (part 3 wires it).

Notice `refresh_tokens` stores a **hash** of the token too, not the token. If the table leaks, the tokens in it are useless.

## Your project so far
<!-- bite: 47a1af26-5482-438a-ba85-f4a026ae1b3d -->

```text
mama-put/
├── pyproject.toml                ← now also depends on argon2-cffi
├── migrations/
│   ├── 001 … 005
│   ├── 006_create_users.sql            ← NEW: users, roles, unique lower(email)
│   ├── 007_create_refresh_tokens.sql   ← NEW: hashed, expiring, single-use refresh tokens
│   └── 008_orders_belong_to_customers.sql ← NEW: orders.customer_id
└── app/
    └── auth/
        └── password.py           ← NEW: Argon2PasswordHasher (hash / verify / needs_rehash)
```

Only the new files are shown. Nothing uses them yet; part 2 builds the tokens and the auth service.

## Common mistakes
<!-- bite: 1244851e-7376-41bd-96f8-9e53a7177837 -->

1. **Storing passwords, or fast hashes of them.** Use argon2id (or Werkzeug's scrypt if you chose it deliberately). Never MD5, SHA-1 or plain SHA-256 for passwords.
2. **No maximum password length.** A huge password makes argon2 eat your CPU. Cap it (part 2's schemas do: 128).
3. **Reaching for passlib out of habit.** Unmaintained wrappers break against current backends at runtime. argon2-cffi direct is the maintained path.
4. **Assuming Flask's cookie session is server-side.** It is client-side, itsdangerous-signed, and unrevocable. Know which session you invoked.

## Check your understanding
<!-- bite: 6c4fba31-09e7-4f9f-b7a7-a5a8d8fde048 -->

Try each one before you open the answer.

1. <!-- q: mcq id="83d1b3c9" -->
   Which of these should store Mama Put's customers' passwords?

   - [x] argon2id, via argon2-cffi
   - [ ] SHA-256
   - [ ] MD5
   - [ ] The password itself, encrypted with a key in .env

   <details><summary>Answer</summary>

   Password hashes must be slow, so each guess costs an attacker real time and memory. argon2id is built for that; MD5, SHA-1 and SHA-256 are built to be fast. (Werkzeug's built-in scrypt would also be respectable here — it lost on ecosystem consistency and the `check_needs_rehash` upgrade path, argued in Step 1, not on safety.)

   </details>

2. <!-- q: mcq id="7613e816" -->
   You hash the same password twice with argon2id. Are the two hashes the same?

   - [x] No; each has a different random salt, and verify works for both
   - [ ] Yes; the same password always gives the same hash
   - [ ] No, and only the first one can be verified
   - [ ] Yes, unless the server restarted

   <details><summary>Answer</summary>

   The salt is random each time, so the hashes differ. `verify` still works for both, because the salt and settings are stored inside the hash string.

   </details>

3. <!-- q: open id="9bd3dfda" -->
   Mama Put's main client is a phone app, and a second service is coming later. Why does that point to tokens rather than Flask's built-in cookie sessions?

   <details><summary>Answer</summary>

   Phone apps don't send browser cookies (and cookie sessions bring CSRF surface a JSON API doesn't need), a signed token can be checked by any service holding the key without a shared session store, and Flask's own session is client-side signed data — readable by its owner and impossible to revoke early, because there is no server record to delete.

   </details>

4. <!-- q: gap id="b715d95b" answers="15|fifteen" -->
   The weakness of a signed token is that it stays valid until it expires, so Mama Put keeps access tokens short-lived: they last ___ minutes.

   <details><summary>Answer</summary>

   15 minutes. A refresh token, which *is* stored and can be cancelled, gets a new one.

   </details>

5. <!-- q: open id="7164737b" -->
   Why does the users table use a unique index on `lower(email)` instead of on `email`?

   <details><summary>Answer</summary>

   So `Ada@Example.com` and `ada@example.com` can't become two accounts. Emails are compared without caring about capitals.

   </details>

6. <!-- q: exact id="7a295e1e" answer="63" accept="50|60|64|16" -->
   Measured on the writing machine, one argon2id hash at defaults took about how many milliseconds?

   <details><summary>Answer</summary>

   About 63 ms (expect roughly 50–100 ms on a laptop; SHA-256 of the same text took about 0.01 ms). That deliberate slowness is the defence — and the capacity cost: one worker thread does roughly 15 hashes a second.

   </details>

## Practice
<!-- bite: 8a1383c0-f23c-4bed-8c5e-803f80410c03 -->

1. In a scratch file, hash `"jollof-is-life"` with `Argon2PasswordHasher` five times, timing each with `time.perf_counter()`.
2. Time five SHA-256 hashes of the same text (`hashlib.sha256`).

**Done when** you can say roughly how many times slower argon2id is than SHA-256 on your machine (expect thousands), and what that means for how many logins one worker thread can serve per second.

## Before moving on
<!-- bite: 88ffc312-6a5f-4dac-9dc0-5fa46475a732 -->

Passwords are hashed with argon2id, we've chosen short-lived tokens plus refresh tokens — and said why Flask's cookie session is not that choice — and the tables are in place.

But nobody can log in yet. There's no token, nothing signs one, and nothing checks one.

**Next:** [[backend/frameworks/flask/04-who-can-do-what/026-authentication-2|Authentication 2: Access and Refresh Tokens]]. Signing and checking JWTs with PyJWT, refresh tokens that rotate and catch thieves, and the auth service behind sign-up and login.

## Related
<!-- bite: f8dcc2db-b4f7-45d0-ac62-dacbcf9185ca -->

- [[backend/07-auth/01-authentication-1/index|Authentication Flows]]: the idea in any framework
- [[backend/frameworks/flask/03-designing-the-api-properly/024-api-docs-2|Previous: API Docs with OpenAPI 2]]

## About this lesson
<!-- bite: 2f7dece2-1ab8-481d-851b-9bba3da9b1cb -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/025-authentication-1|Authentication 1]] in Flask idiom (argon2-cffi direct chosen aloud over Werkzeug's scrypt built-in and passlib, with the sync-thread capacity arithmetic), and not run as a whole. Verified in scratch while writing against argon2-cffi 25.1.0: PHC format, `check_needs_rehash` (the current method name), verify-mismatch behaviour, ~63 ms hash time, and Werkzeug's `scrypt:32768:8:1` default for the honest comparison. The `uv add argon2-cffi` command and migration runs are on this batch's live-check list; scratch Postgres ran on `postgres:16-alpine`, lessons pin `postgres:17`.
- **Level:** Intermediate. Lesson 25, part 1 of 3 on authentication, in [[backend/frameworks/flask/index|Flask]]. Covers password hashing with argon2-cffi (chosen over Werkzeug scrypt and passlib, with sync worker-thread cost), sessions versus tokens including what Flask's itsdangerous cookie session really is, and the users and refresh-token tables.
