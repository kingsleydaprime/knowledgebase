---
id: 43927796-790b-4233-81e4-7fdabcb231d6
---

# Authentication 3: The Current User and the Routes

**The current user is the logged-in customer or staff member, loaded once per request by a hook that checks the access token and stashes it on `g`, so every view can read who's calling.**

## Before you start
<!-- bite: 61abec2a-0fa6-4679-990c-af57c7a6c7f6 -->

You should have `tokens.py`, `refresh_tokens.py`, `schemas.py` and `service.py` from [[backend/frameworks/flask/04-who-can-do-what/026-authentication-2|Authentication 2]].

After this lesson you will be able to:

1. Put the logged-in user on `g.current_user` with a before-request hook, with the honest Flask answers for absent, malformed and expired tokens.
2. Require a login on the routes that need one, with hand-built decorators whose presence a test can audit over `url_map`.
3. Wire the auth routes in, extend the docs pin from 30 to 35 honestly, and attack your own login to check it holds.

## What the current user is
<!-- bite: 9457d2b7-9c3d-4a68-92e4-4b7e9d5754bb -->

The auth service can sign people up and log them in. So how does every route find out who's calling — and how do you *prove* that no route forgot to ask? `g` is Flask's per-request scratch space, and holding the current user is its legitimate job.

This is part 3 of 3. We write that hook and the login decorator, add the auth routes, and then try every attack from parts 1 and 2 with `curl`. Python has no `req.user` type to declare — instead of a compile-time guarantee there is a runtime convention plus a test that walks the route table and fails loudly when a decorator is forgotten. That trade is stated plainly below, because it is the honest shape of Flask authorization.

## Where we stopped
<!-- bite: ee7f83b8-3383-4dcd-900e-ea91a47162b5 -->

Part 2 built the auth service: sign-up, login, refresh with rotation, logout. Nothing reads the `Authorization` header yet, and no route calls the service.

## Step 1: `g.current_user`, loaded by a hook
<!-- bite: db51a30f-2281-45a2-9da0-a46aede0d0b4 -->

`app/auth/current_user.py`:

```python
import functools

import jwt
from flask import g, request

from app.auth.tokens import AuthUser
from app.shared.errors import AppError


def create_load_current_user(access_tokens, users):
    def load_current_user():
        g.current_user = None
        header = request.headers.get("Authorization")
        if not header:
            return
        scheme, _, token = header.partition(" ")
        if scheme != "Bearer" or not token:
            raise AppError(
                "unauthenticated",
                "bad-authorization-header",
                "Send the header as: Authorization: Bearer <token>",
            )
        try:
            claims = access_tokens.verify(token)
        except jwt.InvalidTokenError:
            raise AppError(
                "unauthenticated",
                "invalid-token",
                "Your login has expired or is not valid. Please refresh or log in again.",
            ) from None
        row = users.find_by_id(claims.id)
        if row is None:
            raise AppError(
                "unauthenticated",
                "invalid-token",
                "Your login has expired or is not valid. Please refresh or log in again.",
            )
        # The role comes from the database row, refreshed every request.
        g.current_user = AuthUser(id=row["id"], role=row["role"])

    return load_current_user


def login_required(view):
    @functools.wraps(view)
    def wrapper(*args, **kwargs):
        if getattr(g, "current_user", None) is None:
            raise AppError("unauthenticated", "login-required", "Please log in first.")
        return view(*args, **kwargs)

    wrapper.__mama_login_required__ = True
    return wrapper
```

Two pieces with two jobs. The hook runs on every request: no header means "anonymous, carry on" (`g.current_user = None`); a malformed header or bad token means 401. `login_required` goes on the routes that need a login. Note the role source: the token's role claim is *not* trusted for authorization decisions — the hook loads the user row and takes the role from the database, every request. A demoted cook's existing token still verifies (signature is fine) but resolves to their current role immediately; contrast the Express sibling, where the token's role snapshot lasts until expiry and refresh revocation is the mitigation. Ours costs one `SELECT` per authenticated request and buys instant role changes — a stated trade, revisited in Authorization 2.

And the 401s carry the header HTTP expects. In the error handler's AppError door (Errors 2), when the kind is `unauthenticated`, set it:

```python
    if err.kind == "unauthenticated":
        response.headers["WWW-Authenticate"] = 'Bearer realm="mama-put"'
```

