---
id: 202cbea9-b456-424a-986a-bad0e5ed23d2
---

# Authentication 3: The Current User and the Routes

**The current user is the logged-in customer or staff member, resolved by one dependency chain before the handler runs: read the bearer token if there is one, verify it if present, and hand the resulting `AuthUser` to any handler that asks for it.**

## Before you start
<!-- bite: a10e9240-18cf-48a9-a2d5-4fa440169719 -->

You should have `tokens.py`, `refresh_tokens.py` and `service.py` from [[backend/frameworks/fastapi/04-who-can-do-what/026-authentication-2|Authentication 2]].

After this lesson you will be able to:

1. Put the logged-in user on every protected handler as a typed `AuthUser`, through a `Depends` chain.
2. Require a login on the routes that need one, with the right 401 answers.
3. Wire the auth routes in, and attack your own login to check it holds.
4. Say plainly what Python cannot guarantee here — and what guards it instead.

## What the current user is
<!-- bite: 68758209-db10-4bbf-8991-d431fc3ef61f -->

The auth service can sign people up and log them in. So how does every route find out who's calling — and how does Python make a handler *unable* to run anonymously? In FastAPI that chain *is* the middleware Express used, split into the two jobs `authenticate` and `requireUser` did there.

This is part 3 of 3. We write that chain, add the auth routes, make placing an order require a login, and then try every attack from parts 1 and 2 with `curl`.

## Where we stopped
<!-- bite: fc1080c3-10dd-4875-b452-056ffcc62749 -->

Part 2 built the auth service: sign-up, login, refresh with rotation, logout. Nothing reads the `Authorization` header yet, and no route calls the service.

## Step 1: the dependency chain
<!-- bite: 8cf414cb-f48c-4d72-bc8f-bdeb25e47040 -->

`app/auth/dependencies.py`:

```python
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError

from app.auth.models import AuthUser
from app.auth.tokens import AccessTokens
from app.shared.errors import AppError

# auto_error=False: a missing header means "anonymous", not an error — public routes need that.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login", auto_error=False)


def create_current_user(access_tokens: AccessTokens):
    async def current_user(token: str | None = Depends(oauth2_scheme)) -> AuthUser | None:
        if token is None:
            return None
        try:
            return access_tokens.verify(token)
        except InvalidTokenError:
            raise AppError(
                "unauthenticated", "invalid-token",
                "Your login has expired or is not valid. Please refresh or log in again.",
            )

    return current_user


def create_require_user(current_user):
    async def require_user(user: AuthUser | None = Depends(current_user)) -> AuthUser:
        if user is None:
            raise AppError("unauthenticated", "login-required", "Please log in first.")
        return user

    return require_user
```

