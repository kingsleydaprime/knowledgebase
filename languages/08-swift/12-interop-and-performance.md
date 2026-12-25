---
id: 91f2327a-3bc8-446d-a159-18e01138e567
---

# Interop and Performance

**Interop is Swift's ability to work with code written in other languages, mainly Objective-C and C, and performance is how fast that code runs.**

## Before you start
<!-- bite: b4ac193a-95f4-4e40-adef-77800fd5e098 -->

You should already be able to say when `some` dispatches statically and `any` boxes from [[languages/08-swift/04-protocols-and-generics|04 — Protocols and Generics]], count a strong reference being retained and released from [[languages/08-swift/03-memory-and-arc|03 — Memory and ARC]], and name what Time Profiler records from [[languages/08-swift/11-testing-and-tooling|11 — Testing and Tooling]].

After this lesson you will be able to:

1. Say which kinds of type Objective-C can see, and which five kinds do not bridge.
2. Trace a C pointer's lifetime inside its scoped closure, and predict the Step 1 programme's printed line.
3. Count the modelled boundary hops for direct calls against Objective-C dynamic calls, with no timing claimed.
4. Name the three performance costs in order, and apply the practical rules only after profiling a release build.

Every trace here is modelled in Python beside the rule it illustrates — interop spellings, dispatch and optimisation behaviour are stated rules or labelled reference, and the Swift snippets are written-not-run (see "About this lesson").

## What interop and performance are
<!-- bite: 0b43438a-75fd-4d4d-8d04-f944a3476868 -->

[[languages/08-swift/11-testing-and-tooling|Lesson 11]] left behaviour checked and diagnostics switched on for deliberate runs. One question those tools cannot answer on their own is why the same work costs differently depending on how it is called — and what happens when the called code is not Swift at all. Many Apple apps still mix Swift with older Objective-C code, and much of Apple's older framework surface is written in it, so a Swift program has to cross that boundary constantly, and call straight down into C besides. This lesson maps the boundary — what bridges, what does not, and what each crossing costs in shape — then turns to where Swift's own speed actually goes: dispatch, reference counting, and copies appearing where none were expected.

## Think of it like this
<!-- bite: 6020e5ee-447b-4c73-99ad-56139e4fd1bc -->

Think of two workshops sharing one counter. The Swift workshop is new and tidy; behind it is an older Objective-C workshop whose shelves hold decades of tools. Items pass across the counter in both directions all day: some shelves can be handed straight over, but anything the old workshop cannot recognise has to be repacked into one of its standard boxes before it crosses. The C workshop is further back still, with a side door: Swift can step through it directly, no repacking, because the tools there were never boxed to begin with.

**Where the analogy stops working.** Real repacking costs a visible minute at the counter, but crossing costs here are shapes, not stopwatch readings: a direct call, a message send through the older runtime, a value boxed into an existential. The counter picture cannot tell you how much any of them costs on your machine — only that they are different crossings, and that guessing between them is not measuring.

## Where we stopped
<!-- bite: 00aac962-7f24-4a0b-97cc-3a15737c84dd -->

The `LoadState` snippet from [[languages/08-swift/05-enums-and-pattern-matching|lesson 05]] is the thread so far, reached by name; this lesson adds standalone snippets of its own — the `@objc` Analytics fragment, the Darwin square-root fragment and its expanded Step 1 programme, the scoped unsafe-bytes fragment, the `reserveCapacity` fragment and the existential collection lines. No cumulative project folder was invented for them. A snippet shown in full is a whole programme; a snippet leaning on an `Item`, a `data` value or a `Shape` defined elsewhere is labelled a fragment. Outputs are what each snippet should print or return, modelled in `scripts/diagrams/swift_course.py`; nothing here was run on the authoring machine.

## Terms used in this lesson
<!-- bite: cc1bd05d-489a-46b0-a77e-57026edff072 -->

