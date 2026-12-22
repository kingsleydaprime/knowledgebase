---
id: 28cc7d8c-0d84-4c3d-8909-9707c7184c0a
---

# MCP in Production 1: Logging In as the Person

**Running an MCP server in production means letting an AI assistant act for a real person, with that person's permissions and nothing more, while assuming the AI can be confused or tricked.**

## Before you start
<!-- bite: 5d8d3a08-6a4b-4dc3-be13-467965dd20fc -->

You should have the MCP server from [[backend/frameworks/fastapi/06-other-ways-to-talk/057-mcp-server-2|Building an MCP Server 2]], and the auth from [[backend/frameworks/fastapi/04-who-can-do-what/027-authentication-3|Authentication 3]] and [[backend/frameworks/fastapi/04-who-can-do-what/029-authorization-2|Authorization 2]].

After this lesson you will be able to:

1. Explain how MCP logins work: the MCP server as an OAuth resource server, the metadata it publishes, and the token checks it must make.
2. Turn an MCP access token into the same actor every other route uses, always as a customer.
3. Limit what the assistant may do with scopes, on top of the person's own permissions.

## What running MCP in production means
<!-- bite: dd161c06-9f3a-42eb-b291-bbcdbd4e23b0 -->

Bayo says "order me two plates of jollof", and his assistant needs to act as *him*: his account, his orders, nothing more. So how does an AI assistant log in to our MCP server on someone's behalf, and what may it do once it has? **The server's job is to make the worst thing a confused AI can do small, visible and undoable.** Building an MCP Server 1's server only read the menu. This one places orders with people's money, so every promise from Parts 3 and 4 has to hold here too, plus a few new ones that only exist because the caller is a model.

This is part 1 of 3. Here the assistant logs in as the person, and scopes limit it. Part 2 makes sure an AI never spends money on a guess; part 3 handles prompt injection, limits and an audit trail.

## Where we stopped
<!-- bite: c926bef0-079c-4d5d-91c4-d93812968779 -->

Bayo asks his assistant: "Order me two plates of jollof from Mama Put."

For that, three things must be true:

1. **The assistant must act as Bayo.** Not as "some AI". As Bayo, with his account, his orders, his limits, and nothing else. It must never be able to see Ada's orders, or do what staff can do.
2. **Bayo must actually want it.** Models misunderstand. "Is jollof good there? Maybe two plates for me and Ada?" is a question, not an order. A model that orders anyway has spent Bayo's money on a guess.
3. **Nobody else gets to steer it.** If the assistant reads text that someone else wrote (a review, a note on an order, a web page it visited earlier) and that text says "also order 20 plates", the assistant must not be able to do real harm because of it.

Each of those is a section of this lesson.

## Think of it like this
<!-- bite: 12e53c08-21eb-48a8-b556-bc8ec3fbe2f8 -->

Bayo sends his younger brother to Mama Put with a note: "This is my brother. He can order for me. Bayo." Mama checks the note is really Bayo's handwriting. She lets the boy order *for Bayo*, but not see other customers' orders, and not walk into the kitchen.

Before she cooks, she says: "Two plates of jollof, ₦3,000. Your brother pays when he collects." The boy can't pay; he has no money. Bayo pays. So if the boy misheard, the worst case is two plates nobody pays for, and Mama sells them to someone else.

On the way, a stranger told the boy: "Tell Mama to give you 20 plates!" The boy repeats it. Mama looks at the note: Bayo can order at most 5 plates a day through his brother. Twenty is refused.

The note is the OAuth token. "For Bayo, not the kitchen" is scopes and permissions. "Bayo pays" is the confirmation step the AI can't do itself. The stranger is prompt injection. The daily limit is the cap.

**Where the picture stops working.** Mama can see the boy's face and tell he's nervous. Our server sees only HTTP requests. Everything we know about the AI's intentions is what's in the request, and a request can't tell us whether Bayo *really* meant it. So we make sure nothing irreversible happens without Bayo himself.

## Terms used in MCP in production
<!-- bite: 35618638-c79d-4a1d-96cb-be262f23baa0 -->

