---
id: bfdce585-79c5-4dd5-a4f4-e9eb2922b17b
---

# Composite Types

**Composite types hold several values at once in Go: arrays, slices, maps and structs.**

## Before you start
<!-- bite: f260dcd8-53ae-48ea-819f-fb72ebae0fb3 -->

You need the `menu/` program from [[languages/02-go/02-language-fundamentals|02 — Language Fundamentals]]: one count, one price, a bill-splitting function and a deferred closing line. You should be able to declare a struct-free variable, write a `for range` loop, and say what a pointer points at. This lesson replaces the single values in that program with a list of dishes, a price lookup, and a record type for each dish.

After this lesson you will be able to:

1. Say exactly what a slice header holds — pointer, length and capacity — and predict what `append` does in each case.
2. Trace the slice aliasing trap step by step, and defend against it with a three-index slice or an explicit clone.
3. Use maps with the comma-ok lookup, sort their keys when order matters, and say why a nil map reads safely but panics on write.
4. Build structs with named fields and tags, embed one struct in another, and use comparable structs as map keys and the empty struct as a set value.

## What composite types are
<!-- bite: 97ca3b0d-306d-4390-b944-3118f647af9c -->

[[languages/02-go/02-language-fundamentals|Lesson 02]] ended with one portion count and one price: enough to greet, not enough to describe a menu. But what holds a *list* of dishes, each with a name and a price, in Go? Composite types are the answer — the types built to hold several values at once: the **array**, a fixed row of values; the **slice**, Go's everyday list; the **map**, a lookup from keys to values; and the **struct**, a record with named fields. Three of the four earn their keep daily. The fourth, the array, mainly plays a supporting role — this lesson starts there so the slice's shape makes sense.

## Think of it like this
<!-- bite: 9f454849-7d6c-4445-9b5c-6beb922a085a -->

Think of your phone's contact list: a list of contacts, and each contact is a small card holding a name, a number and an email together. You scroll the list, tap a card, or search by name — three different ways of reaching the same stored details.

**Where the analogy stops working.** A contacts app copies a card when you share it, so the copy and the original drift apart safely. A Go slice does the opposite: handing someone a sub-list hands them a second header pointing into the *same* storage, so edits made through one header appear through the other. That single difference is this lesson's centrepiece.

## Where we stopped
<!-- bite: d410a71c-4313-40b4-b484-224fdd7d7a88 -->

`menu/main.go` holds the [[languages/02-go/02-language-fundamentals|lesson 02]] program: portions counted, a bill split by `divide`, the day switched on, a pointer changing the count. `menu-experiments/` holds the five standalone programs from that lesson. This lesson rewrites `main.go` around a list of menu items with a price map beside it, and adds four experiments of its own — slice growth, slice aliasing, map lookup, and structs — each run on its own with `go run <file>.go` from `menu-experiments/`.

## Terms used in this lesson
<!-- bite: 2bae2c01-78f2-493b-8b73-f0d5656707a5 -->

1. **Array**: A fixed-length row of values whose length is part of its type. `[5]int` and `[3]int` are different types, and assigning an array copies it.
2. **Slice**: A header of three fields — a pointer into a backing array, a length, and a capacity — through which a variable number of elements is accessed.
3. **Backing array**: The array a slice header points into. Two slice headers can point into one backing array, which is what makes aliasing possible.
4. **Length and capacity**: `len(s)` is how many elements you can index; `cap(s)` is how many fit from the slice's start before `append` must allocate new storage.
5. **Aliasing**: Two headers sharing one backing array, so a write through one — including an `append` into spare capacity — is visible through the other.
## Terms used in this lesson: continued
<!-- bite: c48df477-03bf-47af-9a54-9edda686d1b9 -->

6. **Map**: A lookup from comparable keys to values. Reading a missing key gives the value type's zero value; the comma-ok form also reports whether the key was present.
7. **Struct**: A record type with named fields. Structs are values: assigning or passing one copies every field.
8. **Tag**: Raw-string metadata written after a struct field, such as `` `json:"name"` ``, read by reflection at runtime by libraries like `encoding/json`.
9. **Embedding**: Placing a struct type inside another without a field name, promoting its fields and methods — composition, not subtyping.

## Arrays are not what you use
<!-- bite: bf474375-4f60-4494-bcad-a25e32810166 -->

```go
var a [5]int          // length is part of the TYPE
b := [3]string{"x", "y", "z"}
c := [...]int{1, 2, 3}  // compiler counts it: [3]int
```

`[5]int` and `[3]int` are **different types**. Arrays are values — assigning one copies it. Because the length is baked into the type, arrays are almost useless for real work, and you'll see them mostly as the backing store for slices or as fixed-size buffers like `[32]byte` for a hash.

## Slices — the important one
<!-- bite: a9db0fd4-a989-4a5c-ac13-16122af3afef -->

