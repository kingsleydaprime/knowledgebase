---
id: 37eb6c77-8894-4186-98b8-075e5b8cbfff
---

# Generics

**Generics let one function or type work for many element types, with the element type chosen at the call site and checked by the compiler.**

## Before you start
<!-- bite: dcd5868f-151b-4dad-a605-c13fe14148d4 -->

You need the `menu/` program from [[languages/02-go/08-context|08 — Context]]: the report taking a context, the wrapped lookup error with its status, and the three discounted lines in menu order. You should be able to say what an interface requires of a value, because a constraint is an interface used as a bound on a type parameter, and what a slice header carries, because the helpers in this lesson mostly take and return slices. → [[languages/02-go/03-composite-types|Composite Types]] · [[languages/02-go/04-methods-and-interfaces|Methods and Interfaces]]

After this lesson you will be able to:

1. Write a generic function and a generic type, say when the compiler infers the type arguments and when you must write them.
2. Read a constraint built from unions and the tilde, and predict which named types satisfy it.
3. Use the generic helpers the standard library already provides — `slices`, `maps`, `cmp`, `min` and `max` — instead of writing loops by hand.
4. Decide when generics earn their place, and when a plain interface or one concrete function is the better tool.

## What generics are
<!-- bite: 57d9e35b-8253-4de0-ac56-d796c28e57e9 -->

The menu report took a slice of items and discounted every price. But what happens the day the same report needs the *names* alone, or the *total* of the prices, or the longest name on the board? Each of those is the same walk over a slice wearing different clothes, and without a way to write the walk once, the walk gets copied — once for the names, once for the prices, once for whatever comes next — until the copies disagree. A generic function is that walk written once, with a blank where the element type goes: the caller fills the blank, and the compiler checks that the filled-in version makes sense.

## Think of it like this
<!-- bite: 76734131-ae64-4782-bc37-efc4f97fc833 -->

Think of a kitchen order pad with a blank box at the top. One pad serves every table: at each table the waiter ticks which kind of order this pad is for — soup, grill, drinks — and then the same boxes cover starter, main and sides. Nobody prints a separate pad per dish.

**Where the analogy stops working.** A ticked box on paper accepts anything a hand can write, but the blank in Go is not filled in by trust. The compiler fills it from the arguments where it can, refuses the call where the arguments do not fit the constraint, and stamps the type in properly: a generic function is not one function accepting anything, it is a checked template that becomes a concrete function per element type used. That check is the whole value — in exchange for it, the blank carries a constraint saying which operations the template may rely on.

## Where we stopped
<!-- bite: e549ad59-ba04-4cf2-aab8-3c700dfc8927 -->

`menu/main.go` holds the [[languages/02-go/08-context|lesson 08]] program: the error lines, then the discounted report under a two-second deadline. `menu-experiments/` holds the thirty-two standalone programs from [[languages/02-go/02-language-fundamentals|lesson 02]] to [[languages/02-go/08-context|lesson 08]]. This lesson gives the menu helpers generic versions — a `Map` over the dishes and a `Sum` over their prices — and adds four experiments: a constrained sum over ints, named cents and floats; map and filter over the menu; a generic stack; and the standard library's own generic packages run on the same data.

## Terms used in this lesson
<!-- bite: df6c134e-aae2-4bcd-95b1-05ec81ecf60e -->

1. **Type parameter**: A placeholder for a type, written in square brackets before a function's value parameters or a type's fields — `[T any]` in `Map[T, U any]`. The caller supplies the real type.
2. **Constraint**: An interface used as a bound on a type parameter, stating what a type argument must provide — operations, methods, or both — before the compiler accepts it.
3. **Type argument**: The real type supplied for a type parameter at a call or instantiation, such as `string` and `int` in `Map[string, int]`.
4. **Inference**: The compiler working out type arguments from the arguments actually passed, so the caller rarely writes them. When the arguments carry no information about a type parameter, inference fails and the type argument must be written out.
5. **Union**: A `|`-joined list of types inside a constraint interface, meaning "any one of these". An interface holding a union is a constraint only; it cannot be the type of a variable.
## Terms used in this lesson: continued
<!-- bite: b793488a-6c1c-465e-9f16-1013d0feff8c -->

6. **Tilde (`~`)**: Written before a type in a union, it means "this type, or any named type whose underlying type is this one" — so `~int` admits both `int` and a defined type such as `type Cents int`.
7. **Underlying type**: The type a defined type is built from, ignoring its name. `Cents` and `int` are different types you cannot assign without conversion, but they share an underlying type.
8. **Zero value of a type parameter**: Written `var zero T`, it is the only way to name a zero value when the real type is not yet known — you cannot write `nil` or `0`, because you do not know which the type wants.

## Why they arrived late
<!-- bite: 60da3b6b-6bc8-4642-9a52-c186432e72fe -->

