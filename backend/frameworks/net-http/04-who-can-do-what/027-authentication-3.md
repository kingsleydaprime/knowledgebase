---
id: daadc4e9-190e-4bff-a926-eb44f5060a64
---

# Authentication 3: The Current User and the Routes

The access token arrives in a header, and something must check it and leave the answer where any handler can find it. So how does an identity travel from a signed token to every handler after it — without a lookup, and without trusting the client?

## Before you start
<!-- bite: 638e5269-17ab-4b5b-8d7a-8d54be03e7e6 -->

You should have:

1. Finished [[backend/frameworks/net-http/04-who-can-do-what/026-authentication-2|Authentication 2: Access and Refresh Tokens]], so the auth service can sign up, log in, refresh and log out.
2. Read [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]]'s context values and [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]]'s chain order, if either is fuzzy.

After this lesson you will be able to:

1. Check the bearer token on every request with `Authenticate`, answering 401 with `WWW-Authenticate` when it fails.
2. Leave the identity in the context under a private key type, and read it back safely with `IdentityFrom` and `Current`.
3. Require a login with `RequireUser` where a route needs one — and fail closed when a guard is missing.
4. Wire the auth routes into v2, stamp orders with their customer, and leave v1 exactly as it was.

## What putting the identity in the context is
<!-- bite: ec2046f9-b955-4095-87ad-5de82634fe91 -->

**Putting the identity in the context is how Go carries "who is calling" from the middleware that checked the token to every handler after it, under a key nobody outside this package can make.** The context already travels with the request, so the identity rides along without changing every function signature. This is part 3 of 3: part 2 issued the tokens, this part checks them on every request and guards the routes.

## Where we stopped
<!-- bite: bd09bcd3-a84f-46bf-a8ea-5f92223278df -->

Authentication 2 ended with a service that can issue tokens beautifully — and nothing that checks one. A request still arrives anonymous, v2's order route still doesn't know its customer, and a handler that wants "who is calling?" has nowhere to ask. That checking, and asking safely, is this lesson.

**This lesson carries on from [[backend/frameworks/net-http/04-who-can-do-what/026-authentication-2|Authentication 2: Access and Refresh Tokens]].**

## Step 7: the user in the context
<!-- bite: a91e59b7-cdb0-4753-b07a-58803b054e7b -->

Now the part every request goes through. The access token arrives in a header; something must check it and leave the answer where any handler can find it. In Express, that's `req.user`. Go's request has no spare field to hang things on, and you can't add one. It has something better: the **context**, which you used in [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]] for the request ID and the logger.

`internal/auth/middleware.go`:

```go
package auth

import (
	"context"
	"net/http"
	"strings"

	"mamaput/internal/apperr"
	"mamaput/internal/httpx"
)

type identityKey struct{}

func WithIdentity(ctx context.Context, id Identity) context.Context {
	return context.WithValue(ctx, identityKey{}, id)
}

// IdentityFrom says who is calling, if anyone is logged in.
func IdentityFrom(ctx context.Context) (Identity, bool) {
	id, ok := ctx.Value(identityKey{}).(Identity)
	return id, ok
}

// Current is for handlers that need a logged-in user. It never returns a zero Identity.
func Current(ctx context.Context) (Identity, error) {
	id, ok := IdentityFrom(ctx)
	if !ok {
		return Identity{}, ErrLoginRequired
	}
	return id, nil
}

// Authenticate reads the access token, if there is one, and records who is calling.
// No header means "anonymous": the request carries on. A bad header or token is a 401.
func Authenticate(tokens *Tokens) func(http.Handler) http.Handler {
	return func(next http.Handler) http.Handler {
		return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			header := r.Header.Get("Authorization")
			if header == "" {
				next.ServeHTTP(w, r)
				return
			}

			scheme, token, ok := strings.Cut(header, " ")
			if !ok || !strings.EqualFold(scheme, "Bearer") || token == "" {
				httpx.WriteError(w, r, apperr.New(apperr.Unauthenticated, "bad-authorization-header",
					"Send the header as: Authorization: Bearer <token>"))
				return
			}

			id, err := tokens.Verify(token)
			if err != nil {
				httpx.WriteError(w, r, ErrInvalidToken)
				return
			}
			httpx.LoggerFrom(r.Context()).Debug("authenticated", "user", id.UserID)
			next.ServeHTTP(w, r.WithContext(WithIdentity(r.Context(), id)))
		})
	}
}

// RequireUser goes on routes that need a logged-in user.
func RequireUser(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if _, ok := IdentityFrom(r.Context()); !ok {
			httpx.WriteError(w, r, ErrLoginRequired)
			return
		}
		next.ServeHTTP(w, r)
	})
}
```

