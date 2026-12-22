---
id: eaa346b3-9f6a-4b68-9de1-939edd1e5862
---

# API Gateway: One Front Door

**An API gateway is one server that sits in front of all your services and is the only one the outside world talks to.**

## Before you start
<!-- bite: 8b8626e3-a69a-4ab2-a089-6b3ff150a280 -->

You should have both services and the service tokens from [[backend/frameworks/express/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3]], and the notification platform's admin and receipt routes from [[backend/frameworks/express/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4]].

The idea is taught in the core's [[backend/12-microservices/08-api-gateways/index|API Gateways]]; this lesson builds Mama Put's.

After this lesson you will be able to:

1. Put one gateway in front of both services, routing by path.
2. Do the jobs every request needs once, at the edge: request ids, clean headers, CORS, size limits and a coarse rate limit.
3. Check logins at the gateway without letting it make logins, by moving user tokens to a key pair.
4. Pass WebSockets and event streams through, and say what must never go in a gateway.

## What an API gateway is
<!-- bite: bb8e7ac2-4abe-443d-838f-05b42b3c2666 -->

Ada's phone talks to the API. But her notification settings now live in the notifications service, Funke's template page is there too, and the SMS provider has to reach it with delivery receipts. Should the phone know about two servers, each with its own CORS, rate limits and login checks? Or should there be one front door? **An API gateway sends each request to the right service, and does the jobs every request needs (ids, headers, CORS, limits, a first login check) in one place, so no service can forget them.** It's a reverse proxy with opinions. It doesn't decide anything about orders or messages; the services behind it still do all of that.

## Where we stopped
<!-- bite: cf0766fd-363e-4cd7-9cc4-860f145e1032 -->

Count Mama Put's front doors after the notification platform:

1. **The API**, `:3000`: REST v1 and v2, GraphQL, MCP, short links, the kitchen stream, the rider chat.
2. **Notifications**, `:3100`, which now has routes outsiders need:
   1. `GET` and `PUT /preferences`: Ada choosing WhatsApp before SMS, and turning marketing on or off. Notifications owns preferences, so the route lives there.
   2. `POST /providers/:channel/receipts`: delivery receipts from the SMS, WhatsApp and email providers.
   3. `/admin/templates` and `/admin/deliveries`: Funke's pages, which part 4 left "internal network only, for now".

Two doors means the phone app knows two hosts, CORS is set up twice, rate limits are counted twice, and every security habit from Security 1 and 2 has to be remembered twice. Worse, notifications was written as an internal service. It has never had helmet, a login check, or a rate limit.

## Think of it like this
<!-- bite: 5e940a64-f5af-4519-98dc-a4eec339332b -->

A Lagos estate has one gate, and a gateman. Every visitor comes through it, whichever house they want.

The gateman asks where you're going and points you to the right street. He writes your name in the book. He doesn't let you bring in a lorry. If you say you're visiting the Okafors, he may ask to see that you're expected. But he doesn't let you **into** the Okafors' house: they still open their own door, and they still check who you are.

**Where the picture stops working.** A gateman who's bribed lets in anyone. Our gateway is a program we wrote: its danger isn't bribery but bugs and too much power. So it gets exactly the power it needs (it can check a login, but not create one), and every house keeps its own lock.

## Terms used in this lesson
<!-- bite: 94dc5412-7611-4bc0-8fc5-7081df63133b -->

1. **Reverse proxy**: This is a server that receives requests and passes them on to another server, then passes the answer back. The client only ever sees the proxy.
2. **Edge**: This is the outer boundary of a system, where requests from the internet first arrive.
3. **Route table**: This is the gateway's list of which paths go to which service.
4. **Spoofed header**: This is a header a client sets to pretend to be something it isn't, such as `X-Mama-Put-Service: notifications`.
5. **JWKS**: This is a JSON Web Key Set, a public list of the keys that can check a service's tokens, usually served at `/.well-known/jwks.json`.

## Step 1: a gateway service
<!-- bite: cf5a66b4-5656-42f2-82ed-ecf55224aebe -->

A new workspace, `gateway/`, with Express and one proxy library:

```bash
npm install express http-proxy-middleware jose ioredis express-rate-limit rate-limit-redis helmet cors -w gateway
```