Go shipped without generics in 2009 and got them in **1.18 (March 2022)** — thirteen years of the single most-requested feature being refused. The team's position was that they hadn't found a design worth the complexity cost, and they'd rather have no generics than bad ones.

The result of that wait is visible in the design: type parameters are deliberately less powerful than Java's or Rust's. No variance, no specialisation, no higher-kinded types, no operator constraints beyond a fixed set.

## Syntax
<!-- bite: 781589b6-b1a2-41d1-b14b-37e5b39c1632 -->

This is a **fragment** — `names` stands for a `[]string` the caller holds; worked examples 2 and 4 run the shape complete:

```go
func Map[T, U any](in []T, f func(T) U) []U {
	out := make([]U, 0, len(in))
	for _, v := range in {
		out = append(out, f(v))
	}
	return out
}

lengths := Map(names, func(s string) int { return len(s) })          // T, U inferred
lengths := Map[string, int](names, func(s string) int { return len(s) }) // explicit
```

Type parameters go in square brackets before the value parameters. Inference usually works from the arguments; you only annotate when it can't.

## Syntax: explicit when inference has nothing to hold
<!-- bite: 5c911a0b-3473-4915-9aad-b5e986c71c08 -->

A call such as `Map` with an empty slice and a nil function carries no evidence for `T` or `U`, so the compiler cannot infer them and the call must name the types: `Map[string, int](nil, nil)` in a test, for instance. The rule for reading code is therefore simple — an explicit type argument in a call usually marks the one place the arguments could not tell the whole story, while its absence everywhere else is the normal case. Predict the failure either way: remove the explicit types from a call whose arguments are a typed slice and a typed function, and the call still compiles, because `[]string` fixes `T` and the function's return fixes `U`.

## Constraints
<!-- bite: f795630e-7d20-46f9-8903-97de0452ec7d -->

A constraint is an interface used as a type bound:

```go
type Number interface {
	~int | ~int8 | ~int16 | ~int32 | ~int64 | ~float32 | ~float64
}

func Sum[T Number](nums []T) T {
	var total T // zero value of whatever T is
	for _, n := range nums {
		total += n
	}
	return total
}
```

Two new things in that interface:

**`|` is a union** — "any of these types". An interface with type elements can only be used as a constraint, never as a variable type.

**`~` means "with this underlying type"** — so `~int` matches `int` *and* `type UserID int`. Without the tilde, your carefully-distinct named types from [[languages/02-go/02-language-fundamentals|the type system]] wouldn't satisfy the constraint, which would make the feature much less useful.

## Constraints: the built-ins
<!-- bite: e8d9d75f-832c-4b5f-af55-f637029cb3ba -->

```go
any // no constraint (alias for interface{}); every type satisfies it
comparable // supports == and != ; required for map keys

// standard library, package cmp
cmp.Ordered // supports < <= > >= — numbers and strings

// older external module, still seen in existing code
constraints.Ordered // golang.org/x/exp/constraints, superseded by cmp
```

`comparable` is the constraint behind map keys and behind `slices.Contains` for plain values: anything usable with `==` qualifies, and a slice or a map does not. `any` qualifies everything and therefore permits almost nothing inside the function body — no `+`, no `<`, no calling a method you cannot name — which is why `Stack[T any]` below can store and hand back values but cannot inspect them.

## Constraints: methods and types together
<!-- bite: d411c55b-628d-4fc1-95f3-f6c72b693028 -->

A constraint can require **methods and types together**:

```go
type Stringish interface {
	~string
	Len() int
}
```

A type argument must then have underlying type `string` *and* a `Len()` method. This is a **fragment** — no type in the menu program needs it — but the shape matters when reading other people's generics: an interface used as a constraint may mix a type list, which restricts what the type *is*, with a method list, which restricts what it can *do*, and both halves must hold. The same mixing is why a union-bearing constraint cannot be declared as a variable type: a variable of that interface would have no single underlying type to hold.

## Generic types
<!-- bite: d93d1f83-4a74-4a52-9435-16a0f3215169 -->

```go
type Stack[T any] struct{ items []T }

func (s *Stack[T]) Push(v T) {
	s.items = append(s.items, v)
}

func (s *Stack[T]) Pop() (T, bool) {
	var zero T // how you produce a zero value of T
	if len(s.items) == 0 {
		return zero, false
	}
	v := s.items[len(s.items)-1]
	s.items = s.items[:len(s.items)-1]
	return v, true
}

s := &Stack[int]{}
```

`var zero T` is the idiom for "the zero value of the type parameter" — you can't write `nil` or `0`, because you don't know which it is.

## Generic types: methods cannot add type parameters
<!-- bite: d01b5e55-6744-4183-b387-fec4e813db67 -->

**Methods cannot introduce new type parameters.** `func (s *Stack[T]) MapTo[U any](...)` doesn't compile. This is a labelled intentional error — run exactly that shape and the compiler answers:

```text
./err_method_params.go:7:25: syntax error: method must have no type parameters
```

