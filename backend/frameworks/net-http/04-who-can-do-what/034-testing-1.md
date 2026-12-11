---
id: 9fe8536c-8183-43af-af21-92bc5e1725d5
---

# Testing 1: Unit and HTTP Tests

So far almost every check was a hand-run `curl`. Tomorrow you change one line in the auth service — which of those hundred checks might it break? So how do you make a computer re-check every rule, every time, in seconds?

## Before you start
<!-- bite: cb37cee3-8f3e-42cf-bef7-2ee55c851371 -->

You should have:

1. Finished [[backend/frameworks/net-http/04-who-can-do-what/032-idempotency-1|Idempotency 1]] and [[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-2|Idempotency 2]]: the whole of Parts 1 to 3.
2. Written the first table-driven tests in [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] and the contract test in [[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-2|API Docs with OpenAPI 2]].

After this lesson you will be able to:

1. Choose which kind of test catches which kind of bug, and how many of each to write.
2. Use `go test`'s tools: subtests, `t.Helper`, `t.Cleanup`, `t.Context`, `t.Parallel`, `-race`, `-run`, `-shuffle` and coverage.
3. Test business rules with small fakes, and the whole HTTP app in memory with `httptest`.
4. Build the whole app in memory with an `apptest` package, so any package's tests can send it real requests.

## What a test is
<!-- bite: ccdc2a5b-d49f-41ff-b2db-2ac124e84b46 -->

**A test is a small program that runs a piece of your real program and checks it did the right thing, so that a computer, not you, re-checks every rule each time anything changes.** Go has testing built in: a `testing` package, a `go test` command, and `net/http/httptest` for sending requests to your handlers without a network. No framework to choose, nothing to install.

This is part 1 of 2. Here we choose which tests to write, learn what `go test` gives us, test the place rule as one table, and build an `apptest` package that runs the whole app in memory. Part 2 tests permissions as a table, races a real database, and holds the fakes to the real stores' promises.

## Where we stopped
<!-- bite: aae42229-c739-41b7-a994-ad19d4ff721c -->

Count the `curl` checks from the lessons so far: wrong passwords, refresh token reuse, Ada reading Bayo's order, the last plate, twenty orders for one key, too-big photos, deprecated v1 headers, CORS preflights. Easily a hundred.

Tomorrow you change one line in the auth service. Which of those hundred checks might it break? You don't know, so either you run them all by hand (you won't), or you ship and hope. Tests end that choice.

## Think of it like this
<!-- bite: 0d5ceb7e-a0ce-4785-a2d7-582f99a50820 -->

Before Mama Put opens each morning, Mama tastes every pot. Not a whole plate, just a spoon from each. If the stew is too salty, she finds out now, not from a customer at lunch.

Tests are those spoons. A quick taste of every important thing, every time anything changes, before customers find the problem.

**Where the picture stops working.** Mama tastes what she cooked today. Tests also taste what you cooked *last month*: every old bug you fixed gets a test, so it can never quietly come back.

## Terms used in this lesson
<!-- bite: 90a49d16-2b0c-4ffb-aa70-02f676988d93 -->

1. **Unit test**: This tests one small piece, like the orders service, on its own, with fakes standing in for what it depends on. It runs in microseconds.
2. **HTTP test**: This sends real requests through the whole app (routing, middleware, validation, errors) but with in-memory stores. `httptest` hands each request straight to the handler, with no port.
3. **Integration test**: This tests our code together with a real outside system, here a real Postgres database.
4. **Contract test**: This checks that what we send matches what we promised: our responses against our OpenAPI spec.
5. **Fake**: This is a small, simple, working version of a dependency, like a store that keeps things in a map. Go programmers prefer fakes to **mocks**, which are objects programmed with "expect this call, return that".
6. **Fixture**: This is the data a test starts from, like "a dish with 1 portion left and a customer called Ada".
7. **Subtest**: This is a named test inside a test, made with `t.Run`. Each row of a table test is one.
8. **Build tag**: This is a line at the top of a Go file, like `//go:build integration`, that leaves the file out of the build unless you ask for that tag.
9. **Flaky test**: This is a test that sometimes passes and sometimes fails with no code change. Flaky tests are worse than no tests, because people learn to ignore failures.

