---
id: d127257c-40ec-4e69-ab86-467e4e0cd47f
---

# Testing and Benchmarking

**Testing in Go means checker programmes beside the real one that fail loudly, with runner, benchmarks and fuzzer in the standard library.**

## Before you start
<!-- bite: f9d8a4f8-0283-4f88-8b12-bd436cf0ab2c -->

You need the `menu/` program from [[languages/02-go/10-the-standard-library|10 — The Standard Library]]: `Find` and `statusFor` driving a dish handler answered as JSON, the discounted report under its context, and the generic helpers kept from [[languages/02-go/09-generics|lesson 09]]. You should be able to say what `errors.Is` answers for a wrapped sentinel, because half the assertions below are exactly that check, and what a handler does with a request and a recorder-shaped writer, because the handler test drives it without a socket. → [[languages/02-go/05-errors|Errors]] · [[languages/02-go/10-the-standard-library|The Standard Library]]

After this lesson you will be able to:

1. Write table-driven tests with named subtests for `Find`, `statusFor`, the discounted report and the dish-line parser, and run one subtest by name.
2. Replace a real dependency with a hand-written fake behind a consumer-declared interface, and drive the handler through `httptest` with no server listening.
3. Run benchmarks with `-benchmem` and read the allocation columns before the nanosecond column, keeping the compiler from optimising the work away.
4. Fuzz the parser's round-trip property from a seed corpus, with a short bounded fuzz run and failing inputs kept as regression tests.

## What testing and benchmarking are
<!-- bite: c4497981-d840-4a35-b5ed-1dd7a65e3047 -->

Everything so far has been checked by eye: the programme printed a line, and the reader confirmed the line looked right. But what happens when the programme changes — a discount rule edited, a handler re-routed — and nobody remembers which lines to eyeball? A test is that expectation written down in code beside the programme: inputs, the wanted outputs, and a failure message naming the case that broke. A benchmark is the same idea pointed at cost instead of correctness: run this shape many times, report what each run allocated and roughly how long it took, and let a change prove itself against the numbers.

## Think of it like this
<!-- bite: b81e7e2b-fb70-4df1-93cc-038a51998aaf -->

Think of the taster at a soup kitchen who checks every pot before service — not one spoonful from memory of last week, but a deliberate taste of *this* pot, against the recipe card, every single service. Eyeballing the pot from across the room is the console checks of the earlier lessons; the taster is the test suite, standing between a change and the people who eat.

**Where the analogy stops working.** A taster's palate is independent of the cook, but a test written by the same person who wrote the code can share the same misunderstanding — a wrong discount rule tested against itself passes forever. Tests prove the programme matches its written expectations; they cannot prove the expectations were right. That limit is why the tables below favour cases a reader can verify against the recipe by hand.

## Where we stopped
<!-- bite: 33ad360f-920c-4d9b-b5a8-e60a6b37cdc6 -->

`menu/main.go` holds the [[languages/02-go/10-the-standard-library|lesson 10]] program: generics kept, the handler answering dish JSON through the recorder, and the report streamed. `menu-experiments/` holds the forty standalone programmes from [[languages/02-go/02-language-fundamentals|lesson 02]] to [[languages/02-go/10-the-standard-library|lesson 10]]. This lesson makes one small change to the handler — it now takes a `DishLookup` interface instead of a concrete menu — and adds three test files inside `menu/`: table tests and fake-driven handler tests in `main_test.go`, allocation benchmarks in `bench_test.go`, and a round-trip fuzzer for the dish-line parser in `fuzz_test.go`.

## Terms used in this lesson
<!-- bite: a14554e8-a227-45b2-a06f-78ca843d01e9 -->

1. **Test file**: A file whose name ends in `_test.go`, sitting beside the code it checks. The toolchain compiles it only for testing; the shipped programme never contains it.
2. **Subtest**: One named case inside a test, created with `t.Run(name, ...)`. Failures report the parent and the case together, as `TestFind/missing`, and one case runs alone with `-run`.
3. **Table-driven test**: One test function driven by a slice of case structs — name, inputs, wanted results — so a new case is one more table row, not one more test function.
4. **Test double**: A stand-in object used in place of a real dependency during a test. A *fake* implements the real interface with in-memory behaviour the test controls.
5. **Benchmark**: A function taking `*testing.B` that runs a shape in a loop while the testing framework times it and, with `-benchmem`, counts the bytes and allocations each operation made.
## Terms used in this lesson: continued
<!-- bite: 55b17a3e-e08f-42a1-abbe-3efe7960255d -->

6. **Allocs per operation**: The middle column of a benchmark line under `-benchmem` — how many allocations one run of the shape made, beside the bytes those allocations totalled. The stable, actionable number; nanoseconds move with the machine.
7. **Fuzz target**: A `FuzzX` function pairing seed inputs with a property every input — seed or generated — must satisfy. Generated inputs that break the property are saved as regression corpus.
8. **Seed corpus**: The `f.Add` inputs a fuzz target starts from, run as ordinary tests on every `go test` even when no fuzzing is happening.
9. **Example test**: An `ExampleX` function whose `// Output:` comment is its expected printed output, checked on every run and rendered in the generated documentation.

## The built-in testing package
<!-- bite: 51a2a13e-dc56-4ca6-b4eb-c4b2c80b3779 -->

Tests live beside the code, in `_test.go` files:

```go
// math.go        → package calc
// math_test.go   → package calc  (internal) or calc_test (external)

func TestAdd(t *testing.T) {
	got := Add(2, 3)
	if got != 5 {
		t.Errorf("Add(2, 3) = %d; want 5", got)
	}
}
```

This first shape is a **fragment** — `Add` stands for whatever pure function is under test; the menu's own first test, over `ParseDishLine`, is worked example 1.

## The built-in testing package: the everyday commands
<!-- bite: ddd05644-83de-4479-b0d6-cdb9fd9eb20f -->

```bash
go test ./...
go test -v ./...              # per-test output
go test -run TestAdd ./...    # regex filter
go test -race ./...           # ALWAYS in CI
go test -cover ./...
go test -coverprofile=c.out ./... && go tool cover -html=c.out
```

Every line there was run against the menu module for this lesson except the `cover -html` rendering, which opens a browser page and is stated as the standard shape, not exercised.

## The built-in testing package: Errorf against Fatalf
<!-- bite: 5129c30a-5048-4bd7-9af1-71a440580531 -->

`t.Errorf` records a failure and continues; `t.Fatalf` stops the test immediately. Use `Fatalf` when continuing would panic (a nil result), `Errorf` when you want all the failures at once.

