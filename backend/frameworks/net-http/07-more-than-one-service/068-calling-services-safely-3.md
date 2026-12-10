---
id: 6f0a9076-b808-4e57-b388-aedbf62a88b0
---

# Calling Other Services Safely 3: Who's Calling?

**This lesson carries on from [[backend/frameworks/net-http/07-more-than-one-service/067-calling-services-safely-2|Calling Other Services Safely 2: Circuit Breakers and Fallbacks]].**

## Step 6: who's calling?
<!-- bite: d1dfc129-bdf3-424e-a025-580a26d6d248 -->

Now the open door from lesson 25. `GetContact` returns personal data, and right now it trusts anyone who can reach port 50051. "It's on the internal network" isn't enough: one compromised container, one misconfigured firewall, one curious engineer, and every customer's contact details walk out.

The API needs to know **which service** is calling and **what it's allowed to do**. The same idea as users (lessons 12 and 13), for programs.

There are two common approaches, and production systems often use both:

1. **Mutual TLS (mTLS).** Each service has its own certificate. Both sides check the other's certificate when connecting, so the connection is encrypted *and* each side knows who the other is. Strong, but managing certificates is real work; service meshes like Istio and Linkerd exist largely to do it for you.
2. **Signed service tokens.** Each service has its own private key. With each call, it sends a short-lived JWT, signed with that key, saying who it is and what it may do. The receiver checks the signature with that service's **public** key.

We'll do tokens, because they need nothing new to run and they carry *permissions*, not just identity. Then we'll turn on TLS for encryption.

### Notifications signs