## Step 1: which tests, how many
<!-- bite: 3d016564-c2b7-4764-9958-44ca45cb3b6a -->

Different tests catch different bugs, at different costs:

| Kind | Example | Speed | Catches |
|---|---|---|---|
| Unit | "21 plates is `bad-quantity`" | microseconds | wrong business rules |
| HTTP | "`POST /v2/orders` without a token is 401, as a problem" | under a millisecond | wrong routes, guards, middleware order, status codes, shapes |
| Contract | "every dish in `GET /v2/menu` matches the spec" | a millisecond | docs and code drifting apart |
| Integration | "20 parallel orders for 5 portions give exactly 5" | tens of milliseconds | wrong SQL, missing constraints, races |

Write **many** unit and HTTP tests, because they're fast and point straight at the problem. Write **fewer** integration tests, for the things only a real database can show: SQL, constraints, transactions and races. That's the usual shape, sometimes drawn as a pyramid: lots at the bottom, fewer at the top.

## Seeing the shape
<!-- bite: b48e27f4-fb92-4203-b479-307e13a90bbf -->

Many fast tests at the bottom, few slow ones at the top.

![The test pyramid for Mama Put: many unit tests in microseconds (business rules like the place rule) and HTTP tests under a millisecond (routes, guards, middleware order, shapes like a 401 problem), some contract tests in about a millisecond (spec drift), and the fewest integration tests in tens of milliseconds (real SQL, missing constraints, races) — fast and pointing straight at the problem at the bottom, slow and rare at the top](../../../images/nh-test-pyramid.svg)

## Step 2: what `go test` gives you
<!-- bite: e660436d-1ea2-40b9-8107-15281fc6833e -->

You've already used the basics: a file ending in `_test.go`, a function `func TestSomething(t *testing.T)`, and `go test ./...`. Here's the rest of the toolbox, all built in:

1. **`t.Run(name, func(t *testing.T) {...})`**: A subtest. Each row of a table gets a name, its own pass or fail, and can be run alone with `go test -run 'TestPlace/too_many'`. (Spaces in names become `_`.)
2. **`t.Helper()`**: Put it first in a helper function. When the helper calls `t.Fatal`, the error points at the **test's** line, not the helper's, which is the line you want.
3. **`t.Cleanup(func() {...})`**: Runs when the test ends, pass or fail. For closing things, emptying tables, removing files.
4. **`t.Context()`** (Go 1.24): A context that's cancelled when the test ends. Pass it to anything that takes a `ctx`, instead of `context.Background()`, so nothing a test starts outlives it.
5. **`t.TempDir()`**: A fresh empty folder, deleted after the test. [[backend/frameworks/net-http/04-who-can-do-what/031-security-2|Security 2]]'s photos need one.
6. **`t.Parallel()`**: Lets this test run at the same time as other parallel tests in the package. Only for tests that share nothing.
7. **`go test -race ./...`**: The race detector from [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]], now on every run. A data race in a test is a data race in production.
8. **`go test -shuffle=on ./...`**: Runs tests in a random order, and prints the seed it used. A test that only passes after another one has run is caught.
9. **`go test -count=1 ./...`**: Go caches passing test results and skips packages that haven't changed. `-count=1` forces a real run.
10. **`go test -cover ./...`**: Shows the share of lines each package's tests ran. Step 9 says what to do with it.

Two kinds of test file:

1. **`package orders`** in `service_test.go`: the test is inside the package, and can see unexported names. Good for testing small internal pieces.
2. **`package orders_test`**: the test is outside, and sees only what's exported, like any other user of the package. Good for testing the package's real promises, and it's the only way some tests can import packages that themselves import `orders` without an import cycle.

The `Makefile` gets two targets:

```makefile
test:
	go test -race -shuffle=on ./...

test-integration:
	go test -race -p 1 -tags integration ./...
```

`make test` runs everything that needs nothing running. `make test-integration` adds the database tests; step 7 explains `-p 1` and `-tags`.

