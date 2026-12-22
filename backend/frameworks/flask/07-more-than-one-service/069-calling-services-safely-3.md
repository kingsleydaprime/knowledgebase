---
id: a3ed6d4c-ac4a-484b-b670-1c10721f7377
---

# Calling Other Services Safely 3: Who's Calling?

**Service identity is proof of which service is calling, as opposed to which user.**

## Before you start
<!-- bite: a1150178-a4b8-4fe9-9029-78b8e4a6234c -->

You should have notifications' clients with deadlines, retries, a breaker and fallbacks from [[backend/frameworks/flask/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2]], the sync service-token interceptor from [[backend/frameworks/flask/06-other-ways-to-talk/055-grpc-2|gRPC 2]], and the token checks (issuer, audience, scopes) from [[backend/frameworks/flask/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1]].

After this lesson you will be able to:

1. Authenticate services to each other with short-lived tokens, each signed with that service's own private key.
2. Check a service token and its scope in the gRPC interceptor — default-deny, with a completeness test.
3. Encrypt the traffic between services with TLS, and say what mutual TLS adds.
4. Test deadlines, retries, the breaker, fallbacks and service auth by making them fail on purpose.

## What service identity is
<!-- bite: 0dcace61-2a89-432c-a0f0-c7aab87ad5ed -->

Notifications now calls the API carefully. But the API answers anyone who can reach port 50051, and `GetContact` hands out phone numbers. So how does the API know which service is calling, and what it's allowed to ask for? The API already knows how to check people (the Authentication and Authorization lessons). Now it checks programs the same way: who are you, and what are you allowed to do?

This is part 3 of 3. We see why the internal network isn't enough, have notifications sign short-lived tokens, have the API check them, encrypt the traffic, and then test everything in these three parts by breaking it on purpose.

## Where we stopped
<!-- bite: 93c6ea23-7484-4f10-90ee-1ff1ccc82cfa -->

Parts 1 and 2 made notifications a careful caller: deadlines, a few retries, a breaker and fallbacks. But the API still trusts any program that can reach port 50051 — gRPC 2's shared-secret interceptor is armed only when `SERVICE_TOKEN` is set, and one shared secret means one leak opens every method to every caller — and `GetContact` returns customers' email addresses and phone numbers.

## Terms used in this lesson
<!-- bite: 645950a6-e0ca-424a-bf35-439bbaeaa786 -->

1. **Service identity**: This is proof of *which service* is calling, as opposed to which user.
2. **Service token**: This is a short-lived signed token (here a JSON Web Token, a JWT) that a service sends with each call, saying which service it is and what it wants to do.
3. **Mutual TLS (mTLS)**: This is TLS (Transport Layer Security, the encryption GitHub-style `https` addresses use between browsers and servers) where both sides show a certificate, so the connection is encrypted and each side knows which service is on the other end.

## Step 1: who's calling?
<!-- bite: 7d473786-b246-4256-b924-cb38a830f0fd -->

Now the open door from Splitting Out 3. `GetContact` returns personal data, and right now it trusts anyone who can reach port 50051. "It's on the internal network" isn't enough: one compromised container, one misconfigured firewall, one curious engineer, and every customer's phone number is readable.

The API needs to know **which service** is calling and **what it's allowed to do**. The same idea as users (the Authentication and Authorization lessons), for programs.

There are two common approaches, and production systems often use both:

1. **Mutual TLS (mTLS).** Each service has its own certificate. Both sides check the other's certificate when connecting, so the connection is encrypted *and* each side knows who the other is. Strong, but managing certificates is work; service meshes (like Istio or Linkerd) exist largely to do it for you.
2. **Signed service tokens.** Each service has its own private key. For each call, it sends a short-lived JWT, signed with that key, saying who it is and what it wants to do. The receiver checks the signature with that service's **public** key.

We'll do tokens, because they need nothing new to run and they carry *permissions*, not just identity. Then we'll turn on TLS for encryption.