1. **Interop**: Working with code written in another language — here Objective-C and C — from Swift, and exposing Swift back to it.
2. **`@objc`**: The attribute exposing a Swift class or member to the Objective-C runtime. `dynamic` forces dispatch through that runtime.
3. **Bridging**: Making a type visible across the boundary. A bridging header exposes C and Objective-C code to Swift on one side; an `@objc` class inherits from `NSObject` on the other.
4. **Dispatch**: How a call finds the code it runs. Static dispatch is settled by the compiler; dynamic dispatch goes through a vtable or the Objective-C runtime at call time.

## Terms used in this lesson: costs
<!-- bite: 7f82a912-d09f-4e03-a408-c834270dd848 -->

5. **Existential**: A value of an `any` protocol type, held through a box when it is too large to sit inline.
6. **Boxing**: Allocating that box for an existential value. The notes state the threshold: values larger than $3$ words are boxed.
7. **Copy-on-write**: Arrays and dictionaries sharing one buffer until a mutation with another reference present forces a copy of the whole buffer.
8. **Whole-module optimisation**: Cross-file inlining in a release build, letting the compiler devirtualise across files.

## Objective-C interop
<!-- bite: 9b3a387b-3edd-48ff-be70-b8264526952a -->

**You will meet Objective-C** — much of Apple's older framework surface, and any codebase more than a few years old.

```swift
@objc final class Analytics: NSObject {
    @objc func track(_ name: String) { }
}
```

**`@objc` exposes Swift to the Objective-C runtime**, which is required for selectors, KVO, and older delegate protocols. **`dynamic`** forces dispatch through that runtime.

## Objective-C interop: what bridges
<!-- bite: a5eb14de-6689-4dad-b37f-304ea0a1c6d9 -->

**What doesn't bridge:** structs, enums with associated values, generics, protocols with associated types, tuples. **If Objective-C needs to see it, it must be a class inheriting from `NSObject`.**

**Bridging headers** expose C and Objective-C to Swift. A Swift package can do this with a C target.

Modelled over $5$ non-bridging kinds — the list just named — against the $3$ uses the runtime is required for: selectors, KVO, and older delegate protocols. In the modelled examples, $1$ of $3$ kinds bridges: the `@objc` Analytics class, inheriting from `NSObject`; a struct and a tuple in the same model do not. The attribute and header spellings are labelled fragments at the originals' depth — no cross-language build was compiled here — and the bridging rule they spell is the stated one: what Objective-C must see must be a class inheriting from `NSObject`.

## Objective-C interop: the boundary cost
<!-- bite: d7d21d80-da79-410d-b6a3-6807eb02ab9c -->

**The performance consequence, as the notes state it:** `@objc dynamic` dispatch is a message send, not a direct call — **meaningfully slower**, and it defeats inlining. Don't add `@objc` for style; add it when the runtime requires it.

Modelled as counted hops, not as timing: $3$ direct calls cross $0$ Objective-C hops in the model, where $3$ `@objc dynamic` calls cross $3$ modelled message-send hops, one per call. The shape is the lesson — a direct call is settled without the runtime, a dynamic call is sent through it — while the size of the cost is a labelled reference claim from the notes, to be measured on your target rather than quoted from here. That is why the rule is to add `@objc` only when selectors, KVO or an older delegate protocol require it, never for style.

## C interop
<!-- bite: 2c5c05b2-6ea9-4ffe-b7ca-a1fa108cf103 -->

Swift calls C directly, no wrapper needed:

```swift
import Darwin
let result = sqrt(2.0)
```

C pointers map to `UnsafePointer<T>` and friends. **The `Unsafe` prefix is deliberate** — you're outside the safety guarantees, and use-after-free is back on the table.

```swift
data.withUnsafeBytes { raw in
    // valid ONLY inside this closure. Escaping the pointer is undefined behaviour
}
```

**The scoped-closure pattern is the safe way** — it bounds the pointer's lifetime → [[languages/04-c/index|C]].