A slice is a three-field struct pointing at a backing array:

```text
slice = { pointer → backing array, len, cap }
```

```go
s := []int{1, 2, 3}          // literal
s := make([]int, 5)          // len 5, cap 5, all zeros
s := make([]int, 0, 100)     // len 0, cap 100 — preallocated
var s []int                  // nil slice; len 0, usable with append
```

`len(s)` is how many elements you can index; `cap(s)` is how many fit before reallocation. The header is the whole value: copying a slice copies the three fields, never the elements behind them. Everything surprising in the next four bites falls out of that one sentence.

**Done when** you can look at each declaration above and state its `len` and `cap` before running anything.

## Slices: append and the reallocation rule
<!-- bite: 8f00b78b-ef85-41df-bf5d-b9a9a6f5249a -->

```go
s := make([]int, 0, 2)
s = append(s, 1)      // len 1, cap 2
s = append(s, 2)      // len 2, cap 2
s = append(s, 3)      // cap exceeded → NEW backing array allocated, contents copied
```

**You must assign the result of `append`.** `append(s, x)` without assignment is a bug the compiler won't always catch, because `append` may return a slice with a different pointer.

Preallocate when you know the size — it's the single easiest Go performance win:

```go
out := make([]string, 0, len(in))   // one allocation instead of repeated reallocations
for _, v := range in {
	out = append(out, transform(v))
}
```

Worked example 1 runs the growth trace to five appends and prints `len` and `cap` at every step, including growth from a nil slice and a preallocation to capacity $100$.

**Done when** you can predict, for a slice made with capacity $2$, which append first forces a new backing array.

## Slices: the aliasing trap
<!-- bite: dcdbce83-6c38-4ffc-9754-f93d52216ce7 -->

This is the bug. Slicing does **not** copy — it creates a new slice header pointing into the *same* backing array:

```go
a := []int{1, 2, 3, 4, 5}
b := a[1:3]          // len 2, cap 4 — shares memory with a
b[0] = 99
fmt.Println(a)       // [1 99 3 4 5]  ← a changed
```

After `b[0] = 99` alone, `a` is already `[1 99 3 4 5]` — the write landed in shared storage. Worse follows, because `b` has spare capacity, appending to it **overwrites `a`**:

```go
b = append(b, 100)   // writes into a[3]
fmt.Println(a)       // [1 99 3 100 5]
```

No new array is allocated by that append: capacity $4$ from element $1$ has room, so the write lands in the shared storage at index $3$ of `a`. Worked example 2 runs this complete, then runs both defences against the same trap.

**Done when** you can point at the two headers, say what each of the three fields holds, and predict which elements of `a` each line of the trap changes.

## Slices: the two defences
<!-- bite: cfb28019-fa7e-4872-a667-0b6d7591405e -->

```go
b := a[1:3:3]              // three-index slice: caps it, so append must reallocate
b := slices.Clone(a[1:3])  // explicit copy (Go 1.21+); or copy() manually
```

The three-index form `a[low:high:max]` sets capacity to `max-low`. It looks obscure and it's the correct fix when you hand a sub-slice to code you don't control. `slices.Clone` instead copies the elements into fresh storage, so nothing the clone does can reach `a` at all.

The same trap in reverse: a function taking `[]byte` can mutate the caller's data. If a function shouldn't retain or mutate a slice, say so in its doc comment — Go has no `const` for slice contents.

## Slices: other facts worth keeping
<!-- bite: b0d0fe34-7965-44c8-afd4-85d411e1e55d -->

```go
copy(dst, src)               // copies min(len(dst), len(src)); returns count
s = append(s[:i], s[i+1:]...)   // delete index i (order preserved)
s = slices.Delete(s, i, i+1)    // Go 1.21+, clearer

// A nil slice is fine to append to and ranges over zero times
var s []int
s = append(s, 1)             // works
fmt.Println(s == nil)        // false now
```

Prefer returning a nil slice over an empty one; `len()` treats them identically and it avoids a pointless allocation. Note `encoding/json` marshals a nil slice as `null` and an empty slice as `[]`, which does matter for API responses — worked example 3 prints both on adjacent lines so the difference is observed, not asserted.

## The menu program now reads
<!-- bite: f6f6b67a-770e-4c7c-b6ab-28edbd40d927 -->

Replace `menu/main.go` with the composite version: a slice of item structs, a price map built from it, a comma-ok lookup, sorted names, and an availability set. Run it and `go vet ./...` from inside `menu/`:

```go
package main

import (
	"fmt"
	"slices"
)

type Item struct {
	Name       string
	PriceCents int
}

func main() {
	menu := []Item{
		{Name: "jollof", PriceCents: 3000},
		{Name: "rice", PriceCents: 2500},
		{Name: "beans", PriceCents: 1800},
	}
	prices := make(map[string]int, len(menu))
	available := map[string]struct{}{}
	for _, it := range menu {
		prices[it.Name] = it.PriceCents
		available[it.Name] = struct{}{}
	}
	if price, ok := prices["jollof"]; ok {
		fmt.Println("jollof:", price)
	}
	if _, ok := prices["semo"]; !ok {
		fmt.Println("semo: not on the menu")
	}

	names := make([]string, 0, len(prices))
	for name := range prices {
		names = append(names, name)
	}
	slices.Sort(names)
	fmt.Println("menu in order:", names)
	_, served := available["rice"]
	fmt.Println("rice available:", served)
	fmt.Println("first item:", menu[0])
}
```

**Done when** it prints the jollof price, the missing semo, the sorted names `[beans jollof rice]`, and the first item — five lines, the map-order problem solved by sorting before printing.

## Maps
<!-- bite: b368e140-478a-493f-9b84-e6278aa973b7 -->

```go
m := map[string]int{"a": 1}
m := make(map[string]int)
var m map[string]int         // nil map — reads OK, WRITES PANIC
```

```go
v := m["missing"]        // zero value, no error
v, ok := m["missing"]    // the comma-ok idiom — ok is false if absent
delete(m, "key")
len(m)
```

The comma-ok form is the only way to distinguish "absent" from "present and zero". A nil map is the sharp edge: reading it is fine and returns the zero value, but the first write panics with `assignment to entry in nil map` — run-verified as a crash, with the panic line quoted in worked example 3's trace notes. Always `make` a map you mean to write to.

**Done when** you can write the comma-ok lookup from memory and say what each half tells you.

## Maps: three catches
<!-- bite: 2d040939-21d1-4b9b-830d-4e0ceb63a23e -->

**Iteration order is randomised, deliberately.** Not unspecified — the runtime varies the starting point from iteration to iteration, so you can't accidentally depend on it. To iterate in order, collect and sort the keys:

```go
keys := make([]string, 0, len(m))
for k := range m { keys = append(keys, k) }
slices.Sort(keys)
```

## Maps: concurrent use, and elements you cannot address
<!-- bite: d09ee999-e9d3-43f5-9d1d-22f2485a6cd7 -->

**Maps are not safe for concurrent use.** Concurrent read and write is a programming error the runtime catches rather than corrupting silently. Guarding maps for concurrent access — with a mutex, or `sync.Map` for the specific case of many reads and few writes — belongs to the concurrency lessons → [[languages/02-go/07-concurrency-patterns|Concurrency Patterns]], and is stated here, not exercised, because no goroutine has been introduced yet.

**You cannot take the address of a map element.** `&m["k"]` doesn't compile — run-verified error: `cannot take address of m["jollof"] (map index expression of struct type item)` — and `m["k"].Field = x` fails the same way, because the element isn't addressable. Store pointers (`map[string]*User`) if you need to mutate in place.

Map keys must be comparable: no slices, maps, or functions as keys. A struct of comparable fields works fine, which is a nice way to key on a composite — worked example 4 looks a dish up by a struct key.

## Structs
<!-- bite: 4ee82efb-5197-419b-bb93-826a40aeb84f -->

```go
type User struct {
	ID    int
	Name  string
	Email string
}

u := User{ID: 1, Name: "Kingsley"}   // field names — always use this form
u := User{1, "Kingsley", ""}         // positional — breaks when fields are added
p := &User{ID: 1}                    // pointer to a new struct
```

**Structs are values.** Assigning or passing one copies every field. That's cheap for small structs and not for large ones — pass a pointer when the struct is big or when you need to mutate it. Always use the field-names form: the positional form compiles today and silently reassigns meanings the day someone adds a field in the middle.

## Structs: tags
<!-- bite: a1deab2f-87de-4c5d-8df2-330339b2b1a1 -->

```go
type User struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Email string `json:"email,omitempty"`
	pass  string `json:"-"`
}
```

Struct tags are raw-string metadata read by reflection at runtime. `encoding/json` uses them for field naming; database and validation libraries use their own keys. Same mechanism as Java annotations, but stringly-typed — a typo in a tag is silent, which is the obvious downside. Worked example 4 marshals a tagged struct to JSON and prints it, so the `omitempty` and `-` behaviour is observed.

## Structs: embedding
<!-- bite: 10419c9d-858f-4af4-a512-e0ec3de993d1 -->

```go
type Base struct { ID int; CreatedAt time.Time }

type User struct {
	Base            // embedded — no field name
	Name string
}

u.ID = 1            // promoted from Base
u.Base.ID = 1       // the same field, explicitly
```

Embedding **promotes** the embedded type's fields and methods. This is composition that reads like inheritance — but there is no subtyping: a `User` is not a `Base`, and you cannot pass one where the other is expected. It's the mechanism behind Go's "composition over inheritance" claim, and it works well until two embedded types have a field with the same name, at which point the ambiguity is a compile error you resolve by qualifying.

