---
id: 222dac72-44ae-4ce8-98de-091261f28bee
---

# Authentication 2: Access and Refresh Tokens

**An access token is a short-lived, signed piece of text the phone sends with every request; a refresh token is a long-lived, single-use secret it sends only to get a new access token.**

## Before you start
<!-- bite: e8f21012-ca5d-4ad6-8cde-0863ba8c9d24 -->

You should have the password hasher and the `users` and `refresh_tokens` tables from [[backend/frameworks/flask/04-who-can-do-what/025-authentication-1|Authentication 1]].

After this lesson you will be able to:

1. Sign and check access tokens with PyJWT, with the algorithm, issuer and audience pinned.
2. Make refresh tokens that are random, stored only as hashes, and single-use.
3. Build sign-up, log-in, refresh and log-out, with rotation and reuse detection.

## What access and refresh tokens are
<!-- bite: c6ee3086-fa88-457d-94d2-2275246d1ae0 -->

In part 1 we chose tokens and built the tables. So how does a server sign a token nobody can forge, and how does the phone stay logged in for days with a token that lasts only 15 minutes? Together they keep someone logged in for weeks while any one stolen access token is useful for only 15 minutes.

This is part 2 of 3. We sign and check access tokens, make refresh tokens, and write the auth service that hands out both.

## Where we stopped
<!-- bite: a46f38c2-08c1-4904-bc10-034fab7b3cc6 -->

Part 1 left us with hashed passwords and empty tables. Nothing can issue a token yet, and `X-Staff-Key` is still the only lock.

## Terms used in this lesson
<!-- bite: b2919416-0068-465f-9bb5-e1470bc51b82 -->

1. **JWT**: This stands for **JSON Web Token**. It's a token that carries information (like "user 42, role customer, expires at 3pm") plus a signature, so the server can check it wasn't changed without looking anything up.
2. **Access token**: This is a short-lived token (ours lasts 15 minutes) sent with every request.
3. **Refresh token**: This is a long-lived, single-use token used only to get a new access token, so the customer doesn't have to log in every 15 minutes.

## Step 1: signing and checking access tokens
<!-- bite: c44eca24-1b62-46eb-93d0-97a583b02bfe -->

