---
id: 6d0db5ce-73ca-41a8-aa73-8c51684e24f4
---

# Error Handling

**Error handling is how a program notices that something went wrong, carries that failure as a value, and decides, in the open, what to do about it.**

## Before you start
<!-- bite: b3258eb3-9de2-46f0-b86e-47b2912d87ba -->

You should already be able to write an enum with associated values and an exhaustive `switch` from [[languages/08-swift/05-enums-and-pattern-matching|05 — Enums and Pattern Matching]], and say what an optional's nil arm demands from [[languages/08-swift/02-values-references-and-optionals|02 — Values, References and Optionals]].

After this lesson you will be able to:

1. Write a throwing function whose failures are enum values conforming to `Error`.
2. Read a `do`/`catch` block branch by branch, including a `where` clause that lets a case fall through.
3. Choose honestly between `try`, `try?` and `try!`, and say what each one costs.
4. Explain `defer`, typed throws, and why programmer errors crash instead of throwing.

Every trace here is modelled in Python beside the rule it illustrates — the `try!` crash shape and the typed-throws exhaustiveness are stated language rules, and the Swift snippets are written-not-run (see "About this lesson").

## What error handling is
<!-- bite: 1749ade7-df9a-42dd-b6de-348a06e21d73 -->

[[languages/08-swift/05-enums-and-pattern-matching|Lesson 05]] gave a failure a shape: `.failure` could carry an error and a retry flag, and the switch had to face it. But what happens at the exact moment an operation cannot finish — the network is down, the login is refused, the id is not in the cache? Swift's answer is to make that moment visible in the spelling of the code. A function that can fail is marked `throws`, every call to it is marked `try`, and the failure travels back as an ordinary value that a `catch` pattern names and handles.

## Think of it like this
<!-- bite: 3891c163-1eb6-4d42-b093-b3576e9fef58 -->

Think of handing a form in at a counter. The clerk does not quietly bin it if a box is empty or a signature is missing. She hands it back with a slip saying exactly what is wrong — "no such account", "server busy, try again" — and you decide what to do next. Swift errors are that slip: the failure is carried back to the caller as a value, and nobody is allowed to pretend the handing-in went smoothly.

**Where the analogy stops working.** A clerk can be overlooked, and a paper slip can be binned at the counter. The compiler cannot be overlooked: a `throws` call without `try`, and a `try` with no `do`/`catch` or `try?`/`try!` decision behind it, is not a polite warning — the dishonest spellings are the ones that hide the slip, and this lesson names them as such.

## Where we stopped
<!-- bite: d2767cc3-aa22-4603-994d-907504019db1 -->

The LoadState snippet from [[languages/08-swift/05-enums-and-pattern-matching|lesson 05]] is the thread so far, reached by name; this lesson adds standalone snippets of its own — the `NetworkError` fetch programme, the three-`try` fragment, the `defer` fragment and the `AppError` fragment. No cumulative project folder was invented for them. A snippet shown in full is a whole programme; a snippet leaning on types defined elsewhere — `User`, `cache`, `URLSession`, a screen's show functions — is labelled a fragment. Outputs are what each snippet should print or return, modelled in `scripts/diagrams/swift_course.py`; nothing here was run on the authoring machine.

## Terms used in this lesson
<!-- bite: 6c5e3b3d-d78b-4d65-b076-30413dca7006 -->

1. **Error protocol**: The protocol a type conforms to in order to be thrown. In practice the conformer is almost always an enum, so each way of failing is a case.
2. **Throwing function**: A function marked `throws`. It may return normally, or it may exit early by throwing a value.
3. **`do`/`catch` block**: The region that calls throwing code with `try` inside `do`, and handles each failure with a `catch` pattern below it.
4. **`try` spelling**: The marker at a call site. Plain `try` propagates the failure to the caller; `try?` and `try!` are the two other choices, covered below.

## Terms used in this lesson: handling
<!-- bite: 5501d59e-28bf-422f-b6dd-c6ae1364038e -->

5. **Typed throws**: A `throws` annotation naming the exact error type, as in `throws(NetworkError)`. The set of failures is then closed and known to the compiler.
6. **`defer`**: A block registered to run when the current scope exits, however it exits — by return, by throw, or by an early exit.
7. **`LocalizedError`**: The `Error` conformance whose job is the human-readable sentence a user may be shown.
8. **`CancellationError`**: The error thrown when an async task is cancelled, so that awaiting code unwinds instead of carrying on.