## Structs: comparable, and the empty struct
<!-- bite: 9b72c4bb-c222-42fd-8a93-d1fc444812e5 -->

Structs are comparable with `==` if all their fields are. That makes them usable as map keys.

`struct{}` — the empty struct — occupies **zero bytes**, which gives the idiomatic set:

```go
set := map[string]struct{}{}
set["a"] = struct{}{}
_, exists := set["a"]
```

`map[string]bool` is more readable and wastes one byte per entry. Use whichever; know why you see the ugly one. The menu program below already uses this set for availability, and worked example 4 runs it beside the struct-key lookup.

## Worked example 1: append growth, measured
<!-- bite: 3cc92e36-da7d-4f5e-9dcd-3b88110ba7e0 -->

Save as `menu-experiments/slice_growth.go` and run it. Every call to `show` prints the header's `len` and `cap` beside the contents, so growth is measured, not guessed:

```go
package main

import "fmt"

func show(label string, s []int) {
	fmt.Printf("%s: len=%d cap=%d contents=%v\n", label, len(s), cap(s), s)
}

func main() {
	s := make([]int, 0, 2)
	show("make cap 2", s)
	s = append(s, 1)
	show("append 1", s)
	s = append(s, 2)
	show("append 2", s)
	s = append(s, 3)
	show("append 3", s)
	s = append(s, 4)
	show("append 4", s)
	s = append(s, 5)
	show("append 5", s)

	pre := make([]int, 0, 100)
	show("preallocated cap 100", pre)
	lit := []int{1, 2, 3}
	show("literal", lit)

	var t []int
	show("nil slice", t)
	t = append(t, 7)
	show("append 7 to nil", t)
	t = append(t, 8)
	show("append 8", t)
	t = append(t, 9)
	show("append 9", t)
	fmt.Println("nil slice still appends, ranges over zero times:", t == nil)
}
```

## Worked example 1: the growth trace
<!-- bite: a0fb822e-122b-4580-bcf6-8e941e0a5566 -->

Trace the cap-2 start one append at a time. Each row shows the header after that one operation; the step where the backing array changes is the third append:

| Step | len | cap | Contents |
|---|---|---|---|
| `make` with cap 2 | 0 | 2 | empty |
| append 1 | 1 | 2 | `[1]` |
| append 2 | 2 | 2 | `[1 2]` |
| append 3 | 3 | 4 | `[1 2 3]` — new backing array, contents copied |
| append 4 | 4 | 4 | `[1 2 3 4]` |
| append 5 | 5 | 8 | `[1 2 3 4 5]` — new backing array again |

The preallocated slice read `len=0 cap=100`; the literal read `len=3 cap=3`; the nil slice read `len=0 cap=0`, then grew `1`, `2`, `4` under the same appends, ending `t == nil` as `false`. **The exact capacities after a reallocation are this run's observed behaviour, not a language promise** — the guarantee is only that `len` grows by the appended count and `cap` is at least `len` afterwards. Depend on the contents; never depend on the exact new capacity.

## Seeing the slice header
<!-- bite: 23a7af1a-132c-44b5-9511-bc56df5c133c -->

The header fields from worked example 2, pictured: one backing array, two headers, the second header's pointer already moved and its capacity running to the end of the first.

![A slice header pictured as pointer length and capacity: slice a has length 5 and capacity 5 over the backing array 1 2 3 4 5, while sub-slice b from index 1 to index 3 has its pointer at the second element with length 2 and capacity 4 running to the end of a](images/go-slice-header.svg)

## Worked example 2: the aliasing trap and both defences
<!-- bite: 5a64b4ed-a346-4648-af70-449308e233f2 -->

Save as `menu-experiments/slice_alias.go` and run it. The trap runs first, then the three-index defence, then the clone defence, then the `copy` and delete facts from the Slices bite:

```go
package main

import (
	"fmt"
	"slices"
)

func main() {
	a := []int{1, 2, 3, 4, 5}
	b := a[1:3]
	fmt.Printf("b: len=%d cap=%d contents=%v\n", len(b), cap(b), b)
	b[0] = 99
	fmt.Println("a after b[0]=99:", a)
	b = append(b, 100)
	fmt.Println("a after append to b:", a)
	fmt.Println("b now:", b)

	c := a[1:3:3]
	fmt.Printf("capped c: len=%d cap=%d contents=%v\n", len(c), cap(c), c)
	c = append(c, 7)
	fmt.Println("a after append to capped c:", a)

	clone := slices.Clone(a[1:3])
	clone[0] = 42
	fmt.Println("a after clone change:", a)
	fmt.Println("clone:", clone)

	src := []int{10, 20, 30}
	dst := make([]int, 2)
	n := copy(dst, src)
	fmt.Println("copy count:", n, "dst:", dst)

	d := []int{1, 2, 3, 4}
	d = slices.Delete(d, 1, 2)
	fmt.Println("after slices.Delete index 1:", d)
}
```