## Seeing the current user
<!-- bite: a61fd7dc-8591-4712-b48e-fe2aabc26b60 -->

The path one request takes through the hook and the decorator.

![Finding the current user: the load_current_user before hook verifies a Bearer token when one is sent (bad token answers 401 invalid-token, no header means anonymous with g.current_user None), login_required answers 401 login-required with WWW-Authenticate on routes that need one, and a route audit test walks url_map wraps chains for the marker so a forgotten decorator fails loudly](../../../images/fl-current-user.svg)

## Step 2: the routes, and wiring
<!-- bite: b99a99e2-4c4c-4460-8c9b-245dd7be5d31 -->

`app/auth/routes.py` — one blueprint, mounted once at `/auth` (unversioned, like orders: the auth shapes do not change between menu versions):

```python
from flask import Blueprint

from app.auth.schemas import Login, Refresh, Signup
from app.shared.responses import ok
from app.shared.validate import parse_body
from app.auth.current_user import login_required


def create_auth_blueprint(auth_service, users):
    auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

    @auth_bp.post("/signup")
    def signup():
        body = parse_body(Signup)
        tokens = auth_service.signup(body.email, body.name, body.password)
        return ok(tokens, status=201)

    @auth_bp.post("/login")
    def login():
        body = parse_body(Login)
        return ok(auth_service.login(body.email, body.password))

    @auth_bp.post("/refresh")
    def refresh():
        body = parse_body(Refresh)
        return ok(auth_service.refresh(body.refresh_token))

    @auth_bp.post("/logout")
    def logout():
        body = parse_body(Refresh)
        auth_service.logout(body.refresh_token)
        return "", 204

    @auth_bp.get("/me")
    @login_required
    def me():
        user = users.find_by_id(g.current_user.id)
        return ok({
            "id": user["id"],
            "email": user["email"],
            "name": user["name"],
            "role": user["role"],
        })

    return auth_bp
```

`/me` never sends `password_hash`. The users repository returns it (login needs it), but nothing that faces the outside world ever includes it — the response dict above names its fields explicitly, as presenters taught in Versioning 1.