The limitation is hit early, and the workaround is a package-level function taking the receiver as an argument: `MapStacks(s, f)` rather than `s.MapTo(f)`. It is why `Map` above is a function rather than a method — and why Go has no fluent `.map().filter().reduce()` chain.

## The menu programme now sums and maps generically
<!-- bite: decd0c2b-3df5-49c1-94cc-b0ee8234e0a5 -->

Replace `menu/main.go` with this lesson's version. The error lines and the deadline report stay; `Map` produces the names and `Sum` totals the prices, so the generic helpers now sit inside the running programme rather than beside it. Run it and `go vet ./...` from inside `menu/`:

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

	names := Map(menu.Items, func(it Item) string { return it.Name })
	fmt.Println("names:", names)

	prices := Map(menu.Items, func(it Item) int { return it.PriceCents })
	fmt.Println("total cents:", Sum(prices))
}
```

**Done when** it prints the wrapped lookup with status $404$, the three discounted lines, then `names: [jollof rice beans]` and `total cents: 7300` — the last two lines produced by the generic helpers running over the same menu, with no per-type copies of the walk.

## Worked example 1: a sum that admits named cents
<!-- bite: ea6b19aa-e04a-4cfb-b163-2df4279ddf15 -->

Save as `menu-experiments/sum_check.go` and run it. Predict each total before running: the prices are $3000$, $2500$ and $1800$, and the floats are $1.5$ and $2.5$.

```go
package main

import "fmt"

type Cents int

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

func main() {
	fmt.Println("ints:", Sum([]int{3000, 2500, 1800}))
	fmt.Println("cents:", Sum([]Cents{3000, 2500, 1800}))
	fmt.Println("floats:", Sum([]float64{1.5, 2.5}))
}
```

It printed `ints: 7300`, `cents: 7300` and `floats: 4`. The middle line is the tilde earning its keep: `Cents` is a defined type distinct from `int`, but its underlying type is `int`, so `~int` admits it and `+=` runs on it exactly as on a plain int. Calling the same `Sum` on a `[]string` instead is a labelled intentional error, run and trimmed to its real text:

```text
./err_sum_strings.go:18:17: string does not satisfy Number (string missing in ~int | ~int8 | ~int16 | ~int32 | ~int64 | ~float32 | ~float64)
```

And dropping the tilde — writing `int | int64` as the constraint — rejects `Cents` with `Cents does not satisfy ExactInts (possibly missing ~ for int in ExactInts)`, which is the compiler naming the missing character.

## Worked example 2: map and filter over the menu
<!-- bite: f820a7ab-2239-401c-b522-7674f2e89093 -->

Save as `menu-experiments/map_filter_check.go` and run it. `Map` here gets a second type parameter, `U`, for the result type: items in, discounted prices or bare names out, one function throughout.

```go
package main

import "fmt"

type Item struct {
	Name       string
	PriceCents int
}

func Map[T, U any](in []T, f func(T) U) []U {
	out := make([]U, 0, len(in))
	for _, v := range in {
		out = append(out, f(v))
	}
	return out
}

func Filter[T any](in []T, keep func(T) bool) []T {
	out := make([]T, 0, len(in))
	for _, v := range in {
		if keep(v) {
			out = append(out, v)
		}
	}
	return out
}

func main() {
	items := []Item{
		{Name: "jollof", PriceCents: 3000},
		{Name: "rice", PriceCents: 2500},
		{Name: "beans", PriceCents: 1800},
	}
	discounted := Map(items, func(it Item) int {
		return it.PriceCents - it.PriceCents/10
	})
	fmt.Println("discounted:", discounted)

	lengths := Map[string, int]([]string{"jollof", "rice", "beans"}, func(s string) int {
		return len(s)
	})
	fmt.Println("lengths:", lengths)

	expensive := Filter(items, func(it Item) bool {
		return it.PriceCents >= 2500
	})
	names := Map(expensive, func(it Item) string { return it.Name })
	fmt.Println("at least 2500:", names)
}
```

It printed `discounted: [2700 2250 1620]`, `lengths: [6 4 5]` and `at least 2500: [jollof rice]`. Three different element types — `Item`, `string`, and the filtered `Item` again — pass through the same two functions, with `Filter` returning the *same* type it was given while `Map` may change it. The middle call writes its type arguments out in full on purpose: it is the same call the syntax bite showed inferred, printed explicit so the reader can see exactly what inference would have supplied — `T` is `string` from the slice, `U` is `int` from the function.

## Worked example 3: a stack of anything
<!-- bite: eece4f3c-d482-4176-b2b7-25c37ec05ce5 -->

Save as `menu-experiments/stack_check.go` and run it. The stack is the generic *type* from the bite above, run complete, including the empty pop that needs `var zero T`:

```go
package main

import "fmt"

type Stack[T any] struct {
	items []T
}

func (s *Stack[T]) Push(v T) {
	s.items = append(s.items, v)
}

