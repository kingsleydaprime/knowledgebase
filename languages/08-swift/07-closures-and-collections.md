---
id: 873b7be8-07be-4c4b-b1ea-acb3fb5bddb7
---

# Closures and Collections

**A closure is code stored as a value, and a collection holds many values for it to work through.**

## Before you start
<!-- bite: 6981c4b1-39d6-426e-8de1-2f0844369c2c -->

You should already be able to say what a protocol extension gives every conformer from [[languages/08-swift/04-protocols-and-generics|04 — Protocols and Generics]], and why a stored closure capturing `self` strongly can keep an object alive from [[languages/08-swift/03-memory-and-arc|03 — Memory and ARC]].

After this lesson you will be able to:

1. Read the four spellings of the same `sorted` closure, from types written out to `$0` shorthand.
2. Trace `map`, `filter`, `reduce`, grouping and `compactMap` over three concrete users.
3. Say what eager evaluation costs, what `.lazy` changes in the model, and when not to ask for it.
4. Distinguish a non-escaping closure from a stored escaping one, and a by-reference capture from a capture-list snapshot.

Every trace here is modelled in Python beside the rule it illustrates — storage and complexity mechanics are stated language rules, and the Swift snippets are written-not-run (see "About this lesson").

## What closures and collections are
<!-- bite: e29d4366-14ed-4906-8e5d-4893af2326b7 -->

[[languages/08-swift/06-error-handling|Lesson 06]] ended on the small block handed to `sorted`, `map` and a download-finished callback. But what is that block, as a value in its own right? It is a closure: a named-nowhere piece of code, with the variables it needs captured around it, passed where a function would go. And what is it handed? Usually a collection — an array, a dictionary, a set — through the operations every `Sequence` gets for free. Sorting chats by time and running code when a download finishes are the same shape: a block of code, and a pile of values for it to work through.

## Think of it like this
<!-- bite: 13a18c50-64de-43fd-9b38-9a1178a54bc6 -->

Think of a recipe card you can hand to a cook, with the ingredients you mean already circled on it. "Sort these parcels by weight" is the pile; the card is the little instruction that travels with the job and says what "sorted" means here. A collection is the pile kept in one labelled place, and a closure is the card: passed around, stored in a drawer for later, or used once on the spot.

**Where the analogy stops working.** A recipe card's circled ingredient is fixed ink. A closure captures variables, not copies — unless a capture list says otherwise — so the circled value can change underneath the card between writing it and running it. And a card stored for later outlives the job it was handed in, which is exactly where the escaping rules and the retain-cycle warning come from.

## Where we stopped
<!-- bite: 09f34403-dd30-4afa-8edf-9057ff347911 -->

The LoadState snippet from [[languages/08-swift/05-enums-and-pattern-matching|lesson 05]] is the thread so far, reached by name; this lesson adds standalone snippets of its own — the priced-items sorting programme, the users collection-operations fragment, the laziness pair and the capture programme. No cumulative project folder was invented for them. A snippet shown in full is a whole programme; a snippet leaning on types defined elsewhere — `Item`, `User`, `hugeArray`, the expensive transform — is labelled a fragment. Outputs are what each snippet should print or return, modelled in `scripts/diagrams/swift_course.py`; nothing here was run on the authoring machine.

## Terms used in this lesson
<!-- bite: d62411fe-b900-4647-9558-ba2b258f3329 -->

1. **Closure**: A small block of code treated as a value — stored in a variable, passed as an argument, returned from a function.
2. **Trailing closure**: The spelling where a closure that is the last argument moves outside the parentheses, as in `items.sorted { ... }`.
3. **Shorthand argument**: The `$0`, `$1` spelling of a closure's arguments, numbered from zero, used when argument types are inferred.
4. **Escaping closure**: A closure that outlives the call it was passed to — stored, or handed on to later work — marked `@escaping` at the parameter.

## Terms used in this lesson: capture and iteration
<!-- bite: 502ef365-03b9-414a-b4c2-e906c68ec249 -->

5. **Non-escaping closure**: The default. The closure runs inside the call it was passed to and is not kept afterwards.
6. **Capture list**: The bracketed list at a closure's head, as in `[x]` or `[weak self]`, naming how each captured variable is held.
7. **`Sequence` and `Collection`**: The two iteration protocols. A `Sequence` can be iterated once; a `Collection` can be iterated repeatedly and has a count and indices.
8. **Lazy chain**: A chain of operations prefixed with `.lazy`, which pulls elements only as they are needed instead of doing all the work up front.

