---
id: 602cb2f3-233c-49bb-842d-0f2fdae4411c
---

# Errors

**An error in Go is an ordinary value returned to say something went wrong.**

## Before you start
<!-- bite: 006618d4-bb80-4e6e-bff7-b0b4faf319b4 -->

You need the `menu/` program from [[languages/02-go/04-methods-and-interfaces|04 — Methods and Interfaces]]: `Menu.Find` returning `(Item, bool)`, methods on `*Item` and `*Menu`, and the nil-interface trap fresh enough to recognise its shape. You should be able to say what an interface is. This lesson changes `Find` to hand back an `error` instead of a boolean, and builds the whole handling discipline around that one slot.

After this lesson you will be able to:

1. Return errors as ordinary values, and say precisely what the `error` interface does and does not give you.
2. Wrap errors with `%w` so each layer adds context, and unwind them with `errors.Is`, `errors.As` and `errors.Unwrap`.
3. Choose between a sentinel error the caller identifies and a typed error the caller reads data from.
4. Map any error to an outcome in one central function, and confine `panic` and `recover` to programmer errors and server boundaries.

## What errors are
<!-- bite: 1a70dd5c-cf44-419a-8566-7b25756fc2bd -->

When a bank app says "transfer failed, insufficient funds", some code somewhere returned an error and another part decided what to show you. But what *is* that thing being returned, in Go? An error is a value like any other — a string you can print, a type you can test, a chain you can walk — sitting in a return slot beside the result, usually `nil` on the happy path. There is no exception machinery underneath: no hidden jump, no stack unwinding through your code, no catch block. The caller looks at the slot, decides, and the next line is boringly visible. This lesson is that discipline done properly: wrapping, identifying, mapping, and knowing the one situation where `panic` earns its place.

## Think of it like this
<!-- bite: dcec2ba6-72f0-489c-a560-84e1647f618a -->

Think of a clerk who stamps paperwork: every form comes back with either the finished job or a note pinned to it saying what stopped it, and the note travels back to the person who asked. Nobody's desk explodes, and nothing vanishes into a mysterious pile — the failure arrives labelled, in the same hand it was requested.

**Where the analogy stops working.** Paperwork cannot be ignored silently, but a returned Go error can: the compiler does not force you to check the slot, and `_` throws the note away in one keystroke. The discipline is a convention the language makes visible, not a mechanism it enforces. That visibility is both the strength and the trap of the design, and lesson 05's pitfalls are mostly places where the note got dropped.

## Where we stopped
<!-- bite: 48c3bbbd-6dbf-425c-aad2-da4017e538b7 -->

`menu/main.go` holds the [[languages/02-go/04-methods-and-interfaces|lesson 04]] program: `Find` returning `(Item, bool)`, a consumer-declared `PriceLookup`, and pointer-receiver methods. `menu-experiments/` holds thirteen standalone programs from [[languages/02-go/02-language-fundamentals|lesson 02]] to [[languages/02-go/04-methods-and-interfaces|lesson 04]]. This lesson changes `Find` to return `(Item, error)` with a wrapped sentinel, adds a typed validation error, maps both to status codes in one function, and adds four experiments — the wrapping chain, typed extraction through a custom `Unwrap`, the status mapping, and a recovering HTTP boundary exercised through a test recorder instead of a listening server.

## Terms used in this lesson
<!-- bite: 95bb5856-14af-46ce-a14f-4b91df4a304e -->

1. **Error value**: Any value satisfying the built-in `error` interface — one method, `Error() string`. Returned in a slot beside the result; `nil` means no failure on that path.
2. **Wrapping**: Attaching context to an error with `fmt.Errorf("...: %w", err)`, keeping the original error retrievable inside the new one instead of formatting it away.
3. **Chain**: The linked series of wrapped errors from the outermost context down to the original cause, walked by `errors.Is`, `errors.As` and `errors.Unwrap`.
4. **Sentinel error**: A package-level error value, conventionally named with an `Err` prefix, that callers identify with `errors.Is` — part of the package's public API once published.
5. **Typed error**: A struct with an `Error()` method, used when the caller needs *data* from the failure — a field name, a reason — extracted with `errors.As`.
6. **`Unwrap` method**: An error type's optional `Unwrap() error`, letting `errors.Is` and `errors.As` traverse through it to the error it carries.
7. **`panic` and `recover`**: `panic` unwinds the stack running deferred functions and crashes the program; `recover`, inside a `defer`, stops the unwinding and returns the panic value.