Two pieces with two jobs, exactly as in Express. `current_user` is the optional reader: no header means anonymous (carry on), a bad header or token means 401. `require_user` is the gate: it wraps `current_user` as a sub-dependency (note `Depends(current_user)` — dependencies calling dependencies is the idiom from Your First FastAPI Server's `Depends()` love letter, now doing real work) and turns anonymous into 401 `login-required`.

A handler asks for the gate by naming it in its signature:

```python
@orders_router.post("", status_code=201, response_model=Envelope[OrderOutV2])
async def place_order(request: Request, body: NewOrder, user: AuthUser = Depends(require_user)):
    data = await orders_service.place(user, body)
    return {"data": data}
```

(function signature abbreviated to the parts this lesson changes; in the real handler the versioned presenter and `Location` header from Versioning 2 stay.)

### What Python cannot guarantee here — said plainly

Here is the honest difference from typed middleware systems, and this subject will not pretend otherwise: **nothing in Python stops a handler from simply not asking.** Express's `req.user?: AuthUser` at least made every protected handler *read* an optional value it had to check (or assert over, visibly, with `!`). A FastAPI handler that forgets `user: AuthUser = Depends(require_user)` compiles, registers, documents and happily serves anonymous requests forever. There is no type error, no startup warning, nothing.

So the guarantee in FastAPI is a *convention with a test*, not a language property:

1. **The convention is visible.** Every protected handler's signature shows `Depends(require_user)` (or a permission dependency built on it, next lesson) in the first screen of the route file. Reviewers grep for it; route lists are readable at a glance.
2. **The test guards it.** Testing 2 builds the route-protection table test: every non-public route, called without a token, must answer 401. That test is what "cannot be called unauthenticated" means in Python — a test that fails the build the day someone forgets the dependency, instead of a compiler that fails the day someone writes it.
3. **`dependency_overrides` makes the test cheap.** Tests can replace `require_user` (or the sub-dependency beneath it) with a fake returning a fixed `AuthUser`, no tokens needed: `app.dependency_overrides[require_user] = lambda: AuthUser(id=1, role="customer")`. Authentication 2's service tests use the real thing; Testing 1 leans on overrides for route tests.

Hold the three together and the chain is genuinely strong: a handler that asks cannot run anonymous, and a handler that forgets to ask is caught by the guard test. What Python will not do is catch it for you at definition time. Knowing which of those you have is the lesson.

One more detail for 401s. The HTTP rules say a 401 should tell the client how to authenticate, so the app-error handler in Errors 2 gains one line:

```python
# app/shared/errors.py, inside app_error_handler:
response = send_problem(request, STATUS[exc.kind], exc.code, title_for(exc.code), str(exc), extra)
if exc.kind == "unauthenticated":
    response.headers["WWW-Authenticate"] = 'Bearer realm="mama-put"'
return response
```

## Seeing the chain
<!-- bite: fb84f5be-0913-40a5-9db5-f219ebc0b96a -->

The path one request takes through the two dependencies.

![The Depends chain: oauth2_scheme with auto_error=False reads the bearer token or gives None, current_user verifies it (bad token is 401 invalid-token, valid is AuthUser), and require_user on protected routes turns an anonymous caller into 401 login-required before the handler runs, so a handler taking AuthUser = Depends(require_user) cannot run unauthenticated](../../../images/fa-current-user.svg)

## Step 2: the routes, and wiring
<!-- bite: aac4ed90-1fc4-40ed-95b5-c6aaceed8338 -->

`app/auth/routes.py`:

```python
from fastapi import APIRouter, Depends, status

from app.auth.models import AuthUser, LoginIn, RefreshIn, SignupIn, TokenPair
from app.auth.service import AuthService
from app.shared.envelope import Envelope


class MeOut(BaseModel):
    id: int
    email: str
    name: str
    role: Role


def create_auth_router(auth_service: AuthService, users, require_user):
    auth_router = APIRouter(prefix="/auth", tags=["auth"])

    @auth_router.post("/signup", status_code=201, response_model=Envelope[TokenPair])
    async def signup(body: SignupIn):
        return {"data": await auth_service.signup(body)}

    @auth_router.post("/login", response_model=Envelope[TokenPair])
    async def login(body: LoginIn):
        return {"data": await auth_service.login(body)}

    @auth_router.post("/refresh", response_model=Envelope[TokenPair])
    async def refresh(body: RefreshIn):
        return {"data": await auth_service.refresh(body.refresh_token)}

    @auth_router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
    async def logout(body: RefreshIn):
        await auth_service.logout(body.refresh_token)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    @auth_router.get("/me", response_model=Envelope[MeOut])
    async def me(user: AuthUser = Depends(require_user)):
        record = await users.find_by_id(user.id)
        return {"data": MeOut(id=record.id, email=record.email, name=record.name, role=record.role)}

    return auth_router
```

`/me` never sends `password_hash`: `MeOut` simply has no such field, and `response_model` would strip it even if the handler built a bigger dict. Choose the fields that go out, every time.

In the lifespan, the new pieces join `build_services`'s wiring (the hasher's dummy hash is computed once here — synchronous argon2 work at startup is the one place it may block, briefly, before serving):