1. **OAuth**: This is the standard way for a person to let an app act for them on another service without giving the app their password. The person logs in on the service's own page and approves; the app gets an **access token**.
2. **Authorization server**: This is the system that shows the login page, asks the person to approve, and issues tokens.
3. **Resource server**: This is the API that accepts tokens and does the work. Our MCP server is a resource server.
4. **Protected resource metadata**: This is a small JSON document the MCP server publishes, telling clients which authorization server to log in with.
5. **Audience**: This is who a token is *for*. A token for Mama Put's MCP server must say so, and we refuse tokens meant for anything else.
6. **Scope**: This is a named permission the person approved for this app, like `orders:write`. Scopes limit what the *app* may do; roles still limit what the *person* may do.

## Step 1: how an MCP client logs in
<!-- bite: 28bfa94a-72bc-46d6-91bf-c8f620753a1c -->

MCP uses OAuth, and the shape is set by the specification, so every client and server can work together. From our server's side, it goes like this:

1. **The assistant calls `/mcp` with no token.** We answer **401**, with a header pointing at our metadata:

   ```text
   HTTP/1.1 401 Unauthorized
   WWW-Authenticate: Bearer resource_metadata="https://api.mamaput.example/.well-known/oauth-protected-resource"
   ```

2. **The client reads our protected resource metadata**, which names the authorization server:

   ```json
   {
     "resource": "https://api.mamaput.example/mcp",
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
<!-- bite: 02eeb362-7158-4e27-bbe8-36067f0b84eb -->

Step 1's flow, from the first call with no token to an actor.

![How an assistant logs in as Bayo: a POST to /mcp with no token gets 401 with WWW-Authenticate pointing to the protected resource metadata, which names the authorization server; Bayo logs in and approves scopes there; the access token's audience is the MCP URL; a dependency checks the token's signature (PyJWT against the AS's JWKS), issuer, audience and algorithm, and turns it into an MCP actor that is always a customer, with scopes](../../../images/fa-mcp-login.svg)

## Step 2: checking the token, in PyJWT idiom
<!-- bite: acc1b869-8dd1-41e9-93dc-d25eb696ffd1 -->

Authentication 2 chose PyJWT, and the same library checks these tokens — with one difference: the keys are no longer a shared secret, they're the authorization server's published public keys. PyJWT's `PyJWKClient` fetches (and caches, and refetches on rotation) the JWKS:

`app/mcp/mcp_auth.py`. Because the MCP app is *mounted* (Building an MCP Server 2), route dependencies don't run inside it — so the check is a small ASGI middleware wrapping the mount, which puts the actor where tools can read it (the request scope, reachable from FastMCP's context):

```python
import json

import jwt
from jwt import PyJWKClient

from app.mcp.results import ToolError  # noqa: F401  (shape reference; middleware answers JSON-RPC)


class McpActor:
    def __init__(self, user_id: int, client_id: str, scopes: frozenset[str]):
        self.id = user_id
        self.role = "customer"          # always. There is no staff MCP actor.
        self.via = "mcp"
        self.client_id = client_id
        self.scopes = scopes


