---
id: a782117e-d3cb-4097-bc50-61c5789f1c01
---

# Enums and Pattern Matching

**An enum is a type that can be one of a few fixed choices, each choice able to carry its own data, and pattern matching is how you check which choice you have and act on it.**

## Before you start
<!-- bite: 531a2112-f840-4f81-b459-60d73688c0b4 -->

You should already be able to read a struct declaration and a protocol conformance from [[languages/08-swift/04-protocols-and-generics|04 — Protocols and Generics]], and say what an optional's nil arm demands from [[languages/08-swift/02-values-references-and-optionals|02 — Values, References and Optionals]].

After this lesson you will be able to:

1. Model a set of states as one enum with associated values, and count the shapes it rules out.
2. Write an exhaustive `switch` and say why `default:` hides the error you want.
3. Trace pattern matching — value bindings, ranges and `where` clauses — on a concrete point.
4. Evaluate a recursive enum expression by hand, and handle a raw-valued enum's unknown case honestly.

Every trace here is modelled in Python beside the rule it illustrates — the exhaustiveness refusal is a stated compiler rule, and the Swift snippets are written-not-run (see "About this lesson").

## What enums and pattern matching are
<!-- bite: 083c21e2-9ba2-41b7-9e5b-b02dcecb4856 -->

But what shape should a value take when it is not one thing but one of several things, each with its own facts attached? A payment is pending, successful, or failed with a reason. Four booleans and two optionals can describe that — along with twelve other combinations that mean nothing and render anyway. Swift enums instead make the choice itself the type: one case at a time, each case carrying exactly the data that case owns. Pattern matching is then the checking half: name the case you expect, bind the data it carries, and let the compiler refuse any switch that leaves a case unhandled.

## Think of it like this
<!-- bite: 698da6f7-7c0e-4d26-8fc1-06978c4a881c -->

Think of a parcel's tracking label. A parcel is exactly one of: not yet collected, on the van, delivered with a signature, or returned with a reason written on the slip. The label never says several of these at once, and the delivered slip carries the signature that the on-the-van slip has no line for. Swift enums are that label as a type: the case is the state, and the associated values are the slip pinned to that state and no other.

**Where the analogy stops working.** A paper label is checked by whoever reads it, once, and a careless reader can misread it. The compiler re-checks every `switch` on every build, and adding a fifth state to the label makes every old reading fail to prepare until it handles the new state too. The paper also cannot evaluate itself; a recursive enum, below, is a tree the code walks on purpose.

## Where we stopped
<!-- bite: 63df1f5e-b4ef-4555-ad7f-215f965085da -->

The Greeter snippet from [[languages/08-swift/04-protocols-and-generics|lesson 04]] is the thread so far, reached by name; this lesson adds standalone snippets of its own — the LoadState snippet, the point-classification fragment, the recursive Expr programme, and the Status raw-value fragment. No cumulative project folder was invented for them. A snippet shown in full is a whole programme; a snippet leaning on types defined elsewhere — `Item`, `Error`, a screen's show functions — is labelled a fragment. Outputs are what each snippet should print or return, modelled in `scripts/diagrams/swift_course.py`; nothing here was run on the authoring machine.

## Terms used in this lesson
<!-- bite: 33570005-cf54-4529-a545-0bc695e9e9c8 -->

1. **Enum**: A type that is one of a fixed list of cases. In Swift, unlike C or Java, each case can carry different data.
2. **Case**: One choice in the list, as in `.success`. The set of cases is closed: every value holds exactly one.
3. **Associated value**: Data carried by one case, as in `.success([Item])`. Another case has no line for it, so the data cannot exist in the wrong state.
4. **Sum type**: The formal name for "one of these shapes" — the type is the sum of its cases, each possibly carrying its own values.

## Terms used in this lesson: matching
<!-- bite: 1700455e-6db2-451b-aee0-02bb4b845666 -->

5. **Exhaustive switch**: A `switch` handling every case. The compiler enforces it: add a case to the enum and every switch missing it fails to compile.
6. **Pattern matching**: Checking a value against a pattern — a case, a literal, a range, a binding — and acting on the first that fits.
7. **Value binding**: Naming a carried value inside the pattern, as in `case .success(let items)`. The binding lives only in that branch.
8. **`where` clause**: An extra condition on a pattern branch, as in `case (let x, let y) where x == y`, checked only when the pattern itself fits.