## C interop: the scope modelled
<!-- bite: 4390cf7d-3c18-4719-a87a-b70f8d589f8a -->

Modelled as $2$ lifetime states in order: inside the `withUnsafeBytes` closure the raw pointer is valid, one state; outside it, once the closure has returned, the pointer is escaped and not valid, the second state. Escaping it is undefined behaviour, as the fragment's comment says, and the `Unsafe` prefix is the deliberate warning that you are outside the safety guarantees, with use-after-free back on the table. The scoped-closure pattern is the safe way precisely because it bounds the pointer's lifetime to the closure's body. The fragment leans on a `data` value defined elsewhere, so its spelling stays a labelled fragment; the valid-inside, invalid-outside trace is the modelled part, and the direct-call shape — Swift calling C with no wrapper — is the stated rule.

## Step 1: predict the printed line
<!-- bite: fd7aec2b-aff3-4f45-af1a-0641ce7f4efb -->

The square-root fragment above computes a value and prints nothing. Write it as a whole programme that prints a comparison instead of an exact decimal — so no formatting claim rides along — and predict the one printed line before you look at the code:

## Step 1: the programme
<!-- bite: d1803e45-b929-49ff-96a5-b91bab7d2d3d -->

```swift
import Foundation

let result = sqrt(2.0)
print(result > 1.41 && result < 1.42)
```

**Done when** the programme should print `true` — written-not-run here, modelled in the diagram script where the square root of $2$ lies between $1.41$ and $1.42$, so on your machine the line either matches that or it does not, and changing the lower bound to $1.50$ should move the outcome to `false` by the same comparison.

## Where Swift's performance actually goes
<!-- bite: 54a5c037-033b-46ea-b061-f9c76f45981a -->

**The three costs that matter, in order:**

**1. Dynamic dispatch.** Class methods go through a vtable; `@objc dynamic` goes through the Objective-C runtime; **`final` and `private` let the compiler devirtualise and inline.**

> **Mark classes `final` unless they're designed for subclassing.** It's free performance and better design.

**Structs and protocol witnesses with `some` are statically dispatched** — another argument for value types → [[languages/08-swift/04-protocols-and-generics|`some` vs `any`]].

## Where speed goes: dynamic dispatch modelled
<!-- bite: 0f44427c-19ad-4cfe-8631-0dc79ac915dc -->

Modelled as a shape over the $3$ costs, with dispatch first as listed. A class method call travels through a vtable, an `@objc dynamic` call travels as a message send through the Objective-C runtime, and a struct or `some` protocol witness is statically dispatched with the compiler settling the target. Where a class is `final`, or a member is `private`, the compiler can devirtualise and inline — the stated rule behind marking classes `final` unless they are designed for subclassing. These are labelled rules at the originals' depth, with the modelled hop counts from the boundary bite: direct crossings counted, message sends counted, no durations measured or claimed.

## Where speed goes: reference counting
<!-- bite: 2385d5f8-5d23-4631-bb4b-936821a1dc28 -->

**2. Reference counting.** Every strong reference assignment is an atomic increment/decrement. **Atomics are not free**, and in a hot loop over class instances this shows up. Value types skip it entirely.

Modelled in [[languages/08-swift/03-memory-and-arc|lesson 03]] as counts on one instance — $1$, then $2$, then $1$, then $0$ where deallocation runs — so the cost shape here is the same counter seen from the performance side: each strong assignment pays an atomic increment or decrement, and a hot loop over class instances performs that payment repeatedly. Value types skip the counter entirely, which is the stated reason the notes keep returning to structs. The figures are the earlier lesson's modelled counts, not a measurement taken here.

## Where speed goes: copy-on-write
<!-- bite: bab07cd8-1367-4ebe-9a67-fa8f8f2ae5ed -->

**3. Copy-on-write triggering unexpectedly.** Arrays and dictionaries are cheap to pass — **until you mutate one that has another reference**, which copies the whole buffer. In a loop, that's $O(n^2)$.