**There is no assertion library in the standard library.** You write `if got != want`. That's deliberate, and it's the thing newcomers push back on hardest.

## Table-driven tests
<!-- bite: 9aed8e64-a191-4c6b-a225-471e8920c01c -->

The dominant Go idiom, and the reason the missing assertion library matters less than it sounds. The menu's parser is the running shape here — this is a **fragment** of the table worked example 1 prints in full:

```go
tests := []struct {
	name    string
	input   string
	want    Item
	wantErr bool
}{
	{"simple", "jollof:3000", Item{Name: "jollof", PriceCents: 3000}, false},
	{"zero price", "water:0", Item{Name: "water", PriceCents: 0}, false},
	{"no colon", "jollof3000", Item{}, true},
}
// one t.Run per row, in the real test
```

## Table-driven tests: one row, one subtest
<!-- bite: de9933cb-aea7-4644-abbf-d77e7ff753cd -->

`t.Run` creates a **subtest** with its own name, so failures report as `TestDivide/by_zero` and you can run one with `-run 'TestDivide/by_zero'`.

Adding a case is one line. That's the payoff: the pressure is toward more cases, which is where test value actually comes from.

## Table-driven tests: parallel only when slow
<!-- bite: babf6efc-5048-4c28-81ea-809c1f9d5bda -->

`t.Parallel()` inside the subtest runs cases concurrently — useful for slow I/O tests, and a good way to shake out shared-state bugs.

The menu tables below deliberately do not call `t.Parallel()`: every case is in-memory and instant, and serial subtests keep failure output in table order. The flag is for the slow cases, and parallel tests that share a fake or a recorder are a self-inflicted race.

## Helpers, cleanup, and fixtures
<!-- bite: fbbf51bd-1baa-49f5-afc0-714e368831db -->

```go
func setupDB(t *testing.T) *sql.DB {
	t.Helper() // failures report the CALLER's line, not this one
	db, err := sql.Open("postgres", testDSN)
	if err != nil {
		t.Fatalf("open: %v", err)
	}
	t.Cleanup(func() { db.Close() }) // runs at test end, even on failure
	return db
}
```

This is a **fragment** — the database shape from the original telling, with its driver and DSN belonging to a real service; the menu tests need no cleanup because they hold no resources, and the helper they do use is the three-line `testMenu` in worked example 1.

`t.Helper()` and `t.Cleanup()` are both underused. `Cleanup` is better than `defer` in a helper, because the helper returns before the test does.

## Helpers: TestMain only when shared
<!-- bite: 53674ddd-bd9f-4c83-88e1-9fd383453a8b -->

```go
func TestMain(m *testing.M) { // package-level setup/teardown
	code := m.Run()
	os.Exit(code)
}
```

That `TestMain` shape is likewise a fragment: package-level setup earns its place when every test in the package shares one fixture, and the menu module's tests share only a constructor, so no `TestMain` appears in worked example 1. Reaching for it before a second test needs it is the same speculative generalisation the generics lesson warned against.

## Test doubles need no framework
<!-- bite: 4a2b3c3b-6bed-424a-a4c8-a2c0efc8e816 -->

Because interfaces are satisfied implicitly ([[languages/02-go/04-methods-and-interfaces|Methods and Interfaces]]), a fake is just a struct:

```go
type fakeStore struct {
	users map[int]*User
	err   error
}

func (f *fakeStore) GetUser(ctx context.Context, id int) (*User, error) {
	if f.err != nil {
		return nil, f.err
	}
	u, ok := f.users[id]
	if !ok {
		return nil, ErrNotFound
	}
	return u, nil
}

svc := NewService(&fakeStore{users: map[int]*User{1: {Name: "K"}}})
```

## Test doubles: the user-store shape
<!-- bite: 768909e6-0568-434d-9cd8-20cc01809a25 -->

This is a **fragment** — the user-store shape, carried over because its structure is exactly the menu fake's: a map for the happy path, an `err` field for the injected failure, and the sentinel wrapped for the miss. Worked example 1 runs the dish version against the real handler.

## Test doubles: no framework needed
<!-- bite: a3d0c4d5-6826-4cd6-9831-c4e67640d020 -->

No Mockito, no `jest.mock`, no annotations. This is the practical payoff of consumer-declared interfaces — and it pushes you toward small interfaces, because a fake for a 12-method interface is miserable to write.

## Test doubles: httptest in both directions
<!-- bite: 2c71c6af-8b3d-4979-b671-180e47120d7d -->

For HTTP, `net/http/httptest` covers both directions:

```go
srv := httptest.NewServer(handler) // a real server on a random port
defer srv.Close()

rec := httptest.NewRecorder() // or test a handler directly
req := httptest.NewRequest("GET", "/users/1", nil)
handler.ServeHTTP(rec, req)
if rec.Code != http.StatusOK {
	t.Errorf("got %d", rec.Code)
}
```

The recorder half is the one the menu tests use: a synthetic request through the mux, the status and body read off the recorder, no socket anywhere. The loopback-server half is worked example 3 of the previous lesson, run there in full.

## The assertion-library argument
<!-- bite: 9e3852d8-b436-4baa-a14c-1a94ebf360a6 -->

`stretchr/testify` is the most-used Go package that isn't in the stdlib:

```go
assert.Equal(t, 5, got)
require.NoError(t, err) // require stops the test; assert continues
```

**For it:** far less boilerplate, much better failure diffs on structs and maps, and `require.NoError` is genuinely nicer than four lines of `if err != nil`.

**Against it:** it's a dependency in every test file, `assert.Equal(t, a, b)` gives no hint which is expected and which is actual, and the Go team's position is that a test failure should print exactly what you chose to print.

## The assertion-library argument: the pragmatic position
<!-- bite: 1ad882d8-e060-4f09-b5e9-7bb91c43fad0 -->

**The pragmatic position:** stdlib for libraries you publish, testify for application code if the team likes it. What you should not do is mix both in one codebase. For comparing structs without testify, `google/go-cmp` is the standard answer and is better at diffs than `reflect.DeepEqual`:

```go
if diff := cmp.Diff(want, got); diff != "" {
	t.Errorf("mismatch (-want +got):\n%s", diff)
}
```

Those three snippets are **fragments** naming external packages: the menu thread stays standard-library only, none of them was downloaded or run for this lesson, and the argument above is the original's, carried because a reader starting a real project will meet the choice in the first week. Worked example 1 is the stdlib side of it at full length — including a deliberate avoidance of `reflect.DeepEqual` by comparing `Item` values directly with `!=`, which works because `Item` holds only comparable fields.

