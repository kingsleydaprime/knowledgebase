---
id: 06a917a8-f768-4fae-b301-0a29035f007a
kind: interview-bank
---

# Swift Interview Questions: Memory, Protocols and Errors

The second round is lifetime and failure: what automatic reference counting counts, what it cannot see, and how `throws` differs from a crash shape. Every fragment is written-not-run and every count modelled in `scripts/diagrams/swift_course.py` — no `swiftc` exists on the authoring machine, so answers state what code should do and label what a real run would observe. Deinit ordering stays labelled reference throughout.

## Memory and ARC

### Count the retains out loud
<!-- q: interview id="8decdef9" level="intermediate" hot="2" -->

Walk me through one instance's retain count from creation to deallocation.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Creation makes the count $1$ in the model; a second strong name makes it $1 + 1 = 2$; dropping one name returns it to $1$; dropping the last takes it to $0$, and deinitialisation runs at that step.
- The model timestamps deinit there and only there: after the first drop the list is empty, after the second drop it holds the second-drop label.
- Two further strong names on an already-retained object are modelled as $1 + 1 + 1 = 3$: every strong assignment is an atomic increment, every release an atomic decrement.
- Structs are not reference counted at all: the modelled counter for a struct stays $0$, which is why value types skip the cost entirely.
- The four-row ARC-versus-GC table — when freed, pauses, cycles, overhead — is counted as listed, and cycles are the row ARC loses.
- Honest labelling: these are integer-counter traces in Python asserting the lesson's rule, not counts read from a running Swift heap.

```swift
// Fragment — written not run; the modelled counts should read 1, 2, 1, 0.
let a = Node()       // count 1 in the model
let b = a            // count 2
// release b          // count 1, no deinit in the model
// release a          // count 0, deinit runs in the model
```

**Follow-up:** If the count never visualised a pause, why does ARC still cost anything?

**Detail worth adding:** Because each strong assignment pays an atomic increment or decrement — not free in a hot loop over class instances, as [[languages/08-swift/12-interop-and-performance|lesson 12]] prices it as a shape. Deterministic reclamation and per-assignment atomic cost are the same mechanism seen from two sides, and both sides are modelled counts here, not timings.

**Revise:** [[languages/08-swift/03-memory-and-arc|Memory and ARC]].

</details>

### The cycle ARC cannot see
<!-- q: interview id="9fdf1a73" level="intermediate" hot="2" -->

`Person` holds an `Apartment`, the `Apartment` holds its `tenant`. Every outside reference is gone. What remains, and why?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A strong cycle: each object keeps the other alive, modelled stuck at $1$ and $1$ — $1$ for Person, $1$ for Apartment — after every outside reference is dropped.
- Neither count ever reaches $0$, so neither deinit runs in the model, however many times the outside drops are rehearsed.
- This is the one bug deterministic counting does not prevent: ARC sees counts, not graphs, so a closed loop of strong references is indistinguishable from legitimately held objects.
- Breaking it is a modelling choice about ownership: one direction becomes `weak`, adding $0$ to the count, so dropping the owner takes Person to $0$ and Apartment follows to $0$.
- The delegate shape is the same lesson: a child holding its delegate strongly can recreate the identical stuck-at-$1$ shape.
- Modelled, not observed: the stuck pair is asserted in Python, and no leak was profiled on a Swift runtime here.

```swift
// Fragment — written not run; the weak back-reference is lesson 03's fix.
class Person { var apartment: Apartment? }
class Apartment { var tenant: Person? }   // weak in the fixed shape: adds 0
```

**Follow-up:** Who should own whom in this pair, and how do you decide which reference goes weak?

**Detail worth adding:** The owner is the one whose lifetime defines the other's scope — the person renting, not the apartment knowing its tenant. Weak marks "I observe this, I do not keep it"; making the defining direction weak instead would let the owned object vanish under its owner.

**Revise:** [[languages/08-swift/03-memory-and-arc|Memory and ARC]].

</details>

### `weak`, `unowned`, and what each promises
<!-- q: interview id="bd834348" level="intermediate" hot="1" -->

