---
id: 26162fad-9285-4554-b494-7610c0e0a2d2
---

# API Gateway: One Front Door

**An API gateway is one server that sits in front of all your services and is the only one the outside world talks to.**

## Before you start
<!-- bite: 6447f861-1fc0-45bc-907b-3a8121cf53e5 -->

You should have both services and the service tokens from [[backend/frameworks/axum/07-more-than-one-service/076-calling-services-safely-3|Calling Other Services Safely 3]], with the deadlines, retries and breaker from [[backend/frameworks/axum/07-more-than-one-service/074-calling-services-safely-1|part 1]] and [[backend/frameworks/axum/07-more-than-one-service/075-calling-services-safely-2|part 2]].

The idea is taught in the core's [[backend/12-microservices/08-api-gateways/index|API Gateways]]; this lesson builds Mama Put's.

After this lesson you will be able to:

1. Put one gateway in front of both services, routing by path.
2. Do the jobs every request needs once, at the edge: request ids, clean headers, CORS, size limits and a coarse rate limit.
3. Check logins at the gateway without letting it make logins, by moving user tokens to a key pair.
4. Pass WebSockets and event streams through, and say what must never go in a gateway.

## What an API gateway is
<!-- bite: 1449b026-48da-4bc9-94a4-5b5b27ea0e4f -->

Ada's phone talks to the API. But her notification preferences live in the notifications service, and the SMS provider has to reach it with delivery receipts. Should the phone know about two servers, each with its own CORS, rate limits and login checks? Or should there be one front door? **An API gateway sends each request to the right service, and does the jobs every request needs (ids, headers, CORS, limits, a first login check) in one place, so no service can forget them.** It's a reverse proxy with opinions. It doesn't decide anything about orders or messages; the services behind it still do all of that.

## Where we stopped
<!-- bite: b5069bb6-c641-4098-bd90-fc8825c566bf -->

Count Mama Put's front doors now:

1. **The API**: REST v1 and v2, GraphQL, MCP, short links, the kitchen stream, the rider chat.
2. **Notifications**, which so far has *no* outside routes at all: only a consumer and a gRPC client. But Ada needs to choose her channels (`GET`/`PUT /preferences` — notifications owns preferences), and the SMS and email providers need to post delivery receipts (`POST /providers/{channel}/receipts`). Both routes live naturally in notifications; neither the phone nor a provider should need to know a second host exists.

Two doors means the phone app knows two hosts, CORS is set up twice, rate limits are counted twice, and every security habit from [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]] and 2 has to be remembered twice. Worse, notifications was written as an internal service. It has never had security headers, a login check, or a rate limit.

## Think of it like this
<!-- bite: 3045d728-b916-4be4-ae21-389d2a7bdc6a -->

A Lagos estate has one gate, and a gateman. Every visitor comes through it, whichever house they want.

The gateman asks where you're going and points you to the right street. He writes your name in the book. He doesn't let you bring in a lorry. If you say you're visiting the Okafors, he may ask to see that you're expected. But he doesn't let you **into** the Okafors' house: they still open their own door, and they still check who you are.

**Where the picture stops working.** A gateman who's bribed lets in anyone. Our gateway is a program we wrote: its danger isn't bribery but bugs and too much power. So it gets exactly the power it needs (it can check a login, but not create one), and every house keeps its own lock.

## Terms used in this lesson
<!-- bite: 877e239f-c0a6-417b-aa5b-40732271c497 -->

1. **Reverse proxy**: This is a server that receives requests and passes them on to another server, then passes the answer back. The client only ever sees the proxy.
2. **Edge**: This is the outer boundary of a system, where requests from the internet first arrive.
3. **Route table**: This is the gateway's list of which paths go to which service.
4. **Spoofed header**: This is a header a client sets to pretend to be something it isn't, such as `X-Mama-Put-Service: notifications`.
5. **JWKS**: This is a JSON Web Key Set, a public list of the keys that can check a service's tokens, usually served at `/.well-known/jwks.json`.

## Step 1: a gateway service
<!-- bite: 671950de-72df-47c2-9cbc-e8cc8f38b8c7 -->

A new crate in the workspace, `gateway/`, beside `contracts` and `notifications`, serving on `:8080`:

```bash
cargo add axum tokio tower-http hyper-util hyper reqwest jsonwebtoken redis uuid
```