```swift
// reserveCapacity avoids repeated reallocation
var result = [Item]()
result.reserveCapacity(items.count)
```

Modelled as arithmetic shape only. If each mutation copied the whole buffer at sizes $1$, $2$, $3$ and $4$, the modelled copies would sum to $10$ — the growth shape behind the stated $O(n^2)$, traced step by step in Worked example 4. Against that shape, the fragment's fix is modelled plainly: reserving capacity for $4$ items and then appending $4$ needs $0$ modelled reallocations after the reservation. The fragment leans on an `Item` type and an `items` value defined elsewhere, so its spelling stays labelled; the copy counts are the model's, and no buffer was observed copying here.

## Existentials and boxing
<!-- bite: 81fe6cae-6a25-4957-941d-986cc4821991 -->

```swift
let items: [any Shape] = [...]     // each element boxed
let items: [Circle] = [...]        // contiguous, no indirection
```

**`any` allocates a box for values larger than 3 words.** In a large collection this is a real cost, and it's invisible unless you know to look — which is why Swift 5.6 made `any` explicit.

## Existential boxing counted
<!-- bite: 5a1bf2c1-87d5-4fa5-b169-c797192264bc -->

Counted against the stated threshold, $3$ words. A value of $2$ words sits inline in the model, no box; a value of exactly $3$ words is not larger than the threshold, so still no box; a value of $4$ words is larger, so the model boxes it. Over $3$ modelled elements of the large kind, an `[any Shape]` collection therefore holds $3$ boxes, where the concrete `[Circle]` collection holds $0$ — contiguous elements, no indirection, as the fragment's second line says. The threshold and the Swift 5.6 explicit-`any` history are labelled reference at the originals' depth; the box counts are the modelled part, and they are the reason the invisibility the notes warn about matters in a large collection.

## Optimisation and build settings
<!-- bite: c009de2d-bfc0-4141-a349-7794448f57e6 -->

```text
-Onone          debug — no optimisation, fast builds
-O              release
-O -whole-module-optimization    cross-file inlining. Default for release
```

**Whole-module optimisation lets the compiler devirtualise across files**, which is where a lot of Swift's release-build speed comes from. **Never benchmark a debug build** — the difference is often an order of magnitude, and people draw wrong conclusions from it constantly.

## Optimisation: flags counted, benchmark honestly
<!-- bite: c6bbf2b6-800e-4cc9-a69c-16ae7a327f76 -->

Counted as listed, $3$ settings: `-Onone` for debug builds with fast compilation, `-O` for release, and `-O` with whole-module optimisation for cross-file inlining, the release default in the notes. Whole-module optimisation letting the compiler devirtualise across files is a labelled reference claim at the originals' depth, and so is the standing warning that the debug-to-release difference is often an order of magnitude: this lesson ran no build at either setting and measured nothing. The operational rule kept whole is the honest one — never benchmark a debug build, because the wrong conclusions drawn from one are constant. Measure on your target, in release, with the workload named; anything else is a guess wearing a number.

## Practical rules
<!-- bite: c0885c8c-2ed1-4f7d-8222-35a711a154bb -->

- **`final` on classes** that aren't subclassed
- **Structs over classes** unless you need identity
- **`some` over `any`**
- **`reserveCapacity`** when you know the size
- **`lazy` on expensive chains** over large collections
- **`@inlinable`** for cross-module inlining in a library — it exposes the body as API, so use it deliberately
- **Profile before any of this.** Instruments' Time Profiler, on a release build → [[computer-architecture/13-performance|performance method]]

**And for a mobile app, none of this is usually the bottleneck.** Image decoding, main-thread I/O, and network round trips dominate → [[mobile/11-performance-and-battery|performance and battery]]. **Micro-optimising Swift while decoding a 4000px image on the main thread is the wrong order.**

## Practical rules: seven counted
<!-- bite: 6575d887-21ed-4451-aedd-fdd5ccca4c1a -->

