---
id: b346f780-58a8-4e32-b7b6-bce4f2d52b7f
---

# API Gateway: One Front Door

**An API gateway is one server that sits in front of all your services and is the only one the outside world talks to.**

## Before you start
<!-- bite: b8485d7c-749e-41c6-93c4-2b8da3f76ba7 -->

You should have:

1. Both services and the service tokens from [[backend/frameworks/net-http/07-more-than-one-service/070-calling-services-safely-3|Calling Other Services Safely 3]].
2. [[backend/frameworks/net-http/04-who-can-do-what/031-security-1|Security 1]]' headers, CORS and rate-limit middleware, and [[backend/frameworks/net-http/04-who-can-do-what/032-security-2|Security 2]]' `ClientIP(hops)` — the gateway reuses all three, once.
3. [[backend/frameworks/net-http/04-who-can-do-what/027-authentication-2|Authentication 2]]' HS256 access tokens, and [[backend/frameworks/net-http/06-other-ways-to-talk/059-mcp-in-production-1|MCP in Production 1]]' keyfunc/JWKS checking — step 3 needs both, and changes the first into the second.

The idea is taught in the core's [[backend/12-microservices/08-api-gateways/index|API Gateways]]; this lesson builds Mama Put's.

After this lesson you will be able to:

1. Put one gateway in front of both services, routing by path with Go's `ServeMux` and `httputil.ReverseProxy`.
2. Do the jobs every request needs once, at the edge: request ids, clean headers, CORS, size limits and a coarse rate limit.
3. Check logins at the gateway without letting it make logins, by moving user tokens to a key pair.
4. Pass WebSockets and event streams through, and say what must never go in a gateway.

## What an API gateway is
<!-- bite: ffdfeaf1-7e10-4b41-b179-af456f5c15f8 -->

Ada's phone talks to the API. But her notification settings now live in the notifications service, and the SMS provider has to reach it with delivery receipts. Should the phone know about two servers, each with its own CORS, rate limits and login checks? Or should there be one front door? **An API gateway sends each request to the right service, and does the jobs every request needs (ids, headers, CORS, limits, a first login check) in one place, so no service can forget them.** It's a reverse proxy with opinions. It doesn't decide anything about orders or messages; the services behind it still do all of that.

## Where we stopped
<!-- bite: 2551c51b-8743-4e68-9b02-2caedece55c0 -->

Count Mama Put's front doors now:

1. **The API**, `:8080`: REST v1 and v2, GraphQL, MCP, short links, the kitchen stream, the rider chat.
2. **Notifications**, which so far has *no* outside routes at all: only a health check and a gRPC client. But Ada needs to choose her channels (`GET`/`PUT /preferences` — notifications owns preferences), and the SMS and email providers need to post delivery receipts (`POST /providers/{channel}/receipts`). Both routes live naturally in notifications; neither the phone nor a provider should need to know a second host exists.

Two doors means the phone app knows two hosts, CORS is set up twice, and every security habit from [[backend/frameworks/net-http/04-who-can-do-what/031-security-1|Security 1]] and [[backend/frameworks/net-http/04-who-can-do-what/032-security-2|Security 2]] has to be remembered twice. Worse, notifications was written as an internal service. It has never had a login check or a rate limit. This lesson gives it outside routes *through* the gateway, checked there and checked again inside.

## Think of it like this
<!-- bite: f2b2c791-bb2e-4a3e-bd8d-6195f009e990 -->

A Lagos estate has one gate, and a gateman. Every visitor comes through it, whichever house they want.

The gateman asks where you're going and points you to the right street. He writes your name in the book. He doesn't let you bring in a lorry. If you say you're visiting the Okafors, he may ask to see that you're expected. But he doesn't let you **into** the Okafors' house: they still open their own door, and they still check who you are.

**Where the picture stops working.** A gateman who's bribed lets in anyone. Our gateway is a program we wrote: its danger isn't bribery but bugs and too much power. So it gets exactly the power it needs (it can check a login, but not create one), and every house keeps its own lock.

## Terms used in this lesson
<!-- bite: e39fd749-7123-40db-a5ec-2bdaafe3ccf3 -->

