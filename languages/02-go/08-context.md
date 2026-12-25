---
id: 8021335e-58cb-4e50-9fab-d09818ee6608
---

# Context

**A context is a value passed through Go code to say "stop, nobody needs this any more" or "give up after two seconds".**

## Before you start
<!-- bite: 18effa82-9b9e-401c-af78-9ed6bcae8c66 -->

You need the `menu/` program from [[languages/02-go/07-concurrency-patterns|07 — Concurrency Patterns]]: a three-worker pool discounting dishes, sorted before printing, and a `sync.Mutex` counter the race detector cleared. You should be able to say what `select` does with a `done` channel, because a context's `Done` channel is that pattern standardised, and what `errors.Is` does with a sentinel, because cancellation reasons are sentinels too. This lesson keeps the menu report and gives it a deadline: the report runs under a timeout context, and a cancelled context stops it before the first dish.

After this lesson you will be able to:

1. Create contexts with `Background`, `TODO`, `WithCancel`, `WithTimeout` and `WithDeadline`, and say who owns each cancel function.
2. Consume a context with `select` on `Done()` or by polling `Err()` in a long loop, and identify `context.Canceled` and `context.DeadlineExceeded` with `errors.Is`.
3. Trace cancellation propagating down a context tree, and predict which descendants a cancel reaches.
4. Use `context.WithValue` for request-scoped data with an unexported key type, and say why it must never become an argument-passing junk drawer.

## What context is
<!-- bite: a8be327a-c948-4936-bfd1-c598bf9939a8 -->

When you close an app halfway through loading a page, the server should stop the work it was doing for you. But what carries that instruction — "the client is gone, stop" — from the connection, through the handler, into a database call three layers down, and into a goroutine doing something else entirely? Not a shared variable, which anyone could overwrite, and not a return value, which only travels upward. The instruction has to travel *downward*, alongside the work, in a value every layer receives and can listen to. That value is a context: cancellation and deadlines propagated across API boundaries and goroutines, in one small interface.

## Think of it like this
<!-- bite: 6823166b-5657-4f9b-8bc3-e89f62261f1a -->

Think of a tour leader with a whistle, walking a group through a museum. She holds the itinerary; when her whistle blows, every room she is responsible for winds down — the current room empties, the next room stops preparing, and nobody keeps setting up exhibits for a group that has left.

**Where the analogy stops working.** The whistle is one broadcast to people who can hear it, but a context is inherited: each room's assistant carries a copy clipped to their own instructions, so cancelling one room's stops only that room and the rooms beneath it, while the leader's whistle stops everything. Cancellation in Go is a tree, not a shout — the picture below in this lesson draws exactly which branches a cancel reaches.

## Where we stopped
<!-- bite: 0236f43e-6063-48bc-ae70-2abbe45b01ba -->

`menu/main.go` holds the [[languages/02-go/07-concurrency-patterns|lesson 07]] program: the error lines, then a three-worker pool printing the discounted menu sorted by name. `menu-experiments/` holds the twenty-eight standalone programs from [[languages/02-go/02-language-fundamentals|lesson 02]] to [[languages/02-go/07-concurrency-patterns|lesson 07]]. This lesson rebuilds the report around contexts — a live two-second deadline that completes, and an already-cancelled context that refuses before the first dish — and adds four experiments: a worker stopped by cancel, a timeout beaten and then missed, a cancellation tree probed branch by branch, and values carried under typed and bare-string keys beside an HTTP request context.

## Terms used in this lesson
<!-- bite: fc82f099-e311-465c-8112-10e265b2acb2 -->

1. **Context**: A value of type `context.Context` carrying cancellation, an optional deadline, and optional values down a call chain. It belongs to one call, not to a long-lived object.
2. **`Done()` channel**: The channel a context closes when it is cancelled. Selecting on it is how a goroutine learns to stop.
3. **Cancel function**: The function returned beside a derived context by `WithCancel`, `WithTimeout` or `WithDeadline`. Calling it cancels that context and every descendant. The caller who created the context owns it.
4. **Deadline and timeout**: A deadline is a point in time; a timeout is a duration from now. `WithDeadline` takes the first form, `WithTimeout` the second. Whichever fires first — the deadline, a parent's cancel, or a parent's earlier deadline — ends the derived context.
5. **Cancellation reasons**: The sentinels `context.Canceled` and `context.DeadlineExceeded`, returned by `Err()` once a context is done and identified by callers with `errors.Is`. While a context is live, `Err()` returns `nil`.
## Terms used in this lesson: continued
<!-- bite: 87265ecc-954e-4d04-8386-4d1f0c81cef1 -->