## The menu programme now takes a lookup
<!-- bite: 9aa4e2f8-2d20-49f7-8fe6-963791dba09a -->

Replace `menu/main.go` with this lesson's version. One change matters: `dishHandler(m *Menu)` becomes `newMux(lookup DishLookup)`, a consumer-declared interface with the single `Find` method — the real `*Menu` satisfies it, and so will the fake in worked example 1. The parser pair `ParseDishLine` and `FormatDishLine` also joins the programme here, because the fuzzer needs a round trip to attack. Run it and `go vet ./...` from inside `menu/`:

```go
package main

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"net/http/httptest"
	"strconv"
	"strings"
	"time"
)

var ErrNotFound = errors.New("not found")

type Item struct {
	Name       string `json:"name"`
	PriceCents int    `json:"price_cents"`
}

type Menu struct {
	Items []Item
}

func (m *Menu) Find(name string) (Item, error) {
	for _, it := range m.Items {
		if it.Name == name {
			return it, nil
		}
	}
	return Item{}, fmt.Errorf("looking up %s: %w", name, ErrNotFound)
}

type DishLookup interface {
	Find(name string) (Item, error)
}

func statusFor(err error) int {
	if errors.Is(err, ErrNotFound) {
		return http.StatusNotFound
	}
	return http.StatusInternalServerError
}

type Number interface {
	~int | ~int8 | ~int16 | ~int32 | ~int64 | ~float32 | ~float64
}

func Sum[T Number](nums []T) T {
	var total T
	for _, n := range nums {
		total += n
	}
	return total
}

func Map[T, U any](in []T, f func(T) U) []U {
	out := make([]U, 0, len(in))
	for _, v := range in {
		out = append(out, f(v))
	}
	return out
}

func discountedCents(price int) int {
	return price - price/10
}

func discountedReport(ctx context.Context, items []Item) ([]string, error) {
	var lines []string
	for _, it := range items {
		if err := ctx.Err(); err != nil {
			return nil, err
		}
		lines = append(lines, fmt.Sprintf("%s %d", it.Name, discountedCents(it.PriceCents)))
	}
	return lines, nil
}

func newMux(lookup DishLookup) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /dishes/{name}", func(w http.ResponseWriter, r *http.Request) {
		item, err := lookup.Find(r.PathValue("name"))
		w.Header().Set("Content-Type", "application/json")
		if err != nil {
			status := statusFor(err)
			message := "internal error"
			if status == http.StatusNotFound {
				message = "not found"
			}
			w.WriteHeader(status)
			_ = json.NewEncoder(w).Encode(map[string]string{"error": message})
			return
		}
		_ = json.NewEncoder(w).Encode(item)
	})
	return mux
}

func ParseDishLine(s string) (Item, error) {
	name, priceText, ok := strings.Cut(s, ":")
	if !ok || name == "" {
		return Item{}, fmt.Errorf("parsing dish line %q: want name:price", s)
	}
	price, err := strconv.Atoi(priceText)
	if err != nil {
		return Item{}, fmt.Errorf("parsing dish line %q: %w", s, err)
	}
	if price < 0 {
		return Item{}, fmt.Errorf("parsing dish line %q: price must not be negative", s)
	}
	return Item{Name: name, PriceCents: price}, nil
}

func FormatDishLine(it Item) string {
	return it.Name + ":" + strconv.Itoa(it.PriceCents)
}

func main() {
	menu := &Menu{Items: []Item{
		{Name: "jollof", PriceCents: 3000},
		{Name: "rice", PriceCents: 2500},
		{Name: "beans", PriceCents: 1800},
	}}
	if _, err := menu.Find("semo"); err != nil {
		fmt.Println("error:", err)
		fmt.Println("status:", statusFor(err))
	}

	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	lines, err := discountedReport(ctx, menu.Items)
	if err != nil {
		fmt.Println("report failed:", err)
	} else {
		for _, line := range lines {
			fmt.Println(line)
		}
	}

	names := Map(menu.Items, func(it Item) string { return it.Name })
	fmt.Println("names:", names)
	prices := Map(menu.Items, func(it Item) int { return it.PriceCents })
	fmt.Println("total cents:", Sum(prices))

	rec := httptest.NewRecorder()
	req := httptest.NewRequest(http.MethodGet, "/dishes/jollof", nil)
	newMux(menu).ServeHTTP(rec, req)
	fmt.Printf("handler: status=%d body=%s", rec.Code, rec.Body.String())

	parsed, err := ParseDishLine("rice:2500")
	fmt.Println("parsed:", FormatDishLine(parsed), "err:", err)
}
```

**Done when** the programme prints its previous lines and ends with the handler line (no trailing newline in the body print) followed immediately by `parsed: rice:2500 err: <nil>` on the same visual line — the parser and formatter agreeing on the way in and out.

## Worked example 1: table tests and a fake handler
<!-- bite: 9d4b338c-8373-47ee-9340-d10e87e900c2 -->

Save as `menu/main_test.go`, inside the same folder as the programme above, and run `go test -v ./...`, `go test -race ./...` and `go vet ./...` from inside `menu/`. Five test functions, one fake, one example:

```go
package main

import (
	"context"
	"errors"
	"fmt"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func testMenu() *Menu {
	return &Menu{Items: []Item{
		{Name: "jollof", PriceCents: 3000},
		{Name: "beans", PriceCents: 1800},
	}}
}

func TestFind(t *testing.T) {
	tests := []struct {
		name    string
		lookup  string
		want    Item
		wantErr bool
	}{
		{"found", "jollof", Item{Name: "jollof", PriceCents: 3000}, false},
		{"missing", "semo", Item{}, true},
		{"empty name", "", Item{}, true},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got, err := testMenu().Find(tt.lookup)
			if (err != nil) != tt.wantErr {
				t.Fatalf("Find(%q) error = %v, wantErr %v", tt.lookup, err, tt.wantErr)
			}
			if tt.wantErr && !errors.Is(err, ErrNotFound) {
				t.Errorf("Find(%q) error = %v, want ErrNotFound in chain", tt.lookup, err)
			}
			if !tt.wantErr && got != tt.want {
				t.Errorf("Find(%q) = %+v, want %+v", tt.lookup, got, tt.want)
			}
		})
	}
}

func TestStatusFor(t *testing.T) {
	tests := []struct {
		name string
		err  error
		want int
	}{
		{"wrapped not found", fmt.Errorf("looking up semo: %w", ErrNotFound), http.StatusNotFound},
		{"unknown", errors.New("disk on fire"), http.StatusInternalServerError},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if got := statusFor(tt.err); got != tt.want {
				t.Errorf("statusFor(%v) = %d, want %d", tt.err, got, tt.want)
			}
		})
	}
}

func TestDiscountedReport(t *testing.T) {
	t.Run("live context completes", func(t *testing.T) {
		lines, err := discountedReport(context.Background(), testMenu().Items)
		if err != nil {
			t.Fatalf("discountedReport live: %v", err)
		}
		want := []string{"jollof 2700", "beans 1620"}
		if strings.Join(lines, "|") != strings.Join(want, "|") {
			t.Errorf("lines = %v, want %v", lines, want)
		}
	})

	t.Run("cancelled context refuses", func(t *testing.T) {
		ctx, cancel := context.WithCancel(context.Background())
		cancel()
		_, err := discountedReport(ctx, testMenu().Items)
		if !errors.Is(err, context.Canceled) {
			t.Errorf("discountedReport cancelled error = %v, want context.Canceled", err)
		}
	})
}

func TestParseDishLine(t *testing.T) {
	tests := []struct {
		name    string
		input   string
		want    Item
		wantErr bool
	}{
		{"simple", "jollof:3000", Item{Name: "jollof", PriceCents: 3000}, false},
		{"zero price", "water:0", Item{Name: "water", PriceCents: 0}, false},
		{"no colon", "jollof3000", Item{}, true},
		{"empty name", ":3000", Item{}, true},
		{"bad price", "rice:two thousand", Item{}, true},
		{"negative price", "rice:-2500", Item{}, true},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got, err := ParseDishLine(tt.input)
			if (err != nil) != tt.wantErr {
				t.Fatalf("ParseDishLine(%q) error = %v, wantErr %v", tt.input, err, tt.wantErr)
			}
			if !tt.wantErr && got != tt.want {
				t.Errorf("ParseDishLine(%q) = %+v, want %+v", tt.input, got, tt.want)
			}
		})
	}
}

type fakeLookup struct {
	items map[string]Item
	err   error
}

func (f *fakeLookup) Find(name string) (Item, error) {
	if f.err != nil {
		return Item{}, f.err
	}
	it, ok := f.items[name]
	if !ok {
		return Item{}, fmt.Errorf("looking up %s: %w", name, ErrNotFound)
	}
	return it, nil
}

func TestDishHandlerWithFake(t *testing.T) {
	tests := []struct {
		name       string
		lookup     DishLookup
		path       string
		wantStatus int
		wantBody   string
	}{
		{
			"found in fake",
			&fakeLookup{items: map[string]Item{"jollof": {Name: "jollof", PriceCents: 3000}}},
			"/dishes/jollof", http.StatusOK, "{\"name\":\"jollof\",\"price_cents\":3000}",
		},
		{
			"missing in fake",
			&fakeLookup{items: map[string]Item{}},
			"/dishes/semo", http.StatusNotFound, "{\"error\":\"not found\"}",
		},
		{
			"fake failure is a 500",
			&fakeLookup{err: errors.New("store unavailable")},
			"/dishes/jollof", http.StatusInternalServerError, "{\"error\":\"internal error\"}",
		},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			rec := httptest.NewRecorder()
			req := httptest.NewRequest(http.MethodGet, tt.path, nil)
			newMux(tt.lookup).ServeHTTP(rec, req)
			if rec.Code != tt.wantStatus {
				t.Errorf("status = %d, want %d (body %s)", rec.Code, tt.wantStatus, rec.Body.String())
			}
			if got := strings.TrimSpace(rec.Body.String()); got != tt.wantBody {
				t.Errorf("body = %s, want %s", got, tt.wantBody)
			}
		})
	}
}

func ExampleParseDishLine() {
	item, err := ParseDishLine("rice:2500")
	if err != nil {
		fmt.Println("err:", err)
		return
	}
	fmt.Println(item.Name, item.PriceCents)
	// Output: rice 2500
}
```

The verbose run printed every subtest by its dotted name — `TestFind/found`, `TestFind/missing`, `TestParseDishLine/negative_price`, `TestDishHandlerWithFake/fake_failure_is_a_500` among them — and finished `PASS ok menu`. Read the fake cases slowly: the third row injects `err` into `fakeLookup`, the handler maps that unknown error to $500$ with the internal-error body, and no real menu, file or socket was involved in producing either answer — the interface is the only seam, and the fake is a struct that fills it. The race run passed (`ok menu` in about a second), and the coverage run reported `coverage: 55.1% of statements` for this module on the recording machine — a statement about which lines the tests touched, including the uncovered `main`, not a grade.

## Benchmarks
<!-- bite: 69ccbed7-f2f5-4f80-ad06-7963c6988772 -->

```go
func BenchmarkConcat(b *testing.B) {
	for b.Loop() { // Go 1.24+; older code uses for i := 0; i < b.N; i++
		var s string
		for j := range 100 {
			s += strconv.Itoa(j)
		}
	}
}
```

This is a **fragment** — the measuring loop from the original telling; worked example 2 runs it complete with a sink, beside its builder twin, and prints real numbers.

The bench commands from the built-in testing package section are the shape: run every benchmark in the package with allocation reporting (`-benchmem`), or one benchmark for a longer, repeated measure (`-benchtime`, `-count`). The recorded run in worked example 2 used the shorter, bounded form printed there.

## Benchmarks: allocations before nanoseconds
<!-- bite: 61cef79d-7adf-44f5-93f4-243894aa6917 -->

```text
BenchmarkConcat-8    12345    97234 ns/op    54321 B/op    99 allocs/op
```

That line is illustrative only — a picture of the columns, with invented counts. The measured lines are worked example 2's.

`-benchmem` is the column that usually matters — allocations per operation is the number you can actually act on in Go, more than raw nanoseconds.

Two rules for benchmarks that mean anything:

## Benchmarks: reset, sink, then measure
<!-- bite: 82d116d5-18de-49a3-b9ae-bbcef1b520f5 -->

**Reset the timer after setup:**

```go
data := buildLargeInput()
b.ResetTimer()
```

**Stop the compiler optimising your work away** by assigning to a package-level variable:

```go
var result int // package level
func BenchmarkX(b *testing.B) {
	var r int
	for b.Loop() {
		r = compute()
	}
	result = r // now compute() can't be eliminated as dead code
}
```

## Benchmarks: comparing runs honestly
<!-- bite: 7ad4fd1b-8e58-4b86-916c-82099785139d -->

