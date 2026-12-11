---
id: 6f0a9076-b808-4e57-b388-aedbf62a88b0
---

# Calling Other Services Safely 3: Who's Calling?

Anything that can reach port 50051 can call `GetContact` right now and read any customer's email and phone number. "It's on the internal network" is the only lock — one compromised container, one misconfigured firewall, one curious engineer, and every customer's contact details walk out. How does the API know *which service* is calling, and what it's allowed to do?

## Before you start
<!-- bite: 5891af25-fd2c-447d-990e-fb259ef09fe9 -->

You should have:

1. [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2]]' deadlines, retries and breaker on every call.
2. [[backend/frameworks/net-http/04-who-can-do-what/026-authentication-2|Authentication 2]]' golang-jwt with every option pinned, and [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|Authorization 1]]' default-deny policy — this lesson is both, for programs instead of people.
3. `openssl` on your machine (Linux and macOS ship it; on Windows it comes with Git for Windows). Check with `openssl version`. The key pair is generated in step 6's Keys.

After this lesson you will be able to:

1. Sign short-lived ES256 service tokens in notifications and attach them to every gRPC call with `PerRPCCredentials`.
2. Check them in the API with a default-deny rules table — issuer picks the key, everything else is verified — and prove every method has a rule.
3. Turn on TLS so tokens and contact details don't travel in plain text, and apply the same habits to plain HTTP calls.

## What service identity is
<!-- bite: 4a0e01a2-8f2c-40b6-abbb-7108ba275f60 -->

**Service identity is proof of *which service* is calling, as opposed to which user.** Two common approaches, and production systems often use both: **mutual TLS**, where each service presents a certificate and the connection itself proves both ends; and **signed service tokens**, where each service signs a short-lived JWT with its own private key saying who it is and what it may do, and the receiver checks it with that service's public key. We do tokens — they need nothing new to run, and they carry *permissions*, not just identity — then turn on TLS for encryption.

This is part 3 of 3.

## Step 6: who's calling?
<!-- bite: d1dfc129-bdf3-424e-a025-580a26d6d248 -->

Now the open door from [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4]]. `GetContact` returns personal data, and right now it trusts anyone who can reach port 50051. "It's on the internal network" isn't enough: one compromised container, one misconfigured firewall, one curious engineer, and every customer's contact details walk out.

The API needs to know **which service** is calling and **what it's allowed to do**. The same idea as users ([[backend/frameworks/net-http/04-who-can-do-what/026-authentication-2|Authentication 2]] and [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|Authorization 1]]), for programs.

There are two common approaches, and production systems often use both:

1. **Mutual TLS (mTLS).** Each service has its own certificate. Both sides check the other's certificate when connecting, so the connection is encrypted *and* each side knows who the other is. Strong, but managing certificates is real work; service meshes like Istio and Linkerd exist largely to do it for you.
2. **Signed service tokens.** Each service has its own private key. With each call, it sends a short-lived JWT, signed with that key, saying who it is and what it may do. The receiver checks the signature with that service's **public** key.

We'll do tokens, because they need nothing new to run and they carry *permissions*, not just identity. Then we'll turn on TLS for encryption.

### Notifications signs