Strong, weak, unowned — state each one's promise, including what happens on misuse.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `strong` keeps alive: the reference increments the count and the object cannot deinitialise while it stands.
- `weak` is optional and nils on deallocation: it adds $0$ to the count and becomes `nil` rather than dangling — the modelled weak back-reference breaks the cycle by contributing nothing.
- `unowned` also adds $0$, but it is not optional, and using it after deallocation crashes — stated as a rule, the dangerous twin of `weak`.
- Exactly $3$ ownership kinds are counted in the lesson's table: strong keeps alive, weak nils, unowned crashes if used after dealloc.
- So `weak` is for back-references and delegates, `unowned` only where the referenced lifetime is provably nested inside yours, and `strong` everywhere else by default.
- Self-capture in a stored closure follows the same table: `[weak self]` adds a modelled $0$ where strong capture leaves the count at $1$.

**Follow-up:** Why must `weak` live on an optional var?

**Detail worth adding:** Because the runtime can set it to `nil` when the object dies, and `nil` must be a legal value to store — the type has to admit absence. That requirement is the memory rule wearing its optionals hat, and it is why delegates are declared optional under `weak`.

**Revise:** [[languages/08-swift/03-memory-and-arc|Memory and ARC]].

</details>

### Closure capture keeps `self` alive
<!-- q: interview id="8c112371" level="advanced" hot="2" -->

A screen stores a closure that uses `self`. The screen is dismissed. Is it gone?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Not if the capture is strong: the service holds the closure at count $1$, the closure holds `self` strongly, so the modelled self-count stays $1$ after the screen reference drops.
- With `[weak self]` the capture contributes a modelled $0$, and `guard let self` exits the closure when there is no living self to act on.
- The shape is the Person-Apartment cycle wearing closure clothes: a stored escaping closure plus a strong self-capture is a closed loop the counter cannot see.
- Non-escaping closures are the safe contrast: they run during the call and are not stored, modelled call counts $1$ then $1$ with nothing saved, against a stored closure called later bringing the count to $2$.
- Capture-by-reference is the other model in the lesson: a captured counter incremented twice reads $2$, while a capture-list snapshot stays $0$ after the variable becomes $99$.
- All modelled states, labelled as such: no closure ran, nothing was stored by a Swift runtime on this machine.

```swift
// Fragment — written not run; the weak capture should add 0 in the model.
service.onUpdate = { [weak self] value in
    guard let self else { return }
    self.apply(value)
}
```

**Follow-up:** The closure must run with a live `self` or not at all, and a weak capture reads `nil` in a race window. What is the honest shape?

**Detail worth adding:** Capture weakly and let `guard let self` decide at call time — the count that matters is the one at execution, not at storage. Strong capture buys liveness at the price of the cycle; weak capture buys the break at the price of a possible early exit, and the guard makes that exit explicit.

**Revise:** [[languages/08-swift/03-memory-and-arc|Memory and ARC]] and [[languages/08-swift/07-closures-and-collections|Closures and Collections]].

</details>

## Errors

### `throws` makes failure part of the signature
<!-- q: interview id="22c2e4c6" level="intermediate" hot="2" -->

Trace a fetch that can fail two ways through `do`/`catch`. Which branch answers what?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A throwing fetch for id `1` returns the user — modelled as `user Ada` from a one-entry cache.
- `notFound` is handled as an expected absence: the modelled branch returns the empty result rather than an error to the caller.
- `serverError` with code $503$ meets the `where` clause and retries: modelled as `retry 503`.
- The same case with code $404$ falls through the `>= 500` clause into the generic catch: modelled as `log other` — branch order is part of the semantics.
- The catch branches are counted as listed: `notFound`, `serverError where code >= 500`, generic — $3$ branches, in that order.
- Typed throws keep the set closed: the error enum has exactly $2$ cases, `notFound` and `serverError`, and handling both is exhaustive against that set.

```swift
// Fragment — written not run; branch results should match the modelled trace.
do {
    let user = try fetch(id: "1")       // fetch is lesson 06's fragment
    show(user)
} catch NetworkError.notFound {
    showEmpty()
} catch NetworkError.serverError(let code) where code >= 500 {
    scheduleRetry(code)
} catch {
    logOther(error)
}
```

**Follow-up:** A $404$ is a server telling you the thing does not exist. Why might it deserve `notFound` handling instead of generic logging?

