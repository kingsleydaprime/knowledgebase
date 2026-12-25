---
id: 2978ddcf-24e5-48b8-a4b7-6d321b344338
---

# Protocols and Generics

**A protocol is a list of abilities a type promises to have, and generics let you write one piece of code that works with many types.**

## Before you start
<!-- bite: ce75ad8a-3833-485e-8500-ec4381020b00 -->

You should already be able to trace a copied struct and a shared class from [[languages/08-swift/02-values-references-and-optionals|02 — Values, References and Optionals]], and say which kind of type a stored closure captures from [[languages/08-swift/03-memory-and-arc|03 — Memory and ARC]]. Comparing with Java interfaces or Rust traits helps, because both are the near neighbours this lesson measures Swift against.

After this lesson you will be able to:

1. Read a protocol as a promise list, and a protocol extension as a free default implementation.
2. Choose `some` for one hidden concrete type and `any` for any conforming type, and say what each one costs.
3. Trace a generic function and a `where`-constrained extension on fresh inputs.
4. Say what an associated type fills in, and what a result builder turns a block into.

SwiftUI and UIKit spellings here stay at the depth the original notes reached: labelled fragments, not a tour of either framework.

## What protocols and generics are
<!-- bite: d22e86de-2e96-486a-8f67-21a396f29b78 -->

But how does behaviour get shared when the types sharing it are copied values with no base class in common? A protocol is a set of requirements a type can satisfy — an interface, with more reach. Generics fill the matching hole on the value side: one piece of code written against a type parameter, specialised where possible instead of boxed. Together they are Swift's answer to inheritance: behaviour composes through promises kept, not through a family tree.

## Think of it like this
<!-- bite: e92c6603-c9ee-4eb7-b273-1f98a1fd4b8f -->

Think of a job description pinned to a board. It lists the duties — greet by name, fetch by ID — but names nobody. Any person who can do the listed duties may take the job, and the description itself hires nobody. A protocol is that pinned list. A generic hole is the blank line on the form labelled "this job, whatever cargo you carry": fill it in once per hire, and the same description works for every parcel.

**Where the analogy stops working.** A pinned list cannot do the duties itself; a protocol *extension* can, supplying a default way to perform them that every hire inherits free. And a form blank is filled by a person, where an associated type is filled by the type that conforms — inferred from what the conformer already returns, as the Repository case below shows.

## Where we stopped
<!-- bite: 7f458c3c-47ee-4779-b9a5-3451251ad6ed -->

The Node count trace from [[languages/08-swift/03-memory-and-arc|lesson 03]] is the thread so far, reached by name; this lesson adds standalone snippets of its own — the Greeter and Person snippet, the `some` and `any` fragments, the Cache and first-match fragments, and the VStack fragment. No cumulative project folder was invented for them. A snippet shown in full is a whole programme; a snippet leaning on types defined elsewhere — a View, a Fetchable, a Repository — is labelled a fragment. Outputs are what each snippet should print or return, modelled in `scripts/diagrams/swift_course.py`; nothing here was run on the authoring machine.

## Terms used in this lesson
<!-- bite: f2cef878-2a1f-4be5-93dc-bff5f09f1bbc -->

1. **Protocol**: A set of requirements — properties and methods — that a type promises to satisfy. Unlike a Java interface, protocols apply to structs and enums too, not just classes.
2. **Conformance**: A type's declared promise to meet a protocol's requirements. One type can conform to many protocols at once.
3. **Protocol extension**: Default implementations written on the protocol itself. Every conformer gets them free, without a base class.
4. **Associated type**: A generic hole inside a protocol, written `associatedtype Item`. Each conformer fills it with one concrete type.

## Terms used in this lesson: hiding and constraining
<!-- bite: adc2365b-1eed-449b-8e23-52c5cdef4408 -->