`internal/servicetoken/servicetoken.go` (a shared package like `resilience`: it knows nothing about Mama Put, so add both to [[backend/frameworks/net-http/07-more-than-one-service/061-splitting-out-a-microservice-1|Splitting Out a Microservice 1]]' boundary allow-list, beside `resilience`):

```go
// Package servicetoken proves which of our services is calling, with short-lived signed tokens.
package servicetoken

import (
	"context"
	"crypto/ecdsa"
	"fmt"
	"strings"
	"sync"
	"time"

	"github.com/golang-jwt/jwt/v5"
)

const Audience = "mama-put-api"

type Claims struct {
	Scope string `json:"scope"`
	jwt.RegisteredClaims
}

// Signer makes tokens for one service, and keeps each for most of its life.
// It is a gRPC credentials.PerRPCCredentials: grpc.WithPerRPCCredentials(signer).
type Signer struct {
	Service string // "notifications"
	Key     *ecdsa.PrivateKey
	Scopes  []string
	Secure  bool // true in production: refuse to send tokens over a connection without TLS
	Now     func() time.Time

	mu      sync.Mutex
	token   string
	expires time.Time
}

const lifetime = 2 * time.Minute

func (s *Signer) Token() (string, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	now := s.Now()
	if s.token != "" && now.Before(s.expires.Add(-30*time.Second)) {
		return s.token, nil
	}
	exp := now.Add(lifetime)
	t := jwt.NewWithClaims(jwt.SigningMethodES256, Claims{
		Scope: strings.Join(s.Scopes, " "),
		RegisteredClaims: jwt.RegisteredClaims{
			Issuer:    s.Service,
			Audience:  jwt.ClaimStrings{Audience},
			IssuedAt:  jwt.NewNumericDate(now),
			ExpiresAt: jwt.NewNumericDate(exp),
		},
	})
	signed, err := t.SignedString(s.Key)
	if err != nil {
		return "", fmt.Errorf("sign service token: %w", err)
	}
	s.token, s.expires = signed, exp
	return signed, nil
}

func (s *Signer) GetRequestMetadata(ctx context.Context, _ ...string) (map[string]string, error) {
	tok, err := s.Token()
	if err != nil {
		return nil, err
	}
	return map[string]string{"authorization": "Bearer " + tok}, nil
}

func (s *Signer) RequireTransportSecurity() bool { return s.Secure }
```

1. **`GetRequestMetadata` and `RequireTransportSecurity`** are the two methods of grpc-go's `credentials.PerRPCCredentials` interface. Having both makes `*Signer` one, so in `cmd/notifications/main.go`, one option adds a token to **every** call on the connection: `grpc.NewClient(addr, grpc.WithTransportCredentials(...), grpc.WithPerRPCCredentials(signer))`. No call can forget it.
2. **Tokens last 2 minutes**, and `Token` reuses one until 30 seconds before it expires: signing is cheap, but not free, and nobody needs a fresh token per call. The mutex makes that safe from many goroutines.
3. **`Secure: true` in production** makes grpc-go **refuse** to send the token over a connection without TLS. I tried it: `grpc.NewClient` fails with "the credentials require transport level security". A token sent in plain text on a shared network can be copied and reused for its two minutes.
4. **`Issuer` is the service's name**; `Audience` is the API. `Scopes` are what notifications needs: `customers:read-contact` and `menu:read`.

### The API checks

`internal/servicetoken/check.go`:

```go
// Caller is the service making this call, as proved by its token.
type Caller struct {
	Service string
	Scopes  []string
}

type callerKey struct{}

func CallerFrom(ctx context.Context) (Caller, bool) {
	c, ok := ctx.Value(callerKey{}).(Caller)
	return c, ok
}

// Check verifies service tokens on the API's gRPC server.
type Check struct {
	Keys  map[string]*ecdsa.PublicKey // each calling service's PUBLIC key, by name
	Rules map[string]string           // full method → the scope it needs; "" means no token needed
	Now   func() time.Time
}

var (
	errNoToken = status.Error(codes.Unauthenticated, "a service token is required")
	errBad     = status.Error(codes.Unauthenticated, "the service token is not valid")
	errScope   = status.Error(codes.PermissionDenied, "this service may not call this method")
)

func (c *Check) authorize(ctx context.Context, method string) (context.Context, error) {
	scope, ok := c.Rules[method]
	if !ok {
		return nil, errScope // a method with no rule: refused (Authorization 1's default deny)
	}
	if scope == "" {
		return ctx, nil // health checks
	}
	md, _ := metadata.FromIncomingContext(ctx)
	vals := md.Get("authorization")
	if len(vals) != 1 || !strings.HasPrefix(vals[0], "Bearer ") {
		return nil, errNoToken
	}
	var claims Claims
	_, err := jwt.ParseWithClaims(strings.TrimPrefix(vals[0], "Bearer "), &claims,
		func(t *jwt.Token) (any, error) {
			iss, _ := t.Claims.GetIssuer() // not trusted yet: it only picks which key to check with
			key, ok := c.Keys[iss]
			if !ok {
				return nil, errBad
			}
			return key, nil
		},
		jwt.WithValidMethods([]string{"ES256"}),
		jwt.WithAudience(Audience),
		jwt.WithExpirationRequired(),
		jwt.WithIssuedAt(),
		jwt.WithTimeFunc(c.Now),
		jwt.WithLeeway(10*time.Second),
	)
	if err != nil {
		return nil, errBad
	}
	scopes := strings.Fields(claims.Scope)
	if !slices.Contains(scopes, scope) {
		return nil, errScope
	}
	return context.WithValue(ctx, callerKey{}, Caller{Service: claims.Issuer, Scopes: scopes}), nil
}

func (c *Check) Unary() grpc.UnaryServerInterceptor {
	return func(ctx context.Context, req any, info *grpc.UnaryServerInfo, handler grpc.UnaryHandler) (any, error) {
		ctx, err := c.authorize(ctx, info.FullMethod)
		if err != nil {
			return nil, err
		}
		return handler(ctx, req)
	}
}

type wrappedStream struct {
	grpc.ServerStream
	ctx context.Context
}

func (w wrappedStream) Context() context.Context { return w.ctx }

func (c *Check) Stream() grpc.StreamServerInterceptor {
	return func(srv any, ss grpc.ServerStream, info *grpc.StreamServerInfo, handler grpc.StreamHandler) error {
		ctx, err := c.authorize(ss.Context(), info.FullMethod)
		if err != nil {
			return err
		}
		return handler(srv, wrappedStream{ServerStream: ss, ctx: ctx})
	}
}
```

And in `grpcapi.NewServer`, first in both chains, so an unauthorized call never reaches anything else:

```go
check := &servicetoken.Check{Keys: serviceKeys, Now: time.Now, Rules: map[string]string{
	"/mamaput.customers.v1.CustomersService/GetContact": "customers:read-contact",
	"/mamaput.menu.v1.MenuService/GetDish":              "menu:read",
	"/mamaput.menu.v1.MenuService/BatchGetDishes":       "menu:read",
	"/mamaput.menu.v1.MenuService/WatchPortions":        "menu:read",
	"/grpc.health.v1.Health/Check":                      "",
	"/grpc.health.v1.Health/List":                       "",
	"/grpc.health.v1.Health/Watch":                      "",
}}
srv := grpc.NewServer(
	grpc.ChainUnaryInterceptor(check.Unary(), Log(log), Errors(log), Recover(log)),
	grpc.ChainStreamInterceptor(check.Stream(), StreamErrors(log)),
	grpc.MaxRecvMsgSize(1<<20),
)
```

What this gives us:

1. **Only services we know** (whose public key is in the API's config) can call at all.
2. **Each service only does what it's allowed.** Notifications has `customers:read-contact` and `menu:read`. A future reporting service might get `menu:read` only, and asking for a contact gives `PERMISSION_DENIED`.
3. **A method with no rule is refused.** [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|Authorization 1]]' default deny, again. Add an RPC to a `.proto` and forget its rule, and it's closed, not open.
4. **Tokens are short-lived**, so a stolen token is useless in minutes.
5. **The private key never leaves its service.** The API holds only public keys, which can't sign anything. If the API were broken into, the attacker still couldn't pretend to be notifications.
6. **Audience again** ([[backend/frameworks/net-http/04-who-can-do-what/026-authentication-2|Authentication 2]] and [[backend/frameworks/net-http/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1]]): a token for `mama-put-api` can't be replayed at some other service.
7. **The caller reaches the handler.** `servicetoken.CallerFrom(ctx)` tells `CustomersServer.GetContact` who's asking, so it can log "notifications read customer 7's contact": exactly the record you want when someone asks who has seen their data.

## Seeing a service token checked
<!-- bite: ef8c4fc8-d268-44a6-8341-52cab095b2d8 -->

![Who is calling: notifications signs a 2-minute ES256 token (iss notifications, aud mama-put-api, its scopes) and sends it on every gRPC call; the API picks the key by the untrusted issuer, then everything else is checked: signature, audience, expiry, scope; no rule for a method means refused, and a completeness test over GetServiceInfo keeps the table honest](../../../images/nh-service-token.svg)

Two Go details:

1. **The key function reads the issuer before the token is checked.** golang-jwt decodes the claims first, then calls our function to get the key, then checks the signature with it. Reading `iss` there is safe because it only *chooses* a key; if someone writes `"iss": "notifications"` on a token they signed themselves, the signature check against notifications' real public key fails.
2. **`wrappedStream`** embeds `grpc.ServerStream` and replaces just `Context()`, so a streaming handler sees the caller in its context. Embedding an interface and overriding one method is the usual Go way to wrap anything.

**A completeness test.** `srv.GetServiceInfo()` lists every service and method the gRPC server has registered. Loop over it and check each has a rule:

```go
for name, info := range srv.GetServiceInfo() {
	for _, m := range info.Methods {
		if _, ok := check.Rules["/"+name+"/"+m.Name]; !ok {
			t.Errorf("no rule for /%s/%s", name, m.Name)
		}
	}
}
```

When I first wrote the rules with just `GetDish` and `Health/Check`, this test found four gaps: `BatchGetDishes`, `WatchPortions`, and the health service's `List` and `Watch`. Default deny kept them closed; the test made them visible. It's [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|Authorization 1]]' `TestEveryActionHasARule` for programs.