## Not the enums you know
<!-- bite: 46189a64-821a-4753-9e8e-8d566b97c4d8 -->

In C or Java an enum is a named integer. **In Swift an enum is a sum type — each case can carry different data:**

```swift
enum LoadState {
    case idle
    case loading
    case success([Item])
    case failure(Error, retryable: Bool)
}
```

## Not the enums you know: invalid states unrepresentable
<!-- bite: 974b91f3-c7e4-4504-ab3c-ce1cd2e99a32 -->

**This is the most useful feature in the language for application code**, because it makes invalid states unrepresentable:

```swift
// BAD — 16 combinations, most meaningless
var isLoading = false
var error: Error?
var items: [Item]?

// GOOD — exactly 4 states, all valid
var state: LoadState
```

With booleans you will eventually render a spinner over an error over stale data, because nothing stopped you. **With an enum the compiler stops you** → [[mobile/05-state-and-architecture|state modelling]].

Counted in the model: four independent yes-or-no shapes give $2^4 = 16$ combinations, most of them meaningless. The enum holds exactly $4$ states, and every one of the $4$ is a state the screen can render.

## `switch` must be exhaustive
<!-- bite: f53ec248-d0f9-470c-85c1-3ba8147a270f -->

```swift
switch state {
case .idle:                       showPlaceholder()
case .loading:                    showSpinner()
case .success(let items):         show(items)
case .failure(let e, let retry):  showError(e, canRetry: retry)
}
```

**No `default` needed — and that's the point.** Add a new case to the enum and **every `switch` that doesn't handle it fails to compile.** The compiler hands you the list of places to update.

> **Avoid `default:` in switches over your own enums.** It silences exactly the error you want.

## Step 1: run the LoadState switch
<!-- bite: 06620cb7-5397-4560-80ba-bee80908cb7a -->

Write the LoadState snippet as a whole programme — the show functions are one-line prints here so the snippet stands alone — and predict the printed line for a success carrying $3$ items before you look at the code:

## Step 1: the programme
<!-- bite: 0d424f26-8d71-432c-a1ea-82ffb58d1517 -->

```swift
enum LoadState {
    case idle
    case loading
    case success([String])
    case failure(String, retryable: Bool)
}

func showPlaceholder() { print("placeholder") }
func showSpinner() { print("spinner") }
func show(_ items: [String]) { print("\(items.count) items") }
func showError(_ e: String, canRetry: Bool) { print("error \(e) retry \(canRetry)") }

var state: LoadState = .success(["a", "b", "c"])
switch state {
case .idle:                       showPlaceholder()
case .loading:                    showSpinner()
case .success(let items):         show(items)
case .failure(let e, let retry):  showError(e, canRetry: retry)
}
```

**Done when** the programme should print `3 items` — written-not-run here, so on your machine the line either matches that or it does not, and removing any one case line would be the stated compile-time refusal, not a quieter branch.

## Pattern matching goes further than you'd expect
<!-- bite: 25ca297e-620d-4d43-b721-9d2063110342 -->

```swift
switch point {
case (0, 0):                      "origin"
case (let x, 0):                  "on x-axis at \(x)"
case (let x, let y) where x == y: "diagonal"
case (-2...2, -2...2):            "near origin"        // ranges
default:                          "elsewhere"
}
```

Read the branches in order, because order is part of the meaning: the literal pair first, then the axis with its binding, then the diagonal whose `where` clause is checked only after its pattern fits, then the range box, then the deliberate catch-all. Each branch names exactly the facts it uses — $x$ alone on the axis, both values compared on the diagonal, neither named inside a range.

## Pattern matching: extracting one case inline
<!-- bite: 57f1cb7a-617a-4383-a283-44dc119cae79 -->

```swift
if case .success(let items) = state, !items.isEmpty { }   // match one case inline
for case .success(let items) in states { }                // filter while iterating
guard case .failure(let e, _) = state else { return }
```

**`if case` and `guard case` are heavily used** and worth being fluent in — they're how you extract one case without a full `switch`.

Modelled once: `if case .success(let items)` with a non-empty guard binds the $3$ items of a success state and lets the body run; on an idle state, or a success with $0$ items, the body does not run. The tuple-point fragment above leans on a point defined elsewhere, so it stays a labelled fragment; the LoadState programme in Step 1 is the whole-programme version of the same matching.