```python
jwt_secret = os.environ["JWT_SECRET"]
if len(jwt_secret) < 32:
    raise RuntimeError("JWT_SECRET must be set, at least 32 characters")

hasher = Argon2PasswordHasher()
access_tokens = create_access_tokens(jwt_secret)
auth_service = AuthService(
    PgUsersRepository(pool),
    PgRefreshTokensRepository(pool),
    access_tokens,
    hasher,
    dummy_hash=hasher.hash("not-a-real-password"),
)
current_user = create_current_user(access_tokens)
require_user = create_require_user(current_user)

app.include_router(create_auth_router(auth_service, users_repo, require_user))
app.include_router(create_auth_router(auth_service, users_repo, require_user), prefix="/v1")
app.include_router(create_auth_router(auth_service, users_repo, require_user), prefix="/v2")
```

(and the orders router factory gains the same `require_user` parameter it will need in Authorization 1; this lesson passes it in and uses it on the create route). Orders now belong to whoever places them — the service and protocol grow the actor's id, the one-line version of the argument Authorization 2 makes load-bearing:

```python
# orders/service.py: place gains the actor; the repository insert gains customer_id
async def place(self, actor: AuthUser, new_order: NewOrder) -> Order:
    # ...the rules from Errors 1 and Data with PostgreSQL 3...
    order = await self._orders_repository.place_taking_portions(
        new_order.dish_id, new_order.quantity, actor.id
    )
```

`Order` gains `customer_id: int | None` (migration `008`), the Postgres insert writes it, the in-memory repository records it. Nothing else about placing changes.

The mounts triple the auth operations in the document: 5 auth operations × 3 mounts takes the contract count from 42 to **57**. Regenerate and re-pin in the same commit:

```bash
uv run python scripts/export_openapi.py
uv run python -m tests.test_openapi_contract   # update its pin 42 -> 57, deliberately
```

## Trying it
<!-- bite: c204f4d7-f24e-4fe0-958b-f6c19a34a64e -->

```bash
uv run python scripts/migrate.py

# Sign up
curl -s -X POST http://127.0.0.1:8000/v2/auth/signup -H "Content-Type: application/json" \
  -d '{"email":"ada@example.com","name":"Ada","password":"jollof-is-life"}'
# {"data":{"access_token":"eyJhbGciOi...","refresh_token":"...","expires_in":900}}

TOKEN=eyJhbGciOi...     # paste your access token

curl -s http://127.0.0.1:8000/v2/auth/me -H "Authorization: Bearer $TOKEN"
# {"data":{"id":1,"email":"ada@example.com","name":"Ada","role":"customer"}}

# Order, logged in
curl -s -X POST http://127.0.0.1:8000/v2/orders -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{"dish_id":1,"quantity":2}'

# Order, not logged in: 401 login-required, with a WWW-Authenticate header
curl -si -X POST http://127.0.0.1:8000/v2/orders -H "Content-Type: application/json" \
  -d '{"dish_id":1,"quantity":2}' | head -5
```

Then try the attacks:

1. Change one character in the middle of `$TOKEN` and call `/me`. Predict the answer: 401 `invalid-token`.
2. Log in with a wrong password, then with an email that doesn't exist. Same answer both times.
3. Call `/auth/refresh` with your refresh token. It works and gives you a new pair. Call it again with the **old** refresh token. Predict: 401 `refresh-token-reused`, and now the *new* refresh token is dead too.

## The Python in this lesson
<!-- bite: 746a289f-efeb-43ed-9771-e20fe41f3cbc -->

1. **`OAuth2PasswordBearer(tokenUrl="auth/login", auto_error=False)`**: FastAPI's security scheme object. It reads the `Authorization: Bearer` header if present; with `auto_error=False` a missing header yields `None` instead of FastAPI's own 401 — which is what lets public routes share the chain. `tokenUrl` is what the `/docs` Authorize button posts credentials to.
2. **`Depends(current_user)` inside `require_user`**: A sub-dependency: dependency functions can depend on other dependency functions, and FastAPI solves the whole tree per request (each result cached within the request, from Your First FastAPI Server).
3. **`user: AuthUser = Depends(require_user)`**: The annotation is the type the handler receives; the default is the instruction to resolve it. There is no request object to reach into later — the user *is* a parameter.
4. **`raise AppError(...)` inside a dependency**: Dependencies raise exactly like handlers; the registered handlers from Errors 2 answer. A dependency raising is a refusal before the handler body runs — same as Express middleware throwing.
5. **`app.dependency_overrides[require_user] = fake`**: Replaces a dependency callable for tests. The key is the exact function object the routes captured — factories returning closures, as here, mean the test overrides the closure the lifespan built. (Testing 1 builds the app through the same factory, so it can reach that closure.)

