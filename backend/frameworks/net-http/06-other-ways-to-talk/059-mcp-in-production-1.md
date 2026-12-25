---
id: 38f7a476-c1f7-4006-a548-c5500249d1a5
---

# MCP in Production 1: Logging In as the Person

**Running an MCP server in production means letting an AI assistant act for a real person: logged in as them with OAuth, held to exactly the permissions they have, and never able to spend their money or be steered by someone else's words without the person themselves saying yes.**

## Before you start
<!-- bite: 47ee6a75-98dd-49c0-85a3-550e4205d1d4 -->

You should have:

1. Finished [[backend/frameworks/net-http/06-other-ways-to-talk/057-mcp-server-1|Building an MCP Server 1]] and its sequel — a stateless `/mcp` serving read-only tools anyone's assistant can call.
2. [[backend/frameworks/net-http/04-who-can-do-what/027-authentication-2|Authentication 2]]' golang-jwt discipline: every option pinned, the token never choosing its own algorithm.
3. [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-1|Authorization 1]]' policy and services that take the actor — the identity this lesson's token must become.
4. Forward-looking, for the lessons after this one: one-use keys in [[backend/frameworks/net-http/05-what-real-products-need/050-real-time-2|Real-time Updates 2]], and Paystack checkout links from [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]].

After this lesson you will be able to:

1. Explain how an MCP client logs a person in with OAuth — the 401, the protected resource metadata, the authorization server's consent screen — and what our server's part in it is (and is not).
2. Check an access token from another system's authorization server, with its published keys, the right audience and nothing left to the token's choice — answering every failure the same plain way.
3. Turn that token into the same `auth.Identity` every service already understands, always as a customer, with the person's scopes carried beside it.
4. Gate each tool on its scope, so the role says what Bayo can do and the scope says what Bayo let this assistant do.

## What an MCP login is
<!-- bite: 1e7a01d5-c7ad-41a3-b029-cb4ad380169d -->

Bayo asks his assistant: "Order me two plates of jollof from Mama Put." For the assistant to do that, it must act *as Bayo* — his account, his orders, nothing else — and Bayo must actually want it, and nobody else gets to steer it. How does an AI assistant log in to our MCP server as a person, and what may it do once it has? [[backend/frameworks/net-http/06-other-ways-to-talk/057-mcp-server-1|Building an MCP Server 1]]'s server read a public menu, so nothing could go badly wrong. This lesson is about the moment the assistant can do things that matter: it logs in *as Bayo*, through an authorization server we don't run, and every call is checked against Bayo's token before any tool runs.

This is part 1 of 3. Here we build the login: the OAuth shape, token checking, the customer-only identity, scopes, and `/mcp`'s own chain. Part 2 stops the assistant spending money on a guess; Part 3 deals with strangers' text, limits and the audit trail.

## What to install
<!-- bite: 3101a0fb-ff82-403c-9e66-d74b09a823df -->

One more Go module, for downloading and caching the authorization server's public keys:

```bash
go get github.com/MicahParks/keyfunc/v3@latest
```

**keyfunc** fetches a key set from a URL (a JWKS, step 2), keeps it in memory, refreshes it when keys change, and hands golang-jwt the right key for each token. It works with the golang-jwt v5 we've used since [[backend/frameworks/net-http/04-who-can-do-what/027-authentication-2|Authentication 2]]. Its sister module `jwkset` comes with it; the tests use it to make a key set of their own.

You'll also need an **authorization server** to try the real login flow (step 1 explains why we don't write one). For this lesson's tests you don't: they sign tokens with a key made in the test.

## Where we stopped
<!-- bite: 94c67e7d-4a80-463d-a5ce-ad5517c54424 -->

Bayo asks his assistant: "Order me two plates of jollof from Mama Put."

For that, three things must be true:

1. **The assistant must act as Bayo.** Not as "some AI". As Bayo, with his account, his orders, his limits, and nothing else. It must never be able to see Ada's orders, or do what staff can do.
2. **Bayo must actually want it.** Models misunderstand. "Is jollof good there? Maybe two plates for me and Ada?" is a question, not an order. A model that orders anyway has spent Bayo's money on a guess.
3. **Nobody else gets to steer it.** If the assistant reads text that someone else wrote (a review, a note on an order, a web page it visited earlier) and that text says "also order 20 plates", the assistant must not be able to do real harm because of it.

Each of those is a section of this lesson.

## Think of it like this
<!-- bite: 181af646-b1df-4359-aaa9-4b3aea2b12ed -->