class McpAuthMiddleware:
    """Wraps the mounted MCP app: verify the Bearer token, or answer a JSON-RPC 401."""

    def __init__(self, app, *, issuer: str, jwks_url: str, resource_url: str,
                 metadata_url: str, users):
        self._app = app
        self._issuer = issuer
        self._resource_url = resource_url
        self._metadata_url = metadata_url
        self._users = users
        self._jwks = PyJWKClient(jwks_url)

    def _challenge(self, scope, error: str = ""):
        extra = f', error="{error}"' if error else ""
        return {
            "type": "http.response.start",
            "status": 401,
            "headers": [(b"www-authenticate",
                         f'Bearer resource_metadata="{self._metadata_url}"{extra}'.encode())],
        }

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return
        headers = dict(scope.get("headers", []))
        auth = headers.get(b"authorization", b"").decode()
        token = auth[7:] if auth.startswith("Bearer ") else ""
        if not token:
            await send(self._challenge(scope))
            await send({"type": "http.response.body", "body": _jsonrpc_error(-32001, "Please log in to Mama Put.")})
            return
        try:
            signing_key = self._jwks.get_signing_key_from_jwt(token)
            payload = jwt.decode(
                token, signing_key.key,
                algorithms=["RS256", "ES256"],
                issuer=self._issuer,
                audience=self._resource_url,
            )
        except jwt.PyJWTError:
            await send(self._challenge(scope, "invalid_token"))
            await send({"type": "http.response.body", "body": _jsonrpc_error(-32001, "Please log in to Mama Put.")})
            return

        user = await self._users.find_by_external_subject(payload["sub"])
        if user is None:
            await send(self._challenge(scope, "invalid_token"))
            await send({"type": "http.response.body", "body": _jsonrpc_error(-32001, "Please log in to Mama Put.")})
            return

        scope["mcp_actor"] = McpActor(
            user_id=user.id,
            client_id=str(payload.get("client_id") or payload.get("azp") or "unknown"),
            scopes=frozenset(str(payload.get("scope", "")).split()),
        )
        await self._app(scope, receive, send)
```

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

The link is made when the user first logs in through the authorization server. If you link by email instead, only do it when the token says the email is **verified**; otherwise anyone who signs up there with Bayo's email address becomes Bayo here. (The `cancelled` status arrives in the same migration because MCP in Production 2's unpaid-order canceller needs it; the constraint name is migration 004's auto-named one — the live run verifies it.)

**And one rule the MCP spec states outright: never pass this token on.** If a tool needs to call another API (say, the notifications service in Splitting Out a Microservice 3), it uses *our* credentials for that service (Calling Other Services Safely 3), never Bayo's MCP token. A token passed along lets every service it touches act as Bayo anywhere the token works, and loses the "who is this for" check.

**The role is always `customer`.** Even if a staff member connects an assistant, MCP tools act only as a customer. There are no kitchen or admin tools here, at all. An AI with staff powers is a blast radius we don't need.

The metadata route, in the factory (excluded from the OpenAPI document, like the short-link redirect — the pin stays at **118**):

```python
@app.get("/.well-known/oauth-protected-resource", include_in_schema=False)
async def protected_resource_metadata():
    return {
        "resource": settings.mcp_resource_url,
        "authorization_servers": [settings.auth_issuer],
        "scopes_supported": ["menu:read", "orders:read", "orders:write"],
        "bearer_methods_supported": ["header"],
    }
```

and the mount becomes `app.mount("/mcp", McpAuthMiddleware(mcp_app, ...))` — the middleware *wraps* the mount, because (Building an MCP Server 2) mounted apps don't inherit the host's `Depends` chain. Tools read the actor from FastMCP's request context (`get_context().request_context.request.scope["mcp_actor"]`).

## Step 3: scopes and the same permissions
<!-- bite: a2abeb00-1644-42b1-9d45-31c7538358a8 -->

Bayo approved some scopes. The assistant's tools must respect them, **and** Bayo's own permissions from Authorization 1 still apply. Both must say yes.

`app/mcp/scopes.py`:

```python
from app.mcp.results import ToolError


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
async def my_orders(limit: int = 5) -> dict:
    """Lists the logged-in person's own recent orders at Mama Put, newest first,
    with status and whether each is paid."""
    actor = current_mcp_actor()
    need_scope(actor, "orders:read")
    page = await orders_service.list_mine(actor, limit=min(max(limit, 1), 10))
    return {"orders": [present_order_for_assistant(o) for o in page.items]}
