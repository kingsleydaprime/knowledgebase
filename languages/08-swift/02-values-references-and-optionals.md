---
id: 93a54ebd-8dcf-4026-8607-23483817d97a
---

# Values, References and Optionals

**A value type is copied when you pass it around, a reference type is shared, and an optional is Swift's way of saying a value might be missing.**

## Before you start
<!-- bite: da93cd8a-2003-4425-847d-544774f97274 -->

You should already be able to read the profile snippet from [[languages/08-swift/01-installing-and-setting-up-swift|01 — Installing and Setting Up Swift]], and say what `let`, a struct and a printed line do there. Comparing with Java, Kotlin or Python helps, because the habit this lesson replaces — every collection silently shared, every reference silently possibly missing — is the one to unlearn.

After this lesson you will be able to:

1. Predict, for a struct copy and for a class share, what a later mutation does to the other name.
2. Say what `let` freezes on a struct and on a class, and why the two differ.
3. Trace an optional through chaining and a nil-coalescing default, one step at a time.
4. Say why forced unwrapping needs justification every time it appears.

Prediction comes before every reveal: write the line you expect first, then compare it with the modelled trace.

## What values, references and optionals are
<!-- bite: 74dceae6-093a-469f-bfc4-eb601914f3f5 -->

But what actually happens to data when a name is handed to another piece of code? In most languages the answer is quiet sharing: the other side edits your array while you iterate it, and a missing value rides along unmarked until something dereferences it. Swift makes both questions explicit in the type. A value type copies, so editing the copy cannot touch the original. A possibly missing value wears its question mark in its type, so no use is legal until the missing case is handled. Those two answers shape almost every line of Swift you will write, and this lesson traces both.

## Think of it like this
<!-- bite: 32805c03-4c82-4995-ba76-09c966e90cca -->

Think of a paper recipe card and a shared whiteboard. Hand someone a photocopy of the card and they can cross out every line they like — your card at home is untouched. Write on the whiteboard and everyone in the room sees the same edit at once. Swift's structs are the photocopied card: passing one around copies it. Its classes are the whiteboard: passing one around shares the single board. And an optional is a form box marked may-leave-blank: an empty box is allowed, but nobody may pretend the empty box contains writing.

**Where the analogy stops working.** A photocopy costs a page every time, and a whiteboard is one board per room. Swift copies are cheaper than the analogy suggests — copy-on-write shares the buffer until a mutation actually needs its own — and a class can be shared by any number of names at once, not just one room. The missing-value half is checked on every path by the compiler, not once by a clerk, which is [[languages/09-kotlin/02-null-safety|the same discipline Kotlin reached independently]].

## Where we stopped
<!-- bite: 395935e5-8ef1-482c-a2eb-2f6f6a592d24 -->

`swift-course/` holds [[languages/08-swift/01-installing-and-setting-up-swift|lesson 01]]'s `profile.swift` and the `menu` package. This lesson's snippets are new files saved beside them and run with `swift <file>.swift`. This lesson adds standalone snippets of its own — the Point and Node snippets, the list snippet, and the name and user snippets for optionals — each either a whole programme or labelled a fragment where it leans on types defined elsewhere. Outputs are what each snippet should print or return, modelled in `scripts/diagrams/swift_course.py`; nothing here was run on the authoring machine.

## Terms used in this lesson
<!-- bite: faceaa12-3ff6-4113-8451-afc3b4ec3acb -->

1. **Value type**: A type, usually a struct, whose values are copied when assigned or passed. Editing the copy never edits the original.
2. **Reference type**: A type, usually a class, whose values are shared when assigned or passed. Editing through one name is editing through every name.
3. **`struct`**: Swift's value-type declaration. The standard library's everyday containers — `Array`, `Dictionary`, `Set` and `String` — are all structs.
4. **`class`**: Swift's reference-type declaration, with identity and inheritance. It is the deliberate choice, used when sharing is really meant.

## Terms used in this lesson: absence
<!-- bite: 53ec314f-eae7-4340-99e4-6ff0431f2346 -->