Counted as listed, $7$ rules: `final` on classes that are not subclassed; structs over classes unless identity is needed; `some` over `any`; `reserveCapacity` when the size is known; `lazy` on expensive chains over large collections; `@inlinable` for cross-module inlining in a library, used deliberately because it exposes the body as API; and profile before any of this, with Instruments' Time Profiler on a release build. The mobile-app ordering from the notes frames all seven: image decoding, main-thread I/O and network round trips — $3$ dominators counted — usually dominate, so micro-optimising Swift while decoding a $4000$px image on the main thread is the wrong order. No rule here carries a measured number: each is a shape to apply after a profile on your target names the actual cost, never before.

## Seeing the boundary
<!-- bite: fbecc628-0cd4-4566-a2cc-75af117850a2 -->

One picture for the lesson: what bridges, the modelled boundary hops, existential boxing, the copy-on-write shape, and the profiling discipline:

![Interop boundary cost shape drawn as a labelled model: an objc class bridges where a struct and a tuple do not among five non bridging kinds, three direct calls cross zero objc hops where three objc dynamic calls cross three modelled hops, an any value larger than 3 words boxes three elements where a concrete Circle array boxes none, copy on write copies at sizes 1 2 3 4 sum to a modelled 10, and profiling happens on a release build never a debug build](images/sw-interop-boundary.svg)

## Key insight
<!-- bite: b0e1cb5b-8cb3-4653-bec9-08ac7c12df49 -->

**Swift's performance model is "fast by default if you use value types and `final`, and quietly slower every time you reach for dynamic behaviour."** Reference counting, existential boxing and dynamic dispatch are each individually small and collectively significant — but in an app, they're almost never what's actually slow, so profile before you act.

## The interop in this lesson
<!-- bite: 6cee09ed-f18d-44de-a15c-8cc0df57b507 -->

1. **The boundary**: $1$ of $3$ modelled kinds bridges — an `@objc` class inheriting from `NSObject` — against $5$ listed kinds that do not: structs, associated-value enums, generics, associated-type protocols, tuples.
2. **The far side**: C called directly, no wrapper; a pointer valid inside its scoped closure and invalid escaped, $2$ modelled lifetime states.
3. **Cost shapes, counted not timed**: $3$ direct calls crossing $0$ hops against $3$ dynamic calls crossing $3$ modelled hops; `any` boxing over $3$ words, $3$ boxes modelled against $0$ for a concrete array.
4. **Swift's own costs**: the $3$ in order — dynamic dispatch, reference counting, copy-on-write — with the copy shape modelled as $1 + 2 + 3 + 4 = 10$ copies and `reserveCapacity` needing $0$ modelled reallocations.
5. **Discipline**: $3$ optimisation flags counted, $7$ practical rules, $3$ mobile dominators — and profile a release build before any of it, measuring on the target.

## Worked example 1: which kinds bridge
<!-- bite: 2286937c-4973-405e-9259-f47bcbbe62f0 -->

Test three modelled kinds against the bridging rule, one at a time:

1. **The Analytics class.** It is `@objc` and inherits from `NSObject`, so Objective-C can see it — it bridges.
2. **A struct.** Structs are first on the non-bridging list, so it does not bridge, whatever its contents.
3. **A tuple.** Tuples are last on the same list, so it does not bridge either.

**Answer:** $1$ of $3$ modelled kinds bridges, against $5$ listed kinds that never do — if Objective-C needs to see it, it must be a class inheriting from `NSObject`.

## Worked example 2: the root, and the pointer's scope
<!-- bite: 61606eec-5b40-4f81-b613-e786d26033e3 -->

Trace the programme's comparison and the pointer's lifetime, one step at a time:

1. **Compute the root.** The modelled square root of $2$ lies between $1.41$ and $1.42$, so the lower comparison holds.
2. **Check the upper bound.** The root is also below $1.42$, so the upper comparison holds, and the programme should print `true`.
3. **Step inside the closure.** While `withUnsafeBytes` is running, its raw pointer is in the valid state.
4. **Step outside it.** Once the closure returns, that escaped pointer is in the invalid state — using it there is undefined behaviour.