## Step 3: unit tests for the rules
<!-- bite: e8f2f046-fa09-420a-8e12-ce9b70776e90 -->

You wrote the first ones in [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]], and [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]'s practice gave the orders service a `fakeStore`. Here's the place rule tested properly, as one table, in `internal/orders/service_test.go`:

```go
func TestPlace(t *testing.T) {
	ada := int64(1)
	tests := []struct {
		name    string
		hour    int
		in      NewOrder
		store   error // what the fake store should fail with, if anything
		want    money.Kobo
		wantErr error
	}{
		{name: "charges price times quantity", hour: 12, in: NewOrder{DishID: 2, Quantity: 3}, want: 360000},
		{name: "before opening", hour: 6, in: NewOrder{DishID: 2, Quantity: 1}, wantErr: ErrShopClosed},
		{name: "after closing", hour: 21, in: NewOrder{DishID: 2, Quantity: 1}, wantErr: ErrShopClosed},
		{name: "too many plates", hour: 12, in: NewOrder{DishID: 2, Quantity: 21}, wantErr: ErrBadQuantity},
		{name: "a finished dish", hour: 12, in: NewOrder{DishID: 9, Quantity: 1}, wantErr: ErrDishUnavailable},
		{name: "no such dish", hour: 12, in: NewOrder{DishID: 404, Quantity: 1}, wantErr: menu.ErrDishNotFound},
		{name: "the store runs out", hour: 12, in: NewOrder{DishID: 2, Quantity: 1},
			store: ErrNotEnoughPortions, wantErr: ErrNotEnoughPortions},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			svc, err := NewService(&fakeStore{fail: tt.store}, testMenu, clockAt(tt.hour))
			if err != nil {
				t.Fatal(err)
			}

			order, err := svc.Place(t.Context(), &ada, tt.in)

			if !errors.Is(err, tt.wantErr) {
				t.Fatalf("error = %v, want %v", err, tt.wantErr)
			}
			if err == nil && order.Total != tt.want {
				t.Errorf("total = %d, want %d", order.Total, tt.want)
			}
		})
	}
}
```

Look at the shape every row has:

(`fakeStore` from [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]'s practice gets one more field, `fail error`: when it's set, `PlaceTakingPortions` returns it, so a row can make the store run out.)

1. **Arrange**: a fresh service, fake store and clock for **every** row. Nothing one row does can leak into the next. Tests that depend on each other's leftovers are the biggest cause of flaky tests.
2. **Act**: one call, `svc.Place(...)`.
3. **Assert**: `errors.Is(err, tt.wantErr)` works for both kinds of row. When `wantErr` is `nil`, `errors.Is(err, nil)` is true only if `err` is `nil` too. When it's a sentinel, it's true if `err` is that error, or wraps it.

The names read as the rules: "charges price times quantity", "too many plates". A failing row tells you which rule broke, in words:

```text
--- FAIL: TestPlace/after_closing
    service_test.go:41: error = <nil>, want the shop is closed; Mama Put opens at 7am
```

Notice what's being tested: **behaviour**. "Placing 21 plates is refused." Not "the service called `Get` once and then `PlaceTakingPortions` once". The first survives every tidy-up of the code; the second breaks every time, while the behaviour stays the same. That's why Go programmers prefer fakes to mocks: a fake *does* the job in a simple way, so the test can only check what came out.

## Step 4: the whole app, in memory
<!-- bite: fcfb5e2c-5569-4146-9151-d468063f6796 -->

Unit tests can't see mistakes like "`Authenticate` is outside `RequestID` in the chain" or "`POST /v2/orders` forgot `RequireUser`". For that, send real requests through the real app.

This is what [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]]' `app.New(Deps)` was for. A test can build the whole app, exactly as `run` does, with in-memory pieces instead of Postgres. [[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-2|API Docs with OpenAPI 2]]'s contract test did it once, in a test file. Now it gets a package of its own, so every test in every package can use it: `internal/apptest`.

## Seeing the whole app in memory
<!-- bite: 3f346e58-1cb5-4768-97a2-90bc8797d3f8 -->

What `apptest` builds, and how a request travels with no port listening.