Compare runs properly with `benchstat` rather than eyeballing:

```bash
go test -bench=. -count=10 > old.txt
# make the change
go test -bench=. -count=10 > new.txt
benchstat old.txt new.txt # reports deltas with statistical significance
```

`benchstat` is an external tool, not part of the toolchain: that comparison block is a labelled fragment, not run for this lesson. The repeated `-count` runs in worked example 2 are the stdlib-only substitute used here — same shape, eyeballed with the variation stated.

## Worked example 2: benchmarks that report their allocations
<!-- bite: 6cd10cef-faa0-4789-b14f-1a24875966d8 -->

Save as `menu/bench_test.go`, beside the other test files, and run from inside `menu/`:

```bash
go test -run '^$' -bench=. -benchmem -benchtime=1s -count=3 .
```

```go
package main

import (
	"context"
	"strconv"
	"strings"
	"testing"
)

var benchSink string

func BenchmarkConcatPlus(b *testing.B) {
	for b.Loop() {
		var s string
		for j := range 100 {
			s += strconv.Itoa(j)
		}
		benchSink = s
	}
}

func BenchmarkConcatBuilder(b *testing.B) {
	for b.Loop() {
		var sb strings.Builder
		for j := range 100 {
			sb.WriteString(strconv.Itoa(j))
		}
		benchSink = sb.String()
	}
}

func BenchmarkDiscountedReport(b *testing.B) {
	items := testMenu().Items
	ctx := context.Background()
	for b.Loop() {
		_, _ = discountedReport(ctx, items)
	}
}
```

The recorded run — first of three `-count` repetitions on the authoring machine, trimmed to one line per benchmark — printed:

```text
BenchmarkConcatPlus-8          56710     20610 ns/op    9744 B/op      99 allocs/op
BenchmarkConcatBuilder-8       290055      3503 ns/op     504 B/op       6 allocs/op
BenchmarkDiscountedReport-8    1204280      1066 ns/op     112 B/op       7 allocs/op
```

Read the allocation columns first, as the rule says. Across all three recorded repetitions the byte and allocation counts were *identical* — $9744$ bytes and $99$ allocations for plus-equals every time, $504$ and $6$ for the builder every time — while nanoseconds per operation moved: plus-equals recorded $20610$, $23771$ and $19905$; the builder $3503$, $3659$ and $1589$. So the honest claims are inequalities and stable counts: the builder allocated strictly less on every recorded run, by a factor the counts fix exactly ($99$ against $6$ allocations), while any nanosecond ratio is a statement about this machine on this day. The report benchmark's $7$ allocations for two dishes is the texture a real optimisation later in the subject will lean on: most of them are the slice and its formatted lines, which is the shape `make` with a known capacity attacks.

Two discipline notes on the file. `benchSink` receives every result, so none of the measured work can be optimised away as dead code — delete those assignments and the numbers become fiction. And `BenchmarkDiscountedReport` builds its items and context before the loop, so setup never enters the timed section; the loop body is the one call under measure. The `-8` suffix is the GOMAXPROCS count on the recording machine, explained in the performance lesson.

## Seeing measured allocations
<!-- bite: 4ea9e70d-558a-4589-bd55-e173597ef256 -->

The two concatenation shapes as measured counts — modelled from the recorded run above, stable across its three repetitions, with nanoseconds deliberately labelled as that run's:

![Measured benchmark allocations pictured: building a hundred number string with plus equals allocated 9744 bytes and 99 allocations per operation at a recorded 20610 nanoseconds per operation, while the same work with a strings Builder allocated 504 bytes and 6 allocations per operation at a recorded 3503 nanoseconds per operation, the allocation counts identical across all three recorded runs while the nanoseconds varied by run and machine](images/go-benchmark-allocs.svg)

## Fuzzing
<!-- bite: df1bb581-db84-480f-bc79-b21e94c54ff2 -->

Built in since 1.18, and genuinely worth using on any parser or decoder:

```go
func FuzzParse(f *testing.F) {
	f.Add("valid input") // seed corpus
	f.Add("")
	f.Fuzz(func(t *testing.T, s string) {
		got, err := Parse(s)
		if err != nil {
			return // errors are fine; panics are not
		}
		if _, err := Parse(got.String()); err != nil {
			t.Errorf("round-trip failed for %q", s)
		}
	})
}
```

This is a **fragment** — `Parse` stands for the menu parser; worked example 3 runs the dish-line version complete, seeds and all.

## Fuzzing: the budget and the corpus
<!-- bite: c14074de-72bc-4b5f-9c8b-c1f8ecfef432 -->

```bash
go test -fuzz=FuzzParse -fuzztime=60s
```

That sixty-second form is the shape a project eventually runs in CI; the recorded run below used the bounded five-second form, stated there to the digit.

Failing inputs are written to `testdata/fuzz/` and become permanent regression tests automatically. Round-trip properties like the one above are the easiest high-value fuzz target.

## Worked example 3: fuzzing the dish-line round trip
<!-- bite: 3ec0fe85-eb61-4813-a31a-d25d5da6017a -->

Save as `menu/fuzz_test.go`, beside the other test files. The property under attack: anything the parser accepts must format back into a line the parser accepts again, unchanged.

```go
package main

import "testing"

func FuzzParseDishLine(f *testing.F) {
	f.Add("jollof:3000")
	f.Add("rice:2500")
	f.Add("")
	f.Add("rice:bad")
	f.Add(":3000")
	f.Fuzz(func(t *testing.T, s string) {
		item, err := ParseDishLine(s)
		if err != nil {
			return
		}
		formatted := FormatDishLine(item)
		again, err := ParseDishLine(formatted)
		if err != nil {
			t.Errorf("round-trip failed for %q formatted as %q: %v", s, formatted, err)
			return
		}
		if again != item {
			t.Errorf("round-trip changed %q: %+v became %+v", s, item, again)
		}
	})
}
```

First run the seeds, the way every `go test` does: `go test -run FuzzParseDishLine -v .` printed all five seeds — `seed#0` through `seed#4` — passing. Then fuzz, bounded: `go test -fuzz=FuzzParseDishLine -fuzztime=5s .` recorded, trimmed:

```text
fuzz: elapsed: 0s, gathering baseline coverage: 5/5 completed, now fuzzing with 8 workers
fuzz: elapsed: 3s, execs: 53480 (17824/sec), new interesting: 57 (total: 62)
fuzz: elapsed: 6s, execs: 82193 (9570/sec), new interesting: 63 (total: 68)
PASS
```