6. **Propagation**: The tree behaviour of contexts. Cancelling a parent cancels every descendant, because each derived context listens to its parent; cancelling one child leaves its siblings and parent untouched.
7. **`WithValue`**: Deriving a context that carries one key-value pair, retrieved with `Value(key)`. The parent context is unchanged; the result is a new context.
8. **Value key**: The key passed to `WithValue`. An unexported struct type defined by one package is unique by construction; a bare string such as `"user"` can be chosen independently by two packages and silently collide.

## The problem it solves
<!-- bite: b2e1bdd9-912a-4c74-a824-abb5e561009c -->

A request arrives. Your handler calls a service, which calls a database and two HTTP APIs, each on its own goroutine. The client disconnects after 200ms.

Without a mechanism to say "stop, nobody wants this any more", every one of those goroutines runs to completion, holding a database connection and burning CPU for a response nobody will read. Under load that's how a service falls over: not from the work it's doing, but from work it should have abandoned.

`context.Context` is that mechanism — **cancellation and deadlines propagated across API boundaries and goroutines.**

```go
type Context interface {
	Deadline() (deadline time.Time, ok bool)
	Done() <-chan struct{}      // closed when cancelled
	Err() error                 // why it was cancelled
	Value(key any) any
}
```

The whole design rests on `Done()` being a channel you can `select` on — which is why it composes with everything in [[languages/02-go/06-goroutines-and-channels|goroutines and channels]].

## Creating contexts
<!-- bite: de4c14ac-6ff3-432b-993c-7763bd8fda54 -->

```go
ctx := context.Background()   // the root; use in main, init, tests
ctx := context.TODO()         // "I haven't worked out the plumbing yet"

ctx, cancel := context.WithCancel(parent)
ctx, cancel := context.WithTimeout(parent, 5*time.Second)
ctx, cancel := context.WithDeadline(parent, someTime)
defer cancel()                // ALWAYS — even on the success path
```

> **`defer cancel()` is not optional.** Skipping it leaks the context and its timer until the parent is cancelled. `go vet` flags the obvious cases — run-verified: discarding the cancel function from a `WithTimeout` call makes `vet` report that the cancel function should be called, not discarded, to avoid a context leak — but it can't catch all of them.

Contexts form a **tree**. Cancelling a parent cancels every descendant, which is exactly the propagation you want: the request context is cancelled, and every database call and outbound request beneath it stops. Worked example 3 probes the tree directly.

## Consuming a context
<!-- bite: ada76570-1d03-4725-86fb-9f4a7e6d2e17 -->

This consumption loop is a **fragment** — `jobs` and `process` are placeholders; worked example 1 runs the shape complete:

```go
func work(ctx context.Context) error {
	for {
		select {
		case <-ctx.Done():
			return ctx.Err()          // context.Canceled or DeadlineExceeded
		case job := <-jobs:
			process(job)
		}
	}
}
```

## Consuming a context: polling a computation
<!-- bite: dec93285-eaf5-4603-8863-36850cdf284b -->

For long CPU-bound loops with nothing to select on, poll:

```go
for i, item := range items {
	if i%1000 == 0 {
		if err := ctx.Err(); err != nil { return err }
	}
	process(item)
}
```

Polling every $1000$ items is the shape, not a law: poll often enough that the loop notices promptly, rarely enough that the check costs nothing — and every $1000$ is a guess to revisit, not a constant of nature. `ctx.Err()` returns `nil` while live, then `context.Canceled` or `context.DeadlineExceeded`. Both are sentinels — check with `errors.Is`, since callers will have wrapped them. → [[languages/02-go/05-errors|Errors]]

## The rules
<!-- bite: b96434a6-c0a9-4094-8e2c-ddcddd38631c -->

**1. `ctx` is the first parameter, always named `ctx`.**

```go
func GetUser(ctx context.Context, id int) (*User, error)
```

Not the second, not in an options struct. This is enforced by convention so strongly that violating it reads as a mistake.

**2. Never store a context in a struct.** It belongs to a call, not to an object. The one accepted exception is a struct that *is* a request, and even then it's frowned on.

**3. Never pass a nil context.** Use `context.TODO()` if you genuinely don't have one yet — it's greppable, which is the point. `Background` says "this is a root"; `TODO` says "someone still owes this call a real context". Both differ from `nil`, which panics deep in the first `Done()` or `Err()` call that touches it and says nothing about who was careless.

