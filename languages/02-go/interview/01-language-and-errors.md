---
id: 73b612be-0b94-491b-b318-1ddcb7930dba
kind: interview-bank
---

# Go Interview Questions: Language and Errors

Go interviews screen the value model and the traps that follow from it: zero values, slice headers, the nil-interface pair, and errors you return instead of throw. Every code block in this file was run on the authoring machine (`go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only) while this bank was built; outputs quoted are that run's, with nondeterministic parts labelled. Each question links back to the converted lesson that teaches it.

## Values, zero and slices

### Zero values: ready or not?
<!-- q: interview id="b6d6b339" level="intermediate" hot="2" -->

What is a Go zero value, and which types are actually usable before you initialise them?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Every declared variable already holds a value: numbers $0$, string empty, bool `false`, pointers, slices, maps, channels, functions and interfaces `nil`, and a struct with every field at its zero value.
- `bytes.Buffer` and `sync.Mutex` are *designed* to be used at zero — the programme below writes to a fresh buffer and locks a fresh mutex with no constructor call.
- A nil slice is usable: `len` is $0$ and `append` allocates for you, as printed below.
- A nil map is the sharp exception: reading it returns the zero value (`m["missing"]` printed $0$), but the first write panics with `assignment to entry in nil map` — run separately, that was its first panic line.
- So "zero value means ready" is a per-type design fact, not a language guarantee: ask *who wrote this type's zero behaviour*, and `make` every map you mean to write to.

```go
package main

import (
	"bytes"
	"fmt"
	"sync"
)

func main() {
	var n int
	var s string
	var b bool
	var sl []int
	var m map[string]int
	fmt.Printf("int %d string %q bool %v nilslice len %d nilmap len %d\n", n, s, b, len(sl), len(m))
	sl = append(sl, 1)
	fmt.Println("append to nil slice:", sl)
	var buf bytes.Buffer
	buf.WriteString("(buffer ready at zero)")
	fmt.Println(buf.String())
	var mu sync.Mutex
	mu.Lock()
	mu.Unlock()
	fmt.Println("mutex locked and unlocked at zero")
	fmt.Println("read nil map:", m["missing"])
}
```

```text
int 0 string "" bool false nilslice len 0 nilmap len 0
append to nil slice: [1]
(buffer ready at zero)
mutex locked and unlocked at zero
read nil map: 0
```

**Follow-up:** Why does append rescue a nil slice but nothing rescues a nil map write?

**Detail worth adding:** Append is a builtin that can allocate: handed a nil header it makes a backing array and returns a new header, which is why you must assign its result. A map write has no such second chance — the map header itself is nil, there is nowhere to insert, and the runtime panics rather than inventing storage you never asked for. `make(map[T]U)` is the one-line fix, and `make([]T, 0, n)` is still the performance version of the slice fix ([[languages/02-go/02-language-fundamentals|lesson 02]], [[languages/02-go/03-composite-types|lesson 03]]).

**Revise:** [[languages/02-go/02-language-fundamentals|Language Fundamentals]].

</details>

### iota enums: how do they mature?
<!-- q: interview id="6d920762" level="intermediate" hot="1" -->

Show me a Go enum. Where does the simple version break?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `iota` numbers consecutive `const` declarations in a block starting at $0$; it is a counting position, not a stored value.
- The beginner form is a bare `type Status int` plus constants — and it prints as a number, accepts any integer (`Status(9)` compiles), and its zero value silently means the first case.
- Maturing it means giving the type behaviour: a `String()` method so it prints `ok`, `created`, `not found` instead of $0, 1, 2$.
- The mature form also survives out-of-range values: unknown integers get a fallback string (`status 9` below) instead of an index panic.
- And decide the zero value deliberately: if `StatusOK` at $0$ is not a safe default for your field, start `iota` at $1$ or add an explicit `StatusUnknown` first.

```go
package main

import "fmt"

type Status int

const (
	StatusOK Status = iota
	StatusCreated
	StatusNotFound
)

func (s Status) String() string {
	names := []string{"ok", "created", "not found"}
	if int(s) < len(names) {
		return names[s]
	}
	return fmt.Sprintf("status %d", int(s))
}

type Celsius float64

func (c Celsius) String() string { return fmt.Sprintf("%g°C", float64(c)) }

type Weather struct{ Celsius }

func (w Weather) Describe() string { return "now " + w.String() }

func main() {
	fmt.Println(StatusOK, StatusCreated, StatusNotFound, Status(9))
	w := Weather{Celsius: 30}
	fmt.Println(w.Describe(), "| promoted field:", w.Celsius)
}
```

```text
ok created not found status 9
now 30°C | promoted field: 30°C
```

**Follow-up:** Why not use a string type for the enum (`type Status string`, constants `"ok"`, `"created"`)?

**Detail worth adding:** You can, and for wire formats it is often right — strings marshal to JSON readably. The trade is comparison and storage cost, and no numeric ordering for ranges like "everything at least `Created`". Pick by where the value travels: in memory and logic, ints; across a JSON boundary, strings are a deliberate extra step, not a different enum ([[languages/02-go/02-language-fundamentals|lesson 02]]).

**Revise:** [[languages/02-go/02-language-fundamentals|Language Fundamentals]].

</details>

### Slice headers and append growth
<!-- q: interview id="876378e4" level="intermediate" hot="2" -->

What exactly is a slice, and what happens when you append past its capacity?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A slice is a three-field header — pointer into a backing array, length, capacity — copied by value on assignment; the elements behind it are not copied.
- `len` is what you may index; `cap` is how far from the start the backing array runs before `append` must allocate a new one and copy.
- From `make([]int, 0, 2)`, the third append reallocates: this run printed capacities $2, 2, 4, 4, 8$ for five appends — observed runtime growth, not a language promise to quote as law.
- Therefore `s = append(s, x)` assignment is mandatory; append may return a header with a different pointer.
- Preallocating with `make([]T, 0, len(in))` when the size is known is the single easiest allocation win, and [[languages/02-go/13-performance-and-runtime|lesson 13]] measured it.

```go
package main

import "fmt"

func main() {
	s := make([]int, 0, 2)
	for v := 1; v <= 5; v++ {
		s = append(s, v)
		fmt.Printf("append %d: len %d cap %d %v\n", v, len(s), cap(s), s)
	}
	a := []int{1, 2, 3, 4, 5}
	b := a[1:3]
	fmt.Printf("a len %d cap %d | b (a[1:3]) len %d cap %d %v\n", len(a), cap(a), len(b), cap(b), b)
	b[0] = 99
	fmt.Println("after b[0]=99, a:", a)
	b = append(b, 100)
	fmt.Println("after append(b,100), a:", a, "b:", b)
	c := a[1:3:3]
	c = append(c, 7)
	fmt.Println("three-index append: a:", a, "c:", c)
}
```

```text
append 1: len 1 cap 2 [1]
append 2: len 2 cap 2 [1 2]
append 3: len 3 cap 4 [1 2 3]
append 4: len 4 cap 4 [1 2 3 4]
append 5: len 5 cap 8 [1 2 3 4 5]
a len 5 cap 5 | b (a[1:3]) len 2 cap 4 [2 3]
after b[0]=99, a: [1 99 3 100 5]
after append(b,100), a: [1 99 3 100 5] b: [99 3 100]
three-index append: a: [1 99 3 100 5] c: [99 3 7]
```

**Follow-up:** Capacity exact figures differ between Go versions. What *is* guaranteed?

**Detail worth adding:** Two guarantees carry production code: append either writes within spare capacity or copies everything to a fresh array so the old slice is untouched from then on, and a sub-slice `a[1:3]` has `len` $2$ and `cap` $4$ because cap counts from its own start to the end of `a`. The $2,4,8$ growth curve is this toolchain's observed behaviour — quote the reallocates-or-writes rule, cite the numbers as a run ([[languages/02-go/03-composite-types|lesson 03]]).

**Revise:** [[languages/02-go/03-composite-types|Composite Types]].

</details>

### The aliasing trap
<!-- q: interview id="7fefe382" level="intermediate" hot="2" -->

`b := a[1:3]`, then `b[0] = 99` changed `a`. Then appending to `b` changed `a` again. Explain both, and give the fixes.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Slicing creates a new header over the *same* backing array — pointer moved to element $1$, `len` $2$, `cap` $4$ — so `b[0] = 99` is a write to `a[1]`: `a` became `[1 99 3 4 5]`.
- Appending $100$ to `b` did not reallocate, because `b` had spare capacity: the write landed in the shared array at `a[3]`, giving `[1 99 3 100 5]`. Both lines are printed in the run above.
- Fix one: the three-index slice `a[1:3:3]` caps `b` at its length, so its append must copy aside — above, `c` appended $7$ and `a` kept its $100$ at index $3$.
- Fix two: `slices.Clone(a[1:3])` copies the elements into fresh storage when you want a fully independent value.
- The same trap reversed is a function mutating its caller's slice argument; document it, because Go has no `const` for slice contents.

**Follow-up:** A function returns `items[:n]` trimmed from a huge buffer. Why might that be a memory bug?

**Detail worth adding:** The returned header still points into the huge backing array, so the whole array stays live as long as anyone holds the small slice — retention, not correctness. `slices.Clone` on the trimmed view, or copying into a right-sized slice, releases the tail. Aliasing cuts both ways: shared writes you did not expect, and shared lifetimes you did not intend ([[languages/02-go/03-composite-types|lesson 03]]).

**Revise:** [[languages/02-go/03-composite-types|Composite Types]].

</details>

### Map iteration order
<!-- q: interview id="f079e704" level="beginner" hot="1" -->

Your map prints in a different order every run. Bug?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- No — iteration order is randomised deliberately. The runtime varies the starting bucket each iteration so code cannot accidentally depend on it.
- This run printed `[beans garri jollof rice]`, then `[jollof rice beans garri]` twice — same map, three iterations.
- When order matters, collect the keys, `slices.Sort` them, then iterate: this run's sorted line is `[beans garri jollof rice]` every time.
- Reading a missing key gives the zero value silently, so use the comma-ok form `v, ok := m[k]` when "absent" must differ from "present and zero".
- And maps are not safe for concurrent read-plus-write — that is a programming error the runtime catches, guarded with a mutex (`sync.Map` only for read-heavy, write-rare shapes).

```go
package main

import (
	"fmt"
	"slices"
)

func main() {
	m := map[string]int{"jollof": 3000, "rice": 2500, "beans": 1800, "garri": 1000}
	for iter := 0; iter < 3; iter++ {
		keys := make([]string, 0, len(m))
		for k := range m {
			keys = append(keys, k)
		}
		fmt.Println("iteration order:", keys)
	}
	keys := make([]string, 0, len(m))
	for k := range m {
		keys = append(keys, k)
	}
	slices.Sort(keys)
	fmt.Println("sorted:", keys)
}
```

```text
iteration order: [beans garri jollof rice]
iteration order: [jollof rice beans garri]
iteration order: [jollof rice beans garri]
sorted: [beans garri jollof rice]
```

**Follow-up:** Can you take the address of a map element to mutate the struct inside it?

**Detail worth adding:** No — `&m["k"]` does not compile, because map elements are not addressable storage you own. The lesson ran the exact error. Store pointers (`map[string]*User`) when in-place mutation is the design, or read-modify-write the whole value back ([[languages/02-go/03-composite-types|lesson 03]]).

**Revise:** [[languages/02-go/03-composite-types|Composite Types]].

</details>

## Methods, interfaces, errors

### Methods, receivers and promotion
<!-- q: interview id="e0d26205" level="intermediate" hot="2" -->

Value receiver or pointer receiver? And what does embedding actually promote?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Value receivers copy the value — right for small immutable types like `Celsius` below; pointer receivers mutate the original, which is the point of `Counter.Inc` printing $2$, then $3$ through a pointer.
- A struct with a `sync.Mutex` field must use pointer receivers: a value receiver copies the lock, giving the copy an unrelated lock, and `go vet` reports it.
- Embedding (`type Weather struct{ Celsius }`) promotes the inner type's fields *and* methods: `w.String()` and `w.Celsius` both resolve through the outer value, printed below.
- Promotion is composition, not inheritance: `Weather` is not a `Celsius`, there is no parent to override, and the inner methods still run with the inner value as receiver.
- Method sets differ: methods on `T` are in both `T` and `*T`; methods on `*T` are only in `*T` — which decides interface satisfaction next.

```go
package main

import "fmt"

type Celsius float64

func (c Celsius) String() string { return fmt.Sprintf("%g°C", float64(c)) }

type Counter struct{ n int }

func (c *Counter) Inc() { c.n++ }

type Weather struct{ Celsius }

func main() {
	w := Weather{Celsius: 30}
	fmt.Println("promoted method:", w.String())
	fmt.Println("promoted field:", w.Celsius)
	c := Counter{}
	c.Inc()
	c.Inc()
	fmt.Println("pointer receiver mutated:", c.n)
	var pc *Counter = &c
	pc.Inc()
	fmt.Println("through pointer:", c.n)
}
```

```text
promoted method: 30°C
promoted field: 30°C
pointer receiver mutated: 2
through pointer: 3
```

**Follow-up:** An interface needs a pointer-receiver method. Why does passing the value fail to compile?

**Detail worth adding:** The value's method set simply does not contain that method — the compiler ran it as an error in [[languages/02-go/04-methods-and-interfaces|lesson 04]]: a `Rectangle` value does not satisfy a `Scale` interface that only `*Rectangle` implements. Taking the address at the call (`(&r).Scale()` is automatic for addressable values) is the fix, not a cast ([[languages/02-go/04-methods-and-interfaces|lesson 04]]).

**Revise:** [[languages/02-go/04-methods-and-interfaces|Methods and Interfaces]].

</details>

### The nil-interface trap
<!-- q: interview id="95dae57b" level="advanced" hot="2" -->

`err != nil` was true, but nothing failed. How?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- An interface value is a pair: a concrete type word plus a value word. It is nil only when *both* halves are nil.
- Returning a typed nil pointer (`var p *MyErr; return p` as an `error`) packs type `*MyErr` with a nil value — the interface is not nil, so `err != nil` fires although nothing failed. Printed `true` below.
- Returning a plain `nil` packs neither half and compares equal — printed `false` below.
- The same trap hides in `io.Reader`: a nil `*bytesReader` stored in the interface is `!= nil` too, printed below, and calling methods on it awaits a nil-pointer panic someday.
- The fix is at the return site: return the genuinely nil interface, or check the typed value before wrapping it in an interface.

```go
package main

import (
	"fmt"
	"io"
)

type MyErr struct{ msg string }

func (e *MyErr) Error() string { return e.msg }

func lookup() error {
	var p *MyErr // nil, but typed
	return p
}

func main() {
	err := lookup()
	fmt.Println("typed nil as error != nil:", err != nil)
	var genuine error
	fmt.Println("genuine nil != nil:", genuine != nil)
	var nilReader *bytesReader
	var r io.Reader = nilReader
	fmt.Println("typed nil reader == nil:", r == nil)
}

type bytesReader struct{}

func (b *bytesReader) Read(p []byte) (int, error) { return 0, io.EOF }
```

```text
typed nil as error != nil: true
genuine nil != nil: false
typed nil reader == nil: false
```

**Follow-up:** Why not just always compare with a helper that unwraps and checks the value too?

**Detail worth adding:** Because the trap is manufactured at the moment of packing, it is cheapest to prevent there: helper constructors that return a bare `nil` error on success, and never storing a possibly-nil typed pointer into an interface field. Runtime checks that peek inside the pair (reflection over the interface words) exist, but they treat the symptom one caller at a time ([[languages/02-go/04-methods-and-interfaces|lesson 04]]).

**Revise:** [[languages/02-go/04-methods-and-interfaces|Methods and Interfaces]].

</details>

### Interfaces declared by the consumer
<!-- q: interview id="0b32a9a4" level="intermediate" hot="2" -->

Where should a Go interface live — with the type that implements it, or with the code that uses it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- With the consumer. The function that needs a capability declares the smallest interface it actually calls — here `discounted` asks only for `Find(name) (int, bool)`.
- Satisfaction is implicit: any value whose method set includes `Find` fits, so the real `Menu` and the test `FakeMenu` both pass, printing $2700$ and $9000$ below from the same function.
- That is what makes the imitation free: the fake needs no inheritance, no registration, no mocking framework — it just has the method.
- Keep the interface small and at the consumer: a fat interface owned by the producer couples every caller to methods it never uses, and one fat fake must stub them all.
- `io.Copy`, `io.Reader` and friends are the standard library stating the same rule: tiny consumer-side interfaces the whole ecosystem satisfies by accident of method names.

```go
package main

import "fmt"

type PriceFinder interface {
	Find(name string) (int, bool)
}

type Menu struct{ prices map[string]int }

func (m Menu) Find(name string) (int, bool) {
	p, ok := m.prices[name]
	return p, ok
}

type FakeMenu struct{ prices map[string]int }

func (f FakeMenu) Find(name string) (int, bool) {
	p, ok := f.prices[name]
	return p, ok
}

func discounted(f PriceFinder, name string) int {
	price, ok := f.Find(name)
	if !ok {
		return 0
	}
	return price - price/10
}

func main() {
	real := Menu{prices: map[string]int{"jollof": 3000}}
	fake := FakeMenu{prices: map[string]int{"jollof": 9999}}
	fmt.Println("real discounted:", discounted(real, "jollof"))
	fmt.Println("fake discounted:", discounted(fake, "jollof"))
	fmt.Println("missing:", discounted(real, "semo"))
}
```

```text
real discounted: 2700
fake discounted: 9000
missing: 0
```

**Follow-up:** Go has no `implements` keyword. How does a library force a check that a type satisfies an interface?

**Detail worth adding:** Deliberately, usually at compile time with a var assertion like `var _ io.Reader = (*MyReader)(nil)` — an explicit statement that the check is wanted here, and only here. The absence of a central implements list is the design: a type can satisfy interfaces its author never heard of, which is how `fmt.Println` accepts anything with a `String()` method ([[languages/02-go/04-methods-and-interfaces|lesson 04]]).

**Revise:** [[languages/02-go/04-methods-and-interfaces|Methods and Interfaces]].

</details>

### Errors as values: wrapping, Is and As
<!-- q: interview id="14fa19d3" level="intermediate" hot="2" -->

Error handling in Go is "return an error value". Walk me through wrapping, `Is` and `As` — and why `==` fails.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Errors are ordinary values returned up the stack, usually wrapped with context: `fmt.Errorf("fetching dish: %w", sql.ErrNoRows)` prints the chain `fetching dish: sql: no rows in result set`.
- `%w` (not `%v`) records the wrapped error inside the new one, so the chain stays walkable.
- `errors.Is(err, sql.ErrNoRows)` walks the chain and answers `true` below; `err == sql.ErrNoRows` answers `false`, because the outer value is the wrapper, not the sentinel. Comparing wrapped errors with `==` is the beginner bug this question hunts.
- `errors.As(err, &ve)` extracts the first typed error in the chain — here it found `*ValidationError` and read its `Field` (`price`).
- Message first, identity preserved: each layer adds what it was doing, and the sentinel or type at the bottom is still findable by `Is`/`As`, never by string matching.

```go
package main

import (
	"database/sql"
	"errors"
	"fmt"
)

type ValidationError struct{ Field, Reason string }

func (e *ValidationError) Error() string {
	return fmt.Sprintf("validation failed on %s: %s", e.Field, e.Reason)
}

func find() error {
	return fmt.Errorf("fetching dish: %w", sql.ErrNoRows)
}

func validate() error {
	return fmt.Errorf("handling POST /orders: %w", &ValidationError{Field: "price", Reason: "must be positive"})
}

func main() {
	err := find()
	fmt.Println("chain:", err)
	fmt.Println("Is(sql.ErrNoRows):", errors.Is(err, sql.ErrNoRows))
	fmt.Println("== sql.ErrNoRows:", err == sql.ErrNoRows)
	var ve *ValidationError
	fmt.Println("As finds *ValidationError:", errors.As(validate(), &ve), "field:", ve.Field)
}
```

```text
chain: fetching dish: sql: no rows in result set
Is(sql.ErrNoRows): true
== sql.ErrNoRows: false
As finds *ValidationError: true field: price
```

**Follow-up:** What breaks if a layer above you wraps with `%v` instead of `%w`?

**Detail worth adding:** The chain is severed at that layer: `Is` and `As` stop there, and every caller above loses the sentinel — the error still reads fine in logs, which is why the bug survives code review. When you genuinely must flatten (publishing an error across a boundary), do it at the edge on purpose, not mid-stack by habit ([[languages/02-go/05-errors|lesson 05]]).

**Revise:** [[languages/02-go/05-errors|Errors]].

</details>

### Sentinel errors vs typed errors
<!-- q: interview id="282f125f" level="intermediate" hot="1" -->

When do you return a sentinel error, and when a typed error struct?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Sentinel (`var ErrNotFound = errors.New("not found")`): one identity, compared with `errors.Is`, for a small closed set of conditions callers branch on — not found, unauthorized, closed.
- Typed (`type ValidationError struct{ Field, Reason string }` with an `Error()` method): when the caller needs *data* out of the failure — which field, what reason — extracted with `errors.As` as in the run above.
- The test at the call site decides: branching on identity is `Is`; reading fields is `As`; needing neither is a plain `fmt.Errorf` wrap with `%w` to the cause.
- Sentinels are a contract: exporting one promises callers may `Is`-compare it forever, so keep the set small and stable.
- Typed errors implement `error` on the pointer receiver when they carry mutable or comparable state carefully — and remember the nil-interface trap applies the moment a nil `*ValidationError` is returned as an `error`.

**Follow-up:** Can one failure be both — findable by `Is` and carrying data by `As`?

**Detail worth adding:** Yes, by wrapping: return a typed error whose `Unwrap()` (or whose construction) wraps the sentinel, e.g. `fmt.Errorf("%s: %w", fieldmsg, ErrNotFound)` inside the typed value's path, so `Is` still finds the sentinel down the chain while `As` extracts the typed outer layer. [[languages/02-go/05-errors|Lesson 05]]'s `statusFor` maps exactly this combination to $404$ vs $400$ ([[languages/02-go/05-errors|lesson 05]]).

**Revise:** [[languages/02-go/05-errors|Errors]].

</details>

### Panic's narrow legitimate use, and recover's rule
<!-- q: interview id="80bc49b8" level="advanced" hot="1" -->

When is `panic` legitimate in Go, and what can `recover` actually catch?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `panic` is for programming errors the contract forbids — impossible states, broken invariants — not for expected failures like "file missing", which are return values.
- `recover` only works in the same goroutine that panicked, inside a deferred call: below, `panicky` recovered its own panic and returned a value instead.
- A child goroutine needs its own deferred `recover`: the parent seeing nothing is not safety, it is just uninformed. Below, the child recovered itself before signalling `done`.
- An unrecovered panic in *any* goroutine kills the whole process with a stack trace — that is why library code panics only for contract violations like sending on a closed channel.
- At a server boundary one `recover` middleware turns a handler panic into a $500$ response instead of a dead process — containment at the edge, not error handling in the middle.

```go
package main

import "fmt"

func panicky() (out string) {
	defer func() {
		if r := recover(); r != nil {
			out = fmt.Sprintf("recovered: %v", r)
		}
	}()
	panic("boom in same goroutine")
}

func main() {
	fmt.Println(panicky())
	done := make(chan string, 1)
	go func() {
		defer func() { done <- fmt.Sprint("child recovered its own panic") }()
		defer func() { _ = recover() }()
		panic("boom in child")
	}()
	fmt.Println(<-done)
}
```

```text
recovered: boom in same goroutine
child recovered its own panic
```

**Follow-up:** Your `recover` is deferred in `main`. A worker goroutine panics. What happens?

**Detail worth adding:** The process dies. `recover` sees panics unwinding *its own* goroutine's stack; the worker's panic unwinds a different stack and reaches the top of that goroutine, which the runtime treats as fatal. [[languages/02-go/06-goroutines-and-channels|Lesson 06]] ran this as a crash on purpose. The rule for every `go` statement you write: the goroutine owns its recovery, or it owns a crash ([[languages/02-go/05-errors|lesson 05]], [[languages/02-go/06-goroutines-and-channels|lesson 06]]).

**Revise:** [[languages/02-go/05-errors|Errors]].

</details>

### Defer order and named returns
<!-- q: interview id="51f0a2c9" level="intermediate" hot="1" -->

Deferred calls run when? And how do they interact with named return values?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Deferred calls run at function return, last-in-first-out (LIFO): below, `close third`, `close second`, `close first` — the reverse of registration.
- Arguments to a deferred call are evaluated when the `defer` statement runs, not when the call executes; only the call itself is postponed.
- A deferred closure can modify a *named* return value before the caller receives it: below, `named` returned $1$, then the deferred increment ran, so the caller saw $2$.
- That named-return edit is powerful and easy to lose in review: use it for cleanup tweaks (the increment, a wrapped error), and say so in the function.
- `defer` in a loop stacks every call until the function returns, not the iteration — the classic file-handle pile-up inside long loops.

```go
package main

import "fmt"

func named() (result int) {
	defer func() { result++ }()
	defer fmt.Println("deferred print runs first (LIFO), then the increment")
	return 1
}

func main() {
	for _, word := range []string{"first", "second", "third"} {
		defer fmt.Println("close", word)
	}
	fmt.Println("loop done")
	fmt.Println("named():", named())
}
```

```text
loop done
deferred print runs first (LIFO), then the increment
named(): 2
close third
close second
close first
```

**Follow-up:** You defer `f.Close()` inside a loop over $1000$ files. What goes wrong, and what is the fix shape?

**Detail worth adding:** All $1000$ closes wait for the enclosing function to return, holding every descriptor open meanwhile. The fix is to move the per-iteration work into its own small function so its `defer`s run per iteration — the reason [[languages/02-go/02-language-fundamentals|lesson 02]]'s LIFO trace and this named-return increment are taught together: you can predict both only from "arguments now, calls at return, LIFO" ([[languages/02-go/02-language-fundamentals|lesson 02]]).

**Revise:** [[languages/02-go/02-language-fundamentals|Language Fundamentals]].

</details>

## Related
- [[languages/02-go/interview/02-concurrency-and-runtime|Concurrency and Runtime]] — what happens when these values move between goroutines
- [[languages/02-go/interview/03-stdlib-testing-and-modules|Stdlib, Testing and Modules]] — proving it, packaging it
- [[languages/02-go/14-capstone-1-the-spec-and-the-parser|Capstone 1]] — the zero values, headers and errors above, assembled

*Source: [reference] — code run on `go1.26.10-X:nodwarf5` (see the bank index); no production Go project stands behind these notes yet.*