## Step 2: notifications signs
<!-- bite: 003c3111-ab52-4ae3-a43b-9aa7fb34a6aa -->

It has its own key pair (ES256: elliptic-curve signature with a 256-bit curve), the private half in its config, never anywhere else. PyJWT is already this subject's JWT library (Authentication 2), and one spelling trap is worth naming before the code: `jwt.encode` takes the expiry as an `exp` *claim*, not an `expires_in` keyword — the keyword raises `TypeError` (verified in scratch; the Express sibling's builder API misleads here).

```python
# notifications/service_auth.py
import threading
import time
from datetime import datetime, timedelta, timezone

import jwt


class ServiceAuth:
    """Signs short-lived ES256 service tokens, cached briefly per scope."""

    def __init__(self, private_key_pem: str, issuer: str = "notifications"):
        self._key = private_key_pem
        self._issuer = issuer
        self._cache: dict[str, tuple[str, float]] = {}
        self._lock = threading.Lock()

    def token(self, scope: str) -> str:
        now = time.monotonic()
        with self._lock:
            hit = self._cache.get(scope)
            if hit and hit[1] > now:
                return hit[0]
        issued = datetime.now(timezone.utc)
        signed = jwt.encode(
            {"scope": scope,
             "iss": self._issuer,
             "sub": f"service:{self._issuer}",
             "aud": "mama-put-api",
             "iat": issued,
             "exp": issued + timedelta(minutes=2)},
            self._key, algorithm="ES256", headers={"kid": f"{self._issuer}-1"})
        with self._lock:
            self._cache[scope] = (signed, now + 90)     # reuse 90 s of its 2 minutes
        return signed

    def metadata(self, scope: str) -> tuple[tuple[str, str], ...]:
        return (("authorization", f"Bearer {self.token(scope)}"),)
```

The cache lock is this runtime's tax again (Calling Safely 2): the consumer and sender threads both sign. Signing is cheap but pointless per call; 90 seconds of reuse inside a 2-minute life leaves a 30-second margin for clock skew between the services.

## Step 3: the API checks — in the interceptor, default-deny
<!-- bite: 666dd78a-c06c-4602-b1b1-426f3ef9703e -->

gRPC 2 already built the checking place: the sync `ServerInterceptor`, registered on the server constructor. This lesson replaces its shared secret with per-service public keys and a **scope table**, and keeps gRPC 2's honesty caveat in force: an unregistered interceptor protects nothing, so the unauthenticated-call test stays as the guard, joined now by a completeness test (Step 5).