**Detail worth adding:** Because branch order decides meaning before any code runs: the `where code >= 500` clause deliberately routes $404$ away from retry. If the product treats a missing resource as emptiness, the case split should say so in the enum and the catch — the model's fall-through is a design decision made visible, not a default to drift into.

**Revise:** [[languages/08-swift/06-error-handling|Error Handling]].

</details>

### `try`, `try?`, `try!`: three different promises
<!-- q: interview id="bd02f554" level="intermediate" hot="2" -->

Same throwing call, three spellings. What does each one promise the caller?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Plain `try` propagates: the caller must handle or rethrow, and the error stays visible in the signature's `throws`.
- `try?` flattens the result to an optional: modelled as the value on success — `"Ada"` for id `1` — and `nil` on any error, with the error itself discarded.
- `try!` forces success: modelled as the stated crash shape on error, returning the value on success and raising in the model where the real shape crashes.
- Exactly $3$ spellings are counted, and the choice between them is a decision about who owns the failure: propagate it, collapse it to absence, or assert it cannot happen.
- `try?` is honest only where every error means the same thing to the caller; where `notFound` and `503` need different responses, discarding the error discards the distinction [[languages/08-swift/06-error-handling|lesson 06]]'s branches exist to keep.
- Modelled discipline: the `nil`-discarding and crash shapes are Python traces of stated rules, not observed Swift behaviour.

**Follow-up:** Your `try?` returns `nil` in production and nobody knows why. What did the spelling cost you?

**Detail worth adding:** The evidence. `try?` converted three distinguishable failures into one absence: empty, retryable and logged collapsed into the same `nil`. The fix is not to ban `try?` but to spend it only where absence is genuinely the whole story — the lesson's "where `try?` costs you" is this collapse.

**Revise:** [[languages/08-swift/06-error-handling|Error Handling]].

</details>

### `defer` runs on every path, in reverse
<!-- q: interview id="ee60f23d" level="intermediate" hot="1" -->

Two cleanups are registered, then the work throws. What runs, in what order?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Both cleanups run on the throw path exactly as on the return path: modelled trace `open`, `close B`, `close A`.
- Order is reverse registration: registered A then B, executed B then A — last registered, first run, like unwinding a stack.
- The happy path reads `open`, `worked`, `close B`, `close A`: the defers bracket the work either way, which is why cleanup belongs there rather than duplicated at each exit.
- A `defer` registers work for scope exit at the moment the statement runs; registering late registers nothing for the paths already past.
- Modelled as Python `finally`-shape traces in the diagram script, labelled a stated rule spent on a model — no Swift scope exited on this machine.
- Cancellation is the async cousin: `CancellationError` surfaces through the same unwinding, and defers still run on that path.

**Follow-up:** Why not just put cleanup at the end of the function and before every `throw`?

**Detail worth adding:** Because every exit you forget is a leak you ship: the function grows exits faster than it grows features. `defer` makes cleanup travel with the resource's acquisition, so the count of cleanup sites stays at the count of resources, not the count of paths.

**Revise:** [[languages/08-swift/06-error-handling|Error Handling]].

</details>

## Protocols, patterns and reference honesty

### Deinit order and programmer errors: labelled, not claimed
<!-- q: interview id="b3e4ae83" level="advanced" hot="1" -->

What do you actually know about deinitialisation order, and which failures are not errors at all?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Deinit ordering is labelled reference in this course: the modelled list is inner before outer — child, then parent, $2$ entries — stated as the lesson's rule, not observed from a run.
- Programmer errors are not `throws`: the lesson counts $4$ — index out of range, force-unwrap of `nil`, integer overflow, and assert/precondition/fatalError — failures of the programme's own logic.
- `assert` is debug-only; `precondition` runs in release: $2$ stated rules, counted, with the release behaviour the load-bearing half.
- So a precondition is a contract check that survives optimisation, while an assert is scaffolding for development — choosing between them is choosing which failures you intend to keep.
- `LocalizedError` is the user-facing surface instead: the modelled offline case carries one exact message, `You appear to be offline.`
- The honest sentence for the room: ordering and crash behaviour beyond these counts are reference claims from the notes, queued for the first real compile-and-run.

**Follow-up:** A precondition fires in release on a customer's machine. Is that better or worse than an assert firing in debug?