## `error` is just an interface
<!-- bite: 0657829e-06aa-47f9-8da5-a51b501e839e -->

```go
type error interface {
	Error() string
}
```

That is the whole thing. This is the built-in definition, shown as it stands — you do not redeclare it in your own package. An error is any value that can describe itself as a string; there is no automatic stack trace captured for you, and anything beyond the string is convention built on top. One correction to the older telling of this bite: wrapping with `%w` does build a retrievable cause chain, so "no cause chain" is wrong in modern Go — the chain exists, but only because somebody wrapped each layer by hand.

## `error` is just an interface: making one
<!-- bite: b5c8e2d6-3060-450d-a9db-7224cbe071da -->

```go
func divide(a, b float64) (float64, error) {
	if b == 0 {
		return 0, errors.New("division by zero")
	}
	return a / b, nil
}

result, err := divide(10, 0)
if err != nil {
	return fmt.Errorf("computing ratio: %w", err)
}
```

This is a **fragment**: the function from [[languages/02-go/02-language-fundamentals|lesson 02]] and its caller shape, with the new wrapping return. `errors.New` makes the plainest possible error — a string in a value.

## The `if err != nil` question
<!-- bite: f0b67f4b-e02f-490c-a472-5ce7fd8c1230 -->

You will type this constantly, and it's the most-criticised thing about the language. The defence, honestly stated:

**For:** error handling is visible in the control flow. You can see every place a function can fail by reading it top to bottom. There is no invisible non-local jump, no "what does this throw" question, no catch block three frames up silently swallowing something.

**Against:** it's genuinely noisy, it triples the length of I/O-heavy functions, and the ceremony makes it *easier* to write `if err != nil { return err }` without thinking than to handle the error properly.

Both are true. What's not true is that it prevents mistakes — the common Go bug is bubbling an error up unchanged until it reaches a log line with no context about where it came from. Which is what wrapping is for.

**Done when** you can state both sides without caricature, and name the bubbling-without-context bug as the failure the next bite fixes.

## Wrapping — the thing to actually learn
<!-- bite: fda80c3e-23c9-4ff2-a6c5-d08f11a4c267 -->

```go
if err != nil {
	return fmt.Errorf("fetching user %d: %w", id, err)
}
```

**`%w` wraps** — it keeps the original error retrievable. `%v` only formats it as text and loses it. Use `%w` unless you deliberately want to hide the cause.

Wrapping at each layer builds a readable trail, which is Go's substitute for a stack trace:

```text
handling POST /orders: creating order: fetching user 42: not found
```

The convention: **each layer adds what it was doing, in lowercase, with no trailing punctuation**, because the messages concatenate. `fmt.Errorf("Failed to fetch user!: %w", err)` produces garbage when three layers do it.

## Wrapping: unwrapping with Is, As and Unwrap
<!-- bite: 2278f762-2adb-4bde-9ede-e7d00cb42cec -->

```go
errors.Is(err, sql.ErrNoRows)     // is this error, or does it wrap this error?
errors.As(err, &myErr)            // is any error in the chain this TYPE? if so, assign it
errors.Unwrap(err)                // one level down; you rarely call this directly
```

**Never compare errors with `==`** — it fails the moment someone wraps. `errors.Is` walks the chain.

```go
// WRONG — breaks as soon as the caller wraps
if err == sql.ErrNoRows { /* ... */ }

// RIGHT
if errors.Is(err, sql.ErrNoRows) { /* ... */ }
```

These are **fragments**: the right and wrong shapes against the standard library's `sql.ErrNoRows`. Worked example 1 runs both shapes — with a sentinel of this lesson's own and with `sql.ErrNoRows` itself — and prints `Is` answering `true` where `==` answers `false` on the same wrapped value.

## Sentinel errors vs typed errors
<!-- bite: fec29627-842f-420e-85a7-af771e0a1521 -->

**Sentinel** — a package-level value, for conditions the caller only needs to identify:

```go
var ErrNotFound = errors.New("not found")

if errors.Is(err, ErrNotFound) {
	w.WriteHeader(http.StatusNotFound)
}
```

Declared with `Err` prefix by convention. Note that a sentinel is part of your package's public API — changing it breaks callers, so add them sparingly.

## Sentinel vs typed: when the caller needs data
<!-- bite: 940a13f2-6538-4e94-a544-ef2161c33e0b -->

**Typed** — a struct, when the caller needs *data* from the error:

```go
type ValidationError struct {
	Field  string
	Reason string
}

func (e *ValidationError) Error() string {
	return fmt.Sprintf("validation failed on %s: %s", e.Field, e.Reason)
}

var vErr *ValidationError
if errors.As(err, &vErr) {
	respond(400, map[string]string{vErr.Field: vErr.Reason})
}
```

## Sentinel vs typed: the pointer argument
<!-- bite: 5f0ac85c-7e7d-4c19-8f22-20e1914d4b44 -->

`errors.As` takes a **pointer to the target variable**, which is why the argument is `&vErr` and not `vErr`. Getting this wrong is a runtime panic, not a compile error — run-verified: `panic: errors: target must be a non-nil pointer`.

To make a custom type wrap another, give it an `Unwrap() error` method — then `errors.Is`/`As` traverse through it. Worked example 2 runs exactly that: a context-carrying type whose `Unwrap` lets `errors.As` reach the validation error inside it.

## Sentinel errors vs typed errors: one mapping function
<!-- bite: bd3d0073-83aa-4981-9fe5-45b8275b9012 -->

```go
func statusFor(err error) int {
	switch {
	case errors.Is(err, ErrNotFound):     return http.StatusNotFound
	case errors.Is(err, ErrUnauthorized): return http.StatusUnauthorized
	default:
		var vErr *ValidationError
		if errors.As(err, &vErr) { return http.StatusBadRequest }
		return http.StatusInternalServerError
	}
}
```

One function, in one place, that every handler routes through. This is the pattern that connects to [[backend/01-foundations/03-the-request-lifecycle-1/index|the request lifecycle]] — done by hand in Go, where Spring uses `@ControllerAdvice` and Nest uses exception filters. Writing this by hand is more code than an annotation — and it's also the only version where you can read what happens without knowing framework internals. The menu program below uses the same function to print statuses instead of writing headers: $404$ for the missing dish, $400$ for the invalid one.

## `panic` and `recover`
<!-- bite: 6e30a9c7-43c8-4000-bedd-d162aca26553 -->

`panic` unwinds the stack running deferred functions, then crashes the program. `recover` stops the unwinding, and only works inside a `defer`.

```go
defer func() {
	if r := recover(); r != nil {
		log.Printf("recovered: %v", r)
	}
}()
```

**Panic for programmer errors, not for expected failures.** A nil map write, an index out of range, an impossible switch branch — those are bugs, and crashing loudly at the point of the bug is correct. A missing file, a failed network call, invalid user input: those are ordinary conditions and they return errors.

The one place `recover` genuinely belongs is a **server boundary**: one panicking request handler should return $500$, not take the whole process down with it.

**Done when** you can classify three failures — nil map write, missing file, impossible branch — into panic territory and error territory without hesitation.

## `panic` and `recover`: the boundary, and its limits
<!-- bite: d4db0de9-17d6-4531-9654-ae6610b1880f -->

```go
func Recoverer(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		defer func() {
			if rec := recover(); rec != nil {
				log.Printf("panic: %v\n%s", rec, debug.Stack())
				http.Error(w, "internal error", http.StatusInternalServerError)
			}
		}()
		next.ServeHTTP(w, r)
	})
}
```

`net/http` actually does this per-connection already, but a middleware that logs the stack and returns a clean response is standard. Worked example 4 runs this exact middleware around a panicking handler — through `httptest`, a recorder standing in for the network, so no listening server is claimed anywhere in this lesson.

## `panic` and `recover`: the same-goroutine limit
<!-- bite: b1d80ba7-00a2-49d1-8cb8-7c202779509e -->

**`recover` only catches panics in the same goroutine.** A panic in a goroutine you spawned kills the process regardless of any recover in the parent — one of the sharper consequences of Go's concurrency model. → [[languages/02-go/06-goroutines-and-channels|Goroutines and Channels]] That rule is stated here as the language rule it is, and deliberately not exercised: goroutines arrive in the next lesson, and a claim about them deserves evidence from that lesson's programs, not folklore from this one.

`must`-style helpers are the accepted exception at init time, where a failure means the program can't run anyway:

```go
var tmpl = template.Must(template.ParseFiles("index.html"))
```

## The menu program now fails honestly
<!-- bite: ed63951f-fb49-43fd-8a87-375262eb37ac -->

Replace `menu/main.go` with the errors version. `Find` changes signature from `(Item, bool)` to `(Item, error)` — the interface consumers in [[languages/02-go/04-methods-and-interfaces|lesson 04]]'s shape would change with it — and returns the wrapped sentinel. Run it and `go vet ./...` from inside `menu/`:

```go
package main

import (
	"errors"
	"fmt"
	"net/http"
)

var ErrNotFound = errors.New("not found")

type ValidationError struct {
	Field  string
	Reason string
}

func (e *ValidationError) Error() string {
	return fmt.Sprintf("validation failed on %s: %s", e.Field, e.Reason)
}

type Item struct {
	Name       string
	PriceCents int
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

func statusFor(err error) int {
	switch {
	case errors.Is(err, ErrNotFound):
		return http.StatusNotFound
	default:
		var vErr *ValidationError
		if errors.As(err, &vErr) {
			return http.StatusBadRequest
		}
		return http.StatusInternalServerError
	}
}

func main() {
	menu := &Menu{Items: []Item{{Name: "jollof", PriceCents: 3000}}}
	if _, err := menu.Find("semo"); err != nil {
		fmt.Println("error:", err)
		fmt.Println("status:", statusFor(err))
	}
	bad := Item{Name: "rice", PriceCents: -1}
	if bad.PriceCents < 0 {
		err := &ValidationError{Field: "price", Reason: "must not be negative"}
		fmt.Println("error:", err)
		fmt.Println("status:", statusFor(err))
	}
}
```

**Done when** it prints the wrapped lookup failure with status $404$, then the validation failure with status $400$ — identity through `Is` for the first, data through `As` for the second, both through one function.

## Worked example 1: the wrapping chain, walked
<!-- bite: 510a5bbd-3e6d-429e-b951-93e8005f91c1 -->

Save as `menu-experiments/errors_wrap_check.go` and run it. Three layers wrap a sentinel; the program then tests the same outer error three ways — print it, `Is` it, `==` it — and unwraps twice:

```go
package main

import (
	"database/sql"
	"errors"
	"fmt"
)

var ErrNotFound = errors.New("not found")

func fetchUser(id int) error {
	return fmt.Errorf("fetching user %d: %w", id, ErrNotFound)
}

func createOrder(id int) error {
	if err := fetchUser(id); err != nil {
		return fmt.Errorf("creating order: %w", err)
	}
	return nil
}

func handle() error {
	if err := createOrder(42); err != nil {
		return fmt.Errorf("handling POST /orders: %w", err)
	}
	return nil
}

func main() {
	err := handle()
	fmt.Println(err)
	fmt.Println("Is ErrNotFound:", errors.Is(err, ErrNotFound))
	fmt.Println("== ErrNotFound:", err == ErrNotFound)
	fmt.Println("one unwrap:", errors.Unwrap(errors.Unwrap(err)))

	wrapped := fmt.Errorf("looking up row: %w", sql.ErrNoRows)
	fmt.Println("sql Is:", errors.Is(wrapped, sql.ErrNoRows))
	fmt.Println("sql ==:", wrapped == sql.ErrNoRows)
}
```

It printed the chain as one line — `handling POST /orders: creating order: fetching user 42: not found` — then `Is` true, `==` false, the fetching layer after two unwraps, and the same true/false pair for `sql.ErrNoRows`. The equality test did not fail because the sentinel changed; it failed because the value being compared is a wrapper three layers up.

## Seeing the wrapping chain
<!-- bite: 4b89f511-daa8-4e98-8947-636c94902c15 -->

The chain from worked example 1 as one picture: four layers, lowercase and colon-joined, with `errors.Is` walking to the sentinel at the end.

![The error wrapping chain pictured in four layers: handling POST orders wraps creating order, which wraps fetching user 42, which wraps the not found sentinel ErrNotFound, and errors.Is walks the chain to find the sentinel while direct equality fails because the outer error is a wrapper](images/go-error-chain.svg)

## Worked example 2: typed data, reached through a custom Unwrap
<!-- bite: cfb1e538-1424-4277-a044-69971892742d -->

Save as `menu-experiments/errors_typed_check.go` and run it. The validation error sits *inside* a context-carrying type that wraps it — and `errors.As` still finds it, because the outer type's `Unwrap() error` method hands the chain onward:

```go
package main

import (
	"errors"
	"fmt"
)

type ValidationError struct {
	Field  string
	Reason string
}

func (e *ValidationError) Error() string {
	return fmt.Sprintf("validation failed on %s: %s", e.Field, e.Reason)
}

type contextError struct{ err error }

func (c *contextError) Error() string { return "in order step: " + c.err.Error() }
func (c *contextError) Unwrap() error { return c.err }

func validate() error {
	inner := &ValidationError{Field: "price", Reason: "must be positive"}
	return &contextError{err: inner}
}

func main() {
	err := validate()
	fmt.Println(err)
	var vErr *ValidationError
	if errors.As(err, &vErr) {
		fmt.Println("field:", vErr.Field, "reason:", vErr.Reason)
	}
	fmt.Println("full chain through Unwrap:", errors.Unwrap(err))
}
```