1. **Reverse proxy**: This is a server that receives requests and passes them on to another server, then passes the answer back. The client only ever sees the proxy. Go's standard library has one: `httputil.ReverseProxy`.
2. **Edge**: This is the outer boundary of a system, where requests from the internet first arrive.
3. **Route table**: This is the gateway's list of which paths go to which service. Ours is three `ServeMux` patterns.
4. **Spoofed header**: This is a header a client sets to pretend to be something it isn't, such as `X-Mama-Put-Service: notifications`.
5. **JWKS**: This is a JSON Web Key Set, a public list of the keys that can check a service's tokens, usually served at `/.well-known/jwks.json`.

## Step 1: a gateway service
<!-- bite: 4e0fff1f-2e97-4f8d-ba7c-9c68cd9ae416 -->

A new program, same shape as notifications: `cmd/gateway/main.go` with the usual `run(ctx, getenv, stdout)`, and the pieces in `internal/gateway/`. No new proxy library to install — the standard library's `httputil.ReverseProxy` is the proxy. Why write one at all instead of using Kong or Envoy? Because a small gateway you wrote yourself shows every job a gateway does. Step 6 says when to buy one instead.

Notifications gets its first outside routes in this lesson, in `internal/notifications/http.go` — a small mux served beside the consumer:

```go
mux := http.NewServeMux()
mux.HandleFunc("GET /preferences", h.preferences)        // Ada's own settings
mux.HandleFunc("PUT /preferences", h.preferences)
mux.HandleFunc("POST /providers/{channel}/receipts", h.receipt)
mux.Handle("GET /healthz", healthHandler)                 // unchanged, from part 4
```

`/preferences` is checked with the same JWKS token check as the gateway's (step 3) and reads the customer id from the token. `/providers/...` is checked by the provider's signature over the raw body, the way [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2]] checks Paystack's.

## Step 1: the route table and the proxy
<!-- bite: f662a60e-f1fd-4478-8810-51f68bb4e7d8 -->

```go
// internal/gateway/routes.go
type Route struct {
	Pattern string // a Go 1.22 ServeMux pattern
	Auth    string // "none", "user" or "staff": the gateway's first check
}

// First match wins — ServeMux picks the most specific pattern, so "/" last is the catch-all.
var routes = []Route{
	{"/notifications/", "user"}, // strip the prefix, check the login
	{"/providers/", "none"},     // signed by the provider, not by a login
	{"/", "none"},               // the API checks its own routes
}

const maxBody = 2 << 20 // the photo upload limit from Security 2
```

And `internal/gateway/gateway.go` turns each row into a proxy. Proxies are `http.Handler`s, so the gateway is just a mux with middleware — exactly how the API is built:

```go
func New(apiURL, notificationsURL string, keys keyfunc.Keyfunc, lim *httpx.RedisLimit) http.Handler {
	mux := http.NewServeMux()
	for _, r := range routes {
		target, strip := apiURL, false
		if r.Pattern == "/notifications/" {
			target, strip = notificationsURL, true
		}
		if r.Pattern == "/providers/" {
			target = notificationsURL
		}
		proxy := &httputil.ReverseProxy{
			Rewrite: func(pr *httputil.ProxyRequest) {
				u, _ := url.Parse(target)
				pr.SetURL(u)
				if strip {
					pr.Out.URL.Path = strings.TrimPrefix(pr.Out.URL.Path, "/notifications")
				}
			},
			ErrorHandler: func(w http.ResponseWriter, r *http.Request, _ error) {
				// 502, problem+json: a down service, said plainly (the default handler
				// would write a bare "502 Bad Gateway" with no request id in sight).
				httpx.WriteError(w, r, apperr.New(apperr.Upstream, "service-unavailable",
					"That service is briefly unavailable. Please try again."))
			},
		}
		mux.Handle(r.Pattern, requireLogin(r.Auth, keys)(
			http.StripPrefix(prefixOf(r.Pattern, strip), proxy)))
	}
	return edge(mux, lim) // step 2: ids, headers, CORS, limits
}
```