**Answer:** `true` printed by the comparison, $1$ valid state inside the closure and $1$ invalid state outside it — modelled, not run.

## Worked example 3: counting the boundary hops
<!-- bite: 9793b774-3213-4b7c-b1df-e0e6f85c0e98 -->

Count modelled hops for three calls each way, adding one call at a time:

1. **Direct calls.** Each of the $3$ direct calls crosses $0$ hops: $0 + 0 = 0$, then $0 + 0 = 0$ modelled hops.
2. **Dynamic calls, first.** One `@objc dynamic` call crosses $1$ modelled message-send hop.
3. **Dynamic calls, the rest.** A second call brings the count to $1 + 1 = 2$, and a third brings it to $2 + 1 = 3$ modelled hops.

**Answer:** $0$ modelled hops for direct calls against $3$ for dynamic ones — the boundary shape counted, with no timing claimed for either.

## Worked example 4: the copy-on-write shape and the reservation
<!-- bite: d35203ae-fb2e-46ed-bc21-635ae7b4d26b -->

Model the copy shape the notes warn about, copying the whole buffer on each of four mutations, one addition per line:

1. **First copy.** $1$ element copied, running total $1$.
2. **Second copy.** $1 + 2 = 3$ modelled copies so far.
3. **Third copy.** $3 + 3 = 6$ modelled copies so far.
4. **Fourth copy.** $6 + 4 = 10$ modelled copies in all — and the check agrees: $4 \times 5 = 20$, then $20 \div 2 = 10$.

**Answer:** $10$ modelled copies across sizes $1$ to $4$, the $O(n^2)$ growth shape in miniature — against the reservation fix, $4$ items reserved and $4$ appended with $0$ modelled reallocations.

## Common pitfalls and traps
<!-- bite: 163b4eec-a08a-4a16-b442-9ae8b1e21dfe -->

1. **Adding `@objc` for style.** `@objc dynamic` dispatch is a message send that defeats inlining. Add it only when selectors, KVO or an older delegate protocol require the runtime to see the member.
2. **Escaping an unsafe pointer.** The pointer from `withUnsafeBytes` is valid only inside its closure. Keeping it for later is undefined behaviour — the scoped pattern bounds the lifetime on purpose.
3. **Benchmarking a debug build.** `-Onone` builds fast and optimises nothing, so timings from it draw constant wrong conclusions. Profile a release build, whole-module optimisation included, on the target you care about.
4. **Reaching for `any` in a large collection.** Values larger than $3$ words allocate a box each, invisibly, until you know to look. Prefer `some` and concrete element types where the type is known.
5. **Micro-optimising in the wrong order.** For a mobile app, image decoding, main-thread I/O and network round trips dominate. Decoding a $4000$px image on the main thread while tuning dispatch is the wrong order — profile with Time Profiler first.

## Check your understanding
<!-- bite: cda57ad6-6311-4e98-be18-4ad1d7399989 -->

Try each one before you open the answer.

1. <!-- q: mcq id="afb72ff1" -->
   Objective-C needs to see a Swift type. What must the type be?

   - [ ] A struct with only simple stored properties
   - [x] A class inheriting from `NSObject`, exposed with `@objc`
   - [ ] A tuple of bridged element types

   <details><summary>Answer</summary>

   A class inheriting from `NSObject`. Structs, associated-value enums, generics, associated-type protocols and tuples do not bridge.

   </details>

2. <!-- q: exact id="d5f3e722" answer="5" -->
   The non-bridging list names structs, enums with associated values, generics, protocols with associated types, and tuples. How many kinds does that list name?

   <details><summary>Answer</summary>

   $5$ kinds — exactly the list in the question, counted as written.

   </details>

