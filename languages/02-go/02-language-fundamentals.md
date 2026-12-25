---
id: 91ff0b33-ccfc-42f9-9ff3-3f207df0f021
---

# Language Fundamentals

**Language fundamentals are the basic pieces of every Go program: variables, types, functions, loops and pointers.**

## Before you start
<!-- bite: 4573652d-2932-49d7-b3c4-d5e527a0044b -->

You need the toolchain from [[languages/02-go/01-installing-and-setting-up-go|01 — Installing and Setting Up Go]] working: `go version` recorded, and the `menu/` folder with its `go.mod` and `main.go` from that lesson. You should already be able to say what a variable, a loop and a function are in any language; this lesson is the Go spelling of those ideas, and where Go's spelling is stricter than you expect.

After this lesson you will be able to:

1. Declare variables with `var` and `:=`, and say what value every type holds before you assign anything.
2. Explain why Go forces explicit numeric conversions and distinct named types, and spot the compile errors when you skip them.
3. Write functions that return several values, discard the ones you do not want, and use `defer` without falling into its two traps.
4. Use `if`, `for` and `switch` in all their Go shapes, and share a value safely through a pointer with no pointer arithmetic.

## What language fundamentals are
<!-- bite: d2c40fd0-b2cc-4ec1-80da-76ce4b7ba26e -->

The greeting program from [[languages/02-go/01-installing-and-setting-up-go|lesson 01]] already used the fundamentals without naming them: a package, an import, a function, and a call that printed. But what are those pieces, and what rules does Go attach to them? Fundamentals are the small set of declarations and statements every Go program is assembled from — and Go keeps the set deliberately small, then enforces it strictly: an unused variable or import is an error, a type mismatch is an error, and every variable starts life with a usable value instead of garbage. This lesson works through that set on the `menu/` program, changing it from a greeting into something that counts portions, splits a bill and knows what day it is.

## Think of it like this
<!-- bite: a6eebe5a-222f-43d0-ba7c-3b18ed2b1684 -->

Think of a small set of labelled jars on a kitchen shelf: flour, rice, salt, each with its name written on it, and every jar starts the morning already holding its standard amount — the flour jar is never mysteriously half full of someone else's leftovers. You take a labelled jar, use what you need, and put it back; there is no anonymous unlabelled container anywhere on the shelf.

**Where the analogy stops working.** Jars do not refuse to be mixed. Go's jars do: pour the contents of a flour jar into a rice jar without converting, and the compiler stops you before the program ever runs. The strictness, not the storage, is the point of the picture.

## Where we stopped
<!-- bite: 7b96393a-89ec-43c3-bfc6-ea744631755b -->

`menu/` holds `go.mod` and a `main.go` that prints the greeting and the opening line, built and cross-built in [[languages/02-go/01-installing-and-setting-up-go|lesson 01]]. This lesson rewrites that `main.go` to count portions, split a bill with a function that can fail, react to the day of the week, and change a count through a pointer — and adds a sibling folder, `menu-experiments/`, holding the standalone worked-example programs. Those experiments live outside the `menu` module on purpose: each is a single file run by name with `go run <file>.go`, so several experiments can stand side by side without colliding as one package.

## Terms used in this lesson
<!-- bite: 818ff420-ecf9-4229-8131-1d98bc3332ba -->

1. **Declaration**: A statement that brings a name into existence, with `var`, `const` or `type`. A declaration must be used, or the compiler refuses the program.
2. **Zero value**: The value every type holds before anything is assigned — `0` for numbers, `""` for a string, `false` for a bool, `nil` for pointers, slices, maps, channels, functions and interfaces.
3. **Defined type**: A new type created with `type X Y`, distinct from `Y` even when the underlying shape matches. `type X = Y`, with the equals sign, is only an alias for the same type.
4. **Multiple returns**: A function handing back more than one value at once, most often a result plus an `error` — the shape that replaces exceptions in Go.
## Terms used in this lesson: continued
<!-- bite: b788e1dd-fa4c-4c07-b5f8-a59fe35a57ef -->

5. **Named return**: A return value given a name in the function signature, so it behaves like a local variable that `defer` can still change before the caller receives it.
6. **Closure**: A function value that captures variables from the scope where it was written, and reads their current values when it is eventually called.
7. **Defer**: A call marked to run when the surrounding function returns, in last-in-first-out order, with its arguments fixed at the moment the `defer` statement runs.
8. **Escape analysis**: The compiler's decision about whether a value must live on the heap or can stay on the stack, made from how the value is used — not from whether you wrote `new` or `&`.