## Closure syntax, from verbose to idiomatic
<!-- bite: 0864a1a3-44ee-4261-9d17-86f69223ca89 -->

```swift
items.sorted(by: { (a: Item, b: Item) -> Bool in return a.price < b.price })
items.sorted(by: { a, b in a.price < b.price })       // types inferred, return implicit
items.sorted { a, b in a.price < b.price }            // trailing closure
items.sorted { $0.price < $1.price }                  // shorthand arguments
```

**All four are the same code.** The last is idiomatic — and `$0`/`$1` is the thing that makes Swift look unreadable to newcomers and completely natural after a week.

**Trailing closure syntax** is why SwiftUI reads the way it does: when the last parameter is a closure, it moves outside the parentheses.

## Step 1: predict the sorted names
<!-- bite: 459f9180-3f41-4820-b77a-320557e036f8 -->

Write the sorting snippet as a whole programme — three items named `"b"`, `"a"` and `"c"` priced $20$, $10$ and $30$ — and predict the three printed lines before you look at the code:

## Step 1: the programme
<!-- bite: 87923ea9-9786-4644-9ea2-68d947c762ea -->

```swift
struct Item { let name: String; let price: Int }
let items = [Item(name: "b", price: 20), Item(name: "a", price: 10), Item(name: "c", price: 30)]
let sortedItems = items.sorted { $0.price < $1.price }
for item in sortedItems { print(item.name) }
var count = 0
let increment = { count += 1 }
increment()
increment()
print(count)
var x = 0
let printX = { [x] in print(x) }
x = 99
printX()
```

**Done when** the programme should print `a`, `b` and `c` on their own lines, then `2`, then `0` — written-not-run here, so on your machine the lines either match that or they do not, and the last two lines are the capture lesson in miniature: a shared variable counted to $2$, a snapshotted one still reading $0$.

## The collection operations
<!-- bite: 06b49e1e-f33c-4409-9ce9-964f2d9e3877 -->

```swift
let names   = users.map(\.name)                        // key-path shorthand
let adults  = users.filter { $0.age >= 18 }
let total   = prices.reduce(0, +)
let byCity  = Dictionary(grouping: users, by: \.city)
let first   = users.first { $0.isAdmin }               // Optional
let sorted  = users.sorted { $0.age < $1.age }
let flat    = nested.flatMap { $0 }
let valid   = strings.compactMap(Int.init)             // map + drop nils
```

**`compactMap` is the one to know** — map and discard failures in one pass. `["1", "x", "3"].compactMap(Int.init)` gives `[1, 3]`.

**`Dictionary(grouping:by:)`** replaces a surprising amount of manual loop code.

**Key paths (`\.name`)** work anywhere a closure taking one argument and reading a property would.

## The collection operations: three users
<!-- bite: 1a5ef658-77f5-4cdf-ae9c-31a9e001ddd5 -->

This fragment leans on `users`, `prices`, `nested` and `strings` defined elsewhere, so it stays a labelled fragment. Modelled over three users — Ada, $30$, Lagos, admin; Bayo, $17$, Abuja, not admin; Kemi, $18$, Lagos, not admin — the operations settle as follows. `map` reads the three names in order. `filter` keeps Ada and Kemi, the $2$ users aged $18$ or over, and drops Bayo. Over prices $12$, $30$ and $8$, `reduce(0, +)` totals $50$. Grouping by city gives $2$ keys: Lagos with Ada and Kemi, Abuja with Bayo alone. The first admin is Ada. Sorting by age gives Bayo, Kemi, Ada. Flattening `[[1, 2], [3]]` gives `[1, 2, 3]`, and `compactMap` over `["1", "x", "3"]` gives `[1, 3]`, the two valid numbers with the failure discarded.

## Laziness
<!-- bite: 7b39f15a-2cc5-4899-9ff6-0cc310c3c48c -->

```swift
let result = hugeArray.map(expensive).filter(test).first
// ↑ maps EVERY element, then filters ALL of them, then takes one

let result = hugeArray.lazy.map(expensive).filter(test).first
// ↑ evaluates only until the first match
```