It printed `in order step: validation failed on price: must be positive`, then extracted `field: price reason: must be positive` with `errors.As(err, &vErr)` — the pointer-to-target argument — and Unwrap landed on the validation error itself. Identity was never the question; the caller needed the data, and the chain gave it up.

## Worked example 3: every error to one status
<!-- bite: 3c452405-86a7-4fc5-af80-c967e0f67106 -->

Save as `menu-experiments/status_check.go` and run it. This is the `statusFor` from the mapping bite with both sentinels declared, fed one error of each kind:

```go
package main

import (
	"errors"
	"fmt"
	"net/http"
)

var ErrNotFound = errors.New("not found")
var ErrUnauthorized = errors.New("unauthorized")

type ValidationError struct {
	Field  string
	Reason string
}

func (e *ValidationError) Error() string {
	return fmt.Sprintf("validation failed on %s: %s", e.Field, e.Reason)
}

func statusFor(err error) int {
	switch {
	case errors.Is(err, ErrNotFound):
		return http.StatusNotFound
	case errors.Is(err, ErrUnauthorized):
		return http.StatusUnauthorized
	default:
		var vErr *ValidationError
		if errors.As(err, &vErr) {
			return http.StatusBadRequest
		}
		return http.StatusInternalServerError
	}
}

func main() {
	fmt.Println("not found:", statusFor(fmt.Errorf("finding semo: %w", ErrNotFound)))
	fmt.Println("unauthorized:", statusFor(ErrUnauthorized))
	fmt.Println("validation:", statusFor(&ValidationError{Field: "price", Reason: "must be positive"}))
	fmt.Println("other:", statusFor(errors.New("disk on fire")))
}
```

It printed `404`, `401`, `400` and `500` in that order — the wrapped sentinel identified by `Is`, the typed error read by `As`, and the unknown error honestly unknown.

## Seeing errors become statuses
<!-- bite: 1b8ec939-bed4-4b60-88d2-7cf40654cb85 -->

The mapping from worked example 3 as one picture, with the recovered-panic $500$ from the next example joining the unknown-error $500$ at the bottom.

![Mapping errors to HTTP status codes pictured: a not-found sentinel identified by errors.Is becomes 404, an unauthorized sentinel becomes 401, a validation error found by errors.As becomes 400 with its field and reason, and anything else becomes 500, as does a panicking handler recovered at the boundary](images/go-status-map.svg)

## Worked example 4: a panicking handler, recovered at the boundary
<!-- bite: 1c445730-bc4f-4634-bffb-7fca5c5f6d03 -->

Save as `menu-experiments/recover_check.go` and run it. The middleware is the boundary bite's code verbatim; instead of a listening server, `httptest` drives it with a recorder and a synthetic request, and the handler panics on purpose:

```go
package main

import (
	"fmt"
	"log"
	"net/http"
	"net/http/httptest"
	"runtime/debug"
)

func Recoverer(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		defer func() {
			if rec := recover(); rec != nil {
				log.Printf("panic: %v\n%s", rec, debug.Stack())
				http.Error(w, "internal error", http.StatusInternalServerError)
			}
		}()
		next.ServeHTTP(w, r)
	})
}

func main() {
	log.SetFlags(0)
	panicking := http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		panic("index out of range in handler")
	})
	rec := httptest.NewRecorder()
	req := httptest.NewRequest(http.MethodGet, "/", nil)
	Recoverer(panicking).ServeHTTP(rec, req)
	fmt.Println("status:", rec.Code)
	fmt.Println("body:", rec.Body.String())
}
```

The recorder's answer printed `status: 500` and `body: internal error`. The panic's stack went to the terminal on standard error via `log.Printf` — that logging is the middleware's job, and it is loud on purpose — while the caller saw an ordinary $500$ response. A listening server was not run, and no claim here needs one: the handler function is the boundary, and `httptest` exercised exactly it.

## The Go in this lesson
<!-- bite: 456ed1d9-1fdc-4023-abc8-16ee274f6d9e -->