## Variables
<!-- bite: dadbf147-4f9f-4113-b477-800ca002b9e6 -->

```go
var x int = 5      // full form
var x = 5          // type inferred
x := 5             // short form — only inside a function
var x int          // zero value: 0

const Pi = 3.14159 // constants are compile-time only
```

This is a **fragment**: these are the declaration shapes, not a complete program. `:=` is what you'll write most of the time. It cannot appear at package level — top-level declarations need `var` or `const`.

**Done when** you can point at each line above and say whether it may stand at package level or only inside a function.

## Variables: every type starts usable
<!-- bite: 9818d36e-820a-4656-a0eb-1b40be57334b -->

**Every type has a zero value, and it's always usable.** This is a deliberate design decision that shows up everywhere:

| Type                                       | Zero value                        |
| ------------------------------------------ | --------------------------------- |
| numeric                                    | `0`                               |
| `string`                                   | `""`                              |
| `bool`                                     | `false`                           |
| pointer, slice, map, chan, func, interface | `nil`                             |
| struct                                     | every field at its own zero value |

There is no `undefined`, no uninitialised memory, and no "variable might not have been initialised" error. `var buf bytes.Buffer` is immediately usable — the zero value is an empty buffer. Types that are useful at their zero value are considered good Go design; `sync.Mutex` is the canonical example — declare one, and it is ready to lock. Worked example 1 runs all of this and prints it.

## Variables: unused is an error
<!-- bite: cdebf05a-1823-43ab-a1ff-fec62f9e23f5 -->

An unused local variable is a compile error, like unused imports. This fragment fails to compile, and the failure was run-verified:

```go
func main() {
	x := 5 // declared and not used: x
}
```

Package-level variables are exempt — a package-level declaration may stand unused while a program is being built up. The rule's purpose is the same as the import rule from [[languages/02-go/01-installing-and-setting-up-go|lesson 01]]: names that do nothing are removed, so the code in front of you never lies about what it uses.

**Done when** you can explain why deleting an unused local is the correct fix, rather than blanking it to `_` everywhere it appears.

## The type system is stricter than you expect
<!-- bite: 7b6c286b-205a-41fd-997a-cb74711e30e8 -->

```go
var i int = 5
var f float64 = i          // COMPILE ERROR
var f float64 = float64(i) // explicit conversion required
```

No implicit numeric conversion at all — not even `int` to `int64`. Running the first two lines inside a complete program stops the build with `cannot use i (variable of type int) as float64 value in variable declaration`. This catches real bugs and is tedious in arithmetic-heavy code. The fix is one conversion, written where the change of type happens, so a reader can see it.

## The type system: defined types are different types
<!-- bite: a7d76b13-9923-45b7-accd-e8f7c1847353 -->

```go
type UserID int
type OrderID int

var u UserID = 1
var o OrderID = u    // COMPILE ERROR — distinct types
```

`type X Y` creates a genuinely new type, not an alias. The same run-verified program reports `cannot use u (variable of int type UserID) as OrderID value in variable declaration`. This is the cheapest safety mechanism in the language and it's underused: making `UserID` and `OrderID` distinct types means you cannot pass one where the other is expected, which is a bug class that Java's `Long`-everywhere style permits freely.

(`type X = Y` with an equals sign _is_ an alias, and is rare — it exists mainly for gradual refactors.)

**Done when** you can say, for `UserID` and `int`, which assignments between them need a conversion and which need something stronger.

## The type system: the basic types, and strings are bytes
<!-- bite: 4af0c255-17bf-464e-9597-09d1bd3105b9 -->

```go
bool
string                                  // immutable, UTF-8, NOT a []rune
int  int8  int16  int32  int64          // int is 64-bit on 64-bit platforms
uint uint8 uint16 uint32 uint64 uintptr
byte    // alias for uint8
rune    // alias for int32 — one Unicode code point
float32 float64
complex64 complex128
```

## The type system: strings are bytes
<!-- bite: 50408ea9-6e13-4e12-b7a7-8019b4510e7f -->

`byte` and `rune` are the two that matter. Indexing a string gives you a **byte**, not a character:

```go
s := "héllo"
fmt.Println(len(s))       // 6 — bytes, not characters
fmt.Println(s[1])         // 195 — the first byte of é
for i, r := range s {     // range over a string decodes UTF-8
	fmt.Println(i, string(r))   // r is a rune
}
```

`len()` on a string is bytes. This is correct and it will bite you the first time you slice user input. Worked example 2 runs exactly this and prints every offset.