5. **Optional**: A type written with a question mark, like `String?`, whose values may be absent. Absence is written `nil`, and `String?` is a genuinely different type from `String`.
6. **Copy-on-write**: The lazy copying that makes value copies affordable. The copy shares storage at first, and the actual duplication happens only when one side is mutated.
7. **`let` and `var`**: `let` declares a constant and `var` a variable. On a struct `let` freezes the whole value; on a class it freezes only the reference.
8. **Force unwrap `!`**: The operator that says "I guarantee this isn't nil" and crashes the app if the guarantee is wrong. Deliberately noisy, because every use is a claim.

## Value types vs reference types
<!-- bite: 4bcaa5d8-7339-408e-834b-4dc71af98cf0 -->

```swift
struct Point { var x: Int }          // VALUE type — copied
class  Node  { var x: Int = 0 }      // REFERENCE type — shared
```

```swift
var a = Point(x: 1)
var b = a          // a COPY
b.x = 99
print(a.x)         // 1  ← unchanged

let c = Node()
let d = c          // the SAME object
d.x = 99
print(c.x)         // 99 ← changed
```

## Step 1: predict the copy and the share
<!-- bite: 438ee5a2-8859-4714-aa1a-4613a181f83b -->

Write the Point and Node snippet as a whole programme and predict both printed numbers before running:

```swift
struct Point { var x: Int }
class Node { var x: Int = 0 }

var a = Point(x: 1)
var b = a
b.x = 99
print(a.x)

let c = Node()
let d = c
d.x = 99
print(c.x)
```

**Done when** your prediction reads $1$ then $99$ — the struct's original untouched by its copy's edit, the class's edit visible through both names — and the programme should print exactly those two lines.

## Value types: the list that surprises
<!-- bite: 668b477f-f8b6-40af-a7c3-38fe17a00d69 -->

**Swift's default is `struct`, and that's the significant choice.** Most languages default to reference semantics; Swift pushes you toward values, and the whole standard library follows — **`Array`, `Dictionary`, `Set` and `String` are all structs.**

```swift
var list1 = [1, 2, 3]
var list2 = list1     // a copy, conceptually
list2.append(4)
print(list1)          // [1, 2, 3]  ← unchanged. Surprises Java and Python developers
```

**Why this matters:** value semantics eliminate a whole class of bugs — nobody else can mutate your array while you're iterating it, and there's no aliasing to reason about. **This is one of the strongest reasons to like Swift.**

## Value types: copy-on-write, honestly labelled
<!-- bite: 84c9af75-3c6f-4de6-9481-ca21783f1801 -->

**Copy-on-write** makes it affordable: the copy is lazy, and the actual duplication happens only when one side is mutated. **So passing a large array is cheap** — you don't need to avoid it for performance.

Modelled honestly, that sentence is a counter: assignment shares the buffer in the model ($0$ copies), the first mutation copies it once ($1$ copy), and the modelled list then holds $4$ items while the original keeps $3$. The counter is asserted in the diagram script. What real Swift storage does beyond that counter — which buffer, which moment — is labelled reference in this lesson, not an observation from this machine.

**When to use a class:** you need identity (this *specific* object), you need inheritance, you're interoperating with Objective-C, or the thing genuinely is shared mutable state (a view model, a cache). **Otherwise use a struct.**

## Seeing the copy and the share
<!-- bite: d4cea6ba-0866-4009-aae4-d00113026e77 -->

The copy-versus-share picture for both snippets, with the modelled copy-on-write counter and the optional that follows:

![Value copying against reference sharing traced: a Point copy set to x 99 leaves the original at x 1, a shared Node reads 99 through both names, a list copy appended to four items leaves the original at three items, copy-on-write modelled as zero copies to share and one copy to mutate, and a String optional that is nil or Ada with length three when present](images/sw-value-copy.svg)

## `let` and `var`, and the mutation rule
<!-- bite: befe695a-ef1c-4eb4-93bb-d206acc0214e -->

```swift
let x = 5           // constant
var y = 5           // variable

let p = Point(x: 1)
p.x = 2             // ❌ COMPILE ERROR — the struct is a value, and it's constant

let n = Node()
n.x = 2             // ✅ fine — the reference is constant, the object isn't
```