Five seconds of fuzzing target (about six seconds wall clock with the baseline pass), $82193$ executions, and no failing input: no `testdata/fuzz/` corpus was written, because nothing broke the property. The bound is the lesson — a fuzzer is a search that stops when told, so the run states its budget instead of implying an exhaustive proof. A longer run in a real project buys more coverage of the input space; it never upgrades "no failure found" into "no failure exists", and a parser whose accepted inputs could not round-trip would have failed here in exactly the same budget.

## Example tests
<!-- bite: 5371fe0a-097f-4b3c-9e51-a12b234bdc80 -->

```go
func ExampleAdd() {
	fmt.Println(Add(2, 3))
	// Output: 5
}
```

Compiled, run as a test *and* rendered in the generated docs. Documentation that cannot go stale, because CI fails when it does.

The menu's own instance is the last function of worked example 1's file: `ExampleParseDishLine` prints `rice 2500` under an `// Output: rice 2500` comment, and the verbose run showed it passing as `--- PASS: ExampleParseDishLine`. Reach for an example when the *shape* of a call is the documentation — a parser's accepted line, a formatter's output — and for a table test when the cases are the point.

## The Go in this lesson
<!-- bite: f5af1d45-865b-4852-94b1-195cfcda0ffe -->

1. **Test layout**: `_test.go` files beside the code, same package for internal access, `go test ./...` with `-v`, `-run`, `-race` and `-cover` as the everyday flags; `t.Errorf` to continue collecting failures, `t.Fatalf` to stop at a broken precondition.
2. **Table-driven tests**: A case struct slice plus one `t.Run` per row, named subtests runnable alone, more cases costing one line each.
3. **Helpers and cleanup**: `t.Helper()` so failures point at the caller, `t.Cleanup()` for what a helper acquired, `TestMain` only when the whole package shares one fixture.
4. **Test doubles**: Consumer-declared interfaces satisfied by hand-written fakes — a map and an injected error here — and `httptest` recorders driving handlers with no listener.
5. **Benchmarks**: `b.Loop()` timing, setup outside the loop, results sunk to a package variable, `-benchmem`'s byte and allocation columns read first, repeated `-count` runs, `benchstat` named as the external comparison tool.
6. **Fuzzing and examples**: `FuzzX` targets with `f.Add` seeds and a property that must hold for every generated input, failing inputs saved under `testdata/fuzz/`; `ExampleX` functions whose output comment the runner enforces.

## Common pitfalls and traps
<!-- bite: ccb41187-272e-4734-9462-326e50f1da17 -->

1. **Testing the implementation's accidents instead of its contract.** Asserting map walk order, temporary addresses or exact timestamps makes tests fail for correct programmes. Assert statuses, values and properties — the things a caller may rely on.
2. **One giant test asserting twenty unrelated things.** The first failure hides the rest and the report names nothing. Table rows with subtest names turn one mystery into a labelled list.
3. **Benchmarking dead code.** A result nobody keeps is a result the compiler may delete. Sink it to a package-level variable, as worked example 2 does with `benchSink`.
4. **Quoting nanoseconds from one run as a law.** The recorded repetitions moved by thousands of nanoseconds while allocations stood still. Report counts, repeat runs, and let the allocation columns carry the conclusion.
## Common pitfalls and traps: continued
<!-- bite: 598bd730-05fa-4213-bf14-1ae672020209 -->

5. **A fake that reimplements the real thing in miniature.** A fake storing dishes in a map is fine; a fake whose `Find` re-sorts and re-validates like production is a second system to keep correct — and to blame wrongly. Keep the double dumber than the real code.
6. **Reaching for a mocking framework before the interface is small.** Twelve methods to fake is an interface doing too much, which the fake's misery is correctly signalling. Split the interface; do not generate the misery.
7. **Fuzzing without stating the budget.** "It passed fuzzing" with no stated seconds, seeds or property is decoration. The run above states all three, and its corpus stays empty precisely because the property held.

## Check your understanding
<!-- bite: ed0e5b73-6782-4cd2-8f06-a4bbbc5916b3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="11100001" -->
   A test needs to stop at once because the next line would dereference a nil result. Which reporting call fits?

   - [ ] `t.Errorf`, which records the failure and continues
   - [x] `t.Fatalf`, which records the failure and stops the test
   - [ ] Returning from the helper without reporting anything

   <details><summary>Answer</summary>

   `t.Fatalf`. Continuing past a broken precondition trades one clear failure for a panic in the test itself; `Errorf` is for independent assertions whose later failures still mean something.

   </details>

2. <!-- q: exact id="11100002" answer="true" -->
   `TestFind` runs subtests named `found`, `missing` and `empty name`. Type `true` or `false` for "each failure message names the case that failed".

   <details><summary>Answer</summary>

   `true`. `t.Run(tt.name, ...)` makes every subtest its own labelled test — `TestFind/missing` and its siblings in the recorded verbose run — so a failure arrives pre-named.

   </details>

3. <!-- q: gap id="11100003" answers="one" -->
   Adding a case to a table-driven test costs ___ new line in the table, instead of a new test function.

   <details><summary>Answer</summary>

   One. That is the whole economy of the idiom: the pressure shifts from writing test machinery to writing cases, which is where the test value actually lives.

   </details>

4. <!-- q: mcq id="11100004" -->
   The handler test injects a `fakeLookup` whose `err` field is set. What does the handler answer, and why is that the interesting case?

   - [ ] $200$ with the dish, because the fake still holds it
   - [x] $500$ with the internal-error body, because an unknown error is not a missing dish
   - [ ] $404$, because every lookup failure is a not-found

   <details><summary>Answer</summary>

   $500$. `statusFor` maps only the `ErrNotFound` sentinel to $404$; anything else is $500$. The injected-error row is what proves the handler distinguishes *absent* from *broken* — the distinction a fake exists to make testable.

   </details>

5. <!-- q: open id="11100005" -->
   A benchmark's result is computed into a local variable that is then discarded. Name the risk and the one-variable fix.

   <details><summary>Answer</summary>

   Model answer: the compiler may optimise the unobserved work away entirely, so the benchmark times nothing. Assign the result to a package-level sink variable — `benchSink = s` in worked example 2 — so the work must actually happen.

   </details>

6. <!-- q: exact id="11100006" answer="no testdata" accept="no failing input|no testdata/fuzz|empty" -->
   The recorded five-second fuzz run found no input breaking the round-trip property. Type what the run therefore writes under `testdata/fuzz/` — as `no testdata`, or the failing input's shape if one existed.

   <details><summary>Answer</summary>

   No testdata. Failing inputs are saved as regression corpus automatically; with $82193$ executions and no failure, the recorded run wrote none — its empty corpus is the honest residue of a passing search, not a proof.

   </details>