1. **`errors.New` and `fmt.Errorf` with `%w`**: Plain errors, and wrapped errors whose originals stay retrievable — the two ways errors are born.
2. **`errors.Is`**: Identity through the chain. Any layer may wrap; the sentinel at the bottom is still found, and `==` is retired for good.
3. **`errors.As` with `&target`**: Type extraction through the chain, data and all, with a non-nil pointer to the target variable as the price of admission.
4. **`Unwrap` methods**: Let a custom error type carry another error while keeping the chain walkable by `Is` and `As`.
5. **Sentinels**: `Err`-prefixed package values for conditions callers identify — public API, added sparingly.
6. **Typed errors**: Structs for conditions whose data the caller needs, from a field name to a reason.
7. **`panic`, `recover`, and `template.Must`**: Crashes confined to programmer errors, recovery confined to deferred functions at boundaries — and `must` helpers where startup failure is fatal anyway.

## Common pitfalls and traps
<!-- bite: e381506a-0b95-44c2-a7d0-4cec9ada56eb -->

1. **Formatting with `%v` when you meant to wrap.** The message survives and the cause is lost; `Is` can never find anything through it. `%w` unless hiding the cause is deliberate.
2. **Comparing errors with `==`.** It works in tests and breaks the day someone wraps. `errors.Is` walks the chain; equality does not.
3. **Bubbling errors unchanged.** A log line reading just `not found` three layers from the cause is the classic Go failure. Each layer adds what it was doing, lowercase, no trailing punctuation.
4. **Handing `errors.As` a non-pointer.** `errors.As(err, vErr)` panics at runtime — `target must be a non-nil pointer` — because there is nowhere to write the answer. `&vErr`, always.
## Common pitfalls and traps: continued
<!-- bite: f95c5b19-5db5-4527-9792-ee6bc3c7868b -->

5. **Minting sentinels casually.** A sentinel is public API: renaming or removing it breaks every caller that identifies it. Add them for conditions callers must identify, and no others.
6. **Panicking on expected failures.** Missing files and invalid input are ordinary conditions; they return errors. Panic is for bugs — nil map writes, impossible branches — where crashing at the bug is the correct behaviour.
7. **Recovering everywhere.** A `recover` at every layer turns crashes into mysteries. The legitimate seat is the boundary — a server handler returning $500$ — and, once, at init through `must` helpers.
8. **Assuming the parent's recover covers spawned work.** It does not: `recover` sees only its own goroutine, a rule stated here and demonstrated with goroutines in the next lesson.

## Check your understanding
<!-- bite: 58a329ba-eb22-46f6-9a26-b9390bd42773 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4966342a" -->
   `fmt.Errorf("fetching user %d: %w", id, err)` versus the same line with `%v`. What differs?

   - [ ] Nothing visible; both print the same string
   - [x] With `%w` the original error stays retrievable by `errors.Is`; with `%v` it is only text
   - [ ] With `%v` the error is wrapped; `%w` only formats it

   <details><summary>Answer</summary>

   The `%w` version wraps: the chain exists, `errors.Is` and `errors.As` can walk it, and `Unwrap` reaches the cause. `%v` formats the cause into the new string and throws the value away. Use `%w` unless hiding the cause is deliberate.

   </details>

2. <!-- q: exact id="4ef8921b" answer="true" -->
   A wrapped sentinel is tested with `errors.Is(err, ErrNotFound)`. Type the result.

   <details><summary>Answer</summary>

   `true`. `errors.Is` walks the wrapping chain until it finds the sentinel itself, however many layers of context were added on top.

   </details>

3. <!-- q: gap id="59dce146" answers="pointer" -->
   `errors.As(err, &vErr)` works because the second argument is a ___ to the target variable, giving `As` somewhere to write the extracted error.

   <details><summary>Answer</summary>

   A pointer — specifically a non-nil pointer to the target variable. Passing `vErr` instead compiles and then panics with `target must be a non-nil pointer`.

   </details>

4. <!-- q: mcq id="f970406d" -->
   A caller needs the *field name* inside a validation failure, a week after the error was created and wrapped twice. Which tool, and why?

   - [ ] `errors.Is` — identity checks extract data too
   - [x] `errors.As` into a `*ValidationError` — the chain carries the typed value, data included
   - [ ] Comparing the rendered string for the field's name

   <details><summary>Answer</summary>

   `errors.As`. `Is` answers identity questions about sentinels; it cannot hand you a struct. `As` walks the same chain looking for the type, and assigns the typed value — field, reason and all — through your `&vErr`.

   </details>