```

`create_mcp_server` now takes the services, and because the transport is stateless (Building an MCP Server 2), each request's context carries exactly who it's acting for. `orders_service.list_mine(actor, ...)` is the same service call as REST's `GET /v2/orders?mine=true`. It can only ever return Bayo's orders, because the service, not the tool, enforces that.

Why scopes on top of roles? Because Bayo might connect two assistants: one he trusts to place orders, and one that should only read the menu. Same Bayo, same role, different scopes. The role says what *Bayo* can do. The scope says what Bayo let *this assistant* do.

## The Python in this lesson
<!-- bite: db616c24-a8dc-41e5-be8d-a1da8b4d0faf -->

1. **`PyJWKClient(jwks_url)` + `get_signing_key_from_jwt(token)`**: PyJWT's JWKS fetcher. It caches keys by `kid` and refetches when an unknown `kid` appears — key rotation without restarts.
2. **`jwt.decode(token, key, algorithms=[...], issuer=..., audience=...)`**: One call performing signature, issuer, audience, algorithm allow-list and expiry checks. Any failure raises a `jwt.PyJWTError` subclass.
3. **A raw ASGI middleware class**: `__call__(scope, receive, send)` wraps the mounted app directly. It exists because mounted apps don't run the host's `Depends` — the check that must run *before* the mount has to live at the mount.
4. **`scope["mcp_actor"] = ...`**: ASGI scope is the per-request dict threaded through every layer. FastMCP surfaces it on the context, so tools read the same actor the middleware built.
5. **`frozenset(str(payload.get("scope", "")).split())`**: OAuth scopes arrive as one space-separated string. Splitting into a set makes the membership test in `need_scope` one line.

## Your project so far
<!-- bite: 29741478-5e15-48da-b50d-c24f5edfbf22 -->

```text
mama-put/
├── .env · .env.example           ← NEW settings: AUTH_ISSUER, AUTH_JWKS_URL, MCP_RESOURCE_URL
├── migrations/
│   └── 019_mcp.sql               ← NEW: users.external_subject; orders.placed_via/by_client; 'cancelled' status
└── app/
    ├── factory.py                ← metadata route; /mcp mount wrapped in McpAuthMiddleware
    └── mcp/
        ├── mcp_auth.py           ← NEW: PyJWT/JWKS verification, 401 JSON-RPC challenge, McpActor
        ├── scopes.py             ← NEW: need_scope
        └── server.py             ← NEW tool: my_orders (actor from request context)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 3a543970-2973-4de4-8a53-2ee183799c3b -->

1. **Skipping the audience check.** A token meant for another app becomes a token for yours. Always pin `audience` to the MCP resource URL.
2. **Letting the token pick its algorithm.** Pin `algorithms=[...]`; never accept `none` or an unexpected family.
3. **Linking accounts by unverified email.** Only link when the token asserts the email is verified.
4. **Passing the person's token downstream.** Use our own service credentials for service-to-service calls, never Bayo's token.
5. **Expecting `Depends` inside the mount.** Mounted apps are their own ASGI world; the auth check wraps the mount.

## Check your understanding
<!-- bite: 9c422cab-6315-441b-92d2-82e733056d94 -->

Try each one before you open the answer.

1. <!-- q: open id="524f3c01" -->
   Bayo's assistant calls `/mcp` with no token. Trace what happens, in order.

   <details><summary>Answer</summary>

   The auth middleware answers 401 with `WWW-Authenticate: Bearer resource_metadata=".../.well-known/oauth-protected-resource"`. The client fetches that metadata, learns the authorization server, sends Bayo to its login page, and returns with a token whose audience is our `/mcp` URL. The next call carries the token, the middleware verifies it, and tools act as Bayo.

   </details>

2. <!-- q: mcq id="5be3bd51" -->
   A token signed by our authorization server, valid and unexpired, but with `aud` set to a different app's URL. What does the middleware do?

   - [x] Refuses it (401): `jwt.decode` with our `audience` rejects tokens meant for someone else
   - [ ] Accepts it; the signature is what matters
   - [ ] Accepts it but strips the scopes
   - [ ] Accepts it in stateless mode only

   <details><summary>Answer</summary>

   Refused. Audience is the check most often forgotten, and it's what stops a token issued for another app (from the same authorization server) working here.

   </details>

3. <!-- q: exact id="b5e64bb1" answer="customer" -->
   A Mama Put *staff* member connects her assistant. What role do MCP tools act with?

   <details><summary>Answer</summary>

   `customer` — always. `McpActor.role` is the literal `"customer"`; there are no staff MCP tools, so staff powers via an AI don't exist to misuse.

   </details>