**Swift's collection operations are eager by default.** `.lazy` makes the chain pull-based. **Worth reaching for on large collections with expensive transforms**, and unnecessary otherwise — laziness has its own overhead.

## Laziness: counting the pulls
<!-- bite: dd69632f-6953-4e12-8909-3b876a84a447 -->

Modelled by counting calls to the expensive transform over six inputs holding $1$ through $6$, taking the first even result. Eager evaluation maps all $6$ inputs first, then filters, then takes one — $6$ transform calls. Lazy evaluation pulls one input at a time: $1$ is transformed and skipped, $2$ is transformed, matches, and the chain stops — $2$ transform calls. The counts are the modelled part; that `.lazy` switches the chain to pull-based evaluation is the stated rule the counts illustrate, labelled as such.

## Escaping closures
<!-- bite: e48fc17f-9c4b-43ed-b2f5-bde4099f86da -->

```swift
func run(_ work: () -> Void) { work() }                 // non-escaping (default)
func store(_ work: @escaping () -> Void) { saved = work }  // outlives the call
```

**`@escaping` means the closure is kept beyond the function's return** — stored, or passed to async work. That's exactly when it can create a retain cycle, which is why `@escaping` is the signal to think about `[weak self]` → [[languages/08-swift/03-memory-and-arc|ARC]].

**Non-escaping is the default and it's faster** — the compiler can stack-allocate it.

## Escaping closures: the two states
<!-- bite: 66663e6b-5147-4039-98db-f9e3935b9ac1 -->

Modelled as states, not storage mechanics. A non-escaping closure runs during the call and is then gone: one run, nothing stored, call count $1$. An escaping closure is stored and runs afterwards: after storing, the count is still $1$, and calling the stored closure later takes it to $2$. That stored life is the whole point of `@escaping` — and the whole risk, since a stored closure that grabs `self` strongly is the [[languages/08-swift/03-memory-and-arc|lesson 03]] cycle wearing a closure's clothes. The stack-allocation speed claim above is a stated rule at the originals' depth; the run-now versus run-later states are the modelled part.

## Seeing capture and escaping
<!-- bite: 5d3e4fc8-abc7-4430-987a-1d35348dc66c -->

One picture for the lesson: the three sorted items, both capture behaviours, the two escaping states, and the lazy pull count:

![Closure capture and escaping traced: three items sorted by price read a b c with shorthand arguments, a captured counter increments by reference to 2, a capture list snapshot stays 0 after the variable becomes 99, a non-escaping closure runs inside the call and is not stored, a stored escaping closure runs later, and a lazy chain pulls 2 inputs where eager mapping pulls all 6](images/sw-closure-escape.svg)

## Capture semantics
<!-- bite: 1f37088b-b3ad-455a-bef7-4851a7b4a320 -->

```swift
var count = 0
let increment = { count += 1 }      // captures by REFERENCE
increment(); increment()
print(count)                        // 2

var x = 0
let printX = { [x] in print(x) }    // captures the VALUE at creation time
x = 99
printX()                            // 0
```

**Closures capture variables, not values, unless you use a capture list.** The `[x]` form snapshots.

## Capture semantics: what changed underneath
<!-- bite: 82a4e24b-7320-4215-8e8a-05bb4d497717 -->

Read the two halves against each other. `increment` was written while `count` was $0$, but it captured the variable itself, so two calls move the shared variable to $2$ and the print reads what is there now. `printX` was written with a capture list, so it froze a copy when it was created: the variable later becomes $99$, and the closure still prints its snapshot, $0$. The Step 1 programme prints exactly those two numbers, modelled in the diagram script. The same bracketed list is where `[weak self]` loosens a stored closure's grip in [[languages/08-swift/03-memory-and-arc|lesson 03]] — here it is doing the plainer job of taking a snapshot on purpose.

## The important protocols
<!-- bite: 4774c332-d16a-42e7-b60b-4b3ea7fe6aeb -->

```swift
Sequence        // can be iterated once
Collection      // can be iterated repeatedly, has count and indices
```

Conform to `Sequence` and you get `map`, `filter`, `reduce`, `first(where:)` and the rest **free** — that's protocol extensions doing the work → [[languages/08-swift/04-protocols-and-generics|protocols]].