**Done when** you can predict `len("héllo")` and explain, byte by byte, where the `195` comes from.

## Functions
<!-- bite: 8ce41374-ab31-4f2e-9561-4c9797681e49 -->

```go
func add(a int, b int) int { return a + b }
func add(a, b int) int      { return a + b }   // shared type
```

**Multiple return values** are the feature that shapes the rest of the language:

```go
func divide(a, b float64) (float64, error) {
	if b == 0 {
		return 0, fmt.Errorf("division by zero")
	}
	return a / b, nil
}

result, err := divide(10, 2)
if err != nil {
	return err
}
```

This is a **fragment** — the function and its use, without the surrounding program. This is why Go doesn't need exceptions — the error is just the second return value. It's also why you'll type `if err != nil` more than any other line. → [[languages/02-go/05-errors|Errors]]

## Functions: discarding, and named returns
<!-- bite: c49790f7-7c6d-45e3-bcb7-0477594141a6 -->

`_` discards a value you don't want:

```go
result, _ := divide(10, 2)   // ignoring an error — do this deliberately, rarely
```

Named returns give the return values names in the signature:

```go
func split(sum int) (x, y int) {
	x = sum * 4 / 9
	y = sum - x
	return          // "naked return" — returns x, y
}
```

## Functions: named returns in practice
<!-- bite: 56d1f0a9-89ff-473e-9985-03ae7c3747e3 -->

Naked returns hurt readability in anything longer than a few lines and are widely discouraged. But _naming_ the returns is genuinely useful for documentation, and it's required if you want `defer` to modify the return value:

```go
func doThing() (err error) {
	defer func() {
		if r := recover(); r != nil {
			err = fmt.Errorf("recovered: %v", r)   // modifies the named return
		}
	}()
	// ...
}
```

Worked example 4 runs this shape complete, with a real panic for the deferred function to catch.

**Done when** you can say which return style you would choose for a ten-line function and for a hundred-line one, and why they differ.

## Functions: functions are values, and closures capture
<!-- bite: 9a13f569-a609-419b-839b-58cd3b77a8eb -->

```go
func apply(nums []int, f func(int) int) []int {
	out := make([]int, len(nums))
	for i, n := range nums { out[i] = f(n) }
	return out
}

doubled := apply(nums, func(n int) int { return n * 2 })
```

This is a **fragment**: `apply` takes a function as an argument, and is handed a function literal that doubles each number. Closures capture by reference, which was the source of the classic loop-variable bug — **fixed in Go 1.22**, where each iteration gets a fresh variable. Before 1.22, every goroutine in a loop saw the final value. If you read older Go code with `i := i` shadowing at the top of a loop body, that's what it was for. Running the loop-capture program on the recording toolchain prints `0 1 2`, one fresh variable per iteration, with no shadowing needed.

**Done when** you can explain what `apply` receives in its second argument, and why collecting loop closures printed the final value twice before Go 1.22 and prints each value now.

## `defer`
<!-- bite: aa1e1a90-3e1c-4c8d-9820-2e686ecee76e -->

```go
func readFile(path string) error {
	f, err := os.Open(path)
	if err != nil { return err }
	defer f.Close()      // runs when readFile returns, whatever the path out

	// ... use f
	return nil
}
```

This is a **fragment**: the function's middle is left out, and only the open-check-defer shape is the lesson. Deferred calls run **LIFO** when the surrounding _function_ returns — not at end of block. Putting `defer f.Close()` immediately after the successful open is the idiom; it keeps acquisition and release adjacent, which is exactly what `try-with-resources` and RAII achieve differently.

**Done when** you can place a `defer` in your own code immediately after the line that acquires the resource, and say which return paths it covers.

## `defer`: the two traps
<!-- bite: 11e8492f-7c00-43cb-aa19-dbf99ec2a624 -->

Trap one — deferring inside a loop postpones every close until the function returns, not the iteration:

```go
for _, path := range paths {
	f, _ := os.Open(path)
	defer f.Close()      // BUG: nothing closes until the whole loop finishes
}
```

Trap two — deferred arguments are evaluated when the `defer` statement runs, even though the call itself runs later:

```go
i := 0
defer fmt.Println(i)   // prints 0 — arguments evaluate NOW, the call runs later
i = 5
```

Worked example 5 runs both shapes as one program and prints the order, so you can watch nothing close inside the loop and the armed `0` print after `i` has become `5`.

**Done when** you can predict the full output of worked example 5 before running it, including the line that prints `0`.

## Control flow
<!-- bite: 3840d7ae-4b7c-4840-acad-30609b1db499 -->