## `throws` and `try`
<!-- bite: d86c11ca-af31-47d7-8c8b-b08f294d27a2 -->

```swift
enum NetworkError: Error {
    case notFound
    case serverError(code: Int)
}

func fetch(id: String) throws -> User {
    guard let u = cache[id] else { throw NetworkError.notFound }
    return u
}

do {
    let user = try fetch(id: "1")
} catch NetworkError.notFound {
    showEmpty()
} catch let NetworkError.serverError(code) where code >= 500 {
    showRetry()
} catch {
    log(error)                     // `error` is bound implicitly
}
```

**`try` is required at every call site**, which makes fallibility visible when reading code — unlike Java's unchecked exceptions or Go's easily-ignored second return.

**Errors are just values** — anything conforming to `Error`, usually an enum → [[languages/08-swift/05-enums-and-pattern-matching|enums]].

## `throws` and `try`: reading the catches in order
<!-- bite: c1ea63c1-a7dd-4a93-a605-b89a3aaa5446 -->

The three `catch` branches are tried in order, and order is part of the meaning. A missing id matches the first pattern, `NetworkError.notFound`, and shows the empty state. A server failure binds its `code` in the second branch, but that branch only wins while its `where` clause holds: a server error below $500$ fits the pattern and then falls through. Whatever remains reaches the last `catch`, where the thrown value is bound implicitly as `error` and logged. Modelled once in the diagram script: an id of `"1"` in the cache returns the user, a missing id empties, a $503$ retries, and a $404$ falls through to generic logging.

## Step 1: predict four fetches
<!-- bite: 137c3951-f36a-48dd-be2d-e58ce8e9465c -->

Write the fetch snippet as a whole programme — the cache holds one user, `"Ada"` under id `"1"`, and the server ids are spelled out so the snippet stands alone — and predict all four printed lines before you look at the code:

## Step 1: the programme
<!-- bite: e4893767-c2bb-4434-8f30-6961ba88ef3f -->

```swift
enum NetworkError: Error {
    case notFound
    case serverError(code: Int)
}
let cache = ["1": "Ada"]
func fetch(id: String) throws -> String {
    if id == "s503" { throw NetworkError.serverError(code: 503) }
    if id == "s404" { throw NetworkError.serverError(code: 404) }
    guard let u = cache[id] else { throw NetworkError.notFound }
    return u
}
func attempt(_ id: String) {
    do {
        let user = try fetch(id: id)
        print("user \(user)")
    } catch NetworkError.notFound { print("empty") }
    catch let NetworkError.serverError(code) where code >= 500 { print("retry \(code)") }
    catch { print("log other") }
}
attempt("1"); attempt("9"); attempt("s503"); attempt("s404")
```

**Done when** the programme should print `user Ada`, `empty`, `retry 503` and `log other` — written-not-run here; on your machine the lines either match or not, and a $500$ id should move `log other` to `retry 500`.

## The three `try`s
<!-- bite: 0d0ae3b0-bf46-4ae1-a31e-30258f74f806 -->

```swift
let a = try fetch(id: "1")      // propagate — the caller must handle it
let b = try? fetch(id: "1")     // User? — error DISCARDED
let c = try! fetch(id: "1")     // CRASH on error
```

**`try` is required at every call site**, which makes fallibility visible when reading code.

## The three `try`s: choosing honestly
<!-- bite: d60d2f4f-b3aa-4bf1-a43b-ddc7e0a53cc8 -->

**`try?` is the one to be careful with.** It converts a rich error into `nil`, which is how you get a bug report saying "it just doesn't work" with no diagnostics. Modelled once: a missing id and a $503$ both become nil under `try?`, and nothing in the result says which failure happened — the distinction the `do`/`catch` version above preserved is gone.

**Use `try?` only when you genuinely don't care why it failed** — an optional cache read. **Never for a network call whose failure you'd want to see.**