**Complexity is worth knowing:** `Array` index access is O(1) but `insert(at: 0)` is O(n). `Set` and `Dictionary` are O(1) average. **`Array.contains` is O(n)** — if you're calling it in a loop, you want a `Set` → [[dsa/index|DSA]].

## Complexity: modelled scans, stated costs
<!-- bite: 2f8ce443-7a8f-4010-976e-4891384dfc6e -->

Separate the two kinds of claim. The costs in the bite above — $O(1)$ subscript access on an `Array`, $O(n)$ insertion at the front, $O(1)$ average for `Set` and `Dictionary` lookups, $O(n)$ for `Array.contains` — are stated reference figures at the originals' depth, carried as rules to look up rather than measurements from this machine. The modelled part is only the counting shape underneath the last one: scanning `[10, 20, 30]` for $30$ takes $3$ comparisons, and scanning for a missing $99$ also takes all $3$. That is the linear scan `contains` pays for every time, which is the lesson's reason for reaching for a `Set` inside a loop.

## Strings are not arrays
<!-- bite: 2ac93815-68f0-499e-a1e4-6739743e6dab -->

```swift
let s = "héllo"
s.count            // 5  — but this is O(n), not O(1)
s[0]               // ❌ doesn't compile
s[s.startIndex]    // ✅
```

**Swift strings are collections of grapheme clusters**, not bytes or code points — so `"👨‍👩‍👧"` has `count == 1`, which is correct and surprises everyone. **The price is no integer subscripting and O(n) counting**, which is a deliberate trade for Unicode correctness.

For heavy text processing, work with `s.utf8` or index-based traversal rather than repeatedly converting.

## Strings are not arrays: counting clusters
<!-- bite: 4113d554-0082-44c0-98c6-73303062a742 -->

Modelled as cluster lists. The hello word holds $5$ clusters — `h`, `é`, `l`, `l`, `o` — so its count is $5$, matching the fragment above. The family emoji is modelled as a $1$-item cluster list, while the same string holds $5$ code points in the Python model: the contrast is the stated grapheme rule illustrated, not a Swift count observed from a run. Integer subscripting is refused as a stated rule — `s[0]` does not compile — which is why the fragment reaches for `s.startIndex`. The $O(n)$ counting cost is likewise a stated rule: a count that must walk the clusters cannot be a stored number read in $O(1)$.

## Autoclosures: a named gap
<!-- bite: 2d5bf32b-7d84-410e-8ed2-551e77f2494f -->

One spelling this lesson does not teach, named honestly rather than passed over: a parameter can be marked so the caller passes an expression that is wrapped and evaluated only when needed. These notes do not cover autoclosures beyond naming them here as labelled reference, nothing in this lesson depends on them, and the mechanism is not modelled. If you meet the spelling in everyday function signatures, treat it as this gap, not as a closure you were taught.

## Key insight
<!-- bite: 983cd539-fb66-42bf-85ab-325667409a65 -->

**Swift's functional operations come free from protocol extensions on `Sequence`**, which is protocol-oriented design paying off visibly. The syntax compresses aggressively — `$0`, trailing closures, key paths — and that compression is what makes SwiftUI readable, so learning to read it is worth the early discomfort.

## The Swift in this lesson
<!-- bite: a9604337-4b4f-400b-9ed3-34b33e4234b2 -->

1. **Four spellings, one closure**: verbose types, inferred types, trailing closure, then `$0`/`$1` shorthand — all four sorting three items to `a`, `b`, `c` in the model.
2. **Operations over three users**: names mapped, $2$ adults kept, prices totalling $50$, $2$ city groups, first admin Ada, ages sorted Bayo–Kemi–Ada, flattened `[1, 2, 3]`, compacted `[1, 3]`.
3. **Eager by default**: the model counts $6$ transform calls eagerly against $2$ pulled lazily until the first match.
4. **Escaping states**: a non-escaping closure runs inside its call and is stored nowhere; an escaping one stored for later takes the modelled count from $1$ to $2$ when finally called.
5. **Capture**: by reference the shared counter reaches $2$; by capture-list snapshot the frozen value stays $0$ after the variable becomes $99$.
6. **Costs and strings as stated rules**: $O(1)$ average dictionary and set lookups against an $O(n)$ linear `contains` scan taking $3$ modelled comparisons, and a grapheme-counted string — $5$ clusters for the hello word, $1$ for the family emoji — with no integer subscripting.