## Worked example 2: the alias trace
<!-- bite: ceece9f7-5b8d-44e1-830e-db785ee36eb8 -->

One operation at a time, with `a` shown after each: `b := a[1:3]` makes a header with `len` $2$, `cap` $4$, contents `[2 3]`, pointing one element in. `b[0] = 99` writes the shared array, so `a` becomes `[1 99 3 4 5]`. `append(b, 100)` fits in `b`'s spare capacity, so it writes the shared array's next slot and `a` becomes `[1 99 3 100 5]`. The capped `c := a[1:3:3]` has `cap` $2$, so appending $7$ allocates fresh storage and `a` is unchanged. The clone change to $42$ likewise never reaches `a`. Then `copy` moved $min(2, 3) = 2$ elements and `slices.Delete` removed index $1$, leaving `[1 3 4]`. The run printed each of those rows exactly as stated.

## Seeing aliasing and growth
<!-- bite: 30596051-faf3-4518-8f2d-fd0097efffe9 -->

Both traces from worked examples 1 and 2 as one picture: the trap writes $99$ and $100$ through the sub-slice into `a`, the three-index slice copies aside instead, and the cap-2 growth runs $2, 2, 4, 4, 8$.

![Slice aliasing and append growth traced together: writing 99 through sub-slice b changes a to 1 99 3 4 5, appending 100 through b writes into a giving 1 99 3 100 5, the three-index slice with capacity 2 copies aside on append, and growth from a capacity 2 start runs through capacities 2, 2, 4, 4 and 8](images/go-slice-alias-growth.svg)

## Worked example 3: maps, comma-ok, and the JSON difference
<!-- bite: abccc574-c73d-49b0-8d48-d467bfe04056 -->

Save as `menu-experiments/maps_check.go` and run it. The JSON lines in the middle are the nil-versus-empty slice fact from the Slices bite, printed beside the map work so both are observed in one run:

```go
package main

import (
	"encoding/json"
	"fmt"
	"slices"
)

func main() {
	m := map[string]int{"jollof": 3000, "rice": 2500}
	fmt.Println("literal:", m["jollof"])
	fmt.Println("missing zero:", m["missing"])
	v, ok := m["missing"]
	fmt.Println("comma-ok missing:", v, ok)
	v, ok = m["rice"]
	fmt.Println("comma-ok rice:", v, ok)
	delete(m, "rice")
	fmt.Println("after delete len:", len(m), "rice ok:", func() bool { _, ok := m["rice"]; return ok }())

	var nilSlice []int
	emptySlice := []int{}
	a, _ := json.Marshal(nilSlice)
	b, _ := json.Marshal(emptySlice)
	fmt.Printf("json nil slice=%s empty slice=%s\n", a, b)

	prices := map[string]int{"jollof": 3000, "beans": 1800, "rice": 2500}
	keys := make([]string, 0, len(prices))
	for k := range prices {
		keys = append(keys, k)
	}
	slices.Sort(keys)
	fmt.Println("sorted keys:", keys)
	fmt.Println("nil map read:", func() int { var nm map[string]int; return nm["x"] }())
}
```

## Worked example 3: the trace
<!-- bite: 085227cb-7b51-4c55-85bb-32e158f09586 -->

One operation at a time: the literal lookup gives `3000`; the missing key gives the zero value `0` with no error; comma-ok separates the two cases (`0 false` for missing, `2500 true` for rice); `delete` drops rice, leaving `len` $1$; the JSON lines print `null` for the nil slice and `[]` for the empty one; the collected keys sort to `[beans jollof rice]`; and a nil map read returns $0$ — the read half of the nil-map rule. The write half was run separately as a crashing fragment: its first panic line is `panic: assignment to entry in nil map`, which is why the lesson's rule is "make maps you mean to write to" rather than a suggestion.

## Worked example 4: structs, tags, embedding and sets
<!-- bite: 2f8ae4a5-c7af-49e1-9bbe-cbf1f3e98c1a -->

Save as `menu-experiments/structs_check.go` and run it. One program carries all four struct facts: named-field construction, promotion through embedding, tagged JSON output, a struct used as a map key, the empty-struct set, and an independent copy:

```go
package main

import (
	"encoding/json"
	"fmt"
	"time"
)

type Base struct {
	ID        int
	CreatedAt time.Time
}

type User struct {
	Base
	Name  string `json:"name"`
	Email string `json:"email,omitempty"`
	pass  string `json:"-"`
}

type dishKey struct {
	name string
	day  string
}

func main() {
	u := User{Base: Base{ID: 1}, Name: "Kingsley"}
	u.ID = 2
	fmt.Println("promoted ID:", u.ID, "same field:", u.Base.ID)
	out, _ := json.Marshal(u)
	fmt.Println("json:", string(out))

	keys := map[dishKey]int{{name: "jollof", day: "sat"}: 30}
	fmt.Println("struct key lookup:", keys[dishKey{name: "jollof", day: "sat"}])

	set := map[string]struct{}{}
	set["jollof"] = struct{}{}
	_, exists := set["jollof"]
	fmt.Println("empty struct set exists:", exists, "len:", len(set))

	a := dishKey{name: "jollof", day: "sat"}
	b := a
	b.day = "sun"
	fmt.Println("struct copy independent:", a, b, a == b)
}
```