## Check your understanding: worked problems
<!-- bite: 960b36d2-3af8-4003-87b9-691df4636b1a -->

1. <!-- q: exact id="11100007" answer="5040000" -->
   The builder benchmark recorded $504$ B/op. At $10000$ operations, how many bytes does that shape allocate in total? Type just the number.

   <details><summary>Answer</summary>

   $5040000$. One multiplication, shown a step at a time: $504 \times 10000 = 5040000$ bytes — read straight off the stable column, the way the lesson reads allocations before nanoseconds.

   </details>

2. <!-- q: exact id="11100008" answer="93" -->
   The two recorded shapes allocated $99$ and $6$ allocations per operation. How many more allocations does the first make per operation than the second? Type just the number.

   <details><summary>Answer</summary>

   $93$. $99 - 6 = 93$ — the per-operation gap the picture draws, fixed by counts that were identical across all three recorded repetitions.

   </details>

3. <!-- q: gap id="11100009" answers="allocations" -->
   On this recording machine the nanoseconds varied by thousands between repetitions while one pair of columns never moved. In a benchmark line those stable columns count bytes and ___ per operation.

   <details><summary>Answer</summary>

   Allocations. `B/op` and `allocs/op` are properties of the code shape; `ns/op` is a property of the machine and the moment — which is why the lesson reads the stable columns first.

   </details>

4. <!-- q: open id="11100010" -->
   A parser accepts lines and a formatter renders them back. State the round-trip property a fuzz target should assert, and say what a failure saves. Then classify each assertion for a table test versus a fuzz target: (a) `ParseDishLine("rice:2500")` gives rice at $2500$; (b) every accepted line formats to a line that parses to the same value.

   <details><summary>Answer</summary>

   Model answer: for every input — seed or generated — if parsing succeeds, formatting the result and parsing again must succeed and give the same value; errors from the first parse are fine, a broken round trip is the failure. A failure is written under `testdata/fuzz/` as a permanent regression test. (a) is a table row: one known input, one known answer. (b) is the fuzz property: a claim about inputs nobody has enumerated yet.

   </details>

## Practice — independent task
<!-- bite: d7707510-4da8-4b09-a38d-3ef8312f94cb -->

In `menu/`:

1. Add three rows to `TestParseDishLine`'s table — a price with a leading zero, a name containing a space, and a line with a second colon — predicting each row's outcome (value or error) in a comment beside it, then run `go test -run TestParseDishLine -v .` and compare. One of your predictions may be wrong; the table is where being wrong is cheap.
## Practice: the fake-failure row
<!-- bite: 212b2487-5689-49dc-8b55-64381fbe0537 -->

2. Add a fourth row to `TestDishHandlerWithFake`: a fake holding a dish under a name the request does not ask for. Predict the status and body in a comment, run, and compare.
3. Benchmark your own variant: copy `BenchmarkConcatBuilder` into a `BenchmarkConcatJoin` using `strings.Join` over a prebuilt slice of the hundred number strings (built before the loop), sink the result, and record `-benchmem -count=3` for it alone. State in a comment which columns you expect to move and which to hold, then compare against the recorded $99$/$6$ counts.

**Done when** `go test ./...` passes with your new rows reporting their subtest names, `go test -race ./...` passes, and your benchmark note correctly predicted which of its columns was stable across repetitions — bytes and allocations — and which was free to wander.

## Your project so far
<!-- bite: 6b136de2-5e75-4c30-ad8e-e446e097dddf -->

```text
menu/
├── go.mod                  ← lesson 01: module menu, written by go mod init
├── main.go                 ← lesson 11: handler takes a DishLookup; parser and formatter added
├── main_test.go            ← worked example 1: table tests, fakeLookup handler tests, ExampleParseDishLine
├── bench_test.go           ← worked example 2: ConcatPlus and ConcatBuilder with sink, DiscountedReport
└── fuzz_test.go            ← worked example 3: FuzzParseDishLine round-trip property, five seeds
```

## Your project so far: the early experiments
<!-- bite: 6793ff57-3112-41e0-ab84-aad3944a1b2d -->

```text
menu-experiments/
├── zero_check.go           ← lesson 02 worked example 1: zero values, buffer and mutex
├── string_bytes.go         ← lesson 02 worked example 2: bytes versus runes
├── divide_check.go         ← lesson 02 worked example 3: multiple returns and discard
├── named_return_check.go   ← lesson 02 worked example 4: named return catching a panic
├── defer_check.go          ← lesson 02 worked example 5: LIFO defer trace
├── slice_growth.go         ← lesson 03 worked example 1: append growth measured
├── slice_alias.go          ← lesson 03 worked example 2: aliasing trap and defences
├── maps_check.go           ← lesson 03 worked example 3: comma-ok and sorted keys
├── structs_check.go        ← lesson 03 worked example 4: tags, embedding, sets
├── receivers_check.go      ← lesson 04 worked example 1: receivers and Celsius
├── interfaces_check.go     ← lesson 04 worked example 2: satisfaction, io.Copy, assertions
├── consumer_check.go       ← lesson 04 worked example 3: consumer interface and fake
├── nil_trap_check.go       ← lesson 04 worked example 4: the typed-nil trap and fix
├── errors_wrap_check.go    ← lesson 05 worked example 1: the wrapping chain, Is versus ==
├── errors_typed_check.go   ← lesson 05 worked example 2: As through a custom Unwrap type
├── status_check.go         ← lesson 05 worked example 3: one function, four statuses
└── recover_check.go        ← lesson 05 worked example 4: Recoverer around a panicking handler, via httptest
```

## Your project so far: concurrency and context experiments
<!-- bite: 3db2b46c-12f6-4524-97c4-3f634992b095 -->

```text
menu-experiments/
├── goroutine_check.go      ← lesson 06 worked example 1: a goroutine hands a message over an unbuffered channel
├── channel_check.go        ← lesson 06 worked example 2: buffered send, close, range, drained receive
├── select_check.go         ← lesson 06 worked example 3: select timeouts and the random ready pick
├── deadlock_check.go       ← lesson 06 worked example 4: the all-asleep deadlock, crashes on purpose
├── panic_goroutine_check.go ← lesson 06 worked example 5: a worker panic the parent cannot recover
├── sync_check.go           ← lesson 07 worked example 1: mutex, atomic, Once and WaitGroup counted under -race
├── worker_pool_check.go    ← lesson 07 worked example 2: three workers, six jobs, buffered results, sorted out
├── pipeline_check.go       ← lesson 07 worked example 3: gen into sq into sq, closure propagating
├── fanin_check.go          ← lesson 07 worked example 4: three sources merged by a coordinator-closed channel
├── race_check.go           ← lesson 07 worked example 5: the unsynchronised counter the detector catches
├── race_fixed_check.go     ← lesson 07 worked example 5: the same counter behind a mutex, detector silent
```