**`try!` is for genuine impossibilities** — parsing a regex literal you wrote, loading a bundled resource. Same discipline as force-unwrapping. Its failure shape is a stated rule, labelled as such and modelled, not observed: on an error the programme stops there, the way [[languages/08-swift/02-values-references-and-optionals|lesson 02]]'s force-unwrap model raised on nil. If the failure is possible in production, `try!` has turned an expected failure into a crash.

## Seeing the propagation
<!-- bite: 32c936df-3cff-471d-bebf-0501113e0a56 -->

One picture for the lesson: the four modelled fetches, the nil that `try?` leaves behind, the stated crash shape of `try!`, and `defer` closing on the way out:

![Error propagation traced: a fetch for id 1 returns user Ada, a missing id throws notFound into the empty branch, a server code 503 throws into the retry branch and 404 falls through the where clause into generic logging, try question returns nil discarding the error, try exclamation follows the stated crash shape on error, and defer closes the handle on both return and throw](images/sw-error-flow.svg)

## Typed throws (Swift 6)
<!-- bite: f06329cd-1862-4659-a4c0-cabf2b0a7669 -->

Historically `throws` was untyped — a function could throw anything, so `catch` was always partly guesswork. Swift 6 added:

```swift
func fetch(id: String) throws(NetworkError) -> User { ... }
```

Now the compiler knows exactly what can be thrown, and **`catch` can be exhaustive**. **Use it where the error set is genuinely closed and meaningful to callers.** For library boundaries and anything that wraps other errors, untyped `throws` is still right — a typed throw is a public API commitment you have to keep.

Modelled as a set: the closed failures are exactly $2$ — `notFound` and `serverError` — and a handler covering both is exhaustive against that set, while covering one is not. The exhaustiveness itself is a stated compiler rule at the originals' depth; the set is the modelled part.

## `defer`
<!-- bite: 1bbd8c5d-de8e-4f7d-a511-c3a0d3e75af3 -->

Runs when scope exits, however it exits:

```swift
func process() throws {
    let handle = open()
    defer { handle.close() }        // runs on return, on throw, on early exit
    try doWork(handle)
}
```

**Cleanup next to acquisition**, which is the property that makes it reliable. Multiple `defer`s run in reverse order.

Modelled once: two defers registered as close A then close B run as close B then close A, and the same closing runs on the path where the work throws as on the path where it returns — the trace ends with the closes either way.

## What isn't `throws`
<!-- bite: a9ce3d86-3491-4e99-9fc9-0475d4167f18 -->

**Programmer errors don't use error handling** — they crash, deliberately:

- Array index out of range
- Force-unwrapping nil
- Integer overflow (`&+` opts into wrapping)
- `assert` / `precondition` / `fatalError`

**This is a deliberate design line:** `throws` is for *expected* failures — the network is down, the file is missing, the input is invalid. **Bugs crash**, because continuing with a broken invariant is worse than stopping.

**`assert` is debug-only; `precondition` runs in release.** Use `precondition` for invariants that must hold in production.

## Errors users will see
<!-- bite: 2b345c7e-0e0c-4285-95b4-3ff2c3b883bd -->

```swift
enum AppError: LocalizedError {
    case offline
    var errorDescription: String? {
        switch self {
        case .offline: String(localized: "You appear to be offline.")
        }
    }
}
```

**Two distinct audiences, and conflating them is the common mistake:** the *user* needs "what happened and what can I do", and the *developer* needs the underlying cause. **Log the technical detail; show the human one** — and make sure something actionable reaches the user rather than a silent failure → [[mobile/05-state-and-architecture|error states]].

The fragment leans on `String(localized:)`, so it stays labelled a fragment at the originals' depth. Modelled as a string: the one `AppError` case, `offline`, carries the sentence "You appear to be offline." for the user, while the technical cause belongs in the log.

## Async errors
<!-- bite: ce313a5c-8f74-454a-a925-0c4a7eb2d04c -->

`async throws` composes naturally:

```swift
func load() async throws -> [Item] {
    let (data, _) = try await URLSession.shared.data(from: url)
    return try JSONDecoder().decode([Item].self, from: data)
}
```

**Cancellation is an error too** — `CancellationError` is thrown when a task is cancelled, so `try await` propagates it. **Don't swallow it with `try?`**, or you'll do work for a screen the user has already left → [[languages/08-swift/10-concurrency-and-actors|concurrency]].

