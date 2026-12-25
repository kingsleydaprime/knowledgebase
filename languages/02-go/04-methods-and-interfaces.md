---
id: 1eceb947-4635-458e-b870-1bfd9d0d6c99
---

# Methods and Interfaces

**Methods attach behaviour to types; interfaces are method lists any type can satisfy.**

## Before you start
<!-- bite: fc4dea01-5499-4a4e-96fe-a8c7a3a5363e -->

You need the `menu/` program from [[languages/02-go/03-composite-types|03 — Composite Types]]: a slice of `Item` structs and a price map, plus slices-and-headers fluency from that lesson's aliasing trace. You should be able to say what a struct is, what a pointer to one reaches, and what a function value is. This lesson attaches behaviour to those structs and then asks the interface question: how does code use a type it has never seen, without knowing its name?

After this lesson you will be able to:

1. Write value- and pointer-receiver methods, and choose between them on purpose — mutation, size, and mutexes included.
2. Predict whether a value or a pointer satisfies an interface, from the two method sets.
3. Declare a small interface in the package that consumes it, and hand it a test double with no mocking framework.
4. Explain the nil-interface trap from the (type, value) pair, and write the fix without thinking about it.

## What methods and interfaces are
<!-- bite: d95d9765-3b9e-4b2c-b3c9-1af25fa14407 -->

The menu program can hold a dish, but it cannot yet *do* anything with one: there is no way to ask an item its price with tax, or to discount it, because behaviour in Go does not live inside a class — there are no classes. But what attaches behaviour to a type, then, and what lets one piece of code use another piece of code's type without importing it? The two halves of this lesson answer each other: **methods** attach functions to named types, and **interfaces** describe behaviour by method list alone, so any type with the right methods qualifies — including types written before the interface, by people who never heard of it.

## Think of it like this
<!-- bite: 522ab54b-dc32-449f-9e8b-aec8c7bbdff1 -->

Think of a phone charger port: any charger that physically fits the port works, whatever company made it, and the phone never asks for the charger's papers. The port defines a shape; the charger satisfies it by having that shape.

**Where the analogy stops working.** A charger either fits the plastic or it does not, once, forever. In Go the fit is judged per *form* of the value: a plain struct value and a pointer to that same struct are different forms with different method lists, and one can fit an interface the other cannot. The port metaphor hides exactly the distinction — value versus pointer — where most interface confusion lives. This lesson keeps the port picture and then removes its simplification.

## Where we stopped
<!-- bite: 99eebe85-1df5-4883-acc4-87d705f48c38 -->

`menu/main.go` holds the [[languages/02-go/03-composite-types|lesson 03]] program: an `[]Item` slice, a price map, sorted names and an availability set. `menu-experiments/` holds nine standalone programs from [[languages/02-go/02-language-fundamentals|lesson 02]] and [[languages/02-go/03-composite-types|lesson 03]]. This lesson gives `Item` and a new `Menu` type their methods, rewires the program around a consumer-declared price interface, and adds four experiments — receivers and temperatures, interfaces in action, a consumer interface with a fake, and the nil-interface trap run to ground.

## Terms used in this lesson
<!-- bite: 5384376c-63f0-479d-8898-adba5c2e66f7 -->

1. **Receiver**: The parameter written before a method's name — `func (r Rectangle) Area()` receives into `r`. It is how the method knows which value it was called on.
2. **Method set**: The list of methods a form carries. The method set of `T` holds only value-receiver methods; the method set of `*T` holds both kinds.
3. **Interface**: A type defined as a list of method signatures, such as `Write(p []byte) (n int, err error)`. A value satisfies it by having those methods.
4. **Implicit satisfaction**: Satisfaction with no declaration. There is no `implements` keyword; matching method sets are the whole test, whenever the type was written.
## Terms used in this lesson: continued
<!-- bite: 4ea7ff88-9761-4630-88a5-6b856a8a96cf -->

5. **Consumer-declared interface**: An interface defined in the package that *uses* the behaviour, stating only what that package needs, while implementing types never mention it.
6. **`any`**: The name, since Go 1.18, for the empty interface `interface{}` — satisfied by every type, therefore carrying no information until a type assertion extracts a value.
7. **Type assertion**: `x.(T)`, asking what concrete type an interface value holds — in comma-ok form, or unchecked, where a wrong guess panics.
8. **Nil-interface trap**: Returning a typed nil pointer as an interface value, which packs a real type with a nil value and so compares unequal to `nil` even though nothing failed.