## Your project so far: the context experiments
<!-- bite: c284f8cf-87d6-4c72-8122-0b4122720ba5 -->

```text
menu-experiments/
├── cancel_check.go         ← lesson 08 worked example 1: a ticking worker stopped by cancel
├── timeout_check.go        ← lesson 08 worked example 2: work beating and missing its deadline
├── propagation_check.go    ← lesson 08 worked example 3: one subtree cancelled, the rest untouched
└── value_check.go          ← lesson 08 worked example 4: typed key, bare-string clobber, request context
```

## Your project so far: generics and standard library experiments
<!-- bite: e8b5b84d-d6a8-465f-accf-82cd26d3fdc1 -->

```text
menu-experiments/
├── sum_check.go            ← lesson 09 worked example 1: Number constraint, tilde admitting Cents
├── map_filter_check.go     ← lesson 09 worked example 2: Map changing type, Filter keeping it
├── stack_check.go          ← lesson 09 worked example 3: generic stack, empty pop by zero value
├── slices_check.go         ← lesson 09 worked example 4: slices and maps generics over menu data
├── io_check.go             ← lesson 10 worked example 1: LimitReader, TeeReader, MultiWriter
├── json_check.go           ← lesson 10 worked example 2: exported fields, lenient versus strict decode
├── http_check.go           ← lesson 10 worked example 3: loopback server, timed client, middleware
└── time_slog_check.go      ← lesson 10 worked example 4: reference layout, slog JSON, builder text
```


## Tradeoffs, limits and extensions
<!-- bite: 7f464cba-63a0-4aec-a82e-5baccd0dae7d -->

Tests trade a little code written twice for the right to change the first copy fearlessly. The test copy is real work — fixtures, fakes, tables that must be kept honest as behaviour changes — and its characteristic failure is subtler than no tests: a suite that mirrors the implementation's misunderstandings and passes while the recipe itself is wrong, as the soup-taster limit at the top of this lesson puts it. Benchmarks trade machine-relative noise for one stable signal, allocations, which is why the lesson's claims lean on counts and inequalities and treat every nanosecond figure as a dated observation. Fuzzing trades a bounded search budget for coverage of inputs nobody enumerated, and its honest output is a budget and a corpus — empty, here, after a stated five seconds. The assertion-library choice trades dependency weight for ergonomics, and the stdlib-only position taken in the worked files is a trade, not a law: the argument is recorded in full above so a real project can take the other side knowingly. What remains outside all of it is the question the next lesson takes up — once tests and code both grow, how the module that holds them is declared, versioned and laid out so a stranger can build the whole thing.

## Before moving on
<!-- bite: eff9ed90-4788-430b-bed7-8c14ce53cd88 -->

The menu programme is now checked by code that runs it harder than its console output ever did: tables over its parser and lookup, a fake feeding its handler both good dishes and injected failures, benchmarks reporting what each shape costs in allocations, and a fuzzer that spent five seconds trying to make its round trip break and failed. None of that required a framework, a socket or a download. What the programme still lacks is any declared identity as a piece of software other people might consume — a module path, a versioning rule, a layout a stranger can navigate. That is the next lesson's whole subject.

**Next:** [[languages/02-go/12-modules-and-project-layout|12 — Modules and Project Layout]]. `go.mod`, minimal version selection, and the layout argument for this same programme restructured — `cmd/`, `internal/`, and why `pkg/` is not official.

## Related
<!-- bite: 66cb03a9-9ece-4a89-8eda-14b941f80697 -->

- [[languages/02-go/07-concurrency-patterns|Concurrency Patterns]] — `-race` belongs in every test run
- [[languages/02-go/13-performance-and-runtime|Performance and the Runtime]] — pprof, after benchmarks tell you where to look
- [[devops/05-ci-cd/08-ci-pipelines|CI Pipelines]] — wiring `go test -race ./...` into a gate
- [[languages/01-java/03-tooling/04-testing|Java: Testing]] — JUnit and Mockito, the framework-heavy alternative
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: 4f39005b-ea45-4b02-908f-147515adfc85 -->

- **Run-verified:** the module printed here was assembled exactly as shown and run on the authoring machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only — `go run .` printing the menu lines, the handler line and `parsed: rice:2500 err: <nil>`; `go vet ./...` clean; `go test ./... -v` passing every subtest by name (`TestFind/found` through `TestDishHandlerWithFake/fake_failure_is_a_500`, the five fuzz seeds, and `ExampleParseDishLine`); `go test -race ./...` passing in about a second; `go test -cover ./...` reporting `coverage: 55.1% of statements`. Benchmarks were run as `go test -run '^$' -bench=. -benchmem -benchtime=1s -count=3 .`: byte and allocation counts identical across all three repetitions (plus-equals $9744$ B/op, $99$ allocs/op; builder $504$ B/op, $6$ allocs/op; report $112$ B/op, $7$ allocs/op) with nanoseconds varying as quoted in the lesson. Fuzzing ran bounded: the seeds as a test pass, then `go test -fuzz=FuzzParseDishLine -fuzztime=5s .` — $82193$ executions in the recorded run, no failing input, no `testdata/fuzz/` written.
- Stated, not exercised: the `testify` and `go-cmp` fragments and the `benchstat` comparison block (external packages and tool, named and argued but not downloaded or run; the menu files stay standard-library only), the database `setupDB` and `TestMain` fragments (no database or package fixture was run), the `cover -html` rendering, the sixty-second fuzz command shape (the recorded run used five seconds), and the illustrative benchmark line in the Benchmarks bite, which is labelled invented. One design flaw was caught by running the handler tests during preparation and corrected before printing: an injected fake failure originally answered $500$ with a not-found body; the handler now distinguishes the $404$ and $500$ messages, and the test asserts both.
- **Level:** Intermediate. **Covers:** Table-driven tests, benchmarks that don't lie, fuzzing, and the assertion-library argument, with test doubles built by hand behind a consumer interface. `[reference]` material, run-verified as above; no production Go project stands behind these notes yet.