func (s *Stack[T]) Pop() (T, bool) {
	var zero T
	if len(s.items) == 0 {
		return zero, false
	}
	v := s.items[len(s.items)-1]
	s.items = s.items[:len(s.items)-1]
	return v, true
}

func main() {
	s := &Stack[string]{}
	v, ok := s.Pop()
	fmt.Printf("empty pop: %q %v\n", v, ok)
	s.Push("jollof")
	s.Push("rice")
	first, _ := s.Pop()
	second, _ := s.Pop()
	third, ok := s.Pop()
	fmt.Printf("pops: %s %s; empty again %q %v\n", first, second, third, ok)

	prices := &Stack[int]{}
	prices.Push(3000)
	prices.Push(1800)
	top, _ := prices.Pop()
	fmt.Println("top price:", top)
}
```

It printed `empty pop: "" false`, then `pops: rice jollof; empty again "" false`, then `top price: 1800`. Last in, first out held for both instantiations from one definition, and the empty case handed back the zero string with `false` rather than panicking — the `, bool` second result is the price of not knowing whether `T` has a natural "nothing" value worth returning.

## Worked example 4: the standard library's generics, on menu data
<!-- bite: 0685d41e-e69d-40fa-aad0-a7c66a868c28 -->

Save as `menu-experiments/slices_check.go` and run it. Sort by price descending, clone before sorting so the original order survives, then walk a price map through `maps`:

```go
package main

import (
	"cmp"
	"fmt"
	"maps"
	"slices"
)

type Item struct {
	Name       string
	PriceCents int
}

func main() {
	items := []Item{
		{Name: "beans", PriceCents: 1800},
		{Name: "jollof", PriceCents: 3000},
		{Name: "rice", PriceCents: 2500},
	}

	byPrice := slices.Clone(items)
	slices.SortFunc(byPrice, func(a, b Item) int {
		return cmp.Compare(b.PriceCents, a.PriceCents)
	})
	fmt.Println("by price desc:", byPrice)
	fmt.Println("original order kept:", items[0].Name)

	fmt.Println("contains rice:", slices.ContainsFunc(items, func(it Item) bool {
		return it.Name == "rice"
	}))
	fmt.Println("clone equal:", slices.Equal(items, slices.Clone(items)))

	prices := map[string]int{"rice": 2500, "jollof": 3000, "beans": 1800}
	names := slices.Sorted(maps.Keys(prices))
	fmt.Println("sorted names:", names)
	copyPrices := maps.Clone(prices)
	copyPrices["rice"] = 1
	fmt.Println("map clone leaves original:", prices["rice"])

	fmt.Println("fallback dish:", cmp.Or("", "", "jollof"))
	fmt.Println("min and max:", min(3000, 2500), max(3000, 2500))
}
```

It printed the dishes by price descending — jollof, rice, beans — with the original slice still starting at beans, `contains rice: true`, `clone equal: true`, `sorted names: [beans jollof rice]`, the cloned map's edit leaving the original rice price at $2500$, then `fallback dish: jollof` and `min and max: 2500 3000`. Note `maps.Keys` hands back an iterator, which is why the deterministic order here comes from `slices.Sorted` collecting it — a map's own walk order is the randomised one from [[languages/02-go/03-composite-types|Composite Types]].

## Seeing inference and constraints
<!-- bite: 3ebf07fc-b951-44e4-8216-692e4c7c2420 -->

The two mechanisms from worked examples 1 and 2 as one picture: inference fills the type blanks from the arguments, and the constraint checks the filled type before the call is allowed.

![Generics inference and constraints pictured: a slice of the names jollof rice beans passed to Map with a string to int function infers string as T and int as U and produces lengths 6 4 5, while Sum under the Number constraint with tilde unions accepts ints floats and the named Cents type totalling 7300 and rejects strings at compile time](images/go-generics-inference.svg)

## What the standard library got
<!-- bite: 72701e01-16eb-4cc2-bde4-d88158378f60 -->

Generics made these possible, and they're the main day-to-day benefit. This is a **fragment** — the calls against slices and maps a reader already holds; worked example 4 runs the shapes complete:

```go
import ("slices"; "maps")     // Go 1.21+

slices.Contains(s, v)
slices.Index(s, v)
slices.Sort(s)                // for cmp.Ordered elements
slices.SortFunc(s, func(a, b T) int)
slices.Max(s) / slices.Min(s)
slices.Reverse(s)
slices.Clone(s)               // the fix for the aliasing trap
slices.Equal(a, b)
slices.BinarySearch(s, v)

maps.Keys(m) / maps.Values(m) // iterators in 1.23+
maps.Clone(m)