3. <!-- q: gap id="178a992a" answers="3" -->
   An `any` existential allocates a box for values larger than ___ words.

   <details><summary>Answer</summary>

   $3$ words. Values of $3$ words or fewer sit inline in the model; larger values are boxed.

   </details>

4. <!-- q: mcq id="1a56d2e0" -->
   What do `final` and `private` let the compiler do, in this lesson's account?

   - [x] Devirtualise and inline where it otherwise could not
   - [ ] Move dispatch into the Objective-C runtime
   - [ ] Box the value into an existential

   <details><summary>Answer</summary>

   Devirtualise and inline. That is why the notes say to mark classes `final` unless they are designed for subclassing.

   </details>

5. <!-- q: open id="c599bd15" -->
   Why must a debug build never be benchmarked, in this lesson's account?

   <details><summary>Answer</summary>

   Model answer: a debug build runs with `-Onone`, no optimisation, so its timings say nothing about the release program — and whole-module optimisation, where much of the release speed comes from, is absent. The notes put the debug-to-release difference at often an order of magnitude, as a labelled reference claim, so timings must come from a release build profiled on the target.

   </details>

6. <!-- q: exact id="5bb4e260" answer="3" -->
   The build-settings list names `-Onone`, `-O`, and `-O` with whole-module optimisation. How many settings is that?

   <details><summary>Answer</summary>

   $3$ settings — debug without optimisation, release, and release with cross-file inlining.

   </details>

## Check your understanding: worked problems
<!-- bite: 266b198f-fdec-4e7e-bbc6-f7239197f341 -->

1. <!-- q: exact id="8c8301d4" answer="3" -->
   A programme computes the square root of $9.0$ from the C library and compares it for equality with $3.0$. What should the modelled comparison hold as?

   <details><summary>Answer</summary>

   $3$ is the modelled root — the whole-number case beside the Step 1 programme's $1.41$ to $1.42$ comparison for the root of $2$.

   </details>

2. <!-- q: exact id="37439af6" answer="1" -->
   A single existential value occupies $5$ words, above the $3$-word threshold from this lesson. How many boxes should the model allocate for that one value?

   <details><summary>Answer</summary>

   $1$ box — $5 > 3$, so the stated rule boxes it, as the $4$-word case in the lesson is boxed.

   </details>

3. <!-- q: exact id="793b0b06" answer="4" -->
   Four `@objc dynamic` calls are modelled at one message-send hop each, against zero hops for direct calls. How many modelled hops is that in all?

   <details><summary>Answer</summary>

   $4$ modelled hops — one per dynamic call, the count Worked example 3 traces with $3$ calls.

   </details>

4. <!-- q: open id="34c45468" -->
   A mobile app feels slow while decoding a $4000$px image on the main thread, and a teammate proposes tuning existential boxing first. Predict, from this lesson, the order the work should actually happen in and the first tool to reach for.

   <details><summary>Answer</summary>

   Model answer: profile first with Instruments' Time Profiler on a release build, because image decoding, main-thread I/O and network round trips dominate a mobile app — the $4000$px decode on the main thread is the bottleneck to fix before any boxing micro-optimisation, which is usually not what is slow at all.

   </details>

## Practice — independent task
<!-- bite: 94e10189-f8c3-4f05-8b71-90f7d0aef14f -->

1. Write the Step 1 programme on your own machine. Predict the printed line on paper first, then run the programme and compare.
2. On paper, list the $5$ non-bridging kinds and mark which of three modelled kinds — an `@objc` class, a struct and a tuple — bridges. Then check your marks against Worked example 1.

**Done when** the programme's printed line matches your prediction — `true` by the modelled bounds — and you can name the $1$ bridging kind of the $3$ modelled plus the $5$ kinds that never bridge, without running anything.

## Tradeoffs, limits and extensions
<!-- bite: 68502261-eff4-4777-93a0-566ab838eec2 -->