![apptest.New builds the real app through the same app.New(Deps) as run, but with in-memory stores (MemoryUsers, MemoryOrders and friends: a map behind a mutex) behind the same interfaces; a test sends requests with httptest.NewRequest straight to ServeHTTP and reads status, headers and body from the recorder — routing, middleware order and guards all under test, nothing on a port](../../../images/nh-apptest.svg)

`internal/apptest/apptest.go`:

```go
// Package apptest builds the whole app with in-memory stores, for tests.
// Only _test.go files may import it.
package apptest

import (
	"bytes"
	"encoding/json"
	"io"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync"
	"testing"
	"time"

	"mamaput/internal/app"
	"mamaput/internal/auth"
	"mamaput/internal/httpx"
	"mamaput/internal/menu"
	"mamaput/internal/orders"
)

type App struct {
	Handler http.Handler
	Tokens  *auth.Tokens
	Users   *MemoryUsers
	Clock   *Clock
}

// Clock is a clock the test moves by hand.
type Clock struct {
	mu  sync.Mutex
	now time.Time
}

func (c *Clock) Now() time.Time { c.mu.Lock(); defer c.mu.Unlock(); return c.now }

func (c *Clock) Advance(d time.Duration) { c.mu.Lock(); defer c.mu.Unlock(); c.now = c.now.Add(d) }

// New builds the app. The clock starts at 1pm in Lagos, when the shop is open.
func New(t *testing.T) *App {
	t.Helper()
	clock := &Clock{now: time.Date(2026, 11, 23, 12, 0, 0, 0, time.UTC)}
	must := func(err error) {
		t.Helper()
		if err != nil {
			t.Fatal(err)
		}
	}

	tokens, err := auth.NewTokens("test-secret-that-is-long-enough-for-hs256", clock.Now)
	must(err)
	users := NewMemoryUsers()
	authSvc, err := auth.NewService(users, NewMemoryRefreshTokens(), tokens,
		auth.Argon2{Memory: 64, Time: 1, Threads: 1}, clock.Now)
	must(err)

	dishes := menu.NewMemoryStore(SeedDishes())
	menuSvc := menu.NewService(dishes)
	orderSvc, err := orders.NewService(NewMemoryOrders(dishes), menuSvc, clock.Now)
	must(err)
	photos, err := menu.OpenPhotos(t.TempDir())
	must(err)

	handler := app.New(app.Deps{
		Logger:       slog.New(slog.NewTextHandler(io.Discard, nil)),
		Menu:         menuSvc,
		Orders:       orderSvc,
		Auth:         authSvc,
		Tokens:       tokens,
		Photos:       photos,
		Idempotency:  NewMemoryIdempotency(),
		GeneralLimit: httpx.NewLimiters(10_000, time.Millisecond),
		ClientIP:     httpx.ClientIP(0),
		V1Policy:     httpx.DeprecationPolicy{ /* as in run, with Now: clock.Now */ },
	})
	return &App{Handler: handler, Tokens: tokens, Users: users, Clock: clock}
}

// Login makes a user with this role and signs a token for them, skipping /login.
func (a *App) Login(t *testing.T, role auth.Role) string {
	t.Helper()
	u := a.Users.Add(role)
	tok, err := a.Tokens.Sign(auth.Identity{UserID: u.ID, Role: role})
	if err != nil {
		t.Fatal(err)
	}
	return tok
}

type Option func(*http.Request)

func Token(tok string) Option { return func(r *http.Request) { r.Header.Set("Authorization", "Bearer "+tok) } }
func Key(key string) Option   { return func(r *http.Request) { r.Header.Set("Idempotency-Key", key) } }

// Do sends one request through the app. body may be nil, a string (sent as-is) or anything to encode.
func (a *App) Do(t *testing.T, method, path string, body any, opts ...Option) *httptest.ResponseRecorder {
	t.Helper()
	var r io.Reader
	switch b := body.(type) {
	case nil:
	case string:
		r = strings.NewReader(b)
	default:
		data, err := json.Marshal(b)
		if err != nil {
			t.Fatal(err)
		}
		r = bytes.NewReader(data)
	}
	req := httptest.NewRequest(method, path, r)
	if body != nil {
		req.Header.Set("Content-Type", "application/json")
	}
	for _, opt := range opts {
		opt(req)
	}
	rec := httptest.NewRecorder()
	a.Handler.ServeHTTP(rec, req)
	return rec
}

// Decode reads a JSON response body into T, or fails the test.
func Decode[T any](t *testing.T, rec *httptest.ResponseRecorder) T {
	t.Helper()
	var v T
	if err := json.Unmarshal(rec.Body.Bytes(), &v); err != nil {
		t.Fatalf("decode %q: %v", rec.Body.String(), err)
	}
	return v
}

type Problem struct {
	Status int    `json:"status"`
	Code   string `json:"code"`
	Errors []struct {
		Field string `json:"field"`
	} `json:"errors"`
}
```