5. **`some` (opaque return)**: A return that promises one specific concrete type while hiding its name — as in `some View`. Dispatch stays static.
6. **`any` (existential)**: A value of any conforming type, held through a box. It can hold mixed types, and the boxing is the cost.
7. **Generic parameter**: A placeholder type in a declaration, as in `firstMatch<T>(...)`. Swift generics are monomorphised where possible: specialised code per type, with no boxing and no dynamic dispatch.
8. **`where` clause**: A constraint written beside the declaration, as in `Array where Element: Numeric`. It restricts an extension or function to types that satisfy it.

## Protocols
<!-- bite: ae864545-9bde-462b-9d63-c42fae18d9de -->

A protocol is a set of requirements a type can satisfy — an interface, with more reach:

```swift
protocol Identifiable {
    var id: String { get }
}

protocol Fetchable {
    associatedtype Item                        // a generic hole
    func fetch(id: String) async throws -> Item
}
```

**Unlike a Java interface, protocols apply to structs and enums too**, not just classes. That's what makes "protocol-oriented programming" possible — you get polymorphism without giving up value semantics → [[languages/08-swift/02-values-references-and-optionals|value types]].

## Protocol extensions — the distinctive feature
<!-- bite: 1b7b2d9d-64af-4338-8109-ccc750d5bd15 -->

You can provide **default implementations** on the protocol itself:

```swift
protocol Greeter {
    var name: String { get }
    func greet() -> String
}

extension Greeter {
    func greet() -> String { "Hello, \(name)" }   // free for every conformer
}

struct Person: Greeter { let name: String }        // gets greet() automatically
```

## Step 1: run the Greeter snippet
<!-- bite: 996de679-56fd-466a-8b22-e5fa822ceda0 -->

Write the Greeter snippet as a whole programme and predict the printed line before running:

```swift
protocol Greeter {
    var name: String { get }
    func greet() -> String
}

extension Greeter {
    func greet() -> String { "Hello, \(name)" }
}

struct Person: Greeter { let name: String }

print(Person(name: "Ada").greet())
```

**Done when** the programme should print `Hello, Ada` — written-not-run here, so on your machine the line either matches that or it does not, and `Person` itself wrote no `greet` at all.

## Protocol extensions: composition, and the static-dispatch gotcha
<!-- bite: 87e8027c-eda9-4118-b8c9-d5de81707f54 -->

**This is Swift's answer to base classes**, and it's better in one specific way: **a type can conform to many protocols, but inherit from only one class.** So behaviour composes instead of forming a hierarchy.

**The gotcha:** if a method is declared *only* in the extension and not in the protocol, dispatch is **static** — the concrete type's override won't be called through a protocol reference. **Declare a method in the protocol if you want conformers to be able to override it meaningfully.** This trips up people who expect Java's dynamic dispatch.

Modelled plainly: `Person` conforms to the $2$ protocols named in "Terms" — Greeter among them — while inheriting from $1$ class parent at most. The static-dispatch line is a stated rule in the model, not an observed dispatch from this machine.

## `some` and `any` — the distinction to learn
<!-- bite: e693608c-2965-4b75-adcf-6cae6595903f -->

```swift
func makeView() -> some View { Text("hi") }   // ONE specific type, hidden. Fast
func process(_ x: any Fetchable) { }          // ANY type. Existential — boxed, slower
```

| | `some` (opaque) | `any` (existential) |
|---|---|---|
| Type | One concrete type, name hidden | Any conforming type |
| Dispatch | **Static — can be inlined** | Dynamic, through a box |
| Cost | **Zero** | Allocation + indirection |
| Can hold mixed types? | No | Yes |

## `some` and `any`: which to reach for
<!-- bite: baba48e7-bab6-4e41-bf97-a5641c25f833 -->

**Prefer `some`.** It gives you abstraction with no runtime cost, which is why SwiftUI's `body` returns `some View`. Reach for `any` only when you genuinely need a heterogeneous collection.

**Swift 5.6 made `any` explicit** precisely because the cost was invisible before — you'd write `[Fetchable]` and silently get boxing.