## Worked example 1: sorting three priced items
<!-- bite: c508a755-72a4-4b47-80eb-b7026765ac7e -->

Run the Step 1 items, `b` at $20$, `a` at $10$ and `c` at $30$, through the shorthand comparator, one comparison shape at a time:

1. **Read the shorthand.** `$0.price < $1.price` asks whether the first item's price is less than the second's — the same question the verbose spelling asks with types written out.
2. **Pairwise order.** $10$ settles before $20$, and $20$ before $30$, so the ascending order is `a`, `b`, `c`.
3. **Print.** The loop prints each name on its own line: `a`, then `b`, then `c`.

**Answer:** `a`, `b`, `c` — $3$ items, ascending by price, modelled in the diagram script.

## Worked example 2: operations on three users
<!-- bite: 1b927c5b-a98e-470e-b659-7b48532e81d7 -->

Work the three modelled users — Ada ($30$, Lagos, admin), Bayo ($17$, Abuja), Kemi ($18$, Lagos) — through the operations, one at a time:

1. **Map the names.** `\.name` reads each user's name in order: Ada, Bayo, Kemi.
2. **Filter the adults.** Ages $30$ and $18$ satisfy age $\ge 18$; $17$ does not. Kept: $2$ users, Ada and Kemi.
3. **Total the prices.** Over $12$, $30$ and $8$: $12 + 30 = 42$, then $42 + 8 = 50$.
4. **Group by city.** Lagos collects Ada and Kemi; Abuja collects Bayo. Keys: $2$.
5. **First admin.** Ada is first with `isAdmin` true, so the optional holds Ada.

**Answer:** names in order, $2$ adults, total $50$, $2$ city groups, first admin Ada — each result read off the same three rows, modelled in the diagram script.

## Worked example 3: reference against snapshot
<!-- bite: 5b5c59a9-27cc-4bb3-914e-c186fe4a3c56 -->

Run the two capture halves, one call at a time:

1. **By reference, first call.** `increment` captures the variable `count` itself, so the first call moves the shared value from $0$ to $1$.
2. **By reference, second call.** The same shared variable moves from $1$ to $2$, and `print(count)` reads $2$.
3. **Snapshot at creation.** `[x]` copies the value $0$ into the closure when it is created.
4. **Variable moves on.** `x` becomes $99$, but the snapshot is a separate copy.
5. **Snapshot runs.** `printX()` prints its copy: $0$.

**Answer:** $2$ for the shared variable, $0$ for the snapshot — capture variables by default, values only through a capture list.

## Worked example 4: six pulls eager, two lazy
<!-- bite: 379f701c-54ae-46f3-9020-9438ca550f78 -->

Take inputs $1$ through $6$ through an expensive transform and a first-even test, counting transform calls:

1. **Eager mapping.** `map` transforms every input before anything else happens: $6$ calls.
2. **Eager result.** Filtering the six mapped values and taking the first gives the same $20$ — the work already happened.
3. **Lazy first pull.** Pull $1$, transform it ($1$ call), test fails, pull on.
4. **Lazy second pull.** Pull $2$, transform it ($2$ calls), test passes, stop. Inputs $3$ through $6$ are never touched.

**Answer:** $6$ transform calls eager against $2$ lazy, for the same first result — the modelled pull counts behind the stated `.lazy` rule.

## Common pitfalls and traps
<!-- bite: b2d05680-c346-4a61-8178-f27517de295e -->

1. **Reading `$0` past two arguments.** The shorthand compresses beautifully for one or two arguments and turns to soup beyond that; name the arguments instead.
2. **Storing an escaping closure that grabs `self` strongly.** `@escaping` is the signal to think about `[weak self]` — a stored closure is exactly where the [[languages/08-swift/03-memory-and-arc|lesson 03]] cycle forms.
3. **Assuming a capture copies.** Closures capture variables by default, so a closure read later sees the later value — the counter reaching $2$ — unless a capture list snapshots it.
4. **Reaching for `.lazy` on a small collection.** Laziness has its own overhead; it pays on large collections with expensive transforms, which is the only case the notes recommend.
5. **Subscripting a string by integer, or re-counting it in a loop.** `s[0]` does not compile, and `count` walks the clusters at $O(n)$ as a stated rule — traverse once, or work with `s.utf8`.