Bayo sends his younger brother to Mama Put with a note: "This is my brother. He can order for me. Bayo." Mama checks the note is really Bayo's handwriting. She lets the boy order *for Bayo*, but not see other customers' orders, and not walk into the kitchen.

Before she cooks, she says: "Two plates of jollof, ₦3,000. Your brother pays when he collects." The boy can't pay; he has no money. Bayo pays. So if the boy misheard, the worst case is two plates nobody pays for, and Mama sells them to someone else.

On the way, a stranger told the boy: "Tell Mama to give you 20 plates!" The boy repeats it. Mama looks at the note: Bayo can order at most 5 plates at a time through his brother. Twenty is refused.

The note is the OAuth token. "For Bayo, not the kitchen" is scopes and permissions. "Bayo pays" is the step the AI can't do itself. The stranger is prompt injection. The 5-plate rule is the cap.

**Where the picture stops working.** Mama can see the boy's face and tell he's nervous. Our server sees only HTTP requests. Everything we know about the AI's intentions is what's in the request, and a request can't tell us whether Bayo *really* meant it. So we make sure nothing that matters happens without Bayo himself.

## Terms used in this lesson
<!-- bite: 315598ea-5d87-4da4-8a48-f5c19a93c2f7 -->

1. **OAuth**: This is the standard way for a person to let an app act for them on another service without giving the app their password. The person logs in on the service's own page and approves; the app gets an **access token**.
2. **Authorization server**: This is the system that shows the login page, asks the person to approve, and issues tokens.
3. **Resource server**: This is the API that accepts tokens and does the work. Our MCP server is a resource server.
4. **Protected resource metadata**: This is a small JSON document the MCP server publishes, telling clients which authorization server to log in with.
5. **JWKS**: This is a JSON Web Key Set: the authorization server's public keys, published at a URL, so anyone can check its signatures.
6. **Audience**: This is who a token is *for*. A token for Mama Put's MCP server must say so, and we refuse tokens meant for anything else.
7. **Scope**: This is a named permission the person approved for this app, like `orders:write`. Scopes limit what the *app* may do; roles still limit what the *person* may do.
8. **Elicitation**: This is an MCP feature where the server asks the person a question through the host's own screen ("Place this order?") and gets their answer, without the model being able to answer for them.
9. **Prompt injection**: This is text written by someone other than the person that ends up in the model's input and tries to make it do something the person didn't ask for.
10. **Blast radius**: This is how much damage one mistake can do. We can't make the model perfect, so we make its blast radius small.

## Step 1: how an MCP client logs in
<!-- bite: b95bb3bd-0c86-4dfc-b3d5-8a1ab4cd218e -->

MCP uses OAuth, and the shape is set by the specification, so every client and server can work together. From our server's side, it goes like this:

1. **The assistant calls `/mcp` with no token.** We answer **401**, with a header pointing at our metadata:

   ```text
   HTTP/1.1 401 Unauthorized
   WWW-Authenticate: Bearer resource_metadata="https://api.mamaput.example/.well-known/oauth-protected-resource/mcp"
   ```

2. **The client reads our protected resource metadata**, which names the authorization server:

   ```json
   {
     "resource": "https://api.mamaput.example/mcp",
     "authorization_servers": ["https://auth.mamaput.example"],
     "scopes_supported": ["orders:read", "orders:write"],
     "bearer_methods_supported": ["header"]
   }
   ```

3. **The client sends Bayo to the authorization server's login page**, in his browser. He logs in to Mama Put (on Mama Put's page, never the assistant's) and sees: "*Bayo's Assistant* wants to: see your orders, place orders for you." He approves.
4. **The client gets an access token**, with the **audience** set to our MCP server's address, `https://api.mamaput.example/mcp`. (It asked for that by sending a `resource` parameter during the login. That's part of the spec, so a token can't be taken from one MCP server and used at another.)
5. **Every call to `/mcp` now carries `Authorization: Bearer <token>`**, and we check it.

Steps 2 to 4 are the client's and the authorization server's job. Ours is to publish the metadata, answer 401 correctly, and **check every token properly**.

The metadata's address follows the standard for it (RFC 9728): for a resource at `/mcp`, it's `/.well-known/oauth-protected-resource/mcp`, the resource's path added on the end. Clients find it from the `WWW-Authenticate` header first, and from that standard address if the header is missing.

