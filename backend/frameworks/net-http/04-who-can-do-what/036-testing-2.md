---
id: b677d375-dce3-4940-8378-27a62d2fe977
---

# Testing 2: Permissions, Contracts and a Real Database

**An integration test runs your code together with a real outside system — here, a real Postgres — so the SQL, constraints, transactions and races are the production ones, not a fake's idea of them.**

## Before you start
<!-- bite: 35f2a662-4301-4233-86ce-9285f08996ed -->

You should have:

1. Finished [[backend/frameworks/net-http/04-who-can-do-what/035-testing-1|Testing 1: Unit and HTTP Tests]], so `apptest` builds the whole app in memory and table-driven unit tests exist.
2. Read [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-1|Authorization 1]]'s policy table, if the permissions rows need refreshing.

After this lesson you will be able to:

1. Test the policy as a table through the real app, route by route.
2. Run integration tests against a real Postgres behind a build tag, guarded to a `_test` database and serialised with `-p 1`.
3. Hold fake and real stores to one set of contract tests, so the fakes cannot be kinder than production.

## What an integration test is
<!-- bite: 0d5c93d8-dc2a-42a4-965e-22a989cdbc41 -->

Part 1 tested rules and whole-app requests in memory. But a fake store can't prove a `WHERE` clause, a race against real Postgres, or that every guarded route is in the permissions table. So what do the last, slowest tests pin down? Integration tests are slower and fewer, written for exactly the things only the real thing can show. This is part 2 of 2.

## Where we stopped
<!-- bite: 1d06b2ba-3d43-4032-8e5b-8a3518ff45e4 -->

Testing 1 ended with `apptest` driving the whole app in memory and the place rule as one table. Everything since — guards, uploads, idempotency keys — runs there. What it cannot show: whether the permissions table and the routes still agree, whether twenty goroutines really get five plates from Postgres, or whether the memory stores tell the truth.

## Step 5: a table of permissions
<!-- bite: deacc1a4-c41b-4841-997a-23b3324c2e0f -->

Authorization has many combinations (three roles, many routes) and it's easy to get one corner wrong. Write them as a table, and let one loop test them all. `internal/app/permissions_test.go`:

```go
package app_test

import (
	"testing"

	"mamaput/internal/apptest"
	"mamaput/internal/auth"
)

func TestPermissions(t *testing.T) {
	newDish := map[string]any{"name": "Puff puff", "price": map[string]any{"amount": 20000, "currency": "NGN"}}
	tests := []struct {
		role   auth.Role
		method string
		path   string
		body   any
		want   int
	}{
		{auth.RoleCustomer, "POST", "/v2/menu", newDish, 403},
		{auth.RoleStaff, "POST", "/v2/menu", newDish, 201},
		{auth.RoleCustomer, "DELETE", "/v2/menu/1", nil, 403},
		{auth.RoleStaff, "DELETE", "/v2/menu/1", nil, 204},
		{auth.RoleCustomer, "PATCH", "/v2/orders/1/status", map[string]any{"status": "ready"}, 403},
		{auth.RoleStaff, "PATCH", "/v2/orders/1/status", map[string]any{"status": "ready"}, 200},
		{auth.RoleCustomer, "GET", "/v2/orders/1", nil, 404}, // somebody else's order
		{auth.RoleStaff, "GET", "/v2/orders/1", nil, 200},
		{auth.RoleStaff, "PATCH", "/v2/admin/users/1/role", map[string]any{"role": "staff"}, 403},
		{auth.RoleAdmin, "PATCH", "/v2/admin/users/1/role", map[string]any{"role": "staff"}, 200},
	}
	for _, tt := range tests {
		t.Run(string(tt.role)+" "+tt.method+" "+tt.path, func(t *testing.T) {
			t.Parallel()
			a := apptest.New(t)
			a.PlaceOrder(t) // order 1, belonging to its own customer (user 1)

			rec := a.Do(t, tt.method, tt.path, tt.body, apptest.Token(a.Login(t, tt.role)))

			if rec.Code != tt.want {
				t.Errorf("status = %d, want %d: %s", rec.Code, tt.want, rec.Body.String())
			}
		})
	}
}
```