The tests for the check, all through `bufconn`: no token gives `UNAUTHENTICATED`; a token signed with the wrong key, a token for a service we don't know, and an expired token all give `UNAUTHENTICATED` with the same plain message; a good token with the wrong scope gives `PERMISSION_DENIED`; a method with no rule gives `PERMISSION_DENIED`; the health check works with no token; and a good token reaches the handler, which can see `Caller{Service: "notifications"}`.

### Keys

Generate a key pair once per calling service:

```bash
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out notifications-private.pem
openssl pkey -in notifications-private.pem -pubout -out notifications-public.pem
```

The private file goes into notifications' secrets ([[backend/frameworks/net-http/08-production/087-production-config-and-docker-3|Production Config and Docker 3]]); the public one into the API's config. **Neither goes in git.** Read them in `run` with `jwt.ParseECPrivateKeyFromPEM` and `jwt.ParseECPublicKeyFromPEM`. To change a key: add the new public key to the API under a second name, move notifications to the new private key, then remove the old public key.

### Encrypting the traffic

Tokens prove who's calling, but with `insecure.NewCredentials()` anyone who can watch the internal network can read the token and the contact details as they pass. In production, turn on TLS:

```go
// the API's gRPC server
creds, err := credentials.NewServerTLSFromFile("api-grpc.crt", "api-grpc.key")
srv := grpc.NewServer(grpc.Creds(creds), /* interceptors as above */)

// notifications' client
creds, err := credentials.NewClientTLSFromFile("internal-ca.crt", "api") // "api": the name on the API's certificate
conn, err := grpc.NewClient(addr, grpc.WithTransportCredentials(creds), grpc.WithPerRPCCredentials(signer))
```