**Who runs the authorization server?** It's a big job: login pages, consent screens, registering clients, PKCE, refresh tokens, rotating keys. [[backend/frameworks/net-http/04-who-can-do-what/027-authentication-2|Authentication 2]]' login is not one: it gives tokens to *our own* apps, which we trust; an authorization server gives tokens to *other people's* apps, which we don't. Two sensible choices:

1. **A hosted identity provider** that supports what the MCP spec asks for. Many do now. Our users log in through it, and we link its user ID to our `users` table.
2. **An open-source authorization server** you run yourself (Keycloak is common), with the same linking.

What you should **not** do is write your own OAuth server from scratch for this. The Go SDK has helpers for the client side, and the spec is public, but a homemade authorization server is a lot of security-critical code to own, for a food stall.

Either way, from our MCP server's point of view the token is a **JWT** signed by the authorization server, and we check it with its public keys, which it publishes as a JWKS.

## Seeing the login
<!-- bite: c5e49b9d-0096-42bf-82aa-8c89a7fe8d74 -->

![An assistant POSTs to /mcp with no token and gets 401 pointing at the protected resource metadata, which names the authorization server; Bayo logs in there and approves scopes; the token (audience = this MCP server) is checked for signature, pinned algorithm, issuer, audience, expiry and a known user, and becomes an identity that is always a customer, with scopes on top](../../../images/nh-mcp-login.svg)

## Step 2: checking the token
<!-- bite: e133613e-7fcc-4a14-bd33-82a7e1b3d1e4 -->

`internal/mcpserver/oauth.go`:

```go
package mcpserver

import (
	"context"
	"errors"
	"log/slog"
	"net/http"
	"strconv"
	"strings"
	"time"

	"github.com/golang-jwt/jwt/v5"
	sdkauth "github.com/modelcontextprotocol/go-sdk/auth"

	"mamaput/internal/auth"
)

// Users finds our user for the authorization server's ID for them ("sub").
type Users interface {
	FindByExternalSubject(ctx context.Context, sub string) (auth.User, error)
}

// Keys gives golang-jwt the authorization server's public key for a token.
type Keys interface {
	KeyfuncCtx(ctx context.Context) jwt.Keyfunc
}

// TokenCheck checks access tokens issued for the MCP server by our authorization server.
type TokenCheck struct {
	Keys     Keys
	Issuer   string // https://auth.mamaput.example
	Resource string // https://api.mamaput.example/mcp: tokens must be issued for exactly this
	Users    Users
	Now      func() time.Time
	Log      *slog.Logger
}

type accessClaims struct {
	Scope    string `json:"scope"`
	ClientID string `json:"client_id"`
	jwt.RegisteredClaims
}

var errCantCheck = errors.New("can't check the token right now")

// Verify is an auth.TokenVerifier for the MCP SDK's RequireBearerToken.
func (c *TokenCheck) Verify(ctx context.Context, token string, _ *http.Request) (*sdkauth.TokenInfo, error) {
	var claims accessClaims
	_, err := jwt.ParseWithClaims(token, &claims, c.Keys.KeyfuncCtx(ctx),
		jwt.WithValidMethods([]string{"ES256", "RS256"}),
		jwt.WithIssuer(c.Issuer),
		jwt.WithAudience(c.Resource),
		jwt.WithExpirationRequired(),
		jwt.WithTimeFunc(c.Now),
		jwt.WithLeeway(30*time.Second),
	)
	if err != nil {
		return nil, sdkauth.ErrInvalidToken // never say which check failed
	}

	u, err := c.Users.FindByExternalSubject(ctx, claims.Subject)
	if errors.Is(err, auth.ErrUserNotFound) {
		return nil, sdkauth.ErrInvalidToken // a good token for an account we don't have
	}
	if err != nil {
		c.Log.ErrorContext(ctx, "mcp token: user lookup failed", "error", err)
		return nil, errCantCheck // the SDK sends this text with a 500: keep it plain
	}

	return &sdkauth.TokenInfo{
		Scopes:     strings.Fields(claims.Scope),
		Expiration: claims.ExpiresAt.Time,
		UserID:     strconv.FormatInt(u.ID, 10),
		Extra:      map[string]any{"client": claims.ClientID},
	}, nil
}
```

It's [[backend/frameworks/net-http/04-who-can-do-what/027-authentication-2|Authentication 2]]' token check again, with every option pinned, and each one stops a real attack:

1. **The signature, against the authorization server's keys.** Anyone can write a JWT; only the authorization server can sign one. `Keys` is keyfunc's key set; `KeyfuncCtx(ctx)` gives golang-jwt a function that picks the right public key by the token's `kid` (key ID) header. keyfunc downloads the JWKS once, keeps it, and fetches again when a token names a key it hasn't seen, so the authorization server can rotate keys without us restarting.
2. **`WithValidMethods`**: only the algorithms we expect. Never let the token choose its own algorithm ([[backend/frameworks/net-http/04-who-can-do-what/027-authentication-2|Authentication 2]]' `alg: none` attack).
3. **`WithIssuer`**: the token came from *our* authorization server, not another one that happens to use JWTs.
4. **`WithAudience(c.Resource)`**: the token was issued **for this MCP server**. This is the check most often forgotten. Without it, a token Bayo gave some other app, from the same authorization server, would work here too.
5. **`WithExpirationRequired`**: a token with no expiry is refused, not trusted forever. `WithTimeFunc` uses our clock, so tests can move time; `WithLeeway` allows 30 seconds of difference between the two servers' clocks.
6. **The user still exists.** A valid token for an account we've deleted must not work.

Notice the two different failures. Anything wrong with the token itself returns **`sdkauth.ErrInvalidToken`**, and nothing more specific. The SDK's middleware writes our error's text into the response, so "audience mismatch" or "expired at 12:41" would be telling an attacker which check to work on. The SDK also decides the status from the error: `ErrInvalidToken` (or an error wrapping it) is 401; anything else is 500. That's why a database failure is a different, plain error: it really is our problem, and it's logged first.

`FindByExternalSubject` looks up the user by the authorization server's ID for them (`sub`), stored in a new column. `migrations/014_mcp.sql`:

```sql
ALTER TABLE users ADD COLUMN external_subject text UNIQUE;

ALTER TABLE orders
  ADD COLUMN placed_via text NOT NULL DEFAULT 'app' CHECK (placed_via IN ('app', 'graphql', 'mcp')),
  ADD COLUMN placed_by_client text;
```

The link is made when the person first logs in through the authorization server. If you link by email instead, only do it when the authorization server says the email is **verified**; otherwise anyone who signs up there with Bayo's email address becomes Bayo here. (`placed_via` is for step 6.)

## Step 2: from token to identity
<!-- bite: a4d616d8-b4c7-4b80-8623-5f8be43c88b1 -->

The SDK's middleware puts what `Verify` returned into the request's context. One small middleware of ours turns it into the `auth.Identity` that every service has taken since [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-1|Authorization 1]]:

```go
// Grant is what this assistant was allowed to do, for this person.
type Grant struct {
	ClientID string
	Scopes   []string
}

type grantKey struct{}

func grantFrom(ctx context.Context) (Grant, bool) {
	g, ok := ctx.Value(grantKey{}).(Grant)
	return g, ok
}

// ActAsCustomer turns a checked token into the identity every service already understands.
// Whatever the person's role, an assistant only ever acts as a customer.
func ActAsCustomer(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		info := sdkauth.TokenInfoFromContext(r.Context())
		if info == nil {
			http.Error(w, "no token", http.StatusUnauthorized) // RequireBearerToken must run first
			return
		}
		id, err := strconv.ParseInt(info.UserID, 10, 64)
		if err != nil {
			http.Error(w, "no token", http.StatusUnauthorized)
			return
		}
		client, _ := info.Extra["client"].(string)
		ctx := auth.WithIdentity(r.Context(), auth.Identity{UserID: id, Role: auth.RoleCustomer})
		ctx = context.WithValue(ctx, grantKey{}, Grant{ClientID: client, Scopes: info.Scopes})
		next.ServeHTTP(w, r.WithContext(ctx))
	})
}
```

**The role is always `customer`.** Even if a staff member connects an assistant, MCP tools act only as a customer. There are no kitchen or admin tools here at all, and if one were added by mistake, [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-1|Authorization 1]]' policy would still refuse it. An AI with staff powers is a blast radius we don't need. (The test signs a token for a user who is staff, and checks the services saw `customer`.)

[[backend/frameworks/net-http/06-other-ways-to-talk/058-mcp-server-2|Building an MCP Server 2]] checked that values our middleware puts in the request context reach the tool handlers' `ctx`. So the tools can call `auth.Current(ctx)`, exactly as REST handlers do.

## Step 2: `/mcp` gets a chain of its own
<!-- bite: 3300ab83-0fd8-4e77-8758-8fdd0870fabf -->