`internal/servicetoken/servicetoken.go` (a shared package like `resilience`: it knows nothing about Mama Put, so add both to lesson 25's boundary allow-list):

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
		return nil, errScope // a method with no rule: refused (lesson 13's default deny)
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
3. **A method with no rule is refused.** Lesson 13's default deny, again. Add an RPC to a `.proto` and forget its rule, and it's closed, not open.
4. **Tokens are short-lived**, so a stolen token is useless in minutes.
5. **The private key never leaves its service.** The API holds only public keys, which can't sign anything. If the API were broken into, the attacker still couldn't pretend to be notifications.
6. **Audience again** (lessons 12 and 24): a token for `mama-put-api` can't be replayed at some other service.
7. **The caller reaches the handler.** `servicetoken.CallerFrom(ctx)` tells `CustomersServer.GetContact` who's asking, so it can log "notifications read customer 7's contact": exactly the record you want when someone asks who has seen their data.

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

When I first wrote the rules with just `GetDish` and `Health/Check`, this test found four gaps: `BatchGetDishes`, `WatchPortions`, and the health service's `List` and `Watch`. Default deny kept them closed; the test made them visible. It's lesson 13's `TestEveryActionHasARule` for programs.

The tests for the check, all through `bufconn`: no token gives `UNAUTHENTICATED`; a token signed with the wrong key, a token for a service we don't know, and an expired token all give `UNAUTHENTICATED` with the same plain message; a good token with the wrong scope gives `PERMISSION_DENIED`; a method with no rule gives `PERMISSION_DENIED`; the health check works with no token; and a good token reaches the handler, which can see `Caller{Service: "notifications"}`.

### Keys

Generate a key pair once per calling service:

```bash
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out notifications-private.pem
openssl pkey -in notifications-private.pem -pubout -out notifications-public.pem
```

The private file goes into notifications' secrets (lesson 28); the public one into the API's config. **Neither goes in git.** Read them in `run` with `jwt.ParseECPrivateKeyFromPEM` and `jwt.ParseECPublicKeyFromPEM`. To change a key: add the new public key to the API under a second name, move notifications to the new private key, then remove the old public key.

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

With `Secure: true` on the signer, notifications now can't even start without TLS. For **mutual TLS**, the server's `tls.Config` gets `ClientAuth: tls.RequireAndVerifyClientCert` and the client presents a certificate of its own; then the connection itself proves which service is on the other end, and the token adds the permissions. Where certificates come from (an internal certificate authority, or a service mesh that hands them out) is an operations choice. In lesson 28's Docker Compose, the services share a private network that nothing outside can reach, and that's a reasonable place to stop for Mama Put.

## Step 7: the same habits for HTTP calls
<!-- bite: 7a6df084-13ae-4708-b03b-f37cf0679e18 -->

Everything above applies to plain HTTP calls too, like lesson 17's calls to Paystack:

1. **Deadline**: lesson 17's `http.Client{Timeout: 10 * time.Second}` and `NewRequestWithContext` were already there. Because the request carries the context, a customer who closes the app cancels the call to Paystack too.
2. **Retries**: only for safe calls. Paystack's `verify` is a read, so a retry is fine; `initialize` creates a transaction, so a blind retry could create two. Lesson 17 gave each checkout attempt its own reference, so a retried `initialize` is a new attempt, not a double charge, but there's still no reason to make two.
3. **Circuit breaker**: wrap Paystack calls in one, counting 5xx answers and timeouts, not 4xx. When Paystack is down, `StartCheckout` answers 502 at once ("payments are briefly unavailable") instead of making every customer wait 10 seconds for the same failure.
4. **Fallback**: there's no fallback for taking money. Fail fast and say so clearly.
5. **Lesson 17's outgoing webhooks** already had backoff with jitter, and a queue in Postgres, so a slow Okada Riders never holds anything up. That was this lesson, early.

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

1. **`context.WithTimeout` only ever shortens**: A child context's deadline is the earlier of its own and its parent's, which is what makes deadline propagation automatic.
2. **`ctx.Deadline()`**: The deadline and whether there is one, so code can decide there's no time for another try.
3. **A generic helper, `Retry[T any](..., fn func(context.Context) (T, error)) (T, error)`**: One retry loop for every kind of call, with typed results.
4. **`math/rand/v2`'s `rand.N(d)`**: A random value from 0 up to `d`, for any integer type, including `time.Duration`.
5. **`gobreaker.NewCircuitBreaker[T](settings)`** and **`cb.Execute(func() (T, error))`**: A generic breaker; `Execute` runs the call or fails at once with `ErrOpenState`.
6. **Functions in a settings struct**: `ReadyToTrip`, `IsSuccessful`, `IsExcluded` and `OnStateChange` let you decide the breaker's rules with plain functions.
7. **`credentials.PerRPCCredentials`**: Any type with `GetRequestMetadata` and `RequireTransportSecurity`. `grpc.WithPerRPCCredentials` attaches it to every call.
8. **`metadata.FromIncomingContext(ctx)`**: The gRPC headers of the call being handled; `md.Get("authorization")` returns every value for that key.
9. **A `jwt.Keyfunc` that picks a key by issuer**: The claims are decoded before the key is chosen, so the key can depend on them; the signature check makes that safe.
10. **Embedding an interface to override one method, `wrappedStream{grpc.ServerStream, ctx}`**: Every method passes through, except the one you write.
11. **`srv.GetServiceInfo()`**: Every service and method a gRPC server has registered, for completeness tests.
12. **`atomic.Int32`** in a fake: counts calls from the server's goroutines without a mutex, so the test can check how many reached it.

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

1. **No deadline.** One slow service holds every caller. Every call gets one.
2. **`context.Background()` inside a handler.** It throws away the caller's deadline, and work carries on that nobody's waiting for.
3. **Retrying everything.** `NOT_FOUND` and `PERMISSION_DENIED` will fail the same way forever.
4. **Retrying without jitter.** Everyone retries at the same instant, and the struggling service gets a wave instead of a trickle.
5. **Retries at every layer.** They multiply. Retry at one layer, briefly, and let the stream do the slow retries.
6. **A breaker that counts "no" as "unwell".** A run of deleted customers switches off all notifications.
7. **Retries outside the breaker.** One message counts as three failures.
8. **A breaker per call.** It never remembers anything. One per service called, shared.
9. **"It's internal, so it's safe."** Check who's calling, with a token or a certificate.
10. **Private keys in more than one place.** Each service has its own; others hold only public keys.
11. **A method without a rule that's open by default.** Default deny, and a completeness test.
12. **Tokens over plain connections in production.** `Secure: true`, and TLS.

## Check your understanding
<!-- bite: c1e1b9e1-c875-4e33-bc5a-b19e738c104c -->

1. Why can a service that's slow do more damage than one that's down?
2. Notifications gives `GetContact` 300 ms. Inside, the API spends 250 ms and then calls a third service with `context.WithTimeout(ctx, time.Second)`. How long does the third call get, and why?
3. Which gRPC codes does `Retry` try again, which doesn't it, and why not `DEADLINE_EXCEEDED`?
4. Five customers in a row were deleted, and `GetContact` answered `NOT_FOUND` five times. Is the breaker open? Why does that matter?
5. Why is the breaker wrapped around `Retry`, and not the other way round?
6. Someone writes a token with `"iss": "notifications"` and signs it with their own key. Follow what the API's check does with it.
7. Lesson 25's consumer handles one message at a time per copy. What does that have to do with bulkheads?

<details>
<summary>Answers, after your attempt</summary>

1. A service that's down fails in milliseconds, and its callers move on. A slow one holds every caller (goroutines, connections, consumer slots) for as long as they'll wait, so resources pile up: 4-second calls at 100 a second means 400 in flight instead of half of one.
2. About 50 ms. `context.WithTimeout` can only shorten a deadline: the context it's given already ends 50 ms from now (the 300 ms notifications sent, minus the 250 ms spent), so asking for a second still gives 50 ms.
3. It retries `UNAVAILABLE` and `RESOURCE_EXHAUSTED`, which are temporary by definition. It doesn't retry codes that will fail the same way every time (`NOT_FOUND`, `INVALID_ARGUMENT`, `PERMISSION_DENIED`). `DEADLINE_EXCEEDED` means the time we had is gone, so there's no time for another try.
4. No. `IsSuccessful` treats `NOT_FOUND` as a healthy answer, because the API answered correctly. If "no" counted as a failure, a few deleted customers in a row would open the breaker and stop every notification for 15 seconds, while the API was perfectly well.
5. So one attempt, retries included, counts once. Retries inside the breaker try to rescue a blip; if the whole attempt still fails, that's one failure. With retries outside, each retry would be a separate failure, and one bad message would push the breaker three steps toward opening.
6. golang-jwt decodes the claims, and our key function reads `iss`, finds `notifications`, and returns notifications' real public key. The signature check against that key fails, because the token was signed with a different private key, so the call gets `UNAUTHENTICATED`. Reading the issuer only chose the key; it never trusted it.
7. A bulkhead limits how many calls to a service can be in flight at once. Because the callback handles one message at a time, each copy of notifications makes at most one or two calls to the API at any moment, so a slow API can never tie up more than that per copy.

</details>

## Practice
<!-- bite: 12952b45-6c0f-4413-ac50-74f9e15b4d82 -->

1. Write `internal/resilience` and its tests, including the half-open test with a 50 ms `Timeout`.
2. Build `GRPCMenu.DishName` and the customers client with deadlines, retries and breakers, and test the receipt's fallback wording when `GetDish` fails.
3. Write `internal/servicetoken` and every test from step 6, including the completeness test against the real `grpcapi.NewServer`.
4. Wrap the Paystack client from lesson 17 in a breaker that counts only 5xx responses, timeouts and connection errors, and make `StartCheckout` answer 502 straight away while it's open.
5. Generate self-signed certificates for the API's gRPC port with `openssl`, turn on TLS in both services, set `Secure: true`, and check that notifications refuses to start against a plain-text API.
6. Do the `kill -STOP` / `kill -CONT` exercise from step 8 and copy the breaker's log lines into your notes.

**Done when** a 1-second fake fails a 100 ms call in about 100 ms; `UNAVAILABLE` is retried and `NOT_FOUND` isn't; five unwell failures open the breaker and the next call never reaches the server; receipts still go out, plainer, while the menu is unreachable; `GetContact` without a token, with a bad token or with the wrong scope is refused; every gRPC method has a rule; and `make test` passes with `-race`.

## Before moving on
<!-- bite: 4fb44e60-7904-4d18-80c6-c1d3ca91fa2b -->

Calls between Mama Put's services now behave themselves. Every call has a deadline that shrinks as it travels, retries are few, short, spread out and only for errors that might pass, a breaker stops hammering a service that's unwell, plain fallbacks keep messages flowing, and the API knows exactly which service is asking for a phone number and whether it's allowed to.

That's the end of Part 6. We now have two services, a worker, a stream, two Redis servers and Postgres. When Ada says "I paid, but never got my receipt", where do you even start looking? Which program, which log, which second? Part 7 is about running all this for real, and it starts with being able to *see* it: logs you can search, numbers you can graph, and one trace that follows Ada's payment through every program it touched. That's observability, next.

## Related
<!-- bite: 165dbe3b-eaf6-439d-9e53-39b01a9b3910 -->

- [[backend/frameworks/net-http/08-production/074-observability-1|Next: Observability]]
- [[backend/frameworks/express/07-more-than-one-service/066-calling-services-safely-1|The same lesson in Express]] — a hand-written breaker, and deadlines passed on by hand
- [[backend/frameworks/net-http/06-other-ways-to-talk/053-grpc-1|gRPC]] — deadlines and the status codes retries depend on
- [[backend/frameworks/net-http/04-who-can-do-what/027-authorization-1|Authorization]] — default deny and the completeness test, first for people
- [[backend/frameworks/net-http/05-what-real-products-need/035-payments-and-webhooks-1|Payments and Webhooks]] — the HTTP calls that get the same habits

## About this lesson
<!-- bite: 6db1bf16-825f-4679-9fb0-6365d4c51b70 -->

**Level:** Advanced. Lesson 26 of the [[backend/frameworks/net-http/index|net/http]] subject. Written for Go 1.24 or later, grpc-go, golang-jwt v5 and gobreaker v2. Covers cascading failures and why slow is worse than down, deadlines with contexts and why Go propagates them automatically, a generic retry helper with temporary-only codes, exponential backoff, jitter and deadline awareness, a generic circuit breaker with gobreaker that counts only "unwell" errors and ignores cancellations, the order of deadline, breaker and retries, fallbacks and small caches, bulkheads, service identity with short-lived ES256 tokens as per-call gRPC credentials, a default-deny method table with a completeness test, choosing the key by issuer safely, wrapping server streams, key handling and TLS or mutual TLS, the same habits for HTTP calls, and testing failures on purpose with `bufconn`.

Split from the old lesson *Calling Other Services Safely* on 2026-12-10 into 3 parts, without re-checking the content; this is part 3. Earlier parts: [[backend/frameworks/net-http/07-more-than-one-service/066-calling-services-safely-1|Calling Other Services Safely 1: Deadlines and Retries]], [[backend/frameworks/net-http/07-more-than-one-service/067-calling-services-safely-2|Calling Other Services Safely 2: Circuit Breakers and Fallbacks]].