Go has `if`, `for`, and `switch`. That's it — no `while`, no `do-while`.

```go
if x > 5 { /* ... */ } else if x > 2 { /* ... */ } else { /* ... */ }

if err := doThing(); err != nil {   // statement then condition; err is scoped to the if
	return err
}
```

## Control flow: the four for shapes
<!-- bite: 3a922980-627d-434e-a0bc-b1a73a248384 -->

That scoped-initialiser form is extremely common — it keeps short-lived error variables out of the enclosing scope. **`for` is the only loop keyword**, in four shapes:

```go
for i := 0; i < 10; i++ { }        // classic
for x < 10 { }                     // "while"
for { break }                      // infinite
for i, v := range collection { }   // range
```

These are **fragments**: the loop shapes and the scoped `if`, shown as syntax. Run complete in a scratch program they print the scoped result, the while-shape count, the countdown and the grade — the shapes themselves are what to carry away, and the menu program below uses the scoped `if` and the `switch` live.

**Done when** you can write the scoped-error `if` from memory and name all four `for` shapes.

## Control flow: switch does not fall through
<!-- bite: 0d06b897-2526-4978-9beb-8bb07f6890f6 -->

**`switch` doesn't fall through** — no `break` needed. Use `fallthrough` explicitly if you want it.

```go
switch day {
case "sat", "sun":  fmt.Println("weekend")
default:            fmt.Println("weekday")
}

switch {                    // no expression = switch true; a clean if/else chain
case score >= 90: grade = "A"
case score >= 80: grade = "B"
}
```

A `switch` with no expression switches on `true`, which turns the cases into a readable condition chain — the form the menu program uses below for its grade-like decisions.

## Pointers
<!-- bite: 7142f9f7-b687-4de6-b654-b496c4c4abca -->

```go
x := 5
p := &x          // *int
fmt.Println(*p)  // 5
*p = 10          // x is now 10
```

This is a **fragment**: three statements of a program, run complete as part of the pointers check whose output `5` then `10` is stated here. Pointers exist, **pointer arithmetic does not**. You cannot do `p++`. That removes the entire class of buffer-overrun bugs while keeping the ability to share and mutate.

`new(T)` allocates a zeroed T and returns `*T`, but you'll rarely use it — `&StructName{}` is idiomatic. Whether the value lives on the stack or the heap is decided by **escape analysis**, not by `new` vs `&`. → [[languages/02-go/13-performance-and-runtime|Performance and the Runtime]]

**Done when** you can explain why `p++` is refused, and which of `new(T)` and `&T{}` you would write for a struct you mean to mutate.

## The menu program now reads
<!-- bite: c90bf8ad-7561-480d-8ed0-ef52a21668c0 -->

Put every piece of this lesson into the `menu/` program. Replace `main.go` with this complete file, then run it, run `go vet ./...`, and check the deferred closing line arrives last:

```go
package main

import (
	"errors"
	"fmt"
)

func divide(a, b float64) (float64, error) {
	if b == 0 {
		return 0, errors.New("division by zero")
	}
	return a / b, nil
}

func main() {
	defer fmt.Println("menu: kitchen closing")
	fmt.Println("menu: kitchen open")

	var portions int
	portions = 12
	price := 3000
	fmt.Println("portions:", portions, "special price:", price)

	if share, err := divide(9000, float64(portions)); err != nil {
		fmt.Println("cannot split the bill:", err)
	} else {
		fmt.Printf("share per portion: %v\n", share)
	}

	day := "sat"
	switch day {
	case "sat", "sun":
		fmt.Println("weekend menu")
	default:
		fmt.Println("weekday menu")
	}

	stock := &portions
	*stock = 15
	fmt.Println("portions after pointer change:", portions)
}
```

**Done when** the program prints the opening, the portions and price, the `750` share, the weekend menu and the closing line in that order — the closing line, deferred at the top of `main`, necessarily prints last.

## Worked example 1: every zero value, printed
<!-- bite: 4c9e2dad-080d-4fc0-92a4-4acc4735c57e -->

Save as `menu-experiments/zero_check.go`, move into `menu-experiments/`, and run `go run zero_check.go`. Predict each line first: every variable below is declared and never assigned before it prints.

