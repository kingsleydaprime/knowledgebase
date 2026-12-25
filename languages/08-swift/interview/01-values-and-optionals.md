---
id: 9bf0e073-b7b4-49ba-a550-a94e3d28f844
kind: interview-bank
---

# Swift Interview Questions: Values and Optionals

Swift interviews test the two defining ideas first: what copies and what shares, and how absence is typed. Every Swift fragment below is labelled written-not-run — no `swiftc` exists on the authoring machine, so each programme states what it should print or return, and every count is a modelled count asserted in `scripts/diagrams/swift_course.py`, never an observed runtime result. Reproducing that labelling out loud — *modelled, fragment, reference* — is part of the answer.

## Values and references

### Point copies, Node shares
<!-- q: interview id="d8f10750" level="beginner" hot="2" -->

Trace it for me: a `Point` at $x = 1$ copied then set to $99$, and a `Node` shared then set to $99$. What does each original read?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `Point` is a struct, a value type: assignment copies the value, so at $x = 99$ the copy reads $99$ while the original stays $1$.
- `Node` is a class, a reference type: both names point at one object, so setting $x$ to $99$ through either name makes both read $99$.
- The test is identity versus value: a `Node` added to a set twice is one object; two equal `Point`s are interchangeable values.
- The modelled trace asserts exactly $1$ against $99$ for the copy and $99$ through both names for the shared object; no Swift ran to produce those numbers.
- The same split governs collections: appending $4$ to a copied $[1, 2, 3]$ leaves the original at $3$ items while the copy holds $4$.

```swift
// Fragment — written not run; lines should read as the modelled trace states.
var a = Point(x: 1)
var b = a
b.x = 99            // a.x should still read 1, b.x reads 99
let c = Node()
let d = c
d.x = 99            // c.x should also read 99, one shared object
```

**Follow-up:** If structs copy, why not copy everything every time — is value semantics just copying made respectable?

**Detail worth adding:** Because collections share a buffer until mutation under copy-on-write (next question), and because value types skip reference counting entirely: the modelled ARC counter for a struct stays $0$. The cost question is never "copy or not" in isolation; it is what the model counted, labelled as a model.

**Revise:** [[languages/08-swift/02-values-references-and-optionals|Values, References and Optionals]].

</details>

### Copy-on-write honesty
<!-- q: interview id="e78f760b" level="intermediate" hot="2" -->

Arrays are values, yet passing one around is said to be cheap. Make that precise without claiming a measurement.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Assignment shares the buffer: the model counts $0$ copies to share an array between two names.
- The first mutation with another reference present copies the whole buffer once: the model counts $1$ copy there, then the buffers diverge.
- So a value collection is cheap until mutated, and the mutation cost is a whole-buffer copy, which is why repeated mutate-with-alias shapes toward $O(n^2)$.
- Modelled as arithmetic shape only: copying whole buffers at sizes $1, 2, 3, 4$ sums to $1 + 2 = 3$, $3 + 3 = 6$, $6 + 4 = 10$ modelled copies.
- The fix shape is stated with its model: reserving capacity for $4$ items then appending $4$ needs $0$ modelled reallocations after the reservation.
- Honest labelling: the counter is a Python model of the stated rule, and copy-on-write mechanics beyond that counter stay labelled reference; no buffer was observed copying.

```swift
// Fragment — written not run; the reserveCapacity spelling is lesson 12's.
var result = [Item]()          // Item is defined in lesson 12's trace, not here
result.reserveCapacity(items.count)
```

**Follow-up:** A teammate says "arrays copy on assignment, so passing them is expensive." Where does that go wrong?

**Detail worth adding:** It names the copy at the wrong moment. The modelled rule copies lazily, at the first mutation after sharing, not at assignment — the $0$-then-$1$ counter is the whole distinction, and quoting it as a model is what keeps the answer honest.

**Revise:** [[languages/08-swift/02-values-references-and-optionals|Values, References and Optionals]] and [[languages/08-swift/12-interop-and-performance|Interop and Performance]].

</details>

### Structs versus classes: the decision rule
<!-- q: interview id="803aa365" level="intermediate" hot="2" -->

When do you reach for a struct, and when is a class the right answer anyway?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Default to a struct: value semantics remove aliasing bugs by construction, and copy-on-write keeps large collections cheap until mutated.
- Reach for a class when identity is needed — one object, shared mutable state, things compared by reference rather than by fields.
- Reach for a class when you need reference semantics for lifetime or sharing, such as a delegate target or a graph node other objects must point at.
- Classes then inherit the memory question: reference counting, cycles to break with `weak`, `final` unless subclassing is designed.
- Mark classes `final` unless they are designed for subclassing, so the compiler can devirtualise and inline where it otherwise could not.
- The rule as the course states it: structs over classes unless identity is needed — and identity is a modelled decision here, not a measured one.