This fragment leans on `URLSession`, `Item` and a `url` defined elsewhere, so it stays a labelled fragment, and the cancellation rule is stated at the originals' depth rather than modelled from a run.

## Key insight
<!-- bite: 25f07d32-a8ea-458d-bb62-8567f9c29073 -->

**Swift makes fallibility visible at every call site** — `try` is required, so you can't accidentally ignore an error the way you can in Go, and you can't be surprised by one the way you can in Java. **The discipline that remains is choosing between the three `try`s honestly**, and `try?` on anything whose failure you'd want to debug is the one that costs you later.

## The Swift in this lesson
<!-- bite: 0ae229e3-ba80-424e-9211-90983d3698a2 -->

1. **Errors as values**: `NetworkError` is $2$ cases conforming to `Error`; a throwing `fetch` exits by throwing one of them.
2. **Ordered catching**: `notFound`, then `serverError` while `code >= 500`, then the generic implicit-`error` catch — $3$ branches, and the $404$ falls through the `where` clause in the model.
3. **The three `try`s**: propagate, discard to nil, or stop on error as a stated crash shape — chosen per call site, honestly.
4. **Typed throws**: `throws(NetworkError)` closes the failure set at $2$ cases where the set is genuinely closed, kept untyped at library boundaries.
5. **Cleanup and the crash line**: `defer` closes on every exit path in reverse registration order, while programmer errors — out-of-range access, a nil force-unwrap, overflow, `assert` in debug or `precondition` in release — crash by design.

## Worked example 1: four fetches through the catches
<!-- bite: 19c98c50-12e7-4e6c-b64b-efde1634c9cd -->

Run the Step 1 programme's four ids through `fetch` and its catches, in order:

1. **Id `"1"`.** The cache holds `"Ada"`, so `fetch` returns normally and the `do` body prints `user Ada`.
2. **Id `"9"`.** Nothing is cached under `"9"`, so `fetch` throws `notFound` and the first catch prints `empty`.
3. **Id `"s503"`.** The server branch throws `serverError(code: 503)`. The second pattern binds $503$, the clause $503 \ge 500$ holds, and the branch prints `retry 503`.
4. **Id `"s404"`.** The server branch throws $404$. The pattern binds $404$, the clause $404 \ge 500$ fails, and execution falls through to the generic catch: `log other`.

**Answer:** `user Ada`, `empty`, `retry 503`, `log other` — each settled by the first branch whose pattern and clause both hold, modelled in the diagram script.

## Worked example 2: `try?` discards what `try` carries
<!-- bite: c6fd459d-a247-4437-b570-078c8c6f49da -->

Take the missing id `"9"` through the two honest spellings, one step at a time:

1. **With `try` in a `do` block.** `fetch` throws `notFound`, the first catch matches, and the screen shows its empty state with the reason still attached.
2. **With `try?`.** The same throw becomes nil. The optional is empty, and no part of the result distinguishes "not found" from the $503$ case, which also becomes nil.
3. **The cost.** A later bug report has nothing to read: the failure was converted to an absence before anyone could log it.

**Answer:** `try` carries the reason to a named branch; `try?` keeps only nil. That is why the lesson reserves `try?` for failures nobody needs explained.

## Worked example 3: `defer` on the way out, both ways
<!-- bite: 21fc14d7-2c0a-416b-8c16-6005b3f876d7 -->

Register two defers, close A first and close B second, then take each exit:

1. **Acquisition.** `process` opens the handle and registers close A, then close B. Nothing has closed yet.
2. **Return path.** The work succeeds and the scope exits, so the defers run in reverse registration order: close B, then close A.
3. **Throw path.** The work throws instead. The scope still exits, so close B and close A run on the way out, before the caller sees the failure.

**Answer:** `open`, then `close B`, `close A` on both paths — cleanup next to acquisition is what makes the closing reliable even when the work fails, modelled in the diagram script.

## Common pitfalls and traps
<!-- bite: 357ba6e8-ea15-4cda-87e1-e9f6c6a0871e -->