Install PyJWT (the maintained Python JWT library — python-jose's unmaintained state is a risk not worth repeating here):

```bash
uv add pyjwt
```

`app/auth/tokens.py`:

```python
from datetime import datetime, timedelta, timezone
from typing import Literal

import jwt
from pydantic import BaseModel

Role = Literal["customer", "staff", "admin"]

ISSUER = "mama-put-api"
AUDIENCE = "mama-put-app"
ACCESS_TOKEN_MINUTES = 15


class AuthUser(BaseModel):
    id: int
    role: Role


class _Claims(BaseModel):
    sub: str
    role: Role


class AccessTokens:
    def __init__(self, secret: str):
        self._secret = secret

    def sign(self, user: AuthUser) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "sub": str(user.id),
            "role": user.role,
            "iss": ISSUER,
            "aud": AUDIENCE,
            "iat": now,
            "exp": now + timedelta(minutes=ACCESS_TOKEN_MINUTES),
        }
        return jwt.encode(payload, self._secret, algorithm="HS256")

    def verify(self, token: str) -> AuthUser:
        payload = jwt.decode(
            token,
            self._secret,
            algorithms=["HS256"],
            issuer=ISSUER,
            audience=AUDIENCE,
        )
        claims = _Claims.model_validate(payload)
        return AuthUser(id=int(claims.sub), role=claims.role)
```

A JWT is three pieces of base64url joined by dots: a **header** (`{"alg":"HS256","typ":"JWT"}`), a **payload** (`{"sub":"42","role":"customer","exp":...}`) and a **signature**. The signature is made from the first two plus our secret key. Change one letter of the payload (`"role":"admin"`) and the signature no longer matches, so `jwt.decode` raises `InvalidTokenError`. (HS256, a shared secret, is the right pin *at this stage*: one service issues and verifies. When the gateway later verifies tokens with a service's public key, asymmetric signing becomes the conversation — Calling Other Services Safely 3.)

Paste a token into a JWT decoder website and you'll see the payload in plain text. **A JWT is signed, not encrypted.** Never put anything secret in it. A user id and a role are fine.

Each option in `jwt.decode` closes a real hole:

1. **`algorithms=["HS256"]`**: only accept the one algorithm we use. Some old libraries accepted a token that said `"alg": "none"` and skipped the check entirely; PyJWT also refuses `none` unless you ask for it (verified: an `alg=none` token raises `InvalidAlgorithmError` here).
2. **`issuer` and `audience`**: only accept tokens *we* made *for this app*. When there's a second service with its own tokens, this stops one service's tokens working at another.
3. **Expiry**: `jwt.decode` checks `exp` automatically. A token from yesterday is refused (`ExpiredSignatureError`, a subclass of `InvalidTokenError`).

And then we still run the payload through a pydantic claims model. The signature proves *we* made it; the model proves it has the shape our code expects.

The secret goes in `.env`. Make a long random one:

```bash
uv run python -c "import secrets; print(secrets.token_urlsafe(48))"
```

```text
JWT_SECRET=<paste it here>
```

Anyone with this secret can make tokens for any user, including admins. Treat it like the database password. (Its >=32-character requirement is enforced when the auth service is built in Step 3.)

## Step 2: refresh tokens
<!-- bite: c1ba9938-2142-410d-a023-69f384473351 -->

A refresh token doesn't need to carry information, it just needs to be impossible to guess. So it's 32 random bytes, and we keep only its hash:

```python
# app/auth/refresh_tokens.py
import hashlib
import secrets


def new_refresh_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
```

Wait, didn't Step 1 say passwords need slow hashes? For **passwords**, yes, because people choose guessable passwords and an attacker can try millions. A refresh token is 32 *random* bytes: there are more possible tokens than atoms in the planet, so guessing is hopeless however fast the hash. A fast hash is right here, and it lets us look the token up by its hash in one indexed query.

The repositories live in `app/auth/repositories.py` — protocols first, then the psycopg implementations (in-memory twins beside them serve tests, same pattern as menu/orders):

```python
class UsersRepository(Protocol):
    def find_by_email(self, email: str) -> dict | None: ...
    def find_by_id(self, user_id: int) -> dict | None: ...
    def create(self, email: str, name: str, password_hash: str) -> dict: ...
    def update_role(self, user_id: int, role: str) -> dict | None: ...
    def update_password_hash(self, user_id: int, password_hash: str) -> None: ...


class RefreshTokensRepository(Protocol):
    def create(self, user_id: int, token_hash: str, expires_at: datetime) -> None: ...
    def find_by_hash(self, token_hash: str) -> dict | None: ...
    def mark_used(self, token_id: int) -> bool: ...
    def revoke_all_for_user(self, user_id: int) -> None: ...
```

```python
    # PgUsersRepository.create — the friendly duplicate message comes from the index
    try:
        # INSERT ... RETURNING id, email, name, password_hash, role, created_at
        ...
    except psycopg.errors.UniqueViolation:
        raise conflict(
            "email-taken",
            "An account with this email already exists. Try logging in.",
        ) from None
```

And the important refresh method, `mark_used` — recognisable from Data with PostgreSQL 3:

```python
    def mark_used(self, token_id: int) -> bool:
        with self._pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE refresh_tokens SET used_at = now() "
                    "WHERE id = %s AND used_at IS NULL",
                    (token_id,),
                )
                used = cur.rowcount == 1
            conn.commit()
            return used
```

If two requests try to use the same refresh token at the same moment, only one `UPDATE` matches `used_at IS NULL`. The other gets `False`.

## Step 3: the auth service
<!-- bite: 9a727f7c-7640-451f-b1ab-d2a3ae1d54a6 -->

`app/auth/schemas.py` — the door models, with the guard's established shape (400 at the door, Input Validation 1's pinned choice):

```python
import re

from pydantic import BaseModel, ConfigDict, Field, field_validator

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Signup(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    email: str = Field(max_length=254)
    name: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=10, max_length=128)

    @field_validator("email", mode="before")
    @classmethod
    def normalise_email(cls, value):
        value = value.strip().lower() if isinstance(value, str) else value
        if not isinstance(value, str) or not _EMAIL.match(value):
            raise ValueError("Enter a valid email address")
        return value


class Login(BaseModel):
    model_config = ConfigDict(extra="ignore")

    email: str = Field(max_length=254)
    password: str = Field(max_length=128)

    @field_validator("email", mode="before")
    @classmethod
    def normalise_email(cls, value):
        return value.strip().lower() if isinstance(value, str) else value


class Refresh(BaseModel):
    model_config = ConfigDict(extra="ignore")

    refresh_token: str = Field(min_length=20, max_length=200)
```

(The email check is deliberately a simple shape test, not a full RFC parser — this is a door against obvious garbage, and the unique `lower(email)` index is the real duplicate guard. An `email-validator`-backed `EmailStr` is the stricter alternative if you want it; it is an extra dependency for a marginal gain here. Notice the password has a **maximum**, 128: argon2 is deliberately slow, so a 10-megabyte "password" would tie up a worker thread. Length rules: at least 10, at most 128, and no silly "must contain a symbol" rules. Length beats complexity.)

`app/auth/service.py`:

```python
from datetime import datetime, timedelta, timezone

from app.auth.password import Argon2PasswordHasher
from app.auth.refresh_tokens import hash_token, new_refresh_token
from app.auth.repositories import RefreshTokensRepository, UsersRepository
from app.auth.tokens import ACCESS_TOKEN_MINUTES, AccessTokens, AuthUser
from app.shared.errors import AppError, conflict

REFRESH_TOKEN_DAYS = 30


def _wrong_login() -> AppError:
    return AppError("unauthenticated", "wrong-email-or-password",
                    "The email or password is wrong.")


def _bad_refresh(code: str) -> AppError:
    return AppError("unauthenticated", code, "Please log in again.")


class AuthService:
    def __init__(self, users: UsersRepository,
                 refresh_tokens: RefreshTokensRepository,
                 access_tokens: AccessTokens,
                 hasher: Argon2PasswordHasher,
                 dummy_hash: str):
        self._users = users
        self._refresh_tokens = refresh_tokens
        self._access_tokens = access_tokens
        self._hasher = hasher
        self._dummy_hash = dummy_hash

    def _issue_tokens(self, user: dict) -> dict:
        refresh_token = new_refresh_token()
        expires = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_DAYS)
        self._refresh_tokens.create(user["id"], hash_token(refresh_token), expires)
        return {
            "access_token": self._access_tokens.sign(
                AuthUser(id=user["id"], role=user["role"])
            ),
            "refresh_token": refresh_token,
            "expires_in": ACCESS_TOKEN_MINUTES * 60,
        }

    def signup(self, email: str, name: str, password: str) -> dict:
        if self._users.find_by_email(email) is not None:
            raise conflict(
                "email-taken",
                "An account with this email already exists. Try logging in.",
            )
        user = self._users.create(email, name, self._hasher.hash(password))
        return self._issue_tokens(user)

    def login(self, email: str, password: str) -> dict:
        user = self._users.find_by_email(email)
        password_ok = self._hasher.verify(
            user["password_hash"] if user else self._dummy_hash, password
        )
        if user is None or not password_ok:
            raise _wrong_login()
        if self._hasher.needs_rehash(user["password_hash"]):
            self._users.update_password_hash(
                user["id"], self._hasher.hash(password)
            )
        return self._issue_tokens(user)

    def refresh(self, refresh_token: str) -> dict:
        record = self._refresh_tokens.find_by_hash(hash_token(refresh_token))
        if (
            record is None
            or record["revoked_at"] is not None
            or record["expires_at"] <= datetime.now(timezone.utc)
        ):
            raise _bad_refresh("invalid-refresh-token")
        if not self._refresh_tokens.mark_used(record["id"]):
            self._refresh_tokens.revoke_all_for_user(record["user_id"])
            raise _bad_refresh("refresh-token-reused")
        user = self._users.find_by_id(record["user_id"])
        if user is None:
            raise _bad_refresh("invalid-refresh-token")
        return self._issue_tokens(user)

    def logout(self, refresh_token: str) -> None:
        record = self._refresh_tokens.find_by_hash(hash_token(refresh_token))
        if record is not None:
            self._refresh_tokens.revoke_all_for_user(record["user_id"])
```

Four careful decisions are hiding in there. Each one is a real attack being stopped.

**1. Login never says which part was wrong.** "No account with that email" tells an attacker which emails are customers. So both cases give the same answer: "The email or password is wrong."

**2. Login takes the same time either way.** If the email doesn't exist and we answered straight away, it would reply in 2 ms; a real account with a wrong password takes about 60 ms, because argon2 runs. An attacker can *time* the answer and learn which emails exist anyway. So when there's no user, we still run `verify` against a **dummy hash**, made once at startup (`hasher.hash("not-a-real-password")` in the factory below). Both paths take the same time. (In threaded Flask the cost is a worker thread held for ~60 ms either way — the dummy verify is not wasted work, it is the price of the answer not leaking.)

**3. Refresh tokens are single-use, and they rotate.** Every refresh gives back a *new* refresh token and marks the old one used. So a stolen refresh token stops working the moment the real app uses it.

**4. Reuse means theft.** If a refresh token that's *already been used* comes back, two people have it: the real app and a thief. We can't tell which is which, so we revoke **every** refresh token that user has. Both get logged out; the real customer logs in again with their password, and the thief can't. This is called **refresh token rotation with reuse detection**.

And signup checks for an existing email for a friendly message, but there's still a tiny race (two signups with the same email at the same moment). The unique index catches it: the repository maps Postgres error `23505` ("unique violation") to the same `email-taken` conflict, just like we mapped `23503` in Data with PostgreSQL 2.

The factory that builds it (in `build_services()`, beside the other services; the secret length is enforced here, where the env is read):

```python
def build_auth_service(pool) -> AuthService:
    secret = os.environ["JWT_SECRET"]
    if len(secret) < 32:
        raise RuntimeError("JWT_SECRET must be set, at least 32 characters")
    hasher = Argon2PasswordHasher()
    return AuthService(
        users=PgUsersRepository(pool),
        refresh_tokens=PgRefreshTokensRepository(pool),
        access_tokens=AccessTokens(secret),
        hasher=hasher,
        dummy_hash=hasher.hash("not-a-real-password"),
    )
```

## Seeing the two tokens
<!-- bite: 962b5806-f6c8-4469-9b95-7d066663df94 -->

Here is the life of both tokens, including what happens when a thief replays an old refresh token.

![Access and refresh tokens: login gives a 15-minute signed access token (expiresIn 900) and a 30-day refresh token stored as a SHA-256 hash; every request sends the access token; refreshing marks the old refresh token used and gives a new pair; replaying the old refresh token revokes every refresh token for that user with 401 refresh-token-reused](../../../images/fl-token-refresh.svg)

## The Python in this lesson
<!-- bite: 8d9a74ff-e497-4b9d-aa93-ea90651e4840 -->

1. **`jwt.encode(payload, secret, algorithm="HS256")`**: PyJWT both signs and serialises in one call, returning the compact three-part token text. Datetime values in the payload (`iat`, `exp`) are converted to epoch seconds by PyJWT.
2. **`jwt.decode(token, key, algorithms=[...], issuer=..., audience=...)`**: Verification with the expectations spelled out. Anything off — signature, algorithm, issuer, audience, expiry — raises a subclass of `InvalidTokenError`, which part 3's hook maps to our 401.
3. **`user["password_hash"] if user else self._dummy_hash`**: The dummy-hash selection in one expression: the real hash if a user was found, the precomputed dummy otherwise, so `verify` runs full-cost on both paths.
4. **`self._hasher.needs_rehash(...)` after a successful login**: Transparent hash upgrade. The settings inside the stored PHC string are compared with current defaults; if stale, the just-presented password is re-hashed at the new settings and stored — the user notices nothing, the database converges.
5. **`secrets.token_urlsafe(32)`**: The standard library's CSPRNG token generator. 32 bytes, URL-safe text — this is the refresh token the client holds; only its SHA-256 hex digest (`hash_token`) ever reaches the database.

## Your project so far
<!-- bite: 4a8b647d-a091-44e3-bb73-c0730784cdfa -->

```text
mama-put/
├── .env                          ← now also JWT_SECRET (32+ random chars)
├── migrations/
│   ├── 001 … 005
│   ├── 006_create_users.sql
│   ├── 007_create_refresh_tokens.sql
│   └── 008_orders_belong_to_customers.sql
└── app/
    └── auth/
        ├── password.py           ← argon2id hasher (from part 1)
        ├── tokens.py             ← NEW: AccessTokens (HS256, pinned iss/aud), AuthUser
        ├── refresh_tokens.py     ← NEW: random tokens and their SHA-256 hashes
        ├── schemas.py            ← NEW: Signup, Login, Refresh (door models)
        ├── repositories.py       ← NEW: Users/RefreshTokens protocols + psycopg implementations
        └── service.py            ← NEW: signup, login (dummy hash + rehash), refresh rotation, logout
```

Only `auth/` changed. No route calls the service yet; part 3 adds the routes and the current-user hook.

## Common mistakes
<!-- bite: 2eadeb90-7ecd-4e5b-b47e-732e2e73f68b -->

1. **"No account with that email."** It tells attackers who your customers are. One message for both cases, and the same timing.
2. **Secrets in JWTs.** They're readable by anyone. Ids and roles only.
3. **Accepting any algorithm, issuer or audience.** Pin all three in `jwt.decode`.
4. **Long-lived access tokens.** A stolen 30-day token is a 30-day problem. Keep access short and refresh with rotation.
5. **Refresh tokens stored in plain text.** Store their hashes.
6. **A weak or committed `JWT_SECRET`.** Anyone with it can become admin. Long, random, in `.env`, never in git.

## Check your understanding
<!-- bite: 4ab77559-889b-4805-8ae8-dc8d29474622 -->

Try each one before you open the answer.

1. <!-- q: open id="bd863fcc" -->
   Why does Mama Put use argon2 for passwords but plain SHA-256 for refresh tokens?

   <details><summary>Answer</summary>

   Passwords are chosen by people and often guessable, so each guess must be slow and expensive. Refresh tokens are 32 random bytes, impossible to guess however fast the hash, so a fast hash is fine and lets us look them up quickly by an indexed column.

   </details>

2. <!-- q: open id="cade4f58" -->
   A thief copies Ada's refresh token. Ada's app refreshes first. What happens when the thief tries to use it?

   <details><summary>Answer</summary>

   Ada's refresh marked that token used and gave her a new one. The thief's attempt finds a used token (`mark_used` returns False), so it's treated as theft: every refresh token for Ada is revoked and the thief gets 401 `refresh-token-reused`. Ada logs in again with her password; the thief can't.

   </details>

3. <!-- q: mcq id="ae8b9442" -->
   Someone decodes their access token, changes `"role":"customer"` to `"role":"admin"`, and sends it. What happens?

   - [x] 401 invalid-token: the signature no longer matches
   - [ ] They become an admin until the token expires
   - [ ] 400, because the role isn't in the schema
   - [ ] It works until the next refresh

   <details><summary>Answer</summary>

   The signature no longer matches the changed payload, so `jwt.decode` raises `InvalidTokenError`. Without the secret, nobody can sign the changed token.

   </details>

4. <!-- q: open id="d9885c69" -->
   Why does login run `verify` against a dummy hash when there's no user with that email?

   <details><summary>Answer</summary>

   So "no such email" and "wrong password" take the same time (~60 ms of argon2 work on a worker thread either way). Otherwise an attacker could time the answers and learn which emails have accounts.

   </details>

5. <!-- q: exact id="779ba2f3" answer="900" -->
   An access token lasts 15 minutes. What number does the login response give as `expires_in`, in seconds?

   <details><summary>Answer</summary>

   15 × 60 = 900.

   </details>

6. <!-- q: mcq id="ed865507" -->
   A stored password hash shows `$argon2id$v=19$m=19456,t=2,p=1$…` — weaker than today's defaults. What should login do after a successful verify?

   - [x] Re-hash the just-presented password at current settings and store it (`check_needs_rehash` says yes) — a transparent upgrade on login
   - [ ] Refuse the login until the user resets their password
   - [ ] Keep the old hash forever; settings are cosmetic
   - [ ] Hash the stored hash again with the new settings

   <details><summary>Answer</summary>

   Upgrading on login is the standard move: the password is only ever available in clear at login, so that is the moment to re-hash it stronger. `check_needs_rehash` compares the PHC settings inside the stored string against current defaults.

   </details>

## Practice
<!-- bite: 3aa692a8-2ebc-44e7-bab8-db31670f556a -->

1. In a scratch file, sign an access token for user 1 with `AccessTokens`, then split it at the dots and base64url-decode the middle part.
2. Change one character of the token and `verify` it.

**Done when** the decoded middle shows the user id and role in plain JSON (which is why secrets never go in a JWT), and the changed token is rejected.

## Before moving on
<!-- bite: 23bb4585-e6ba-417b-a531-42a8a77b8fa5 -->

We can sign up, log in, refresh with rotation, catch a stolen refresh token, and log out, all inside the auth service.

But no route calls it, and no request carries a user yet. `POST /orders` still has no idea who's ordering.

**Next:** [[backend/frameworks/flask/04-who-can-do-what/027-authentication-3|Authentication 3: The Current User and the Routes]]. A hook that puts the user on every request as `g.current_user`, and the routes that tie it all together.

## Related
<!-- bite: a2338f1b-51d3-452f-8e30-3bd8a6df9535 -->

- [[backend/07-auth/03-authentication-3/index|Authentication 3]] in the core: signed tokens in any framework
- [[backend/frameworks/flask/04-who-can-do-what/025-authentication-1|Previous: Authentication 1]]

## About this lesson
<!-- bite: 319fa1b0-b926-4869-8270-0e2e626f8b71 -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/026-authentication-2|Authentication 2]] in Flask idiom (PyJWT pinned HS256, sync auth service with dummy-hash timing and `check_needs_rehash` upgrade), and not run as a whole. Verified in scratch while writing against PyJWT 2.15.1: tampered payloads refused (`DecodeError`), `alg=none` refused (`InvalidAlgorithmError`), expired tokens refused (`ExpiredSignatureError`), dummy-hash timing parity by construction, and the `mark_used` atomic single-use shape from [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|lesson 013]]. The `uv add pyjwt` command, secret generation, and the full signup→refresh→reuse walk are on this batch's live-check list; scratch Postgres ran on `postgres:16-alpine`, lessons pin `postgres:17`.
- **Level:** Intermediate → Advanced. Part 2 of 3 on authentication, in [[backend/frameworks/flask/index|Flask]]. Covers signing and verifying JWTs with PyJWT (pinned algorithm, issuer and audience), random refresh tokens stored as hashes, rotation with reuse detection, dummy-hash login timing, transparent rehash upgrades, and the sync auth service.