## The rules: ownership and immutability
<!-- bite: 4e5d2ba5-f0c4-4666-94d3-f17025f24124 -->

**4. The caller owns cancellation.** A function that receives a context should not cancel it.

**5. Contexts are immutable.** `WithValue`/`WithTimeout` return *new* contexts; the parent is unchanged.

## `context.Value` — the part to be careful with
<!-- bite: 90bf3e0b-ac12-45a6-a44b-889562622f98 -->

```go
type ctxKey struct{}                            // unexported type — collision-proof

ctx = context.WithValue(ctx, ctxKey{}, traceID)
traceID, ok := ctx.Value(ctxKey{}).(string)
```

Never use a bare string as a key — two packages using `"user"` will silently clobber each other. An unexported struct type is unique by construction. Worked example 4 runs both keys and prints the clobber happening.

## `context.Value`: the junk drawer test
<!-- bite: 2913e269-6608-47f9-88f3-e5ea4c983385 -->

The real rule:

> **Context values are for request-scoped data that crosses API boundaries — not for passing arguments.**

Legitimate: trace/correlation IDs, authenticated user identity, request-scoped loggers. Illegitimate: anything a function actually needs to do its job. If a function can't work without a value, it should be a parameter — the type system should enforce it, not a runtime lookup returning `any`.

The smell to watch for is a handler pulling five values out of the context and a `nil` panic when one is missing. Values are untyped and unchecked; every one you add is a runtime failure you moved out of the compiler's reach.

## In the standard library
<!-- bite: e9932e1c-10c0-4e68-b509-fa86ea9f3253 -->

Context is wired through everything that does I/O. This is a **fragment** — the building blocks, run in pieces by worked example 4:

```go
req, _ := http.NewRequestWithContext(ctx, "GET", url, nil)
resp, err := http.DefaultClient.Do(req)     // aborts if ctx is cancelled

rows, err := db.QueryContext(ctx, "SELECT ...")   // cancels the query
tx, err := db.BeginTx(ctx, nil)
```

## In the standard library: the server side
<!-- bite: 8f723e5d-5eeb-4b02-81a4-eca6f131afe7 -->

Server-side, `net/http` gives you a context already cancelled when the client disconnects:

```go
func handler(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()      // cancelled on client disconnect
	user, err := svc.GetUser(ctx, id)
	...
}
```

**Pass that context all the way down.** A `db.Query` without the request context is a query that keeps running after the client has gone — the exact failure this whole mechanism exists to prevent. Any `QueryContext`-shaped function called with `context.Background()` deep in a request path is a bug. What was run for this lesson is the construction half — a request built on a cancellable context, whose `Context().Err()` flips when the cancel fires; the live disconnect behaviour of a listening server was not exercised, and the database calls above are stated shapes using the variables this fragment already assumes.

## Timeouts stack
<!-- bite: 50a05a1b-150c-46a0-abaa-28986f88360e -->

```go
ctx, cancel := context.WithTimeout(r.Context(), 3*time.Second)
defer cancel()
```

The derived context fires at whichever comes first: the 3-second timeout, or the client disconnecting. Deriving a shorter timeout for a specific downstream call is how you stop one slow dependency consuming the whole request budget — the deadline-propagation idea from [[backend/interview/01-production-debugging|production debugging]], made concrete by the language.

Go's context is unusually good at this compared to most ecosystems, where cancellation is bolted on per-library if it exists at all. It's a real argument for Go in service code. That last judgement is argument, not measurement: what this lesson measured is the propagation itself, in the worked examples below.

## The menu program now reports under a deadline
<!-- bite: 04dcd335-14fe-4434-ac66-c33cecac36af -->

Replace `menu/main.go` with this lesson's version. The error lines stay. The report is now `discountedReport` taking a context: it polls `ctx.Err()` before each dish, so a cancelled context refuses before doing work, and a live one completes. `main` runs it twice — under a two-second timeout that completes, and under a context cancelled before the call, which reports `context canceled`, identified with `errors.Is`. Run it and `go vet ./...` from inside `menu/`:

```go
package main

import (
	"context"
	"errors"
	"fmt"
	"net/http"
	"time"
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

func discountedReport(ctx context.Context, items []Item) ([]string, error) {
	var lines []string
	for _, it := range items {
		if err := ctx.Err(); err != nil {
			return nil, err
		}
		lines = append(lines, fmt.Sprintf("%s %d", it.Name, it.PriceCents-it.PriceCents/10))
	}
	return lines, nil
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
	cancelled, cancelNow := context.WithCancel(context.Background())
	cancelNow()
	if _, err := discountedReport(cancelled, menu.Items); err != nil {
		fmt.Println("cancelled report:", err, "is canceled:", errors.Is(err, context.Canceled))
	}
}
```

**Done when** it prints the wrapped lookup with status $404$, the three discounted lines `jollof 2700`, `rice 2250`, `beans 1620` in menu order under the live deadline, then `cancelled report: context canceled is canceled: true` — the same function refusing instantly under a dead context, with the reason identified by `errors.Is`.

## Worked example 1: a worker stopped by cancel
<!-- bite: 8252aadc-d926-455c-828d-51cbe10d0605 -->

Save as `menu-experiments/cancel_check.go` and run it. The worker ticks every $10$ milliseconds and would tick forever; `main` sleeps $80$ milliseconds, cancels, and receives the worker's returned error. Elapsed time is printed as inequalities, because exact times are the machine's business, not the programme's promise:

```go
package main

import (
	"context"
	"fmt"
	"time"
)

func work(ctx context.Context, ticks chan<- int) error {
	n := 0
	for {
		select {
		case <-ctx.Done():
			return ctx.Err()
		case <-time.After(10 * time.Millisecond):
			n++
			ticks <- n
		}
	}
}

func main() {
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	ticks := make(chan int)
	done := make(chan error, 1)
	go func() {
		done <- work(ctx, ticks)
	}()
	start := time.Now()
	time.Sleep(80 * time.Millisecond)
	cancel()
	go func() {
		for range ticks {
		}
	}()
	err := <-done
	elapsed := time.Since(start)
	fmt.Println("worker returned:", err)
	fmt.Printf("elapsed at least 80ms: %v\n", elapsed >= 80*time.Millisecond)
	fmt.Printf("elapsed under 2s: %v\n", elapsed < 2*time.Second)
}
```

It printed `worker returned: context canceled`, then `true` for both inequalities: at least $80$ milliseconds had elapsed — `main` slept that long before cancelling, and a sleep guarantees at least its duration — and under $2$ seconds, nowhere near the forever the worker was set up for. The exact elapsed milliseconds are deliberately not printed as a promise; on your machine the `true` lines are the claim, and the tick count is small enough that the worker plainly stopped early rather than finishing.

## Worked example 2: a timeout beaten, then missed
<!-- bite: a4128e23-3266-4c23-8d80-906c0a3536e8 -->

Save as `menu-experiments/timeout_check.go` and run it. One function, `slowWork`, either finishes its delay or returns the context's error. First call: $20$ milliseconds of work inside a $500$ millisecond timeout. Second: $5$ seconds of work inside $100$ milliseconds:

```go
package main

import (
	"context"
	"errors"
	"fmt"
	"time"
)

func slowWork(ctx context.Context, delay time.Duration) (string, error) {
	select {
	case <-ctx.Done():
		return "", ctx.Err()
	case <-time.After(delay):
		return "finished", nil
	}
}

func main() {
	ctx, cancel := context.WithTimeout(context.Background(), 500*time.Millisecond)
	result, err := slowWork(ctx, 20*time.Millisecond)
	fmt.Println("fast work:", result, err)
	cancel()

	ctx2, cancel2 := context.WithTimeout(context.Background(), 100*time.Millisecond)
	defer cancel2()
	start := time.Now()
	result, err = slowWork(ctx2, 5*time.Second)
	elapsed := time.Since(start)
	fmt.Println("slow work:", result, err)
	fmt.Println("is DeadlineExceeded:", errors.Is(err, context.DeadlineExceeded))
	fmt.Printf("elapsed at least 100ms: %v\n", elapsed >= 100*time.Millisecond)
	fmt.Printf("elapsed under 2s: %v\n", elapsed < 2*time.Second)
}
```

It printed `fast work: finished <nil>` — the work beat its deadline and the result came back normally — then `slow work:  context deadline exceeded` (the empty result leaves two spaces), `is DeadlineExceeded: true`, and both inequalities `true`: at least $100$ milliseconds, the timer's guarantee, and under $2$ seconds against $5$ seconds of offered work. The two errors are the two sentinels doing different jobs: beating a deadline is unremarkable success, missing one is `DeadlineExceeded`, and a manual cancel would have said `Canceled` instead.