Both spellings are labelled fragments at the original notes' depth: `View` and `Fetchable` are types defined elsewhere, so nothing here runs them. The $4$-row table above is stated as cost rules — static and zero-cost against boxed and dynamic — not measurements from this machine.

## Generics
<!-- bite: 7cf64578-c76c-453d-8c5e-a18182da7f3a -->

```swift
func firstMatch<T: Equatable>(_ items: [T], equal to: T) -> T? {
    items.first { $0 == to }
}

struct Cache<Key: Hashable, Value> {
    private var storage: [Key: Value] = [:]
}
```

**Swift generics are monomorphised where possible** — the compiler generates specialised code per type, so there's no boxing and no dynamic dispatch. **Like Rust and C++ templates, not like Java's erasure** → [[languages/03-rust/10-generics-and-trait-bounds|Rust generics]].

## Generics: `where` clauses
<!-- bite: 03e3607c-bcc3-46cf-a8f6-b61168a0f4d8 -->

**`where` clauses** express constraints that don't fit in the angle brackets:

```swift
extension Array where Element: Numeric {
    var total: Element { reduce(0, +) }
}
```

**This pattern — extending a generic type only when its elements satisfy something — is extremely idiomatic Swift**, and it's how the standard library is built.

Modelled by counts: `firstMatch` finds $20$ in a list, finds $8$ in a second list, and returns nil for a missing name; `Cache` holds $2$ modelled entries; the Numeric total of $1, 2, 3$ is $6$. Monomorphisation itself — specialised code, no boxing — is a stated rule here, labelled reference beyond those modelled traces.

## Seeing the protocol and generic shapes
<!-- bite: 2bc8136b-1e81-40a5-8a49-6373a3d24fac -->

One picture for the lesson's shapes: the free default, the two hiding spellings, and the three generic traces, counted:

![Protocol and generic shapes traced and counted: a Greeter extension supplying Hello Ada free for every conformer, a some View return as one hidden concrete type against an any Fetchable boxed as any conforming type, a generic first match finding 20 in a list and nil for a missing Kemi, a Cache with key and value parameters holding two entries, and an Array where Numeric extension totalling 1 2 3 to 6](images/sw-protocol-generic.svg)

## Associated types
<!-- bite: 7825be2d-2440-4528-a13a-820e4ec9e220 -->

The generic hole in a protocol:

```swift
protocol Repository {
    associatedtype Model
    func get(id: String) async throws -> Model
}

struct UserRepo: Repository {
    func get(id: String) async throws -> User { ... }   // Model = User, inferred
}
```

## Associated types: existentials and the fix
<!-- bite: 16cf9194-4b50-40f8-a0c2-65ff92c7757d -->

**This is what makes `Collection` and `Sequence` work.** It also makes protocols with associated types harder to use as existentials — the historic "protocol can only be used as a generic constraint" error. **Swift 5.7's primary associated types (`any Repository<User>`) largely fixed this.**

Modelled once: `UserRepo` fills the hole with `User`, so its modelled fetch returns a `User` named Ada — the hole takes its type from the conformer, not from the call site. The SwiftUI and `async` spellings stay fragments at the originals' depth.

## Result builders
<!-- bite: 6f61936f-b4b1-4714-8b6e-baec70119575 -->

The mechanism behind SwiftUI's syntax:

```swift
VStack {
    Text("a")        // no commas, no return — this is a result builder
    Text("b")
}
```

`@resultBuilder` transforms a block of statements into a single value. **Worth knowing it exists** so SwiftUI stops looking like magic; writing your own is rarely necessary.

Modelled by child count only: the block holds $2$ `Text` children in the model, and the builder turns that block into one value. How SwiftUI itself lays the stack out is a labelled fragment here, not taught at depth — the original notes name the mechanism and stop.

## Key insight
<!-- bite: 036bddd2-904e-4500-bc05-7edfd4ff41ad -->

**Swift replaced inheritance with protocols plus extensions**, which composes rather than forming a hierarchy — and because protocols apply to structs, you get polymorphism without giving up value semantics. **The `some` vs `any` distinction is where the performance lives**: `some` is abstraction the compiler erases entirely, `any` is abstraction you pay for at runtime.