```python
# app/grpc/service_auth.py
import jwt


class ServiceAuthInterceptor(grpc.ServerInterceptor):
    """Default-deny: a method with no scope in the table is refused, whoever calls."""

    def __init__(self, public_keys: dict[str, str], scopes_by_method: dict[str, str]):
        self._keys = public_keys                       # issuer -> PEM public key
        self._scopes = scopes_by_method               # "/mamaput.menu.v1.MenuService/GetDish" -> "menu:read"

    def intercept_service(self, continuation, handler_call_details):
        handler = continuation(handler_call_details)   # the real method's handler
        method = handler_call_details.method
        required_scope = self._scopes.get(method)
        if required_scope is None:
            return self._refuse(handler, grpc.StatusCode.PERMISSION_DENIED,
                                "no scope granted for this method")
        metadata = dict(handler_call_details.invocation_metadata)
        presented = metadata.get("authorization", "")
        token = presented[7:] if presented.startswith("Bearer ") else ""
        caller = self._verified_caller(token)
        if caller is None:
            return self._refuse(handler, grpc.StatusCode.UNAUTHENTICATED, "invalid service token")
        issuer, scopes = caller
        if required_scope not in scopes:
            return self._refuse(handler, grpc.StatusCode.PERMISSION_DENIED, f"needs {required_scope}")
        print(f"service call: {issuer} -> {method} (scope {required_scope})")
        return handler

    def _verified_caller(self, token: str):
        if not token:
            return None
        try:
            unverified_iss = jwt.decode(token, options={"verify_signature": False})["iss"]
        except Exception:                              # noqa: BLE001 - malformed token
            return None
        key = self._keys.get(unverified_iss)
        if key is None:
            return None
        try:
            claims = jwt.decode(token, key, algorithms=["ES256"],
                                issuer=unverified_iss, audience="mama-put-api")
        except jwt.PyJWTError:
            return None
        return unverified_iss, set(str(claims.get("scope", "")).split())

    def _refuse(self, real_handler, code, message):
        """The real handler's shape, with aborting behaviour (gRPC 2's refuse pattern)."""
        def refusing(request, context):
            context.abort(code, message)
        req_stream, res_stream = real_handler.request_streaming, real_handler.response_streaming
        return grpc.RpcMethodHandler(
            request_streaming=req_stream, response_streaming=res_stream,
            request_deserializer=real_handler.request_deserializer,
            response_serializer=real_handler.response_serializer,
            unary_unary=refusing if not req_stream and not res_stream else None,
            unary_stream=refusing if not req_stream and res_stream else None,
            stream_unary=refusing if req_stream and not res_stream else None,
            stream_stream=refusing if req_stream and res_stream else None)

```

(`_verified_caller` reads the `iss` claim *without* trusting it — verified in scratch that `jwt.decode(..., options={"verify_signature": False})` returns the claims — only to pick which public key to check with. The real check is the second `jwt.decode`, signature, issuer, audience and algorithm pinned. A forged `iss` just picks a key the forged signature won't match.)

One disagreement with the Express and FastAPI siblings is pinned here, because Flask's gRPC shape forces it: they pass the verified caller *into* the handler (`customers.contactFor(caller, ...)`), so services can log per-caller access from inside. A sync gRPC interceptor has no honest channel for that — the servicer context is the library's object, and stuffing attributes on it is a hack that breaks silently. So the check happens at the interceptor (the edge of the RPC), the interceptor itself logs the caller, and handlers stay caller-blind. The audit record exists; it lives one layer out. If a handler ever truly needs the caller, that need is the argument for checking in the handler instead — say so in `DECISIONS.md` when it happens.)

and the table is data, checked for completeness in Step 5:

```python
SERVICE_SCOPES = {
    "/mamaput.menu.v1.MenuService/GetDish": "menu:read",
    "/mamaput.menu.v1.MenuService/BatchGetDishes": "menu:read",
    "/mamaput.customers.v1.CustomersService/GetContact": "customers:read-contact",
}
```

## Seeing a service token checked
<!-- bite: 9999739e-3ad0-4166-8f8d-874fd01e1f39 -->

One call to `GetContact`, from signing to the answer, and every way it can be refused.

![Notifications signs a 2-minute ES256 token with its private key, issuer notifications, audience mama-put-api, scope customers:read-contact, reused for 90 seconds; the API interceptor reads the issuer only to pick the public key, then verifies; no token, a wrong key or an expired token gives UNAUTHENTICATED; a good token without the scope gives PERMISSION_DENIED; a good token with it gets the contact, and the caller is logged.](../../../images/fl10-service-token.svg)

## Step 3 (continued): what this gives us
<!-- bite: cc363f1d-3de0-4347-9aa3-3386a8294487 -->

Signing in one service and checking in the other adds up to six protections.