Each row becomes its own subtest, with a readable name like `customer_DELETE_/v2/menu/1`. The table *is* the policy from [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-1|Authorization 1]], checked against the running app, routes, guards and services all together. Add a route, add a row.

`t.Parallel()` lets the rows run at the same time. That's safe because each builds its own `apptest.New(t)` and shares nothing. (`a.PlaceOrder` is a small helper: log in a customer and place an order for them. Write it in `apptest`.) The body is a sensible valid one for each route, so the test checks **permission**, not validation.

[[backend/frameworks/net-http/03-designing-the-api-properly/025-api-docs-2|API Docs with OpenAPI 2]]'s contract test moves here too. Its `newTestApp(t)` becomes `apptest.New(t).Handler`, and it now runs with logins, so add authorised requests to its list: `POST /v2/orders` as a customer, `PATCH /v2/orders/1/status` as staff, and the 401, 403 and 404 problems. The spec documents errors; the test checks them.

## Step 6: testing a middleware on its own
<!-- bite: 69e35f7d-a865-4424-acaf-5495d7e9be02 -->

Some middleware is easier to test alone than through the whole app. [[backend/frameworks/net-http/04-who-can-do-what/031-security-1|Security 1]]'s `ClientIP` is pure logic; a table says it all:

```go
func TestClientIP(t *testing.T) {
	tests := []struct {
		name   string
		hops   int
		remote string
		xff    string
		want   string
	}{
		{"no proxy", 0, "203.0.113.7:5000", "", "203.0.113.7"},
		{"no proxy ignores the header", 0, "203.0.113.7:5000", "6.6.6.6", "203.0.113.7"},
		{"one proxy takes the last", 1, "10.0.0.1:5000", "6.6.6.6, 203.0.113.7", "203.0.113.7"},
		{"IPv6 grouped by /64", 0, "[2001:db8:1:2:3:4:5:6]:443", "", "2001:db8:1:2::/64"},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := httptest.NewRequest("GET", "/", nil)
			r.RemoteAddr = tt.remote
			if tt.xff != "" {
				r.Header.Set("X-Forwarded-For", tt.xff)
			}
			if got := ClientIP(tt.hops)(r); got != tt.want {
				t.Errorf("ClientIP = %q, want %q", got, tt.want)
			}
		})
	}
}
```

The second row is the one that matters most: it's the attack. A test for a security rule should always include the attempt to break it.

For middleware that wraps a handler, give it a tiny handler that records whether it ran:

```go
func TestCORSAnswersPreflightsItself(t *testing.T) {
	reached := false
	next := http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { reached = true })
	h := CORS(CORSPolicy{Origins: []string{"https://kitchen.mamaput.example"}})(next)

	r := httptest.NewRequest("OPTIONS", "/v2/orders", nil)
	r.Header.Set("Origin", "https://kitchen.mamaput.example")
	r.Header.Set("Access-Control-Request-Method", "POST")
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, r)

	if rec.Code != 204 || reached {
		t.Fatalf("status %d, reached the mux: %v; want 204 and false", rec.Code, reached)
	}
	if rec.Header().Get("Access-Control-Allow-Origin") != "https://kitchen.mamaput.example" {
		t.Error("allowed origin not echoed")
	}
}
```

## Step 7: integration tests on a real database
<!-- bite: 638ea3ab-80c7-4dc3-a7ab-52f606c631c1 -->

Some bugs only exist in SQL: a typo in a column name, a missing constraint, a race. For those, nothing replaces a real Postgres.

**A separate database**, so tests can't touch your development data:

```bash
docker exec -it mama-put-db createdb -U postgres mama_put_test
```

In `.env`:

```text
TEST_DATABASE_URL=postgres://postgres:mamaput@localhost:5432/mama_put_test
```

**A helper that refuses the wrong database.** `internal/dbtest/dbtest.go`:

```go
//go:build integration

// Package dbtest gives integration tests a clean, migrated test database.
package dbtest

import (
	"context"
	"net/url"
	"os"
	"strings"
	"testing"

	"github.com/jackc/pgx/v5/pgxpool"

	"mamaput/internal/db"
	"mamaput/migrations"
)

func Open(t *testing.T) *pgxpool.Pool {
	t.Helper()
	dsn := os.Getenv("TEST_DATABASE_URL")
	if dsn == "" {
		t.Skip("TEST_DATABASE_URL is not set")
	}
	u, err := url.Parse(dsn)
	if err != nil || !strings.HasSuffix(u.Path, "_test") {
		t.Fatalf("TEST_DATABASE_URL must name a database ending in _test, got %q", u.Path)
	}

	pool, err := db.Open(t.Context(), dsn)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(pool.Close)
	if err := db.Migrate(t.Context(), pool, migrations.FS); err != nil {
		t.Fatal(err)
	}

	_, err = pool.Exec(t.Context(), `TRUNCATE idempotency_keys, refresh_tokens, orders, users, dishes
		RESTART IDENTITY CASCADE`)
	if err != nil {
		t.Fatal(err)
	}
	return pool
}
```

Read it from the top:

1. **`//go:build integration`**: a build tag. This file, and every test file with the same line, is left out unless you run `go test -tags integration`. So `make test` never needs a database, and `make test-integration` adds these.
2. **`t.Skip`** if there's no test database at all: the test is reported as skipped, not failed, so a teammate without Docker still gets a clean `make test-integration` with a clear note.
3. **The name check.** `TRUNCATE` empties tables. Pointed at your real database by a typo in `.env`, that's every customer and every order gone. So the helper refuses to run unless the database's name ends in `_test`. Five lines that stop a disaster.
4. **`TRUNCATE ... RESTART IDENTITY CASCADE`** empties the tables and resets IDs to 1, so every test starts from the same clean state.
5. **`t.Cleanup(pool.Close)`** closes the pool when the test ends, whatever happens.

**Why `-p 1`?** `go test ./...` normally tests several **packages at once**, each in its own process. Two packages' integration tests would then `TRUNCATE` the same database at the same time, and wipe each other's data mid-test: the flakiest kind of failure. `-p 1` runs one package at a time. (Bigger projects give each package its own database, or each test its own schema, so they can run in parallel. Start simple.)

Now the test that matters most, the last plate from [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]], in `internal/orders/postgres_test.go`:

```go
//go:build integration

package orders_test

import (
	"errors"
	"fmt"
	"sync"
	"testing"

	"mamaput/internal/dbtest"
	"mamaput/internal/orders"
)

func TestTwentyCustomersRaceForFivePortions(t *testing.T) {
	pool := dbtest.Open(t)
	ctx := t.Context()
	_, err := pool.Exec(ctx, `
		INSERT INTO dishes (name, price_kobo, available, portions_left) VALUES ('Jollof rice', 150000, true, 5);
		INSERT INTO users (email, name, password_hash) VALUES ('ada@test.example', 'Ada', 'x');`)
	if err != nil {
		t.Fatal(err)
	}
	store := orders.NewPostgresStore(pool)
	ada := int64(1)

	var wg sync.WaitGroup
	results := make(chan error, 20)
	for i := range 20 {
		wg.Add(1)
		go func() {
			defer wg.Done()
			_, err := store.PlaceTakingPortions(ctx, &ada, orders.NewOrder{
				DishID: 1, Quantity: 1, IdempotencyKey: fmt.Sprintf("race-%02d", i),
			})
			results <- err
		}()
	}
	wg.Wait()
	close(results)

	placed, refused := 0, 0
	for err := range results {
		switch {
		case err == nil:
			placed++
		case errors.Is(err, orders.ErrNotEnoughPortions):
			refused++
		default:
			t.Errorf("unexpected error: %v", err)
		}
	}
	if placed != 5 || refused != 15 {
		t.Errorf("placed %d, refused %d; want 5 and 15", placed, refused)
	}

	var left int
	if err := pool.QueryRow(ctx, "SELECT portions_left FROM dishes WHERE id = 1").Scan(&left); err != nil {
		t.Fatal(err)
	}
	if left != 0 {
		t.Errorf("portions left = %d, want 0", left)
	}
}
```