5. <!-- q: open id="a2a3dc29" -->
   Three layers each return `err` unchanged, and the top logs only `not found`. Name the failure mode and the convention that fixes it.

   <details><summary>Answer</summary>

   Model answer: bubbling without context — the common Go bug this lesson names. The fix is wrapping at each layer with `%w`, each layer adding what it was doing in lowercase with no trailing punctuation, so the final message reads as a trail: the handler, the operation, the lookup, the cause.

   </details>

6. <!-- q: exact id="da54f456" answer="500" -->
   A handler panics, and the `Recoverer` middleware catches it at the boundary. Type the HTTP status the client receives.

   <details><summary>Answer</summary>

   $500$. The deferred `recover` stops the unwind, logs the stack, and answers `internal error` — one request fails, the process survives, and the bug is loud in the logs where it belongs.

   </details>

## Check your understanding: worked problems
<!-- bite: d2dd0d35-9b41-42a9-8cca-bfdf760e70fa -->

1. <!-- q: exact id="187292c1" answer="looking up rice: not found" -->
   `Find` wraps with `"looking up %s: %w"` and the sentinel's text is `not found`. Type the full message `Find("rice")` returns for a missing rice.

   <details><summary>Answer</summary>

   `looking up rice: not found` — the layer's own words first, colon-space, then the wrapped cause verbatim. That concatenation is exactly why layers stay lowercase with no trailing punctuation.

   </details>

2. <!-- q: exact id="a5b098af" answer="price" -->
   `errors.As` extracts a `ValidationError{Field: "price", Reason: "must be positive"}` from inside a wrapped chain. Type `vErr.Field`.

   <details><summary>Answer</summary>

   `price` — the data travelling inside the typed error, reached through the wrapping by `As` and written into your target variable through `&vErr`.

   </details>

3. <!-- q: exact id="6dc5b9ff" answer="400" -->
   `statusFor` receives an error wrapping a `ValidationError`, where the outer layers added context with `%w`. Type the status it returns.

   <details><summary>Answer</summary>

   $400$. `statusFor` finds no sentinel `Is` match, falls to `errors.As`, extracts the validation error through the wrapping, and answers `StatusBadRequest`.

   </details>

4. <!-- q: open id="278a3eb3" -->
   Classify each failure — panic or returned error — and defend one classification: (a) a nil map write, (b) a missing input file, (c) an index computed past the end of a slice by your own code, (d) a network call refused by the server.

   <details><summary>Answer</summary>

   Model answer: (a) and (c) are programmer errors — bugs in code the author controls — so panicking loudly at the bug is correct behaviour, and in a server they are caught at the boundary and answered $500$. (b) and (d) are ordinary conditions of the outside world; they return errors, wrapped with context on the way up, because the caller — not the crash — decides what to do about a missing file or a refused connection.

   </details>

## Practice — independent task
<!-- bite: 5e5ff96d-b6f5-4727-80c9-0ad7a76d7a6f -->

In `menu/` and `menu-experiments/`:

1. Extend `statusFor` in the menu program above with an `ErrUnauthorized` sentinel and its $401$ case, then print its line from `main` beside the existing two — the wrapped lookup, the validation, and now the unauthorized path, three statuses from one function.
2. Write `menu-experiments/wrap_typed.go`: a typed error of your own design (a struct with at least two data fields), wrapped once with `%w` and once inside a custom type with an `Unwrap() error` method, extracted with `errors.As` through both wrappings, printing the extracted fields.
3. Write `menu-experiments/boundary_check.go` in the shape of worked example 4: a handler that panics with a message of your choosing, inside `Recoverer`, driven through `httptest` — predict the status and body in a comment first, then run and compare.

**Done when** the menu program prints all three statuses, your typed error is extracted through both wrappings with its fields intact, and the test recorder shows your predicted $500$ with the stack on standard error and the clean body to the client.

## Your project so far
<!-- bite: 5a57a4e0-96aa-41c0-b88c-6a1f38d6ef11 -->