## Methods
<!-- bite: 83497b4b-6783-40ef-9155-3aa205bf00be -->

```go
type Rectangle struct{ Width, Height float64 }

func (r Rectangle) Area() float64 {          // value receiver
	return r.Width * r.Height
}

func (r *Rectangle) Scale(f float64) {       // pointer receiver
	r.Width *= f
	r.Height *= f
}
```

A method is a function with a **receiver** — the parameter before the name. There are no classes; methods can be attached to any named type you defined in the same package, including non-structs:

```go
type Celsius float64
func (c Celsius) Fahrenheit() Celsius { return c*9/5 + 32 }
```

## Methods: only on types of your own
<!-- bite: e3129b10-bedb-4322-ad62-b7e75d854719 -->

You cannot add methods to types from other packages. To extend `time.Time`, define `type MyTime time.Time` or embed it.

**Done when** you can write the receiver parameter for a method on a type you define, non-struct included.

## Value vs pointer receivers
<!-- bite: af81f319-ff1e-4268-8d81-349fc9921764 -->

The rule that actually matters:

```go
func (r Rectangle) Area() float64   // gets a COPY — mutations are lost
func (r *Rectangle) Scale(f float64) // gets a pointer — mutations stick
```

**Use a pointer receiver if:** the method mutates the receiver, the struct is large enough that copying costs, or the type contains a `sync.Mutex` (copying a mutex is a bug — `go vet` catches it; passing a struct holding a mutex by value draws `counter contains sync.Mutex` from vet, run-verified against exactly that fragment).

**Use a value receiver if:** the type is small and immutable-ish, or it's a map/slice/chan wrapper where the header copy is already a reference.

## Value vs pointer receivers: consistency, on purpose
<!-- bite: fc3d763f-f7f1-454a-a8c7-e7e8e978cfc0 -->

On consistency, be deliberate rather than absolute. Mixed receivers decide which method set a plain value carries — the next bite's problem — so a type whose methods callers will use through an interface wants its interface methods on the receiver form it will actually pass. The `Rectangle` above mixes a value read with a pointer mutation to show both mechanics in one small type, and a small read-only value method beside pointer mutators is a common, defensible shape. What is not defensible is mixing by accident.

Go auto-dereferences for convenience, so calling looks the same either way:

```go
r := Rectangle{2, 3}
r.Scale(2)      // compiler rewrites to (&r).Scale(2)
p := &r
p.Area()        // rewrites to (*p).Area()
```

**Done when** for your own next type you can state the receiver choice per method in one sentence each — mutates, copies cheaply, or holds a lock.

## Value vs pointer receivers: the method set
<!-- bite: 8b3349e4-003f-47e9-9a0d-4467ba666d10 -->

That convenience hides a rule that bites with interfaces:

> **The method set of `T` includes only value-receiver methods. The method set of `*T` includes both.**

```go
type Shape interface{ Scale(float64) }

var s Shape = Rectangle{}    // COMPILE ERROR — Scale has a pointer receiver
var s Shape = &Rectangle{}   // fine
```

This fragment was run complete and fails with `Rectangle does not implement Shape (method Scale has pointer receiver)`. The auto-dereference works on a concrete variable because the compiler knows it's addressable. An interface value isn't addressable, so the rule applies strictly. When "my type doesn't implement the interface" makes no sense to you, this is nearly always why — you passed a value where a pointer was needed.

## Interfaces
<!-- bite: e4afc9ca-2e80-4bb8-814e-9eff23b58c4c -->

```go
type Writer interface {
	Write(p []byte) (n int, err error)
}
```

**Satisfaction is implicit.** There is no `implements` keyword. Any type with a matching method set satisfies the interface, including types written before the interface existed — and by authors who've never heard of it.

This is the single biggest structural difference from Java, and it inverts where interfaces live:

> **Define interfaces in the package that *consumes* them, not the one that implements them.**

## Interfaces: declared by the consumer
<!-- bite: aaec3605-4475-454f-a342-6774137b8b2c -->