Three pieces, three jobs.

1. **`Authenticate`** runs on every request. No header means "nobody is logged in, carry on": the menu doesn't need a login, so a missing token isn't an error. A header that's there but wrong *is* an error, because the client clearly meant to log in and something's broken, and they deserve to know.
2. **`RequireUser`** goes on the routes that need a login. You can see it in `Register`, so a reader of the routes knows which ones are locked.
3. **`Current`** is how a handler reads the user. It returns an error, not a zero `Identity`, if nobody's there.

Why both `RequireUser` *and* `Current`? Because people forget things. If someone adds a route and forgets `RequireUser`, a handler that used `IdentityFrom` and ignored the `ok` would carry on with `UserID: 0`. A handler that uses `Current` refuses instead. That's called **failing closed**: when a check is missing, the answer is "no", not "yes". The middleware is the visible lock; `Current` is the lock that still works when the visible one was forgotten.

**The typed key.** `identityKey struct{}` is a type with no fields, used only as the key. It's not exported, so no other package can make one, which means no other package can read or overwrite the identity by accident, or on purpose. And `IdentityFrom` is the only reader, so the `.(Identity)` type assertion is written once and every caller gets a proper `Identity`, not an `any`. That's Go's answer to Express's "add `user` to the `Request` type": you don't change the request's type; you give the context a typed door.

One more detail for 401s. The HTTP rules say a 401 must tell the client how to authenticate. In `internal/httpx/errors.go`, in `WriteError`, just before `w.WriteHeader(status)`:

```go
if appErr.Kind == apperr.Unauthenticated {
	w.Header().Set("WWW-Authenticate", `Bearer realm="mama-put"`)
}
```

`httpx` doesn't import `auth`, and mustn't: `auth` imports `httpx` (for `WriteError`), and Go refuses import cycles. The `WWW-Authenticate` rule only needs the error's kind, which lives in `apperr`, so it fits in `httpx` with no cycle.

## Step 8: the routes, and wiring
<!-- bite: 0e17cf32-11df-47ef-9cd7-648e1a677397 -->

`internal/auth/handlers.go`:

```go
package auth

import (
	"net/http"
	"strconv"
	"time"

	"mamaput/internal/httpx"
)

type sessionV2 struct {
	AccessToken  string `json:"accessToken"`
	RefreshToken string `json:"refreshToken"`
	ExpiresIn    int    `json:"expiresIn"` // seconds
}

func presentSession(s Session) sessionV2 {
	return sessionV2{AccessToken: s.AccessToken, RefreshToken: s.RefreshToken, ExpiresIn: int(s.ExpiresIn.Seconds())}
}

type meV2 struct {
	ID        string    `json:"id"`
	Email     string    `json:"email"`
	Name      string    `json:"name"`
	Role      Role      `json:"role"`
	CreatedAt time.Time `json:"createdAt"`
}

type Handler struct{ svc *Service }

func NewHandler(svc *Service) *Handler { return &Handler{svc: svc} }

func (h *Handler) Register(mux *http.ServeMux) {
	mux.Handle("POST /v2/auth/signup", httpx.HandlerFunc(h.signup))
	mux.Handle("POST /v2/auth/login", httpx.HandlerFunc(h.login))
	mux.Handle("POST /v2/auth/refresh", httpx.HandlerFunc(h.refreshSession))
	mux.Handle("POST /v2/auth/logout", httpx.HandlerFunc(h.logout))
	mux.Handle("GET /v2/auth/me", RequireUser(httpx.HandlerFunc(h.me)))
}

func (h *Handler) signup(w http.ResponseWriter, r *http.Request) error {
	in, err := httpx.Decode[NewUser](w, r)
	if err != nil {
		return err
	}
	s, err := h.svc.Signup(r.Context(), in)
	if err != nil {
		return err
	}
	return httpx.WriteData(w, http.StatusCreated, presentSession(s))
}

func (h *Handler) login(w http.ResponseWriter, r *http.Request) error {
	in, err := httpx.Decode[Login](w, r)
	if err != nil {
		return err
	}
	s, err := h.svc.Login(r.Context(), in)
	if err != nil {
		return err
	}
	return httpx.WriteData(w, http.StatusOK, presentSession(s))
}

func (h *Handler) refreshSession(w http.ResponseWriter, r *http.Request) error {
	in, err := httpx.Decode[RefreshRequest](w, r)
	if err != nil {
		return err
	}
	s, err := h.svc.Refresh(r.Context(), in.RefreshToken)
	if err != nil {
		return err
	}
	return httpx.WriteData(w, http.StatusOK, presentSession(s))
}

func (h *Handler) logout(w http.ResponseWriter, r *http.Request) error {
	in, err := httpx.Decode[RefreshRequest](w, r)
	if err != nil {
		return err
	}
	if err := h.svc.Logout(r.Context(), in.RefreshToken); err != nil {
		return err
	}
	w.WriteHeader(http.StatusNoContent)
	return nil
}

func (h *Handler) me(w http.ResponseWriter, r *http.Request) error {
	who, err := Current(r.Context())
	if err != nil {
		return err
	}
	u, err := h.svc.Me(r.Context(), who)
	if err != nil {
		return err
	}
	return httpx.WriteData(w, http.StatusOK, meV2{
		ID: strconv.FormatInt(u.ID, 10), Email: u.Email, Name: u.Name, Role: u.Role, CreatedAt: u.CreatedAt,
	})
}
```

`/me` never sends `PasswordHash`. It can't by accident, because `meV2` has no field for it. Choosing the fields that go out, every time, is the [[backend/frameworks/net-http/03-designing-the-api-properly/021-versioning-1|Versioning 1]] habit paying off.

**Orders now belong to whoever places them.** In `internal/orders`, `Order` gets `CustomerID *int64` (a pointer, because the column can be `NULL`), the store's `orderColumns` gains `customer_id`, `scanOrder` scans it as `&o.CustomerID`, and `PlaceTakingPortions` takes the customer and inserts it:

```go
func (s *PostgresStore) PlaceTakingPortions(ctx context.Context, customerID *int64, dishID int64, quantity int) (Order, error) {
	// ... the same transaction as the last-plate fix, and the insert becomes:
	//   INSERT INTO orders (customer_id, dish_id, quantity, total_kobo) VALUES ($1, $2, $3, $4)
}
```

A `nil` `*int64` is sent to Postgres as `NULL`. pgx does that for any nil pointer.

`Service.Place(ctx, customerID *int64, in NewOrder)` passes it through. And the place handler reads who's calling:

```go
func (h *Handler) place(w http.ResponseWriter, r *http.Request) error {
	in, err := httpx.Decode[NewOrder](w, r)
	if err != nil {
		return err
	}
	var customer *int64
	if who, ok := auth.IdentityFrom(r.Context()); ok {
		customer = &who.UserID
	}
	order, err := h.svc.Place(r.Context(), customer, in)
	// ... the rest as before
}
```

Here `IdentityFrom` with its `ok` is right, not `Current`, because there are two versions with two different rules:

1. **v2 requires a login to order.** Its `POST /v2/orders` is wrapped in `RequireUser`, so by the time `place` runs, there's always a customer.
2. **v1 doesn't.** Requiring a login is a **breaking change**: every v1 app in customers' pockets would stop being able to order. v1 is frozen and on its way out ([[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-2|Versioning 2]]), so it keeps taking orders with no customer until its sunset date. Those orders get a `NULL` `customer_id`, like the old ones.

So the orders `Register` takes one more guard, the way it already takes `staff`:

```go
func (h *Handler) Register(mux *http.ServeMux, staff, customer func(http.Handler) http.Handler) {
	p := h.prefix
	mux.Handle("POST "+p+"/orders", customer(httpx.HandlerFunc(h.place)))
	mux.Handle("GET "+p+"/orders/{id}", httpx.HandlerFunc(h.get))
	mux.Handle("GET "+p+"/orders", staff(httpx.HandlerFunc(h.list)))
	mux.Handle("PATCH "+p+"/orders/{id}/status", staff(httpx.HandlerFunc(h.setStatus)))
}
```

v2's presenter adds `"customerId"` (as a string, or left out when there's none). v1's doesn't change, because v1 is frozen.

In `internal/app/app.go`, `Deps` gains `Auth *auth.Service` and `Tokens *auth.Tokens`, and `New` becomes:

```go
func New(d Deps) http.Handler {
	staff := httpx.KitchenOnly(d.StaffKey)
	anyone := func(h http.Handler) http.Handler { return h }

	mux := http.NewServeMux()
	// ... "/", the docs and the specs, as before

	v1 := http.NewServeMux()
	menu.NewHandler(d.Menu, menu.V1, "/v1").Register(v1, staff)
	orders.NewHandler(d.Orders, orders.V1, "/v1").Register(v1, staff, anyone)
	mux.Handle("/v1/", httpx.Deprecated(d.V1Policy)(httpx.MuxProblems(v1)))

	menu.NewHandler(d.Menu, menu.V2, "/v2").Register(mux, staff)
	orders.NewHandler(d.Orders, orders.V2, "/v2").Register(mux, staff, auth.RequireUser)
	auth.NewHandler(d.Auth).Register(mux)

	return httpx.Chain(httpx.MuxProblems(mux),
		httpx.RequestID, httpx.LogRequests(d.Logger), httpx.RecoverPanic, auth.Authenticate(d.Tokens))
}
```

`anyone` is a middleware that does nothing: it hands back the handler it was given. It lets v1 and v2 share one `Register` with different rules.

`Authenticate` goes **last** in the chain, so it runs after the request ID, logging and panic recovery are in place: a 401 from a bad token still gets a request ID, is still logged, and a bug in token checking is still caught by `RecoverPanic`. Order is behaviour, as [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]] said.

And in `run`, in `cmd/api/main.go`, after the pool is open:

```go
tokens, err := auth.NewTokens(getenv("JWT_SECRET"), time.Now)
if err != nil {
	return err
}
authService, err := auth.NewService(
	auth.NewPostgresUsers(pool), auth.NewPostgresRefreshTokens(pool),
	tokens, auth.DefaultArgon2, time.Now)
if err != nil {
	return err
}
```

Then `Auth: authService` and `Tokens: tokens` in `app.Deps`. If `JWT_SECRET` is missing or short, the program refuses to start, with the reason. A server that starts with an empty secret would sign tokens anyone could forge; refusing to start is the safe failure.

## Trying it
<!-- bite: c621e743-1383-44f9-b556-a9849ed7c02d -->

```bash
make migrate
make run
```

In another terminal:

```bash
# Sign up
curl -s -X POST localhost:8080/v2/auth/signup -H "Content-Type: application/json" \
  -d '{"email":"ada@example.com","name":"Ada","password":"jollof-is-life"}'
# {"data":{"accessToken":"eyJhbGciOi...","refreshToken":"q3Zt...","expiresIn":900}}

TOKEN=eyJhbGciOi...     # paste your access token
REFRESH=q3Zt...         # and your refresh token

curl -s localhost:8080/v2/auth/me -H "Authorization: Bearer $TOKEN"
# {"data":{"id":"1","email":"ada@example.com","name":"Ada","role":"customer","createdAt":"..."}}

# Order, logged in
curl -s -X POST localhost:8080/v2/orders -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{"dishId":"1","quantity":2}'
# ..."customerId":"1"...

# Order, not logged in: 401 login-required, with a WWW-Authenticate header
curl -si -X POST localhost:8080/v2/orders -H "Content-Type: application/json" \
  -d '{"dishId":"1","quantity":2}' | grep -E "^HTTP|^Www-Authenticate"
```