1. **Reaching for `try?` on a call whose failure you would want to debug.** A rich error becomes nil, and "it just doesn't work" arrives with no diagnostics. Reserve `try?` for failures you genuinely do not care why they failed.
2. **Reading a `where` clause as part of the pattern.** The pattern binds first and the clause is checked second, so a $404$ matches `serverError` and still falls through to the generic catch.
3. **Using `try!` for anything that can fail in production.** It is for genuine impossibilities — a regex literal you wrote, a bundled resource — with the same discipline as force-unwrapping.
4. **Typing a throw the caller cannot keep closed.** Typed throws are a public API commitment; at a library boundary that wraps other errors, untyped `throws` is still the right spelling.
5. **Swallowing cancellation.** `try?` on an `async throws` call discards `CancellationError` too, and the code then works for a screen the user has already left.

## Check your understanding
<!-- bite: dead6e39-980b-4062-ab6b-f481a7cba070 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f1f9a002" -->
   A function is marked `throws`, and a call to it sits inside a `do` block with `try`. What makes the fallibility visible here?

   - [ ] The compiler inserts a log line at the call
   - [x] The `try` spelling at the call site, required before the call can run
   - [ ] The error is converted to nil automatically

   <details><summary>Answer</summary>

   The `try` marker. Swift requires it at every throwing call site, so a reader can see the call may fail without opening the function.

   </details>

2. <!-- q: exact id="b803cd0e" answer="2" -->
   `NetworkError` has `notFound` and `serverError(code:)`. How many cases is that?

   <details><summary>Answer</summary>

   $2$ cases — the closed set a typed throw `throws(NetworkError)` names.

   </details>

3. <!-- q: gap id="8f8889a2" answers="nil" -->
   `try? fetch(id: "9")` on a missing id gives a `User?` holding ___, with the reason discarded.

   <details><summary>Answer</summary>

   Nil. `try?` converts any thrown error — not found or server — into the same nil and keeps none of the reason.

   </details>

4. <!-- q: mcq id="776ffbe5" -->
   Why is `try!` reserved for genuine impossibilities in this lesson?

   - [ ] It is faster than `try`
   - [x] On an error it stops the programme — the stated crash shape — instead of carrying the failure to a handler
   - [ ] The compiler forbids it elsewhere

   <details><summary>Answer</summary>

   Because its failure shape is a stop, not a value. A regex the programmer wrote or a bundled resource can be a genuine impossibility; a network call cannot.

   </details>

5. <!-- q: open id="140fb476" -->
   In `catch let NetworkError.serverError(code) where code >= 500`, what is checked, and in what order?

   <details><summary>Answer</summary>

   Model answer: the pattern fits first, binding `code`; only then is the `where` clause `code >= 500` checked. A $404$ fits the pattern, fails the clause, and falls through to the generic catch.

   </details>

6. <!-- q: exact id="e453520e" answer="3" -->
   The `do`/`catch` in this lesson has a `notFound` branch, a server branch and a generic branch. How many catch branches is that?

   <details><summary>Answer</summary>

   $3$ catch branches, tried in order.

   </details>

## Check your understanding: worked problems
<!-- bite: 54b382ce-17d5-4a13-89f8-aa6f34357339 -->

1. <!-- q: exact id="746ea64b" answer="retry 500" accept="retry 500" -->
   `fetch` throws `serverError(code: 500)` for an id, and the branches are `notFound`, then `serverError` where `code >= 500` printing `retry` with the code, then a generic branch. What should the handler print?

   <details><summary>Answer</summary>

   `retry 500` — the pattern binds $500$ and the clause $500 \ge 500$ holds.

   </details>

2. <!-- q: exact id="4f83f9bc" answer="nil" accept="nil" -->
   `try? fetch(id: "s503")` discards a server error with code $503$. What does the optional hold?

   <details><summary>Answer</summary>

   Nil — the same nil a missing id produces, with the $503$ reason discarded.

   </details>

3. <!-- q: exact id="2af3df91" answer="log other" accept="log other" -->
   `fetch` throws `serverError(code: 404)`, the server branch requires `code >= 500`, and the generic branch prints `log other`. What should print?

   <details><summary>Answer</summary>

   `log other` — $404 \ge 500$ fails, so the matching pattern falls through to the generic catch.

   </details>