## Check your understanding
<!-- bite: f0266d61-5657-4ff1-a691-d8f05bbedf8c -->

Try each one before you open the answer.

1. <!-- q: mcq id="41e359b1" -->
   `items.sorted { $0.price < $1.price }` uses which two spellings at once?

   - [ ] A key path and a capture list
   - [x] A trailing closure and shorthand arguments
   - [ ] An escaping closure and a lazy chain

   <details><summary>Answer</summary>

   Trailing closure — the closure sits outside the parentheses as the last argument — and `$0`/`$1` shorthand for its two arguments.

   </details>

2. <!-- q: exact id="a36c8cde" answer="2" -->
   Three users are aged $30$, $17$ and $18$, and adults are kept with `age >= 18`. How many users does the filter keep?

   <details><summary>Answer</summary>

   $2$ kept — $30$ and $18$ pass, $17$ does not.

   </details>

3. <!-- q: gap id="e633bff1" answers="snapshot" -->
   A closure written `{ [x] in print(x) }` prints the ___ of `x` taken when the closure was created.

   <details><summary>Answer</summary>

   A snapshot. The capture list copies the value at creation, so a later assignment to `x` does not reach it.

   </details>

4. <!-- q: mcq id="34a2a88e" -->
   A closure is passed to a function that runs it immediately and keeps nothing. Which kind is it, by default?

   - [x] Non-escaping
   - [ ] Escaping
   - [ ] Lazy

   <details><summary>Answer</summary>

   Non-escaping is the default: used inside the call, stored nowhere afterwards. `@escaping` marks the stored, outliving kind.

   </details>

5. <!-- q: open id="a413ac70" -->
   Why does this lesson say `s[0]` does not compile on a Swift string, and what does it reach for instead?

   <details><summary>Answer</summary>

   Model answer: strings are collections of grapheme clusters, not integer-addressed arrays, so integer subscripting is refused as a stated rule. The fragment reaches for `s[s.startIndex]` instead.

   </details>

6. <!-- q: exact id="ac7b60e1" answer="2" -->
   `Dictionary(grouping:by:)` groups three users into Lagos (Ada, Kemi) and Abuja (Bayo). How many keys does the dictionary hold?

   <details><summary>Answer</summary>

   $2$ keys — Lagos with $2$ users and Abuja with $1$.

   </details>

## Check your understanding: worked problems
<!-- bite: 05df19e2-f65e-4a4d-bfce-9c827bbf39e4 -->

1. <!-- q: exact id="9e1e7d06" answer="2, 4" accept="2, 4|[2, 4]" -->
   `["2", "no", "4"].compactMap(Int.init)` maps each string to a number and drops the failures. What should the result be?

   <details><summary>Answer</summary>

   `[2, 4]` — the two parseable strings survive, and `"no"` is discarded in the same pass.

   </details>

2. <!-- q: exact id="2303ae76" answer="0" -->
   `var y = 7`, then `let showY = { [y] in print(y) }`, then `y = 8`, then `showY()`. What should print?

   <details><summary>Answer</summary>

   $7$ — the capture list snapshot froze `y` at creation, modelled the same way as the lesson's $0$ snapshot.

   </details>

3. <!-- q: exact id="9a26770f" answer="2" -->
   A lazy chain pulls inputs $5$, $6$, $7$, $8$ from a large collection, transforms each pulled input, and stops at the first even result. How many transforms should run?

   <details><summary>Answer</summary>

   $2$ transforms — $5$ is pulled, fails the test, then $6$ passes and the chain stops, the modelled shape of the lesson's $2$-pull trace.

   </details>

4. <!-- q: open id="987417c0" -->
   Users are Ada (age $44$), Bayo (age $15$) and Kemi (age $19$). Predict, from this lesson, the order `sorted { $0.age < $1.age }` returns them in and how many the `age >= 18` filter keeps.

   <details><summary>Answer</summary>

   Model answer: ascending age gives Bayo, Kemi, Ada; the filter keeps the $2$ users aged $18$ or over, Kemi and Ada, following the same traced operations as Worked example 2.

   </details>