## Your project so far
<!-- bite: 86ba2b77-8010-48e8-aee1-1add21991d90 -->

```text
mama-put/
├── .env                          ← now also JWT_SECRET (at least 32 chars, checked at startup)
├── openapi.json                  ← regenerated: 57 operations (auth routes × 3 mounts)
└── app/
    ├── factory.py                ← lifespan builds tokens/hasher/dummy hash/auth service;
    │                                 mounts /auth legacy + /v1 + /v2; contract pin 42 -> 57
    ├── auth/
    │   ├── models.py · password.py · tokens.py · refresh_tokens.py
    │   ├── repositories.py · users_pg_repository.py · refresh_tokens_pg_repository.py
    │   ├── service.py
    │   ├── dependencies.py       ← NEW: oauth2_scheme, current_user, require_user
    │   └── routes.py             ← NEW: /signup /login /refresh /logout /me
    ├── orders/                   ← POST requires a user; orders record customer_id
    └── shared/
        └── errors.py             ← app_error_handler adds WWW-Authenticate on 401s
```

## Common mistakes
<!-- bite: c2eed81a-10e7-440a-b1f3-3f947ca6912d -->

1. **Sending `password_hash` in a response.** Choose the fields that go out (`MeOut`), every time.
2. **Forgetting `auto_error=False`.** With the default, `OAuth2PasswordBearer` answers its own plain 401 before your dependency runs — public routes break, and the error shape changes.
3. **Trusting that a forgotten dependency is a compile error.** In Python it is not (see Step 1). Signature convention + route-protection tests are the guard.
4. **Reading the token by hand in handlers.** `request.headers["authorization"]` in twelve places is twelve chances to parse it wrong. The chain parses once.

## Check your understanding
<!-- bite: 25939f0c-2ed3-4e8d-8697-128144cf9601 -->

Try each one before you open the answer.

1. <!-- q: open id="b404c352" -->
   Why does `current_user` return `AuthUser | None` instead of always refusing anonymous callers itself?

   <details><summary>Answer</summary>

   Because public routes (the menu list) share the same chain: anonymous must be *allowed through* as `None` there, and only routes that declare `require_user` turn `None` into 401 `login-required`. One optional reader, many gates.

   </details>

2. <!-- q: mcq id="6ef70236" -->
   A request to `POST /v2/orders` has no `Authorization` header. What does it get?

   - [x] 401 login-required, with a WWW-Authenticate header
   - [ ] 401 invalid-token
   - [ ] 403 Forbidden
   - [ ] 201, as an anonymous order

   <details><summary>Answer</summary>

   `current_user` yields `None`; `require_user` — the sub-dependency the handler declared — refuses it before the handler body runs.

   </details>

3. <!-- q: mcq id="51f5d101" -->
   A request has `Authorization: Bearer` with a token that expired five minutes ago. Which dependency answers, and with what?

   - [x] `current_user`, with 401 invalid-token
   - [ ] `require_user`, with 401 login-required
   - [ ] The error handler, with 500
   - [ ] Nothing; expired tokens are ignored

   <details><summary>Answer</summary>

   `current_user` verifies every token that's sent; an expired one fails `jwt.decode` and becomes `invalid-token`. `login-required` is reserved for *absent* credentials.

   </details>

4. <!-- q: open id="7d0d06c0" -->
   A new handler forgets `user: AuthUser = Depends(require_user)`. What stops anonymous callers reaching it — and what doesn't?

   <details><summary>Answer</summary>

   In Python, nothing at definition time: the omission compiles and serves. The guards are the signature convention (reviewers grep for `Depends(require_user)`) and the route-protection test from Testing 2 that calls every protected route without a token and expects 401. The dependency's guarantee only covers handlers that declare it.

   </details>