(Go writes header names in a standard capitalisation, so `WWW-Authenticate` comes out as `Www-Authenticate`. Header names don't care about case, so both are correct.)

Then try the attacks:

1. Change one character in the middle of `$TOKEN` and call `/me`. Predict the answer: 401 `invalid-token`.
2. Log in with a wrong password, then with an email that doesn't exist. Same answer both times, in about the same time. Put `time` in front of each `curl` to see.
3. Sign up again as `ADA@example.com`. Predict: 409 `email-taken`, because the index is on `lower(email)`.
4. Refresh:

```bash
curl -s -X POST localhost:8080/v2/auth/refresh -H "Content-Type: application/json" \
  -d "{\"refreshToken\":\"$REFRESH\"}"
```

It works, and gives you a new pair. Now run **exactly the same command again**, with the old refresh token. Predict: 401 `refresh-token-reused`, and now the *new* refresh token is dead too. Okay!!!!! That's a thief caught.

## The Go in this lesson
<!-- bite: 9fcc8d1e-5203-4af8-a48c-46347760d09a -->

1. **`strings.Cut(header, " ")`**: Splits text at the first `" "` into before and after, and says whether it was found. Cleaner than `Split` when you only want two pieces.
2. **`strings.EqualFold(a, b)`**: Compares text ignoring upper and lower case. `Bearer` and `bearer` are the same scheme.
3. **`type identityKey struct{}`** as a context key: A private empty type, so no other package can make the same key. `context.WithValue` returns a **new** context; contexts are never changed in place.
4. **`ctx.Value(identityKey{}).(Identity)`** with `, ok`: A type assertion. `Value` returns `any`; `.(Identity)` says "this should be an `Identity`". The `ok` form gives `false` instead of crashing when it isn't.
5. **`r.WithContext(ctx)`**: Makes a copy of the request with a new context. The middleware passes the copy on; the original is untouched.
6. **`anyone := func(h http.Handler) http.Handler { return h }`**: A function value that matches the middleware shape and does nothing. Passing "no guard" is easier than writing two `Register` functions.

## Your project so far
<!-- bite: 75b01914-dc91-4527-afee-3d2d6c21253d -->

```text
mama-put/
├── .env                           ← now also JWT_SECRET
├── .env.example                   ← JWT_SECRET=change-me-to-32-random-characters
├── go.mod                         ← golang.org/x/crypto, golang-jwt/jwt/v5
├── migrations/
│   ├── 001 … 005
│   ├── 006_create_users.sql             ← NEW: users, roles, unique lower(email)
│   ├── 007_create_refresh_tokens.sql    ← NEW: hashed, expiring, single-use refresh tokens
│   └── 008_orders_belong_to_customers.sql ← NEW: orders.customer_id (NULL allowed)
├── openapi/
├── cmd/
│   ├── api/main.go                ← builds Tokens (refuses a short secret) and auth.Service
│   └── migrate/main.go
└── internal/
    ├── auth/                      ← NEW package: who is calling
    │   ├── auth.go                ← Role, User, Identity, NewUser, Login, RefreshRequest, errors
    │   ├── password.go            ← argon2id Hash and Verify, PHC string format
    │   ├── password_test.go       ← NEW: right password yes, wrong password no
    │   ├── tokens.go              ← sign and verify access tokens, every option pinned
    │   ├── refresh.go             ← random refresh tokens and their SHA-256 hashes
    │   ├── service.go             ← Signup, Login (dummy hash), Refresh (rotation, reuse), Logout, Me
    │   ├── postgres.go            ← users (23505 → email-taken), refresh tokens (MarkUsed is atomic)
    │   ├── middleware.go          ← Authenticate, RequireUser, IdentityFrom, Current
    │   └── handlers.go            ← /v2/auth/signup, login, refresh, logout, me
    ├── app/
    │   └── app.go                 ← Authenticate last in the chain; orders get a customer guard
    ├── httpx/
    │   └── errors.go              ← WWW-Authenticate on every 401
    ├── orders/
    │   ├── orders.go              ← Order.CustomerID *int64
    │   ├── postgres.go            ← stores customer_id
    │   ├── handlers.go            ← place reads IdentityFrom; Register takes a customer guard
    │   └── versions.go            ← v2 shows customerId; v1 unchanged
    └── ...                        (apiv2, apperr, db, listing, menu, money unchanged)
```

## Common mistakes
<!-- bite: ef42c71a-5574-45de-8de9-84e257fe031a -->

1. **Storing passwords, or fast hashes of them.** Use argon2id (or bcrypt). Never MD5, SHA-1 or plain SHA-256 for passwords.
2. **Comparing hashes with `==` or `bytes.Equal`.** Use `subtle.ConstantTimeCompare`.
3. **"No account with that email."** It tells attackers who your customers are. One message for both cases, and the same work.
4. **Secrets in JWTs.** Anyone can read them. IDs and roles only.
5. **Not pinning the algorithm.** Always pass `jwt.WithValidMethods`. The token's own header is written by whoever sent it.
6. **Forgetting `WithExpirationRequired`.** A token with no `exp` is otherwise valid for ever.
7. **A weak, shared or committed `JWT_SECRET`.** Anyone with it can sign in as anyone. Long, random, in `.env`, never in git, and the program refuses to start without it.
8. **Checking for a taken email with a `SELECT` first.** Two sign-ups at once both pass. Let the unique index decide, and map `23505`.
9. **Using `math/rand` for tokens or salts.** It's predictable. `crypto/rand` only.
10. **Reading the identity with `IdentityFrom` and ignoring `ok`.** Then a missing guard means user `0`. Use `Current`, which fails closed.
11. **Using a string as a context key.** Another package using the same string reads or overwrites your value. Use a private type.
12. **Making v1 require a login.** That breaks every old app. New rules go in new versions.

## Check your understanding
<!-- bite: 83537cce-6916-462f-ab83-fcf5a3668c55 -->

Try each one before you open the answer.

1. <!-- q: open id="0e3d6bea-2217-4029-9a58-f363762fb008" -->
   Why does Mama Put use argon2id for passwords but SHA-256 for refresh tokens?

   <details><summary>Answer</summary>

   Passwords are chosen by people and often guessable, so each guess must be made slow and expensive: argon2id. Refresh tokens are 32 random bytes, impossible to guess however fast the hash, so a fast hash is fine and lets us look them up quickly.

   </details>

2. <!-- q: open id="10ce0dbf-a533-431f-b1fd-c319b28b1ce2" -->
   A thief copies Ada's refresh token. Ada's app refreshes first. What happens when the thief tries to use it?

   <details><summary>Answer</summary>

   Ada's refresh marked the token used and gave her a new pair. The thief's attempt finds a used token, so we treat it as theft: every refresh token Ada has is revoked, and the thief gets 401 `refresh-token-reused`. Ada logs in again with her password; the thief can't.

   </details>

3. <!-- q: open id="de89bbf0-7910-4187-8a8d-d78e4a7bd2cd" -->
   Someone decodes their access token, changes `"role":"customer"` to `"role":"staff"`, and sends it. What happens, and which line stops it?

   <details><summary>Answer</summary>

   The signature no longer matches the changed payload, so `jwt.ParseWithClaims` returns an error and `Authenticate` answers 401 `invalid-token`. Without our secret, nobody can make a valid signature for the changed payload.

   </details>

4. <!-- q: open id="9d341284-17ec-4d27-a37a-ec59d40e2050" -->
   Why does login run `Verify` against a dummy hash when there's no such user?

   <details><summary>Answer</summary>

   So that "no such email" and "wrong password" do the same work and take the same time. Otherwise an attacker could time the answers and learn which emails have accounts.

   </details>

5. <!-- q: open id="4307d0e1-724d-496e-93ef-52d74b3d36da" -->
   Two `POST /v2/auth/refresh` requests with the same token arrive in the same millisecond. Why can't both succeed?

   <details><summary>Answer</summary>

   Because `MarkUsed` is one `UPDATE ... WHERE used_at IS NULL`. Postgres lets one of them change the row; the other finds `used_at` already set, changes nothing, and gets `false`, so it's treated as reuse.

   </details>

6. <!-- q: open id="04d7a470-4189-47b6-b071-4aa77e885812" -->
   Why does a handler use `auth.Current` instead of `IdentityFrom`, when `RequireUser` already checked?

   <details><summary>Answer</summary>

   Because the check might be missing one day: a new route, a refactor, a copy-paste. `Current` refuses with 401 when there's no identity, so a forgotten guard fails closed instead of running as user `0`.

   </details>

## Practice
<!-- bite: e0abba44-540a-496c-9629-871889a18b14 -->

1. Add `PATCH /v2/auth/me` to change your name, and `POST /v2/auth/change-password`, which needs the current password, and revokes all refresh tokens afterwards, so other phones are logged out. Add `POST /v2/auth/logout-everywhere` while you're there.
2. Replace `KitchenOnly`'s shared key with a check that the caller's role is `staff` or `admin`. Make yourself staff with `UPDATE users SET role = 'staff' WHERE email = 'ada@example.com';` in `psql`. Then remove `STAFF_KEY` from `.env` and `Deps`. ([[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|Authorization 1]] turns this into a proper system; this is the first step.)
3. Update `openapi/v2.yaml`: a `bearerAuth` security scheme (`type: http`, `scheme: bearer`, `bearerFormat: JWT`), the auth routes, and `security` on `POST /v2/orders`. Regenerate, and add the auth routes to the contract test.
4. Write `TestTokens` in `internal/auth/tokens_test.go` using a fake clock: a token signed now is accepted; the same token checked 16 minutes later is refused; a token signed with a different secret is refused.
5. Add `NeedsRehash(hash string) bool` to `Argon2`, true when the hash's settings are lower than the current ones. In `Login`, after a successful check, re-hash the password and save it. This is how you raise argon2's settings on a live system: each customer's hash is upgraded the next time they log in.

**Done when** sign-up, login, `/me`, refresh, reuse detection and logout all behave as in "Trying it"; the staff key is gone; `make test` passes; and the Swagger page's "Authorize" button lets you paste a token and place an order from the browser.

## Before moving on
<!-- bite: 7c854c8a-7442-4ad0-b258-f57b2c04525f -->

Mama Put API now knows who's calling. Passwords are hashed with argon2id, access tokens are short and signed with every option pinned, refresh tokens rotate and catch thieves, and every handler can ask the context who's there, safely.

But knowing *who* someone is doesn't say what they *may do*. Right now, Ada is logged in, so she can call `GET /v2/orders/7`, which is Bayo's order. And after practice 2, any staff member can delete the whole menu, including the cook who only started yesterday. That's authorization, the next lesson.

**Next:** [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|Authorization 1: One Policy, Checked at the Door]]. Roles and permissions in one policy with no gaps, checked on routes — and the shared staff key deleted for good.