Three shortcuts make these tests fast and focused:

1. **A real argon2, made cheap.** `Argon2{Memory: 64, Time: 1, Threads: 1}` is the same code as production, with 64 KiB instead of 19 MiB. Each hash takes microseconds instead of tens of milliseconds, and nothing about *how* passwords are checked changes. No fake hasher needed.
2. **`Login` signs a token directly**, instead of going through `/v2/auth/login`. The auth routes have their own tests; every other test just needs "a logged-in customer".
3. **A clock the test controls.** `a.Clock.Advance(16 * time.Minute)` makes every token signed so far expire, with no waiting. And the tests pass at 3am, which is when the shop would be closed for real.

`apptest` is a normal package, not a `_test.go` file, so any package's tests can import it. That also means production code *could* import it by mistake, and then fake stores would be in the real program. Check it never happens:

```bash
go list -deps ./cmd/api | grep apptest
```

It should print nothing. [[backend/frameworks/net-http/08-production/092-ci-and-deployment-1|CI and Deployment 1]] puts that line in CI.

The in-memory stores live in `apptest` too: `MemoryUsers`, `MemoryRefreshTokens`, `MemoryOrders` and `MemoryIdempotency`. Each is a map behind a mutex, satisfying the store interface from its package. Here's one, `internal/apptest/users.go`:

```go
type MemoryUsers struct {
	mu    sync.Mutex
	users map[int64]auth.User
	next  int64
}

func NewMemoryUsers() *MemoryUsers { return &MemoryUsers{users: map[int64]auth.User{}} }

func (m *MemoryUsers) Create(ctx context.Context, email, name, hash string) (auth.User, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	for _, u := range m.users {
		if strings.EqualFold(u.Email, email) {
			return auth.User{}, auth.ErrEmailTaken
		}
	}
	m.next++
	u := auth.User{ID: m.next, Email: email, Name: name, PasswordHash: hash, Role: auth.RoleCustomer}
	m.users[u.ID] = u
	return u, nil
}

// Add makes a user with a role, for Login.
func (m *MemoryUsers) Add(role auth.Role) auth.User {
	u, _ := m.Create(context.Background(), fmt.Sprintf("%s-%d@test.example", role, m.next+1), string(role), "x")
	m.mu.Lock()
	defer m.mu.Unlock()
	u.Role = role
	m.users[u.ID] = u
	return u
}

// FindByEmail, Find and SetRole follow the same pattern.
```

Notice the fake keeps the **rules** the real store has: `ErrEmailTaken` for an email that differs only in case, just as the `lower(email)` index does. A fake that's more forgiving than the real thing lets tests pass that production would fail. Step 8 makes sure they stay the same.

Now, real requests. `internal/orders/handlers_test.go`, in `package orders_test`:

```go
package orders_test

import (
	"net/http"
	"net/http/httptest"
	"testing"

	"mamaput/internal/apptest"
	"mamaput/internal/auth"
)

func TestPlaceNeedsALogin(t *testing.T) {
	a := apptest.New(t)
	rec := a.Do(t, "POST", "/v2/orders", map[string]any{"dishId": "1", "quantity": 1},
		apptest.Key("test-key-0001"))

	if rec.Code != http.StatusUnauthorized {
		t.Fatalf("status = %d, want 401", rec.Code)
	}
	if got := rec.Header().Get("Content-Type"); got != "application/problem+json" {
		t.Errorf("Content-Type = %q", got)
	}
	if rec.Header().Get("WWW-Authenticate") == "" {
		t.Error("no WWW-Authenticate header")
	}
	if p := apptest.Decode[apptest.Problem](t, rec); p.Code != "login-required" {
		t.Errorf("code = %q, want login-required", p.Code)
	}
}

func TestPlaceIsReplayedForTheSameKey(t *testing.T) {
	a := apptest.New(t)
	tok := a.Login(t, auth.RoleCustomer)
	send := func() *httptest.ResponseRecorder {
		return a.Do(t, "POST", "/v2/orders", map[string]any{"dishId": "1", "quantity": 2},
			apptest.Token(tok), apptest.Key("test-key-0002"))
	}
	type placed struct {
		Data struct {
			ID string `json:"id"`
		} `json:"data"`
	}

	first, second := send(), send()

	if first.Code != 201 || second.Code != 201 {
		t.Fatalf("statuses = %d, %d, want 201, 201", first.Code, second.Code)
	}
	if second.Header().Get("Idempotent-Replayed") != "true" {
		t.Error("second answer was not a replay")
	}
	if x, y := apptest.Decode[placed](t, first), apptest.Decode[placed](t, second); x.Data.ID != y.Data.ID {
		t.Errorf("order IDs %s and %s, want the same", x.Data.ID, y.Data.ID)
	}
}

func TestPlaceListsEveryProblem(t *testing.T) {
	a := apptest.New(t)
	tok := a.Login(t, auth.RoleCustomer)
	rec := a.Do(t, "POST", "/v2/orders", `{"quantity":"two"}`, apptest.Token(tok), apptest.Key("test-key-0003"))

	p := apptest.Decode[apptest.Problem](t, rec)
	if rec.Code != 400 || p.Code != "invalid-fields" {
		t.Fatalf("got %d %s, want 400 invalid-fields", rec.Code, p.Code)
	}
}
```

`a.Do` hands each request straight to the app's `ServeHTTP`. Nothing listens on a port, so tests never fight over port 8080, and every test gets its own app, its own stores and its own clock, so they can run in parallel safely. `httptest.NewRecorder` collects what the app wrote; `rec.Code`, `rec.Header()` and `rec.Body` are what a client would have received.

(The third test sends a **string**, `{"quantity":"two"}`, so it can send JSON that no Go struct would produce. Testing bad input means sending bad input.)

When you need a real network, say to test code that *calls* an HTTP API, `httptest.NewServer(handler)` starts a real server on a random free port and gives you its URL. [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]] uses it to stand in for Paystack.

## The Go in this lesson
<!-- bite: 471d7701-2045-4b36-83e8-b1069d05632c -->

1. **`errors.Is(err, tt.wantErr)`** when `wantErr` may be `nil`: `errors.Is(nil, nil)` is true and `errors.Is(someErr, nil)` is false, so one line checks both "no error wanted" and "this error wanted".
2. **`t.Helper()`**: Marks a function as a helper, so failures inside it are reported at the caller's line.
3. **`t.Context()`** (Go 1.24): A context cancelled just before the test's cleanup runs.
4. **`t.Parallel()`**: Pauses this test until the non-parallel ones are done, then runs it alongside the other parallel tests.
5. **A function returning an `Option`** (`Token(tok)`, `Key(key)`): The functional-options pattern from [[backend/frameworks/net-http/04-who-can-do-what/026-authentication-2|Authentication 2]], used to keep `Do`'s signature short.
6. **`func Decode[T any](t *testing.T, rec ...) T`**: A generic test helper. `apptest.Decode[apptest.Problem](t, rec)` says which type to decode into.

## Check your understanding
<!-- bite: 03718f25-de2a-4011-ab95-21ab23a75e48 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4a1b0bd9-c8c2-46f7-af16-8330a3ef4b8a" -->
   A bug: `POST /v2/orders` forgot its `RequireUser` guard. Which kind of test catches it?

   - [x] An HTTP test through the whole app — it sees the missing guard as a 201 instead of a 401
   - [ ] A unit test of the orders service, which never sees routes
   - [ ] The contract test, if the spec lists the 401
   - [ ] A coverage report, which turns red at the guard

   <details><summary>Answer</summary>

   An HTTP test. The service is fine; the wiring is wrong. Only sending a real request through routing, middleware and guards can see it — which is why most of these tests are HTTP tests through `apptest`, fast and pointing straight at the route.

   </details>