## Worked example 3: cancelling one branch of the tree
<!-- bite: dec19633-157e-4259-944f-807a382fecda -->

Save as `menu-experiments/propagation_check.go` and run it. A parent with two children, where the first child has a grandchild. The programme cancels child A, reads every `Err()`, then cancels the parent and reads child B again:

```go
package main

import (
	"context"
	"fmt"
)

func state(label string, ctx context.Context) {
	fmt.Println(label, "err:", ctx.Err())
}

func main() {
	parent, cancelParent := context.WithCancel(context.Background())
	defer cancelParent()
	childA, cancelA := context.WithCancel(parent)
	defer cancelA()
	grandchild, cancelGrandchild := context.WithCancel(childA)
	defer cancelGrandchild()
	childB, cancelB := context.WithCancel(parent)
	defer cancelB()

	cancelA()
	state("after cancel childA, grandchild:", grandchild)
	state("after cancel childA, childB:", childB)
	state("after cancel childA, parent:", parent)

	cancelParent()
	state("after cancel parent, childB:", childB)
}
```

It printed, in order: after cancelling child A, the grandchild `err: context canceled` while child B and the parent both read `err: <nil>`; after cancelling the parent, child B `err: context canceled`. One operation at a time: `cancelA()` reached exactly the subtree under child A — itself and the grandchild — and nothing else; `cancelParent()` then reached the whole tree. The same four lines printed identically across repeated runs recorded for this lesson, because propagation here is a state question (`Err()` after a cancel), not a race between goroutines.

## Seeing the cancellation tree
<!-- bite: 1b048b67-c835-4920-8444-1ca31f392bb5 -->

The tree from worked example 3 as one picture: cancelling child A reaches the grandchild and leaves child B untouched, while cancelling the parent reaches everybody below it.

![The context cancellation tree pictured: a parent context with two children, child A which has its own grandchild, and child B, where cancelling child A cancels the grandchild and leaves child B and the parent untouched with nil errors, while cancelling the parent cancels every descendant](images/go-context-tree.svg)

## Worked example 4: typed values, a bare-string clobber, and a request context
<!-- bite: a2f2a205-79d6-489f-a710-26fa51d7473b -->

Save as `menu-experiments/value_check.go` and run it. Three acts: a value stored under an unexported struct key comes back; a value stored twice under the bare string `"user"` comes back as the second store; and a request built with `NewRequestWithContext` shows its context live, then cancelled:

```go
package main

import (
	"context"
	"errors"
	"fmt"
	"net/http"
)

type ctxKey struct{}

func main() {
	ctx := context.WithValue(context.Background(), ctxKey{}, "trace-123")
	fmt.Println("typed key:", ctx.Value(ctxKey{}))

	bare := context.WithValue(context.Background(), "user", "ada")
	bare = context.WithValue(bare, "user", "grace")
	fmt.Println("bare string key after second store:", bare.Value("user"))

	reqCtx, cancel := context.WithCancel(context.Background())
	req, _ := http.NewRequestWithContext(reqCtx, "GET", "http://example.invalid/menu", nil)
	fmt.Println("request context live err:", req.Context().Err())
	cancel()
	fmt.Println("request context after cancel is canceled:", errors.Is(req.Context().Err(), context.Canceled))
}
```

It printed `typed key: trace-123`, then `bare string key after second store: grace` — the second `"user"` store silently replaced the first, which is the collision the typed key exists to prevent: no other package can name `ctxKey{}` from outside this one. Then `request context live err: <nil>` and `request context after cancel is canceled: true`: the request carries the exact context it was built with, and cancelling that context is visible through `req.Context()` immediately. No network request was made — `example.invalid` is never dialled; the construction is the claim.

## The Go in this lesson
<!-- bite: e3848c8e-5421-4126-92fa-555823e41fd8 -->

1. **`context.Context`**: `Deadline`, `Done`, `Err`, `Value` — the whole interface, resting on `Done` being a channel `select` can wait on.
2. **Roots**: `Background()` at `main`, `init` and tests; `TODO()` where the plumbing is not yet worked out. Never `nil`, never stored in a struct.
3. **Derivation**: `WithCancel`, `WithTimeout`, `WithDeadline`, each returning a new context and a cancel function the caller owns and defers — `go vet` flags the discarded-cancel case.
4. **Consumption**: `select` on `Done()` for things that wait, polling `Err()` for loops that compute, with `Canceled` and `DeadlineExceeded` checked by `errors.Is`.
5. **Propagation**: A tree where a parent's cancel reaches every descendant and a child's cancel reaches only its own subtree.
6. **`WithValue` discipline**: Unexported key types, request-scoped data only — trace IDs and identity in, function arguments out.
7. **Standard library wiring**: `NewRequestWithContext`, `QueryContext`, `BeginTx`, and the server's `r.Context()` — pass the caller's context down, never a fresh `Background()` deep in a request path.