4. <!-- q: open id="5052e6d1" -->
   A `process` function registers defer close A, then defer close B, and its work throws. Predict, from this lesson, the order in which the closes run and when they run relative to the caller seeing the failure.

   <details><summary>Answer</summary>

   Model answer: close B runs first, then close A, as the scope exits on the throw — before the caller receives the failure. Reverse registration order is the stated `defer` rule, modelled in the diagram script.

   </details>

## Practice — independent task
<!-- bite: 4297b836-de31-421f-9899-40c045dd045c -->

1. Change the `"s404"` attempt in the Step 1 programme to id `"s500"` (add that throw beside the $503$ one). Predict the fourth printed line on paper first, then run and compare.
2. Remove the `where code >= 500` clause from the server catch. Predict which lines change for ids `"s503"` and `"s404"` before running.

**Done when** both predictions match what the programmes should do — `retry 500` in the first, and both server ids reaching the retry branch in the second — and you can say which branch a $404$ reaches and why, pattern first and clause second.

## Tradeoffs, limits and extensions
<!-- bite: c20cf7a2-c006-43e4-bd14-20b547ee5ee6 -->

The bargain is stated in the original notes and kept whole: fallibility is visible at every call site, so nothing is silently ignored the way a second return value can be, and nothing arrives unannounced the way an unchecked exception can. Its price is a spelling decision at every call — and the dishonest options are always one character away. `try?` buys brevity with the reason, and `try!` buys certainty with a stop, so both are reserved for the cases named in the lesson rather than used as defaults. Around the edges, typed throws trade a guessable error set for a public commitment that must be kept, which is why untyped `throws` stays right where errors are wrapped. The crash line is deliberate: expected failures throw, and bugs crash, because continuing on a broken invariant is worse than stopping. `assert` guards debug builds only; `precondition` is the release-running guard for invariants that must hold in production.

## Before moving on
<!-- bite: 543f2cd6-ff0e-469e-88e2-cc725c6f4590 -->

Failures now arrive as values, with `try` at every call and a named branch waiting for each one. One everyday question remains in the code you have been reading: what exactly is the small block handed to `sorted`, `map` and a download-finished callback, and why does its `$0` spelling look like a typo until it does not? That is the next lesson's whole subject.

**Next:** [[languages/08-swift/07-closures-and-collections|07 — Closures and Collections]]. The `$0` syntax, laziness, `@escaping`, and why strings are not arrays.

## Related
<!-- bite: 4cc63548-8364-49fd-88f8-7192e63ad539 -->
- [[languages/08-swift/05-enums-and-pattern-matching|enums]] — how errors are modelled
- [[languages/08-swift/10-concurrency-and-actors|concurrency]] — async errors and cancellation
- [[languages/03-rust/07-option-and-result|Rust's Result]] — the comparison
- [[languages/02-go/index|Go's errors-as-values]] — the other approach

## About this lesson
<!-- bite: 2859604d-b399-45df-a603-ecdac50d3a34 -->

- **Not run yet:** no Swift compiler exists on the authoring machine (one bounded recheck: `which swift swiftc` found nothing; `/usr/bin/swift*`, `/opt/swift*/usr/bin/swiftc` and `~/.swiftly/bin/swift` do not exist; nothing was installed or downloaded), so the fetch programme and every trace above are what they should print or return, modelled in `scripts/diagrams/swift_course.py` (`NetworkError` holding $2$ cases; the four fetches printing `user Ada`, `empty`, `retry 503`, `log other`; `try?` giving nil for both a missing id and a $503$; the three catch branches; the typed-throws closed set of $2$; defer closing B then A on both the return and the throw path; `AppError.offline` carrying its one user sentence) — asserted there before drawing, not observed Swift behaviour. The `try!` crash shape, typed-throws exhaustiveness, the programmer-error crash line and `CancellationError` propagation are stated as language rules, and the `async`/`URLSession` spellings stay labelled reference fragments at the originals' depth. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/08-swift/06-error-handling|lesson 06]]–[[languages/08-swift/09-codable-and-json|lesson 09]]'s risks, ahead of any Codable fixture.
- **Level:** Intermediate. Part of [[languages/08-swift/index|Swift]]: `throws`, the three `try`s, typed throws, and where `try?` costs you. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Swift subject's pre-conversion lesson 06 notes and subject page (reference, Aug 2026).
