---
id: c4b5b213-97fc-44f4-b371-bd61f404e07d
---

# Calling Other Services Safely 3: Who's Calling?

Notifications now calls the API carefully. But the API answers anyone who can reach port 50051, and `GetContact` hands out phone numbers. So how does the API know which service is calling, and what it's allowed to ask for?

## Before you start
<!-- bite: ab62595f-c7f8-4a0a-89a2-a4f4075b82d0 -->

You should have notifications' clients with deadlines, retries, a breaker and fallbacks from [[backend/frameworks/express/07-more-than-one-service/067-calling-services-safely-2|Calling Other Services Safely 2]], and the token checks (issuer, audience, scopes) from [[backend/frameworks/express/06-other-ways-to-talk/057-mcp-in-production-1|MCP in Production 1]].

After this lesson you will be able to:

1. Authenticate services to each other with short-lived tokens, each signed with that service's own private key.
2. Check a service token and its scope at the top of every gRPC handler.
3. Encrypt the traffic between services with TLS, and say what mutual TLS adds.
4. Test deadlines, retries, the breaker, fallbacks and service auth by making them fail on purpose.

## What service identity is
<!-- bite: 49787f24-2ff6-41c9-92ac-51537a730371 -->

**Service identity is proof of which service is calling, as opposed to which user.** The API already knows how to check people (the Authentication and Authorization lessons). Now it checks programs the same way: who are you, and what are you allowed to do?

This is part 3 of 3. We see why the internal network isn't enough, have notifications sign short-lived tokens, have the API check them, encrypt the traffic, and then test everything in these three parts by breaking it on purpose.

## Where we stopped
<!-- bite: 539553bb-f5dd-46d6-ab4f-1d8b6e36b500 -->

Parts 1 and 2 made notifications a careful caller: deadlines, a few retries, a breaker and fallbacks. But the API still trusts any program that can reach port 50051, and `GetContact` returns customers' email addresses and phone numbers.

## Terms used in this lesson
<!-- bite: 0efc4d7b-8aee-4cb9-97e8-86442bb3d086 -->

1. **Service identity**: This is proof of *which service* is calling, as opposed to which user.
2. **Service token**: This is a short-lived signed token (here a JWT) that a service sends with each call, saying which service it is and what it wants to do.
3. **Mutual TLS (mTLS)**: This is TLS where both sides show a certificate, so the connection is encrypted and each side knows which service is on the other end.

## Step 1: who's calling?
<!-- bite: 4f415b67-6f38-45e9-8db2-58f85a797043 -->

Now the open door from Splitting Out a Microservice 3. `GetContact` returns personal data, and right now it trusts anyone who can reach port 50051. "It's on the internal network" isn't enough: one compromised container, one misconfigured firewall, one curious engineer, and every customer's phone number is readable.

The API needs to know **which service** is calling and **what it's allowed to do**. The same idea as users (the Authentication and Authorization lessons), for programs.

There are two common approaches, and production systems often use both:

1. **Mutual TLS (mTLS).** Each service has its own certificate. Both sides check the other's certificate when connecting, so the connection is encrypted *and* each side knows who the other is. Strong, but managing certificates is work; service meshes (like Istio or Linkerd) exist largely to do it for you.
2. **Signed service tokens.** Each service has its own private key. For each call, it sends a short-lived JWT, signed with that key, saying who it is and what it wants to do. The receiver checks the signature with that service's **public** key.

We'll do tokens, because they need nothing new to run and they carry *permissions*, not just identity. Then we'll turn on TLS for encryption.

## Step 2: notifications signs
<!-- bite: a4d60a4b-04b2-4694-ace2-3e7365bce898 -->

It has its own key pair (ES256), the private half in its config, never anywhere else:

```ts
// notifications/src/clients/service-auth.ts
import { SignJWT, importPKCS8 } from "jose";
import * as grpc from "@grpc/grpc-js";

export async function createServiceAuth(privateKeyPem: string) {
  const key = await importPKCS8(privateKeyPem, "ES256");
  const cache = new Map<string, { token: string; until: number }>();

  async function token(scope: string) {
    const hit = cache.get(scope);
    if (hit && hit.until > Date.now()) return hit.token;
    const signed = await new SignJWT({ scope })
      .setProtectedHeader({ alg: "ES256" })
      .setIssuer("notifications")
      .setSubject("service:notifications")
      .setAudience("mama-put-api")
      .setIssuedAt()
      .setExpirationTime("2m")
      .sign(key);
    cache.set(scope, { token: signed, until: Date.now() + 90_000 });   // reuse for 90 s of its 2 minutes
    return signed;
  }

  return {
    async metadata(scope: string) {
      const metadata = new grpc.Metadata();
      metadata.set("authorization", `Bearer ${await token(scope)}`);
      return metadata;
    },
  };
}
```