in `gateway/Cargo.toml`, and `"gateway"` added to the workspace `members`. Why build it ourselves instead of using a ready-made gateway? Because this subject is Axum, and a small gateway you wrote yourself shows every job a gateway does. Step 6 says when to buy one instead.

The gateway may not depend on the API crate — part 1 of Splitting Out a Microservice's boundary test guards `notifications`, and the same rule applies here by construction: it talks to both services over HTTP and checks tokens with public keys, never by importing their code. So the small edge jobs below are written once *here*, with the same settings Security 1 chose, instead of borrowed.

Notifications first grows its own outside routes, in a new `notifications/src/http.rs`, served beside its consumer (step 5 puts them behind the gateway). `/preferences` is checked with the same JWKS token check as the gateway's (step 3) and reads the customer id from the token; the store it already has gets one more method:

```rust
/// What a customer wants to hear by. `None` until she chooses: both, the default.
pub async fn set(&self, customer_id: i64, emails: bool, texts: bool) -> Result<(), sqlx::Error> {
    sqlx::query!(
        "INSERT INTO preferences (customer_id, emails, texts) VALUES ($1, $2, $3)
         ON CONFLICT (customer_id) DO UPDATE SET emails = EXCLUDED.emails, texts = EXCLUDED.texts",
        customer_id, emails, texts)
        .execute(&self.pool).await?;
    Ok(())
}
```

`/providers/{channel}/receipts` is checked by the provider's signature over the raw body, the way [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-2|Payments and Webhooks 2]] checks Paystack's — HMAC over `timestamp.body` with that channel's secret, stale timestamps refused — and is then logged for the support desk. (Recording deliveries per customer is the notification platform's work; the gateway's job is that the route exists, is signed, and is behind the same door as everything else.)

## Step 1: the route table and the proxy
<!-- bite: 58997aca-4582-45c0-9de2-41faf0b4f27b -->

In Axum the route table is patterns, not string prefixes: where Express had to say "first match wins" and test it, a `Router` already picks the most specific match — `/notifications/preferences` beats the fallback, always. And `nest` strips the prefix for us, which is the `strip: true` row of Express's table for free:

```rust
pub fn gateway(deps: Deps) -> Router {
    Router::new()
        .nest("/notifications", Router::new()
            .route("/preferences", get(preferences_get).put(preferences_put))
            .route_layer(require_login(Level::User, deps.clone())) // checked here, again inside
            .fallback(proxy_to(deps.notifications.clone())))
        .route("/providers/{channel}/receipts", post(proxy_to(deps.notifications.clone()))) // keep path, no login
        .fallback(proxy_to(deps.api.clone()))                    // the API checks its own routes
        .layer(gateway_edge(deps))                               // step 2
}
```

Order still matters in one place: anything the gateway doesn't know falls through to the API, whose public port answers 404 for paths it doesn't serve — `/metrics` lives on the API's internal admin port (Observability 3), notifications' health check likewise — so no path trick reaches an internal route through the gateway.

The proxy itself is a handler, not a library's config: hyper's client sends the request (Axum `Body` in, hyper body out), and the answer streams straight back:

```rust
/// Forwards this request to `target` (scheme + host), path unchanged, and streams the answer back.
/// Bodies are never parsed: see step 1's rule below.
fn proxy_to(target: String) -> impl Fn(State<Gateway>) -> ... {
    move |State(gw): State<Gateway>, req: Request<Body>| async move {
        let (mut parts, body) = req.into_parts();
        let uri = format!("{target}{}", parts.uri.path_and_query().map(|p| p.as_str()).unwrap_or("/"));
        parts.uri = uri.parse().expect("target + path is a valid URI"); // rebuilt below as a client request
        let upstream = http::Request::builder()
            .method(parts.method)
            .uri(parts.uri.clone())
            .body(body)
            .expect("the parts came from a real request");
        match gw.client.request(upstream).await {
            Ok(resp) => resp.map(axum::body::Body::new),
            Err(e) => problem(502, "bad-gateway", &e),
        }
    }
}
```

One thing the gateway must **not** do is parse bodies. There is no JSON extractor anywhere in this crate. Paystack's webhook, and the providers' receipts, are checked against the **raw** bytes ([[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-2|Payments and Webhooks 2]]), and a gateway that parsed and re-sent JSON would change them and break every signature. The proxy streams the body through untouched.