## Seeing the cases and the exhaustiveness
<!-- bite: b30e6409-5fba-4b71-aaf3-db9a817cfe13 -->

One picture for the lesson: $4$ real states against $16$ boolean shapes, the handled set complete, and the two traced evaluations below:

![Enum exhaustiveness traced: LoadState holds idle loading success failure as exactly 4 cases against four booleans making 16 meaningless shapes, a switch handled set of 4 of 4 exhaustive, point patterns classifying origin then x axis then diagonal then near origin, a recursive expression 2 plus 3 times 4 evaluating to 14, and Status raw values holding 3 cases with an unknown server value returning no raw match](images/sw-enum-exhaustive.svg)

## Recursive enums
<!-- bite: 468adb5a-f445-4d96-b812-1501468f9371 -->

```swift
indirect enum Expr {
    case number(Int)
    case add(Expr, Expr)
    case multiply(Expr, Expr)
}

func eval(_ e: Expr) -> Int {
    switch e {
    case .number(let n):      n
    case .add(let a, let b):  eval(a) + eval(b)
    case .multiply(let a, let b): eval(a) * eval(b)
    }
}
```

## Recursive enums: run the tree
<!-- bite: ee48cd82-cfd0-458e-8a99-493bf5a3d03e -->

**`indirect` adds the box needed for recursion.** This is how you'd write an AST → [[compilers/04-asts-and-semantic-analysis|ASTs]].

Write the Expr snippet as a whole programme and predict the number before running:

```swift
indirect enum Expr {
    case number(Int)
    case add(Expr, Expr)
    case multiply(Expr, Expr)
}

func eval(_ e: Expr) -> Int {
    switch e {
    case .number(let n):      n
    case .add(let a, let b):  eval(a) + eval(b)
    case .multiply(let a, let b): eval(a) * eval(b)
    }
}

let tree: Expr = .add(.number(2), .multiply(.number(3), .number(4)))
print(eval(tree))
```

**Done when** the programme should print $14$ — the inner product settling first, then the outer sum, exactly the modelled trace in Worked example 3 below.

## Raw values and `CaseIterable`
<!-- bite: 6efc2ce1-503c-4a9e-9209-a64ee54cd431 -->

```swift
enum Status: String, Codable, CaseIterable {
    case active, suspended, closed
}

Status.allCases                       // [.active, .suspended, .closed]
Status(rawValue: "active")            // Optional(.active) — failable, correctly
```

**`String`-backed enums conforming to `Codable` are free JSON parsing** with validation — an unknown value returns nil rather than producing a broken object.

## Raw values: the unknown-value caution
<!-- bite: f3b3c133-c9c6-4731-ab13-c445adbd4e27 -->

**A real-world caution:** if the server can add new enum values, a strict enum **fails to decode** and breaks old app versions. **Add an `unknown` case with a custom decoder**, or decode as `String` and map — this is a genuine production issue in mobile, where old versions live for years → [[mobile/08-networking-on-mobile|API compatibility]].

Modelled once: the raw cases are $3$ — `active`, `suspended`, `closed`; `"active"` resolves, and `"paused"` returns no raw match, nil in the model's `Status(rawValue:)`. The `Codable` decoding half is a labelled fragment at the originals' depth — the serialisation lesson owns it — and the `unknown`-case remedy above is a stated production rule, not a run from this machine.

## `Result`, and where it fits
<!-- bite: 8fbf7c51-20f8-41e2-9e30-af98b2255da4 -->

```swift
enum Result<Success, Failure: Error> {
    case success(Success)
    case failure(Failure)
}
```

Just an enum, in the standard library. **Mostly superseded by `async`/`throws`** for new code, but still common in callback-based APIs and for storing an outcome to handle later → [[languages/08-swift/06-error-handling|error handling]].

Modelled by case count: $2$ cases, `success` and `failure`, the generic holes filled per use. The `async` and `throws` spellings are forward references to [[languages/08-swift/06-error-handling|lesson 06]], kept at the originals' depth.

## Enums with methods
<!-- bite: 9211dde2-bc5c-46d3-be67-3723f4a6703f -->

Enums can have computed properties and methods, which keeps behaviour next to the data:

```swift
extension LoadState {
    var isTerminal: Bool {
        switch self {
        case .success, .failure: true
        case .idle, .loading:    false
        }
    }
}
```

Modelled over the $4$ cases: `success` and `failure` are terminal ($2$ of $4$), `idle` and `loading` are not — and the inner switch is exhaustive in the same stated way, so a fifth case would refuse to compile here too.

## Key insight
<!-- bite: 952267ec-d3ff-40b9-972e-2f903bd734a1 -->

**Swift enums are algebraic data types, and using them properly is the single biggest quality improvement available in application code.** Any time you find yourself with several booleans or optionals that only make sense in certain combinations, that's an enum — and converting it moves a class of bug from runtime to compile time.

## Worked example 1: sixteen shapes against four states
<!-- bite: e601a7aa-c733-4807-a5d1-59f04e75bb2c -->

Count the boolean modelling first, one shape-decision at a time:

1. **Four independent facts.** `isLoading`, an optional error, optional items, and one more flag each vary without asking the others — $2 \times 2 \times 2 \times 2 = 16$ combinations.
2. **Most mean nothing.** Loading while showing a final error over stale items is representable, so it eventually renders.
3. **The enum's count.** `idle`, `loading`, `success`, `failure` — $4$ states, each carrying only its own data.
4. **The difference.** $16 - 4 = 12$ shapes exist in the boolean version that the enum cannot even write down.

**Answer:** $16$ writable shapes, $12$ of them nonsense the enum rules out before any switch runs.

## Worked example 2: classifying points, branch by branch
<!-- bite: aa09fd34-df42-46e0-868c-ffd5f269380d -->

Run five points through the pattern fragment, in order:

1. $(0, 0)$ — the literal pair fits first: `origin`.
2. $(3, 0)$ — the axis pattern fits with $x$ bound: `on x-axis at 3`.
3. $(4, 4)$ — the tuple pattern fits, then the `where` clause $x == y$ holds: `diagonal`.
4. $(1, -1)$ — no earlier branch fits; both coordinates sit inside $-2 \ldots 2$: `near origin`.
5. $(5, 9)$ — nothing fits until the catch-all: `elsewhere`.

**Answer:** origin, axis at $3$, diagonal, near origin, elsewhere — each settled by the first fitting branch, modelled in the diagram script.

## Worked example 3: evaluating the recursive tree
<!-- bite: 5e1795a9-7199-4a52-9b60-24c0538f2134 -->

Evaluate `.add(.number(2), .multiply(.number(3), .number(4)))`, one operation per line:

1. **Outer case.** `eval` meets `.add`, binding $a = $ `.number(2)` and $b = $ `.multiply(.number(3), .number(4))`.
2. **Left operand.** `eval(a)` meets `.number(2)` and returns $2$.
3. **Right operand, inner case.** `eval(b)` meets `.multiply`, binding $3$ and $4$.
4. **Inner product.** $3 \times 4 = 12$.
5. **Outer sum.** $2 + 12 = 14$.

**Answer:** $14$ — settled bottom-up by the modelled trace, with `indirect`'s box as the stated mechanism that lets the cases hold trees at all.

## The Swift in this lesson
<!-- bite: 95224d97-c7ba-47fa-a0de-af67728703a4 -->

1. **Sum types with cargo**: `LoadState` is $4$ cases, each carrying only its own data — $4$ valid shapes where booleans allow $16$.
2. **Exhaustive switching**: every case handled or the switch is refused, as a stated compiler rule; `default:` over your own enums silences exactly that error.
3. **Patterns with bindings**: `(let x, 0)`, ranges like `(-2...2, -2...2)`, and `where x == y` checked after the pattern fits.
4. **One-case extraction**: `if case .success(let items)` with a guard, `for case` while iterating, `guard case` for early exit.
5. **Recursive enums**: `indirect enum Expr` with `eval` returning $14$ for $2 + (3 \times 4)$ in the model.
6. **Raw values and friends**: `Status` holds $3$ raw cases, `allCases` lists them, an unknown raw value returns nil — and `Result` is a $2$-case enum of the same family.

## Common pitfalls and traps
<!-- bite: 9e0ae5c6-d728-4559-a7d0-4a4a46f1e227 -->