Twenty goroutines start at once, each with its own connection from the pool, so they really do race inside Postgres. The channel collects every answer; `wg.Wait()` waits for all twenty; `close(results)` lets the `range` loop end. If anyone ever "simplifies" `PlaceTakingPortions` into "read the portions, check them in Go, then update", this test fails. That's what tests are for: they remember *why* the code looks the way it does, long after everyone has forgotten.

Write the same kind of test for the idempotency layer from [[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency 1]]: twenty goroutines, **one** key, and exactly one row in `orders` afterwards.

```bash
make test-integration
```

## Seeing one set of tests, run twice
<!-- bite: 4b166a12-cc3a-4cba-82a8-e08af7e3c1b6 -->

Why the fakes get held to the real stores' promises.

![One set of auth store tests (authtest) runs against both stores: MemoryUsers, the fake every HTTP test uses, and PostgresUsers behind the integration build tag. A fake kinder than reality — comparing emails with == where Postgres's index is on lower(email) — fails the same 'email taken whatever its case' test here, so HTTP tests cannot pass against an app that does not exist](../../../images/nh-store-contract.svg)

## Step 8: one set of tests for the fake and the real store
<!-- bite: bb5b8382-ab93-48fa-a714-ba027a90c148 -->

The HTTP tests trust `apptest`'s memory stores to behave like the Postgres ones. If the fake accepts something the database refuses (an email that differs only in case, a status that skips a step), tests pass that production fails. So write the store's promises down **once**, and run them against both.

`internal/auth/authtest/users.go`:

```go
// Package authtest holds tests every auth.Users store must pass.
package authtest

import (
	"errors"
	"testing"

	"mamaput/internal/auth"
)

// Users checks the promises of an auth.Users store. newStore must return an empty one.
func Users(t *testing.T, newStore func(t *testing.T) auth.Users) {
	t.Run("an email is taken whatever its case", func(t *testing.T) {
		s := newStore(t)
		if _, err := s.Create(t.Context(), "ada@example.com", "Ada", "h"); err != nil {
			t.Fatal(err)
		}
		_, err := s.Create(t.Context(), "ADA@example.com", "Ada again", "h")
		if !errors.Is(err, auth.ErrEmailTaken) {
			t.Errorf("error = %v, want ErrEmailTaken", err)
		}
	})
	t.Run("find by email ignores case", func(t *testing.T) {
		s := newStore(t)
		made, _ := s.Create(t.Context(), "bayo@example.com", "Bayo", "h")
		got, err := s.FindByEmail(t.Context(), "Bayo@Example.com")
		if err != nil || got.ID != made.ID {
			t.Errorf("got %v, %v; want user %d", got, err, made.ID)
		}
	})
	t.Run("a missing user is ErrUserNotFound", func(t *testing.T) {
		_, err := newStore(t).Find(t.Context(), 999)
		if !errors.Is(err, auth.ErrUserNotFound) {
			t.Errorf("error = %v, want ErrUserNotFound", err)
		}
	})
}
```

Then two tiny tests call it, one for each store. The Postgres one must be in `package auth_test`, the external test package: `authtest` imports `auth`, so a test *inside* `auth` importing `authtest` would be an import cycle.


```go
// internal/apptest/users_test.go
func TestMemoryUsers(t *testing.T) {
	authtest.Users(t, func(*testing.T) auth.Users { return apptest.NewMemoryUsers() })
}
```

```go
//go:build integration

// internal/auth/postgres_test.go
package auth_test

func TestPostgresUsers(t *testing.T) {
	authtest.Users(t, func(t *testing.T) auth.Users { return auth.NewPostgresUsers(dbtest.Open(t)) })
}
```

Now the fake and the real store are held to exactly the same promises. Change a rule in one, and the other's test fails until they agree again. Do the same for the menu, orders, refresh tokens and idempotency stores. These shared tests are sometimes called **store contract tests**: the contract between a store interface and everything that implements it.

## Step 9: what makes tests trustworthy
<!-- bite: 3052622c-cf73-412d-8211-a8348b8138c3 -->

1. **Independent.** Every test builds its own state. Run them in any order (`-shuffle=on`), or one alone (`-run`), and they pass the same.
2. **Deterministic.** No real clocks and no randomness you can't control. The clock is a dependency ([[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]]), so a test sets it. For code with real waiting in it, timers and tickers, Go 1.25's `testing/synctest` runs it on a fake clock that jumps ahead instantly.
3. **Testing behaviour, not wiring.** "21 plates is refused" survives a refactor. "The service called `Get` once" breaks every time you tidy the code.
4. **One reason to fail.** A test that checks ten things tells you less when it fails than ten small tests. Table rows give you that for free.
5. **The attack is a test case.** Every security rule gets a row that tries to break it: the faked `X-Forwarded-For`, the changed token, Bayo's order ID.
6. **A test for every bug.** When something breaks in production, first write the test that fails *because* of the bug, then fix it. That bug can never come back silently.
7. **`-race` always.** It's slower, and worth it. [[backend/frameworks/net-http/08-production/093-ci-and-deployment-1|CI and Deployment 1]] runs it on every push.

How much is enough? Don't chase a coverage number. Look at what was never run:

```bash
go test -coverprofile=cover.out ./...
go tool cover -html=cover.out
```

The second command opens a page in your browser with every line coloured: green ran, red didn't. Look at the red and ask "is any of this a rule or a security check?". An untested error branch in `auth.Service.Refresh` matters far more than an untested log line. (Add `cover.out` to `.gitignore`.)

## The Go in this lesson
<!-- bite: f3f154d9-a278-4ece-821b-42eec3d540d6 -->

1. **`t.Skip(reason)`**: Stops the test and reports it as skipped, not failed.
2. **`//go:build integration`**: A build constraint. It must be the first line, followed by a blank line. `go test -tags integration` includes the file.
3. **`package orders_test`**: An **external test package**, in the same folder. It can only use exported names, like a real caller.
4. **`body.(type)` in a `switch`**: A **type switch**: each `case` checks what type the `any` really holds, and inside the case `b` has that type.
5. **`for i := range 20`** (Go 1.22): Counts `i` from 0 to 19. Since Go 1.22, each turn of the loop has its own `i`, so each goroutine sees its own number.
6. **`sync.WaitGroup`** with **`Add`**, **`Done`** and **`Wait`**: Counts running goroutines; `Wait` blocks until the count is back to zero.
7. **A buffered channel, `make(chan error, 20)`**: Holds up to 20 values without anyone reading yet, so no goroutine blocks on sending. `close` then lets `range` finish.
8. **`go list -deps ./cmd/api`**: Lists every package the program is built from. A quick way to check what's really inside a binary.
9. **`go tool cover -html=cover.out`**: Shows a coverage profile as a coloured page of your code.

## Your project so far
<!-- bite: f123005a-013a-44d3-abf2-0cfce21814c9 -->

```text
mama-put/
├── Makefile                       ← test (-race -shuffle=on), test-integration (-p 1 -tags integration)
├── .env                           ← TEST_DATABASE_URL (a database ending in _test)
├── .gitignore                     ← cover.out
└── internal/
    ├── apptest/                   ← NEW: the whole app in memory, for tests only
    │   ├── apptest.go             ← New, Clock, Login, Do, Token, Key, Decode, Problem, PlaceOrder
    │   ├── users.go               ← MemoryUsers (and refresh tokens, orders, idempotency alongside)
    │   ├── seed.go                ← SeedDishes
    │   └── users_test.go          ← the memory stores pass the store contract tests
    ├── dbtest/
    │   └── dbtest.go              ← NEW (integration): Open refuses non-_test databases, migrates, truncates
    ├── app/
    │   ├── contract_test.go       ← uses apptest; logged-in requests and error responses added
    │   └── permissions_test.go    ← NEW: the policy as a table, through the real app
    ├── auth/
    │   ├── authtest/users.go      ← NEW: what every Users store must do
    │   ├── postgres_test.go       ← NEW (integration): Postgres users pass the same tests
    │   ├── password_test.go
    │   ├── policy_test.go
    │   └── tokens_test.go
    ├── httpx/
    │   ├── clientip_test.go       ← NEW: including the faked header
    │   └── cors_test.go           ← NEW: preflights never reach the mux
    ├── idempotency/
    │   └── middleware_test.go     ← from Idempotency 2's practice
    └── orders/
        ├── service_test.go        ← TestPlace as one table
        ├── handlers_test.go       ← NEW: 401 as a problem, replays, every field error
        └── postgres_test.go       ← NEW (integration): the twenty-customer race
```

## Common mistakes
<!-- bite: ac79f713-95cc-48f4-bfba-857449d9f777 -->

1. **Tests that share state.** One test's leftovers become the next one's surprise. Build everything fresh in each test.
2. **Mocks that check calls.** They break on every refactor and prove nothing about behaviour. Use fakes and check results.
3. **Fakes kinder than the real thing.** Then tests pass that production fails. Run the same store tests against both.
4. **`context.Background()` everywhere in tests.** Use `t.Context()`, so nothing a test starts outlives it.
5. **Integration tests against the development database.** `TRUNCATE` will find it one day. Refuse any database not named `_test`.
6. **Packages' integration tests running at once against one database.** Use `-p 1`, or separate databases.
7. **Forgetting `-race`.** The races that matter most only show up under it.
8. **No test for the attack.** A security rule is only tested when someone tries to break it in a test.
9. **Importing `apptest` from production code.** Check with `go list -deps`.
10. **Chasing 100% coverage.** Read the red lines and test the rules and checks among them.

## Check your understanding
<!-- bite: 7ff21df8-1ab3-4448-8330-8d2d6a50d945 -->

Try each one before you open the answer.

1. <!-- q: open id="82ad6016-9597-4a12-a158-9d65ba988eee" -->
   Which kind of test catches each of these: a `WHERE` clause missing `AND available`; `POST /v2/menu` forgetting its permission guard; v2's presenter leaving out `createdAt`; a wrong shop-closing hour?

   <details><summary>Answer</summary>

   The missing `AND available`: an integration test, because only a real database runs the SQL (the fake store has its own logic). The missing guard: an HTTP test, like the permissions table. The missing `createdAt`: a test that checks values, since the contract test only checks shapes and a zero time is still a valid date; an HTTP test that decodes the answer and checks the date isn't zero catches it. The wrong closing hour: a unit test of `Place`, with the clock set.

   </details>

2. <!-- q: open id="fa991c3b-d728-4fe6-a312-a0f69b8899a5" -->
   Why does `apptest` use a real argon2 with tiny settings instead of a fake hasher?

   <details><summary>Answer</summary>

   Because it tests the real code: the same hashing, the same PHC string, the same `Verify`. Only the cost changes. A fake hasher could hide a bug in the real one, and tests would never run the real one at all.

   </details>

3. <!-- q: open id="c871b905-5853-4e94-9a2a-e133b0b7a7c2" -->
   Two packages' integration tests pass on their own and fail together. What's the likely cause, and the fix?

   <details><summary>Answer</summary>

   They `TRUNCATE` the same test database at the same time, because `go test ./...` runs packages in parallel. Run them with `-p 1`, or give each package its own database.

   </details>

4. <!-- q: open id="46858db5-1864-40e2-9662-b4e67eaf1846" -->
   `MemoryUsers.Create` compares emails with `==`. Which test fails, and why does it matter even though production uses Postgres?

   <details><summary>Answer</summary>

   The store contract test "an email is taken whatever its case" fails for `MemoryUsers`. It matters because every HTTP test uses the fake: with it, a test could sign up `ADA@example.com` after `ada@example.com` and pass, while production refuses it. The tests would be describing an app that doesn't exist.

   </details>

5. <!-- q: open id="2efac4d2-67c2-4eb5-a7c0-4737b5ea5f8d" -->
   A test calls `time.Now()` to make an order "from 20 minutes ago". What's the problem, and what's the fix in this codebase?

   <details><summary>Answer</summary>

   The test now depends on the real time: at 6am Lagos time the shop is closed and the test fails; around midnight the date changes. Use the app's `Clock`: set it, place the order, `Advance` it 20 minutes. Every test sees exactly the same times on every run.

   </details>

## Practice
<!-- bite: cc5aa5e7-57fa-4382-a826-27d4c2fad773 -->

1. Write the rest of `apptest`'s memory stores (`MemoryRefreshTokens`, `MemoryOrders`, `MemoryIdempotency`) and `PlaceOrder`, then make `TestPermissions` pass.
2. Write `authtest.RefreshTokens`: `MarkUsed` is true only the first time; `RevokeAllForUser` revokes only that user's tokens. Run it against the memory and Postgres stores. Add a row that calls `MarkUsed` from 20 goroutines at once and checks exactly one gets `true`.
3. Test the refresh-token flow through the app: sign up, refresh, refresh again with the **old** token (401 `refresh-token-reused`), and check the new token is dead too. Then use `a.Clock.Advance(16 * time.Minute)` to check an access token expires.
4. Write the idempotency race test: twenty goroutines, one key, against Postgres. Exactly one row in `orders`.
5. Run `go test -coverprofile=cover.out ./... && go tool cover -html=cover.out`. Find one red line in `auth` or `orders` that's a rule or a check, and write the test that turns it green.

**Done when** `make test` and `make test-integration` both pass with `-race`, `-shuffle=on` passes three runs in a row, the permissions table covers every guarded route, and `go list -deps ./cmd/api | grep apptest` prints nothing.

## Before moving on
<!-- bite: fdd40c16-be77-4d9a-b0a6-89d416bc7285 -->

Mama Put API now checks itself. Rules are tested as tables, the whole app runs in memory in under a second, permissions are a table checked against real routes, the last-plate race runs against real Postgres, and the fakes are held to the same promises as the real stores. Change anything, run `make test`, and you know.

That's the end of Part 3: the API knows who's calling, what they may do, how to refuse attackers, how to survive retries, and how to prove all of it. Part 4 is what real products need next, and it starts with money: Mama wants customers to pay through Paystack, with webhooks telling us when a payment lands.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1: Starting a Checkout]]. Why paying spans requests, the payments table, a Paystack client, and starting a checkout.