With `Secure: true` on the signer, notifications now can't even start without TLS. For **mutual TLS**, the server's `tls.Config` gets `ClientAuth: tls.RequireAndVerifyClientCert` and the client presents a certificate of its own; then the connection itself proves which service is on the other end, and the token adds the permissions. Where certificates come from (an internal certificate authority, or a service mesh that hands them out) is an operations choice. In [[backend/frameworks/net-http/08-production/087-production-config-and-docker-3|Production Config and Docker 3]]' Docker Compose, the services share a private network that nothing outside can reach, and that's a reasonable place to stop for Mama Put.

## Step 7: the same habits for HTTP calls
<!-- bite: 7a6df084-13ae-4708-b03b-f37cf0679e18 -->

Everything above applies to plain HTTP calls too, like [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]]' calls to Paystack:

1. **Deadline**: [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]]' `http.Client{Timeout: 10 * time.Second}` and `NewRequestWithContext` were already there. Because the request carries the context, a customer who closes the app cancels the call to Paystack too.
2. **Retries**: only for safe calls. Paystack's `verify` is a read, so a retry is fine; `initialize` creates a transaction, so a blind retry could create two. [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]] gave each checkout attempt its own reference, so a retried `initialize` is a new attempt, not a double charge, but there's still no reason to make two.
3. **Circuit breaker**: wrap Paystack calls in one, counting 5xx answers and timeouts, not 4xx. When Paystack is down, `StartCheckout` answers 502 at once ("payments are briefly unavailable") instead of making every customer wait 10 seconds for the same failure.
4. **Fallback**: there's no fallback for taking money. Fail fast and say so clearly.
5. **[[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]]' outgoing webhooks** already had backoff with jitter, and a queue in Postgres, so a slow Okada Riders never holds anything up. That was this lesson, early.