**Follow-up:** Your user-profile type is used in exactly one screen. Struct or class, and what would change your mind?

**Detail worth adding:** A struct, in the profile snippet's shape: name only, no identity, no sharing. It becomes a class the day two holders must observe the same mutable instance, or a delegate must point back at it without owning it — the Person and Apartment cycle of [[languages/08-swift/03-memory-and-arc|lesson 03]] is the cautionary shape.

**Revise:** [[languages/08-swift/08-structs-classes-and-initialisation|Structs, Classes and Initialisation]] and [[languages/08-swift/02-values-references-and-optionals|Values, References and Optionals]].

</details>

### `let` on a struct versus `let` on a class
<!-- q: interview id="d437f7b2" level="beginner" hot="1" -->

Both are declared `let`. The struct refuses a property change and the class allows it. Why?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `let` binds the constant itself: for a struct the constant is the value, so its properties are the constant and cannot change.
- For a class the constant is the reference; `let` fixes which object the name points at, not the object's insides.
- The model states it as booleans, not as an observed compiler run: struct mutation through a `let` is modelled disallowed, class mutation through a `let` is modelled allowed.
- So `let node` still permits `node.x = 99` in the fragment's shape, while the same line on a `let` point is the refusal case.
- The practical consequence: `let` on a class type buys stability of identity, never immutability of state — for that you want `let` properties inside the class.

```swift
// Fragment — written not run; the two lines state the modelled rule.
let p = Point(x: 1)   // p.x = 99 should be refused: the value is constant
let n = Node()        // n.x = 99 should be allowed: the reference is constant
```

**Follow-up:** How do you get a genuinely immutable class instance?

**Detail worth adding:** Declare its stored properties `let` inside the class, so no method can set them after initialisation. The outer `let` alone never did that work; it only pinned the reference.

**Revise:** [[languages/08-swift/02-values-references-and-optionals|Values, References and Optionals]].

</details>

## Optionals

### Optionals are a type, not a null
<!-- q: interview id="12d8cf5d" level="beginner" hot="2" -->

There is no `null` in Swift. What replaces it, and how do optional chaining and `??` behave on a missing link?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Absence is typed: `String?` means a `String` or `nil`, and a plain `String` can never hold `nil` — the compiler makes the distinction, so there is no accidental nil.
- Optional chaining short-circuits: a `nil` link propagates `nil` through the rest of the chain without touching further members.
- Modelled: a user whose profile is present yields name length $3$ for `Ada`; a missing profile yields `nil`; a missing user yields `nil` — every missing arm returns the same absence.
- Nil-coalescing `??` supplies its default only on the `nil` arm: `nil ?? "Anonymous"` should give `Anonymous`, and `"Ada" ?? "Anonymous"` should give `Ada`.
- `if let` and `guard` narrow `String?` to `String` on the happy path, modelled as the type state changing after the binding — that narrowing is what later code relies on.

```swift
// Fragment — written not run; should return 3, then nil, then Anonymous.
let count = user?.profile?.name?.count
let label = maybeName ?? "Anonymous"
```

**Follow-up:** Why does the chain keep returning an optional — `Int?` — instead of handing you a plain count?

**Detail worth adding:** Because every link in the chain might be the missing one, and the result type must admit that possibility: the count is present only if the whole chain was. Unwrapping it is a separate, deliberate decision — which is the next question's trap.

**Revise:** [[languages/08-swift/02-values-references-and-optionals|Values, References and Optionals]].

</details>

### Force-unwrap shapes, as rules
<!-- q: interview id="95f89043" level="intermediate" hot="1" -->

When is `!` acceptable, and what does it do wrong?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Force-unwrap asserts the value is present and crashes if it is not: modelled as raising on `nil` and returning the value otherwise, a stated crash shape, not an observed run.
- So placed on data that can be missing, it converts a handled absence into a crash with no recovery path — the exact accidental-nil failure optionals exist to prevent.
- The modelled contrast: force on `"Ada"` returns `"Ada"`; force on `nil` raises — two arms, and only one of them is safe to reach by accident.
- Acceptable shapes are narrow and local: a value the same scope just proved present, with the proof visible on the page.
- The ordinary path is `if let`, `guard`, chaining and `??`, each of which names what absence should do instead of denying it can happen.
- The same honesty applies to `try!` in [[languages/08-swift/06-error-handling|lesson 06]]: a force shape whose error arm is a crash, stated as a rule.