## Worked example 4: the trace
<!-- bite: 4612bfe0-2064-4a7b-ab8c-340a8e76aee1 -->

One change at a time: `u.ID = 2` writes the promoted `Base.ID`, and `u.Base.ID` reads the same field back as $2$. The JSON line shows the tags at work — `Name` renames to `"name"`, the empty `Email` is omitted by `omitempty`, the unexported `pass` never appears, and the untagged embedded fields keep their Go names. The struct key `{jollof, sat}` looks up $30$. The set reports `jollof` present. Finally `b := a` copies the struct: changing `b.day` leaves `a` on `sat`, and the two no longer compare equal. The run printed:

```text
promoted ID: 2 same field: 2
json: {"ID":2,"CreatedAt":"0001-01-01T00:00:00Z","name":"Kingsley"}
struct key lookup: 30
empty struct set exists: true len: 1
struct copy independent: {jollof sat} {jollof sun} false
```

## The Go in this lesson
<!-- bite: 6bdad455-420c-4dc7-bb6d-7855f420c154 -->

1. **The slice header**: `{pointer, len, cap}` copied by value, elements never copied — the root of both the speed and the trap.
2. **`append` and preallocation**: Assign the result, always; `make([]T, 0, n)` when the size is known, one allocation instead of repeated growth.
3. **Three-index slices and `slices.Clone`**: `a[low:high:max]` caps what a sub-slice's `append` may touch; `Clone` copies the elements outright.
4. **`copy` and `slices.Delete`**: Element copies bounded by the shorter side, and order-preserving deletion with the slice package.
5. **Maps and comma-ok**: `make` before writing, `v, ok := m[k]` to tell absent from present-and-zero, keys collected and sorted when order matters.
6. **Structs, tags and embedding**: Named-field literals, reflection-read tags with silent typos, promoted fields with no subtyping behind them.
7. **Comparable structs and `struct{}` sets**: Struct keys where every field compares, and the zero-byte set value `map[string]struct{}`.

## Common pitfalls and traps
<!-- bite: 15db58cb-7ebf-4564-bb86-a553e18de448 -->

1. **Treating different-length arrays as the same type.** `[5]int` is not `[3]int`; the length is in the type. That is why slices, not arrays, are the everyday list.
2. **Forgetting to assign `append`'s result.** The returned header may point at new storage. `s = append(s, x)` is not optional punctuation.
3. **Appending to a sub-slice and expecting isolation.** Spare capacity means the append writes through into the parent. Cap with three indexes, or clone.
## Common pitfalls and traps: continued
<!-- bite: f5f395dc-7dc3-469c-95b8-c37bcc360f5a -->

4. **Mutating a caller's slice by accident.** A `[]byte` parameter is a shared header. Document non-mutation; Go has no `const` slice contents.
5. **Writing to a nil map.** Reads return zero; the first write panics. `make` every map you mean to write to.
6. **Printing map iteration order as if it were data.** The runtime varies it deliberately. Collect keys and sort before output depends on them.
7. **Trying `&m["k"]` or `m["k"].Field = x`.** Map elements are not addressable and do not compile. Store pointers when in-place mutation is the point.
8. **Positional struct literals.** They compile today and silently change meaning when a field is added. Named fields, always.
9. **Expecting an embedded `User` to pass as a `Base`.** Embedding promotes fields and methods; it creates no subtyping. Qualify ambiguous promotions explicitly.

## Check your understanding
<!-- bite: cc217a1b-7f65-431b-bc07-26514eec2b4c -->

Try each one before you open the answer.

1. <!-- q: mcq id="3c1d6557" -->
   `a := []int{1, 2, 3, 4, 5}` and `b := a[1:3]`. What are `b`'s length and capacity?

   - [ ] `len` $2$, `cap` $2$ — the sub-slice is a copy
   - [x] `len` $2$, `cap` $4$ — header over the same backing array, pointer moved to index $1$
   - [ ] `len` $3$, `cap` $5$ — the header follows `a`

   <details><summary>Answer</summary>

   `len` $2$ and `cap` $4$: from index $1$ to the end of a capacity-$5$ array is $5 - 1 = 4$ slots the header may extend into — which is exactly the room the aliasing trap abuses.

   </details>