## Step 8: testing failure on purpose
<!-- bite: 1681ffa9-7953-451c-9243-5c147956b202 -->

These behaviours only show up when things go wrong, so tests must make things go wrong. Every one of these is a `bufconn` test with a fake server whose answers the test controls (an `atomic.Int32` counting its calls, and a function deciding each answer):

1. **Deadlines**: a fake that waits 1 second; a client with a 100 ms deadline fails in about 100 ms.
2. **Retries**: `UNAVAILABLE` twice then success gives 3 calls and a success; `NOT_FOUND` gives exactly 1 call; with too little time left, no retry.
3. **The breaker**: five `UNAVAILABLE`s open it; the sixth call fails with `ErrOpen` without reaching the fake (its count stays at 5); seven `NOT_FOUND`s leave it closed. For half-open, give the test a breaker with `Timeout: 50 * time.Millisecond`, wait 60 ms, and check one call goes through.
4. **The fallback**: with `GetDish` failing, `order.paid` still produces a receipt, worded without the dish name.
5. **Auth**: the list at the end of step 6, and the completeness test.
6. **The whole chain, by hand**: run both services, pay for an order, and see the receipt. Then pause the API's process (`kill -STOP <pid>`) while you pay for a few more, watch notifications' log show the breaker opening, resume it (`kill -CONT <pid>`), and watch the breaker go half-open, then closed, and the receipts arrive.

## The Go in this lesson
<!-- bite: 9267e271-1414-43ba-b122-177a5b553d7d -->

1. **`credentials.PerRPCCredentials`**: any type with `GetRequestMetadata` and `RequireTransportSecurity`. `grpc.WithPerRPCCredentials(signer)` attaches it to every call on the connection — no call site can forget it.
2. **`metadata.FromIncomingContext(ctx)`**: the gRPC headers of the call being handled; `md.Get("authorization")` returns every value for that key.
3. **A `jwt.Keyfunc` that picks a key by issuer**: the claims are decoded before the key is chosen, so the key can depend on them; the signature check makes that safe. The issuer is never *trusted* — it only chooses which public key to check with.
4. **Embedding an interface to override one method, `wrappedStream{grpc.ServerStream, ctx}`**: every method passes through, except the one you write — here `Context()`, so a streaming handler sees the caller.
5. **`srv.GetServiceInfo()`**: every service and method a gRPC server has registered, for completeness tests.
6. **`atomic.Int32`** in a fake: counts calls from the server's goroutines without a mutex, so the test can check how many reached it.
7. **The HTTP version** (step 7): `http.Client{Timeout: ...}` plus `NewRequestWithContext` — the deadline riding on the request is the same idea as a gRPC context.

## Your project so far
<!-- bite: 1321d3db-881a-4949-8d32-cf13cd02e93d -->

```text
mama-put/
├── go.mod                         ← github.com/sony/gobreaker/v2
├── cmd/
│   ├── api/main.go                ← loads services' public keys (SERVICE_KEYS_DIR); TLS when GRPC_TLS_CERT is set
│   └── notifications/main.go      ← Signer from NOTIFICATIONS_PRIVATE_KEY; one breaker per API client; TLS in production
└── internal/
    ├── resilience/                ← NEW: shared, knows nothing about Mama Put
    │   ├── retry.go               ← Temporary, Retry[T]: backoff, jitter, never past the deadline
    │   └── breaker.go             ← NewBreaker[T]: 5 unwell failures, 15 s open, one trial; Unwell
    ├── servicetoken/              ← NEW: shared
    │   ├── servicetoken.go        ← Signer: ES256, 2-minute tokens reused, PerRPCCredentials, Secure
    │   ├── check.go               ← Check: rules per method (default deny), issuer picks the key, Caller in ctx
    │   └── servicetoken_test.go   ← every token failure, scopes, health, completeness, retries, the breaker
    ├── grpcapi/
    │   ├── server.go              ← check.Unary() and check.Stream() first in the chains; the rules table
    │   └── customers.go           ← logs which service read which customer's contact
    ├── payments/paystack.go       ← a breaker around Paystack calls
    └── notifications/
        ├── customers.go           ← 300 ms deadline, breaker, retries; no fallback
        ├── menu.go                ← DishName: cache, deadline, breaker, retries, "" as the fallback
        └── boundary_test.go       ← resilience and servicetoken added to the allow-list
```