## Common pitfalls and traps
<!-- bite: 2de4f9a6-eccc-49c2-8837-66fccdfb4691 -->

1. **Forgetting `defer cancel()`.** The context and its timer leak until the parent dies. Deferred on every path, including success.
2. **Creating a fresh `context.Background()` deep in a request path.** That context can never be cancelled by the disconnect, so the work it guards runs for a client who has gone.
3. **Storing a context in a struct.** A context belongs to a call. One stored in a long-lived object outlives the request it was born in and cancels the wrong work, or nothing.
## Common pitfalls and traps: continued
<!-- bite: 0886393a-2aa6-41bc-9f56-db27b5b8a1b2 -->

4. **Passing `nil` instead of a context.** The panic arrives later, inside someone else's `Done()` call, with no pointer to the careless caller. `TODO()` is greppable and honest.
5. **Comparing cancellation errors with `==`.** Wrapped errors break equality. `errors.Is(err, context.Canceled)` is the check.
6. **Using `WithValue` for arguments.** Five values pulled from a context and a `nil` panic when one is missing is the smell. If a function needs it to work, it is a parameter.
7. **Bare string value keys.** Two packages choosing `"user"` clobber each other in silence — worked example 4 printed the clobber. Unexported struct keys cannot collide.

## Check your understanding
<!-- bite: bac98c46-1e1b-41f2-88a2-c2c7786599ef -->

Try each one before you open the answer.

1. <!-- q: mcq id="dd1abd74" -->
   A function derives a timeout context and returns a result without ever calling its cancel function. What leaks, and until when?

   - [ ] Nothing; the context is garbage collected on return
   - [x] The context and its timer, until the parent context is cancelled
   - [ ] The result value, until the caller reads it

   <details><summary>Answer</summary>

   The context and its timer leak until the parent is cancelled. That is why `defer cancel()` belongs on every path: `go vet` flags the discarded-cancel case, but only the defer covers all of them.

   </details>

2. <!-- q: exact id="2bc0ffb1" answer="true" -->
   A `WithTimeout` context expires while work is running, and the worker returns `ctx.Err()`. Type `true` or `false` for `errors.Is(err, context.DeadlineExceeded)`.

   <details><summary>Answer</summary>

   `true`. Expiry by deadline reports the `DeadlineExceeded` sentinel; a manual cancel would have reported `Canceled` instead, and `errors.Is` is how a caller tells them apart through any wrapping.

   </details>

3. <!-- q: gap id="1de7c58b" answers="first" -->
   By unbreakable convention, the context parameter is named `ctx` and sits ___ in the parameter list — `func GetUser(ctx context.Context, id int)`.

   <details><summary>Answer</summary>

   First. Not second, not inside an options struct: the convention is strong enough that breaking it reads as a mistake, which is what makes context plumbing greppable in code you did not write.

   </details>

4. <!-- q: mcq id="50280638" -->
   A handler takes a `db.QueryContext(ctx, ...)` call and passes `context.Background()` instead of the request context. What breaks?

   - [ ] Nothing; the query runs faster without request state
   - [ ] The query fails to compile
   - [x] The query keeps running after the client disconnects, because nothing can cancel it

   <details><summary>Answer</summary>

   The disconnect stops reaching the query. `Background()` is a root with no parent to cancel it, so the exact failure context exists to prevent — work continuing for a gone client — is back, one call deep.

   </details>

5. <!-- q: open id="14e5549c" -->
   A handler pulls five values out of its context with `Value`, type-asserts each without checking, and panics when one is absent. Name the discipline this violates and the rule for what may live in a context.

   <details><summary>Answer</summary>

   Model answer: `WithValue` has become a junk drawer — arguments smuggled past the type system. Context values are for request-scoped data that crosses API boundaries (trace/correlation IDs, authenticated identity, request-scoped loggers). Anything a function needs to do its job is a parameter, so the compiler enforces it instead of a runtime lookup returning `any`.

   </details>