```go
package main

import (
	"bytes"
	"fmt"
	"sync"
)

type stock struct {
	count int
	label string
	open  bool
}

func main() {
	var count int
	var price float64
	var name string
	var open bool
	var items []string
	var prices map[string]int
	var s stock
	fmt.Printf("count=%d price=%v name=%q open=%v\n", count, price, name, open)
	fmt.Printf("items nil=%v len=%d prices nil=%v len=%d\n", items == nil, len(items), prices == nil, len(prices))
	fmt.Printf("struct zero: %+v\n", s)

	var buf bytes.Buffer
	buf.WriteString("orders")
	fmt.Printf("buffer at zero value: %q len=%d\n", buf.String(), buf.Len())

	var mu sync.Mutex
	mu.Lock()
	mu.Unlock()
	fmt.Println("mutex at zero value: locked and unlocked")
}
```

## Worked example 1: the trace
<!-- bite: d6f81ba8-6717-4490-9f00-7e3673b59a1e -->

One line at a time: the four scalars print their type's zero (`0`, `0`, `""`, `false`); the slice and map are `nil` yet both report `len` $0$; the struct shows every field zero; then the buffer, declared and immediately written to at its zero value, holds `"orders"`; and the mutex locks and unlocks without any constructor, because its zero value is its ready state. The run printed:

```text
count=0 price=0 name="" open=false
items nil=true len=0 prices nil=true len=0
struct zero: {count:0 label: open:false}
buffer at zero value: "orders" len=6
mutex at zero value: locked and unlocked
```

## Worked example 2: strings are bytes
<!-- bite: e005a8d7-5a05-40e1-b3b4-86812c3bb58b -->

Save as `menu-experiments/string_bytes.go` and run it. The string is written with a real accented character, so the byte/rune split is visible in the output rather than asserted:

```go
package main

import "fmt"

func main() {
	s := "héllo"
	fmt.Println(len(s))
	fmt.Println(s[1])
	for i, r := range s {
		fmt.Println(i, string(r))
	}
}
```

The run printed:

```text
6
195
0 h
1 é
3 l
4 l
5 o
```

## Worked example 2: the trace
<!-- bite: f746f4cb-ed83-4a7d-88a4-3ddae0cd5078 -->

Trace it byte by byte: `h` takes byte $0$; `é` takes bytes $1$ and $2$, so `len` counts $6$ bytes for $5$ characters, `s[1]` is the first byte of `é`, worth $195$, and the `range` loop — which decodes UTF-8 — reports each rune at its byte offset: $0, 1, 3, 4, 5$. Indexing gives bytes; ranging gives runes. Slicing user input by character position without this picture is how strings get cut in half.

## Worked example 3: a result and an error, together
<!-- bite: 2d9e0348-9097-4ca5-9a4f-1d31c0f31891 -->

Save as `menu-experiments/divide_check.go` and run it. This is the complete program behind the `divide` fragment in the Functions bite:

```go
package main

import (
	"errors"
	"fmt"
)

func divide(a, b float64) (float64, error) {
	if b == 0 {
		return 0, errors.New("division by zero")
	}
	return a / b, nil
}

func main() {
	result, err := divide(10, 2)
	fmt.Println(result, err)
	if err != nil {
		fmt.Println("failed:", err)
		return
	}
	result, err = divide(10, 0)
	fmt.Println(result, err)
	ignored, _ := divide(10, 2)
	fmt.Println("ignored error slot:", ignored)
}
```

It printed `5 <nil>`, then `0 division by zero`, then `5` from the call whose error slot was discarded into `_`. The discard is legal, visible, and rare — which is the point of making the reader type `_` to ask for it.

## Worked example 4: a named return catches the panic
<!-- bite: d18b507c-b978-4c10-a483-6a2012e06519 -->

Save as `menu-experiments/named_return_check.go` and run it. Two complete pieces share the file: the naked-return `split`, and `doThing`, whose deferred closure recovers a panic and writes it into the named `err` return before the caller sees anything:

```go
package main

import "fmt"

func split(sum int) (x, y int) {
	x = sum * 4 / 9
	y = sum - x
	return
}

func doThing() (err error) {
	defer func() {
		if r := recover(); r != nil {
			err = fmt.Errorf("recovered: %v", r)
		}
	}()
	panic("kitchen burned")
}

func main() {
	x, y := split(90)
	fmt.Println(x, y)
	fmt.Println(doThing())
}
```

`split(90)` computes $x = 90 \times 4 / 9 = 40$, then $y = 90 - 40 = 50$, and the naked `return` hands back both. The run printed `40 50` and then `recovered: kitchen burned` — the panic never reached `main`, because the deferred closure turned it into the named return value. This is the one job naked naming is genuinely for.

## Worked example 5: defer runs last-in-first-out, arguments now
<!-- bite: 9c44c987-63d6-49ba-8e0f-8256178534ae -->