min(a, b) / max(a, b)         // builtins since 1.21
cmp.Or(a, b, c)               // first non-zero value, all one type
```

## What the standard library got: the comparator improvement
<!-- bite: 4b83bf11-71fc-4c4a-9e21-6b8c4ff7993d -->

`slices.SortFunc` returning an `int` comparator (negative/zero/positive) rather than a `bool` less-function is a small but real improvement over `sort.Slice`, and it's the one to reach for now.

## What the standard library got: reaching for the library first
<!-- bite: 20017f0e-a7c3-4552-8209-be98ba5d5203 -->

The practical reading of that list is about order, not coverage. Before writing a loop to find, total, sort or clone menu data, check whether `slices` or `maps` already has it — the generic packages exist precisely so that each programme does not grow its own slightly different `Contains`. The builtins `min` and `max` and the `cmp` helpers `Compare` and `Or` cover the small comparisons that used to be hand-written `if`s, and `cmp.Or` takes values of one single type (a call mixing a string and an int fails to compile, run and corrected in preparation for this lesson). `sort.Slice` still compiles and still works; it is simply the older, untyped tool superseded by `slices.SortFunc` for new code.

## When to actually use them
<!-- bite: f7642da5-6fa0-48f4-82aa-06f08f5e1512 -->

The community norm, which is stricter than in most languages:

**Use generics when:**

- You're writing a **container** — a stack, set, cache, queue — that genuinely works for any element type
- You'd otherwise write the **same function three times** for `int`, `float64`, `string`
- You'd otherwise use `any` and type-assert, which moves a compile-time error to runtime

## When generics are not worth it
<!-- bite: 5b11ffa9-dd3a-4071-bd74-dffe7420fb33 -->

**Don't use generics when:**

- **An interface expresses it better.** If you only need behaviour, not the concrete type, take an interface. `func Write(w io.Writer)` beats `func Write[T Writer](w T)` every time — this is the most common misuse.
- You have **one** implementation. Write it concretely; generalise when the second appears.
- It makes the signature unreadable. Two type parameters and a constraint interface to save twenty lines of duplication is a bad trade in a language that values being readable at 3am.

> The Go proverb still applies: *"A little copying is better than a little dependency."* Duplication is cheaper here than in most languages, and generics don't change that.

## When generics are not worth it: the copying proverb
<!-- bite: 3fe46928-ff99-48be-9974-8a53267ff409 -->

That proverb is also the test to apply at the call site of the menu helpers: `Map` and `Sum` above are used twice each already (names and prices, ints and cents), which is the point at which the template has paid for itself. A helper used once, for one concrete type, has not yet earned the blank — write it plainly and generalise when the second use actually arrives.

## The performance note
<!-- bite: 8da51247-91da-4e62-aa75-523ffaea6792 -->

Go implements generics with **GC shape stenciling** — a hybrid of monomorphisation and boxing. Types sharing a memory layout (all pointer types, say) share one generated function, with type info passed in a hidden dictionary.

The practical consequence: generic code is usually **not faster** than the `interface{}` version, and can be marginally slower than a hand-written concrete one. Generics in Go are for **type safety and avoiding duplication**, not for performance. If you're reaching for them to eliminate boxing the way you would in Rust or C++, you'll be disappointed.

That paragraph is a statement about the implementation strategy, not a measurement from this lesson: no benchmark here compares a generic against a concrete version, and no speed claim in this lesson rests on one. The measurable wins of the worked examples are the avoided copies and the compile-time checks — the rejected string sum and the rejected method parameter are the receipts.

## The Go in this lesson
<!-- bite: 2bcf26cc-7774-43ea-b068-84411d626a21 -->

1. **Type parameters**: `[T any]`, `[T, U any]`, `[T Number]` — blanks in square brackets, filled by inference from the arguments or written out at the call.
2. **Constraints**: Interfaces used as bounds, built from unions (`|`), the tilde (`~` for underlying types) and method lists, in any combination; a union-bearing constraint is never a variable type.
3. **Built-in constraints**: `any` for no restriction, `comparable` for `==` and map keys, and `cmp.Ordered` for `<` and friends.
4. **Generic types**: `Stack[T]` with methods on `*Stack[T]`, `var zero T` for the empty case, and no new type parameters on methods — package-level functions take that job.
5. **Standard library generics**: `slices` (`SortFunc`, `Contains`, `Clone`, `Equal`, `Max`), `maps` (`Keys` as an iterator, `Clone`), `cmp` (`Compare`, `Or`), and the `min`/`max` builtins.
6. **The judgement**: Containers and repeated walks earn a template; behaviour wanted without the concrete type earns an interface; one use earns a plain function.

## Common pitfalls and traps
<!-- bite: b521836b-cb67-4d61-a2bc-905aee6f1a61 -->

1. **Reaching for generics to remove an interface that already fits.** `Write[T Writer]` forces every caller to settle a concrete type for behaviour that only needed the method set. The interface parameter is shorter and accepts more callers.
2. **Forgetting the tilde, then blaming the constraint.** A union of bare `int | int64` rejects every named type built on those underlyings, with the compiler helpfully suggesting the missing `~` — run in this lesson and quoted above.
3. **Writing a method that wants a new type parameter.** It will not compile, however natural the fluent shape looks. The receiver-taking package function is the workaround Go expects.
4. **Generalising on the first use.** One concrete caller, one element type, and a signature nobody can read at 3am: that is speculation, not design. The second real use is the trigger.
## Common pitfalls and traps: continued
<!-- bite: d92640a1-58cd-4357-90a8-07af3d5b50c3 -->

5. **Expecting a speed win.** Shape stenciling shares implementations across types with the same layout and passes a type dictionary, so the gain is safety and deduplication. Measure before claiming anything faster; go in expecting parity.
6. **Using a union constraint as a variable type.** An interface with type elements exists only to bound type parameters — declaring a variable of it does not compile.
7. **Letting inference go silent.** When a call supplies no evidence for a type parameter, the fix is explicit type arguments at that call, not a redesign of the function.

## Check your understanding
<!-- bite: 1c5f4653-921a-4590-9c8f-34a8480d546e -->

Try each one before you open the answer.

1. <!-- q: mcq id="09090001" -->
   `~int` appears in a constraint union and the call passes a value of a defined type `type UserID int`. What does the tilde do?

   - [ ] It converts the value to a plain int before the call
   - [x] It admits any type whose underlying type is int, including UserID
   - [ ] It makes the type argument optional

   <details><summary>Answer</summary>

   It admits any type with underlying type `int`. Without the tilde the union holds only the named `int` itself, and `UserID` fails the constraint — the exact rejection run for `Cents` in worked example 1.

   </details>

2. <!-- q: exact id="09090002" answer="true" -->
   `Sum` is constrained by `Number` with `~int` in its union, and is called on a `[]Cents` where `type Cents int`. Type `true` or `false` for "the call compiles".

   <details><summary>Answer</summary>

   `true`. The tilde admits every named type whose underlying type is `int`, which is what `Cents` is — and worked example 1 printed `cents: 7300` from exactly that call.

   </details>

3. <!-- q: gap id="09090003" answers="type" -->
   A method on a generic type tries to declare its own type parameter, as in `MapTo[U any]`. Go rejects it because a method must have no ___ parameters.

   <details><summary>Answer</summary>

   Type. The compiler's real answer, run for this lesson, is `method must have no type parameters` — the receiver-taking package function is the intended workaround.

   </details>

4. <!-- q: mcq id="09090004" -->
   A call to `Map` passes a typed slice and a typed function returning `int`. What does the caller need to write?

   - [x] Nothing; T is inferred from the slice and U from the function
   - [ ] Both type arguments, always
   - [ ] A constraint interface describing both types

   <details><summary>Answer</summary>

   Nothing. Inference reads `T` off the `[]T` argument and `U` off the function's result; explicit type arguments are for calls whose arguments carry no such evidence.

   </details>

5. <!-- q: open id="09090005" -->
   A helper only needs to write bytes somewhere. A colleague proposes `func Write[T Writer](w T)`. Name the better shape and the reason.

   <details><summary>Answer</summary>

   Model answer: `func Write(w io.Writer)`. Only behaviour is needed, not the concrete type, and an interface parameter accepts every `Writer` without forcing each caller to settle a type argument. Constraining a type parameter with a method set buys nothing here — the most common misuse this lesson names.

   </details>

6. <!-- q: mcq id="09090006" -->
   `Pop` on an empty generic stack must return something in the value slot. What does it return, and how is it written?

   - [ ] `nil`, written literally in the return
   - [ ] The integer $0$, converted to whatever T is
   - [x] The zero value of T, declared as `var zero T`

   <details><summary>Answer</summary>

   The zero value of `T`. Neither `nil` nor `0` is guaranteed to belong to an unknown type, so the idiom is to declare `var zero T` and return it beside `false` — worked example 3 printed `"" false` for a `Stack[string]`.

   </details>

## Check your understanding: worked problems
<!-- bite: 58ea032e-1c4e-434e-9b8e-91395ffd2ca2 -->

1. <!-- q: exact id="09090007" answer="4500" -->
   `Sum` runs over `[]Cents{1250, 2750, 500}` under the `Number` constraint from worked example 1. Type the total.

   <details><summary>Answer</summary>

   $4500$. One addition at a time: $1250 + 2750 = 4000$, then $4000 + 500 = 4500$ — the same three-step walk `Sum` performs, starting from the zero value of `Cents`.

   </details>

2. <!-- q: exact id="09090008" answer="5" -->
   `Map` runs over `[]string{"semo", "garri", "yam"}` with a function returning `len(s)`. Type the second element of the result.

   <details><summary>Answer</summary>

   $5$. The lengths in order are $4$ for `semo`, $5$ for `garri` and $3$ for `yam`, so the result is `[4 5 3]` and its second element is $5$.

   </details>

3. <!-- q: exact id="09090009" answer="string" -->
   `Map(items, func(it Item) string { ... })` infers T as `Item`. Type U, the type the function returns.

   <details><summary>Answer</summary>

   `string`. Inference reads U off the function's result type; that is what lets one `Map` definition serve both the discounted-price and bare-name walks in worked example 2.

   </details>

4. <!-- q: open id="09090010" -->
   Classify each proposal — generics earn their place, or write it plainly — and defend one: (a) a set type instantiated over several key types; (b) a function adding tax for the menu's one price type; (c) a cache eviction policy written once per element type it stores; (d) a fluent `stack.MapTo` method.

   <details><summary>Answer</summary>

   Model answer: (a) and (c) earn generics — containers genuinely instantiated over several element types, the first use on the list. (b) is one concrete function until a second price type actually appears. (d) cannot be written at all: methods introduce no type parameters, so the package-level function is the shape Go allows.

   </details>

## Practice — independent task
<!-- bite: 0637c416-fa44-440d-bf14-0521a7f6bca0 -->

In `menu/` and `menu-experiments/`:

1. In `menu-experiments/sum_check.go`'s shape, write a `sum_predict.go`: a `type Naira int` and a `Sum` call over three naira amounts of your choosing. Predict each printed type and total in comments first — including whether the tilde is what admits your named type — then run and compare.
2. Write `menu-experiments/contains_check.go`: use `slices.ContainsFunc` and `slices.IndexFunc` (find the signatures with `go doc slices.IndexFunc`) to test and locate a dish by a predicate of your choosing, printing both answers. State in one comment which element type the compiler inferred for each call.
3. Break the stack on purpose in a copy, `menu-experiments/stack_method_check.go`: add the `MapTo[U any]` method, predict the compiler's message in a comment, run it, and paste-proof the real message beside your prediction. Then rewrite it as the package-level function that does compile.

**Done when** your predicted totals and element types match the printed ones, both predicate calls answer from inference alone, and your broken copy carries the compiler's real `method must have no type parameters` line beside the prediction that preceded it.

## Your project so far
<!-- bite: 7407e77b-ac41-4e05-a4e2-e25be20c7795 -->

```text
menu/
├── go.mod                  ← lesson 01: module menu, written by go mod init
└── main.go                 ← lesson 09: Find with wrapped sentinel; Map and Sum generic over the menu
menu-experiments/
├── zero_check.go           ← lesson 02 worked example 1: zero values, buffer and mutex
├── string_bytes.go         ← lesson 02 worked example 2: bytes versus runes
├── divide_check.go         ← lesson 02 worked example 3: multiple returns and discard
├── named_return_check.go   ← lesson 02 worked example 4: named return catching a panic
├── defer_check.go          ← lesson 02 worked example 5: LIFO defer trace
├── slice_growth.go         ← lesson 03 worked example 1: append growth measured
├── slice_alias.go          ← lesson 03 worked example 2: aliasing trap and defences
├── maps_check.go           ← lesson 03 worked example 3: comma-ok and sorted keys
└── structs_check.go        ← lesson 03 worked example 4: tags, embedding, sets
```

## Your project so far: methods, errors and concurrency
<!-- bite: 15b8f28b-c481-4c07-a49d-9ee21f157d40 -->

```text
menu-experiments/
├── receivers_check.go      ← lesson 04 worked example 1: receivers and Celsius
├── interfaces_check.go     ← lesson 04 worked example 2: satisfaction, io.Copy, assertions
├── consumer_check.go       ← lesson 04 worked example 3: consumer interface and fake
├── nil_trap_check.go       ← lesson 04 worked example 4: the typed-nil trap and fix
├── errors_wrap_check.go    ← lesson 05 worked example 1: the wrapping chain, Is versus ==
├── errors_typed_check.go   ← lesson 05 worked example 2: As through a custom Unwrap type
├── status_check.go         ← lesson 05 worked example 3: one function, four statuses
├── recover_check.go        ← lesson 05 worked example 4: Recoverer around a panicking handler, via httptest
├── goroutine_check.go      ← lesson 06 worked example 1: a goroutine hands a message over an unbuffered channel
├── channel_check.go        ← lesson 06 worked example 2: buffered send, close, range, drained receive
├── select_check.go         ← lesson 06 worked example 3: select timeouts and the random ready pick
├── deadlock_check.go       ← lesson 06 worked example 4: the all-asleep deadlock, crashes on purpose
└── panic_goroutine_check.go ← lesson 06 worked example 5: a worker panic the parent cannot recover
```

## Your project so far: pools, context and generics
<!-- bite: 6ac5edb3-0175-471b-8761-510b6e7c0d63 -->

```text
menu-experiments/
├── sync_check.go           ← lesson 07 worked example 1: mutex, atomic, Once and WaitGroup counted under -race
├── worker_pool_check.go    ← lesson 07 worked example 2: three workers, six jobs, buffered results, sorted out
├── pipeline_check.go       ← lesson 07 worked example 3: gen into sq into sq, closure propagating
├── fanin_check.go          ← lesson 07 worked example 4: three sources merged by a coordinator-closed channel
├── race_check.go           ← lesson 07 worked example 5: the unsynchronised counter the detector catches
├── race_fixed_check.go     ← lesson 07 worked example 5: the same counter behind a mutex, detector silent
├── cancel_check.go         ← lesson 08 worked example 1: a ticking worker stopped by cancel, elapsed as inequalities
├── timeout_check.go        ← lesson 08 worked example 2: work beating and missing its deadline
├── propagation_check.go    ← lesson 08 worked example 3: one subtree cancelled, the rest untouched
├── value_check.go          ← lesson 08 worked example 4: typed key, bare-string clobber, request context
```

## Your project so far: the generics experiments
<!-- bite: ae0dd73b-8359-4835-ad90-600edea6ec60 -->

```text
menu-experiments/
├── sum_check.go            ← lesson 09 worked example 1: Number constraint, tilde admitting Cents
├── map_filter_check.go     ← lesson 09 worked example 2: Map changing type, Filter keeping it
├── stack_check.go          ← lesson 09 worked example 3: generic stack, empty pop by zero value
└── slices_check.go         ← lesson 09 worked example 4: slices and maps generics over menu data
```

## Tradeoffs, limits and extensions
<!-- bite: 715d4eff-342c-4e5a-b6ae-578289cf70a3 -->

Generics trade a checked blank for a plain copy. The copy is boring: one concrete type, no constraint to read, no inference to reason about, and a signature a tired reader parses at once. The blank earns its keep only when the same walk genuinely serves several types — then the alternative is not one copy but a row of them, each free to drift, or an `any` parameter whose type assertions move today's compile error to a runtime panic. Against that, the costs are real: a constraint interface to design and read, call sites that occasionally must spell out type arguments, methods forbidden the fluent shape other languages allow, and an implementation (shape stenciling with a passed type dictionary) that promises safety and deduplication rather than speed. The discipline the community norm encodes — containers and repeated walks yes, behaviour-only interfaces no, first use no — is what keeps the trade favourable in a language whose stated aim is code a stranger can read at 3am.

## Before moving on
<!-- bite: c114b0dc-79cd-4e52-bce8-08cecd8a8e06 -->

The menu walks are written once now: names mapped, prices summed, dishes sorted by a library comparator, each checked by the compiler against a constraint a reader can see. What the programme still lacks is any contact with the outside world beyond its own slices — files, a real request across a socket, a timestamped log line. The standard library that comes with Go carries all of that, and the next lesson walks it in menu terms.

**Next:** [[languages/02-go/10-the-standard-library|10 — The Standard Library]]. `io`, `net/http`, `encoding/json`, `time` and `slog` — and why a Go service so often needs nothing beyond them.

## Related
<!-- bite: db31040a-7606-45f3-85b9-97e6ff50b91c -->

- [[languages/02-go/04-methods-and-interfaces|Methods and Interfaces]] — usually the better tool
- [[languages/02-go/03-composite-types|Composite Types]] — what `slices` and `maps` operate on
- [[languages/01-java/01-language/04-generics|Java: Generics]] — erasure, wildcards, and variance, for contrast
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: 6405b340-bea2-411f-b17c-a0b474fbfae4 -->

- **Run-verified:** the complete programmes printed here were compiled and run on the authoring machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only, each with `go run <file>.go` and `go vet <file>` clean — `sum_check.go` (`ints: 7300`, `cents: 7300`, `floats: 4`), `map_filter_check.go` (`discounted: [2700 2250 1620]`, `lengths: [6 4 5]`, `at least 2500: [jollof rice]`), `stack_check.go` (two empty pops reading `"" false`, pops `rice jollof`, `top price: 1800`), and `slices_check.go` (price-descending order with the original kept, sorted names `[beans jollof rice]`, `2500` surviving a cloned-map edit). The menu programme above was run and printed the deadline report, then `names: [jollof rice beans]` and `total cents: 7300`. The three intentional compile errors were run separately and are quoted trimmed with their real text: a `[]string` sum rejected by `Number`, a `Cents` sum rejected by a tilde-less union with the compiler suggesting the missing `~`, and a method type parameter rejected with `method must have no type parameters`. A mixed-type `cmp.Or` call was also run during preparation and failed to compile (`cannot infer T`); the lesson therefore states that `cmp.Or` takes values of one type. The `Stringish` constraint shape is a labelled fragment, not run.
- Stated, not exercised: the performance paragraph's implementation account (GC shape stenciling) and its no-speed-win consequence — no benchmark comparing generic and concrete versions was run, and the lesson says so; the claim that `sort.Slice` is superseded for new code is guidance resting on the runnable `SortFunc` example, not a measured comparison.
- **Level:** Intermediate. **Covers:** Type parameters, constraints, and the honest answer to when you should actually use them, with the tilde and unions run over menu data and the standard library's generic packages. `[reference]` material, run-verified as above; no production Go project stands behind these notes yet.