Why build it in Express instead of using Kong or Envoy? Because this subject is Express, and a small gateway you wrote yourself shows every job a gateway does. Step 6 says when to buy one instead.

The route table, `gateway/src/routes.ts`, is plain data:

```ts
export const ROUTES = [
  { prefix: "/notifications", target: "notifications", strip: true,  auth: "user"  },  // /preferences
  { prefix: "/admin/notifications", target: "notifications", strip: true, auth: "staff", rewriteTo: "/admin" },
  { prefix: "/providers",     target: "notifications", strip: false, auth: "none"  },  // signed by the provider
  { prefix: "/",              target: "api",           strip: false, auth: "none"  },  // the API checks its own routes
] as const;
```

Order matters, like Express's own routes in Routing: the first matching prefix wins, so the catch-all `/` is last. And there's no route to anything internal: the API's gRPC port, `/metrics`, `/livez` and notifications' health check aren't in the table, so the gateway answers 404 for them, whatever path tricks a client tries.

## Step 1: proxying
<!-- bite: fcd2463d-acb8-4ef8-b03a-a1f184f545d9 -->

`gateway/src/app.ts` turns each row into a proxy:

```ts
import { createProxyMiddleware } from "http-proxy-middleware";

const TARGETS = { api: config.apiUrl, notifications: config.notificationsUrl };   // http://api:3000, http://notifications:3100

export function buildApp(deps: Deps) {
  const app = express();
  app.disable("x-powered-by");
  app.set("trust proxy", config.trustedProxyHops);   // 0 in development, 1 behind Caddy (CI and Deployment 2)

  app.use(edge(deps));                               // step 2: ids, headers, CORS, limits

  const toApi = createProxyMiddleware({ target: TARGETS.api, ws: true, proxyTimeout: 30_000 });
  for (const r of ROUTES) {
    const proxy = r.target === "api" ? toApi : createProxyMiddleware({
      target: TARGETS[r.target], proxyTimeout: 10_000,
      pathRewrite: "rewriteTo" in r ? (path) => r.rewriteTo + path : undefined,
    });
    app.use(r.prefix, requireLogin(r.auth, deps), r.strip ? proxy : keepPrefix(r.prefix, proxy));
  }
  return { app, upgrade: toApi.upgrade };
}
```

When Express mounts a middleware with `app.use("/notifications", ...)`, it strips the prefix from `req.url` before the middleware runs, so `/notifications/preferences` reaches the proxy as `/preferences`. That's what `strip: true` wants. For `/providers` and the API's `/`, `keepPrefix` puts it back, so the service sees the path it was written for.

One thing the gateway must **not** do is parse bodies. No `express.json()`. Paystack's webhook, and the providers' receipts, are checked against the **raw** bytes (Payments and Webhooks 2), and a gateway that parsed and re-sent JSON would change them and break every signature. The proxy streams the body through untouched.

## Seeing the routes
<!-- bite: 7e5b77c2-637e-4301-9cde-a607d89d358b -->

Six requests and where each one goes.