## Related
<!-- bite: 33538b00-6ac4-4655-9946-0c9488c39796 -->

- [[backend/frameworks/net-http/04-who-can-do-what/035-testing-1|Previous: Testing 1: Unit and HTTP Tests]]
- [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Next: Payments and Webhooks 1: Starting a Checkout]]
- [[concepts/01-best-practices/03-testing-fundamentals/index|Testing Fundamentals]] — the ideas in any language
- [[languages/02-go/index|The Go course]] — the language, including its testing package
- [[backend/frameworks/express/04-who-can-do-what/034-testing-1|The same lesson in Express]] — `node:test` and supertest

## About this lesson
<!-- bite: a1a21d28-0ef8-4063-a363-f8c4e2979894 -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, tagged quiz) without running the code again.
- **Level:** Intermediate to Advanced. Lesson 36, part 2 of 2 on testing, in [[backend/frameworks/net-http/index|net/http]]. Covers the policy as a permissions table through the real app, middleware tested on its own, integration tests behind a build tag against a guarded `_test` database with `-p 1`, the twenty-customer last-plate race and the idempotency race against real Postgres, store contract tests run against fake and real stores alike, and what makes tests trustworthy. Written for Go 1.24 or later (`t.Context()`).
- **History:** split from the old lesson *Testing* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11. Its Go list's `go test` toolbox items are taught in part 1 and live there now; the production half of the old testing note lives in [[backend/frameworks/net-http/08-production/076-observability-1|Observability 1]] and [[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]].
