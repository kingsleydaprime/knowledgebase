---
id: 3cf4ad48-ecab-4660-8173-e00ff538b446
---

# Calling Other Services Safely 3: Who's Calling?

**Service identity is proof of which service is calling, as opposed to which user.**

## Before you start
<!-- bite: e0f48de2-50ca-4b54-bd11-fb812d852f66 -->

You should have notifications' clients with deadlines, retries, a breaker and fallbacks from [[backend/frameworks/fastapi/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2]], and the token checks (issuer, audience, scopes) from [[backend/frameworks/fastapi/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1]].

After this lesson you will be able to:

1. Authenticate services to each other with short-lived tokens, each signed with that service's own private key.
2. Check a service token and its scope at the top of every gRPC handler — default-deny, with a completeness test over registered methods as the runtime substitute for a compiler that could enforce it.
3. Encrypt the traffic between services with TLS, and say what mutual TLS adds.
4. Test deadlines, retries, the breaker, fallbacks and service auth by making them fail on purpose.

## What service identity is
<!-- bite: bb6d73dd-b3f3-4b73-9eb0-64e541004b12 -->

Notifications now calls the API carefully. But the API answers anyone who can reach port 50051, and `GetContact` hands out phone numbers. So how does the API know which service is calling, and what it's allowed to ask for? The API already knows how to check people (the Authentication and Authorization lessons). Now it checks programs the same way: who are you, and what are you allowed to do?

This is part 3 of 3. We see why the internal network isn't enough, have notifications sign short-lived tokens, have the API check them, encrypt the traffic, and then test everything in these three parts by breaking it on purpose.

## Where we stopped
<!-- bite: fbc03a75-702e-4a57-a9d0-153f59dc7c66 -->

Parts 1 and 2 made notifications a careful caller: deadlines, a few retries, a breaker and fallbacks. But the API still trusts any program that can reach port 50051, and `GetContact` returns customers' email addresses and phone numbers.

## Terms used in this lesson
<!-- bite: 9d613bc1-5c41-4e9b-b0b7-0076d6e5f042 -->

1. **Service identity**: This is proof of *which service* is calling, as opposed to which user.
2. **Service token**: This is a short-lived signed token (here a JWT) that a service sends with each call, saying which service it is and what it wants to do.
3. **Mutual TLS (mTLS)**: This is TLS where both sides show a certificate, so the connection is encrypted and each side knows which service is on the other end.

## Step 1: who's calling?
<!-- bite: 3f579db6-bec2-48f9-b9e5-b0d5e40a39ff -->

Now the open door from Splitting Out a Microservice 3. `GetContact` returns personal data, and right now it trusts anyone who can reach port 50051. "It's on the internal network" isn't enough: one compromised container, one misconfigured firewall, one curious engineer, and every customer's phone number is readable.

The API needs to know **which service** is calling and **what it's allowed to do**. The same idea as users (the Authentication and Authorization lessons), for programs.

There are two common approaches, and production systems often use both:

1. **Mutual TLS (mTLS).** Each service has its own certificate. Both sides check the other's certificate when connecting, so the connection is encrypted *and* each side knows who the other is. Strong, but managing certificates is work; service meshes (like Istio or Linkerd) exist largely to do it for you.
2. **Signed service tokens.** Each service has its own private key. For each call, it sends a short-lived JWT, signed with that key, saying who it is and what it wants to do. The receiver checks the signature with that service's **public** key.

We'll do tokens, because they need nothing new to run and they carry *permissions*, not just identity. Then we'll turn on TLS for encryption.

## Step 2: notifications signs
<!-- bite: f8125141-8db8-479e-ae41-d9cd5d20bf58 -->