Save as `menu-experiments/defer_check.go` and run it, predicting the order before you do:

```go
package main

import "fmt"

func main() {
	for _, word := range []string{"first", "second", "third"} {
		defer fmt.Println("close", word)
	}
	fmt.Println("loop done")

	i := 0
	defer fmt.Println(i)
	i = 5
	fmt.Println("i now", i)
}
```

One step at a time: the loop arms three deferred closes and prints nothing; `loop done` prints; the deferred `Println(i)` is armed with the value $0$ at that moment; `i` becomes $5$ and prints; then `main` returns and the deferred calls run in reverse: the armed $0$, then close `third`, `second`, `first`. The run printed exactly that order:

```text
loop done
i now 5
0
close third
close second
close first
```

## Seeing the zero values
<!-- bite: 4b457d9d-9275-4a97-ab0e-f6b4d453e966 -->

The table from the Variables bite as one picture: five rows, every one of them ready to use before assignment.

![Every Go type zero value pictured as five rows: numeric types at zero, the empty string, false for bool, nil for pointers slices maps channels functions and interfaces, and a struct with every field at its own zero value, with a bytes Buffer and a mutex working at their zero values](images/go-zero-values.svg)

## Seeing the defer trace
<!-- bite: 4947f455-78e3-428c-9662-d054ac08120c -->

Worked example 5 as one picture: what was armed, in which order the body ran, and the reversed order everything printed at return.

![The defer trace from the lesson program: three deferred closes and a deferred print of zero are armed first, then the function body prints loop done and i now five, then on return the deferred calls run last in first out printing zero then closing third second first](images/go-defer-trace.svg)

## The Go in this lesson
<!-- bite: 28a02a28-d108-4996-9abf-c324b29606ac -->

1. **`var`, `:=` and the zero values**: `:=` inside functions, `var` and `const` at package level, and a usable zero value for every type — numbers at $0$, slices and maps at `nil` with `len` $0$.
2. **Explicit conversion and defined types**: `float64(i)` written out, never implied; `type UserID int` a genuinely new type, `type UserID = int` only an alias.
3. **Multiple returns and `_`**: A result plus an `error` in two slots, with `_` as the visible, deliberate way to discard one.
4. **Named returns and `recover`**: Names in the signature that a deferred closure can still write to, turning a panic into the returned error. Naked returns carry the readability cost.
5. **`defer`**: Armed with its arguments now, executed LIFO when the function returns — never at block end, never per loop iteration.
6. **`for`, `if` with a scoped statement, and `switch`**: The only three control structures, with `switch` never falling through unless `fallthrough` says so.
7. **Pointers without arithmetic**: `&x`, `*p`, `new(T)` rarely, `&T{}` idiomatically — and escape analysis, not the spelling, deciding stack versus heap.

## Common pitfalls and traps
<!-- bite: 1308f856-01cf-4c02-9e98-314cf54c2cfe -->

1. **`:=` at package level.** The short form exists only inside a function. Top-level declarations are `var` or `const`, and the compiler says so.
2. **Treating an unused variable as a warning.** It is an error, like an unused import. Declare it because you use it.
3. **Assuming numbers convert themselves.** `int` to `float64`, and `int` to `int64`, both need the conversion written out. Distinct named types need a conversion too — that strictness is the safety.
4. **Counting string characters with `len`.** `len("héllo")` is $6$, bytes. Indexing gives bytes; `range` gives runes at byte offsets.
## Common pitfalls and traps: continued
<!-- bite: daa5cb60-9aa6-4162-81b5-9d42cc8c0bd0 -->

5. **Discarding errors by habit.** `result, _ := divide(...)` compiles happily. The `_` should be a decision you can defend, not a reflex.
6. **Naked returns in long functions.** Fine at three lines, a readability bug at thirty. Name returns for documentation and for `defer`; return values explicitly everywhere else.
7. **Expecting `defer` per iteration or per block.** Neither exists: deferred calls wait for the surrounding function to return, and a loop-full of them all fire then, in reverse.
8. **Reading `new(T)` as "on the heap".** Escape analysis decides placement from use. `new` and `&T{}` differ in spelling, not in address space.

## Check your understanding
<!-- bite: a736f261-9174-4ab6-b8ad-f25fa0cd272d -->

Try each one before you open the answer.