1. **Modelling state as loose booleans and optionals.** $16$ writable combinations, $12$ of them nonsense, and the nonsense renders eventually. One enum with $4$ cases makes the nonsense unwritable.
2. **Silencing exhaustiveness with `default:`.** Over your own enum, `default:` hides the compiler's list of switches to update. Add the case branch instead.
3. **Reading a `where` clause as part of the pattern fit.** The pattern fits first, the clause is checked second — $(3, 1)$ matches the diagonal's tuple and falls through on $x == y$ being false.
4. **Forgetting `indirect` on a self-holding enum.** A case holding `Expr` inside `Expr` needs the box the keyword adds; without it the type has no finite size to state.
5. **Decoding server values into a strict enum with no escape.** A new server case breaks old app versions at decode time. Add an `unknown` case with a custom decoder, or decode as `String` and map.

## Check your understanding
<!-- bite: d631c488-cad4-4a12-acc1-c6f72f77c8dd -->

Try each one before you open the answer.

1. <!-- q: mcq id="85227560" -->
   A screen state is idle, loading, successful with items, or failed with a retry flag. Which modelling makes the invalid combinations unwritable?

   - [x] One `LoadState` enum with associated values per case
   - [ ] Four independent booleans for the four facts
   - [ ] A class with an optional for every field

   <details><summary>Answer</summary>

   The enum. It holds exactly $4$ states, each carrying only its own data; the booleans allow $16$ combinations, most of them meaningless.

   </details>

2. <!-- q: exact id="1ed38212" answer="4" -->
   `LoadState` has `idle`, `loading`, `success` and `failure`. How many cases is that?

   <details><summary>Answer</summary>

   $4$ cases — and an exhaustive switch handles all $4$ with no `default` needed.

   </details>

3. <!-- q: gap id="e5adf01b" answers="exhaustive" -->
   A switch handling every case, enforced by the compiler, is called ___.

   <details><summary>Answer</summary>

   Exhaustive. Add a case to the enum and every switch missing it fails to compile — the compiler hands you the list of places to update.

   </details>

4. <!-- q: mcq id="6b0178d1" -->
   Why does this lesson advise avoiding `default:` in switches over your own enums?

   - [ ] `default:` is slower than listing cases
   - [x] It silences exactly the refusal you want when a new case is added
   - [ ] The compiler forbids it outright

   <details><summary>Answer</summary>

   It silences the error. Without it, a new case makes every unhandled switch fail to compile, which is the point of the exercise.

   </details>

5. <!-- q: open id="ed95ccfa" -->
   In `case (let x, let y) where x == y`, what is checked, and in what order?

   <details><summary>Answer</summary>

   Model answer: the tuple pattern fits first, binding $x$ and $y$; only then is the `where` clause $x == y$ checked. A point like $(3, 1)$ fits the pattern and falls through on the clause, reaching a later branch instead.

   </details>

6. <!-- q: exact id="03468359" answer="16" -->
   Four independent yes-or-no facts vary freely. How many combinations do they allow, as the original notes count them?

   <details><summary>Answer</summary>

   $2^4 = 16$ combinations — against the enum's $4$ valid states.

   </details>

## Check your understanding: worked problems
<!-- bite: 43c7c166-c64d-4b78-8ee0-d537fa2954d1 -->

1. <!-- q: exact id="31021551" answer="14" -->
   `eval` returns the number for `.number`, sums for `.add`, and multiplies for `.multiply`. What should `eval(.add(.number(2), .multiply(.number(3), .number(4))))` return?

   <details><summary>Answer</summary>

   $14$ — the inner product settles at $3 \times 4 = 12$, then $2 + 12 = 14$, modelled in the diagram script.

   </details>

2. <!-- q: exact id="c2717889" answer="3" -->
   `Status` has the raw cases `active`, `suspended` and `closed`. How many cases does `Status.allCases` hold?

   <details><summary>Answer</summary>

   $3$ cases — listed in declaration order by `allCases`.

   </details>

3. <!-- q: exact id="2ee6ffd9" answer="diagonal" accept="diagonal" -->
   The point switch tries `(0, 0)`, then `(let x, 0)`, then `(let x, let y) where x == y`. What should point $(4, 4)$ classify as?

   <details><summary>Answer</summary>

   `diagonal` — the tuple pattern fits, and the `where` clause $4 == 4$ holds.

   </details>