## Common mistakes
<!-- bite: 5792fe99-0ee4-4879-8c3f-0fe70edcfb13 -->

1. **"It's internal, so it's safe."** Check who's calling, with a token or a certificate. One compromised container and every customer's contact details walk out.
2. **Private keys in more than one place.** Each service has its own; others hold only public keys, which can't sign anything.
3. **A method without a rule that's open by default.** Default deny, and a completeness test over `GetServiceInfo` — the test found four gaps the first time it ran.
4. **Trusting the issuer claim.** Reading `iss` to pick a key is safe; believing it is not. Everything else — signature, audience, expiry — is still checked.
5. **Tokens over plain connections in production.** `Secure: true` makes grpc-go refuse, and TLS encrypts the contact details the token was protecting.

## Check your understanding
<!-- bite: c1e1b9e1-c875-4e33-bc5a-b19e738c104c -->

Try each one before you open the answer.

1. <!-- q: open id="1f59512f-5cfc-4a2c-b21f-1b167e1413e8" -->
   Someone writes a token with `"iss": "notifications"` and signs it with their own key. Follow what the API's check does with it.

   <details><summary>Answer</summary>

   golang-jwt decodes the claims, and our key function reads `iss`, finds `notifications`, and returns notifications' real public key. The signature check against that key fails, because the token was signed with a different private key, so the call gets `UNAUTHENTICATED`. Reading the issuer only chose the key; it never trusted it. (An unknown issuer, an expired token and a missing token all get the same plain `UNAUTHENTICATED` — no hints about which check failed.)

   </details>

2. <!-- q: mcq id="8b85b20d-a914-4fde-b6d3-367dff3fce73" -->
   Notifications presents a valid token — but signed with only the `menu:read` scope — and calls `GetContact`. What happens?

   - [ ] It works: any known service may call any method
   - [x] `PERMISSION_DENIED`: "this service may not call this method"
   - [ ] `UNAUTHENTICATED`
   - [ ] It works, but the handler is told the scope is missing

   <details><summary>Answer</summary>

   `PERMISSION_DENIED`. The token is genuinely notifications', so authentication passes; authorisation doesn't — `customers:read-contact` isn't in its scopes. A future reporting service could hold `menu:read` only, and asking for a contact would get exactly this answer.

   </details>

3. <!-- q: open id="7baf3994-7b4a-464a-b208-a4a9bab462a9" -->
   You add a new RPC to the menu service and forget to add its rule. What happens when someone calls it — and how would you find out before production?

   <details><summary>Answer</summary>

   It is refused: a method with no rule gets `PERMISSION_DENIED` (default deny, the same habit as [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|Authorization 1]] for people). The completeness test loops over `srv.GetServiceInfo()` and checks every registered method has a rule — when the rules were first written with just `GetDish` and `Health/Check`, it found four gaps (`BatchGetDishes`, `WatchPortions`, health `List` and `Watch`) and kept the server closed, not open, until they were named.

   </details>

4. <!-- q: mcq id="2d6493c1-182f-4e68-9a49-f5c523ebd2ac" -->
   In production the signer has `Secure: true`, but the API's gRPC port is still plain text. What happens when notifications starts?

   - [x] It refuses to start: grpc-go will not send credentials over a connection without TLS
   - [ ] It sends tokens in plain text with a warning
   - [ ] It works, and only the contact details are exposed
   - [ ] The API rejects every call

   <details><summary>Answer</summary>

   It refuses to start — `grpc.NewClient` fails with "the credentials require transport level security". A token sent in plain text on a shared network can be copied and reused for its two minutes, so the failure is deliberate: turn on TLS (step 6), then the signer is allowed to send.

   </details>

