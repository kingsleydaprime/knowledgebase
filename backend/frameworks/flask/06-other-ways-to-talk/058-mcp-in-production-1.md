---
id: 539eae24-0680-4a83-b90f-2426baa8284b
---

# MCP in Production 1: Logging In as the Person

**Running MCP in production means every personal tool call carries who it acts for, granted by that assistant's consent and checked on every request.**

## Before you start
<!-- bite: d49c74cd-03b0-438f-b537-2273b92ed03d -->

You should have the stateless MCP server from [[backend/frameworks/flask/06-other-ways-to-talk/057-mcp-server-2|Building an MCP Server 2: Resources, Prompts and Streamable HTTP]], and PyJWT from Authentication 2.

After this lesson you will be able to:

1. Walk the MCP OAuth shape: 401 challenge, protected-resource metadata, authorization server, audience-bound token.
2. Verify tokens in the MCP process with PyJWT + `PyJWKClient` — signature, issuer, audience, algorithms pinned — and map claims to an always-customer actor, honestly, since the MCP process has no `g.current_user`.
3. Layer OAuth scopes over the same service permissions, checked inside tool handlers (the SDK has no `Depends` — say so plainly).

## What running MCP in production means
<!-- bite: 943519d7-55c3-4266-bf3b-b9a061f98ae5 -->

Public read-only tools were easy. Now the assistant must act *as Bayo* — his orders, his scopes, his consent — over a protocol whose login is OAuth, in a process that has no `g.current_user`. So how does the login flow work, and how do token checks survive the move to a second process? **The tools stop being a public reading room and start being Bayo's hands.** The spec borrows OAuth 2.1's shape — resource indicators, audience-bound tokens — so any compliant client and authorization server interoperate with ours.

This is part 1 of 3. Login, token checks, the always-customer actor, and scopes. Part 2 spends money (quotes, confirmation, payment kept with the person). Part 3 bounds the blast radius: prompt injection, per-person limits, the daily cap, and the audit trail.

## Where we stopped
<!-- bite: 0ac155b3-8817-4e8d-89d2-a409320f1d50 -->

Part 2 left read-only public tools in a stateless second process. The moment a tool touches Bayo's orders, three questions arrive at once: who is calling (no header auth survives `EventSource`-style clients, and this process has no Flask hooks), what did Bayo consent to (scopes), and what may that consent do (our existing permissions)?

## Think of it like this
<!-- bite: cd4dcabf-8a23-422a-bf46-e5ff99073a38 -->

Bayo hands his assistant a labelled key: "this key opens the menu cupboard and my order drawer, for this one assistant, until Tuesday". The key was cut by the bank (the authorization server), not by Mama — Mama only checks the stamp, the shop it's stamped for, and that the key matches a customer she knows. Even if Bayo himself works at Mama's, the assistant's key says *customer* on it, always: a key that could open the kitchen would be a different, scarier key, and we never cut one.

**Where the picture stops working.** A physical key can be copied; a token is bound to *this* shop by its audience claim, so a photograph of it is worthless at the market stall next door. That binding — `aud` equals our `/mcp` URL — is the check most implementations forget. Step 2 refuses to.

## Terms used in MCP in production
<!-- bite: 0d82cf25-b53c-4f45-a34d-66e5de828507 -->

1. **Authorization server (AS)**: This is the OAuth issuer: login pages, consent, token signing, JWKS publication. We do not build one (Step 1 says why).
2. **Protected resource metadata**: This is the JSON at `/.well-known/oauth-protected-resource` naming our resource URL, the AS, and supported scopes. Clients fetch it after a 401 challenge.
3. **Audience (`aud`)**: This is the claim naming *which* resource a token was issued for — here, our `/mcp` URL. Verified on every call.
4. **Scope**: This is a consent unit (`orders:read`, `orders:write`) the person grants one client. Scopes ride in the token and gate tools on top of role permissions.