Two Go gifts here. First, **the route table is patterns, not string prefixes**: where Express had to say "first match wins" and test it, [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]]' ServeMux already picks the most specific pattern — `/notifications/` beats `/` for preferences, always. Second, **`httputil.ReverseProxy` streams**: it copies the body through untouched and handles WebSocket upgrades itself (step 4). Compare what it *doesn't* do: nobody parses the body. Paystack's webhook, and the providers' receipts, are checked against the **raw** bytes (Payments and Webhooks 2), and a gateway that parsed and re-sent JSON would change them and break every signature. The proxy never looks inside.

And there's no route to anything internal: the API's gRPC port, its internal metrics port, and notifications' health check aren't in the table as outside paths — whatever path a client asks for, the catch-all sends it to the API's *public* mux, which answers 404 for `/metrics`. The gateway is published; the services are not (step 5).

## Seeing the routes
<!-- bite: e4f68cfc-7cc4-40f4-b65c-3ca3985406c6 -->

What goes where, with the checks that run first.

![The gateway's route table: GET /notifications/preferences goes to notifications as /preferences after a user login check; POST /providers/sms/receipts goes to notifications unchanged with no login check; GET /v2/menu and GET /l/4c92 go to the API unchanged; GET /metrics also matches the catch-all and the API answers 404 because metrics are on its internal port](../../../images/nh-gateway-routes.svg)

## Step 2: the jobs every request needs
<!-- bite: 5c7ea2ee-7c03-42a5-b7c4-97c60331b8ea -->

`edge` is a small chain of middleware, in this order — every piece reused from earlier lessons, now done once:

1. **A request id.** If the request has `X-Request-Id` and it looks like one of ours, keep it; otherwise make a new one ([[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]]' chain). Set it on the request going in and on the answer going out. [[backend/frameworks/net-http/08-production/076-observability-1|Observability 1]] follows this id through every service.
2. **Remove headers clients must never set.** Anything starting `x-mama-put-` is internal; so is `x-forwarded-*`, which the proxy rebuilds itself. A client that sends `X-Mama-Put-Service: notifications` is trying something, and the header is deleted before the request goes anywhere. In Go this is a loop over `r.Header` with `strings.HasPrefix` — and it must run on a clone, or the caller's map changes under it.
3. **Security headers**, once, for every service's answers, with [[backend/frameworks/net-http/04-who-can-do-what/031-security-1|Security 1]]' `SecurityHeaders`.
4. **CORS**, once, with Security 1's allow-list of Mama Put's own websites. The API's own CORS middleware comes off: two places setting CORS headers is how you get two different answers.
5. **A coarse rate limit per IP**: 600 requests per 15 minutes, counted in Redis with [[backend/frameworks/net-http/05-what-real-products-need/046-caching-2|Caching with Redis 2]]' `RedisLimit`, so three copies of the gateway share one count. It's a floor against floods. The **login** limit stays in the API, because only the API knows what a failed password is.
6. **A body size limit**, by the `Content-Length` header: over 2 MB gets `413` before a byte is proxied. Bodies with no length (`ContentLength == -1`, chunked) are cut off by the services' own limits, which stay.

None of these is a business rule. That's the test for whether something belongs here: would every service want it, the same way?

## Step 3: a login check that can't make logins
<!-- bite: 51e7c35d-856a-476b-a5e6-3de032330a1b -->

`requireLogin("user")` on `/notifications/` means: no valid customer token, no entry. The gateway can't wave through a request the service would refuse anyway; it just refuses it earlier, before notifications has to think about it.

There's a problem. [[backend/frameworks/net-http/04-who-can-do-what/027-authentication-2|Authentication 2]] signs access tokens with **one secret** (HS256). Anyone who can **check** a token with that secret can also **make** one. Giving the secret to the gateway and to notifications would mean three programs that can mint a staff token, and a bug in any of them leaks the power to log in as anyone.

So user tokens move to a **key pair**, like [[backend/frameworks/net-http/07-more-than-one-service/070-calling-services-safely-3|Calling Other Services Safely 3]]' service tokens and [[backend/frameworks/net-http/06-other-ways-to-talk/059-mcp-in-production-1|MCP in Production 1]]' authorization server: the API signs with an ES256 private key that only it has, and publishes the public half. The API gains one public route:

```go
mux.HandleFunc("GET /.well-known/jwks.json", func(w http.ResponseWriter, _ *http.Request) {
	w.Header().Set("Cache-Control", "public, max-age=300")
	httpx.WriteJSON(w, http.StatusOK, jwksResponse(publicSet))
})
```

The gateway and notifications fetch it with keyfunc, exactly as MCP in Production 1 checks its authorization server's tokens — keys cached in memory, refreshed when an unknown `kid` appears:

```go
keys, err := keyfunc.NewDefault([]string{apiURL + "/.well-known/jwks.json"})
if err != nil { ... }

func requireLogin(level string, keys keyfunc.Keyfunc) func(http.Handler) http.Handler {
	if level == "none" {
		return func(next http.Handler) http.Handler { return next }
	}
	return func(next http.Handler) http.Handler {
		return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			var claims auth.Claims
			tok := strings.TrimPrefix(r.Header.Get("Authorization"), "Bearer ")
			_, err := jwt.ParseWithClaims(tok, &claims, keys.KeyfuncCtx(r.Context()),
				jwt.WithValidMethods([]string{"ES256"}),
				jwt.WithIssuer("mama-put-api"),
				jwt.WithAudience("mama-put-app"),
				jwt.WithExpirationRequired(),
				jwt.WithIssuedAt())
			if err != nil {
				httpx.WriteError(w, r, apperr.ErrLoginRequired) // 401, problem+json
				return
			}
			if level == "staff" && claims.Role != "staff" && claims.Role != "admin" {
				httpx.WriteError(w, r, apperr.ErrNotAllowed) // 403 not-allowed
				return
			}
			next.ServeHTTP(w, r) // note: nothing about the user is added to the request
		})
	}
}
```

**The gateway passes the token on, untouched, and adds nothing.** Notifications checks the same token again, against the same public key, and reads the customer's id from it. Why check twice? Because if the gateway trusted itself and sent `X-User-Id: 7` instead, any route a bug left out of the table, or anyone who reached a service directly on the internal network, could claim to be anyone. Every service keeps its own lock.

## Step 3: switching algorithms without logging everyone out
<!-- bite: 6a2de29e-0312-4e77-8936-2dbdda1bba47 -->

Changing how tokens are signed is a live change: phones are holding HS256 tokens right now. The safe order, the expand-and-contract habit:

1. **Expand.** The API **checks** both: ES256 with the new public key, or HS256 with the old secret. It still **signs** HS256. Deploy.
2. **Switch.** The API signs ES256. New logins and refreshes get the new kind. Deploy.
3. **Wait** one access-token lifetime, 15 minutes, so every HS256 token has expired. (Refresh tokens aren't JWTs — [[backend/frameworks/net-http/04-who-can-do-what/027-authentication-2|Authentication 2]]; they're random strings in the database, so they don't change.)
4. **Contract.** Remove HS256 checking and delete the secret. Only now turn on the gateway's `requireLogin`, which only knows ES256.

Do step 4 too early and phones with old tokens are refused until they refresh; do it in this order and nobody notices.

## Seeing a request through the gateway
<!-- bite: 1c52d2e5-c921-4a5f-94de-21ac9d4eb926 -->

Ada saves her preferences, and what happens on the way.

![Ada's PUT /notifications/preferences from Ada's phone with a spoofed X-Mama-Put-Service header: the gateway gives it a request id, deletes the spoofed header, applies security headers, CORS, the per-IP limit and the size check, verifies her ES256 token with the API's public key, strips /notifications and proxies PUT /preferences with her token unchanged; notifications verifies the same token again and reads her customer id from it; the answer goes back with the request id](../../../images/nh-gateway-request.svg)

## Step 4: WebSockets and streams
<!-- bite: 5e61a3e5-19cb-41ce-978a-61f932c03786 -->

Two kinds of request don't fit a simple proxy, and both are the API's.

**The rider chat ([[backend/frameworks/net-http/05-what-real-products-need/051-websockets-1|WebSockets 1]])** starts as an HTTP request with `Upgrade: websocket`. In Express the gateway had to pass upgrades by hand; in Go, `httputil.ReverseProxy` handles the 101 switch itself — the upgrade request goes through the same middleware chain (request id, stripped headers) and then through. The API still does all of WebSockets 1's checks (Origin, one-use ticket) before it answers `101`. The gateway's only special duty: nothing in `edge` may buffer or time out the connection — the size check reads `Content-Length` only, and no `WriteTimeout` is set on the gateway's server for proxied routes.

**The kitchen stream ([[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]])** is one long answer that never ends. The stream's proxy gets `FlushInterval: -1` — flush to the tablet immediately, don't wait for a buffer — and, again, no write deadline. Everything else about the stream (snapshot first, subscribe before snapshot, drop slow screens) is unchanged; the tablet just reaches it through `:8080` now.

## Step 5: what changes behind it
<!-- bite: 27742332-bc7f-4c24-b9cd-62568ac0a230 -->

1. **Only the gateway is published.** The API and notifications stop listening on the outside network; in Compose ([[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]]) their `ports` go away and the gateway's `8080` is the one door — the API's old public port moves inside (run it on `:8081` behind the gateway in development). [[backend/frameworks/net-http/08-production/095-ci-and-deployment-2|CI and Deployment 2]]' Caddy then sends HTTPS traffic to the gateway, not to the API.
2. **`ClientIP(hops)`** in the API becomes the number of proxies in front of it: 1 (the gateway) in development, 2 (Caddy, then the gateway) in production. Get it wrong and [[backend/frameworks/net-http/04-who-can-do-what/032-security-2|Security 2]]' rate limits count the gateway's IP instead of the customer's.
3. **The API's CORS and global rate limit are removed.** Its login limit stays.
4. **The phone app and websites use one host** (the gateway) for everything.
5. **Notifications** keeps its own habits inside: its body size limits and its own token check stay; the gateway's headers and CORS are what it no longer needs to think about.

## Step 6: what never goes in a gateway
<!-- bite: 65e7927f-7702-49a0-abfd-11209bee4e0b -->

The gateway is the one program every request passes through, so whatever is in it is in everyone's way. Keep out:

1. **Business rules.** "Customers can't order after 22:00" belongs in the orders service. A rule in the gateway is a rule the service's own tests never see.
2. **Joining data from several services.** A route that calls the API and notifications and stitches the answers together is a **backend for frontend** (BFF), a service of its own with its own owner. Put it behind the gateway if you need one, not inside it.
3. **Being the only lock.** Covered in step 3: services check logins themselves.
4. **Anything slow.** Every millisecond here is added to every request.

**Build or buy?** For a real system, an off-the-shelf gateway usually wins: Caddy or NGINX for routing and TLS, Envoy or Kong for richer rules, or the cloud's own (AWS API Gateway, Azure API Management). They're faster, better tested, and configured instead of programmed. Mama Put's gateway is small enough to read in one sitting, which is why it's hand-built Go here; if it grows past routing and the six edge jobs, that's the sign to replace it.

## The Go in this lesson
<!-- bite: fc5e8a15-2f83-45ad-af99-70990b772268 -->

1. **`httputil.ReverseProxy` with `Rewrite`**: `pr.SetURL(target)` sets scheme and host; editing `pr.Out.URL.Path` in the same hook is the strip/rewrite, done before anything is sent. (`Director` is the older equivalent; `Rewrite` is preferred because it can't forget the inbound path.)
2. **ServeMux patterns as a route table**: `/notifications/` is a subtree pattern and `/` the catch-all; specificity picks the winner, so "first match wins" is the mux's job, tested in [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]].
3. **`http.StripPrefix`**: serves the proxy as if the prefix weren't there — the path the notifications service was written for, with the gateway's `/notifications` removed.
4. **`keyfunc.NewDefault([]string{url})` + `Keys.KeyfuncCtx(ctx)`**: a JWKS downloaded once, cached, and refreshed when a token names an unknown `kid` — the same call [[backend/frameworks/net-http/06-other-ways-to-talk/059-mcp-in-production-1|MCP in Production 1]] makes against an authorization server.
5. **`FlushInterval: -1`** on a `ReverseProxy`: flush every write through at once. The kitchen stream's proxy needs it; the default proxy is happy to buffer a little.

## Your project so far
<!-- bite: 041164e0-86fe-4f91-af55-302c1e444124 -->

```text
mama-put/
├── cmd/gateway/main.go                 ← NEW: the one front door, :8080
├── internal/gateway/                   ← NEW: routes (ServeMux patterns), the edge chain,
│                                         requireLogin with the API's JWKS, the proxies
├── internal/
│   ├── api (cmd/api)                   ← ES256 signing; HS256 checked only during the switch;
│   │                                    GET /.well-known/jwks.json; CORS + global limit removed;
│   │                                    ClientIP(hops) = 1, then 2 behind Caddy
│   └── notifications/
│       ├── http.go                     ← NEW: GET/PUT /preferences (own token check),
│       │                                POST /providers/{channel}/receipts (signed, raw body)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 0e0d7a8e-e13b-4924-baa9-36b3cd187cab -->

1. **Parsing bodies in the gateway.** Re-sent JSON breaks every webhook signature. The proxy streams bodies through; leave them alone.
2. **Passing the user as a header.** `X-User-Id` from the gateway means anything that reaches a service can claim to be anyone. Pass the token and let each service check it.
3. **Sharing the signing secret.** A program that can check an HS256 token can make one. Use a key pair.
4. **A catch-all route that reaches internal paths.** List what's public; anything internal stays on a port the gateway never routes to.
5. **The wrong `ClientIP` hops.** Every customer looks like the gateway's IP, and one per-IP limit blocks everyone.
6. **Logic creeping in.** Every "just one quick rule" in the gateway is a rule no service owns.

## Check your understanding
<!-- bite: 60be752b-1843-4536-a33b-1699dd7810ae -->

Try each one before you open the answer.

1. <!-- q: mcq id="30fd4846-1821-4df4-bb45-fa9f9a3ea21a" -->
   With the route table `/notifications/` (strip, user), `/providers/` (keep, none), `/` (keep, none), where does `PUT /notifications/preferences` go, and what runs first?

   - [x] To notifications as `/preferences`, after a user login check
   - [ ] To notifications as `/notifications/preferences`, with no check
   - [ ] To the API as `/notifications/preferences`
   - [ ] Nowhere: 404 at the gateway

   <details><summary>Answer</summary>

   To notifications as `/preferences`, after a user login check. ServeMux picks `/notifications/` over `/` (more specific), `requireLogin("user")` runs, `StripPrefix` removes the prefix, and the proxy sends the rest unchanged — token included.

   </details>

2. <!-- q: open id="b1ae488c-f754-42e5-848f-b709e2e52e05" -->
   A developer suggests the gateway verify the token and then send `X-User-Id` and `X-User-Role` to the services, "so they don't have to check tokens again". Give two ways this goes wrong.

   <details><summary>Answer</summary>

   Anything that reaches a service directly on the internal network, or through a route a bug left out of the gateway's checks, can set those headers and be anyone. And the services now trust the gateway completely, so one gateway bug becomes a login bug in every service. Passing the token unchanged and letting each service verify it keeps every service's own lock.

   </details>

3. <!-- q: mcq id="38e38598-234e-49c8-bb17-5339d63833da" -->
   Why does the gateway never parse request bodies?

   - [x] Webhook and receipt signatures are checked against the raw bytes, which re-sent JSON would change
   - [ ] It's too slow for a gateway
   - [ ] `httputil.ReverseProxy` can't proxy JSON
   - [ ] The services don't accept JSON

   <details><summary>Answer</summary>

   Paystack's webhook and the providers' receipts are signed over the exact bytes sent. Parsing and re-sending can change spacing or key order, and every signature would fail. The proxy streams the body through untouched.

   </details>

4. <!-- q: open id="51e80747-a78e-4bb7-b762-c3b89df62a06" -->
   List the four steps for moving access tokens from HS256 to ES256 without logging anyone out, and say why the gateway's login check is turned on only at the end.

   <details><summary>Answer</summary>

   Expand: the API checks both, still signs HS256. Switch: the API signs ES256. Wait 15 minutes, one access-token lifetime, so every HS256 token has expired. Contract: stop checking HS256 and delete the secret. The gateway only knows ES256, so turned on earlier it would refuse phones still holding valid HS256 tokens.

   </details>

5. <!-- q: mcq id="66d7fa36-75bd-4358-947f-ca9ee76f8701" -->
   In production, Caddy is in front of the gateway, which is in front of the API. What should `ClientIP(hops)` be in the API?

   - [x] 2
   - [ ] 0
   - [ ] 1
   - [ ] "trust all"

   <details><summary>Answer</summary>

   2: two proxies, Caddy and the gateway. With 1, the API would treat Caddy's address as the customer's; trusting all would let any client fake `X-Forwarded-For` and walk around every per-IP limit.

   </details>

## Practice
<!-- bite: a80c09b8-288d-400b-9f8f-8849eaebc7e7 -->

1. Make `cmd/gateway` with the three routes, the proxies and the `edge` chain, reusing Security 1 and 2's middleware. Put/adapt notifications' `/preferences` and `/providers/{channel}/receipts` routes, each with its own check inside.
2. Add `GET /.well-known/jwks.json` to the API, and do the HS256 to ES256 switch in its four steps.
3. Add `requireLogin` at the gateway and the same token check inside notifications.
4. Pass the rider chat's upgrade and the kitchen stream through (the stream's proxy with `FlushInterval: -1`), and move CORS and the global limit out of the API.

**Done when** the phone app works with one base URL, the gateway's; `curl -H "X-Mama-Put-Service: notifications"` arrives at the service without that header; a Paystack test webhook through the gateway still passes its signature check; `/preferences` with no token is refused at the gateway, and sent straight to notifications it is still checked there; and the rider chat and kitchen stream work through `:8080`.

## Before moving on
<!-- bite: dd5f385a-b6ba-4110-837a-ca0b42bd9073 -->

Mama Put has one front door. Every request gets an id, clean headers, one CORS policy and a floor of rate limiting; logins are checked early by a gateway that can't make them; and every service still checks for itself.

Behind that door, one flow still crosses too many places to be one transaction. Mama Put starts delivering: after Ada pays, a rider must be booked with Okada Riders, and if none can be found, the plates must be freed, the money refunded and Ada told. That's Postgres, Okada Riders' API, Paystack and the notifications service. No single `BEGIN ... COMMIT` covers all four.

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/072-sagas-1|Sagas 1: Booking a Rider, Step by Step]]. What a saga is, choreography or orchestration, and a saga that books a rider.

## Related
<!-- bite: 7531d63a-9c79-4d98-98a6-9ccb4f61d448 -->

- [[backend/12-microservices/08-api-gateways/index|API Gateways]]: the idea, from the start
- [[backend/frameworks/net-http/04-who-can-do-what/031-security-1|Security 1]]: the CORS, headers and rate-limit settings the gateway now owns
- [[backend/frameworks/net-http/04-who-can-do-what/032-security-2|Security 2]]: `ClientIP(hops)` and the upload limit
- [[backend/frameworks/net-http/07-more-than-one-service/070-calling-services-safely-3|Previous: Calling Other Services Safely 3]]
- [[backend/frameworks/express/07-more-than-one-service/070-api-gateway|The same lesson in Express]] — http-proxy-middleware, and upgrades passed by hand

## About this lesson
<!-- bite: 65d7f80d-18c6-4ab1-9a47-a673c6f74d93 -->

- **Not run yet:** written from the Express version in Go on 2026-12-12, not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Calling Other Services Safely 3's sequel: the API gateway, in [[backend/frameworks/net-http/index|net/http]]. Covers a gateway program in Go with `httputil.ReverseProxy` and ServeMux patterns as the route table, the edge jobs (request ids, deleting spoofed headers, security headers, CORS, a per-IP limit in Redis, a size check), not parsing bodies so signatures survive, a login check with the API's public keys after moving access tokens from HS256 to ES256 in four steps, WebSocket upgrades and the kitchen stream through the proxy, `ClientIP` hops, and what never goes in a gateway. Written for Go 1.24 or later, golang-jwt v5 and keyfunc v3.
- **History:** written on 2026-12-12 from [[backend/frameworks/express/07-more-than-one-service/070-api-gateway|API Gateway in Express]]; notifications' outside routes (`/preferences`, provider receipts) are built here, since net/http's notifications service had none yet.