**Follow-up:** A force-unwrap has never crashed in three years of production. Is it now correct?

**Detail worth adding:** No: its correctness depends on the missing arm being unreachable, and three quiet years only show the arm was never taken — the model still counts that arm as a raise. The fix is to make the proof structural with `guard`, so the compiler, not luck, carries the argument.

**Revise:** [[languages/08-swift/02-values-references-and-optionals|Values, References and Optionals]] and [[languages/08-swift/06-error-handling|Error Handling]].

</details>

## Enums and pattern matching

### Associated values carry the payload
<!-- q: interview id="d20cc05b" level="intermediate" hot="1" -->

What does `LoadState.success([...])` hold that four booleans cannot say?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- An enum case can carry associated values: `success` holds the loaded items, modelled as a tagged pair whose payload is a three-item list, `item-a`, `item-b`, `item-c`.
- The payload rides with the case, so "loaded with what" is part of the state itself — no separate array and separate flag that can disagree.
- Pattern matching extracts it: an `if case` with a binding and a non-empty guard returns the three items for a populated success and no value for empty or idle.
- Four booleans would model $2^4 = 16$ shapes, most of them meaningless — loaded and loading at once, failed with items present.
- Modelled counts: one success payload of length $3$, and the extraction returns `nil` on the idle and empty arms; nothing here was run.
- This is the sum-type habit [[languages/08-swift/05-enums-and-pattern-matching|lesson 05]] calls the single biggest quality improvement in application code.

```swift
// Fragment — written not run; the success payload model holds 3 items.
enum LoadState {
    case idle
    case loading
    case success([String])
    case failure(String)
}
```

**Follow-up:** Why not model this as a struct with a state enum inside it plus optional items?

**Detail worth adding:** Because the struct still permits the impossible combinations — state `loading` with items present, state `idle` with a failure message — while the enum's cases make each payload exist only where it belongs. The compiler then checks your handling against exactly the cases that exist.

**Revise:** [[languages/08-swift/05-enums-and-pattern-matching|Enums and Pattern Matching]].

</details>

### Exhaustiveness is a compiler service
<!-- q: interview id="2aa81d82" level="intermediate" hot="2" -->

Why does the compiler reject a `switch` over `LoadState` that forgets `failure`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `LoadState` has exactly $4$ cases — `idle`, `loading`, `success`, `failure` — counted in the model and in the lesson.
- An exhaustive switch handles the full set; the model checks the handled set against the case set and finds them equal only at $4$ of $4$.
- Forgetting one case leaves the handled set unequal to the case set, modelled as a refusal: stated as a compiler rule, not observed from a run here.
- Adding a fifth case later breaks every switch that does not handle it — the refusal is the maintenance feature, not friction.
- Sequences and sets still need care: a switch over an integer range or a `where` clause can be non-exhaustive in shape even when every current value passes.
- The booleans contrast sizes it: $4$ booleans admit $16$ shapes the compiler would happily accept meaningless combinations of.

**Follow-up:** What is the safe way to handle "everything else" without losing the exhaustiveness check?

**Detail worth adding:** A deliberate `default` or discard arm, chosen knowingly — the status-classification discard in the capstone is the shape. It restores compilability while keeping the named cases checked, and the discard becomes a stated decision about unlisted values rather than an accident.

**Revise:** [[languages/08-swift/05-enums-and-pattern-matching|Enums and Pattern Matching]].

</details>

## Protocols and generics

### Protocol extensions give the default once
<!-- q: interview id="cef6e7fb" level="intermediate" hot="1" -->

What does a protocol extension buy `Greeter`, and where does dispatch change underneath it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The extension supplies a default implementation from the protocol's own requirements: `greet` built on `name` alone should return `Hello, Ada` for Ada and `Hello, Bola` for Bola.
- Every conformer gets it free; a conformer may override, and the extension needs no base class to hang from.
- One type may conform to many protocols, modelled as $2$ conformances for `Greeter` and `Identifiable`, while a class still has at most $1$ parent — inheritance is the scarce slot, conformance is not.
- Extension-only methods dispatch statically through the concrete type, a stated rule in the model: calling through a protocol-shaped value does not route the way a requirement does.
- Modelled strings, not a run: the two greetings are asserted in Python, and the Swift spelling stays a labelled fragment.