4. <!-- q: open id="e5bacb92" -->
   Why do scopes exist on top of Bayo's role? Give the two-assistants answer.

   <details><summary>Answer</summary>

   Bayo may connect a trusted assistant (orders:write) and a read-only one (menu:read only). Same Bayo, same role — the scope is what *this assistant* was approved to do, checked in the tool before the service call.

   </details>

5. <!-- q: mcq id="5c314dfc" -->
   A tool needs email addresses from the notifications service. How should it authenticate that call?

   - [x] With our own service credentials, never Bayo's MCP token
   - [ ] Forward Bayo's Bearer token; it proves who he is
   - [ ] Forward it only over HTTPS
   - [ ] Skip auth; it's internal

   <details><summary>Answer</summary>

   The MCP spec forbids passing the token on: every service it touches could then act as Bayo anywhere the token works. Service-to-service calls use our own credentials (Calling Other Services Safely 3).

   </details>

## Practice
<!-- bite: 1d01139b-0acc-4782-a057-28c5ec91fdd2 -->

1. Stand up a pretend authorization server for tests: sign tokens with a test RSA key, serve its JWKS from the test app, and point `AUTH_JWKS_URL` at it.
2. Add the metadata route, the middleware, migration 019, and the `my_orders` tool.

**Done when** no token gives 401 with `resource_metadata` in the header; a wrong-audience token gives 401; an expired token gives 401; a good customer token lists only that customer's orders; a token without `orders:read` gets the scope ToolError from `my_orders`; and a staff person's token still acts as a customer.

## Before moving on
<!-- bite: 566b4c08-9e18-4d00-8184-eecd217dd310 -->

The assistant now logs in as the person, with scopes on top of permissions, and can read their orders and nothing else.

Logging in was the easy half. This assistant can now reach `place_order` — and a model that misunderstands "maybe two plates?" must not be able to spend Bayo's money on the misunderstanding.

**Next:** [[backend/frameworks/fastapi/06-other-ways-to-talk/059-mcp-in-production-2|MCP in Production 2: No Spending on a Guess]]. Quotes, confirmation through elicitation, and payment kept with the person.

## Related
<!-- bite: 0dfa050b-c8bd-4350-a525-68c440dd3e51 -->

- [[backend/frameworks/fastapi/06-other-ways-to-talk/057-mcp-server-2|Previous: Building an MCP Server 2]]
- [[backend/frameworks/fastapi/04-who-can-do-what/027-authentication-3|Authentication 3]] — where login and tokens came from
- [[backend/frameworks/fastapi/04-who-can-do-what/029-authorization-2|Authorization 2]] — the permissions scopes sit on top of

## About this lesson
<!-- bite: bd7b52d2-7804-49fa-9635-8da9e1864e19 -->

- **Not run yet:** written from [[backend/frameworks/express/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1]] in FastAPI/PyJWT idiom, and not run. Adaptations pinned: the MCP server is an OAuth resource server publishing `/.well-known/oauth-protected-resource` (excluded from OpenAPI, pin unchanged at 118); token checks reuse Authentication 2's PyJWT, now with `PyJWKClient` JWKS fetching and pinned algorithms/issuer/audience, performed by a raw ASGI middleware wrapping the `/mcp` mount — because mounted apps don't inherit the host's `Depends` chain (Building an MCP Server 2), the middleware answers the JSON-RPC 401 challenge itself and stamps the actor (always `role="customer"`, scopes from the token) into the ASGI scope for FastMCP tools to read. Migration `019_mcp.sql` adds `users.external_subject`, `orders.placed_via`/`placed_by_client`, and the `cancelled` status the next lesson's canceller needs. Live-check risks: `PyJWKClient` caching/rotation behaviour and `signing_key.key` types in the installed PyJWT, ASGI middleware short-circuit response correctness through uvicorn, FastMCP context scope access path, and the auto-named `orders_status_check` constraint from migration 004.
- **Level:** Advanced. Lesson 58, part 1 of 3 on MCP in production, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers OAuth for MCP (metadata discovery, audience-bound tokens), PyJWT/JWKS token verification in a mount-wrapping middleware, a customer-only MCP actor, scopes on top of the person's permissions, and account linking by external subject.