## Worked example 1: the free default, call by call
<!-- bite: d9444781-f2e9-49fb-8c5a-d7c95511d7fd -->

Trace the Step 1 programme, one substitution at a time:

1. `Person(name: "Ada")` — the struct stores only `name`; it conforms to `Greeter` by that one property.
2. `.greet()` — `Person` wrote no `greet`, so the protocol extension's body runs: `"Hello, \(name)"`.
3. The string builds → `Hello, Ada`.

**Answer:** the conformer supplied the data, the protocol supplied the behaviour, and the call site wrote neither twice.

## Worked example 2: `some` against `any` on three jobs
<!-- bite: d8522c75-6dca-4eb6-903f-5159eae457f4 -->

Decide each spelling from the $4$-row table, one line at a time:

1. "Return a view whose concrete type never needs naming." — **`some`.** One concrete type, hidden; static dispatch; zero cost in the table.
2. "Hold a list mixing two different Fetchable conformers." — **`any`.** Mixed types are exactly what the existential row allows, paid for with the box.
3. "Say the return type once and let every caller inline it." — **`some` again.** Static dispatch is the row that carries the performance claim.

**Answer:** one type behind a hidden name is `some`; many types behind one name is `any`, and the bill follows that choice.

## Worked example 3: the generics on fresh inputs
<!-- bite: ca30f512-730f-486b-b09f-8c5a0b63ecbd -->

Run the three generic traces with fresh values:

1. **First match.** `firstMatch([7, 8, 9], equal to: 8)` walks $7$ (no), $8$ (yes) and should return $8$.
2. **Miss.** `firstMatch(["Ada", "Bayo"], equal to: "Kemi")` matches nothing and should return nil — the optional in the return type carrying the miss honestly.
3. **Constrained total.** `Array` of $[1, 2, 3]$ where `Element: Numeric` reduces from $0$: $0 + 1 = 1$, $1 + 2 = 3$, $3 + 3 = 6$.

**Answer:** $8$, nil, and $6$ — each settled by the modelled trace, with monomorphisation past that point labelled reference.

## The Swift in this lesson
<!-- bite: 371ecb63-921d-43d1-a015-769a93475d62 -->

1. **Protocols as promises**: requirements any type — struct, enum or class — can satisfy, so polymorphism keeps value semantics.
2. **Extensions as defaults**: `greet()` free for every conformer; many protocols, one class parent, behaviour composing instead of descending.
3. **Static dispatch trap**: extension-only methods dispatch statically. Declare in the protocol what conformers must be able to override.
4. **`some` against `any`**: one hidden concrete type at zero cost, against any conforming type through a box — prefer `some`.
5. **Generics with constraints**: `T: Equatable`, `Cache<Key: Hashable, Value>`, and `where Element: Numeric` totals — monomorphised where possible, as a stated rule.
6. **Holes and builders**: associated types fill `Repository.Model` per conformer; `@resultBuilder` turns a statement block into one value.

## Common pitfalls and traps
<!-- bite: 215f50c9-4783-4a39-9777-e2aa385f0ba9 -->

1. **Expecting Java-style dynamic dispatch from an extension-only method.** If the method is not declared in the protocol, the concrete type's version is not called through a protocol reference. Declare it in the protocol.
2. **Reaching for `any` by default.** The existential boxes and dispatches dynamically. `some` hides one concrete type at zero cost — reach for `any` only over genuinely mixed collections.
3. **Hiding behind a base class the types do not share.** Structs cannot inherit their way to shared behaviour. Protocols plus extensions are the mechanism, and they keep the copies copying.
4. **Writing a constraint the angle brackets cannot carry, in the wrong place.** `where Element: Numeric` is the spelling for "only when the elements satisfy this". Putting the promise on the unconstrained type asks for behaviour the elements may not have.
5. **Treating the result-builder block as magic.** `@resultBuilder` transforms statements into one value — $2$ `Text` children in the model. Knowing it exists is enough, until you write your own.