2. <!-- q: exact id="75e6ba12" answer="cap 2" accept="2" -->
   `b := a[1:3:3]` on the same `a`. Type `b`'s capacity, as `cap N` or just the number.

   <details><summary>Answer</summary>

   $2$. The three-index form sets capacity to `max-low` $= 3 - 1 = 2$, so appending to `b` must allocate new storage instead of writing into `a`.

   </details>

3. <!-- q: gap id="23b16cb9" answers="comma-ok" -->
   The lookup form `v, ok := m[k]`, the only way to tell an absent key from a present zero value, is called the ___ idiom.

   <details><summary>Answer</summary>

   The comma-ok idiom. A plain read of a missing key returns the zero value with no complaint; comma-ok adds the presence bit.

   </details>

4. <!-- q: mcq id="df8056f0" -->
   `var m map[string]int` is declared, then `m["jollof"] = 3000`. What happens?

   - [ ] The map is created automatically on first write
   - [x] A panic: `assignment to entry in nil map`
   - [ ] A compile error at the declaration

   <details><summary>Answer</summary>

   Panic at runtime. Reading a nil map returns zero harmlessly — the trap is only on write — so maps you mean to write to are created with `make`.

   </details>

5. <!-- q: open id="adfa3e84" -->
   Why is `map[string]struct{}` a set, and what does `map[string]bool` waste by comparison?

   <details><summary>Answer</summary>

   Model answer: `struct{}` occupies zero bytes, so presence in the map is the whole information — key there or not. `map[string]bool` stores one byte per entry for a boolean nobody reads, which is why the uglier form is idiomatic.

   </details>

6. <!-- q: exact id="2da791b7" answer="false" -->
   After `clone := slices.Clone(a)`, `clone[0] = 99`, and `a` is `[]int{1, 2, 3}` untouched — is `a[0]` still $1$? Type `true` or `false` for the statement "`a[0]` changed".

   <details><summary>Answer</summary>

   `false`. `Clone` copies the elements into fresh storage; the clone's header points at its own array, so writes through it never reach `a`.

   </details>

## Check your understanding: worked problems
<!-- bite: 581364fb-4560-4588-8d63-ab7c07b1245b -->

1. <!-- q: exact id="f889f3f2" answer="5" -->
   `a := []int{10, 20, 30, 40, 50, 60, 70}` (len $7$), then `b := a[2:5]`. Type `cap(b)`.

   <details><summary>Answer</summary>

   $5$. The pointer moved to index $2$, and capacity runs from there to the end of the backing array: $7 - 2 = 5$. Length is $5 - 2 = 3$; capacity is the room beyond it.

   </details>