## Seeing the routes
<!-- bite: 291ee1b6-2be5-47fe-8d00-db8bc073e2af -->

Six requests and where each one goes.

![The gateway's route table: GET /notifications/preferences goes to notifications as /preferences after a user login check; POST /providers/sms/receipts goes to notifications unchanged with no login check because the provider signs it; GET /v2/menu and GET /l/4c92 go to the API unchanged; GET /metrics also falls through to the API, which answers 404 on its public port because metrics are on its internal port](../../../images/ax-gateway-routes.svg)

## Step 2: the jobs every request needs
<!-- bite: 81013529-87b9-48fe-b163-03321e03988a -->

`gateway_edge` is a small chain, in this order:

1. **A request id.** If the request has `X-Request-Id` and it parses as one of ours (a UUID), keep it; otherwise make a new one. Set it on the request going in and on the answer going out. Observability 1 follows this id through every service.
2. **Remove headers clients must never set.** Anything starting `x-mama-put-` is internal; so is `x-forwarded-*`, which the proxy rebuilds itself from the peer it accepted the connection from (`ConnectInfo`, Security 1's trick). A client that sends `X-Mama-Put-Service: notifications` is trying something, and the header is deleted before the request goes anywhere.
3. **Security headers**, once, for every service's answers, with Security 1's settings — the same `nosniff`, frame, referrer and HSTS values, written here now that one door owns them.
4. **CORS**, once, with Security 1's allow-list of Mama Put's own websites, as a `CorsLayer` on the gateway router. The API's own CORS layer is removed: two places setting CORS headers is how you get two different answers.
5. **A coarse rate limit per IP**: 600 requests per 15 minutes, counted in Redis ([[backend/frameworks/axum/05-what-real-products-need/050-caching-2|Caching with Redis 2]]' fixed window), so several copies of the gateway share one count. It's a floor against floods. The **login** limit stays in the API, because only the API knows what a failed password is.
6. **A body size limit**, by the `Content-Length` header: over 2 MB (2,097,152 bytes, the photo upload limit from Security 2) gets `413` before a byte is proxied. Bodies with no length are cut off by the services' own limits, which stay.

None of these is a business rule. That's the test for whether something belongs here: would every service want it, the same way?

## Step 3: a login check that can't make logins
<!-- bite: 74fbb97b-6f99-4ebb-98ba-ea5573af9a3f -->

`require_login(Level::User)` on `/notifications` means: no valid customer token, no entry. The gateway can't wave through a request the service would refuse anyway; it just refuses it earlier, before notifications has to think about it.

There's a problem. [[backend/frameworks/axum/04-who-can-do-what/031-authentication-2|Authentication 2]] signs access tokens with **one secret** (HS256). Anyone who can **check** a token with that secret can also **make** one. Giving the secret to the gateway and to notifications would mean three programs that can mint a staff token, and a bug in any of them leaks the power to log in as anyone.

So user tokens move to a **key pair**, like Calling Other Services Safely 3's service tokens: the API signs with an ES256 private key that only it has, and publishes the public half:

```rust
// api: GET /.well-known/jwks.json — the public components of the API's signing key
pub async fn jwks() -> Json<JwksOut> {
    Json(JwksOut { keys: vec![public_jwk(&state.access.public_pem)] })
}
```

`public_jwk` reads the EC point out of the public PEM (the `p256` crate) and writes `kid`, `kty: "EC"`, `crv: "P-256"`, `x` and `y` base64url-encoded, with `Cache-Control: public, max-age=300`.

The gateway fetches it with a small key cache — the same shape as [[backend/frameworks/axum/06-other-ways-to-talk/063-mcp-in-production-1|MCP in Production 1]]'s `KeySet`: fetch once, reuse, refetch only when an unknown `kid` appears, and not more than once a minute:

```rust
pub async fn require_login(level: Level, deps: Deps) -> impl Fn(Request<Body>, Next) -> ... {
    // ... read the Bearer token; deps.keys.check(token).await
    // Err -> 401 login-required; level Staff and role neither staff nor admin -> 403 staff-only
    // Ok -> next.run(req)  // note: nothing about the user is added to the request
}
```

```rust
impl KeySet {
    /// The claims, if this token verifies against a key we fetched from the API's JWKS.
    pub async fn check(&self, token: &str) -> Result<Claims, ()> {
        let kid = decode_header(token).map_err(|_| ())?.kid.ok_or(())?;
        let key = self.key_for(&kid).await.ok_or(())?;      // fetches JWKS on a miss (bounded above)
        let mut validation = Validation::new(Algorithm::ES256);
        validation.set_issuer(&["mama-put-api"]);
        validation.set_audience(&["mama-put-app"]);
        Ok(decode::<Claims>(token, &key, &validation).map_err(|_| ())?.claims)
    }
}
```

Keys enter the cache as `DecodingKey::from_ec_components(x, y)` — check-only keys: this crate holds no private key and cannot sign anything.

**The gateway passes the token on, untouched, and adds nothing.** Notifications checks the same token again, against the same public keys it fetched itself, and reads the customer's id from it. Why check twice? Because if the gateway trusted itself and sent `X-User-Id: 7` instead, any route a bug left out of the table, or anyone who reached a service directly on the internal network, could claim to be anyone. Every service keeps its own lock.

## Step 3: switching algorithms without logging everyone out
<!-- bite: 7449097d-8a81-407a-8bf8-3c6e120f2bd2 -->

Changing how tokens are signed is a live change: phones are holding HS256 tokens right now. The safe order, the expand-and-contract habit:

1. **Expand.** The API **checks** both: ES256 with the new public key, or HS256 with the old secret. It still **signs** HS256. Deploy.
2. **Switch.** The API signs ES256 (the private key from `ACCESS_TOKEN_KEY_FILE`, read once at start-up). New logins and refreshes get the new kind. Deploy.
3. **Wait** one access-token lifetime, 15 minutes, so every HS256 token has expired. (Refresh tokens aren't JWTs — [[backend/frameworks/axum/04-who-can-do-what/031-authentication-2|Authentication 2]] keeps them random strings in the database — so they don't change.)
4. **Contract.** Remove HS256 checking and delete the secret. Only now turn on the gateway's `require_login`, which only knows ES256.

Do step 4 too early and phones with old tokens are refused until they refresh; do it in this order and nobody notices.

## Seeing a request through the gateway
<!-- bite: fa21534e-f825-464f-b5e0-9bd380018e5c -->

Ada saves her preferences, and what happens on the way.

![Ada's PUT /notifications/preferences from her phone with a spoofed X-Mama-Put-Service header: the gateway gives it a request id, deletes the spoofed header, applies security headers, CORS, the per-IP limit and the size check, verifies her ES256 token with the API's public keys, strips /notifications through Axum's nest and proxies PUT /preferences with her token unchanged; notifications verifies the same token again and reads her customer id from it; the answer comes back with the request id](../../../images/ax-gateway-request.svg)

## Step 4: WebSockets and streams
<!-- bite: 626ba209-ec99-4676-b55b-799da0980b06 -->

Two kinds of request don't fit a simple proxy, and both are the API's.

**The rider chat ([[backend/frameworks/axum/05-what-real-products-need/055-websockets-1|WebSockets 1]])** starts as an HTTP request with `Upgrade: websocket`. Route extraction happens in Axum handlers, so the chat's upgrade arrives at the gateway's proxy handler like any other request; the handler copies the `connection`/`upgrade` headers through, hyper's client negotiates the `101`, and then the handler copies bytes both ways between the two upgraded connections:

```rust
// after Ok(resp) with status SWITCHING_PROTOCOLS in the proxy handler:
if resp.status() == StatusCode::SWITCHING_PROTOCOLS {
    let mut client_up = hyper::upgrade::on(resp).await?;
    if let Some(on_upgrade) = parts.extensions.get::<hyper::upgrade::OnUpgrade>().cloned() {
        tokio::spawn(async move {
            if let Ok(mut server_up) = on_upgrade.await {
                let _ = tokio::io::copy_bidirectional(&mut client_up, &mut server_up).await;
            }
        });
    }
}
```

The API still does all of WebSockets 1's checks before it answers `101` — Origin, one-use ticket, token. The gateway only adds the request id and deletes spoofed headers on the way through, exactly as for any request.

**The kitchen stream ([[backend/frameworks/axum/05-what-real-products-need/053-real-time-1|Real-time Updates 1]])** is one long answer that never ends. Two things keep it alive through the gateway: the gateway sets **no timeout of its own** (hyper's client has none by default, and we add no timeout layer on this router), and nothing in the gateway buffers answers, so each event reaches the tablet when it's sent, not when a buffer fills. In Axum the API's own 10-second timeout layer covers only the time until a response *starts*, so the stream was already safe there; the gateway simply must not add a second clock.

## Step 5: what changes behind it
<!-- bite: 47afc8cc-7517-44c6-ab91-ba19bb3e6ea2 -->

1. **Only the gateway is published.** The API and notifications stop listening on the outside network; in Compose (Production Config and Docker 3) their `ports` go away and the gateway's `8080` is the one door. Production Config and Docker 3's Caddy then sends HTTPS traffic to the gateway, not to the API.
2. **Behind-proxy trust.** The gateway overwrites `X-Forwarded-For` with the peer it accepted, after deleting the client's copy (step 2). The API's behind-proxy rule ([[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]]) now trusts exactly that forwarded address: one hop in development, and Caddy-then-gateway in production once [[backend/frameworks/axum/08-production/100-dns-and-tls|DNS and TLS]] puts Caddy in front. Get it wrong and the rate limits count the gateway's IP instead of the customer's.
3. **The API's CORS layer and global rate limit are removed.** Its login limit stays.
4. **The phone app and websites use one host** (the gateway) for everything.
5. **Notifications** runs its HTTP routes beside its consumer — started even while the API is down, like its lazy gRPC channel — and keeps its own token check and provider signature check inside.

## Step 6: what never goes in a gateway
<!-- bite: 3d52427c-7751-4e40-aabd-01e8b0d6917c -->

The gateway is the one program every request passes through, so whatever is in it is in everyone's way. Keep out:

1. **Business rules.** "Customers can't order after 22:00" belongs in the orders service. A rule in the gateway is a rule the service's own tests never see.
2. **Joining data from several services.** A route that calls the API and notifications and stitches the answers together is a **backend for frontend** (BFF), a service of its own with its own owner. Put it behind the gateway if you need one, not inside it.
3. **Being the only lock.** Covered in step 3: services check logins themselves.
4. **Anything slow.** Every millisecond here is added to every request.

**Build or buy?** For a real system, an off-the-shelf gateway usually wins: Caddy or NGINX for routing and TLS, Envoy or Kong for richer rules, or the cloud's own (AWS API Gateway, Azure API Management). They're faster, better tested, and configured instead of programmed. Mama Put's gateway is small enough to read in one sitting, which is why it's an Axum crate here; if it grows past routing and the six edge jobs, that's the sign to replace it.

## The Rust in this lesson
<!-- bite: bb605d37-dce3-4550-b549-a603c6ba14ae -->

1. **`Router::nest` strips the prefix**: a nested router sees `/preferences` where the outside world sent `/notifications/preferences`, while `OriginalUri` still holds the full path for logging. `route_layer` then guards every route in the nest at once.
2. **`hyper_util::client::legacy::Client<HttpConnector, axum::body::Body>`**: one client type for both directions — Axum's `Body` (which wraps any `http_body` body) goes in as the request body, hyper's incoming body comes back wrapped as an Axum `Body`. No bytes are copied through our hands on the way.
3. **`parts.extensions.get::<hyper::upgrade::OnUpgrade>()`**: the upgrade future arrives as a request extension, typed like the `ServiceCaller` extensions from Calling Other Services Safely 3. Taking it out of a cloned `parts` is why the handler clones the extensions before moving `parts` into the upstream request.
4. **`decode_header(token)` before checking anything**: reading the unverified header to learn the `kid` is safe for the same reason as in [[backend/frameworks/axum/07-more-than-one-service/076-calling-services-safely-3|Calling Other Services Safely 3]] — it only chooses which key checks the signature.
5. **`tokio::io::copy_bidirectional`**: copies both ways until either side closes, which is all a proxied WebSocket is once the `101` is agreed.

## Your project so far
<!-- bite: 30cbaa89-9082-4677-bb23-62113f0cae29 -->

```text
mama-put/
├── Cargo.toml                    ← workspace members: api (root), contracts, notifications, gateway
├── gateway/                      ← NEW crate: the one front door, :8080
│   ├── Cargo.toml · .env.example
│   └── src/
│       ├── main.rs               ← listen; the router
│       ├── routes.rs             ← the route table: nest, providers, fallback
│       ├── proxy.rs              ← hyper client forwarding, streaming, WebSocket upgrades
│       ├── edge.rs               ← request id, spoofed headers, security headers, CORS, per-IP limit, size check
│       └── login.rs              ← require_login with the API's JWKS (check-only keys)
├── api/
│   ├── .env                      ← ACCESS_TOKEN_KEY_FILE (the ES256 private key, never in git)
│   └── src/
│       ├── auth/tokens.rs        ← ES256 signing after the switch; HS256 checked only during it
│       └── auth/jwks.rs          ← NEW: GET /.well-known/jwks.json
└── notifications/
    └── src/
        ├── http.rs               ← NEW: GET/PUT /preferences (own token check),
        │                            POST /providers/{channel}/receipts (signed, raw body)
        ├── store.rs              ← Preferences::set
        └── main.rs               ← the HTTP server runs beside the consumer
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: a2f8aa0f-6e99-494b-8fd4-6eb12bb97afd -->

1. **Parsing bodies in the gateway.** Re-sent JSON breaks every webhook signature. Stream bodies through.
2. **Passing the user as a header.** `X-User-Id` from the gateway means anything that reaches a service can claim to be anyone. Pass the token and let each service check it.
3. **Sharing the signing secret.** A program that can check an HS256 token can make one. Use a key pair.
4. **A catch-all route that reaches internal paths.** List what's public; anything internal stays on a port the gateway never routes to.
5. **Forgetting who sets `X-Forwarded-For`.** If the client's copy survives, every rate limit in every service counts a forged IP. Delete it, then set your own from the peer.
6. **Logic creeping in.** Every "just one quick rule" in the gateway is a rule no service owns.

## Check your understanding
<!-- bite: 15b7280d-1f2b-4f22-8f0a-b6f8db319bd8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="439544c1" -->
   The route table is: `/notifications/preferences` (nested, user check), `/providers/{channel}/receipts` (user check none), and a fallback to the API. Where does `PUT /notifications/preferences` go, and what runs first?

   - [x] To notifications as `/preferences`, after a user login check
   - [ ] To notifications as `/notifications/preferences`, with no check
   - [ ] To the API as `/notifications/preferences`
   - [ ] Nowhere: 404 at the gateway

   <details><summary>Answer</summary>

   To notifications as `/preferences`, after a user login check. Axum's router picks the specific nested route over the fallback, `nest` strips `/notifications`, and `requireLogin` runs before anything is proxied — with the token then passed through unchanged.

   </details>

2. <!-- q: open id="421f845a" -->
   A developer suggests the gateway verify the token and then send `X-User-Id` and `X-User-Role` to the services, "so they don't have to check tokens again". Give two ways this goes wrong.

   <details><summary>Answer</summary>

   Anything that reaches a service directly on the internal network, or through a route a bug left out of the gateway's checks, can set those headers and be anyone. And the services now trust the gateway completely, so one gateway bug becomes a login bug in every service. Passing the token unchanged and letting each service verify it keeps every service's own lock.

   </details>

3. <!-- q: mcq id="6bf830b4" -->
   Why does the gateway never parse request bodies?

   - [x] Webhook and receipt signatures are checked against the raw bytes, which re-sent JSON would change
   - [ ] It's too slow for a gateway
   - [ ] hyper's client can't proxy JSON
   - [ ] The services don't accept JSON

   <details><summary>Answer</summary>

   Paystack's webhook and the providers' receipts are signed over the exact bytes sent. Parsing and re-sending can change spacing or key order, and every signature would fail. The proxy streams the body through untouched.

   </details>

4. <!-- q: open id="fb99f95c" -->
   List the four steps for moving access tokens from HS256 to ES256 without logging anyone out, and say why the gateway's login check is turned on only at the end.

   <details><summary>Answer</summary>

   Expand: the API checks both, still signs HS256. Switch: the API signs ES256. Wait 15 minutes, one access-token lifetime, so every HS256 token has expired. Contract: stop checking HS256 and delete the secret. The gateway only knows ES256, so turned on earlier it would refuse phones still holding valid HS256 tokens.

   </details>

5. <!-- q: mcq id="1bbf6e33" -->
   Which of these belongs in the gateway?

   - [x] Deleting `x-mama-put-*` headers sent by clients
   - [ ] Refusing orders after 22:00
   - [ ] Combining the menu and the customer's preferences into one answer
   - [ ] Counting failed passwords per account

   <details><summary>Answer</summary>

   Deleting spoofed internal headers: every service wants it, the same way. Order hours are a business rule for the orders service; combining answers is a backend-for-frontend's job; failed passwords are only understood by the API, which keeps its own login limit.

   </details>

6. <!-- q: exact id="f5b3669a" answer="2097152" -->
   The gateway refuses a request whose `Content-Length` is over the photo-upload limit, before proxying a byte. How many bytes is that limit?

   <details><summary>Answer</summary>

   2,097,152 bytes (2 MB). Bodies without a length are still cut off by each service's own limit once they arrive.

   </details>

## Practice
<!-- bite: 9c174323-1b20-4815-83f6-793a75360255 -->

1. Make the `gateway/` crate with the route table, the proxy and `edge`.
2. Add `GET /.well-known/jwks.json` to the API, and do the HS256 to ES256 switch in its four steps.
3. Add `require_login`, and the same token check inside notifications for `/preferences` and the provider signature check for `/providers/{channel}/receipts`.
4. Pass WebSocket upgrades and the kitchen stream through, and move CORS and the global limit out of the API.

**Done when** the phone app works with one base URL, the gateway's; `curl -H "X-Mama-Put-Service: notifications"` arrives at the service without that header; a Paystack test webhook through the gateway still passes its signature check; `/preferences` with no token is refused at the gateway, and with a token sent straight to notifications is still checked there; and the rider chat and kitchen stream work through `:8080`.

## Before moving on
<!-- bite: cbe0ec83-a4bc-415c-90e1-57e6d40657c4 -->

Mama Put has one front door. Every request gets an id, clean headers, one CORS policy and a floor of rate limiting; logins are checked early by a gateway that can't make them; and every service still checks for itself.

Behind that door, one flow still crosses too many places to be one transaction. Mama Put starts delivering: after Ada pays, a rider must be booked with Okada Riders, and if none can be found, the plates must be freed, the money refunded and Ada told. That's Postgres, Okada Riders' API, Paystack and the notifications service. No single `BEGIN ... COMMIT` covers all four.

**Next:** [[backend/frameworks/axum/07-more-than-one-service/078-sagas-1|Sagas 1: Booking a Rider, Step by Step]]. What a saga is, choreography or orchestration, and a saga that books a rider.

## Related
<!-- bite: 776b565a-e5cd-44de-a45d-a31290cd02dd -->

- [[backend/12-microservices/08-api-gateways/index|API Gateways]]: the idea, from the start
- [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]]: the CORS, headers and rate-limit settings the gateway now owns
- [[backend/frameworks/axum/07-more-than-one-service/076-calling-services-safely-3|Previous: Calling Other Services Safely 3]]

## About this lesson
<!-- bite: 93abab27-f9e1-4521-b795-a833d18cfe95 -->

- **Not run yet:** written from the [[backend/frameworks/express/07-more-than-one-service/070-api-gateway|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/07-more-than-one-service/076-calling-services-safely-3|Calling Other Services Safely 3]] (a new workspace crate whose proxy is a hyper client handler — Axum's `nest` strips prefixes and its router picks the specific route, so there is no route-table walk; WebSocket upgrades are copied through hyper's upgrade extension; notifications grows its first HTTP routes here, `/preferences` and signed provider receipts, since Axum's notifications service had none yet and no template admin), without running the code. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 77, the API gateway, in [[backend/frameworks/axum/index|Axum]]. Covers a gateway crate in Axum with a hyper-based proxy, a route table of nested and fallback routes, the edge jobs (request ids, deleting spoofed headers, security headers, CORS, a per-IP limit in Redis, a size check), not parsing bodies so signatures survive, a login check with the API's public keys after moving access tokens from HS256 to ES256 in four steps, passing WebSockets and the kitchen stream through, behind-proxy trust, and what never goes in a gateway. Written against Axum 0.8, hyper 1 and tower-http 0.7; not run yet.