6. <!-- q: mcq id="6be75900" -->
   A parent context has children A (with a grandchild) and B. Only child A's cancel function is called. What is the grandchild's `Err()` afterwards?

   - [ ] `nil`; only the cancelled context itself changes
   - [x] `context canceled`; cancellation propagates to every descendant
   - [ ] `context deadline exceeded`

   <details><summary>Answer</summary>

   `context canceled`. The grandchild derives from child A, so child A's cancel reaches it, while child B and the parent keep a `nil` error — the tree shape worked example 3 printed branch by branch.

   </details>

## Check your understanding: worked problems
<!-- bite: 097c541b-bfa2-4016-b1a6-88ce7dafe29b -->

1. <!-- q: exact id="198f3e0d" answer="100" -->
   `slowWork` waits $5$ seconds or context expiry, whichever comes first, under a $100$ millisecond timeout. At least how many milliseconds elapse before it returns `DeadlineExceeded`? Type just the number.

   <details><summary>Answer</summary>

   $100$. A timer guarantees at least its duration, so the return cannot come before $100$ milliseconds — and the worked example's inequality printed exactly that guarantee, `true`, with the return also landing under $2$ seconds against $5$ seconds of offered work.

   </details>

2. <!-- q: exact id="98e7f6ea" answer="context canceled" accept="context canceled" -->
   After `cancelA()` in the propagation programme, the grandchild's `Err()` is read. Type its text.

   <details><summary>Answer</summary>

   `context canceled`. Child A's subtree — child A and its grandchild — is cancelled by that one call, while child B and the parent still read `nil` until the parent itself is cancelled.

   </details>

3. <!-- q: exact id="76c59e20" answer="grace" -->
   `bare` first stores `"ada"` under the string key `"user"`, then stores `"grace"` under the same key. Type `bare.Value("user")`.

   <details><summary>Answer</summary>

   `grace`. The second store under an identical bare-string key replaces the first in silence — the printed clobber from the values worked example, and the reason an unexported struct key type is collision-proof by construction.

   </details>

4. <!-- q: open id="74570c79" -->
   Classify each candidate for `WithValue` — legitimate context value or parameter — and defend one: (a) a trace/correlation ID; (b) a page size a query function needs to do its job; (c) the authenticated user's identity; (d) a feature flag read deep in a helper.

   <details><summary>Answer</summary>

   Model answer: (a) and (c) are legitimate — request-scoped data crossing API boundaries, which is the rule. (b) is a parameter: the function cannot work without it, so the type system should enforce it. (d) is the junk-drawer smell in miniature: a helper's configuration belongs in its signature, where a missing flag is a compile error instead of a silent wrong branch.

   </details>

## Practice — independent task
<!-- bite: fd35a096-6ab6-4603-a2f5-d0670b396d66 -->

In `menu/` and `menu-experiments/`:

1. In the menu program, shorten the report timeout to $0$ duration — predict in a comment which of the two report lines changes and with which sentinel, run it, then restore the two-second timeout.
2. Write `menu-experiments/propagation_predict.go`: a parent, two children, and a grandchild under the first child, in a different shape from worked example 3. Predict in comments the `Err()` of all four after cancelling the *second* child, then print them and compare.
3. Audit the menu program: every `context.Background()` call should sit only at a root (`main`, and the cancelled-context construction that stands in for a caller). Move any that crept into helper functions into `ctx` parameters, and state in one sentence beside the change why a helper must never mint its own root deep in a call chain.

**Done when** the zero-timeout run prints the deadline sentinel on the report line exactly as predicted, your predicted `Err()` values match the printed ones branch by branch, and the menu helpers take their contexts from callers with roots only where roots belong.

## Your project so far
<!-- bite: 451cad1a-6884-42fe-83d2-19105de73955 -->

```text
menu/
├── go.mod                  ← lesson 01: module menu, written by go mod init
└── main.go                 ← lesson 08: errors as in lesson 05; the report takes a context, live deadline completes, cancelled refuses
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

## Your project so far: the concurrency experiments
<!-- bite: 6837a787-fb86-4625-aef1-5eca4c736d3a -->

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
└── race_fixed_check.go     ← lesson 07 worked example 5: the same counter behind a mutex, detector silent
```

## Your project so far: the context experiments
<!-- bite: b370f702-b052-454a-87c9-357f10f9e7c9 -->

```text
menu-experiments/
├── cancel_check.go         ← worked example 1: a ticking worker stopped by cancel, elapsed as inequalities
├── timeout_check.go        ← worked example 2: work beating and missing its deadline
├── propagation_check.go    ← worked example 3: one subtree cancelled, the rest untouched
└── value_check.go          ← worked example 4: typed key, bare-string clobber, request context
```