2. <!-- q: open id="1ade270e-2146-4c14-8519-51162d20d3fc" -->
   Why does every row of `TestPlace` build a fresh service, fake store and clock, instead of sharing one?

   <details><summary>Answer</summary>

   So nothing one row does can leak into the next. A shared store would carry portions and orders between rows, making outcomes depend on run order — the biggest cause of flaky tests. Fresh state per row (and per test) is what makes `-shuffle=on` and running one row alone safe.

   </details>

3. <!-- q: open id="92a9d9e1-74d6-41d5-bf98-8e967083ba6a" -->
   "The service called `Get` once, then `PlaceTakingPortions` once" — why is that a bad test, when "placing 21 plates is refused" is a good one?

   <details><summary>Answer</summary>

   The first checks wiring; the second checks behaviour. Tidy the service's internals and the wiring test breaks while the behaviour — what customers experience — is unchanged. Fakes (a store that does the job simply) let tests check only what came out, so they survive refactors. That's why Go programmers prefer fakes to mocks.

   </details>

4. <!-- q: open id="ccee507b-d44a-4f6d-85c8-92b5bbeb485d" -->
   A test passes when run alone, and fails in the full suite. What are `-shuffle=on` and `-count=1` for, here?

   <details><summary>Answer</summary>

   `-shuffle=on` runs tests in random order (and prints the seed), catching tests that secretly depend on another test running first. `-count=1` defeats Go's result cache, which would otherwise skip re-running a package that "hasn't changed" — including the run where a flaky shared-state bug actually fires.

   </details>

5. <!-- q: open id="93c42536-ae20-4f92-9a91-a0d4f4627834" -->
   Why does the test suite run with `-race` on every run, not just when you remember?

   <details><summary>Answer</summary>

   Because races show up under the detector when they barely show at all without it — and every request runs in its own goroutine, so shared state (the menu store's mutex, a `Limiters` map) is exactly where production races will be. A data race in a test is a data race in production; `make test` puts it in the Makefile so nobody has to remember.

   </details>

## Before moving on
<!-- bite: f2c872ae-beee-4910-a529-fa83912f9c2b -->

The rules now have tests that run in seconds: one table for the place rule, fresh state per row, and a whole app in memory that any package's tests can drive with real requests and no port. Change a line tomorrow and `make test` re-tastes every pot.

**Next:** [[backend/frameworks/net-http/04-who-can-do-what/035-testing-2|Testing 2: Permissions, Contracts and a Real Database]]. The policy as a table through the real app, middleware tested alone, the last-plate race against real Postgres, and one set of store tests holding fake and real stores to the same promises.

## Related
<!-- bite: 1ff5f692-52f1-45ff-9f27-da410e785ec2 -->

- [[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-2|Previous: Idempotency 2: Replays, Races and a Database Backstop]]
- [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] — your first table-driven tests, and the clock these tests set
- [[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-2|API Docs with OpenAPI 2]] — the contract test `apptest` now generalises
- [[backend/frameworks/express/04-who-can-do-what/033-testing-1|The same lesson in Express]] — `node:test` and supertest

## About this lesson
<!-- bite: 4541c31f-edfb-452e-bf48-f29860c66233 -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, pictures, quiz) without running the code again.
- **Level:** Intermediate. Lesson 34, part 1 of 2 on testing, in [[backend/frameworks/net-http/index|net/http]]. Covers choosing which tests to write (the pyramid), what `go test` gives you (subtests, helpers, cleanup, `t.Context`, `-race`, `-shuffle`, coverage), table-driven unit tests with fakes checking behaviour, and an `apptest` package that builds the whole app in memory for `httptest`. Written for Go 1.24 or later.
- **History:** split from the old lesson *Testing* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11.