It has its own key pair (ES256 — Authentication 2's PyJWT choice, now per-service), the private half in its config, never anywhere else:

```python
import time

import jwt


class ServiceAuth:
    """Signs 2-minute service tokens, cached 90 s per scope."""

    def __init__(self, private_key_pem: str, issuer: str = "notifications"):
        self._key = private_key_pem
        self._issuer = issuer
        self._cache: dict[str, tuple[str, float]] = {}

    def token(self, scope: str) -> str:
        hit = self._cache.get(scope)
        now = time.time()
        if hit and hit[1] > now:
            return hit[0]
        token = jwt.encode(
            {"scope": scope},
            self._key, algorithm="ES256",
            issuer=self._issuer, subject=f"service:{self._issuer}",
            audience="mama-put-api", issued_at=int(now), exp=int(now) + 120,
        )
        self._cache[scope] = (token, now + 90)     # reuse for 90 s of its 2 minutes
        return token

    def metadata(self, scope: str) -> tuple[tuple[str, str], ...]:
        return (("authorization", f"Bearer {self.token(scope)}"),)
```

(PyJWT's `encode` needs the private key loaded from PEM text — `jwt.encode` accepts PEM bytes/str for asymmetric algorithms in current versions; the live run verifies against the installed PyJWT.)

## Step 3: the API checks — default-deny, with a completeness test
<!-- bite: 3bd0ffdf-56d6-4e5f-874d-71e345418779 -->

It holds each calling service's **public** key, from config. Checking happens in one helper called at the top of every handler:

```python
import jwt


class Caller:
    def __init__(self, service: str, scopes: frozenset[str]):
        self.service = service
        self.scopes = scopes


class ServiceAuthCheck:
    def __init__(self, public_keys: dict[str, str]):     # service name -> PEM public key
        self._keys = public_keys

    def require(self, context, scope: str) -> Caller:
        presented = dict(context.invocation_metadata()).get("authorization", "")
        token = presented[7:] if presented.startswith("Bearer ") else ""
        if not token:
            raise _grpc_error(grpc.StatusCode.UNAUTHENTICATED, "service token required")
        issuer = jwt.get_unverified_claims(token).get("iss")       # untrusted: only picks the key
        key = self._keys.get(issuer or "")
        if key is None:
            raise _grpc_error(grpc.StatusCode.UNAUTHENTICATED, "service token required")
        try:
            payload = jwt.decode(token, key, algorithms=["ES256"],
                                 issuer=issuer, audience="mama-put-api")
        except jwt.PyJWTError:
            raise _grpc_error(grpc.StatusCode.UNAUTHENTICATED, "invalid service token")
        scopes = frozenset(str(payload.get("scope", "")).split())
        if scope not in scopes:
            raise _grpc_error(grpc.StatusCode.PERMISSION_DENIED, f"needs {scope}")
        return Caller(service=issuer, scopes=scopes)
```

(`get_unverified_claims` reads the `iss` claim from the token *without* trusting it, only to pick which public key to check with — the same pattern MCP in Production 1 used for JWKS selection. The check itself is the verified `jwt.decode`.)

Registered methods and their required scopes live in one table, and the check is **default-deny**: a method with no table entry is refused, never passed:

```python
REQUIRED_SCOPES = {
    ("mamaput.menu.v1.MenuService/GetDish"): "menu:read",
    ("mamaput.menu.v1.MenuService/BatchGetDishes"): "menu:read",
    ("mamaput.customers.v1.CustomersService/GetContact"): "customers:read-contact",
}
```

and at the top of each handler:

```python
async def GetContact(self, request, context):
    caller = self._auth.require(context, REQUIRED_SCOPES["mamaput.customers.v1.CustomersService/GetContact"])
    contact = await self._customers.contact_for(caller, int(request.customer_id))
    return to_message(contact)
```

Now the honesty point this subject has made before, in Authorization 1's shape. In a language with exhaustive handler registration a compiler *could* force every method through the check. In Python nothing does: a new servicer method that forgets `require` is silently public. So this subject substitutes a **completeness test over registered methods** (the runtime `policy_gaps()` pattern from batch 5): a test walks the servicer's registered methods and asserts (a) every method appears in `REQUIRED_SCOPES`, and (b) calling each method with no metadata is refused `UNAUTHENTICATED`. Delete a `require` call in a scratch copy and the test fails naming that method — the same promise the route-protection audit made for `Depends`, kept the same way.

## Seeing a service token checked
<!-- bite: 88e7c25e-1956-41cc-882c-82c5bc3590df -->

One call to `GetContact`, from signing to the answer, and every way it can be refused.

![Notifications signs a 2-minute ES256 token with its private key, issuer notifications, audience mama-put-api, scope customers:read-contact, reused for 90 seconds; the API reads the issuer only to pick the public key, then verifies with PyJWT; no token, a wrong key or an expired token gives UNAUTHENTICATED; a good token without the scope gives PERMISSION_DENIED; a good token with it gets the contact, and the caller is logged](../../../images/fa-service-token.svg)

## Step 3 (continued): what this gives us
<!-- bite: 3b5180ca-5201-4f03-94d2-e4d2bdddc69f -->

Signing in one service and checking in the other adds up to six protections.

1. **Only services we know** (whose public key is in the API's config) can call at all.
2. **Each service only does what it's allowed.** Notifications has `customers:read-contact` and `menu:read`. A future reporting service might get `menu:read` only, and asking for a contact gives `PERMISSION_DENIED`.
3. **Tokens are short-lived** (2 minutes), so a stolen token is useless soon. They're signed fresh, and cached briefly so we don't sign one per call.
4. **The private key never leaves its service.** The API only has public keys, which can't sign anything. If the API were broken into, the attacker still couldn't pretend to be notifications.
5. **Audience again** (MCP in Production 1): a token for `mama-put-api` can't be replayed at some other service.
6. **The caller is passed to the service**, like the user in Authorization 2. `customers.contact_for(caller, ...)` can log "notifications read customer 7's contact", which is exactly the record you want when someone asks who has seen their data.

Generate a key pair once per service:

```bash
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out notifications-private.pem
openssl pkey -in notifications-private.pem -pubout -out notifications-public.pem
```

The private file goes into notifications' secrets (Production Config and Docker 1); the public one into the API's config. Neither goes in git.

## Step 4: encrypting the traffic
<!-- bite: e27061e3-1203-4aae-bf5e-3302ca6a48bc -->

Tokens prove who's calling, but with `add_insecure_port` anyone who can watch the internal network can read the token and the contact details as they pass. In production, turn on TLS:

```python
server_credentials = grpc.ssl_server_credentials(
    [(server_key, server_cert)], root_certificates=ca_cert, require_client_auth=False,
)
server = grpc.aio.server(credentials=server_credentials, interceptors=[...])
# client:
channel = grpc.aio.secure_channel(address, grpc.ssl_channel_credentials(root_certificates=ca_cert))
```

Setting `require_client_auth=True` on the server also asks the client for *its* certificate, which is mutual TLS: then the connection itself proves which service is on the other end, and the token adds the permissions. Where certificates come from (your own small certificate authority, or a mesh that issues them automatically) is a deployment configuration decision — honest limits: this subject states the requirement and the wiring, but certificate issuance/rotation is infrastructure work (Production Config and Docker 3 sets up the simplest version for Docker Compose), not something app code can wish into existence.

## Step 5: testing failure on purpose
<!-- bite: 5e53b6fe-67d7-4efa-822c-573a277af1c8 -->

These behaviours only show up when things go wrong, so tests must make things go wrong:

1. **Deadlines**: a fake gRPC server whose handler waits 1 second; a client with a 0.1-second deadline must fail in about 0.1 seconds.
2. **Retries**: a fake that returns `UNAVAILABLE` twice then succeeds gets three calls and a success; one that returns `NOT_FOUND` gets exactly one call.
3. **The breaker**: five counted failures in-window open it; the sixth call fails without reaching the fake (count the fake's calls); after the cool-down (fake clock), one trial call goes through.
4. **Fallback**: with `GetDish` failing, `order.ready` still produces a text, worded without the dish name.
5. **Auth**: no token gives `UNAUTHENTICATED`; a token signed with the wrong key, `UNAUTHENTICATED`; an expired one, `UNAUTHENTICATED`; a good token without `customers:read-contact`, `PERMISSION_DENIED`; a good token with it, the contact. Plus the completeness walk: every registered method refuses a tokenless call.
6. **The whole chain, by hand**: run both services, stop the API, then start it and pay. Then pause the API's process (`kill -STOP`) while notifications is handling messages, watch the breaker open in the logs, resume it (`kill -CONT`), and watch the breaker close and the messages go out.

## The Python in this lesson
<!-- bite: 32f3c3aa-41d4-40fc-a4ff-fdc0c0dd5794 -->

1. **`jwt.encode(..., algorithm="ES256")`**: PyJWT signs with the service's private PEM. The claims (`iss`, `aud`, `exp`, `scope`) are the whole credential — two minutes of it.
2. **`jwt.get_unverified_claims(token)`**: Reads claims without verifying, used *only* to select which public key to verify with. The verified `jwt.decode` immediately after is what trusts anything.
3. **`hmac.compare_digest`-style constant-time thinking, via PyJWT**: Signature comparison inside `decode` is constant-time in the library; the manual `==` on secrets is the thing to never write (Payments and Webhooks 2's `same_hex` lesson).
4. **Default-deny table + completeness test**: in Python the registry (`REQUIRED_SCOPES`) plus a walk-the-servicer test is the runtime substitute for compile-time exhaustiveness — batch 5's `policy_gaps()` pattern, applied to RPC methods.
5. **`grpc.ssl_server_credentials(..., require_client_auth=True)`**: One flag from server TLS to mutual TLS. The certificates themselves are deployment config, stated as such.

## Your project so far
<!-- bite: 519730a2-263c-4d70-9b53-1d09e133961a -->

```text
mama-put/
└── api + notifications/
    ├── notifications/app/clients/service_auth.py   ← NEW: signs 2-min ES256 tokens (own private key, cached 90 s)
    └── api/app/grpc/
        ├── service_auth.py                          ← NEW: public keys per service, require() default-deny check
        ├── menu_server.py · customers_server.py     ← every handler starts with require(context, scope)
        └── scopes.py                                ← NEW: REQUIRED_SCOPES table + completeness test
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 9db7de27-610a-47a3-9355-2e5662c36ee5 -->

1. **Trusting the network.** "Internal only" is one misconfiguration from public. Authenticate the caller, every call.
2. **One shared secret for all services.** Signing keys are per-service; the API holds only public keys. A leak of one service's key compromises one identity, not all.
3. **Long-lived tokens.** Two minutes, cached briefly. A stolen token should expire before lunch.
4. **Trusting `iss` without verifying.** Unverified claims only *select* the key. The verified decode is the check.
5. **A handler that forgets the check.** Nothing in Python reminds you. Default-deny table plus the completeness walk, or it will happen.

## Check your understanding
<!-- bite: eda8c1b7-d24a-4ab9-8010-9fc1ee7a3d99 -->

Try each one before you open the answer.

1. <!-- q: open id="e384aa37" -->
   An attacker who can reach port 50051 but has no keys calls `GetContact`. What happens, at each step?

   <details><summary>Answer</summary>

   No Bearer token (or an `iss` with no known public key): `UNAUTHENTICATED` before any customer data is touched. Even with a token signed by someone else's key, verification against notifications' public key fails the same way. The API never trusts reachability as identity.

   </details>

2. <!-- q: mcq id="773720f1" -->
   Notifications presents a validly-signed token whose scope is only `menu:read`, and calls `GetContact` (needs `customers:read-contact`). The API answers:

   - [x] `PERMISSION_DENIED`
   - [ ] `UNAUTHENTICATED`
   - [ ] The contact, with a warning logged
   - [ ] `UNAVAILABLE`

   <details><summary>Answer</summary>

   `PERMISSION_DENIED`: the caller is authenticated (signature, issuer, audience all check out) but not authorized for this scope. The two codes are kept distinct so callers can tell "fix your token" from "ask for more permission".

   </details>

3. <!-- q: exact id="c635dcef" answer="120" -->
   Tokens live two minutes. In seconds, how long is a stolen token useful? (Answer with the number of seconds.)

   <details><summary>Answer</summary>

   120 seconds (2 minutes), minus however much of it already elapsed — then it's dead, and the cache in the signing service re-signs fresh.

   </details>

4. <!-- q: open id="d498740d" -->
   A new gRPC method is added to the servicer and shipped without a `require` call. What catches it in this subject's design, and what would not?

   <details><summary>Answer</summary>

   The completeness test catches it: it walks every registered method asserting a `REQUIRED_SCOPES` entry and that a tokenless call is refused. Nothing in Python's type system catches it — which is exactly why the test exists, mirroring Authorization 1's gap test for the policy table.

   </details>

5. <!-- q: mcq id="a3f0bb75" -->
   Why per-service key pairs instead of one shared secret?

   - [x] The API holds only public keys; stealing one service's private key compromises only that identity, and the API can never mint tokens as anyone
   - [ ] Shared secrets are slower to verify
   - [ ] ES256 needs two keys per service
   - [ ] Tokens can't carry a shared secret

   <details><summary>Answer</summary>

   With a shared HS256 secret, every checker can also mint. Per-service ES256 means the API stores only public keys (useless for signing), and revoking one service is deleting one config entry.

   </details>

## Practice
<!-- bite: d1d582bb-5d0f-4e78-b098-3f71e06182a8 -->

1. Generate per-service ES256 key pairs, implement signing/checking, and put `require` at the top of every handler with the `REQUIRED_SCOPES` table.
2. Write the failure tests from Step 5, including deleting a `require` in a scratch copy to watch the completeness test fail by name. Then turn on TLS (server credentials) with tokens still on.

**Done when** tokenless/wrong-key/expired calls give `UNAUTHENTICATED`, wrong-scope gives `PERMISSION_DENIED`, the completeness walk passes (and fails on the scratch deletion), the breaker walks under a paused API process, and no private key appears anywhere in git history (`git log -S PRIVATE` clean — run it, don't trust it).

## Before moving on
<!-- bite: 0b5f7a5b-fdef-4ce0-82da-2e62942d9a78 -->

Services can now prove who they are, carry only the permissions they were given, and fail fast and politely when each other is sick — deadlines, retries, breaker, fallbacks, tokens, all tested by breaking things on purpose.

Next, the outside of the system: two services now have two front doors, two CORS policies, two rate limits, and a notifications service that was never built to face the internet. One gateway fixes the shape of that.

**Next:** [[backend/frameworks/fastapi/07-more-than-one-service/070-api-gateway|API Gateway: One Front Door]]. One gateway for both services, the edge jobs done once, and a login check with the API's public keys.

## Related
<!-- bite: c9120614-5569-4de6-a1e5-0a64f54bef82 -->

- [[backend/frameworks/fastapi/07-more-than-one-service/068-calling-services-safely-2|Previous: Calling Other Services Safely 2]]
- [[backend/frameworks/fastapi/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1]] — audience/issuer checks, reused here per service
- [[backend/frameworks/fastapi/04-who-can-do-what/028-authorization-1|Authorization 1]] — the gap-test completeness pattern

## About this lesson
<!-- bite: 4a807b1a-fdb8-4dac-9fb7-01df1f2b50e6 -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3]] in FastAPI/PyJWT/grpc.aio idiom, and not run. Adaptations pinned: service identity is short-lived (2-minute, 90-second-cached) ES256 JWTs in PyJWT idiom — each service signs with its own private key (batch 5's library choice reused), the API checks with per-service public keys selected by the *unverified* `iss` and then fully verified (signature, pinned algorithm, issuer, audience); scopes are enforced per method through a `REQUIRED_SCOPES` table with **default-deny** semantics, and because Python has no compile-time exhaustiveness over servicer methods, completeness is enforced by a runtime test walking registered methods (batch 5's `policy_gaps()` pattern, stated in-lesson). TLS/mTLS is wired (`grpc.ssl_server_credentials(..., require_client_auth=True)`) with certificate issuance honestly scoped as deployment configuration. Live-check risks: PyJWT PEM loading for ES256 sign/verify in the installed version, `get_unverified_claims` behaviour on malformed tokens, `invocation_metadata` casing, and the completeness walk's method enumeration against `grpc.aio` servicer registration.
- **Level:** Advanced. Lesson 69, part 3 of 3 on calling other services safely, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers per-service short-lived ES256 tokens signed with each service's own key, default-deny scope checks with a completeness test over registered methods, TLS and mutual TLS as deployment configuration, and testing the whole chain by breaking it on purpose.
