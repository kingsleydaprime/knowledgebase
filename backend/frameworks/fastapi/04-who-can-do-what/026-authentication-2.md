---
id: 4604565f-6b4d-4219-a8d9-511f8b92e81c
---

# Authentication 2: Access and Refresh Tokens

**An access token is a short-lived, signed piece of text the phone sends with every request; a refresh token is a long-lived, single-use secret it sends only to get a new access token.**

## Before you start
<!-- bite: 364a3064-af7d-457b-9db0-65644ddd935a -->

You should have the password hasher and the `users` and `refresh_tokens` tables from [[backend/frameworks/fastapi/04-who-can-do-what/025-authentication-1|Authentication 1]].

After this lesson you will be able to:

1. Sign and check access tokens with a pinned algorithm, issuer and audience.
2. Make refresh tokens that are random, stored only as hashes, and single-use.
3. Build sign-up, log-in, refresh and log-out, with rotation and reuse detection.

## What access and refresh tokens are
<!-- bite: 8ab932cc-5eb5-43c2-9dde-1161495c84ed -->

In part 1 we chose tokens and built the tables. So how does a server sign a token nobody can forge, and how does the phone stay logged in for days with a token that lasts only 15 minutes? Together they keep someone logged in for weeks while any one stolen access token is useful for only 15 minutes.

This is part 2 of 3. We sign and check access tokens, make refresh tokens, and write the auth service that hands out both.

## Where we stopped
<!-- bite: 886ca56d-dc1b-45af-b652-d3e606187ed6 -->

Part 1 left us with hashed passwords and empty tables. Nothing can issue a token yet, and `X-Staff-Key` is still the only lock.

## Terms used in this lesson
<!-- bite: 9bf2c69f-6568-4640-914c-be29e1fbd067 -->

1. **JWT**: This stands for **JSON Web Token**. It's a token that carries information (like "user 42, role customer, expires at 3pm") plus a signature, so the server can check it wasn't changed without looking anything up.
2. **Access token**: This is a short-lived token (ours lasts 15 minutes) sent with every request.
3. **Refresh token**: This is a long-lived, single-use token used only to get a new access token, so the customer doesn't have to log in every 15 minutes.
4. **Rotation**: This is issuing a new refresh token on every use and retiring the old one, so a stolen token works at most until the real app's next refresh.

## Step 1: signing and checking access tokens
<!-- bite: 7afae433-cafe-4d56-a9b9-013fb687cf85 -->

The JWT library choice, made aloud: Python has two common ones. **`python-jose`** is effectively unmaintained for new work — long gaps between releases while its dependency surface (crypto backends with known advisories) kept moving underneath it. **`PyJWT`** is the maintained one, with explicit algorithm pinning as a first-class option. So this subject uses PyJWT:

```bash
uv add pyjwt
```

`app/auth/models.py` — the shared shapes first:

```python
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, Field, field_validator

Role = Literal["customer", "staff", "admin"]


@dataclass(frozen=True)
class AuthUser:
    id: int
    role: Role


@dataclass(frozen=True)
class UserRecord:
    id: int
    email: str
    name: str
    password_hash: str
    role: Role


class SignupIn(BaseModel):
    email: str = Field(max_length=254)
    name: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=10, max_length=128)

    @field_validator("email")
    @classmethod
    def _normalise_email(cls, value: str) -> str:
        value = value.strip().lower()
        if "@" not in value or "." not in value.rsplit("@", 1)[-1]:
            raise ValueError("Enter a valid email address")
        return value


class LoginIn(BaseModel):
    email: str = Field(max_length=254)
    password: str = Field(max_length=128)


class RefreshIn(BaseModel):
    refresh_token: str = Field(min_length=20, max_length=200)


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    expires_in: int
```