4. <!-- q: open id="e7520189" -->
   A server adds a fourth `Status` raw value while old app versions are still installed. Predict, from this lesson, what a strict String-backed enum does at decode time, and name the two remedies the notes give.

   <details><summary>Answer</summary>

   Model answer: the strict enum fails to decode the unknown value and breaks the old versions, because a raw-value lookup returns nil for a case the installed build cannot name. The remedies are an `unknown` case with a custom decoder, or decoding as `String` and mapping by hand.

   </details>

## Practice — independent task
<!-- bite: f165aee3-b80a-40b2-9445-4ee271c6a5bb -->

1. Extend the Expr programme with `.add(.number(1), .number(2))`. Predict the printed number on paper first, then run and compare.
2. Add a fifth case to your own LoadState-style enum in a scratch programme and predict — before compiling — which switches refuse. Then remove the `default:` discussion from your head by leaving none in.

**Done when** both predictions match what the programmes should do — the small sum beside the $14$ — and you can classify the five points of Worked example 2 from the patterns alone, including which branch each `where` clause sends a near-miss to.

## Tradeoffs, limits and extensions
<!-- bite: 91ee6304-2a41-457d-9bf4-56ff115d87d8 -->

The bargain is stated in the original notes and kept whole: model states as sums, and a class of bug moves from runtime to compile time — spinner-over-error-over-stale-data stops being writable, not just unlikely. Its price is front-loaded: every new case sends the compiler's refusal through your switches, which is the feature working, and `default:` is the temptation to switch it off. Around the edges, raw-valued enums trade that rigor against a moving server vocabulary, answered by the `unknown` case or decode-as-String-and-map; `Result` remains the stored-outcome enum where `async` and `throws` do not fit, at the originals' depth; and `Codable` decoding itself is labelled `[reference]` here, owned by the serialisation lesson, with this lesson's raw-value trace modelled only as far as the three cases and the nil return.

## Before moving on
<!-- bite: 7908f6b1-c638-453c-92c8-22978a9ae0c4 -->

States now come in exactly their valid shapes, switches refuse to forget one, and patterns pull single cases out inline. One absence-shaped problem remains that enums do not solve: operations that can fail halfway, where the failure itself needs carrying, throwing and handling deliberately. That is the next lesson's whole subject.

**Next:** [[languages/08-swift/06-error-handling|06 — Error Handling]]. `throws`, the three `try`s, typed throws, and where `try?` costs you.

## Related
<!-- bite: 8eb80a8d-19ab-40cf-863d-ecc8211966f0 -->

- [[languages/08-swift/06-error-handling|06 — Error Handling]] — `throws` and `Result`
- [[languages/03-rust/06-structs-enums-and-pattern-matching|Rust's enums]] — the same idea, same power
- [[mobile/05-state-and-architecture|state modelling]] — where this pays off most
- [[programming-language-theory/04-type-systems-formally|type systems]] — sum types formally

## About this lesson
<!-- bite: f391f6eb-afc9-466a-bc5b-c9073c1c6e1b -->

- **Not run yet:** no Swift compiler exists on the authoring machine (one bounded recheck: `which swift swiftc` found nothing; `/usr/bin/swift*`, `/opt/swift*/usr/bin/swiftc` and `~/.swiftly/bin/swift` do not exist; nothing was installed or downloaded), so the LoadState programme, the Expr programme and every pattern trace above are what they should print or return, modelled in `scripts/diagrams/swift_course.py` (the boolean count at $2^4 = 16$ against $4$ enum states; the success state holding $3$ items; the five point classifications origin, axis, diagonal, near origin, elsewhere; `Expr` evaluating $2 + (3 \times 4)$ to $14$ and $5 \times 6$ to $30$; `Status` holding $3$ raw cases with `"paused"` returning no match) — asserted there before drawing, not observed Swift behaviour. The exhaustive-switch refusal is stated as a compiler rule, and `Codable` decoding, the `unknown`-case remedy and `Result` under `async`/`throws` stay labelled reference at the originals' depth. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/08-swift/01-installing-and-setting-up-swift|lesson 01]]–[[languages/08-swift/05-enums-and-pattern-matching|lesson 05]]'s risks, ahead of any Codable fixture.
- **Level:** Intermediate. Part of [[languages/08-swift/index|Swift]]: Swift's enums carry data, and that changes how you model everything. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Swift subject's pre-conversion lesson 05 notes and subject page (reference, Aug 2026).