## Step 3: the API checks
<!-- bite: 4eb65c6f-a8f2-445f-9f06-2d60e3576eda -->

It holds each calling service's **public** key, from config, `api/src/grpc/service-auth.ts`:

```ts
import { jwtVerify, importSPKI } from "jose";
import * as grpc from "@grpc/grpc-js";

type Caller = { service: string; scopes: Set<string> };

export async function createServiceAuthCheck(publicKeys: Record<string, string>) {
  const keys = new Map<string, Awaited<ReturnType<typeof importSPKI>>>();
  for (const [service, pem] of Object.entries(publicKeys)) keys.set(service, await importSPKI(pem, "ES256"));

  return async function requireService(call: grpc.ServerUnaryCall<unknown, unknown>, scope: string): Promise<Caller> {
    const header = String(call.metadata.get("authorization")[0] ?? "");
    const token = header.startsWith("Bearer ") ? header.slice(7) : "";
    const issuer = token ? decodeIssuer(token) : null;
    const key = issuer ? keys.get(issuer) : undefined;
    if (!key) throw grpcError(grpc.status.UNAUTHENTICATED, "service token required");

    try {
      const { payload } = await jwtVerify(token, key, { issuer, audience: "mama-put-api", algorithms: ["ES256"] });
      const scopes = new Set(String(payload.scope ?? "").split(" "));
      if (!scopes.has(scope)) throw grpcError(grpc.status.PERMISSION_DENIED, `needs ${scope}`);
      return { service: issuer!, scopes };
    } catch (err) {
      if ((err as { code?: number }).code === grpc.status.PERMISSION_DENIED) throw err;
      throw grpcError(grpc.status.UNAUTHENTICATED, "invalid service token");
    }
  };
}
```