In [[backend/frameworks/net-http/06-other-ways-to-talk/058-mcp-server-2|Building an MCP Server 2]], `/mcp` sat on the `api` mux, inside the full chain. That chain ends with [[backend/frameworks/net-http/04-who-can-do-what/028-authentication-3|Authentication 3]]' `Authenticate`, which reads Bearer tokens **as our own app tokens**. An MCP token, signed by the authorization server, would fail that check, and every MCP call would get a 401 before reaching our code.

So `/mcp` moves to the root mux with a chain of its own, the way [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2]] gave `/webhooks/` its own. In `app.New`:

```go
mcpHandler := httpx.Chain(mcpserver.Handler(d.MCP),
	httpx.RequestID, httpx.LogRequests(d.Logger), httpx.RecoverPanic, httpx.SecurityHeaders,
	httpx.RateLimit(d.GeneralLimit, d.ClientIP),
	sdkauth.RequireBearerToken(d.MCPTokens.Verify, &sdkauth.RequireBearerTokenOptions{
		ResourceMetadataURL: d.PublicURL + "/.well-known/oauth-protected-resource/mcp",
	}),
	mcpserver.ActAsCustomer,
	mcpserver.PerUser(d.MCPUserLimit),
)
root.Handle("/mcp", mcpHandler)

root.Handle("GET /.well-known/oauth-protected-resource/mcp",
	sdkauth.ProtectedResourceMetadataHandler(&oauthex.ProtectedResourceMetadata{
		Resource:               d.PublicURL + "/mcp",
		AuthorizationServers:   []string{d.AuthIssuer},
		ScopesSupported:        []string{"orders:read", "orders:write"},
		BearerMethodsSupported: []string{"header"},
	}))
```

1. **Request IDs, logs, panic recovery, security headers and the per-address limit** stay: every request deserves them.
2. **`RequireBearerToken`** is the SDK's middleware. It reads the `Authorization` header, calls our `Verify`, and on failure answers 401 with the `WWW-Authenticate` header from step 1, built from `ResourceMetadataURL`. We leave its `Scopes` option empty: it would require the same scopes for every tool, and ours differ per tool (step 3).
3. **`ActAsCustomer`**, then **`PerUser`** (step 6), which needs to know who's calling, so it comes after.
4. **`ProtectedResourceMetadataHandler`** serves the JSON from step 1. It's public on purpose (it holds no secrets), and the SDK adds the CORS header that lets browser-based clients read it.

Now the whole MCP server needs a login, menu tools included. That's simpler, and it means every call has a person to rate-limit. If you also want a menu anyone's assistant can browse without logging in, serve [[backend/frameworks/net-http/06-other-ways-to-talk/057-mcp-server-1|Building an MCP Server 1]]' read-only server at a second URL, `/mcp/public`, with no token check.

**One rule the MCP spec states outright: never pass this token on.** If a tool needs to call another API (the notifications service in [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3]], say), it uses *our* credentials for that service ([[backend/frameworks/net-http/07-more-than-one-service/070-calling-services-safely-3|Calling Other Services Safely 3]]), never Bayo's MCP token. A token passed along lets every service it reaches act as Bayo anywhere the token works, and its audience check stops meaning anything.

## Step 3: scopes and the same permissions
<!-- bite: 08371a50-f24e-47c7-87ec-507f03d7ed7a -->

Bayo approved some scopes. The assistant's tools must respect them, **and** Bayo's own permissions from [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-1|Authorization 1]] still apply. Both must say yes. In `internal/mcpserver/orders.go`:

```go
const (
	scopeOrdersRead  = "orders:read"
	scopeOrdersWrite = "orders:write"
	maxAIPlates      = 5 // lower than the app's 20
)

// actor is who the assistant acts for, and what it was allowed to do.
func actor(ctx context.Context, scope string) (auth.Identity, Grant, error) {
	who, err := auth.Current(ctx)
	if err != nil {
		return auth.Identity{}, Grant{}, errors.New("Please connect this assistant to a Mama Put account first.")
	}
	g, _ := grantFrom(ctx)
	if !slices.Contains(g.Scopes, scope) {
		return auth.Identity{}, Grant{}, fmt.Errorf(
			"This assistant wasn't given the %q permission on Mama Put. Ask the person to reconnect it with that permission.", scope)
	}
	return who, g, nil
}
```

Then each tool starts with its scope, and passes the actor to the service exactly as REST does:

```go
mcp.AddTool(s, &mcp.Tool{
	Name:  "my_orders",
	Title: "My Mama Put orders",
	Description: "Lists the logged-in person's own recent Mama Put orders, newest first, " +
		"with status and whether each is paid.",
	Annotations: readsOrders,
}, func(ctx context.Context, _ *mcp.CallToolRequest, in MyOrdersInput) (*mcp.CallToolResult, MyOrdersOutput, error) {
	who, _, err := actor(ctx, scopeOrdersRead)
	if err != nil {
		return nil, MyOrdersOutput{}, err
	}
	limit := in.Limit
	if limit == 0 {
		limit = 5
	}
	limit = max(1, min(limit, 10))
	list, err := d.Orders.List(ctx, who, orders.ListQuery{Limit: limit})
	if err != nil {
		return nil, MyOrdersOutput{}, toolError(ctx, d.Log, err, "")
	}
	list = list[:min(len(list), limit)] // the store fetches one extra, for paging
	out := MyOrdersOutput{Orders: make([]OrderSummary, 0, len(list))}
	for _, o := range list {
		out.Orders = append(out.Orders, presentOrder(o, d.DishNames(ctx, o.DishID)))
	}
	return nil, out, nil
})
```

`d.Orders.List(ctx, who, ...)` is the same service call as REST's `GET /v2/orders`. [[backend/frameworks/net-http/04-who-can-do-what/030-authorization-2|Authorization 2]] made it scope a customer's list to their own orders inside the service, so it can only ever return Bayo's, whatever the tool asks for. The tool doesn't enforce that; it *can't* get it wrong.

The result is shaped for the model, like [[backend/frameworks/net-http/06-other-ways-to-talk/057-mcp-server-1|Building an MCP Server 1]]' dishes: the dish's name rather than its ID, the total in naira, `paid` as a plain yes or no, and the time in Lagos, because "12:40" is what Bayo will understand, not `11:40Z`:

```json
{"orders":[{"dish":"Jollof rice","id":3,"paid":false,"placed":"2026-11-23 12:40","quantity":2,"status":"ready","total":"₦3,000"}]}
```

## Seeing the two locks
<!-- bite: 00383bc1-b372-43b2-b0a5-469fedc2b203 -->