## Check your understanding
<!-- bite: 9510a5f1-0447-4af1-89ca-dd011a629c1d -->

Try each one before you open the answer.

1. <!-- q: mcq id="ffa8e90b" -->
   `struct Person: Greeter { let name: String }` writes no `greet()`. Where does `person.greet()` come from?

   - [x] The protocol extension's default implementation, free for every conformer
   - [ ] A base class `Person` inherits it from
   - [ ] The compiler generates it from the property name

   <details><summary>Answer</summary>

   The extension. `Person` supplies only the `name` the protocol requires; the default `greet()` in the extension does the rest.

   </details>

2. <!-- q: exact id="2f3805a9" answer="Hello, Bola" accept="Hello,Bola" -->
   The Greeter default is `"Hello, \(name)"`. What should `Person(name: "Bola").greet()` return?

   <details><summary>Answer</summary>

   `Hello, Bola` — the conformer's name fills the one hole the default leaves.

   </details>

3. <!-- q: gap id="0b4906d2" answers="some" -->
   The opaque return that hides one concrete type at zero cost, as in `some View`, is ___.

   <details><summary>Answer</summary>

   `some`. One specific type, name hidden, static dispatch — the abstraction the compiler erases entirely.

   </details>

4. <!-- q: mcq id="ee4bd021" -->
   A method exists only in a protocol extension, not in the protocol itself. A conformer defines its own version. What happens through a protocol reference?

   - [ ] The conformer's version is called dynamically, Java-style
   - [x] Dispatch is static, so the conformer's override is not called that way
   - [ ] The conformer fails to compile

   <details><summary>Answer</summary>

   Static dispatch. To let conformers override meaningfully, declare the method in the protocol itself.

   </details>

5. <!-- q: open id="bf5003a4" -->
   Why can one Swift type conform to $2$ protocols — or many — while inheriting from only $1$ class?

   <details><summary>Answer</summary>

   Model answer: conformance is a list of promises kept, so nothing stops a type keeping several lists at once. Inheritance is a single chain, so a class has one parent. That is why behaviour composes through protocols instead of descending through a hierarchy.

   </details>

6. <!-- q: exact id="c74b9c41" answer="6" -->
   An `Array` of $[1, 2, 3]$ uses `extension Array where Element: Numeric` with `total` reducing from $0$ by addition. What should `total` be?

   <details><summary>Answer</summary>

   $6$ — $0 + 1 = 1$, $1 + 2 = 3$, $3 + 3 = 6$, modelled in the diagram script.

   </details>

## Check your understanding: worked problems
<!-- bite: b6f12179-354f-4916-805d-2cc3232d8188 -->

1. <!-- q: exact id="d9aee961" answer="8" -->
   `firstMatch` searches $T$ values for equality. What should `firstMatch([7, 8, 9], equal to: 8)` return?

   <details><summary>Answer</summary>

   $8$ — the second element matches, and the generic trace returns it.

   </details>

2. <!-- q: exact id="082461a7" answer="30" -->
   The Numeric total reduces from $0$ by addition. What should the total of $[10, 20]$ be?

   <details><summary>Answer</summary>

   $30$ — $0 + 10 = 10$, then $10 + 20 = 30$.

   </details>

3. <!-- q: exact id="639399dd" answer="nil" -->
   `firstMatch(["Ada", "Bayo"], equal to: "Kemi")` finds no match. What should it return?

   <details><summary>Answer</summary>

   nil — the optional return type carries the miss honestly instead of inventing a value.

   </details>

4. <!-- q: open id="af54655b" -->
   A colleague writes a heterogeneous `[Fetchable]` collection and asks why Swift 5.6 made them spell `any`. Answer in two sentences from the table.

   <details><summary>Answer</summary>

   Model answer: `any` makes the existential explicit — any conforming type through a box, with allocation and dynamic dispatch as the cost — precisely because that cost used to be invisible. Mixed-type storage is the one job that genuinely needs it; everywhere else `some` keeps the abstraction at zero cost.

   </details>