**`let` on a struct makes the whole value immutable; `let` on a class makes only the reference immutable.** That difference catches everyone once.

**Prefer `let`.** The compiler warns when a `var` is never mutated, and the ecosystem treats mutability as something to justify.

The two lines above are stated as compiler rules: the struct line is refused, the class line is allowed, and the modelled trace beside them records exactly those two booleans. What your compiler prints when you write them is your machine's record to make, not one claimed here.

## Optionals — the other defining idea
<!-- bite: cbbc3aba-c892-4d9e-a8c5-718463a8eee9 -->

**There is no `null`.** A value that might be absent has a *different type*:

```swift
var name: String  = "Ada"     // ALWAYS a String
var maybe: String? = nil      // String? — a String, or nothing
```

`String?` is genuinely a distinct type. **You cannot use it as a `String` without handling the nil case**, and the compiler enforces that. This eliminates null-pointer exceptions as a category.

This is the same design as [[languages/09-kotlin/02-null-safety|Kotlin's null safety]], arrived at independently, and it is now the consensus design for new languages. The shapes differ — Swift guards where Kotlin smart-casts — but the rule is one rule: declare the missing case in the type, and every use must answer for it.

## Optionals: if let and guard let
<!-- bite: 047267ca-556f-49a7-81b8-71d8324d8520 -->

**Unwrapping, in order of preference:**

```swift
// 1. if let / guard let — the normal way
if let name { print(name.count) }              // shorthand, Swift 5.7+

guard let name else { return }                 // early exit; `name` is non-optional after
print(name.count)
```

**`guard let` is the idiomatic Swift shape.** It handles the failure case first and leaves the happy path unindented, which is why Swift code has notably less nesting than equivalent code elsewhere.

Modelled as type states: `String?` before the guard, `String` after it on the happy path — the same narrowing idea Kotlin's smart casts use, spelled as an explicit unwrapping here.

## Optionals: chaining and nil-coalescing
<!-- bite: 0e9a405c-ee70-4a92-982d-31b04e8a7a28 -->

```swift
// 2. Optional chaining — nil propagates
let n = user?.profile?.name?.count             // Int?

// 3. Nil-coalescing — supply a default
let display = name ?? "Anonymous"
```

A nil link short-circuits the rest of a chain: with no profile, the name count is nil, and no member is touched. The result type stays optional, so the next use still has to decide what nil means. Nil-coalescing decides on the same line: the default is taken only where the left side is nil.

## Step 2: run the name snippet through the toolkit
<!-- bite: 174b61fd-f3d0-46f7-9bfe-b6197742ff5a -->

Write the name snippet as a whole programme and predict all three lines before running:

```swift
var name: String = "Ada"
var maybe: String? = nil

print(maybe?.count ?? 0)
print(name.count)
print(maybe ?? "Anonymous")
```

**Done when** your prediction reads $0$, then $3$, then `Anonymous` — nil passing safely through the chain into its default, the present name giving its count, and coalescing supplying the fallback only on the nil arm — and the programme should print exactly those three lines.

## Force unwrapping
<!-- bite: ca9fa7d9-2941-4045-836f-c2f07f4e8ee9 -->

```swift
// 4. Force unwrap — CRASHES if nil
let n2 = name!                                 // ← justify every use
```

`!` says "I guarantee this isn't nil." **If you're wrong, the app crashes.**

**Legitimate uses:** a resource you ship in the bundle, a value you just assigned, `@IBOutlet`s. **Everything else is a crash waiting for a user.**

## Force unwrapping: the worst offenders
<!-- bite: 9bcb99c5-274a-40f3-af4c-76058fbbe034 -->

**The worst offender is `try!` and implicitly unwrapped optionals (`String!`)** — they push the failure further from its cause. **A crash on force-unwrap is genuinely better than a silent wrong value**, which is the design intent — but a `guard` with a real error path is better than both.

Modelled as the stated rule: forcing `"Ada"` returns `"Ada"`; forcing nil raises in the model — the crash outcome the lesson names, labelled a stated outcome and not an observed crash from this machine.

## Key insight
<!-- bite: 5568a43b-db59-4073-aa43-cad75e047fba -->

**Value semantics and optionals are the same idea applied twice: make the dangerous thing impossible to do accidentally.** Structs remove aliasing bugs by copying; optionals remove null-pointer bugs by making absence a type. In both cases the escape hatch exists (`class`, `!`) and is deliberately noisy — **you can do the unsafe thing, but never by accident.**

## Worked example 1: the Point copy, step by step
<!-- bite: 7dcfd346-4693-4b62-9f10-2985d758dc1e -->

Modelled copies for the Point trace, one operation per line:

1. **Start.** `a` is a Point with $x = 1$.
2. **Copy.** `var b = a` — `b` is its own Point, also at $1$.
3. **Mutate the copy.** `b.x = 99` — only `b` changes.
4. **Read back.** `a.x` is still $1$, because the two names hold two values.

**Answer:** $1$ for the original, $99$ for the copy — the edit travelled nowhere.

## Worked example 2: `let` on a struct against `let` on a class
<!-- bite: 3a6976c6-debd-4277-b9c9-ae3825bdea84 -->

Read the two mutation lines as compiler rules, traced separately:

1. **`let p = Point(x: 1)`, then `p.x = 2`.** The state is the whole value constant, so the assignment is refused as a stated compile error.
2. **`let n = Node()`, then `n.x = 2`.** The state is the reference constant and the object mutable, so the assignment stands and the shared object now reads $2$.
3. **The contrast in one line.** Same word `let`, two different things frozen — which is why the declaration alone never tells you whether mutation is allowed.

**Answer:** the struct refuses, the class allows, and the reason is value against reference.

## Worked example 3: the toolkit on a missing value
<!-- bite: 99785c98-282f-4ba4-b1e5-1f220cc1026b -->

Run `maybe = nil` through each tool, one operation per line:

1. **Chaining.** `maybe?.count` — the receiver is nil, so the chain returns nil. Nothing is touched.
2. **Nil-coalescing.** `maybe?.count ?? 0` — the left side is nil, so the right side supplies $0$.
3. **Coalescing a name.** `maybe ?? "Anonymous"` — the fallback stands in only on the nil arm.
4. **Force unwrap.** `maybe!` — the assertion claims non-nil, the claim is false, and the stated outcome is a crash.
5. **`guard let`.** The guard exits on the nil arm; on the happy path the name is a plain `String` with count $3$ for `"Ada"`.

**Answer:** nil passed quietly through steps 1–3, exited cleanly in step 5, and stopped loudly only where the code claimed otherwise.

## The Swift in this lesson
<!-- bite: 92bbe5d2-5ecc-4b7b-bbdf-f9a741c7a65b -->

1. **Value copies**: `var b = a` on a Point gives `b` its own value; `b.x = 99` leaves `a.x` at $1$.
2. **Reference shares**: `let d = c` on a Node gives both names the same object; `d.x = 99` reads $99$ through `c`.
3. **Copy-on-write**: assignment shares storage in the model ($0$ copies), first mutation copies once ($1$) — real storage mechanics are labelled reference.
4. **`let` freezes differently**: the whole struct value, or only the class reference — the mutation rule follows from which one you declared.
5. **Optionals as types**: `String?` may be nil; chaining propagates nil, `??` supplies a default, `guard let` narrows on the happy path.
6. **Force unwrap as a claim**: `!` crashes if wrong, so it belongs on values shipped in the bundle or just assigned — never as silence.

## Common pitfalls and traps
<!-- bite: 4f73ecff-40c1-4818-a31d-d0c0a1b333a0 -->

1. **Expecting a struct copy to share.** `var b = a` then `b.x = 99` leaves `a` at its old value. If you wanted one shared object, you wanted a class — say so in the declaration.
2. **Expecting `let` to freeze a class.** `let n = Node()` freezes the reference, not the object: `n.x = 2` still edits the shared thing. Read `let` by the kind of type it sits on.
3. **Sprinkling `!` to make the compiler stop talking.** Every force unwrap is an unjustified claim until proved otherwise. Prefer chaining, `??`, or a `guard` with a real exit.
4. **Using a `String?` as a `String`.** They are different types. Handle the nil case first; the count, the display and the chain all stay honest afterwards.
5. **Paying copy-on-write prices in your head.** Passing a large array is cheap until mutated, by the labelled rule above. Avoiding copies out of fear solves a cost the model does not charge.

## Check your understanding
<!-- bite: 536466fa-0fc4-4b9b-bf3e-e7ce7a537d33 -->

Try each one before you open the answer.

1. <!-- q: mcq id="82595cc4" -->
   `var a = Point(x: 1)`, `var b = a`, then `b.x = 99`. What does `a.x` hold?

   - [x] $1$ — the copy is a separate value, unchanged by the edit
   - [ ] $99$ — both names share one Point
   - [ ] A compile error, because `a` was never mutated directly

   <details><summary>Answer</summary>

   $1$. A struct assignment copies, so `b.x = 99` edits only the copy — the whole point of value semantics.

   </details>

2. <!-- q: exact id="edb8cf38" answer="99" -->
   `let c = Node()`, `let d = c`, then `d.x = 99`. What should `c.x` read?

   <details><summary>Answer</summary>

   $99$ — both names hold the same class object, so the edit through `d` is visible through `c`.

   </details>

3. <!-- q: gap id="582dfa79" answers="nil-coalescing" accept="nilcoalescing" -->
   The ___ operator supplies a default when the left side is nil: `name ?? "Anonymous"`.

   <details><summary>Answer</summary>

   Nil-coalescing (`??`). It decides on the same line as the missing value, taking the right side only on the nil arm.

   </details>

4. <!-- q: mcq id="8f981f25" -->
   Why is `let p = Point(x: 1)` followed by `p.x = 2` refused, while the same two lines on a `Node` are fine?

   - [ ] Structs cannot be declared with `let` at all
   - [x] `let` on a struct freezes the whole value; `let` on a class freezes only the reference
   - [ ] Classes ignore `let` entirely

   <details><summary>Answer</summary>

   The struct line makes the value itself constant, so mutating it is a compile error. The class line makes only the name constant, and the shared object stays mutable.

   </details>

5. <!-- q: open id="83ea7ae7" -->
   Why is a forced unwrap `name!` supposed to need justification, when chaining `name?.count` does not?

   <details><summary>Answer</summary>

   Model answer: `!` claims the value cannot be nil and crashes the app if the claim is wrong, so every use is a promise somebody must keep — a value just assigned, a resource shipped in the bundle. Chaining makes no claim: nil propagates quietly and the next use still decides what nil means.

   </details>

6. <!-- q: exact id="caa90b4e" answer="4" -->
   `var present: String? = "Kemi"`. What should `present?.count` return, in the modelled trace?

   <details><summary>Answer</summary>

   $4$ — a four-letter name through the chain, modelled length for `"Kemi"`.

   </details>

## Check your understanding: worked problems
<!-- bite: a73410b0-0727-48bd-9e2a-924754f3242d -->

1. <!-- q: exact id="62f345bd" answer="3" -->
   `var list1 = [1, 2, 3]`, `var list2 = list1`, then `list2.append(4)`. How many items should `list1` hold?

   <details><summary>Answer</summary>

   $3$ items — the copy took the append, and the original keeps its three.

   </details>

2. <!-- q: exact id="9b236e98" answer="Anonymous" accept="anonymous" -->
   `var maybe: String? = nil`. What should `maybe ?? "Anonymous"` return?

   <details><summary>Answer</summary>

   `Anonymous` — the left side is nil, so nil-coalescing takes the right side.

   </details>

3. <!-- q: exact id="765839de" answer="nil" -->
   `user?.profile?.name?.count` where `user` is present but `user.profile` is nil. What should the expression return?

   <details><summary>Answer</summary>

   nil — the chain short-circuits at the nil profile link, and no count is taken.

   </details>

4. <!-- q: open id="b80c3d4d" -->
   A colleague copies a large array by assignment and then refuses to pass it to a helper "because copying it would be too slow". Answer them in two sentences from this lesson's copy-on-write account.

   <details><summary>Answer</summary>

   Model answer: assignment shares the buffer in the model — $0$ copies — and the duplication happens only when one side is mutated, so passing the array is cheap until then. The fear prices a copy the language does not charge; the real storage mechanics beyond that counter are labelled reference here, not a reason to avoid passing values.

   </details>

## Practice — independent task
<!-- bite: b7fd977c-a1ee-4c1f-97e1-72f34505942a -->

1. Extend the Point and Node programme with a second copy of each. Predict all four printed numbers on paper before running, then compare.
2. Build the name snippet with a present value of your own name. Predict the chained, coalesced and guarded outcomes for both the nil and the present arm, then run.

**Done when** both predictions match what the programmes should print — $1$ against $99$ on the value side, $99$ through both names on the reference side, nil passing through the chain with its default only on the nil arm — and you can say, for one `let` struct and one `let` class, exactly what each froze.

## Tradeoffs, limits and extensions
<!-- bite: 1d0e573f-764a-4570-89c0-0e5a6fa064d6 -->

The bargain is one idea applied twice: make the dangerous thing impossible to do accidentally. Structs remove aliasing bugs by copying — paid for lazily, which is what copy-on-write is for — and optionals remove null-pointer bugs by making absence a type, paid for with a handling decision at every use. Both escape hatches exist and stay deliberately noisy: `class` where sharing is meant, `!` where the guarantee is real. What this lesson deliberately does not price is real storage: copy-on-write buffer mechanics, existential boxing and Objective-C interop shapes stay `[reference]` here, stated as language rules in the original notes and modelled only as counters and traces above. Reference types then owe you their own accounting — who keeps a class object alive, and what happens when two keep each other — which is the next lesson's whole subject.

## Before moving on
<!-- bite: 68b41ee0-cebb-46f0-bce5-4e881ab37bf7 -->

Copies now leave originals alone, shares show every edit, and missing values carry their question mark honestly. One bill arrives with every shared class object: somebody must decide when it dies, and two owners holding each other can keep both alive forever. That accounting — and the one bug it does not prevent — is next.

**Next:** [[languages/08-swift/03-memory-and-arc|03 — Memory and ARC]]. Strong, weak and unowned references, reference cycles, and `[weak self]` in stored closures.

## Related
<!-- bite: 90587617-00f3-4773-9a79-2b235dc186c3 -->

- [[languages/08-swift/03-memory-and-arc|03 — Memory and ARC]] — what reference types cost
- [[languages/08-swift/06-error-handling|06 — Error Handling]] — the other absence-shaped problem
- [[languages/03-rust/03-ownership|Rust's ownership]] — a stricter answer to the same question
- [[languages/09-kotlin/02-null-safety|Kotlin null safety]] — the same idea, arrived at independently

## About this lesson
<!-- bite: 3be67e21-0e7e-4fd4-a9c6-6a15abf78702 -->

- **Not run yet:** no Swift compiler exists on the authoring machine (one bounded recheck: `which swift swiftc` found nothing; `/usr/bin/swift*`, `/opt/swift*/usr/bin/swiftc` and `~/.swiftly/bin/swift` do not exist; nothing was installed or downloaded), so the Point and Node programme, the list snippet and the name snippet above are what they should print or return, modelled in `scripts/diagrams/swift_course.py` (the Point original stays at $1$ against the copy at $99$; the shared Node reads $99$ through both names; the list original keeps $3$ items against the copy at $4$; copy-on-write counted as $0$ copies to share and $1$ to mutate; `"Ada"` modelled at length $3$) — asserted there before drawing, not observed Swift behaviour, and copy-on-write storage mechanics beyond that counter are labelled reference. The `let` mutation refusal and the force-unwrap crash outcome are stated as language rules, not compiler or runtime observations. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/08-swift/01-installing-and-setting-up-swift|lesson 01]]–[[languages/08-swift/05-enums-and-pattern-matching|lesson 05]]'s risks, ahead of any copy-on-write storage check.
- **Level:** Beginner → Intermediate. Part of [[languages/08-swift/index|Swift]]: the two defining ideas — copied values and typed absence — and the `let` rule that follows from them. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Swift subject's pre-conversion lesson 02 notes and subject page (reference, Aug 2026).