2. <!-- q: exact id="399bc078" answer="10 99 77 40" accept="10, 99, 77, 40" -->
   `a := []int{10, 20, 30, 40}`; `b := a[0:2]`; `b[1] = 99`; `b = append(b, 77)`. Type the final `a`, space-separated.

   <details><summary>Answer</summary>

   $10, 99, 77, 40$. Trace one change at a time: `b` starts as a header over the same array with len $2$, cap $4$; `b[1] = 99` writes shared storage; the append fits in spare capacity and writes index $2$ of `a$. No reallocation ever happens, because capacity was never exceeded.

   </details>

3. <!-- q: exact id="2008b848" answer="semo" -->
   A prices map holds jollof and rice. A lookup `price, ok := prices["semo"]` runs. Type the key whose presence `ok` reports on.

   <details><summary>Answer</summary>

   `semo` — absent, so `ok` is `false` and `price` is the zero value $0$. The comma-ok form is what separates "not on the menu" from "on the menu, costing nothing".

   </details>

4. <!-- q: open id="f4427b93" -->
   `type Base struct{ ID int }`; `type User struct { Base; Name string }`. `u := User{Name: "Ada"}`; `u.ID = 7`. What does `base := u.Base` hold, and can `u` be passed to a function expecting a `Base`?

   <details><summary>Answer</summary>

   Model answer: `u.Base` is the embedded value with `ID` $7$ — the promotion wrote there, and `u.ID` and `u.Base.ID` are the same field. But `u` cannot be passed where a `Base` is expected: embedding promotes fields and methods, it creates no subtyping, so a `User` is not a `Base` no matter how it looks.

   </details>

## Practice — independent task
<!-- bite: 844322a0-da77-4141-b45d-2d6291273ae0 -->

In `menu/` and `menu-experiments/`:

1. Extend the menu program above: add a third lookup for a dish that is present with a price of $0$ — put it in the map as a deliberate free item — and print it through comma-ok so the output proves present-and-zero is told apart from absent.
2. Write `menu-experiments/alias_predict.go`: build `a := []int{5, 6, 7, 8}`, take `b := a[1:3]`, predict in a comment what `a` holds after `b[0] = 60` and after `b = append(b, 70)`, then print `a` and compare. Then change `b`'s declaration to the three-index form and re-predict the append line before running again.
3. Preallocate the names slice in the menu program above (`make([]string, 0, len(prices))` is already there — check yours matches) and state, in one sentence, how many allocations that saves versus appending from nil.

**Done when** the free item prints through comma-ok as present, both predictions in `alias_predict.go` match the printed `a` on the first version and the capped version, and the allocation sentence is written in your own words beside the code.

## Your project so far
<!-- bite: cc780a0b-20ec-4e06-8859-f5c9c6ac8be8 -->

```text
menu/
├── go.mod                  ← lesson 01: module menu, written by go mod init
└── main.go                 ← lesson 03: []Item slice, price map, sorted names, availability set
menu-experiments/
├── zero_check.go           ← lesson 02 worked example 1: zero values, buffer and mutex
├── string_bytes.go         ← lesson 02 worked example 2: bytes versus runes
├── divide_check.go         ← lesson 02 worked example 3: multiple returns and discard
├── named_return_check.go   ← lesson 02 worked example 4: named return catching a panic
├── defer_check.go          ← lesson 02 worked example 5: LIFO defer trace
├── slice_growth.go         ← worked example 1: append growth measured, len and cap per step
├── slice_alias.go          ← worked example 2: the aliasing trap, three-index slice, clone, copy, delete
├── maps_check.go           ← worked example 3: comma-ok, delete, sorted keys, JSON nil versus empty
└── structs_check.go        ← worked example 4: tags, embedding, struct keys, empty-struct set, copy
```

## Tradeoffs, limits and extensions
<!-- bite: 304e90a1-1b04-437a-b438-42d37ab7e746 -->

A slice is three words of header over shared storage, which is why handing slices around is cheap and why it is dangerous: the same sharing that makes `append` amortised-cheap makes sub-slice writes visible in the parent, and Go's answer is not to forbid the sharing but to give you the three-index cap and `Clone` as explicit, visible defences. Preallocation is the other half of the bargain — capacity is a promise you make once, in `make`, instead of paying reallocations as the slice grows. Maps choose randomised iteration on purpose, so no program can quietly come to depend on an order the runtime never promised; sorting keys at the point of output is the honest cost. Structs copy by value, which is predictable and threadsafe-friendly for small records, and expensive exactly when they stop being small — the pointer is there for that case, and for the map element you need to mutate in place.

## Before moving on
<!-- bite: acfe1f8b-35ec-4483-9fc6-bde3a2f0db92 -->

The containers are in place: a slice whose header you can recite, a growth trace you measured instead of memorised, a map that tells absent from zero, and structs carrying names, tags and promoted fields. Data this well-shaped is asking for behaviour — a dish that can price itself with tax, a menu that can find and discount its own items. Attaching that behaviour to the types is the next lesson, along with the interface idea that decides who must know what.

**Next:** [[languages/02-go/04-methods-and-interfaces|04 — Methods and Interfaces]]. Receivers, implicit satisfaction, consumer-declared interfaces, and the nil-interface trap — the sharpest edge in the language.

## Related
<!-- bite: 503ca62d-781e-4d62-9e8d-df0238d8773e -->
- [[languages/02-go/04-methods-and-interfaces|Methods and Interfaces]] — attaching behaviour to these
- [[languages/02-go/13-performance-and-runtime|Performance and the Runtime]] — why preallocating matters
- [[dsa/02-data-structures/02-dynamic-arrays|Dynamic Arrays]] and [[dsa/02-data-structures/03-hash-maps|Hash Maps]] — what a slice and a map are underneath
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: ebd84912-f757-437c-b86b-55ac0c70bdf4 -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only, each with `go run <file>.go` from the experiments folder and vetted file by file — `slice_growth.go` (cap-2 growth `2, 2, 4, 4, 8`, preallocation at cap $100$, nil growth `1, 2, 4`, all exactly as traced; the exact post-reallocation capacities are that run's observed runtime behaviour and the lesson says depend on contents, not capacities), `slice_alias.go` (a ending `[1 99 3 100 5]`, capped append leaving `a` untouched, clone leaving `a` untouched, `copy` count $2$, delete leaving `[1 3 4]`), `maps_check.go` (comma-ok both ways, JSON `null` versus `[]`, sorted keys `[beans jollof rice]`, nil map read $0$), and `structs_check.go` (promoted ID, the tagged JSON line, struct-key lookup $30$, set presence, independent copy). The nil-map write was run as a crashing fragment and panicked `assignment to entry in nil map`; the map-address fragment fails to compile with the two errors quoted. The menu program above was run as a module and printed its five lines. The concurrent-map rule is stated as the language rule it is, with its demonstration deferred to the concurrency lessons — no goroutine behaviour was exercised here.
- **Level:** Beginner → Intermediate. **Covers:** arrays, slices with their aliasing and growth behaviour, maps with comma-ok and randomised iteration, and structs with tags, embedding, comparability and the empty-struct set. `[reference]` material, run-verified as above; no production Go project stands behind these notes yet.