## Practice — independent task
<!-- bite: d5b70995-7247-489a-8c97-be843fa31ea0 -->

1. Add a second Greeter conformer of your own — a struct with only a `name` — and predict its `greet()` line before running.
2. Run the generic traces on your own lists: one hit, one miss, and one Numeric total. Predicting all three on paper first is the exercise.

**Done when** both greetings should print with the name each conformer supplied and nothing written twice, the hit, miss and total match your paper — and you can say, for one return of yours, whether it is `some` or `any` and what that choice costs.

## Tradeoffs, limits and extensions
<!-- bite: 1420a4f2-d823-4f28-8670-3caea9abeeba -->

The replacement of inheritance by protocols plus extensions is the whole bargain: composition over hierarchy, polymorphism that structs can keep without surrendering their copies, and defaults every conformer receives free. Its prices are named honestly: extension-only methods dispatch statically, existentials box and dispatch dynamically, and associated types historically resisted existential use until primary associated types largely fixed it in Swift 5.7. Monomorphisation — specialised code per type, no boxing — is stated here as the lesson's rule and labelled `[reference]` beyond the modelled traces, exactly as the original notes state it against Rust and C++ templates rather than Java erasure. SwiftUI's `body` returning `some View`, result builders under the syntax, and Cocoa-side interop stay at the originals' depth: named mechanisms, labelled fragments, not frameworks taught here.

## Before moving on
<!-- bite: e38c138e-97bb-45b4-8c6d-dc7b00f33804 -->

Promises now compose without a base class, generics carry their constraints where they belong, and `some` against `any` prices every hiding. One modelling job remains in this batch, and it is the one application code reaches for daily: states that are one of a few shapes, each shape carrying different data, with the compiler refusing to let any shape go unhandled. That is next.

**Next:** [[languages/08-swift/05-enums-and-pattern-matching|05 — Enums and Pattern Matching]]. Sum types with associated values, exhaustive `switch`, and pattern matching that extracts one case inline.

## Related
<!-- bite: dd7ba1fb-ae15-4ecb-95cb-b50bbd3f16f9 -->

- [[languages/08-swift/02-values-references-and-optionals|02 — Values, References and Optionals]] — what protocols let you keep
- [[languages/03-rust/09-traits|Rust traits]] — the closest analogue
- [[languages/01-java/index|Java interfaces]] — the contrast
- [[mobile/frameworks/ios/index|SwiftUI]] — result builders in practice

## About this lesson
<!-- bite: 54e350c2-24c7-4f70-b966-e89003f0e420 -->

- **Not run yet:** no Swift compiler exists on the authoring machine (one bounded recheck: `which swift swiftc` found nothing; `/usr/bin/swift*`, `/opt/swift*/usr/bin/swiftc` and `~/.swiftly/bin/swift` do not exist; nothing was installed or downloaded), so the Greeter programme and every generic trace above are what they should print or return, modelled in `scripts/diagrams/swift_course.py` (`Hello, Ada` and `Hello, Bola` from the extension default; `firstMatch` finding $20$ and $8$ and returning nil for `"Kemi"`; the Numeric total of $[1, 2, 3]$ at $6$ and of $[10, 20]$ at $30$; `Cache` holding $2$ modelled entries; the VStack block at $2$ children) — asserted there before drawing, not observed Swift behaviour. Monomorphisation, existential boxing costs, static-versus-dynamic dispatch outcomes and SwiftUI spellings are stated as language rules at the originals' depth, labelled reference beyond the modelled traces. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/08-swift/01-installing-and-setting-up-swift|lesson 01]]–[[languages/08-swift/05-enums-and-pattern-matching|lesson 05]]'s risks, ahead of any SwiftUI check.
- **Level:** Intermediate → Advanced. Part of [[languages/08-swift/index|Swift]]: Swift's abstraction mechanism, and why it's used instead of inheritance. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Swift subject's pre-conversion lesson 04 notes and subject page (reference, Aug 2026).