```swift
// Fragment — written not run; should greet each conformer by name.
protocol Greeter { var name: String { get } }
extension Greeter {
    func greet() -> String { "Hello, \(name)" }
}
```

**Follow-up:** When does the extension's version stop being the one that runs?

**Detail worth adding:** When the method is a protocol requirement with a witness, dispatch follows the conformer; when it exists only in the extension, the concrete type's own method wins through static dispatch. Naming that split is what separates inheritance-thinking from protocol-thinking in the room.

**Revise:** [[languages/08-swift/04-protocols-and-generics|Protocols and Generics]].

</details>

### `some` versus `any`
<!-- q: interview id="432358c4" level="advanced" hot="2" -->

`some View` and `any Fetchable` look like the same idea written two ways. What differs, and what does it cost?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `some` is opaque: one hidden concrete type, statically dispatched, zero-cost in the lesson's table — the compiler settles the target while it still knows the type.
- `any` erases the concrete type into an existential: any conforming type may arrive, and large values are boxed to fit.
- The boxing rule is stated with its threshold: a box is allocated only for values larger than $3$ words — $2$ words sits inline in the model, exactly $3$ is not larger so still inline, $4$ words is boxed.
- Counted over three modelled elements of the large kind: an `[any Shape]` collection holds $3$ boxes, where a concrete `[Circle]` collection holds $0$, contiguous with no indirection.
- Swift $5.6$ made `any` explicit for exactly this reason: the box used to be invisible unless you knew to look.
- Honest labelling: dispatch and boxing behaviour beyond the modelled counts is stated rule and labelled reference — no compiler ran here to observe either.

**Follow-up:** Your `[any]` collection of ten thousand elements is slow. Which model number do you reach for first?

**Detail worth adding:** The box count, before any timing: each element over $3$ words pays a box the concrete array does not, and the lesson's $3$-against-$0$ shape scales linearly. Timing comes from profiling a release build on your target; the box count is the structural fact you can state without one.

**Revise:** [[languages/08-swift/04-protocols-and-generics|Protocols and Generics]] and [[languages/08-swift/12-interop-and-performance|Interop and Performance]].

</details>

### Generics at batch-1 depth
<!-- q: interview id="0386b265" level="intermediate" hot="1" -->

What does a generic `firstMatch` give you that a concrete `[Int]` version does not, using only the course's modelled cases?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- One implementation over any element type with an identity question to answer: modelled over `[10, 20, 30]` it should find $20$, and over `[7, 8, 9]` it should find $8$.
- A miss is an absence, typed: searching `["Ada", "Bayo"]` for `Kemi` returns `nil`, an optional result rather than a sentinel or a crash.
- A generic `Cache<Key, Value>` modelled as a dictionary holds $2$ entries in the trace, with the key and value roles named by the parameters themselves.
- A `where` constraint narrows what the body may assume: a `Numeric` total over `[1, 2, 3]` sums to $6$, and over `[10, 20]` to $30$, additions the model asserts.
- Associated types pin the model per conformer: `UserRepo`'s model is `User`, fetched as the pair `("User", "Ada")` in the model.
- All of this is modelled logic in Python beside labelled Swift fragments: generic dispatch and monomorphisation beyond these traces stay labelled reference, and no programme was run.

```swift
// Fragment — written not run; should find 20 and return nil for Kemi.
func firstMatch<T: Equatable>(_ items: [T], _ target: T) -> T? {
    items.first { $0 == target }
}
```

**Follow-up:** Why return `T?` rather than throwing when the target is missing?

**Detail worth adding:** Because a miss is an expected answer to the question "is it in there", not a failure of the programme — the optional result makes the caller handle absence in the type, exactly as optionals are meant to be handled. Throwing is [[languages/08-swift/06-error-handling|lesson 06]]'s tool for failures, not for lookups.

**Revise:** [[languages/08-swift/04-protocols-and-generics|Protocols and Generics]].

</details>

## Related
<!-- bite: 0306fdf4-8dec-4f73-95f8-9fdf1a73bd83 -->
- [[languages/08-swift/index|the Swift course]]
- [[languages/08-swift/interview/02-memory-protocols-and-errors|memory, protocols and errors]] — the next round
- [[languages/09-kotlin/02-null-safety|Kotlin null safety]] — the same absence question in a neighbouring language
- [[INTERVIEW|Interview Prep Index]]

*Source: [reference] — assembled Dec 2026; every count modelled in the course's diagram script, no Swift run on the authoring machine.*