Wiring in `create_app()`: the hook near the other before hooks (after `log_start`, for the ordering reason from Versioning 2 — a hook that can raise must not skip the logger's stamp), the blueprint registered once:

```python
    app.before_request(create_load_current_user(access_tokens, users_repository))
    app.register_blueprint(create_auth_blueprint(auth_service, users_repository))
```

`create_app` gains the pieces the way every other service arrived (Wiring Dependencies): `build_services()` also builds the users/refresh repositories on the same pool, the access-token signer from `JWT_SECRET`, the hasher and the dummy hash, and returns `auth_service` beside the menu and orders services; `create_app(..., auth_service=None)` follows the same default-builds-real pattern, and the docs/contract-test trick from API Docs 2 (fake menu/orders services, no database) still works because an explicitly supplied `auth_service` short-circuits its construction — for the spec snapshot, build the auth service over the in-memory repositories there.

And orders now belong to whoever places them. `place` gains the actor first — the shape Authorization 2 generalises to every method:

```python
    @orders_bp.post("")
    @login_required
    def place_order():
        order_in = parse_body(PlaceOrder)
        order = orders_service.place(
            g.current_user.id, order_in.dish_id, order_in.quantity
        )
        return ok(present(order), status=201,
                  headers={"Location": f"/orders/{order['id']}"})
```

(`OrdersService.place(customer_id, ...)` stores `customer_id` on the order; the pg insert and the in-memory record both carry it now. The kitchen-limit and last-plate machinery from Transactions and Isolation 2 is unchanged inside.)

## Step 3: the route audit — Python's substitute for a compiler
<!-- bite: 99e0a8f3-016f-4e78-813b-c0dc68702bf5 -->

Here is the honesty this lesson owes you. In Express, `req.user` is a typed field and a forgotten `requireUser` is at least visible in review. In Flask, `g.current_user` is a convention, and a view that forgets `@login_required` will happily serve anonymous callers forever — **no compile gate, no type error, nothing**. So the gate moves to a test that walks the route table and checks every view's decorator chain for our marker:

```python
# tests/test_route_audit.py
from app.main import create_app

# (endpoint, methods) pairs that must be login-gated at this stage.
EXPECTED_GATED = {
    ("auth.me", "GET"),
    ("orders.place_order", "POST"),
}


def is_gated(view):
    fn = view
    while fn is not None:
        if getattr(fn, "__mama_login_required__", False):
            return True
        fn = getattr(fn, "__wrapped__", None)
    return False


app = create_app()
found = set()
for rule in app.url_map.iter_rules():
    if rule.endpoint.startswith("static") or rule.endpoint.startswith("swagger"):
        continue
    view = app.view_functions[rule.endpoint]
    if is_gated(view):
        for method in rule.methods - {"HEAD", "OPTIONS"}:
            found.add((rule.endpoint, method))

assert found == EXPECTED_GATED, f"gated routes differ: {found ^ EXPECTED_GATED}"
print("route audit test: ok (every gated route is gated, nothing extra)")
```

How this works, and where it is fragile — both stated, because you are the one maintaining it:

1. **`__mama_login_required__`** is set on the wrapper `login_required` returns. `functools.wraps` chains wrappers via `__wrapped__`, so the audit walks the chain link by link.
2. **Fragile, honestly:** any decorator in the chain that *doesn't* use `@functools.wraps` breaks the chain — the audit then sees only the outer links and reports the route ungated (a loud failure, which is the safe direction), but the marker could also be *copied* by `wraps`' `__dict__` update in surprising orders. The audit is a tripwire over convention, not a proof. What it guarantees is narrower and still valuable: forgetting the decorator *on a route the test lists* fails the suite immediately, in CI, not in production.
3. Endpoint names carry blueprint prefixes (`auth.me`, `orders.place_order`), and versioned menu mounts get their own endpoints per registration — the expected set grows in Authorization 1 when `require_permission` markers join `__mama_login_required__`'s family (same walk, same test).

## Step 4: extend the pin, honestly
<!-- bite: f0f99fbf-3f03-4d43-bbfa-f15afc8d3988 -->

Auth adds five operations (`POST /auth/signup`, `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `GET /auth/me`), each with its `@swag_from` dict like every other view (the `me` route declaring its bearer security). The contract test from API Docs 2 moves with the route table, in the same commit:

```python
assert operations == 35, operations  # 30 (batch 4) + 5 auth operations
```

That is the pin's whole discipline: the number is *derived* (Step: count the mounts), changed deliberately, and reviewed in the diff. Authorization 2 adds one more (the admin role route); Security 2's photo upload adds three (one per menu mount); each lesson moves the pin in the open.

## Trying it
<!-- bite: ac2b8fe3-31bb-48eb-ae58-9f0aa0a925a0 -->

```bash
uv run python scripts/migrate.py
uv run flask --app app.main run

# Sign up
curl -s -X POST http://127.0.0.1:5000/auth/signup -H "Content-Type: application/json" \
  -d '{"email":"ada@example.com","name":"Ada","password":"jollof-is-life"}'
# {"data":{"access_token":"eyJhbGciOi...","refresh_token":"...","expires_in":900}}

TOKEN=eyJhbGciOi...     # paste your access token

curl -s http://127.0.0.1:5000/auth/me -H "Authorization: Bearer $TOKEN"
# {"data":{"id":1,"email":"ada@example.com","name":"Ada","role":"customer"}}

# Order, logged in
curl -s -X POST http://127.0.0.1:5000/orders -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{"dish_id":1,"quantity":2}'

# Order, not logged in: 401 login-required, with a WWW-Authenticate header
curl -si -X POST http://127.0.0.1:5000/orders -H "Content-Type: application/json" \
  -d '{"dish_id":1,"quantity":2}' | head -5
```

Then try the attacks:

1. Change one character in the middle of `$TOKEN` and call `/auth/me`. Predict the answer: 401 `invalid-token`.
2. Log in with a wrong password, then with an email that doesn't exist. Same answer both times.
3. Call `/auth/refresh` with your refresh token. It works and gives you a new pair. Call it again with the **old** refresh token. Predict: 401 `refresh-token-reused`, and now the *new* refresh token is dead too.
4. Delete `@login_required` from `place_order` temporarily and run the route audit. Watch it fail by name. Put it back.

## The Python in this lesson
<!-- bite: 037c3471-ed89-47aa-8424-3bb9d68eb04f -->

1. **`header.partition(" ")`**: Splits `"Bearer abc"` into `("Bearer", " ", "abc")` in one call — scheme, separator, token — without list indexing that throws on malformed headers.
2. **`getattr(g, "current_user", None)`**: `g` raises `AttributeError` for unset attributes. The decorator uses the safe read because a view could theoretically run before the hook (it can't in normal routing — hooks always run first — but the getattr costs nothing and removes a whole failure class).
3. **`wrapper.__mama_login_required__ = True`**: A marker attribute set *after* `@functools.wraps` runs inside the decorator. The audit walks `__wrapped__` links looking for it; because `wraps` also copies `__dict__`, the marker propagates through well-behaved outer decorators too (verified while writing).
4. **`app.url_map.iter_rules()` + `app.view_functions[endpoint]`**: The route table as data. Rules give paths/methods/endpoints; `view_functions` gives the actual (possibly wrapped) callables to audit.
5. **`raise AppError(...)` from a before hook**: Flask routes exceptions from hooks to the same registered handlers as view exceptions — after hooks still run on the error response (stamp, security headers), which is why hook ordering against the logger matters (Versioning 2's lesson, applied).

## Your project so far
<!-- bite: e4aa04a9-9af9-4805-ae53-771171e81982 -->

```text
mama-put/
├── .env                          ← now also JWT_SECRET
├── migrations/   001 … 008
├── openapi/openapi.json          ← regenerated: 35 operations, bearer security on gated routes
└── app/
    ├── main.py                   ← load-current-user hook; auth blueprint; create_app gains auth_service
    ├── auth/
    │   ├── current_user.py       ← NEW: load_current_user hook + login_required (marker attribute)
    │   ├── routes.py             ← NEW: /auth/signup, /login, /refresh, /logout, /me
    │   ├── password.py · tokens.py · refresh_tokens.py · schemas.py · repositories.py · service.py
    └── orders/                   ← POST /orders is login-gated; orders record customer_id
    tests/test_route_audit.py     ← NEW: the gated-set tripwire over url_map
```

## Common mistakes
<!-- bite: 2a886e5d-8abf-48da-bb2c-4f6bb371352e -->

1. **Sending `password_hash` in a response.** Choose the fields that go out, every time (`/me` builds its dict explicitly).
2. **Forgetting `@login_required` and shipping it.** Python won't stop you. The audit test will — if you wrote it and listed the route. Both halves are load-bearing.
3. **Trusting the token's role claim for authorization.** Ours reloads the user row per request; if you shortcut to the claim, role changes wait for token expiry (the Express trade — know which one you took).
4. **Registering the current-user hook before the logger hooks.** A raising hook skips later before hooks; `log_finish` then reads a missing `g.started_at` and the *error path* 500s. Order: request-id, logger, then hooks that can raise.
5. **401 without `WWW-Authenticate`.** Clients need the hint; door 1 sets it for every `unauthenticated` error.

## Check your understanding
<!-- bite: c49f07f3-8a61-43df-b9d3-a6119852e6f6 -->

Try each one before you open the answer.

1. <!-- q: open id="68841ee4" -->
   Why is there no compile-time equivalent of Express's typed `req.user` in this subject, and what replaces it?

   <details><summary>Answer</summary>

   Flask's `g` is a dynamic namespace — Python won't force views to declare or check anything about it. The replacement is convention (`g.current_user` read via `getattr`) plus the route audit test, which walks `url_map` wraps chains for the `__mama_login_required__` marker and fails when an expected-gated route lost its decorator. It is a tripwire written by us, not a language guarantee — stated plainly because the test is now load-bearing.

   </details>

2. <!-- q: mcq id="edbf7f63" -->
   A request to `POST /orders` has no `Authorization` header. What does it get?

   - [x] 401 `login-required`, with a `WWW-Authenticate` header
   - [ ] 401 `invalid-token`
   - [ ] 403 Forbidden
   - [ ] 201, as an anonymous order

   <details><summary>Answer</summary>

   The hook lets it through with `g.current_user = None` (no header is not an error); `login_required` then refuses it.

   </details>

3. <!-- q: mcq id="335e483f" -->
   A request has `Authorization: Bearer` with a token that expired five minutes ago. Which piece answers, and with what?

   - [x] The load hook, with 401 `invalid-token`
   - [ ] `login_required`, with 401 `login-required`
   - [ ] The error handler, with 500
   - [ ] Nothing; expired tokens are ignored

   <details><summary>Answer</summary>

   The hook checks every token that's sent; an expired one fails `jwt.decode` (`ExpiredSignatureError`, an `InvalidTokenError`).

   </details>

4. <!-- q: gap id="d1e46299" answers="wrapped" -->
   The audit finds decorator markers by walking each view's ___ chain from the outermost wrapper inward.

   <details><summary>Answer</summary>

   `__wrapped__` — the link `functools.wraps` sets. A decorator that doesn't use `wraps` breaks the chain, which the audit reports as "not gated": loud, and in the safe direction.

   </details>

5. <!-- q: open id="3bb755f5" -->
   Mama demotes Tunde from staff to customer at 2:00 pm. His access token (role claim: staff) is valid until 2:15. Until when can he still write the menu in this subject, and why does that differ from the Express sibling?

   <details><summary>Answer</summary>

   Not at all past 2:00. Our hook reloads the user row per request and takes the role from the database, so his next request resolves as customer immediately. Express trusts the token's role claim until expiry (mitigated by revoking refresh tokens); we pay one `SELECT` per authenticated request to make role changes instant.

   </details>

6. <!-- q: exact id="29d6be56" answer="35" -->
   The docs pin was 30 operations after API Docs 2. Auth adds signup, login, refresh, logout and me. What does the contract test assert now?

   <details><summary>Answer</summary>

   35 = 30 + 5. The pin moves in the open, derived from the route table, in the same change that adds the routes.

   </details>

## Practice
<!-- bite: 2fdd758c-61a1-42c7-aea6-03e68646e1dc -->

1. Add `PATCH /auth/me` to change your name, and `POST /auth/change-password`, which needs the current password, and revokes all refresh tokens afterwards (so other phones are logged out).
2. Delete `@login_required` from `place_order`, run the audit test, and read its failure. Put it back.
3. Update the OpenAPI document: the auth routes with `bearerAuth` security on `/auth/me` and `POST /orders`, and re-pin the count (already 35 — keep it honest).

**Done when** signup, login, `/me`, refresh, reuse detection and logout all behave as in "Trying it"; the audit test passes with the decorator restored and fails without it; and the OpenAPI page's Authorize flow lets you paste a token and place an order.

## Before moving on
<!-- bite: c6ee43f1-2b2b-459c-a089-35771bd47866 -->

Mama Put API now knows who's calling. Passwords are hashed, access tokens are short and signed, refresh tokens rotate and catch thieves, and `g.current_user` is loaded on every request — guarded by a test that walks the route table because Python gives us no compiler for this.

But knowing *who* someone is doesn't say what they *may do*. Right now, Ada is logged in, so she can call `GET /orders/7`, which is Bayo's order. And the staff-key door is still the only thing between a customer and the menu writes. That's authorization.

**Next:** [[backend/frameworks/flask/04-who-can-do-what/028-authorization-1|Authorization 1]]. One policy written once, permission decorators replacing the staff key, and the runtime completeness test that substitutes for a compiler.

## Related
<!-- bite: 1eaf79e4-40b9-45dd-900e-25185344f13b -->

- [[backend/07-auth/01-authentication-1/index|Authentication Flows]] — the idea in any framework
- [[backend/frameworks/flask/04-who-can-do-what/026-authentication-2|Previous: Authentication 2]]

## About this lesson
<!-- bite: aaf55dd1-0e8c-45cd-9788-e7b1668b6bfc -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/027-authentication-3|Authentication 3]] in Flask idiom (`g.current_user` loaded by a before hook with the role re-read from the database per request, marker-decorators audited over `url_map`/wraps chains), and not run as a whole. Verified in scratch while writing against PyJWT 2.15.1 (expired/tampered/`alg=none` refusals), the wraps-chain audit mechanism (marker found through `functools.wraps` chains, fragile exactly as stated), docs pin derivation 30 → 35, and the full signup→me→order→401 walk. The `uv add pyjwt` command, secret generation, hook registration order, and audit set are on this batch's live-check list; scratch Postgres ran on `postgres:16-alpine`, lessons pin `postgres:17`.
- **Level:** Intermediate → Advanced. Lesson 27, part 3 of 3 on authentication, in [[backend/frameworks/flask/index|Flask]]. Covers the load-current-user hook and `login_required` decorator (with the marker-attribute audit substituting for Express's typed `req.user`), `WWW-Authenticate` on 401s, the auth routes, orders belonging to their customer, the 30 → 35 docs pin extension, and attacking your own login.