![The gateway's route table, first match wins: GET /notifications/preferences goes to notifications as /preferences after a user login check; PUT /admin/notifications/templates/receipt/email goes to notifications as /admin/templates/receipt/email after a staff check; POST /providers/sms/receipts goes to notifications unchanged with no login check; GET /v2/menu and GET /l/4c92 go to the API unchanged; GET /metrics also matches the catch-all and the API answers 404 because metrics are on its internal port](../../../images/ex-gateway-routes.svg)

## Step 2: the jobs every request needs
<!-- bite: 4535b4ca-58b4-4389-9688-49af1d6b391f -->

`edge(deps)` is a small chain, in this order:

1. **A request id.** If the request has `X-Request-Id` and it looks like one of ours (a UUID), keep it; otherwise make a new one. Set it on the request going in and on the answer going out. Observability 1 follows this id through every service.
2. **Remove headers clients must never set.** Anything starting `x-mama-put-` is internal; so is `x-forwarded-*`, which the proxy rebuilds itself. A client that sends `X-Mama-Put-Service: notifications` is trying something, and the header is deleted before the request goes anywhere.
3. **helmet**, once, for every service's answers, with Security 1's settings.
4. **CORS**, once, with Security 1's allow-list of Mama Put's own websites. The API's own `cors()` is removed: two places setting CORS headers is how you get two different answers.
5. **A coarse rate limit per IP**: 600 requests per 15 minutes, counted in Redis (Caching with Redis 2), so three copies of the gateway share one count. It's a floor against floods. The **login** limit stays in the API, because only the API knows what a failed password is.
6. **A body size limit**, by the `Content-Length` header: over 2 MB (the photo upload limit from Security 2) gets `413` before a byte is proxied. Bodies with no length are cut off by the services' own limits, which stay.

None of these is a business rule. That's the test for whether something belongs here: would every service want it, the same way?

## Step 3: a login check that can't make logins
<!-- bite: 370b2dc0-4f4b-480f-b092-cfdfb2788e2e -->

`requireLogin("user")` on `/notifications` means: no valid customer token, no entry. The gateway can't wave through a request the service would refuse anyway; it just refuses it earlier, before notifications has to think about it.

There's a problem. Authentication 2 signs access tokens with **one secret** (HS256). Anyone who can **check** a token with that secret can also **make** one. Giving the secret to the gateway and to notifications would mean three programs that can mint a staff token, and a bug in any of them leaks the power to log in as anyone.

So user tokens move to a **key pair**, like Calling Other Services Safely 3's service tokens: the API signs with an ES256 private key that only it has, and publishes the public half:

```ts
// api: GET /.well-known/jwks.json
app.get("/.well-known/jwks.json", async (_req, res) => {
  res.set("Cache-Control", "public, max-age=300").json({ keys: [await exportJWK(publicKey)] });
});
```

The gateway and notifications fetch it with `jose`'s `createRemoteJWKSet`, which caches the keys and refreshes them when it sees an unknown key id:

```ts
const jwks = createRemoteJWKSet(new URL(`${config.apiUrl}/.well-known/jwks.json`));

export function requireLogin(level: "none" | "user" | "staff", deps: Deps): RequestHandler {
  if (level === "none") return (_req, _res, next) => next();
  return async (req, res, next) => {
    const token = req.get("authorization")?.replace(/^Bearer /, "");
    if (!token) return problem(res, 401, "login-required");
    try {
      const { payload } = await jwtVerify(token, jwks, { issuer: "mama-put-api", audience: "mama-put-app", algorithms: ["ES256"] });
      if (level === "staff" && payload.role !== "staff" && payload.role !== "admin") return problem(res, 403, "staff-only");
      next();                                     // note: nothing about the user is added to the request
    } catch {
      problem(res, 401, "login-required");
    }
  };
}
```

**The gateway passes the token on, untouched, and adds nothing.** Notifications checks the same token again, against the same public key, and reads the customer's id from it. Why check twice? Because if the gateway trusted itself and sent `X-User-Id: 7` instead, any route a bug left out of the table, or anyone who reached a service directly on the internal network, could claim to be anyone. Every service keeps its own lock.

## Step 3: switching algorithms without logging everyone out
<!-- bite: 25ef0108-7e31-4cb2-b774-4070bc5f9b48 -->

Changing how tokens are signed is a live change: phones are holding HS256 tokens right now. The safe order, the expand and contract habit:

1. **Expand.** The API **checks** both: ES256 with the new public key, or HS256 with the old secret. It still **signs** HS256. Deploy.
2. **Switch.** The API signs ES256. New logins and refreshes get the new kind. Deploy.
3. **Wait** one access-token lifetime, 15 minutes, so every HS256 token has expired. (Refresh tokens aren't JWTs, Authentication 2; they're random strings in the database, so they don't change.)
4. **Contract.** Remove HS256 checking and delete the secret. Only now turn on the gateway's `requireLogin`, which only knows ES256.

Do step 4 too early and phones with old tokens are refused until they refresh; do it in this order and nobody notices.

## Seeing a request through the gateway
<!-- bite: d5f56502-9b18-4e8d-91fe-737cc1399636 -->

Ada saves her preferences, and what happens on the way.

![PUT /notifications/preferences from Ada's phone with a spoofed X-Mama-Put-Service header: the gateway gives it a request id, deletes the spoofed header, applies helmet, CORS, the per-IP limit and the size check, verifies her ES256 token with the API's public key, strips /notifications and proxies PUT /preferences with her token unchanged; notifications verifies the same token again and reads her customer id from it; the answer goes back with the request id](../../../images/ex-gateway-request.svg)

## Step 4: WebSockets and streams
<!-- bite: 05a03fbe-ed31-4cc2-b3a8-18630285446c -->

Two kinds of request don't fit a simple proxy, and both are the API's.

**The rider chat (WebSockets 1)** starts as an HTTP request with `Upgrade: websocket`. Node handles upgrades outside Express, so the gateway's `server.ts` passes them on itself:

```ts
const { app, upgrade } = buildApp(deps);
const server = app.listen(config.port);
server.on("upgrade", upgrade);                  // only /ws reaches here: the API checks the ticket and Origin
```

The API still does all of WebSockets 1's checks before it answers `101`. The gateway only adds the request id and deletes spoofed headers, exactly as for any request (the `upgrade` handler runs a small version of `edge`).

**The kitchen stream (Real-time Updates 1)** is one long answer that never ends. Two settings keep it alive through the gateway: the proxy timeout for `/v2/orders/stream` is turned off (`proxyTimeout: 0` on a separate proxy for that path), and nothing in the gateway compresses or buffers answers, so each event reaches the tablet when it's sent, not when a buffer fills.

## Step 5: what changes behind it
<!-- bite: 9e29b2c8-c8ee-4e35-ac5c-6ed154807e0b -->

1. **Only the gateway is published.** The API and notifications stop listening on the outside network; in Compose (Production Config and Docker 3) their `ports` go away and the gateway's `8080` is the one door. CI and Deployment 2's Caddy then sends HTTPS traffic to the gateway, not to the API.
2. **`trust proxy`** in the API becomes the number of proxies in front of it: 1 (the gateway) in development, 2 (Caddy, then the gateway) in production. Get it wrong and Security 1's rate limits count the gateway's IP instead of the customer's.
3. **The API's `cors()` and global rate limit are removed.** Its login limit stays.
4. **The phone app and websites use one host**, `api.mamaput.example` (the gateway), for everything.
5. **Notifications** gets Security 1 and 2's habits where they still apply inside it: helmet is now the gateway's job, but its own body size limits and its own token check stay.

## Step 6: what never goes in a gateway
<!-- bite: 0995661b-0241-4855-8fbd-5f3cfec71362 -->

The gateway is the one program every request passes through, so whatever is in it is in everyone's way. Keep out:

1. **Business rules.** "Customers can't order after 22:00" belongs in the orders service. A rule in the gateway is a rule the service's own tests never see.
2. **Joining data from several services.** A route that calls the API and notifications and stitches the answers together is a **backend for frontend** (BFF), a service of its own with its own owner. Put it behind the gateway if you need one, not inside it.
3. **Being the only lock.** Covered in step 3: services check logins themselves.
4. **Anything slow.** Every millisecond here is added to every request.

**Build or buy?** For a real system, an off-the-shelf gateway usually wins: Caddy or NGINX for routing and TLS, Envoy or Kong for richer rules, or the cloud's own (AWS API Gateway, Azure API Management). They're faster, better tested, and configured instead of programmed. Mama Put's gateway is small enough to read in one sitting, which is why it's Express here; if it grows past routing and the six edge jobs, that's the sign to replace it.

## The TypeScript in this lesson
<!-- bite: ac3e2561-9a35-4b38-af74-4adf431d9675 -->

1. **`"rewriteTo" in r ? ... : undefined`**: The `in` check tells TypeScript this route object has a `rewriteTo` property, so `r.rewriteTo` is allowed inside that branch.
2. **`as const` on `ROUTES`**: Every route's `auth` is its exact text, `"none" | "user" | "staff"`, so `requireLogin(r.auth, deps)` type-checks.
3. **`level: "none" | "user" | "staff"`**: A union of exact strings; calling `requireLogin("admin")` is a type error.
4. **`req.get("authorization")?.replace(/^Bearer /, "")`**: `?.` gives `undefined` instead of throwing when there's no header.

## Your project so far
<!-- bite: 30f78a3d-d4f0-402a-9236-f4523ffaf1bb -->

```text
mama-put/
├── package.json                      ← workspaces: api, notifications, contracts, bus, gateway
├── gateway/                          ← NEW workspace: the one front door, :8080
│   ├── package.json · tsconfig.json · .env.example
│   └── src/
│       ├── server.ts                 ← listen, and pass WebSocket upgrades to the API
│       ├── app.ts                    ← edge jobs, then one proxy per route
│       ├── routes.ts                 ← the route table, first match wins
│       ├── edge.ts                   ← request id, spoofed headers, helmet, CORS, per-IP limit, size check
│       └── login.ts                  ← requireLogin with the API's public keys (JWKS)
├── api/
│   └── src/
│       ├── auth/tokens.ts            ← ES256 signing; HS256 checked only during the switch
│       ├── auth/jwks.routes.ts       ← NEW: GET /.well-known/jwks.json
│       └── app.ts                    ← cors() and the global limit removed; trust proxy = hops
└── notifications/
    └── src/
        ├── auth.ts                   ← NEW: checks customer and staff tokens with the same JWKS
        └── preferences.routes.ts     ← NEW: GET and PUT /preferences, for the logged-in customer
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: dd7aa80d-d700-4dde-9e74-e285c1354389 -->

1. **Parsing bodies in the gateway.** Re-sent JSON breaks every webhook signature. Stream bodies through.
2. **Passing the user as a header.** `X-User-Id` from the gateway means anything that reaches a service can claim to be anyone. Pass the token and let each service check it.
3. **Sharing the signing secret.** A program that can check an HS256 token can make one. Use a key pair.
4. **A catch-all route that reaches internal paths.** List what's public; anything internal stays on a port the gateway never routes to.
5. **The wrong `trust proxy`.** Every customer looks like the gateway's IP, and one per-IP limit blocks everyone.
6. **Logic creeping in.** Every "just one quick rule" in the gateway is a rule no service owns.

## Check your understanding
<!-- bite: e0d37467-bf5d-4ff1-82af-43f3d53fc58e -->

Try each one before you open the answer.

1. <!-- q: mcq id="1ccc291d" -->
   The route table is: `/notifications` (strip, user), `/admin/notifications` (rewrite to `/admin`, staff), `/providers` (keep, none), `/` (keep, none), first match wins. Where does `PUT /admin/notifications/templates/receipt/sms` go?

   - [x] To notifications as `/admin/templates/receipt/sms`, after a staff check
   - [ ] To notifications as `/templates/receipt/sms`, after a user check
   - [ ] To the API as `/admin/notifications/templates/receipt/sms`
   - [ ] Nowhere: 404 at the gateway

   <details><summary>Answer</summary>

   To notifications as `/admin/templates/receipt/sms`, after a staff check. `/notifications` doesn't match (the path starts `/admin`), `/admin/notifications` does, so its prefix is replaced by `/admin` and the staff check runs first.

   </details>

2. <!-- q: open id="923b4155" -->
   A developer suggests the gateway verify the token and then send `X-User-Id` and `X-User-Role` to the services, "so they don't have to check tokens again". Give two ways this goes wrong.

   <details><summary>Answer</summary>

   Anything that reaches a service directly on the internal network, or through a route a bug left out of the gateway's checks, can set those headers and be anyone. And the services now trust the gateway completely, so one gateway bug becomes a login bug in every service. Passing the token unchanged and letting each service verify it keeps every service's own lock.

   </details>

3. <!-- q: mcq id="1ead619c" -->
   Why does the gateway not use `express.json()`?

   - [x] Webhook and receipt signatures are checked against the raw bytes, which re-sent JSON would change
   - [ ] It's too slow for a gateway
   - [ ] http-proxy-middleware can't proxy JSON
   - [ ] The services don't accept JSON

   <details><summary>Answer</summary>

   Paystack's webhook and the providers' receipts are signed over the exact bytes sent. Parsing and re-sending can change spacing or key order, and every signature would fail. The proxy streams the body through untouched.

   </details>

4. <!-- q: open id="4c2359d6" -->
   List the four steps for moving access tokens from HS256 to ES256 without logging anyone out, and say why the gateway's login check is turned on only at the end.

   <details><summary>Answer</summary>

   Expand: the API checks both, still signs HS256. Switch: the API signs ES256. Wait 15 minutes, one access-token lifetime, so every HS256 token has expired. Contract: stop checking HS256 and delete the secret. The gateway only knows ES256, so turned on earlier it would refuse phones still holding valid HS256 tokens.

   </details>

5. <!-- q: mcq id="6d1e6c31" -->
   In production, Caddy is in front of the gateway, which is in front of the API. What should the API's `trust proxy` be?

   - [x] 2
   - [ ] 0
   - [ ] 1
   - [ ] true

   <details><summary>Answer</summary>

   2: two proxies, Caddy and the gateway. With 1, the API would treat Caddy's address as the customer's; with `true` it would believe any `X-Forwarded-For` a client sends.

   </details>

6. <!-- q: mcq id="d05d08db" -->
   Which of these belongs in the gateway?

   - [x] Deleting `x-mama-put-*` headers sent by clients
   - [ ] Refusing orders after 22:00
   - [ ] Combining the menu and the customer's preferences into one answer
   - [ ] Counting failed passwords per account

   <details><summary>Answer</summary>

   Deleting spoofed internal headers: every service wants it, the same way. Order hours are a business rule for the orders service; combining answers is a backend-for-frontend's job; failed passwords are only understood by the API, which keeps its own login limit.

   </details>

## Practice
<!-- bite: 40ee9d6c-2d71-49de-85d9-5054cfec2b73 -->

1. Make the `gateway/` workspace with the route table, the proxies and `edge`.
2. Add `GET /.well-known/jwks.json` to the API, and do the HS256 to ES256 switch in its four steps.
3. Add `requireLogin`, and the same token check inside notifications for `/preferences` and `/admin`.
4. Pass WebSocket upgrades and the kitchen stream through, and move CORS and the global limit out of the API.

**Done when** the phone app works with one base URL, the gateway's; `curl -H "X-Mama-Put-Service: notifications"` arrives at the service without that header; a Paystack test webhook through the gateway still passes its signature check; `/preferences` with no token is refused at the gateway, and with a token sent straight to notifications is still checked there; and the rider chat and kitchen stream work through `:8080`.

## Before moving on
<!-- bite: 44834d4f-10a9-47a3-b79a-d71a378f9703 -->

Mama Put has one front door. Every request gets an id, clean headers, one CORS policy and a floor of rate limiting; logins are checked early by a gateway that can't make them; and every service still checks for itself.

Behind that door, one flow still crosses too many places to be one transaction. Mama Put starts delivering: after Ada pays, a rider must be booked with Okada Riders, and if none can be found, the plates must be freed, the money refunded and Ada told. That's Postgres, Okada Riders' API, Paystack and the notifications service. No single `BEGIN ... COMMIT` covers all four.

**Next:** [[backend/frameworks/express/07-more-than-one-service/071-sagas-1|Sagas 1: Booking a Rider, Step by Step]]. What a saga is, choreography or orchestration, and a saga that books a rider.

## Related
<!-- bite: 8a2dc480-76ba-4263-b534-18f6d578c268 -->

- [[backend/12-microservices/08-api-gateways/index|API Gateways]]: the idea, from the start
- [[backend/frameworks/express/04-who-can-do-what/030-security-1|Security 1]]: the CORS, helmet and rate-limit settings the gateway now owns
- [[backend/frameworks/express/07-more-than-one-service/069-calling-services-safely-3|Previous: Calling Other Services Safely 3]]

## About this lesson
<!-- bite: 8325bc09-711f-4367-bc6d-e8e647eea670 -->

**Level:** Advanced. Calling Other Services Safely 3, the API gateway, in [[backend/frameworks/express/index|Express]]. Covers a gateway service in Express with http-proxy-middleware, a route table where the first match wins, the edge jobs (request ids, deleting spoofed headers, helmet, CORS, a per-IP limit in Redis, a size check), not parsing bodies so signatures survive, a login check with the API's public keys after moving access tokens from HS256 to ES256 in four steps, passing WebSockets and the kitchen stream through, `trust proxy` hops, and what never goes in a gateway. Added on 2026-12-10 as one of the missing Mama Put steps. Written against http-proxy-middleware 3 and jose 6; not run yet (see the subject's live-run list).