**Detail worth adding:** Better evidence, worse outcome — and the distinction is the point. The precondition was a real contract the input broke, so it kept its teeth in release; an assert would have slept through the same violation and let corrupt state travel. Contracts that matter belong in preconditions even though the crash is real.

**Revise:** [[languages/08-swift/06-error-handling|Error Handling]] and [[languages/08-swift/03-memory-and-arc|Memory and ARC]].

</details>

### Generics constraints and variance, at batch-1 depth
<!-- q: interview id="828762d2" level="advanced" hot="1" -->

What does a `where` clause buy a generic, and what can you honestly say about variance here?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A constraint narrows the body's assumptions: `Numeric` in the model sums `[1, 2, 3]` to $6$ and `[10, 20]` to $30$ — the same generic code spending only what the constraint guarantees.
- Without the constraint the body may only use what every type offers; the constraint is the price of admission for operations like addition.
- Associated types pin one facet per conformer: the repository's model is `User` for `UserRepo`, fetched in the model as the pair `("User", "Ada")`.
- Variance beyond this depth is labelled, not improvised: the course teaches constraints, associated types and `some`/`any` dispatch at batch-1 depth, and declaration-site variance claims stay reference until a lesson models them.
- Result builders show the same generic habit in syntax form: a `VStack` modelled with $2$ children, `Text` views collected by the builder shape.
- Every count here is a Python model beside a labelled fragment; generic specialisation behaviour was not observed on this machine.

**Follow-up:** When is an unconstrained generic the right answer?

**Detail worth adding:** When the operation needs nothing beyond identity — the `firstMatch` lookup is the shape, returning the element or `nil`. Adding constraints the body does not spend only shrinks who can call it; constraints are purchased with generality, so buy exactly the operations you use.

**Revise:** [[languages/08-swift/04-protocols-and-generics|Protocols and Generics]].

</details>

### Pattern matching tries arms in order
<!-- q: interview id="90a7c36c" level="intermediate" hot="1" -->

`classify(3, 0)`, `classify(2, 2)`, `classify(1, -1)`, `classify(5, 9)`: talk me through the point switch.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Arms are tried in order and the first match wins: `(0, 0)` is `origin` before any later arm is considered.
- $(3, 0)$ lands on the x-axis arm: modelled result `on x-axis at 3`.
- $(2, 2)$ and $(4, 4)$ both land on the diagonal arm — the second is past the near-origin box, but the diagonal arm comes first, so order, not geography, decides.
- $(1, -1)$ falls through to the near-origin arm; $(5, 9)$ matches nothing named and reaches the final `elsewhere` arm.
- The modelled classifier asserts all six traced points, including `origin` and both diagonals, as Python logic beside the Swift pattern spelling.
- Exhaustiveness still governs the whole switch — the catch-all exists so the named arms stay checked, the same service as the `LoadState` question.

```swift
// Fragment — written not run; arm order should give the modelled labels.
switch point {
case (0, 0): "origin"
case let (x, 0): "on x-axis at \(x)"
case let (x, y) where x == y: "diagonal"
case let (x, y) where (-2...2).contains(x) && (-2...2).contains(y): "near origin"
default: "elsewhere"
}
```

**Follow-up:** Move the near-origin arm above the diagonal. What changes for $(2, 2)$?

**Detail worth adding:** Everything, silently: $(2, 2)$ would classify as near origin and the diagonal arm would keep only points outside the box, like $(4, 4)$. Order is semantics in a pattern switch, so arm order is a design statement the model asserts point by point.

**Revise:** [[languages/08-swift/05-enums-and-pattern-matching|Enums and Pattern Matching]].

</details>

## Related
<!-- bite: 45dbcc67-2a8d-4f73-95f8-b0ff6bca2a8d -->
- [[languages/08-swift/index|the Swift course]]
- [[languages/08-swift/interview/01-values-and-optionals|values and optionals]] — the previous round
- [[languages/08-swift/interview/03-concurrency-codable-and-interop|concurrency, Codable and interop]] — the next round
- [[INTERVIEW|Interview Prep Index]]

*Source: [reference] — assembled Dec 2026; every count modelled in the course's diagram script, no Swift run on the authoring machine.*