```text
menu/
├── go.mod                  ← lesson 01: module menu, written by go mod init
└── main.go                 ← lesson 05: Find returns (Item, error); sentinel, typed error, one statusFor
menu-experiments/
├── zero_check.go           ← lesson 02 worked example 1: zero values
├── string_bytes.go         ← lesson 02 worked example 2: bytes versus runes
├── divide_check.go         ← lesson 02 worked example 3: multiple returns
├── named_return_check.go   ← lesson 02 worked example 4: named return and recover
├── defer_check.go          ← lesson 02 worked example 5: defer order
├── slice_growth.go         ← lesson 03 worked example 1: append growth measured
├── slice_alias.go          ← lesson 03 worked example 2: aliasing trap and defences
├── maps_check.go           ← lesson 03 worked example 3: comma-ok and sorted keys
├── structs_check.go        ← lesson 03 worked example 4: tags, embedding, sets
├── receivers_check.go      ← lesson 04 worked example 1: receivers and Celsius
├── interfaces_check.go     ← lesson 04 worked example 2: satisfaction, io.Copy, assertions
├── consumer_check.go       ← lesson 04 worked example 3: consumer interface and fake
├── nil_trap_check.go       ← lesson 04 worked example 4: the typed-nil trap and fix
├── errors_wrap_check.go    ← worked example 1: the wrapping chain, Is versus ==
├── errors_typed_check.go   ← worked example 2: As through a custom Unwrap type
├── status_check.go         ← worked example 3: one function, four statuses
└── recover_check.go        ← worked example 4: Recoverer around a panicking handler, via httptest
```

## Tradeoffs, limits and extensions
<!-- bite: 215b10f5-9dfa-4c47-9945-2161d826acfb -->

Errors as values trade invisible control flow for visible ceremony — and the ceremony's failure mode is the one this lesson keeps naming, errors bubbled unchanged until context is gone, which wrapping exists to prevent. The chain `%w` builds is the substitute for a stack trace, and its discipline is textual: lowercase layers, colon-joined, no trailing punctuation, because humans read the concatenated string first and machines walk it second. Sentinels and typed errors divide the answers to "what happened": identity for conditions callers branch on, data for conditions callers must describe — and a sentinel, once published, is API you must keep. `panic` stays narrow by design: programmer errors crash loudly where the bug is, expected failures return values, and the single legitimate recovery seat is a boundary with a human's log stream attached. What happens to panics, errors and shared state when work spreads across goroutines is the next part of the subject, and it is stated nowhere in this lesson as exercised fact.

## Before moving on
<!-- bite: ef778deb-649b-4f0c-8f95-c24e250f46b0 -->

Failure now has a shape you can hold: a value in the second slot, wrapped layer by layer until the message tells the whole story, identified by `errors.Is`, read by `errors.As`, mapped to outcomes in one place, and replaced by a crash only where the bug is yours. The menu program fails honestly in both its directions. Everything so far has run one thing at a time, in order — and the reason Go exists, the work that runs at the same time, is the next lesson's entire subject.

**Next:** [[languages/02-go/06-goroutines-and-channels|06 — Goroutines and Channels]]. The primitives, the closing rules, `select`, deadlocks — and, there, the evidence for the same-goroutine `recover` rule this lesson only stated.

## Related
<!-- bite: 2e40d904-8a82-4826-8baa-97accb6a2592 -->
- [[languages/02-go/04-methods-and-interfaces|Methods and Interfaces]] — the nil-interface trap, which shows up as a phantom error
- [[languages/02-go/08-context|Context]] — `context.Canceled` and `DeadlineExceeded` as sentinels
- [[backend/01-foundations/03-the-request-lifecycle-1/index|The Request Lifecycle]] — where error→status mapping belongs
- [[languages/01-java/01-language/07-exceptions|Java: Exceptions]] — checked exceptions, the road not taken
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: 182d95cf-7863-40dc-a430-8f28c5e03f22 -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only, each with `go run <file>.go` and `go vet <file>` clean — `errors_wrap_check.go` (the four-layer chain string exactly as traced, `Is` true and `==` false for both the lesson's sentinel and `sql.ErrNoRows`, two unwraps landing on the fetching layer), `errors_typed_check.go` (extraction through the custom `Unwrap` type, `price` and `must be positive` printed), `status_check.go` (`404, 401, 400, 500` in order), and `recover_check.go` through `httptest` (status $500$, body `internal error`, the panic stack on standard error). The menu program above was run as a module and printed its four lines. `errors.As(err, vErr)` without the ampersand was run separately and panics `errors: target must be a non-nil pointer`, as stated. Two claims are stated, not exercised: that `recover` catches only panics in its own goroutine (its demonstration belongs to the goroutines lessons and no goroutine behaviour was run here), and that `net/http` already recovers per connection (no listening server was run; worked example 4 exercises the middleware function itself through a recorder).
- **Level:** Intermediate. **Covers:** errors as ordinary values, wrapping with `%w` and unwrapping with `Is`, `As` and `Unwrap`, sentinel versus typed errors with a central status mapping, and the narrow legitimate use of `panic` and `recover`. `[reference]` material, run-verified as above; no production Go project stands behind these notes yet.