1. **Only services we know** (whose public key is in the API's config) can call at all.
2. **Each service only does what it's allowed.** Notifications has `customers:read-contact` and `menu:read`. A future reporting service might get `menu:read` only, and asking for a contact gives `PERMISSION_DENIED`.
3. **Tokens are short-lived** (2 minutes), so a stolen token is useless soon. They're signed fresh, and cached briefly so we don't sign one per call.
4. **The private key never leaves its service.** The API only has public keys, which can't sign anything. If the API was broken into, the attacker still couldn't pretend to be notifications. (And gRPC 2's shared secret is retired: the interceptor that checked it is replaced, not stacked.)
5. **Audience again** (MCP in Production 1): a token for `mama-put-api` can't be replayed at some other service.
6. **The caller is logged at the edge** — "notifications read customer 7's contact" is an interceptor log line now (the pattern pinned in Step 3), which is exactly the record you want when someone asks who has seen their data.

Generate a key pair once per service:

```bash
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out notifications-private.pem
openssl pkey -in notifications-private.pem -pubout -out notifications-public.pem
```

The private file goes into notifications' secrets (Production Config and Docker 1); the public one into the API's config as `SERVICE_PUBLIC_KEYS`. Neither goes in git.

## Step 4: encrypting the traffic
<!-- bite: 5fb730b4-1e3e-4fbf-9bbb-4cd72ee017a5 -->

Tokens prove who's calling, but with an insecure channel anyone who can watch the internal network can read the token and the contact details as they pass. In production, turn on TLS:

```python
# API server (sync grpc.server, Production Config and Docker 3 sets the certificates up)
server.add_secure_port(
    "[::]:50051",
    grpc.ssl_server_credentials(
        [(server_key_pem, server_cert_pem)],
        root_certificates=ca_pem,
        require_client_auth=False,          # True turns this into mutual TLS
    ),
)

# notifications client
channel = grpc.secure_channel(
    API_GRPC_URL, grpc.ssl_channel_credentials(root_certificates=ca_pem))
```

Setting `require_client_auth=True` also asks the client for *its* certificate, which is mutual TLS: then the connection itself proves which service is on the other end, and the token adds the permissions. Where certificates come from (your own small certificate authority, or a mesh that issues them automatically) is a deployment decision, and Production Config and Docker 3 sets up the simplest version for Docker Compose.

## Step 5: testing failure on purpose
<!-- bite: 3cd63213-bcb8-4d3b-bdc2-5e2de21b6fa8 -->

These behaviours only show up when things go wrong, so tests must make things go wrong:

1. **Deadlines**: a fake gRPC server whose handler waits 1 second; a client with a 0.1 s deadline must fail in about 0.1 s.
2. **Retries**: a fake that returns `UNAVAILABLE` twice then succeeds gets three calls and a success; one that returns `NOT_FOUND` gets exactly one call.
3. **The breaker**: five failures open it; the sixth call fails without reaching the fake (count the fake's calls); after the cool-down (the injected clock, no sleeping), one trial call goes through.
4. **Fallback**: with `GetDish` failing, `order.ready` still produces a text, worded without the dish name.
5. **Auth**: no token gives `UNAUTHENTICATED`; a token signed with the wrong key, `UNAUTHENTICATED`; an expired one, `UNAUTHENTICATED`; a good token without `customers:read-contact`, `PERMISSION_DENIED`; a good token with it, the contact. And the **completeness test**, gRPC 2's runtime gap test in new clothes: enumerate every method on the servicers and assert each one appears in `SERVICE_SCOPES` — add a method and forget its scope, and the suite fails by name instead of shipping a default-denied (or worse, default-allowed) RPC.
6. **The whole chain, by hand**: run both services, stop the API, then start it and pay. Then pause the API's process (`kill -STOP`) while notifications is handling messages, watch the breaker open in the logs, resume it (`kill -CONT`), and watch the breaker close and the messages go out.

## The Python in this lesson
<!-- bite: 880a4018-d471-439a-9b3f-61dbd3fd3559 -->

1. **`jwt.encode({...claims...}, key, algorithm="ES256")`**: PyJWT takes the whole claim set as one dict — `exp` as a `datetime` — and there is no `expires_in` keyword (verified `TypeError` in scratch). The builder-style spelling from other libraries does not exist here.
2. **`jwt.decode(token, options={"verify_signature": False})`**: reads claims without trusting them. Used for exactly one thing — choosing which public key to try — and never for a decision.
3. **`handler_call_details.method`**: the interceptor's view of *which RPC* is being called, as a `/package.Service/Method` string. That string is the scope table's key, which is what makes default-deny per method possible at this layer.
4. **`metadata` as a tuple of pairs on the client, a dict on the server**: sync gRPC clients send `(("authorization", "Bearer …"),)`; the interceptor receives `invocation_metadata` and dicts it. Same header, two spellings, one on each side of the wire.

## Your project so far
<!-- bite: dd9d40b4-bfba-4e1c-a23c-f28d1e52bdfc -->

```text
mama-put/
├── api/
│   ├── .env.example                      ← NEW: SERVICE_PUBLIC_KEYS (service -> public key)
│   └── app/grpc/
│       ├── service_auth.py               ← NEW: ServiceAuthInterceptor, default-deny scope table
│       ├── customers_server.py           ← unchanged handlers; the interceptor now gates them
│       └── menu_server.py                ← unchanged handlers; SERVICE_TOKEN secret retired
└── notifications/
    ├── .env.example                      ← NEW: SERVICE_PRIVATE_KEY, API_GRPC_URL
    ├── service_auth.py                   ← NEW: short-lived ES256 tokens, cached per scope
    └── clients/customers.py · menu.py    ← metadata(scope) on every call
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 45197f51-19ea-42a6-a919-6323dea09bbc -->

1. **Trusting the internal network.** Every service should prove who it is, and only get the permissions it needs.
2. **Long-lived service tokens, or one shared secret for every service.** One leak and everything is open. Per-service keys, short tokens.
3. **Never testing failure.** These paths only run on your worst day. Make them run in tests.
4. **Trusting the unverified `iss` further than key selection.** It chooses a key; the second decode does all the trusting.

## Limits and tradeoffs
<!-- bite: aef1a55c-6a72-4001-b70a-9a1f6edfc37b -->

1. **The interceptor logs the caller; handlers stay caller-blind.** Pinned in Step 3: the sync interceptor has no honest channel into the servicer, so per-caller audit lives at the RPC edge. Acceptable today (the log line is the record); a real requirement would move the check into the handlers and pay for it in repetition.
2. **A 2-minute token is a 2-minute window.** Stolen-token damage is bounded by expiry and scope, not eliminated; TLS (Step 4) is what stops the stealing. Short is a dial, not a wall.
3. **Default-deny fails closed on your own mistakes.** Add an RPC and forget its scope and production refuses it until the table learns — the completeness test exists precisely so that moment happens in the suite, not at lunch.

## Check your understanding
<!-- bite: 0947826a-c4f7-4090-9403-a1231652a2d8 -->

Try each one before you open the answer.

1. <!-- q: open id="fcbb5a64" -->
   Why does the API hold notifications' *public* key, and not a shared secret?

   <details><summary>Answer</summary>

   A public key can only *check* signatures, not make them. If the API was broken into, the attacker couldn't use what it holds to pretend to be notifications. With a shared secret (gRPC 2's interceptor), the API's copy could sign too — anyone holding it is notifications as far as every method is concerned.

   </details>

2. <!-- q: open id="1cb2f47a" -->
   A token for `customers:read-contact` is stolen from the network. What limits the damage?

   <details><summary>Answer</summary>

   It's only valid for 2 minutes, only for the audience `mama-put-api`, and only for that one scope. With TLS on, it can't be read off the network in the first place. And every use is logged with the caller, so misuse can be seen.

   </details>

3. <!-- q: mcq id="f21aa880" -->
   A future reporting service has a good token with only `menu:read`. It calls `GetContact`. What does it get?

   - [x] `PERMISSION_DENIED`
   - [ ] `UNAUTHENTICATED`
   - [ ] `NOT_FOUND`
   - [ ] The customer's contact

   <details><summary>Answer</summary>

   `PERMISSION_DENIED`: the API knows who it is (the token checked out) but it isn't allowed this. `UNAUTHENTICATED` is for "we don't know who you are".

   </details>

4. <!-- q: mcq id="33aa98a1" -->
   Someone sends a token with `iss: notifications`, but signed with their own key. What does the API answer?

   - [x] `UNAUTHENTICATED`
   - [ ] `PERMISSION_DENIED`
   - [ ] The contact, because the issuer matches
   - [ ] `UNAVAILABLE`

   <details><summary>Answer</summary>

   `UNAUTHENTICATED`. The issuer only picks which public key to check with; notifications' public key doesn't match their signature, so the verified decode fails.

   </details>

5. <!-- q: gap id="d42c0e2a" answers="2|two" -->
   Notifications' service tokens expire after ___ minutes, and each one is reused for 90 seconds.

   <details><summary>Answer</summary>

   2 minutes.

   </details>

6. <!-- q: open id="c152ddeb" -->
   The interceptor reads the `iss` claim before the token has been checked. Why is that safe?

   <details><summary>Answer</summary>

   It's used only to choose which public key to check with. Nothing is trusted until the second `jwt.decode` checks the signature, issuer, audience and algorithm with that key. A forged `iss` just picks a key the forged signature won't match.

   </details>

7. <!-- q: mcq id="e06a6a3c" -->
   A developer adds a new RPC, `RefundOrder`, and ships it. Nobody added it to `SERVICE_SCOPES`. What happens in production — and in the suite?

   - [x] Production refuses it (`PERMISSION_DENIED`, default-deny) and the completeness test fails by name in the suite
   - [ ] Production allows it: unlisted methods inherit the caller's other scopes
   - [ ] The server refuses to start until the table is complete
   - [ ] It works, because the interceptor only checks listed methods

   <details><summary>Answer</summary>

   Default-deny: no scope in the table, no entry. The completeness test (enumerate the servicers' methods, assert each is scoped) is what makes that failure a suite failure with the method's name on it, instead of a production surprise.

   </details>

8. <!-- q: mcq id="12d71305" -->
   A developer writes `jwt.encode({...}, key, algorithm="ES256", expires_in=120)`. What happens?

   - [x] `TypeError` at encode time: PyJWT takes expiry as an `exp` claim in the payload dict, and has no `expires_in` keyword (verified in scratch)
   - [ ] A token that never expires
   - [ ] A token expiring in 120 seconds, as intended
   - [ ] A warning, then a token expiring in 120 seconds

   <details><summary>Answer</summary>

   `TypeError: PyJWT.encode() got an unexpected keyword argument 'expires_in'`. Put `"exp": issued + timedelta(minutes=2)` in the claims dict instead. The builder-style API from other JWT libraries misleads here; PyJWT's is one dict.

   </details>

9. <!-- q: open id="2c220284" -->
   The Express sibling passes the verified caller into its handlers for audit logging; this lesson's interceptor only logs. What, concretely, would the Express shape cost in sync Flask gRPC, and what was chosen instead?

   <details><summary>Answer</summary>

   The servicer context is the gRPC library's object; stashing the caller on it (or in a thread-local the interceptor sets) is a hack that fails silently if the handler runs on a different thread than the interceptor assumed. Chosen instead: verify and scope-check at the interceptor, log the caller there, keep handlers caller-blind — the audit record exists, one layer out, with no hidden coupling.

   </details>

10. <!-- q: mcq id="951ee631" -->
    What does turning on TLS (Step 4) fix that service tokens alone do not, and what does `require_client_auth=True` add on top?

    - [x] TLS stops anyone on the network reading tokens and contact details in transit; requiring client certificates also proves the calling service at connection time, with the token still carrying permissions
    - [ ] TLS replaces the scope table
    - [ ] `require_client_auth` makes tokens unnecessary
    - [ ] TLS encrypts only the token, not the payload

    <details><summary>Answer</summary>

    Encryption of the whole stream — token *and* payload — so watching the wire yields nothing. `require_client_auth=True` adds mutual TLS: the connection itself proves which service is on the far end, and the short-lived token still carries the per-call permissions on top.

    </details>

## Practice
<!-- bite: 0c4cc74b-f7c6-487e-9ab6-ed61fba2f705 -->

1. Generate a key pair for notifications, and add service auth to every gRPC handler in the API, with scopes.
2. Write the tests from Step 5, including one for each auth outcome and the scope-completeness test.
3. Do the `kill -STOP` exercise from Step 5 and write down what the logs showed.

**Done when** a call without a service token gets `UNAUTHENTICATED` from every API method, a token without the right scope gets `PERMISSION_DENIED`, notifications still sends receipts and texts with its own token, and your notes from the `kill -STOP` exercise show the breaker opening and closing.

## Before moving on
<!-- bite: a067e5c0-cb12-4dfb-aa7d-c8b0bc2dd167 -->

Mama Put's services now call each other the way good neighbours borrow sugar: they ask briefly, don't keep knocking when nobody answers, manage without when they can, and always say who they are.

Inside, that is. From the outside, Mama Put now has two front doors: the API, and notifications, whose new preference, receipt and template routes the outside world has to reach. Two hosts for the phone app, CORS set up twice, rate limits counted twice, and a service written for the internal network suddenly facing the internet.

**Next:** [[backend/frameworks/flask/07-more-than-one-service/070-api-gateway|API Gateway: One Front Door]]. One gateway in front of both services, the jobs every request needs done once, and a login check that can't make logins.

## Related
<!-- bite: f56d791d-f920-46ae-9d57-df1adeab1ceb -->

- [[backend/frameworks/flask/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1]] — tokens with audiences and scopes, for people instead of services
- [[backend/frameworks/flask/04-who-can-do-what/028-authorization-1|Authorization 1]] — passing the actor on, the same way we pass the calling service (pinned difference in Step 3)
- [[backend/frameworks/flask/07-more-than-one-service/068-calling-services-safely-2|Previous: Calling Other Services Safely 2]]

## About this lesson
<!-- bite: c6c2f36e-c234-4ff4-ba9c-00be615e74ac -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/069-calling-services-safely-3|Calling Safely 3]] in Flask idiom (per-service ES256 tokens signed by notifications with PyJWT — `exp` as a claim, the `expires_in` keyword verified `TypeError` in scratch; checked in a **sync gRPC interceptor** that upgrades gRPC 2's shared secret to per-service public keys with a default-deny scope table and a runtime completeness test, its unregistered-interceptor caveat and unauthenticated test carried over; the caller is logged at the interceptor rather than passed into handlers — pinned, because the sync servicer context offers no honest channel for it; token cache lock-guarded for the two threads that sign), and not run as a whole. Verified in scratch while writing: ES256 sign/verify round-trip with PEM keys, expired and wrong-audience tokens rejected with PyJWT's named errors, unverified-`iss` decode for key selection, and the `expires_in` `TypeError`. The interceptor mechanics themselves were verified on the wire in gRPC 2's batch; the TLS/`ssl_server_credentials` snippet and the full two-service auth walk are queued in LIVE-RUNS. No HTTP routes added; pin stays 57.
- **Level:** Advanced. Lesson 69, part 3 of 3 on calling other services safely, in [[backend/frameworks/flask/index|Flask]]. Covers service identity with short-lived ES256 tokens signed by each service and checked with public keys in a default-deny interceptor, scopes per method with a completeness test, audience, caller logging at the RPC edge, TLS and mutual TLS for gRPC, and testing deadlines, retries, the breaker, fallbacks and service auth by making failures happen.