## Step 1: how an MCP client logs in
<!-- bite: 41df3c34-7c45-4188-93e5-1975b62389ea -->

MCP uses OAuth, and the shape is set by the specification, so every client and server can work together. From our server's side, it goes like this:

1. **The assistant calls `/mcp` with no token.** We answer **401**, with a header pointing at our metadata:

   ```text
   HTTP/1.1 401 Unauthorized
   WWW-Authenticate: Bearer resource_metadata="http://127.0.0.1:8001/.well-known/oauth-protected-resource"
   ```

2. **The client reads our protected resource metadata**, which names the authorization server:

   ```json
   {
     "resource": "http://127.0.0.1:8001/mcp",
     "authorization_servers": ["https://auth.mamaput.example"],
     "scopes_supported": ["menu:read", "orders:read", "orders:write"],
     "bearer_methods_supported": ["header"]
   }
   ```

3. **The client sends Bayo to the authorization server's login page**, in his browser. He logs in to Mama Put (on Mama Put's page, never the assistant's) and sees: "*Bayo's Assistant* wants to: see the menu, see your orders, place orders for you." He approves.
4. **The client gets an access token**, with the **audience** set to our MCP server's address, `https://api.mamaput.example/mcp`. (It asked for that by sending a `resource` parameter during the login. That's part of the spec, so a token can't be stolen from one MCP server and used at another.)
5. **Every call to `/mcp` now carries `Authorization: Bearer <token>`**, and we check it.

Steps 2 to 4 are the client's and the authorization server's job. Ours is to publish the metadata, answer 401 correctly, and **check every token properly**.

Who runs the authorization server? It's a big job: login pages, consent screens, client registration, PKCE, refresh tokens, keys. Our Authentication 1–3 login is not one. Two sensible choices:

1. **A hosted identity provider** that supports what the MCP spec asks for. Many do now. Our users log in through it, and we link its user id to our `users` table.
2. **An open-source authorization server** you run yourself (Keycloak is common), with the same linking.

What you should **not** do is write your own OAuth server from scratch for this. A homemade authorization server is a lot of security-critical code to own.

Either way, from our MCP server's point of view the token is a **JWT** signed by the authorization server, and we check it with its public keys, which it publishes at a URL called its JWKS.

## Seeing the login
<!-- bite: 4371415f-c89e-4be9-afd1-7f46fc83d97c -->

Step 1's flow, from the first call with no token to an actor.