5. <!-- q: open id="066a72df-c0b1-46b8-960a-a90f97030459" -->
   Why does the API hold notifications' *public* key, and what does that limit if the API is broken into?

   <details><summary>Answer</summary>

   Checking a signature needs only the public half. The private key never leaves notifications, so an attacker who owns the API still cannot sign a token as notifications — they can refuse calls, but not make them. Each service holds exactly the power it needs: notifications can sign as itself, the API can only check.

   </details>


## Practice
<!-- bite: 12952b45-6c0f-4413-ac50-74f9e15b4d82 -->

1. Write `internal/resilience` and its tests, including the half-open test with a 50 ms `Timeout`.
2. Build `GRPCMenu.DishName` and the customers client with deadlines, retries and breakers, and test the receipt's fallback wording when `GetDish` fails.
3. Write `internal/servicetoken` and every test from step 6, including the completeness test against the real `grpcapi.NewServer`.
4. Wrap the Paystack client from [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]] in a breaker that counts only 5xx responses, timeouts and connection errors, and make `StartCheckout` answer 502 straight away while it's open.
5. Generate self-signed certificates for the API's gRPC port with `openssl`, turn on TLS in both services, set `Secure: true`, and check that notifications refuses to start against a plain-text API.
6. Do the `kill -STOP` / `kill -CONT` exercise from step 8 and copy the breaker's log lines into your notes.

**Done when** a 1-second fake fails a 100 ms call in about 100 ms; `UNAVAILABLE` is retried and `NOT_FOUND` isn't; five unwell failures open the breaker and the next call never reaches the server; receipts still go out, plainer, while the menu is unreachable; `GetContact` without a token, with a bad token or with the wrong scope is refused; every gRPC method has a rule; and `make test` passes with `-race`.

## Before moving on
<!-- bite: 4fb44e60-7904-4d18-80c6-c1d3ca91fa2b -->

Calls between Mama Put's services now behave themselves. Every call has a deadline that shrinks as it travels, retries are few, short, spread out and only for errors that might pass, a breaker stops hammering a service that's unwell, plain fallbacks keep messages flowing, and the API knows exactly which service is asking for a phone number and whether it's allowed to.

That's the end of calling safely. We now have two services, a worker, a stream, Redis and Postgres — and Ada's phone still talks straight to the API on its own port, while notifications has grown routes outsiders need (her notification preferences, providers' delivery receipts) on a program that was written as internal-only. Two front doors means two CORS setups, two rate limits, two sets of security habits to remember. [[backend/frameworks/net-http/07-more-than-one-service/070-api-gateway|API Gateway]] puts one front door in front of both.

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/070-api-gateway|API Gateway: One Front Door]].

## Related
<!-- bite: 165dbe3b-eaf6-439d-9e53-39b01a9b3910 -->

- [[backend/frameworks/net-http/07-more-than-one-service/070-api-gateway|Next: API Gateway: One Front Door]]
- [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-2|Previous: Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]
- [[backend/frameworks/express/07-more-than-one-service/068-calling-services-safely-3|The same lesson in Express]] — a hand-written breaker in part 2, deadlines passed on by hand
- [[backend/frameworks/net-http/06-other-ways-to-talk/054-grpc-1|gRPC 1]] — deadlines and the status codes retries depend on
- [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|Authorization 1]] — default deny and the completeness test, first for people
- [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]] — the HTTP calls that get the same habits

## About this lesson
<!-- bite: 6db1bf16-825f-4679-9fb0-6365d4c51b70 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, pictures, tagged quiz) without running the code again. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 69, part 3 of 3 on calling other services safely, in [[backend/frameworks/net-http/index|net/http]]. Written for Go 1.24 or later, grpc-go and golang-jwt v5. Covers service identity with short-lived ES256 tokens as per-call gRPC credentials, a default-deny method table with a completeness test, choosing the key by issuer safely, wrapping server streams, key handling and TLS or mutual TLS, the same habits for HTTP calls, and testing failures on purpose with `bufconn`.
- **History:** part 3 of the old lesson *Calling Other Services Safely*, split on 2026-12-10 without re-checking the content; brought to the standard on 2026-12-12, its Go list, mistakes and quiz trimmed to this part. Earlier parts: [[backend/frameworks/net-http/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1: Deadlines and Retries]], [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2: Circuit Breakers and Fallbacks]].