In Java, `UserRepository` (the interface) ships with the persistence layer and the service depends on it. In Go, the *service* declares the small interface it needs, and the persistence package just has concrete types:

```go
// package service — declares what IT needs
type UserStore interface {
	GetUser(ctx context.Context, id int) (*User, error)
}

func NewService(store UserStore) *Service { /* ... */ }
```

This is a **fragment**: the service's constructor signature, with its body left out. The `postgres` package never imports `service` and never mentions `UserStore`. It just has a `*Postgres` with a `GetUser` method. Dependency direction stays clean without anyone arranging it, and testing needs no mocking framework — a struct with the right method is a test double.

This is [[backend/04-structuring-a-backend/09-hexagonal-and-clean-architecture-1/index|hexagonal architecture]] falling out of the language rather than being imposed on it. Compare with [[languages/01-java/03-tooling/02-dependency-injection|Java's DI container]], which achieves the same inversion with a runtime framework.

## Interfaces: keep them small
<!-- bite: 6605e2ce-8c80-4121-9c7e-4b172445899a -->

> *"The bigger the interface, the weaker the abstraction."* — Rob Pike

The standard library's most-used interfaces have one method. These are the built-in definitions, shown as they stand in the library rather than code to redeclare in your own package:

```go
type Stringer interface{ String() string }
type error interface{ Error() string }
type Reader interface{ Read(p []byte) (int, error) }
type Writer interface{ Write(p []byte) (int, error) }
```

`io.Reader` and `io.Writer` are why Go composes so well: a file, a network connection, an HTTP body, a gzip stream, a hash, and an in-memory buffer are all `io.Reader`s, so `io.Copy(dst, src)` works across every combination. Learning to reach for these two before writing your own abstraction is most of learning idiomatic Go. Worked example 2 copies through `io.Copy` between a string reader and a buffer.

## Interfaces: `any`, and getting the value back out
<!-- bite: 82f65e3f-6150-4712-ac16-dc5836afaaaa -->

```go
var x any            // Go 1.18+; alias for interface{}
```

Satisfied by everything, so it carries no information. Getting the value back out needs a type assertion:

```go
s, ok := x.(string)      // comma-ok form — never panics
s := x.(string)          // panics if x isn't a string

switch v := x.(type) {   // type switch
case string: fmt.Println("string", v)
case int:    fmt.Println("int", v)
default:     fmt.Println("other")
}
```

Since generics landed, most former uses of `any` should be type parameters. → [[languages/02-go/09-generics|Generics]]

The unchecked form's panic was run-verified: asserting a string-holding `any` to `int` crashes with `interface conversion: interface {} is string, not int`. Use comma-ok unless a wrong type is genuinely a programmer error you want loud.

## The nil interface trap
<!-- bite: 29571690-5324-4e1a-ae4a-3583982f25c9 -->

The sharpest edge in the language:

```go
type MyErr struct{}
func (e *MyErr) Error() string { return "boom" }

func doThing() error {
	var p *MyErr = nil
	return p            // returning a nil POINTER as an error
}

if err := doThing(); err != nil {
	fmt.Println("error!")   // THIS RUNS
}
```

This is a **fragment** — the second block is the check a caller writes — run complete as worked example 4. An interface value is a pair: **(type, value)**. It's `nil` only when *both* halves are nil. Returning a nil `*MyErr` produces `(*MyErr, nil)` — a non-nil interface holding a nil pointer.

## The nil interface trap: the fix
<!-- bite: 6de56ae3-65ea-4a9d-91cf-b0a7c78aa910 -->

The fix is to never declare a typed nil and return it:

```go
func doThing() error {
	if bad { return &MyErr{} }
	return nil          // an untyped nil — genuinely nil
}
```

Every Go programmer meets this once. It's the reason `if err != nil` can be true when you're certain nothing failed.

**Done when** you can draw the (type, value) pair for both versions — the trap and the fix — without looking at the picture bite below.

## The menu program now behaves
<!-- bite: 9274d017-4180-4742-88b2-511e8f981751 -->

Replace `menu/main.go` with the methods version. `Item` and `Menu` carry pointer-receiver methods throughout, and `main` declares the `PriceLookup` interface it consumes — the menu types never mention it. Run it and `go vet ./...` from inside `menu/`:

```go
package main

import "fmt"

type Item struct {
	Name       string
	PriceCents int
}

func (it *Item) WithTax(taxCents int) int {
	return it.PriceCents + taxCents
}

func (it *Item) Discount(cents int) {
	it.PriceCents -= cents
}

type Menu struct {
	Items []Item
}

func (m *Menu) Find(name string) (Item, bool) {
	for _, it := range m.Items {
		if it.Name == name {
			return it, true
		}
	}
	return Item{}, false
}

type PriceLookup interface {
	Find(name string) (Item, bool)
}

func quote(lookup PriceLookup, name string) {
	if it, ok := lookup.Find(name); ok {
		fmt.Println(name, it.PriceCents)
	} else {
		fmt.Println(name, "not on the menu")
	}
}

func main() {
	menu := &Menu{Items: []Item{
		{Name: "jollof", PriceCents: 3000},
		{Name: "rice", PriceCents: 2500},
	}}
	if jollof, ok := menu.Find("jollof"); ok {
		fmt.Println("jollof with tax:", jollof.WithTax(200))
	}
	menu.Items[1].Discount(500)
	quote(menu, "rice")
	quote(menu, "semo")
	fmt.Println("menu now:", menu.Items)
}
```

**Done when** it prints the taxed jollof price, rice at its discounted $2000$ through the interface, semo refused, and the menu afterwards with rice rewritten — mutation through a pointer receiver, read back through an interface.

## Worked example 1: receivers, and a method on a non-struct
<!-- bite: 3f192b06-5990-42c7-9611-8446d639a7b5 -->

Save as `menu-experiments/receivers_check.go` and run it. `Area` reads a copy; `Scale` mutates through the pointer the compiler takes for you; `Celsius` shows a method living on a plain number type:

```go
package main

import "fmt"

type Rectangle struct{ Width, Height float64 }

func (r Rectangle) Area() float64 {
	return r.Width * r.Height
}

func (r *Rectangle) Scale(f float64) {
	r.Width *= f
	r.Height *= f
}

type Celsius float64

func (c Celsius) Fahrenheit() Celsius { return c*9/5 + 32 }

func main() {
	r := Rectangle{2, 3}
	fmt.Println("area before:", r.Area())
	r.Scale(2)
	fmt.Println("after Scale(2):", r, "area:", r.Area())
	p := &r
	fmt.Println("through pointer:", p.Area())
	fmt.Println("100C in Fahrenheit:", Celsius(100).Fahrenheit())
	fmt.Println("0C in Fahrenheit:", Celsius(0).Fahrenheit())
}
```

It printed `area before: 6`, then `{4 6} area: 24` after scaling — both fields doubled through the auto-taken pointer — then `24` again through an explicit pointer, and the temperatures $212$ and $32$.

## Worked example 2: interfaces satisfied, values extracted
<!-- bite: b2322113-c208-4fbd-9be9-a162fb88061e -->

Save as `menu-experiments/interfaces_check.go` and run it. Watch the method-set rule fire in the good direction: the `Shape` variable holds a **pointer**, so `Scale` is callable through the interface. Then `io.Copy` moves bytes between two standard types neither of which mentions the other, and the `any` exercises run at the end:

```go
package main

import (
	"bytes"
	"fmt"
	"io"
	"strings"
)

type Shape interface{ Scale(float64) }

type Rectangle struct{ Width, Height float64 }

func (r Rectangle) Area() float64 { return r.Width * r.Height }

func (r *Rectangle) Scale(f float64) {
	r.Width *= f
	r.Height *= f
}

func main() {
	var s Shape = &Rectangle{2, 3}
	s.Scale(3)
	fmt.Println("scaled through interface:", s.(*Rectangle))

	var buf bytes.Buffer
	n, err := io.Copy(&buf, strings.NewReader("jollof"))
	fmt.Println("copied:", n, err, buf.String())

	var x any = "jollof"
	str, ok := x.(string)
	fmt.Println("comma-ok string:", str, ok)
	num, ok := x.(int)
	fmt.Println("comma-ok int:", num, ok)

	switch v := x.(type) {
	case string:
		fmt.Println("type switch: string", v)
	case int:
		fmt.Println("type switch: int", v)
	default:
		fmt.Println("type switch: other")
	}
}
```

The run printed `&{6 9}` for the tripled rectangle reached back out of the interface, `copied: 6 <nil> jollof` for the copy, `jollof true` and `0 false` for the two comma-ok assertions, and `type switch: string jollof`.

## Worked example 3: the consumer declares, a fake satisfies
<!-- bite: 0ee49585-e0e0-4374-a2cb-205df50d60ef -->

Save as `menu-experiments/consumer_check.go` and run it. The interface is declared at the top, in the consuming code; below it, a real menu and a fake menu both satisfy it without either mentioning its name — the fake is a test double with no framework anywhere near it:

```go
package main

import "fmt"

// The consumer declares the interface it needs. The types below never
// mention PriceLookup, and never import this main package.
type PriceLookup interface {
	Price(name string) (int, bool)
}

type Menu struct {
	prices map[string]int
}

func (m Menu) Price(name string) (int, bool) {
	p, ok := m.prices[name]
	return p, ok
}

type fakeMenu struct{}

func (fakeMenu) Price(name string) (int, bool) {
	if name == "jollof" {
		return 3000, true
	}
	return 0, false
}

func quote(lookup PriceLookup, name string) {
	if price, ok := lookup.Price(name); ok {
		fmt.Println(name, price)
	} else {
		fmt.Println(name, "not priced")
	}
}

func main() {
	real := Menu{prices: map[string]int{"jollof": 3000}}
	quote(real, "jollof")
	quote(fakeMenu{}, "jollof")
	quote(fakeMenu{}, "rice")
}
```

It printed `jollof 3000` twice — once through the real menu, once through the fake — and `rice not priced` through the fake. Swap the fake for the real type and `quote` cannot tell the difference, because it never knew either name.

## Seeing the method sets
<!-- bite: d13a5f8b-437b-4592-83d5-f024896c5713 -->

The two method sets from the rule, pictured with the interface they are judged against: `Area` alone on the value, `Area` and `Scale` on the pointer.

![The method sets of Rectangle pictured: the value type carries only the value-receiver method Area, while the pointer type carries Area and also Scale, so an interface asking for Scale accepts a pointer Rectangle and rejects a plain Rectangle value](images/go-method-sets.svg)

## Worked example 4: the nil-interface trap, run
<!-- bite: c3f2db30-8f0e-4f64-b900-2b0b3a3239c1 -->

Save as `menu-experiments/nil_trap_check.go` and run it. The first function returns a typed nil as an error; the second is the fix, taking a `bad` flag so both return shapes print side by side in one run:

```go
package main

import "fmt"

type MyErr struct{}

func (e *MyErr) Error() string { return "boom" }

func doThing() error {
	var p *MyErr = nil
	return p
}

func doThingGood(bad bool) error {
	if bad {
		return &MyErr{}
	}
	return nil
}

func main() {
	err := doThing()
	fmt.Println("err != nil:", err != nil)
	if err != nil {
		fmt.Println("error! prints, and err.Error() =", err.Error())
	}
	fmt.Println("good path err != nil:", doThingGood(false) != nil)
	fmt.Println("bad path err != nil:", doThingGood(true) != nil)
}
```

It printed `err != nil: true` — the trap, firing on a function that was asked to do nothing wrong — then `error! prints, and err.Error() = boom`, because calling a method on the nil pointer through the interface still works here, then `false` for the good path and `true` for the genuinely bad one. Only the middle pair is lying to you, and it is lying with a well-typed face.

## Seeing the nil-interface trap
<!-- bite: 49da1194-8446-4668-8f8c-e0ddfcd62d58 -->

The centrepiece as one picture: the pair packed by returning a declared nil pointer, the check firing on it, and the plain-nil fix beside it.

![The nil interface trap pictured as a type and value pair: returning a declared nil pointer MyErr as an error packs the MyErr type with a nil value so the error check fires and prints boom although nothing failed, while returning a plain nil packs neither half and the check correctly stays quiet](images/go-nil-interface.svg)

## The Go in this lesson
<!-- bite: 396dcf03-21cc-4884-8f2d-57eb5e646b52 -->

1. **Receivers**: `func (r Rectangle) Area()` for a copy, `func (r *Rectangle) Scale()` for the shared original — attached to any named type in your package, structs and plain numbers alike.
2. **Method sets**: `T` carries value-receiver methods only; `*T` carries both. The set, not the type's reputation, decides interface satisfaction.
3. **Implicit satisfaction**: No `implements`, no registration — a matching method list is the entire test, for types written before the interface existed.
4. **Consumer-declared interfaces**: `type UserStore interface` in the service, `*Postgres` in its own package never mentioning it, and `fakeMenu` in a test satisfying the same list.
5. **`io.Reader` and `io.Writer`**: The two one-method interfaces behind `io.Copy`, composing files, connections, bodies, hashes and buffers into single pipelines.
6. **`any` and assertions**: `any` for interface-free values, comma-ok assertions and type switches for getting concrete types back out without panics.
7. **The (type, value) pair**: Why a typed nil returned as an interface is not `nil`, and why returning a plain `nil` always is.

## Common pitfalls and traps
<!-- bite: e53ccff2-cd76-415a-86ff-8abd5a4af11b -->

1. **Mutating through a value receiver.** The method edits its copy and the caller sees nothing change. If it must stick, the receiver is a pointer.
2. **Passing a value where the method set needs a pointer.** `Rectangle does not implement Shape (method Scale has pointer receiver)` — nearly every "doesn't implement" mystery is this. Pass `&Rectangle{}`.
3. **Adding methods to another package's type.** Refused. Wrap it in your own defined type, or embed it.
4. **Copying a struct that holds a mutex.** `go vet` calls it out by name. Pointer receivers and pointer passing keep the lock identity whole.
## Common pitfalls and traps: continued
<!-- bite: 70cbcca0-3fe6-49a3-b951-11193cf77ee1 -->

5. **Declaring the big interface in the implementing package.** Every implementer inherits the whole list, and every change breaks them all. Declare small, in the consumer.
6. **Returning a typed nil as an interface.** The (type, value) pair is non-nil, the caller's check fires, and no error exists. Return a plain `nil`, or a real value.
7. **Unchecked type assertions on untrusted shapes.** `x.(int)` on a string panics. Comma-ok, or a type switch, is the default.
8. **Reaching for `any` where a type parameter belongs.** Since generics, `any` mostly signals the place a type parameter should have been.

## Check your understanding
<!-- bite: 2d313728-42d1-4784-8fac-bd30b57a94ba -->

Try each one before you open the answer.

1. <!-- q: mcq id="8f7a952e" -->
   `Shape` asks for `Scale(float64)`, which `Rectangle` defines on a pointer receiver. `var s Shape = Rectangle{2, 3}` — what happens?

   - [ ] It compiles; the compiler takes the address automatically
   - [x] Compile error: a `Rectangle` value's method set holds only `Area`, not `Scale`
   - [ ] It compiles, but calling `Scale` panics at runtime

   <details><summary>Answer</summary>

   Compile error. The method set of `T` includes only value-receiver methods; the method set of `*T` includes both. An interface value is not addressable, so no automatic `&` rescues the value form — pass `&Rectangle{}`.

   </details>

2. <!-- q: exact id="0bbc86e9" answer="false" -->
   `var x any = "jollof"`, then `_, ok := x.(int)`. Type `ok`.

   <details><summary>Answer</summary>

   `false`. The comma-ok assertion reports the mismatch instead of panicking — the unchecked form `x.(int)` would crash with an interface conversion panic.

   </details>

3. <!-- q: gap id="8d5b2044" answers="consumes|uses" -->
   Go's rule is to define an interface in the package that ___ it, not the package that implements it.

   <details><summary>Answer</summary>

   The consumer. The service declares the small `UserStore` it needs; the persistence package just has a `*Postgres` with a `GetUser` method and never imports the service.

   </details>

4. <!-- q: mcq id="349463b4" -->
   A function returns `error`. Inside, `var p *MyErr = nil` and `return p` on the success path. What does the caller's `err != nil` check do?

   - [ ] Correctly stays quiet, because `p` is nil
   - [x] Fires: the interface pairs the `*MyErr` type with a nil value, and only both halves nil is a nil interface
   - [ ] Panics immediately on the return statement

   <details><summary>Answer</summary>

   It fires. An interface is nil only when both its type and its value halves are nil; a typed nil packs a real type. The fix is to return a plain `nil` on the success path.

   </details>

5. <!-- q: open id="032ec110" -->
   Why does a value-receiver `Discount` method appear to do nothing?

   <details><summary>Answer</summary>

   Model answer: the receiver is a copy of the struct, so `it.PriceCents -= cents` edits the copy and the caller's item keeps its price. A method that must mutate needs a pointer receiver, so the write lands on the caller's value.

   </details>

6. <!-- q: exact id="311ecce0" answer="24" -->
   `r := Rectangle{2, 3}`; `r.Scale(2)`; type `r.Area()`.

   <details><summary>Answer</summary>

   $24$. Scaling doubles both fields — width $4$, height $6$ — and $4 \times 6 = 24$. The multiplied step is shown in worked example 1's trace.

   </details>

## Check your understanding: worked problems
<!-- bite: 72801631-cc3b-4e1f-a112-59b6d7ab8c95 -->

1. <!-- q: exact id="4a8ff1f9" answer="60" -->
   A rectangle is $3$ by $5$. `Scale(2)` is called on a pointer to it. Type the new `Area()`.

   <details><summary>Answer</summary>

   $60$. One operation at a time: width $3 \times 2 = 6$; height $5 \times 2 = 10$; area $6 \times 10 = 60$. The pointer receiver made both writes stick to the caller's rectangle.

   </details>

2. <!-- q: mcq id="2438eff3" -->
   `type Temp float64` has `Fahrenheit()` on a value receiver and `Drift()` on a pointer receiver. An interface asks only for `Fahrenheit()`. Which forms satisfy it?

   - [x] Both `Temp` and `*Temp` — the value method set already holds `Fahrenheit`
   - [ ] Only `*Temp`, because `Drift` exists somewhere on the type
   - [ ] Neither; `Temp` is not a struct

   <details><summary>Answer</summary>

   Both. Satisfaction consults the method set being offered: `Temp` offers `Fahrenheit`, and `*Temp` offers everything `Temp` offers plus the pointer methods. Non-struct named types carry methods exactly like structs in their own package.

   </details>

3. <!-- q: exact id="f4273e63" answer="true" -->
   `func check() error { var p *MyErr = nil; return p }`. The caller writes `check() == nil` and prints the result. Type what prints.

   <details><summary>Answer</summary>

   `false`. The returned interface pairs type `*MyErr` with value `nil`; only a pair with both halves nil equals `nil`, so the equality is false even though nothing failed.

   </details>

4. <!-- q: open id="5a888984" -->
   A report package needs to print anything with a `String() string` method, and nothing else about it. Following this lesson's rule, where does the interface live, which types satisfy it without changes, and why is that the right shape?

   <details><summary>Answer</summary>

   Model answer: in the report package — `type Stringer interface{ String() string }` declared by the consumer, exactly the standard library's own. Every existing type with a `String` method satisfies it untouched, including types written before the report package existed, because satisfaction is implicit. The interface asks only for the one behaviour the report uses, so it stays small and implementers never maintain a declaration they do not need.

   </details>

## Practice — independent task
<!-- bite: 5f692717-10a7-4712-ae1c-a4b41329dbfa -->

In `menu/` and `menu-experiments/`:

1. Add a `String()` method to `Item` in the menu program above (on whichever receiver your method-set reasoning chooses, stated in a comment), then print one item with `fmt.Println(item)` and with `%v` — they should reach the same text, and you should be able to say why.
2. Write `menu-experiments/fake_quote.go`: a `fakeMenu` (your own design) satisfying the menu program's `PriceLookup` above, plus a `quote` that runs against both the fake and the real menu, mirroring worked example 3 with different dishes.
3. In `menu-experiments/`, write `trap_fix.go`: a function returning `error` the typed-nil way, a caller check that fires on the success path, then the corrected function beside it — both run, both printed, no looking back at worked example 4 while you write yours.

**Done when** the printed item uses your `String()` text, the fake and real quotes agree through one function, and `trap_fix.go` shows the check firing once and staying quiet once, on the success path.

## Your project so far
<!-- bite: 8c488387-fd23-483e-bfda-1734102a01a0 -->

```text
menu/
├── go.mod                  ← lesson 01: module menu, written by go mod init
└── main.go                 ← lesson 04: Item and Menu methods, consumer-declared PriceLookup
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
├── receivers_check.go      ← worked example 1: value and pointer receivers, Celsius method
├── interfaces_check.go     ← worked example 2: Shape satisfied by pointer, io.Copy, any assertions
├── consumer_check.go       ← worked example 3: consumer interface, fake menu test double
└── nil_trap_check.go       ← worked example 4: the typed-nil trap and its fix, side by side
```

## Tradeoffs, limits and extensions
<!-- bite: 738037ef-0e89-4502-b291-ada984ead5d5 -->

Implicit satisfaction buys decoupling at a price: nothing declares the relationship, so "does this type satisfy that interface" is answered by the compiler at each use site rather than by a registry you can grep, and the method-set rule makes the answer depend on value versus pointer in ways that surprise exactly once per programmer. Consumer-declared interfaces invert the usual dependency — the user of a behaviour states the smallest list it needs, implementers stay ignorant — which is why hexagonal boundaries and test doubles fall out of the language instead of being imposed on it. The cost is discipline: interfaces must stay small, because every method added to a consumer's list is a method every satisfying type must grow, and the (type, value) pair behind every interface is a permanent reminder that `nil` has two halves and only one spelling is genuinely nil. Concurrency questions — what pointer-receiver mutation means when several goroutines share a value — are deliberately not claimed here; they belong to the concurrency lessons, where the race detector can answer them with evidence instead of folklore.

## Before moving on
<!-- bite: 7702aae9-689a-49f8-bdcf-476d604795e0 -->

Behaviour now lives on the types: items tax and discount themselves, the menu finds its dishes, and the program asks only for the `PriceLookup` list it actually uses — satisfied implicitly, faked freely in tests. One behaviour remains unattached, and it is the one every program here has been circling: what happens when something goes wrong. Go's answer is unfashionable and complete — errors are ordinary values, returned in the second slot you have been typing since [[languages/02-go/02-language-fundamentals|lesson 02]].

**Next:** [[languages/02-go/05-errors|05 — Errors]]. Errors as values, `%w` wrapping, `errors.Is` and `errors.As`, sentinel versus typed errors, and the narrow legitimate use of `panic`.

## Related
<!-- bite: 1d7aafe4-1f22-48e1-a2ae-2e53874f9484 -->
- [[languages/02-go/05-errors|Errors]] — `error` is just an interface
- [[languages/02-go/10-the-standard-library|The Standard Library]] — `io.Reader`/`io.Writer` in practice
- [[backend/04-structuring-a-backend/09-hexagonal-and-clean-architecture-1/index|Hexagonal Architecture]] — what consumer-side interfaces give you for free
- [[languages/01-java/01-language/03-oop|Java: OOP]] — inheritance and explicit `implements`, for contrast
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: 469b3cfe-3da4-4aec-b576-61982c0c35fd -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only, each with `go run <file>.go` and `go vet <file>` clean — `receivers_check.go` (area $6$, scaled $\{4, 6\}$ area $24$, temperatures $212$ and $32$), `interfaces_check.go` (`&{6 9}`, `copied: 6 <nil> jollof`, comma-ok `true` and `false`, the type switch line), `consumer_check.go` (real and fake both quoting jollof through one function), and `nil_trap_check.go` (the trap firing, the fix quiet). The method-set fragment fails to compile with `Rectangle does not implement Shape (method Scale has pointer receiver)`; the unchecked assertion fragment panics with `interface conversion: interface {} is string, not int`; `go vet` on a pass-by-value struct holding a `sync.Mutex` reports `counter contains sync.Mutex` — all three run to capture those messages. The menu program above was run as a module and printed its four lines. Claims about shared mutation from several goroutines at once were not exercised or asserted in any form; the concurrency lessons own that evidence.
- **Level:** Intermediate. **Covers:** receivers and the pointer/value decision, implicit interface satisfaction with consumer-declared interfaces, method sets, `any` and assertions, and the nil-interface trap with its fix. `[reference]` material, run-verified as above; no production Go project stands behind these notes yet.