Notice the password has a **maximum**, 128. argon2 is deliberately slow, so a 10-megabyte "password" would tie up the server. Length rules: at least 10, at most 128, and no silly "must contain a symbol" rules. Length beats complexity. (The email check here is deliberately small — presence of `@` and a dot in the domain — because this lesson is about tokens; a production service would use a fuller validator. The important part is normalising to lowercase before the database's `lower(email)` index ever sees it.)

`app/auth/tokens.py`:

```python
from datetime import datetime, timedelta, timezone

import jwt
from jwt.exceptions import InvalidTokenError
from pydantic import BaseModel

from app.auth.models import AuthUser, Role

ISSUER = "mama-put-api"
AUDIENCE = "mama-put-app"
ACCESS_TOKEN_MINUTES = 15


class Claims(BaseModel):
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
        claims = Claims.model_validate(payload)
        return AuthUser(id=int(claims.sub), role=claims.role)


def create_access_tokens(secret: str) -> AccessTokens:
    return AccessTokens(secret)
```

A JWT is three pieces of base64url joined by dots: a **header** (`{"alg":"HS256","typ":"JWT"}`), a **payload** (`{"sub":"42","role":"customer","exp":...}`) and a **signature**. The signature is made from the first two plus our secret key. Change one letter of the payload (`"role":"admin"`) and the signature no longer matches, so `jwt.decode` raises `InvalidTokenError`.

Paste a token into a JWT decoder website and you'll see the payload in plain text. **A JWT is signed, not encrypted.** Never put anything secret in it. A user id and a role are fine.

Each option in `jwt.decode` closes a real hole:

1. **`algorithms=["HS256"]`**: only accept the one algorithm we use. Some old libraries accepted a token that said `"alg": "none"` and skipped the check entirely; PyJWT also refuses `none` unless you ask for it.
2. **`issuer` and `audience`**: only accept tokens *we* made *for this app*. When there's a second service with its own tokens, this stops one service's tokens working at another.
3. **Expiry**: `jwt.decode` checks `exp` automatically. A token from yesterday is refused.

And then we still run the payload through the `Claims` model. The signature proves *we* made it; Pydantic proves it has the shape our code expects. (`sub` is text in JWT by spec, hence `int(claims.sub)` at the boundary — our IDs are ints everywhere else.)

The secret goes in `.env`. Make a long random one:

```bash
uv run python -c "import secrets; print(secrets.token_urlsafe(32))"
```

```text
JWT_SECRET=<paste it here>
```

Anyone with this secret can make tokens for any user, including admins. Treat it like the database password.

## Step 2: refresh tokens
<!-- bite: cf70b49a-a31b-483a-9491-1153587f8fc4 -->

A refresh token doesn't need to carry information, it just needs to be impossible to guess. So it's 32 random bytes, and we keep only its hash. `app/auth/refresh_tokens.py`:

```python
import hashlib
import secrets


def new_refresh_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
```

Wait, didn't part 1 say "never use a fast hash"? For **passwords**, yes, because people choose guessable passwords and an attacker can try millions. A refresh token is 32 *random* bytes: there are more possible tokens than atoms in the planet, so guessing is hopeless however fast the hash. A fast hash is right here, and it lets us look the token up by its hash in one indexed query.

The repository contracts live in `app/auth/repositories.py` (protocols, as everywhere in this subject):

```python
from datetime import datetime
from typing import Protocol

from app.auth.models import Role, UserRecord


@dataclass(frozen=True)
class RefreshRecord:
    id: int
    user_id: int
    expires_at: datetime
    used_at: datetime | None
    revoked_at: datetime | None


class UsersRepository(Protocol):
    async def create(self, email: str, name: str, password_hash: str) -> UserRecord: ...
    async def find_by_email(self, email: str) -> UserRecord | None: ...
    async def find_by_id(self, user_id: int) -> UserRecord | None: ...
    async def update_role(self, user_id: int, role: Role) -> UserRecord | None: ...


class RefreshTokensRepository(Protocol):
    async def create(self, user_id: int, token_hash: str, expires_at: datetime) -> None: ...
    async def find_by_hash(self, token_hash: str) -> RefreshRecord | None: ...
    async def mark_used(self, record_id: int) -> bool: ...
    async def revoke_all_for_user(self, user_id: int) -> None: ...
```

(The Postgres implementations follow the by-now-familiar shape in `app/auth/users_pg_repository.py` and `app/auth/refresh_tokens_pg_repository.py`: placeholders everywhere, rows mapped to the records above, `create` catching asyncpg's `UniqueViolationError` to raise the same `conflict("email-taken", ...)` the service raises for the friendly pre-check. The one to look at closely is `mark_used`:)

```python
async def mark_used(self, record_id: int) -> bool:
    async with self._pool.acquire() as conn:
        result = await conn.execute(
            "UPDATE refresh_tokens SET used_at = now() WHERE id = $1 AND used_at IS NULL",
            record_id,
        )
        return result == "UPDATE 1"
```

Recognise it? It's the last-plate trick from [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]. If two requests try to use the same refresh token at the same moment, only one `UPDATE` matches `used_at IS NULL`. The other gets `False`.

## Step 3: the auth service
<!-- bite: 42f35391-e739-4c1d-bfd4-05b5a0772804 -->

`app/auth/service.py`. Note first where the threadpool wrap from part 1 lives: the hasher's two methods are synchronous, and the service — async code that calls them on the login path — runs each through `asyncio.to_thread`. The hasher stays a plain sync object; the event loop never waits on it.

```python
import asyncio
from datetime import datetime, timedelta, timezone

from app.auth.models import AuthUser, LoginIn, Role, SignupIn, TokenPair
from app.auth.password import PasswordHasher
from app.auth.refresh_tokens import hash_token, new_refresh_token
from app.auth.repositories import RefreshTokensRepository, UsersRepository
from app.auth.tokens import ACCESS_TOKEN_MINUTES, AccessTokens
from app.shared.errors import AppError, conflict

REFRESH_TOKEN_DAYS = 30


def _wrong_login() -> AppError:
    return AppError("unauthenticated", "wrong-email-or-password", "The email or password is wrong.")


def _bad_refresh(code: str) -> AppError:
    return AppError("unauthenticated", code, "Please log in again.")


class AuthService:
    def __init__(
        self,
        users: UsersRepository,
        refresh_tokens: RefreshTokensRepository,
        access_tokens: AccessTokens,
        hasher: PasswordHasher,
        dummy_hash: str,
    ):
        self._users = users
        self._refresh_tokens = refresh_tokens
        self._access_tokens = access_tokens
        self._hasher = hasher
        self._dummy_hash = dummy_hash

    async def _hash(self, password: str) -> str:
        return await asyncio.to_thread(self._hasher.hash, password)

    async def _verify(self, hashed: str, password: str) -> bool:
        return await asyncio.to_thread(self._hasher.verify, hashed, password)

    async def _issue_tokens(self, user_id: int, role: Role) -> TokenPair:
        refresh_token = new_refresh_token()
        await self._refresh_tokens.create(
            user_id,
            hash_token(refresh_token),
            datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_DAYS),
        )
        return TokenPair(
            access_token=self._access_tokens.sign(AuthUser(id=user_id, role=role)),
            refresh_token=refresh_token,
            expires_in=ACCESS_TOKEN_MINUTES * 60,
        )

    async def signup(self, body: SignupIn) -> TokenPair:
        if await self._users.find_by_email(body.email) is not None:
            raise conflict("email-taken", "An account with this email already exists. Try logging in.")
        user = await self._users.create(body.email, body.name, await self._hash(body.password))
        return await self._issue_tokens(user.id, user.role)

    async def login(self, body: LoginIn) -> TokenPair:
        user = await self._users.find_by_email(body.email.strip().lower())
        password_ok = await self._verify(
            user.password_hash if user is not None else self._dummy_hash, body.password
        )
        if user is None or not password_ok:
            raise _wrong_login()
        return await self._issue_tokens(user.id, user.role)

    async def refresh(self, refresh_token: str) -> TokenPair:
        record = await self._refresh_tokens.find_by_hash(hash_token(refresh_token))
        if (
            record is None
            or record.revoked_at is not None
            or record.expires_at <= datetime.now(timezone.utc)
        ):
            raise _bad_refresh("invalid-refresh-token")
        if not await self._refresh_tokens.mark_used(record.id):
            await self._refresh_tokens.revoke_all_for_user(record.user_id)
            raise _bad_refresh("refresh-token-reused")
        user = await self._users.find_by_id(record.user_id)
        if user is None:
            raise _bad_refresh("invalid-refresh-token")
        return await self._issue_tokens(user.id, user.role)

    async def logout(self, refresh_token: str) -> None:
        record = await self._refresh_tokens.find_by_hash(hash_token(refresh_token))
        if record is not None:
            await self._refresh_tokens.revoke_all_for_user(record.user_id)
```

Four careful decisions are hiding in there. Each one is a real attack being stopped.

**1. Login never says which part was wrong.** "No account with that email" tells an attacker which emails are customers. So both cases give the same answer: "The email or password is wrong."

**2. Login takes the same time either way.** If the email doesn't exist and we answered straight away, it would reply in 2 ms; a real account with a wrong password takes about 50–100 ms, because argon2 runs. An attacker can *time* the answer and learn which emails exist anyway. So when there's no user, we still run `verify` against a **dummy hash**, made once at startup (a hash of a nonsense password, built when the service is constructed in the lifespan). Both paths take the same time.

**3. Refresh tokens are single-use, and they rotate.** Every refresh gives back a *new* refresh token and marks the old one used. So a stolen refresh token stops working the moment the real app uses it.

**4. Reuse means theft.** If a refresh token that's *already been used* comes back, two people have it: the real app and a thief. We can't tell which is which, so we revoke **every** refresh token that user has. Both get logged out; the real customer logs in again with their password, and the thief can't. This is called **refresh token rotation with reuse detection**.

And signup checks for an existing email for a friendly message, but there's still a tiny race (two signups with the same email at the same moment). The unique index catches it: the Postgres repository maps asyncpg's `UniqueViolationError` (23505) to the same `email-taken` conflict, just like we mapped `23503` in Data with PostgreSQL 2.

## Seeing the two tokens
<!-- bite: 757f767b-8006-4cc6-8a90-91f2465ddb54 -->

Here is the life of both tokens, including what happens when a thief replays an old refresh token.

![Access and refresh tokens: login gives a 15-minute signed access token (expiresIn 900) and a 30-day refresh token stored as a SHA-256 hash; every request sends the access token; refreshing marks the old refresh token used and gives a new pair; an old refresh token used again revokes every refresh token for that user with 401 refresh-token-reused](../../../images/fa-token-refresh.svg)

## The Python in this lesson
<!-- bite: 5d6161e7-cfe7-45cd-b8bf-b63aa633c340 -->

1. **`jwt.encode(payload, secret, algorithm="HS256")`**: PyJWT both signs and serialises in one call, returning the compact three-part token text. Datetime values in the payload (`iat`, `exp`) are converted to epoch seconds by PyJWT.
2. **`jwt.decode(token, key, algorithms=[...], issuer=..., audience=...)`**: Verification with the expectations spelled out. Anything off — signature, algorithm, issuer, audience, expiry — raises a subclass of `InvalidTokenError`, which part 3's dependency maps to our 401.
3. **`await asyncio.to_thread(self._hasher.verify, hashed, password)`**: Runs the blocking call on a worker thread and awaits its result. This is the batch-1 rule applied: synchronous library, `async def` caller, threadpool in between.
4. **`secrets.token_urlsafe(32)`**: The standard library's random-token generator (cryptographically secure, URL-safe text). `random` would be wrong here; `secrets` is the module that exists for exactly this.
5. **`hashlib.sha256(token.encode()).hexdigest()`**: Fast hash for a high-entropy secret — lookup-friendly and, per the Step 2 reasoning, safe because the input is unguessable.

## Your project so far
<!-- bite: 5626d2bb-441d-4296-89da-6a095983e02d -->

```text
mama-put/
├── .env                          ← now also JWT_SECRET
└── app/
    └── auth/
        ├── models.py             ← NEW: Role, AuthUser, records, Signup/Login/Refresh, TokenPair
        ├── tokens.py             ← NEW: PyJWT sign/verify, pinned alg/iss/aud, 15-minute exp
        ├── refresh_tokens.py     ← NEW: random tokens and their SHA-256 hashes
        ├── repositories.py       ← NEW: UsersRepository, RefreshTokensRepository protocols
        ├── users_pg_repository.py        ← NEW (maps UniqueViolationError to email-taken)
        ├── refresh_tokens_pg_repository.py ← NEW (mark_used is the atomic check)
        ├── password.py           ← NEW in part 1
        └── service.py            ← NEW: signup, login (dummy hash), refresh (rotation
                                     and reuse detection), logout; hasher via to_thread
```

Only `auth/` changed. No route calls the service yet; part 3 adds the routes and the dependency that reads tokens.

## Common mistakes
<!-- bite: ca89f38c-968b-4c54-b481-bb124b472aa9 -->

1. **"No account with that email."** It tells attackers who your customers are. One message for both cases, and the same timing.
2. **Secrets in JWTs.** They're readable by anyone. Ids and roles only.
3. **Accepting any algorithm, issuer or audience.** Pin all three in `jwt.decode`. This is also why the library choice matters: PyJWT makes the pin explicit, python-jose's unmaintained state is a risk not worth taking for new code.
4. **Long-lived access tokens.** A stolen 30-day token is a 30-day problem. Keep access short and refresh with rotation.
5. **Refresh tokens stored in plain text.** Store their hashes.
6. **A weak or committed `JWT_SECRET`.** Anyone with it can become admin. Long, random, in `.env`, never in git.
7. **Calling argon2 inline in async code.** The deliberate 50–100 ms blocks every other request on the loop. `to_thread` or it didn't happen.

## Check your understanding
<!-- bite: e044aaf3-1980-452e-855b-5538821919ce -->

Try each one before you open the answer.

1. <!-- q: open id="719142c9" -->
   Why does Mama Put use argon2 for passwords but plain SHA-256 for refresh tokens?

   <details><summary>Answer</summary>

   Passwords are chosen by people and often guessable, so each guess must be slow and expensive. Refresh tokens are 32 random bytes, impossible to guess however fast the hash, so a fast hash is fine and lets us look them up quickly by hash.

   </details>

2. <!-- q: open id="495a4a26" -->
   A thief copies Ada's refresh token. Ada's app refreshes first. What happens when the thief tries to use it?

   <details><summary>Answer</summary>

   Ada's refresh marked that token used and gave her a new one. The thief's attempt finds a used token (`mark_used` returns `False`), so it's treated as theft: every refresh token for Ada is revoked and the thief gets 401 `refresh-token-reused`. Ada logs in again with her password; the thief can't.

   </details>

3. <!-- q: mcq id="64c336f9" -->
   Someone decodes their access token, changes `"role":"customer"` to `"role":"admin"`, and sends it. What happens?

   - [x] 401 invalid-token: the signature no longer matches
   - [ ] They become an admin until the token expires
   - [ ] 422, because the role isn't in the claims model
   - [ ] It works until the next refresh

   <details><summary>Answer</summary>

   The signature no longer matches the changed payload, so `jwt.decode` raises before the claims model is even consulted. Without the secret, nobody can sign the changed token.

   </details>

4. <!-- q: open id="535af27f" -->
   Why does login run `verify` against a dummy hash when there's no user with that email?

   <details><summary>Answer</summary>

   So "no such email" and "wrong password" take the same time (~50–100 ms of argon2 either way). Otherwise an attacker could time the answers and learn which emails have accounts.

   </details>

5. <!-- q: exact id="de092e56" answer="900" -->
   An access token lasts 15 minutes. What number does the login response give as `expires_in`, in seconds?

   <details><summary>Answer</summary>

   15 × 60 = 900.

   </details>

## Practice
<!-- bite: 6a5eb4bb-c38f-4bca-8aab-1ba2d4779b9d -->

1. In a scratch run, sign an access token for user 1 with `create_access_tokens`, then split it at the dots and base64url-decode the middle part (pad it with `=` to a multiple of 4 first).
2. Change one character of the token and `verify` it, catching the exception PyJWT raises.

**Done when** the decoded middle shows the user id and role in plain JSON (which is why secrets never go in a JWT), and the changed token is rejected with `InvalidTokenError`.

## Before moving on
<!-- bite: bb37ccf7-1b8d-4aa7-ab7b-9d20c6692561 -->

We can sign up, log in, refresh with rotation, catch a stolen refresh token, and log out, all inside the auth service.

But no route calls it, and no request carries a user yet. `POST /orders` still has no idea who's ordering.

**Next:** [[backend/frameworks/fastapi/04-who-can-do-what/027-authentication-3|Authentication 3: The Current User and the Routes]]. A dependency chain that puts the logged-in user on every protected handler, and the routes that tie it all together.

## Related
<!-- bite: fcf62943-ca2b-4047-b9dc-2a4a77562a23 -->

- [[backend/07-auth/03-authentication-3/index|Authentication 3]] — signed tokens in any framework
- [[backend/frameworks/fastapi/04-who-can-do-what/025-authentication-1|Previous: Authentication 1]]

## About this lesson
<!-- bite: 60370bcc-fcd3-4bbc-9002-7d2bc5ce426b -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/026-authentication-2|Authentication 2]] in FastAPI/Python idiom, and not run. Library decision made aloud: **PyJWT** — explicit `algorithms=["HS256"]`, issuer and audience pinning, and maintained releases; python-jose is effectively unmaintained for new work and is not used. Hashing calls run through `asyncio.to_thread` because argon2-cffi is synchronous CPU work and must not block the event loop. Live-check risks: PyJWT encode/decode signatures and automatic `iat` handling in the installed version, `Claims` validation of `exp`/`iat` datetimes, `UniqueViolationError` mapping in the users repository, and the dummy-hash timing claim measured on this laptop.
- **Level:** Intermediate → Advanced. Lesson 26, part 2 of 3 on authentication, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers signing and verifying JWTs with PyJWT (pinned algorithm, issuer and audience), random refresh tokens stored as hashes, rotation with reuse detection, and login with a dummy hash.