## Practice — independent task
<!-- bite: 11bf41df-2d62-4c39-b1c3-94d1c99fd18f -->

1. Add a fourth item priced $5$ to the Step 1 programme and predict the four printed names on paper first, then run and compare.
2. Change the snapshot half so the capture list is removed, predict the last printed line, then run and compare.

**Done when** both predictions match what the programmes should do — the new item first in the sorted names, and the uncaptured closure printing the later value instead of the snapshot — and you can count the eager and lazy pulls for a first match at the second input without running anything.

## Tradeoffs, limits and extensions
<!-- bite: 3a481ec6-60eb-4a5d-84ba-bb1f3897f1a5 -->

The bargain is stated in the original notes and kept whole: protocol extensions hand every `Sequence` the full operation set, so one conformance buys `map`, `filter`, `reduce` and the rest, and the compressed spellings — trailing closures, `$0`, key paths — are what make SwiftUI read the way it does. The price is paid in readability at first and in honesty about evaluation: the operations are eager by default, so a chain that maps everything to keep one value does work nobody asked for, and `.lazy` fixes that at its own overhead, worth paying only on large collections with expensive transforms. Escaping is the other honest price: the moment a closure outlives its call it can hold `self` in a cycle, which is why `@escaping` is the signal to reach for `[weak self]`. Around the edges, the complexity figures are stated reference rules — $O(1)$ average lookups, $O(n)$ front insertion and linear `contains` — and the string trade is deliberate: grapheme correctness bought with no integer subscripting and linear counting.

## Before moving on
<!-- bite: 12011f62-058f-4cea-a80b-14b24af1799d -->

Closures can now be read, collections can be worked without loops, and capture is a choice rather than a surprise. One question remains underneath every snippet so far: when a type is written down, who gives its values their starting data, and what stops half-built values from escaping? That is the next lesson's whole subject.

**Next:** [[languages/08-swift/08-structs-classes-and-initialisation|08 — Structs, Classes and Initialisation]]. The initialiser rules, property observers, and what `@State` actually is.

## Related
<!-- bite: 5b939614-9154-4920-89ec-2f38ec05aa3a -->
- [[languages/08-swift/04-protocols-and-generics|protocols]] — where these methods come from
- [[languages/08-swift/03-memory-and-arc|ARC]] — closures and retain cycles
- [[dsa/index|DSA]] — the complexity behind the collections

## About this lesson
<!-- bite: 3c6da169-f6dc-4114-8638-0e6a988f3ac6 -->

- **Not run yet:** no Swift compiler exists on the authoring machine (one bounded recheck: `which swift swiftc` found nothing; `/usr/bin/swift*`, `/opt/swift*/usr/bin/swiftc` and `~/.swiftly/bin/swift` do not exist; nothing was installed or downloaded), so the sorting programme and every trace above are what they should print or return, modelled in `scripts/diagrams/swift_course.py` (three items sorting to `a`, `b`, `c`; three users mapping to Ada–Bayo–Kemi, filtering to $2$ adults, grouping into $2$ cities with Ada first admin, sorting Bayo–Kemi–Ada, flattening to `[1, 2, 3]`; `compactMap` giving `[1, 3]`; prices totalling $50$; eager $6$ transform calls against lazy $2$; non-escaping run-in-call against escaping stored-then-called taking the count $1 \to 2$; capture by reference reaching $2$ against a snapshot staying $0$ after the variable becomes $99$; a modelled `contains` scan taking $3$ comparisons; string cluster lists of $5$ and $1$) — asserted there before drawing, not observed Swift behaviour. The escaping storage and stack-allocation claims, the $O(1)$/$O(n)$ complexity figures, integer-subscript refusal and $O(n)$ string counting are stated as language or reference rules, and autoclosures are named only as a labelled gap, not modelled. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/08-swift/06-error-handling|lesson 06]]–[[languages/08-swift/09-codable-and-json|lesson 09]]'s risks, ahead of any Codable fixture.
- **Level:** Intermediate. Part of [[languages/08-swift/index|Swift]]: the `$0` syntax that makes SwiftUI readable, laziness, `@escaping`, and why strings are not arrays. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Swift subject's pre-conversion lesson 07 notes and subject page (reference, Aug 2026).