![How an assistant logs in as Bayo: a POST to /mcp with no token gets 401 with WWW-Authenticate pointing to the protected resource metadata (public, before auth); the metadata names the authorization server; Bayo logs in and approves scopes there; the access token's audience is the MCP URL; the MCP process middleware verifies signature (PyJWT against the AS JWKS), issuer, audience and algorithms, maps sub to a local user, and stamps an always-customer actor with scopes into the ASGI scope for tools to read](../../../images/fl-mcp-login.svg)

## Step 2: checking the token, in PyJWT idiom
<!-- bite: 018a9148-96cb-4d96-822f-a24660620d7d -->

Authentication 2 chose PyJWT, and the same library checks these tokens — with one difference: the keys are no longer a shared secret, they're the authorization server's published public keys. PyJWT's `PyJWKClient` fetches (and caches, and refetches on rotation) the JWKS.

`app/mcp/mcp_auth.py`. Because the MCP app is a **separate process** (Building an MCP Server 2), there is no Flask factory, no `g`, and no decorator chain to hang the check on — the SDK has no `Depends`, and this process has no `g.current_user` to fill. So the check is a small ASGI middleware wrapping the MCP app, which verifies the token and stamps the actor where tools can read it (the ASGI scope, reachable from FastMCP's request context). **Claim → actor mapping, stated plainly:** the verified JWT's `sub` maps to a local user row; the resulting `McpActor` is a small object with `id`, `role` (always `"customer"`), `client_id`, and `scopes` — shaped like our `AuthUser` because our services take an actor with those attributes, but built here, per request, from token claims. No session, no `g`, no hook: the middleware *is* the hook.

```python
import asyncio
import json

import jwt
from jwt import PyJWKClient


class McpActor:
    """Who an MCP call acts as. Always a customer — there is no staff MCP actor."""

    def __init__(self, user_id: int, client_id: str, scopes: frozenset[str]):
        self.id = user_id
        self.role = "customer"
        self.via = "mcp"
        self.client_id = client_id
        self.scopes = scopes


def verify_token(token: str, *, jwks_client: PyJWKClient, issuer: str,
                 audience: str, users) -> McpActor:
    """Sync PyJWT verification (batch 5's pins, public keys instead of a secret)."""
    signing_key = jwks_client.get_signing_key_from_jwt(token)
    payload = jwt.decode(
        token, signing_key.key,
        algorithms=["RS256", "ES256"],
        issuer=issuer,
        audience=audience,
    )
    user = users.find_by_external_subject(payload["sub"])
    if user is None:
        raise jwt.InvalidTokenError("unknown subject")
    return McpActor(
        user_id=user["id"],
        client_id=str(payload.get("client_id") or payload.get("azp") or "unknown"),
        scopes=frozenset(str(payload.get("scope", "")).split()),
    )
```

and the middleware around it (per-user rate limiting arrives in part 3; the limiter hook is placed here):

```python
class McpAuthMiddleware:
    """Wraps the MCP app: verify the Bearer token, or answer a JSON-RPC 401."""

    def __init__(self, app, *, issuer: str, jwks_url: str, resource_url: str,
                 metadata_url: str, users, limiter=None):
        self._app = app
        self._issuer = issuer
        self._resource_url = resource_url
        self._metadata_url = metadata_url
        self._users = users
        self._jwks = PyJWKClient(jwks_url)
        self._limiter = limiter

    async def _send_error(self, send, status: int, code: int, message: str, error: str = ""):
        extra = f', error="{error}"' if error else ""
        await send({
            "type": "http.response.start",
            "status": status,
            "headers": [(b"www-authenticate",
                         f'Bearer resource_metadata="{self._metadata_url}"{extra}'.encode())],
        })
        await send({"type": "http.response.body", "body": _jsonrpc_error(code, message)})

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return
        if scope.get("path", "").rstrip("/").endswith("/.well-known/oauth-protected-resource"):
            await self._app(scope, receive, send)   # public metadata: clients need it to log in
            return
        headers = dict(scope.get("headers", []))
        auth = headers.get(b"authorization", b"").decode()
        token = auth[7:] if auth.startswith("Bearer ") else ""
        if not token:
            await self._send_error(send, 401, -32001, "Please log in to Mama Put.")
            return
        try:
            actor = await asyncio.to_thread(
                verify_token, token,
                jwks_client=self._jwks, issuer=self._issuer,
                audience=self._resource_url, users=self._users,
            )
        except jwt.PyJWTError:
            await self._send_error(send, 401, -32001, "Please log in to Mama Put.", "invalid_token")
            return

        if self._limiter is not None:
            count = await asyncio.to_thread(self._limiter.count, f"mcp-user:{actor.id}", 60)
            if count is not None and count > 60:
                await self._send_error(send, 429, -32002, "Too many requests. Wait a minute.")
                return

        scope["mcp_actor"] = actor
        await self._app(scope, receive, send)
```

Two honesty notes on running sync verification inside an ASGI middleware. First, `jwt.decode` + a JWKS lookup is blocking work (a network fetch on cache miss/rotation), so it runs via `asyncio.to_thread` — the event loop never stalls on a key fetch, and `PyJWKClient`'s cache makes the common path a dict hit. Second, every failure mode — no token, bad signature, wrong audience, unknown subject — answers the *same* 401 shape (with `error="invalid_token"` where a token was presented): the door does not narrate which check failed.

Every check here stops a real attack:

1. **The signature, against the authorization server's keys.** Anyone can write a JWT; only the authorization server can sign one. `PyJWKClient` downloads the public keys and keeps them, fetching again when the server rotates them.
2. **`issuer`**: the token came from *our* authorization server, not another one that happens to use JWTs.
3. **`audience`**: the token was issued **for this MCP server** (`https://api.mamaput.example/mcp`). This is the check most often forgotten. Without it, a token Bayo gave some other app, from the same authorization server, would work here too.
4. **`algorithms`**: only the ones we expect. Never let the token choose its own algorithm.
5. **Expiry** is checked by `jwt.decode` automatically.
6. **The user still exists** (and, in your users table, isn't disabled). A valid token for a deleted account must not work.

`find_by_external_subject` looks up the user by the authorization server's id for them (`sub`), stored in a new column from `migrations/019_mcp.sql` (next after `018_riders_and_chat.sql`):

```sql
ALTER TABLE users ADD COLUMN external_subject text UNIQUE;
ALTER TABLE orders ADD COLUMN placed_via text NOT NULL DEFAULT 'app'
  CHECK (placed_via IN ('app', 'graphql', 'mcp'));
ALTER TABLE orders ADD COLUMN placed_by_client text;
ALTER TABLE orders DROP CONSTRAINT orders_status_check;
ALTER TABLE orders ADD CONSTRAINT orders_status_check
  CHECK (status IN ('pending', 'ready', 'collected', 'cancelled'));
```

The link is made when the user first logs in through the authorization server. If you link by email instead, only do it when the token says the email is **verified**; otherwise anyone who signs up there with Bayo's email address becomes Bayo here. (The `cancelled` status arrives in the same migration because MCP in Production 2's unpaid-order canceller needs it; the constraint name is migration 002's auto-named one — the live run verifies it, and scratch applied it cleanly.)

**And one rule the MCP spec states outright: never pass this token on.** If a tool needs to call another API (say, the notifications service in Splitting Out a Microservice 3), it uses *our* credentials for that service (Calling Other Services Safely 3), never Bayo's MCP token. A token passed along lets every service it touches act as Bayo anywhere the token works, and loses the "who is this for" check.

**The role is always `customer`.** Even if a staff member connects an assistant, MCP tools act only as a customer. There are no kitchen or admin tools here, at all. An AI with staff powers is a blast radius we don't need.

The metadata route lives on the MCP app itself (a FastMCP `custom_route`, registered *before* `streamable_http_app()` is built — scratch-caught ordering: routes added after the ASGI app exists never appear), and the middleware exempts its path so clients can fetch it unauthenticated:

```python
@mcp.custom_route("/.well-known/oauth-protected-resource", methods=["GET"])
async def protected_resource_metadata(request):
    from starlette.responses import JSONResponse
    return JSONResponse({
        "resource": os.environ.get("MCP_RESOURCE_URL", "http://127.0.0.1:8001/mcp"),
        "authorization_servers": [issuer],
        "scopes_supported": ["menu:read", "orders:read", "orders:write"],
        "bearer_methods_supported": ["header"],
    })
```

(Verified in scratch against the running entry point: metadata answers 200 at the root path unauthenticated; a tokenless `POST /mcp` answers 401 JSON-RPC with the `resource_metadata` challenge; a correctly-audienced RS256 token from a test JWKS passes to `tools/list`.)

## Step 3: scopes and the same permissions
<!-- bite: 2fe7d239-54bb-4c20-ad89-1063b2a0970b -->

Bayo approved some scopes. The assistant's tools must respect them, **and** Bayo's own permissions from Authorization 1 still apply. Both must say yes.

The SDK has **no `Depends`** — say it plainly, because the whole shape follows: there is no dependency-injection chain inside a tool handler to hang a guard on. So the scope check is a plain function called at the top of each personal tool, raising `ToolError` (the recoverable channel) when the consent isn't there. Tools read the actor from the FastMCP request context (the ASGI scope the middleware stamped):

`app/mcp/scopes.py`:

```python
def need_scope(actor, scope: str) -> None:
    if scope not in actor.scopes:
        raise ToolError(
            f"This assistant wasn't given permission to {scope.replace(':', ' ')} on Mama Put. "
            "Ask the person to reconnect it with that permission."
        )
```

Then each personal tool starts with its scope, and passes the actor to the service exactly as REST does:

```python
@mcp.tool()
def my_orders(ctx: Context, limit: int = 5) -> dict:
    """Lists the logged-in person's own recent orders at Mama Put, newest first,
    with status and whether each is paid."""
    actor = current_actor(ctx)
    need_scope(actor, "orders:read")

    def work():
        rows = orders_service.list_mine(actor, limit=min(max(limit, 1), 10))
        return {"orders": [...]}
    return safely(work, actor=actor, tool="my_orders")
```

(`current_actor(ctx)` reads `ctx.request_context.request.scope["mcp_actor"]` — the middleware's stamp — with an explicit override seam for in-memory tests, where no middleware ran. Either way the actor is built once, at the door, from verified claims.)

`create_mcp_server` takes the services, and because the transport is stateless (Building an MCP Server 2), each request's context carries exactly who it's acting for. `orders_service.list_mine(actor, ...)` is the same service call as REST's orders list scoped to the customer. It can only ever return Bayo's orders, because the service, not the tool, enforces that.

Why scopes on top of roles? Because Bayo might connect two assistants: one he trusts to place orders, and one that should only read the menu. Same Bayo, same role, different scopes. The role says what *Bayo* can do. The scope says what Bayo let *this assistant* do.

This lesson adds no Flask routes; the metadata route lives on the MCP app in its own process. The contract pin stays at **56**.

## The Python in this lesson
<!-- bite: 3eebbf2e-064f-4262-aec8-b4bd3b21ab59 -->

1. **`PyJWKClient(jwks_url)` + `get_signing_key_from_jwt(token)`**: PyJWT's JWKS fetcher. It caches keys by `kid` and refetches when an unknown `kid` appears — key rotation without restarts. The fetch itself is blocking network I/O, hence `asyncio.to_thread` in the middleware.
2. **`jwt.decode(token, key, algorithms=["RS256", "ES256"], issuer=..., audience=...)`**: One call performing signature, issuer, audience, algorithm allow-list and expiry checks — Authentication 2's pins, with public keys instead of our shared secret. Any failure raises a `jwt.PyJWTError` subclass and answers the same 401.
3. **A raw ASGI middleware class**: `__call__(scope, receive, send)` wraps the MCP app directly. It exists because this process has no Flask hooks and the SDK has no `Depends` — the check that must run *before* the tools has to live at the transport's edge, in the process that owns the transport.
4. **`scope["mcp_actor"] = actor`**: ASGI scope is the per-request dict threaded through every layer. FastMCP surfaces it on the context, so tools read the same actor the middleware built — the claim→actor mapping, stated once here and nowhere else.
5. **`frozenset(str(payload.get("scope", "")).split())`**: OAuth scopes arrive as one space-separated string. Splitting into a set makes the membership test in `need_scope` one line.

## Your project so far
<!-- bite: 5f0de405-1e42-4799-b8b0-85acb4b83491 -->

```text
mama-put/
├── .env · .env.example           ← NEW settings: AUTH_ISSUER, AUTH_JWKS_URL, MCP_RESOURCE_URL (MCP process)
├── migrations/
│   └── 019_mcp.sql               ← NEW: users.external_subject; orders.placed_via/by_client; 'cancelled' status
├── mcp_server.py                 ← metadata exemption + McpAuthMiddleware wrapping the app when AUTH_ISSUER set
└── app/
    └── mcp/
        ├── mcp_auth.py           ← NEW: PyJWT/JWKS verification, 401 JSON-RPC challenge, McpActor
        ├── scopes.py             ← NEW: need_scope (tool-level, no Depends in the SDK)
        └── server.py             ← NEW tool: my_orders (actor from request scope)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: c10f9a6c-9140-4e88-8c7b-c42e066fe4cd -->

1. **Skipping the audience check.** A token meant for another app becomes a token for yours. Always pin `audience` to the MCP resource URL.
2. **Looking for `g.current_user` in the MCP process.** There is no Flask, no `g`, no hook — claim→actor mapping in the middleware is the identity story here. Tools read the actor from context scope.
3. **Looking for `Depends` in the SDK.** There isn't one. Scope checks are explicit calls at the top of each personal tool, raising `ToolError`.
4. **Hand-rolling an OAuth server.** Login pages, consent, PKCE, rotation: hosted IdP or Keycloak, linked by `external_subject`. Link by verified email only, never by claimed email.
5. **Passing the user's token downstream.** Tools use *our* service credentials for other APIs (Calling Other Services Safely 3), never Bayo's MCP token.
6. **Gating the metadata route.** Clients fetch it *to* log in; a 401 there deadlocks the flow. Public path, exempted before auth, registered before the app is built.
7. **Staff-capable MCP actors.** Role is always customer, whatever Bayo's day-job role is. Kitchen and admin tools do not exist here.

## Check your understanding
<!-- bite: 6b038831-e501-46ee-add1-38beafcf20b4 -->

Try each one before you open the answer.

1. <!-- q: open id="1224edc8" -->
   An assistant calls `POST /mcp` with no token. Write the response's two load-bearing parts, and say what the client does next.

   <details><summary>Answer</summary>

   HTTP 401 with `WWW-Authenticate: Bearer resource_metadata="…/.well-known/oauth-protected-resource"` and a JSON-RPC error body (`-32001`). The client fetches that metadata, learns the authorization server and scopes, sends Bayo to its login/consent page in his browser, and returns with an audience-bound token it then presents on every call.

   </details>

2. <!-- q: mcq id="00f89c31" -->
   A validly-signed token from the right issuer arrives, but its `aud` names a different MCP server. What happens?

   - [x] 401 `invalid_token`: audience is verified against our resource URL on every call, so a token minted for another resource is worthless here
   - [ ] Accepted: signature and issuer are what matter
   - [ ] Accepted for read-only tools only
   - [ ] 403 with the audience echoed back

   <details><summary>Answer</summary>

   `jwt.decode(..., audience=<our /mcp URL>)` raises, and the middleware answers the uniform 401. This is the check that stops a token Bayo granted some other app (same AS, different resource) from working here — verified in scratch with a wrong-audience token refused while the right one passed to `tools/list`.

   </details>

3. <!-- q: exact id="4d5ecf27" answer="RS256" accept="RS256, ES256" -->
   Which signing algorithms does the verifier accept? (Name the first.)

   <details><summary>Answer</summary>

   `["RS256", "ES256"]` — an explicit allow-list pinned in the `jwt.decode` call (Authentication 2's discipline). The token never chooses its own algorithm; anything else raises before claims are trusted.

   </details>

4. <!-- q: open id="b7491f85" -->
   There is no `g.current_user` in the MCP process. So where does a tool's actor come from, and what two adaptations does that force?

   <details><summary>Answer</summary>

   The ASGI middleware verifies the JWT, maps `sub` to a local user, and stamps an `McpActor` into `scope["mcp_actor"]`; tools read it from the FastMCP request context. Adaptations: (1) sync verification runs via `asyncio.to_thread` so a JWKS fetch never stalls the loop; (2) authorization that REST expresses as decorators/`Depends` becomes explicit `need_scope(actor, …)` calls at the top of personal tools — the SDK has no dependency injection to hide them in.

   </details>

5. <!-- q: mcq id="abc01205" -->
   Bayo connects a second assistant with only `menu:read` granted. It calls `my_orders`. What does it get?

   - [x] A tool error naming the missing `orders:read` permission, telling it to ask Bayo to reconnect with that scope — Bayo's role would allow it, but his consent to *this* assistant doesn't
   - [ ] Bayo's orders, because his role allows reading them
   - [ ] A protocol-level 403 that ends the conversation
   - [ ] An empty list, silently

   <details><summary>Answer</summary>

   Scope first, service second: `need_scope` raises `ToolError` before any query runs. Role says what Bayo can do; scope says what Bayo let this assistant do — both must say yes, and the refusal is phrased so the model can ask the person to reconnect with more.

   </details>

## Practice
<!-- bite: bcc3dee1-3a16-409d-8274-373d66d5c638 -->

1. Against the running entry point with a test JWKS (Step 2's walk, as a script): no token → 401 with `resource_metadata`; wrong-audience token → 401; expired token → 401; good token → `tools/list` answers. Record all four before trusting the middleware.
2. Connect Bayo's assistant with only `orders:read` and ask it to place an order (part 2's tool doesn't exist yet — `my_orders` is the probe): confirm the scope error names the missing permission in words a person would understand.

**Done when** the metadata route answers unauthenticated, the four token cases (none/wrong-audience/expired/good) behave as above through the real HTTP endpoint, `my_orders` returns only the actor's orders, a scope-less call fails with a `ToolError` naming the permission, and no code path in the MCP process references `g` or a staff role.

## Before moving on
<!-- bite: b8aad660-a8f6-4a63-ab76-3e546ead1606 -->

The assistant now logs in *as Bayo*: audience-bound, scope-checked, always a customer, authenticated at the transport edge of its own process. Reading his orders is safe.

Placing them is the dangerous direction — one misunderstood sentence shouldn't spend his money. Part 2 builds the quote, the confirmation, and the rule that payment stays with the person.

**Next:** [[backend/frameworks/flask/06-other-ways-to-talk/059-mcp-in-production-2|MCP in Production 2: No Spending on a Guess]]. Quote-then-place with GETDEL take-once, three-valued elicitation confirmation, and payment kept with the person — plus the canceller that reclaims unpaid orders.

## Related
<!-- bite: 7b5ddcc8-a5bd-4a8a-9048-13ff7a29a5ae -->

- [[backend/frameworks/flask/06-other-ways-to-talk/057-mcp-server-2|Previous: Building an MCP Server 2]]
- [[backend/frameworks/flask/04-who-can-do-what/026-authentication-2|Authentication 2]] — PyJWT's pins, reused with public keys

## About this lesson
<!-- bite: f100c9f8-ef28-4143-abb5-604753eb98a7 -->

- **Not run yet:** written from [[backend/frameworks/express/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1]] in Flask idiom (OAuth discovery served by the MCP process itself — metadata `custom_route` registered before `streamable_http_app()` exists and exempted in the middleware, both scratch-caught orderings; PyJWT verification with signature/issuer/audience/algorithm pins run via `asyncio.to_thread` because sync JWKS fetches must not stall the ASGI loop; claim→actor mapping into ASGI scope since the MCP process has no `g.current_user` and the SDK has no `Depends`, so scope checks are explicit tool-level calls), and not run as a whole. Verified in scratch while writing against the live entry point: metadata unauthenticated, no-token and wrong-audience tokens refused 401, a correctly-audienced RS256 token from a test JWKS reaching `tools/list` and a tool call. Scratch ran on locally-present `postgres:16-alpine` + `redis:7-alpine`; lessons pin `postgres:17` / `redis:7` (official runs queued in LIVE-RUNS). Migration added: `019_mcp.sql`. No Flask routes added; contract pin stays 56.
- **Level:** Advanced. Lesson 58, part 1 of 3 on MCP in production, in [[backend/frameworks/flask/index|Flask]]. Covers the MCP OAuth flow (401 challenge, protected-resource metadata, audience-bound tokens), hosted/open-source authorization server choices over hand-rolled OAuth, PyJWT+JWKS verification in the separate MCP process with every check named, claim-to-actor mapping without Flask's `g`, always-customer actors, and scopes layered over the same service permissions as explicit tool-level checks.