1. <!-- q: mcq id="5105390d" -->
   `var open bool` is declared and never assigned. What does it hold?

   - [ ] `nil`, like a slice
   - [x] `false`, the bool zero value
   - [ ] Nothing — using it is a compile error

   <details><summary>Answer</summary>

   `false`. Every type has a usable zero value: numbers $0$, strings `""`, bools `false`, reference-shaped types `nil`, structs field by field.

   </details>

2. <!-- q: exact id="f21ad974" answer="6" -->
   What does `len("héllo")` return?

   <details><summary>Answer</summary>

   $6$ — bytes, not characters. The `é` occupies two bytes, so five visible characters measure six long.

   </details>

3. <!-- q: gap id="919236fd" answers="_" -->
   To discard the second return value of `divide(10, 2)` while keeping the first, you write `result, ___ := divide(10, 2)`.

   <details><summary>Answer</summary>

   `_`, the blank identifier. It is the deliberate, visible way to throw a value away — which is why ignoring an error costs one explicit underscore.

   </details>

4. <!-- q: mcq id="20643c3d" -->
   `type UserID int` and `type OrderID int` are declared, then `var o OrderID = u` where `u` is a `UserID`. What happens?

   - [x] Compile error: the two defined types are distinct, conversion required
   - [ ] It compiles, because both are really `int` underneath
   - [ ] It compiles, because equal underlying types are interchangeable

   <details><summary>Answer</summary>

   Compile error. `type X Y` creates a new type; only `type X = Y` aliases. The distinctness is the cheapest safety mechanism in the language.

   </details>

5. <!-- q: open id="43a4a2d8" -->
   A deferred `fmt.Println(i)` is armed while `i` is $0$, then `i` becomes $5$ before the function returns. What prints, and why?

   <details><summary>Answer</summary>

   $0$ prints. A deferred call's arguments are evaluated when the `defer` statement runs; only the call itself waits until the surrounding function returns. The variable moved on, the armed argument did not.

   </details>

6. <!-- q: exact id="274cb304" answer="750" -->
   `divide(9000, 12)` returns a share and a nil error in the menu program. Type the share.

   <details><summary>Answer</summary>

   $750$. Nine thousand divided by twelve portions, with the conversion from `int` to `float64` written out — Go converts nothing implicitly.

   </details>

## Check your understanding: worked problems
<!-- bite: ab0b3e9b-9e88-436b-b811-370e9c4c47f0 -->

1. <!-- q: exact id="afc8d330" answer="195" -->
   `s := "suyaé"`. Type the byte value of `s[4]`.

   <details><summary>Answer</summary>

   $195$. The bytes are `s`, `u`, `y`, `a`, then the two bytes of `é` at positions $4$ and $5$; indexing yields the first of them, $195$, not the character.

   </details>

2. <!-- q: exact id="097e1fb9" answer="second, first, 0" accept="second,first,0" -->
   A function arms three deferred calls in this order: `defer fmt.Println(0)`, then `defer fmt.Println("first")`, then `defer fmt.Println("second")`. The body then prints `zero` and returns. Type, comma-separated and in order, the three lines the deferred calls produce at return.

   <details><summary>Answer</summary>

   second, first, $0$. Last-in-first-out runs the most recently armed call first, so the three deferred lines print in exactly reverse arming order — after the body's own `zero`, which printed while the function was still running.

   </details>

3. <!-- q: mcq id="5ce24699" -->
   `x := 5`, `p := &x`, `*p = 10`, then `p++`. Which statement is true?

   - [ ] `p++` advances the pointer to the next int, and `x` becomes $10$
   - [x] `*p = 10` already made `x` equal $10$, and `p++` does not compile — pointer arithmetic does not exist
   - [ ] Both assignments fail; pointers cannot be mutated through

   <details><summary>Answer</summary>

   The middle one. Writing through `*p` changes `x` itself; incrementing the pointer is refused outright, removing the buffer-overrun bug class while keeping sharing and mutation.

   </details>

4. <!-- q: open id="fa6ef4db" -->
   A new function must return a named `err` that a deferred `recover` can set when a panic fires midway. Sketch the signature and the deferred closure's job in prose, and say why unnamed returns could not do this job.

   <details><summary>Answer</summary>

   Model answer: `func work() (err error)` with `defer func() { if r := recover(); r != nil { err = fmt.Errorf("recovered: %v", r) } }()` at the top. The deferred closure runs after the return values are determined but before the caller receives them, and the named `err` is the one slot it can still rewrite. With unnamed returns there is no variable to write, so the recovered value would have nowhere to go.

   </details>

## Practice — independent task
<!-- bite: 3e3b5180-fad1-4ba0-9e22-7ae16fa134eb -->

In `menu/` and `menu-experiments/`:

1. In `menu/main.go`, add a `soldOut` count declared with `var` only, a `note` string declared at its zero value, and a scoped `if` that calls `divide` with the portions count — then deliberately set portions to $0$, run it, and read the printed error path before restoring a real count.
2. In `menu-experiments/`, write `bill_check.go`: a `splitBill(total int, people int)` function returning `(int, error)` in the `divide` shape, called once with a valid split and once with zero people, discarding the error into `_` exactly once, deliberately, with a comment saying why.
3. Predict, in a comment at the top of `defer_check.go`'s folder copy, the order of three new deferred prints armed with values $1$, $2$, $3$ — then arm them in a small program and compare.

**Done when** the menu program runs both the success and the zero-portions paths, `bill_check.go` prints both outcomes, and your written prediction for the deferred order matches what printed.

## Your project so far
<!-- bite: b6193dbe-8d40-4116-8c07-1de01ed59a11 -->

```text
menu/
├── go.mod                  ← lesson 01: module menu, written by go mod init
└── main.go                 ← lesson 02: counts portions, splits the bill, knows the day, defers the closing line
menu-experiments/
├── zero_check.go           ← worked example 1: every zero value printed, buffer and mutex usable at zero
├── string_bytes.go         ← worked example 2: len and indexing are bytes, range decodes runes
├── divide_check.go         ← worked example 3: result plus error, and the deliberate discard
├── named_return_check.go   ← worked example 4: naked split, and a named err a deferred recover can set
└── defer_check.go          ← worked example 5: LIFO order, and arguments armed now
```

## Tradeoffs, limits and extensions
<!-- bite: b5726176-f587-4a4a-86bc-68ce0bad6ef2 -->

The fundamentals trade convenience for certainty at exactly the points other languages leave to discipline: no implicit numeric conversions, no unused names, no uninitialised reads — and the bill arrives as ceremony, conversions written out and errors checked by hand, every time. Zero values make well-designed types pleasant (`bytes.Buffer`, `sync.Mutex` usable the moment they are declared), which quietly pressures API design toward types that are safe before configuration. Named returns are the one place the language lets control flow hide — a deferred closure rewriting the answer on the way out — and the lesson's advice stands: use them for that job and for documentation, not as a general substitute for returning values where the reader can see them. Escape analysis, and why a value lands on the heap, gets its own later lesson; here the usable rule is that `new` versus `&` changes nothing about placement.

## Before moving on
<!-- bite: 509eb3c2-82bc-4e5e-b8ac-4409ec0ceb9d -->

The pieces are in hand: declarations with guaranteed zero values, a strict type system that converts nothing silently, functions returning results with their errors visible, `defer` armed now and fired in reverse, and pointers shared without arithmetic. What is still missing is anything that holds more than one piece of data at once — the menu is one price and one count, and a real menu is a list of dishes. That is the next lesson's whole subject.

**Next:** [[languages/02-go/03-composite-types|03 — Composite Types]]. Arrays, slices, maps and structs — and the slice behaviour that causes more real Go bugs than everything in this lesson combined.

## Related
<!-- bite: 3f62ddb5-a7d1-4a95-9007-34f36763632a -->
- [[languages/02-go/03-composite-types|Composite Types]] — slices, maps, structs
- [[languages/02-go/05-errors|Errors]] — what that second return value is for
- [[languages/01-java/01-language/index|Java: the language]] — the same ground, in a language that made opposite choices
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: c2f4ca82-0bcc-463e-955e-4d694b9b9a11 -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only, each on its own with `go run <file>.go`, and vetted file by file — `zero_check.go` (including the buffer and the mutex at their zero values), `string_bytes.go` (`len` $6$, `s[1]` $195$, offsets $0, 1, 3, 4, 5$), `divide_check.go`, and `defer_check.go` (loop done, i now 5, then $0$, then the closes in reverse). The strict-conversion and distinct-type programs fail to compile with the two errors quoted, and the unused-local fragment fails with `declared and not used: x`; all three were run to capture those messages. The loop-closure program was run complete in scratch and printed `[2 4 6]` then `0 1 2` with no shadowing, on this toolchain; the lesson shows it as fragments. The control-flow shapes were run complete in scratch (scoped if, while shape, weekend, grade B). The menu program above was run as a module and printed its six lines with the deferred closing line last, and `go vet ./...` was clean.
- **Level:** Beginner. **Covers:** declarations and zero values, the type system's strictness, functions with multiple returns, named returns and closures, `defer` and its traps, the three control structures, and pointers without arithmetic.