![Role and scope: a staff member's token still acts as a customer, and a read-only grant (orders:read) may list orders but is refused prepare_order; a scope can only narrow what the role allows, both locks must open](../../../images/nh-scope-role.svg)

Why scopes on top of roles? Because Bayo might connect two assistants: one he trusts to place orders, and one that should only read. Same Bayo, same role, different scopes. **The role says what Bayo can do. The scope says what Bayo let this assistant do.** And a scope can only narrow: no scope gives the assistant more than Bayo has.

## The Go in this lesson
<!-- bite: 6ad1c086-edf4-4811-892e-a0e3805dc04d -->

1. **`jwt.ParseWithClaims` with a `jwt.Keyfunc` from keyfunc**: the same pinned golang-jwt options as Authentication 2, with the key chosen per token from a downloaded JWKS instead of one shared secret. `KeyfuncCtx(ctx)` gives the parser a function that picks the key by the token's `kid` header, and fetches again when an unseen key appears, so key rotation needs no restart.
2. **An embedded struct of claims, `accessClaims{Scope, ClientID, jwt.RegisteredClaims}`**: our own claims plus the standard ones (`sub`, `iss`, `aud`, `exp`), all decoded from one JSON object.
3. **A method value as a function, `d.MCPTokens.Verify`**: passes `Verify`, already bound to its `*TokenCheck`, wherever a `TokenVerifier` function is wanted.
4. **Sentinel errors that decide a status**: returning `sdkauth.ErrInvalidToken` makes the SDK answer 401; any other error, 500. The error's identity matters, not its words — and its text goes in the response, so it stays plain.
5. **`strings.Fields(claims.Scope)`**: splits `"orders:read orders:write"` on spaces, ignoring extra ones.
6. **`slices.Contains(g.Scopes, scope)`**: is this string in the slice — from the standard library's `slices` package (Go 1.21). Every tool starts by asking it.

## Your project so far
<!-- bite: 452c131d-16cd-418b-943f-782c0d5a9279 -->

```text
mama-put/
├── go.mod                         ← github.com/MicahParks/keyfunc/v3
├── migrations/
│   └── 014_mcp.sql                ← NEW: users.external_subject; orders.placed_via, placed_by_client
├── cmd/
│   └── api/main.go                ← TokenCheck (JWKS from AUTH_JWKS_URL)
└── internal/
    ├── app/
    │   └── app.go                 ← "/mcp" moves to the root mux with its own chain; protected resource metadata
    ├── auth/
    │   └── postgres.go            ← FindByExternalSubject
    └── mcpserver/
        ├── oauth.go               ← NEW: TokenCheck.Verify, Grant, ActAsCustomer
        └── orders.go              ← NEW: actor (scopes) and my_orders; prepare/place come in Part 2
```

Only the new and changed files are shown. `PerUser`, the quotes and the caps come in Parts 2–3, and the end-to-end test with them.

## Common mistakes
<!-- bite: fe738627-d8a1-4a46-8ac7-ab4aae27608c -->

1. **Writing your own authorization server.** Use a hosted or established one; your job is to check its tokens, and that job is quite enough.
2. **Forgetting the audience check.** Any token from the same authorization server, meant for any app, works on your server. Pin `aud` to this MCP server.
3. **Saying why a token failed.** The SDK writes your error's text in the response. Return `ErrInvalidToken`, nothing more specific, for every token problem.
4. **Leaving `/mcp` behind your own app's `Authenticate`.** Its tokens come from another issuer and fail that check. Give `/mcp` its own chain.
5. **Giving the assistant the person's full role.** Staff and admins act as customers through MCP. No staff tools at all.
6. **Scopes instead of permissions.** Both must say yes: the scope for the app, Authorization 1's policy for the person.

## Check your understanding
<!-- bite: 59c6201d-8f8c-4073-875c-c645fdffd3c2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b33e1131-dc7e-4ce8-ae9f-0b98aa87177b" -->
   Bayo gave a "Recipes" app a token from the same authorization server. Which check stops that token from working on our MCP server?

   - [ ] The signature check: the Recipes app's token is signed with a different key
   - [x] The audience check: its `aud` names the Recipes app, not `https://api.mamaput.example/mcp`
   - [ ] The scope check: it carries no `orders:write` scope
   - [ ] The expiry check: tokens for other apps expire sooner

   <details><summary>Answer</summary>

   The audience check, `jwt.WithAudience(c.Resource)`. Same issuer, valid signature, unexpired — and still refused, because it was issued *for another server*. Without this check, any token Bayo ever gave any app from that authorization server would work here.

   </details>

2. <!-- q: open id="d4086465-1eae-43e4-a4f2-d492cec3928c" -->
   Why does `Verify` return `ErrInvalidToken` for every token problem, but a different plain error when the database lookup fails?

   <details><summary>Answer</summary>

   The SDK puts the error's text in the response and picks the status from the error's identity. One plain `ErrInvalidToken` gives 401 and tells an attacker nothing about which check failed — signature, audience, expiry or unknown user all look identical. A database failure isn't the token's fault, so it gets a plain 500 (logged in full for us): the caller can retry, and no check was worked on.

   </details>

3. <!-- q: open id="3aa40767-cf53-4fa7-b421-f4a6679453a0" -->
   A cook connects their assistant to Mama Put. What can it do, and why?

   <details><summary>Answer</summary>

   Only what a customer can do, for their own account: `ActAsCustomer` always sets the role to `customer`, and there are no staff tools. Even if one were added by mistake, Authorization 1's policy would refuse it, because the identity the services receive is a customer's. An AI with staff powers is a blast radius we don't need.

   </details>

4. <!-- q: open id="f7bc703d-43e1-4014-a895-0c3e522c6ab0" -->
   Bayo's assistant calls `/mcp` with no token, having never connected before. Walk through what happens until its calls carry a token — and say which parts are not our server's job.

   <details><summary>Answer</summary>

   We answer 401 with `WWW-Authenticate: Bearer resource_metadata=".../.well-known/oauth-protected-resource/mcp"`. The client reads that metadata (served by the SDK's handler on the root mux), learns the authorization server's address, and sends Bayo to *its* login page — never the assistant's. Bayo logs in and approves the scopes (`orders:read`, `orders:write`); the client gets an access token whose audience is our `/mcp` address, and sends it on every call from then on. Steps on the authorization server's side — the login page, consent, PKCE, refresh tokens — are its job, not ours. Ours is the metadata, the 401, and checking every token properly.

   </details>

5. <!-- q: mcq id="466507f5-6136-4c5f-808a-ff39416cdaa1" -->
   Bayo (a customer) connects two assistants: one with only `orders:read`, one with `orders:read` and `orders:write`. Same person, same role. What differs?

   - [ ] Nothing: the role is what matters, and both assistants act as Bayo
   - [x] The first can list Bayo's orders but is refused `prepare_order`; the second may order. The role says what Bayo can do, the scope what Bayo let *this* assistant do
   - [ ] The first gets a different user ID, so it sees no orders at all
   - [ ] The second can also act as staff, because `orders:write` widens the role

   <details><summary>Answer</summary>

   The second option. A scope can only narrow: no scope gives the assistant more than Bayo has, and `orders:read` alone stops it at the `actor()` check before any service runs. That is why scopes sit on top of roles instead of replacing them.

   </details>

## Practice
<!-- bite: ef58638c-e187-4fde-8455-2513186eedf3 -->

1. Write `FindByExternalSubject` in the auth Postgres store, and the link step: when a token's `sub` isn't known yet but its `email` is verified (`email_verified: true`) and matches a user, set `external_subject` once. (Linking on an unverified email would let anyone who signs up with Bayo's address become Bayo.)
2. Curl the metadata endpoint and check the JSON names the authorization server and both scopes. Then POST `/mcp` with no token and read the `WWW-Authenticate` header.
3. Table-test `Verify` with tokens signed by a key made in the test: wrong audience, expired, unknown user and `alg: none` all come back as the same plain `ErrInvalidToken`; a staff user's valid token produces a `customer` identity in the request context.
4. Test `actor()`: a read-only grant asking for `orders:write` is refused naming the missing scope; a grant with the scope passes and hands the same identity REST's handlers use.
5. Confirm the old door is really closed: with `/mcp` on its own chain, a token from our own app login (Authentication 2's issuer) gets 401 at `/mcp`, and an MCP token gets 401 at `/v2/orders`.

**Done when** no token gets 401 with `resource_metadata`; wrong-audience, expired and unknown-user tokens all get the identical plain 401; a staff user's assistant acts as a customer; a read-only assistant can `my_orders` and cannot pass the write-scope gate; and `make test` passes.

## Before moving on
<!-- bite: 5cee0b7e-1aae-4598-922d-f33f00d75665 -->

The assistant can now log in as a person, properly: Bayo approves scopes on the authorization server's own page, we check his token to the last claim against its published keys, and every tool runs as Bayo-the-customer with only the scopes he granted this assistant. It can read his orders. It cannot yet spend his money — and making sure it never does so on a guess is the next lesson.

**Next:** [[backend/frameworks/net-http/06-other-ways-to-talk/060-mcp-in-production-2|MCP in Production 2: No Spending on a Guess]]. A quote shown to the person, taken once, confirmed outside the model where the host can — and a payment the AI can never make.

## Related
<!-- bite: dc092cd0-9eaf-4e34-8a89-b79765c1afd2 -->

- [[backend/frameworks/net-http/06-other-ways-to-talk/058-mcp-server-2|Previous: Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]
- [[backend/frameworks/net-http/06-other-ways-to-talk/060-mcp-in-production-2|Next: MCP in Production 2: No Spending on a Guess]]
- [[backend/frameworks/express/06-other-ways-to-talk/058-mcp-in-production-1|The same lesson in Express]] — jose's remote JWKS, and the same customer-only actor
- [[backend/frameworks/net-http/04-who-can-do-what/027-authentication-2|Authentication 2]] — golang-jwt with every option pinned
- [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-1|Authorization 1]] — the policy that still applies under every scope
- [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]] — the checkout link the assistant will hand over instead of paying

## About this lesson
<!-- bite: d5d7ed87-26d7-4a9f-988e-2b65d1c3b16c -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, pictures, tagged quiz) without running the code again. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 59, part 1 of 3 on MCP in production, in [[backend/frameworks/net-http/index|net/http]]. Covers the MCP OAuth flow and protected resource metadata at its RFC 9728 address, why not to write your own authorization server, checking access tokens against a JWKS with pinned algorithm, issuer, audience and expiry, the SDK's `RequireBearerToken` and how its errors become statuses, turning a token into the services' own identity as a customer only, a separate middleware chain for `/mcp`, and scopes on top of the policy. Written for Go 1.24 or later, the official MCP Go SDK v1, golang-jwt v5 and keyfunc v3.
- **History:** split from the old lesson *MCP in Production* on 2026-12-10 without re-checking; brought to the standard on 2026-12-12. Its spending, injection and limits questions live in [[backend/frameworks/net-http/06-other-ways-to-talk/060-mcp-in-production-2|MCP in Production 2: No Spending on a Guess]] and [[backend/frameworks/net-http/06-other-ways-to-talk/061-mcp-in-production-3|MCP in Production 3: Prompt Injection, Limits and an Audit Trail]] now.