The bargain is stated in the original notes and kept whole: Swift is fast by default if you use value types and `final`, and quietly slower every time you reach for dynamic behaviour — reference counting, existential boxing and dynamic dispatch each individually small, collectively significant, yet almost never what is actually slow in an app, so profile before you act. Interop buys its crossings honestly. `@objc` costs a message-send shape and defeated inlining, and buys the runtime features — selectors, KVO, older delegate protocols — that require it; the `Unsafe` doorway into C buys direct calls with no wrapper, and pays with the safety guarantees, which the scoped-closure pattern bounds. Optimisation settings frame the rest: whole-module optimisation is where much release speed comes from, and a debug build's timings are evidence about nothing. Every figure in this lesson is a counted shape in a model, never a measured number — the measurement discipline (release build, named workload, your target, Time Profiler) is the extension that turns shapes into conclusions.

## Before moving on
<!-- bite: 258b9a7a-f4d6-4228-bb47-024773f3eb8b -->

The Swift conversion is now complete: lessons 01–12 in this subject now all carry the teaching shape, ending here at the boundary with older code and at the costs that profiling, not guessing, assigns. What comes next for this subject is the beast-tier phase of the languages thread — the depth pass that follows conversion — and its honest starting point is that no Swift capstone and no Swift interview bank exist yet: [[languages/projects|Languages projects]] lists project ideas for the other language subjects and holds no Swift entry to build on. So the next Swift work is to create that capstone and interview bank, not to pretend they are here.

**Next:** [[languages/projects|Languages — Projects]] — the complete conversion's hand-off into the beast-tier phase, where a Swift capstone and interview bank are still to be built.

## Related
<!-- bite: 989bea40-0a1f-4ca2-8699-5dbf50a5c74d -->
- [[languages/08-swift/02-values-references-and-optionals|value types]] · [[languages/08-swift/04-protocols-and-generics|`some` vs `any`]]
- [[languages/08-swift/03-memory-and-arc|ARC]] — the counting cost
- [[languages/04-c/index|C]] — the interop target
- [[mobile/11-performance-and-battery|mobile performance]] — what actually matters in an app

## About this lesson
<!-- bite: fca4982f-8ce3-4151-86ad-43e6634cae41 -->

- **Not run yet:** no Swift compiler exists on the authoring machine (one bounded recheck: `which swift swiftc` found nothing; `/usr/bin/swift*`, `/opt/swift*/usr/bin/swiftc` and `~/.swiftly/bin/swift` do not exist; nothing was installed or downloaded), so the Step 1 programme and every trace above are what they should print or return, modelled in `scripts/diagrams/swift_course.py` (the root of $2$ between $1.41$ and $1.42$; $1$ of $3$ modelled kinds bridging against $5$ listed non-bridging kinds; $2$ pointer lifetime states, valid inside the closure and invalid escaped; $3$ costs in order; $0$ modelled hops for $3$ direct calls against $3$ for $3$ dynamic calls; the $3$-word boxing threshold with $3$ boxes modelled against $0$; copy sizes $1$, $2$, $3$ and $4$ summing to $10$ modelled copies, with a $4$-item reservation needing $0$ modelled reallocations; $3$ optimisation flags, $7$ practical rules and $3$ mobile dominators counted) — asserted there before drawing, not observed Swift behaviour. Bridging reach, dispatch and devirtualisation behaviour, whole-module optimisation effects, the order-of-magnitude debug warning and boundary-cost magnitudes stay labelled reference at the originals' depth — measured nowhere here, to be profiled on the learner's target — and no performance number is invented anywhere in the lesson. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/08-swift/06-error-handling|lesson 06]]–[[languages/08-swift/09-codable-and-json|lesson 09]]'s risks, ahead of any interop or profiling fixture.
- **Level:** Advanced. Part of [[languages/08-swift/index|Swift]]: Objective-C and C interop, and where Swift's costs actually are — the last lesson of the subject's conversion. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Swift subject's pre-conversion lesson 12 notes and subject page (reference, Aug 2026).