## Tradeoffs, limits and extensions
<!-- bite: b22a39dc-c77f-402e-b272-4887d2637c64 -->

A context buys downward-travelling cancellation at the price of a discipline the compiler cannot enforce: first parameter, never stored, never `nil`, cancel always deferred, values only for request-scoped data. Every part of that list is convention, which is why violating any item reads as a mistake to a Go reader — the mechanism works precisely because the convention holds everywhere. The costs are real but small: a `Done` channel and a propagation listener per derived context, a timer per timeout, and the care to pass the caller's context all the way down instead of minting a root that disconnects the safety net. Against those, the failure mode removed is the expensive one: work running to completion for clients who left, holding connections and burning CPU under load. The `WithValue` half remains the contested edge — typed keys and the request-scoped rule keep it honest, and every value added beyond them is a runtime failure moved out of the compiler's reach.

## Before moving on
<!-- bite: 93d85102-3471-4e67-9424-470be7378f8f -->

One signal now travels down every call chain in the menu program: a deadline it can beat, a cancel it obeys before the first dish, a tree whose branches you can predict, and values riding along under keys that cannot collide. The report job that began as one goroutine in [[languages/02-go/06-goroutines-and-channels|lesson 06]] can now be abandoned cleanly from any depth. Everything the concurrency lessons built — pools, pipelines, merges — takes this same context as its stop signal, which is why threaded correctly it disappears into the signatures and the code reads as ordinary work with an exit.

**Next:** [[languages/02-go/09-generics|09 — Generics]]. Type parameters and constraints — and the honest answer to when they should be used, which is less often than the feature tour suggests.

## Related
<!-- bite: 89f4bfb2-bf2a-42da-87e6-bbf4925ca811 -->

- [[languages/02-go/07-concurrency-patterns|Concurrency Patterns]] — `errgroup.WithContext`
- [[languages/02-go/06-goroutines-and-channels|Goroutines and Channels]] — the `Done()` channel
- [[backend/frameworks/net-http/index|Go Backends]] — context through a real HTTP stack
- [[architecture/03-architectural-patterns/02-resilience-patterns/index|Resilience Patterns]] — timeouts and deadlines as a design concern
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: fb258c95-5e3f-43e0-9139-8c19ba6f4c44 -->

- **Run-verified:** the complete programmes printed here were compiled and run on the authoring machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only, each with `go run <file>.go` and `go vet <file>` clean — `cancel_check.go` (`worker returned: context canceled`, with `elapsed at least 80ms: true` and `elapsed under 2s: true` — inequalities only, as the lesson states, against a worker that would otherwise tick forever), `timeout_check.go` (`fast work: finished <nil>`; `slow work:  context deadline exceeded` with `errors.Is` true and both elapsed inequalities `true` — at least $100$ milliseconds, under $2$ seconds against $5$ seconds of offered work), `propagation_check.go` (the grandchild cancelled by child A's cancel while child B and the parent read `nil`, then child B cancelled by the parent's — identical output across five recorded runs), and `value_check.go` (`typed key: trace-123`; the bare string key reading `grace` after the second store clobbered `ada`; a request built with `NewRequestWithContext` reading a live `nil` error then `context canceled` by `errors.Is` after cancel — no network dialled). The menu program above was run as a module and printed the deadline report in menu order, then `cancelled report: context canceled is canceled: true`. The `defer cancel()` vet claim was run separately: discarding a `WithTimeout` cancel function makes `go vet` report the cancel function should be called, not discarded, exit $1$ — the obvious case only, exactly as the lesson words it.
- Stated, not exercised: the live server behaviour that `net/http` cancels `r.Context()` on client disconnect and that `QueryContext`/`BeginTx` abort on cancel (no listening server and no database were run; the request-context construction half was run in worked example 4), the claim that Go's context compares unusually well against other ecosystems, and the deadline-propagation design argument linked from "Timeouts stack".
- **Level:** Intermediate. **Covers:** the `context.Context` interface and its `Done` channel, creation with `Background`/`TODO`/`WithCancel`/`WithTimeout`/`WithDeadline` and the `defer cancel()` rule, consumption by `select` and polling, the five plumbing rules, propagation down the context tree, `WithValue` discipline against the junk drawer, and the standard library wiring. `[reference]` material, run-verified as above; no production Go project stands behind these notes yet.