## Related
<!-- bite: b04a61a4-0ee6-40ca-a2b0-772d71078946 -->

- [[backend/frameworks/net-http/04-who-can-do-what/026-authentication-2|Previous: Authentication 2: Access and Refresh Tokens]]
- [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|Next: Authorization 1: One Policy, Checked at the Door]]
- [[backend/07-auth/01-authentication-1/index|Authentication Flows]] — the idea in any framework
- [[backend/07-auth/07-oauth-1/index|OAuth Provider Integrations]] — "Log in with Google", built on the same pieces
- [[backend/frameworks/express/04-who-can-do-what/024-authentication-1|The same lesson in Express]] — argon2 and jose, and `req.user` by declaration merging
- [[cybersecurity/index|Cybersecurity]] — why these attacks work

## About this lesson
<!-- bite: 6591a556-3b52-4f0f-9fac-4051969c81ac -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, tagged quiz) without running the code again.
- **Level:** Intermediate to Advanced. Lesson 27, part 3 of 3 on authentication, in [[backend/frameworks/net-http/index|net/http]]. Covers checking the bearer token with `Authenticate` (401s carrying `WWW-Authenticate`), the identity in the context under a private key type, `RequireUser` and the fail-closed `Current`, the auth routes wired into v2, orders stamped with their customer, and v1 left frozen and unbroken. Written for Go 1.24 or later, golang-jwt v5 and pgx v5.
- **History:** split from the old lesson *Authentication* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11. Its Go list's items about passwords, tokens and Postgres errors moved to parts 1 and 2, which teach them.