(`decodeIssuer` reads the `iss` claim from the token *without* trusting it, using jose's `decodeJwt`, only to pick which public key to check with. The check itself is `jwtVerify`. `grpcError` builds the `{ code, details }` object from gRPC 2.)

and at the top of each handler:

```ts
async GetContact(call, callback) {
  try {
    const caller = await requireService(call, "customers:read-contact");
    const contact = await customers.contactFor(caller, call.request.customerId);
    callback(null, contact);
  } catch (err) {
    callback(toGrpcError(err));
  }
},
```

## Seeing a service token checked
<!-- bite: 0153ad41-d51a-4565-ba8b-1fea85b55b40 -->

One call to `GetContact`, from signing to the answer, and every way it can be refused.

![Notifications signs a 2-minute ES256 token with its private key, issuer notifications, audience mama-put-api, scope customers:read-contact, reused for 90 seconds; the API reads the issuer only to pick the public key, then verifies; no token, a wrong key or an expired token gives UNAUTHENTICATED; a good token without the scope gives PERMISSION_DENIED; a good token with it gets the contact, and the caller is logged](../../../images/ex-service-token.svg)

## Step 3: what this gives us
<!-- bite: 6a3e1767-a8ef-4cd7-8040-56eb3fcc70f8 -->

Signing in one service and checking in the other adds up to six protections.

1. **Only services we know** (whose public key is in the API's config) can call at all.
2. **Each service only does what it's allowed.** Notifications has `customers:read-contact` and `menu:read`. A future reporting service might get `menu:read` only, and asking for a contact gives `PERMISSION_DENIED`.
3. **Tokens are short-lived** (2 minutes), so a stolen token is useless soon. They're signed fresh, and cached briefly so we don't sign one per call.
4. **The private key never leaves its service.** The API only has public keys, which can't sign anything. If the API were broken into, the attacker still couldn't pretend to be notifications.
5. **Audience again** (MCP in Production 1): a token for `mama-put-api` can't be replayed at some other service.
6. **The caller is passed to the service**, like the user in Authorization 2. `customers.contactFor(caller, ...)` can log "notifications read customer 7's contact", which is exactly the record you want when someone asks who has seen their data.

Generate a key pair once per service:

```bash
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out notifications-private.pem
openssl pkey -in notifications-private.pem -pubout -out notifications-public.pem
```

The private file goes into notifications' secrets (Production Config and Docker 1); the public one into the API's config. Neither goes in git.

## Step 4: encrypting the traffic
<!-- bite: 55ceda42-3875-4f2e-8431-569467fe4cba -->

Tokens prove who's calling, but with `createInsecure()` anyone who can watch the internal network can read the token and the contact details as they pass. In production, turn on TLS:

```ts
// API server
grpc.ServerCredentials.createSsl(caCert, [{ private_key: serverKey, cert_chain: serverCert }], false);

// notifications client
grpc.credentials.createSsl(caCert);
```

Setting the last argument of `createSsl` on the server to `true` also asks the client for *its* certificate, which is mutual TLS: then the connection itself proves which service is on the other end, and the token adds the permissions. Where certificates come from (your own small certificate authority, or a mesh that issues them automatically) is a deployment decision, and Production Config and Docker 3 sets up the simplest version for Docker Compose.

## Step 5: testing failure on purpose
<!-- bite: 91d9650b-4b7d-44ab-8be3-a55ed05412c7 -->

These behaviours only show up when things go wrong, so tests must make things go wrong:

1. **Deadlines**: a fake gRPC server whose handler waits 1 second; a client with a 100 ms deadline must fail in about 100 ms.
2. **Retries**: a fake that returns `UNAVAILABLE` twice then succeeds gets three calls and a success; one that returns `NOT_FOUND` gets exactly one call.
3. **The breaker**: five failures open it; the sixth call fails without reaching the fake (count the fake's calls); after the cool-down (fake the clock with `mock.timers`), one trial call goes through.
4. **Fallback**: with `GetDish` failing, `order.ready` still produces a text, worded without the dish name.
5. **Auth**: no token gives `UNAUTHENTICATED`; a token signed with the wrong key, `UNAUTHENTICATED`; an expired one, `UNAUTHENTICATED`; a good token without `customers:read-contact`, `PERMISSION_DENIED`; a good token with it, the contact.
6. **The whole chain, by hand**: run both services, stop the API, pay for nothing (no events), then start it and pay. Then pause the API's process (`kill -STOP`) while notifications is handling messages, watch the breaker open in the logs, resume it (`kill -CONT`), and watch the breaker close and the messages go out.

## The TypeScript in this lesson
<!-- bite: 92ee7481-a93a-4e53-b70c-efd6c1b323d9 -->

1. **`new SignJWT({ scope }).setIssuer(...)...sign(key)`**: jose's builder: each method sets one part and returns the builder, so the calls chain. `sign` finishes it.
2. **`importPKCS8` / `importSPKI`**: Read a private key and a public key from PEM text (the `-----BEGIN ...` files openssl writes). `Awaited<ReturnType<typeof importSPKI>>` is "whatever key type `importSPKI` gives back, once its promise finishes", so our map's type follows the library's.
3. **`Record<string, string>`**: An object from service names to public key text, read from config.
4. **`(err as { code?: number }).code`**: Looking at a property on an error of unknown type, by saying what shape we expect it might have.

## Your project so far
<!-- bite: 32769d1d-1934-40ce-a7b3-2a3233a82d00 -->

```text
mama-put/
├── api/
│   ├── .env.example                      ← NEW: SERVICE_PUBLIC_KEYS (service → public key)
│   └── src/
│       └── grpc/
│           ├── service-auth.ts           ← NEW: requireService(call, scope): signature, issuer, audience, scope
│           ├── customers.server.ts       ← GetContact requires customers:read-contact, passes the caller on
│           └── menu.server.ts            ← requires menu:read
└── notifications/
    ├── .env.example                      ← NEW: SERVICE_PRIVATE_KEY, API_GRPC_URL
    └── src/
        ├── clients/
        │   └── service-auth.ts           ← NEW: short-lived ES256 service tokens, cached per scope
        └── *.test.ts                     ← NEW: deadlines, retries, breaker, fallback, auth
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 37799fea-aa6e-4ae0-bd6e-64de4a3bbbb5 -->

1. **Trusting the internal network.** Every service should prove who it is, and only get the permissions it needs.
2. **Long-lived service tokens, or one shared secret for every service.** One leak and everything is open. Per-service keys, short tokens.
3. **Never testing failure.** These paths only run on your worst day. Make them run in tests.

## Check your understanding
<!-- bite: 0412ef39-5a82-4113-8776-fcca086d10f3 -->

Try each one before you open the answer.

1. <!-- q: open id="b97693d8" -->
   Why does the API hold notifications' *public* key, and not a shared secret?

   <details><summary>Answer</summary>

   A public key can only *check* signatures, not make them. If the API were broken into, the attacker couldn't use what it holds to pretend to be notifications. With a shared secret, the API's copy could sign too.

   </details>

2. <!-- q: open id="d148f1df" -->
   A token for `customers:read-contact` is stolen from the network. What limits the damage?

   <details><summary>Answer</summary>

   It's only valid for 2 minutes, only for the audience `mama-put-api`, and only for that one scope. With TLS on, it can't be read off the network in the first place. And every use is logged with the caller, so misuse can be seen.

   </details>

3. <!-- q: mcq id="19cae6b4" -->
   A future reporting service has a good token with only `menu:read`. It calls `GetContact`. What does it get?

   - [x] `PERMISSION_DENIED`
   - [ ] `UNAUTHENTICATED`
   - [ ] `NOT_FOUND`
   - [ ] The customer's contact

   <details><summary>Answer</summary>

   `PERMISSION_DENIED`: the API knows who it is (the token checked out) but it isn't allowed this. `UNAUTHENTICATED` is for "we don't know who you are".

   </details>

4. <!-- q: mcq id="2ef3c6e0" -->
   Someone sends a token with `iss: notifications`, but signed with their own key. What does the API answer?

   - [x] `UNAUTHENTICATED`
   - [ ] `PERMISSION_DENIED`
   - [ ] The contact, because the issuer matches
   - [ ] `UNAVAILABLE`

   <details><summary>Answer</summary>

   `UNAUTHENTICATED`. The issuer only picks which public key to check with; notifications' public key doesn't match their signature, so `jwtVerify` fails.

   </details>

5. <!-- q: gap id="a263a0e8" answers="2|two" -->
   Notifications' service tokens expire after ___ minutes, and each one is reused for 90 seconds.

   <details><summary>Answer</summary>

   2 minutes.

   </details>

6. <!-- q: open id="ed94a68e" -->
   `decodeIssuer` reads the `iss` claim before the token has been checked. Why is that safe?

   <details><summary>Answer</summary>

   It's used only to choose which public key to check with. Nothing is trusted until `jwtVerify` checks the signature, issuer, audience and algorithm with that key. A forged `iss` just picks a key the forged signature won't match.

   </details>

## Practice
<!-- bite: f624bfcd-7124-4847-bd71-5101111cfae8 -->

1. Generate a key pair for notifications, and add service auth to every gRPC handler in the API, with scopes.
2. Write the tests from step 5, including one for each auth outcome.
3. Do the `kill -STOP` exercise from step 5 and write down what the logs showed.

**Done when** `grpcurl` without a service token gets `UNAUTHENTICATED` from every API method, a token without the right scope gets `PERMISSION_DENIED`, notifications still sends receipts and texts with its own token, and your notes from the `kill -STOP` exercise show the breaker opening and closing.

## Before moving on
<!-- bite: d6e3d5cf-fe4d-4f8a-85c8-c0bab7f319c4 -->

Mama Put's services now call each other the way good neighbours borrow sugar: they ask briefly, don't keep knocking when nobody answers, manage without when they can, and always say who they are.

Inside, that is. From the outside, Mama Put now has two front doors: the API, and notifications, whose new preference, receipt and template routes the outside world has to reach. Two hosts for the phone app, CORS set up twice, rate limits counted twice, and a service written for the internal network suddenly facing the internet.

**Next:** [[backend/frameworks/express/07-more-than-one-service/069-api-gateway|API Gateway: One Front Door]]. One gateway in front of both services, the jobs every request needs done once, and a login check that can't make logins.

## Related
<!-- bite: e61edf82-7399-45fa-96c7-e07eebdff5e1 -->

- [[backend/frameworks/express/06-other-ways-to-talk/057-mcp-in-production-1|MCP in Production 1]]: tokens with audiences and scopes, for people instead of services
- [[backend/frameworks/express/04-who-can-do-what/027-authorization-1|Authorization 1]]: passing the actor on, the same way we pass the calling service
- [[backend/frameworks/express/07-more-than-one-service/067-calling-services-safely-2|Previous: Calling Other Services Safely 2]]

## About this lesson
<!-- bite: d5aa23c9-a8e9-4e6f-8bf7-9b094ec5b9a6 -->

**Level:** Advanced. Lesson 68, part 3 of 3 on calling other services safely, in [[backend/frameworks/express/index|Express]]. Covers service identity with short-lived ES256 tokens signed by each service and checked with public keys, scopes per service, audience, passing the calling service on for auditing, TLS and mutual TLS for gRPC, and testing deadlines, retries, the breaker, fallbacks and service auth by making failures happen. Split from the single "Calling Other Services Safely" lesson on 2026-12-10.