5. <!-- q: mcq id="6f571691" -->
   Why is `auto_error=False` set on `oauth2_scheme`?

   - [x] So a missing header yields `None` for the optional chain instead of FastAPI answering its own 401 before our dependencies run
   - [ ] So bad tokens are accepted silently
   - [ ] So `/docs` can omit the Authorize button
   - [ ] Because bearer tokens are optional in HTTP

   <details><summary>Answer</summary>

   With the default, the scheme itself refuses anonymous requests in FastAPI's stock shape — breaking public routes and bypassing `login-required`/`invalid-token` distinctions. Our chain owns those answers when the scheme stays silent.

   </details>

## Practice
<!-- bite: 4cccdefd-64a9-4236-84ed-a636c00b16b3 -->

1. Add `PATCH /auth/me` to change your name, and `POST /auth/change-password`, which needs the current password and revokes all refresh tokens afterwards (so other phones are logged out). Both take `user: AuthUser = Depends(require_user)`.
2. Audit your own protection: `grep -rn "Depends(require_user)\|Depends(current_user)" app` and list every route handler in the app beside it. Every handler touching user data or writes should appear in both lists. (Authorization 1 turns the staff-key check into a proper permission dependency; this audit is its first step.)

**Done when** signup, login, `/me`, refresh, reuse detection and logout all behave as in "Trying it"; the audit list matches the route table with nothing user-shaped unguarded; and the OpenAPI contract test passes at the new pin.

## Before moving on
<!-- bite: 57b66ab1-8653-43cd-bbbe-8101745ab0e4 -->

Mama Put API now knows who's calling. Passwords are hashed, access tokens are short and signed, refresh tokens rotate and catch thieves, and protected handlers receive a typed `AuthUser` they cannot run without — subject to the one honest gap Step 1 named, guarded by convention and test.

But knowing *who* someone is doesn't say what they *may do*. Right now, Ada is logged in, so she can call `GET /orders/7`, which is Bayo's order. And the kitchen's shared staff key still guards the menu writes for everyone who ever learned it. That's authorization.

**Next:** [[backend/frameworks/fastapi/04-who-can-do-what/028-authorization-1|Authorization 1: One Policy, Checked at the Door]]. A policy written once, role checks as dependencies, and the difference between 401, 403 and 404.

## Related
<!-- bite: ca7e6ce7-b956-454f-87c2-e613e74b7443 -->

- [[backend/frameworks/fastapi/04-who-can-do-what/026-authentication-2|Previous: Authentication 2]]
- [[backend/07-auth/01-authentication-1/index|Authentication Flows]] — the idea in any framework
- [[backend/07-auth/07-oauth-1/index|OAuth Provider Integrations]] — "Log in with Google", built on the same pieces

## About this lesson
<!-- bite: ca8a62b9-9d19-4407-b0c7-07d63cca867b -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/027-authentication-3|Authentication 3]] in FastAPI idiom, and not run. The current user is a `Depends` sub-dependency chain (`OAuth2PasswordBearer(auto_error=False)` → `current_user` → `require_user`) instead of middleware plus declaration merging; the lesson states plainly that Python gives no compile-time gate for a forgotten dependency, and names the convention-plus-route-test guard instead. Auth routes mount legacy + `/v1` + `/v2`, taking the OpenAPI contract pin from 42 to 57 (regenerated in-lesson). Live-check risks: `OAuth2PasswordBearer` behaviour with `auto_error=False` in the installed FastAPI, factory-closure dependencies under `Depends`, `dependency_overrides` keys for closures built in the lifespan, and `WWW-Authenticate` on handler-produced 401 responses.
- **Level:** Intermediate → Advanced. Lesson 27, part 3 of 3 on authentication, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers the `current_user`/`require_user` dependency chain, the auth routes, `WWW-Authenticate` on 401s, orders belonging to their placer, and attacking your own login.
