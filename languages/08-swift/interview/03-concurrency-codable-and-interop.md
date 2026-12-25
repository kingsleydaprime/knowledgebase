---
id: 52c58318-ac7b-4f66-aade-a2be41d8a51d
kind: interview-bank
---

# Swift Interview Questions: Concurrency, Codable and Interop

The closing round is where Swift's promises get checked: actors serialising access, `Sendable` stating its rules, `Codable` synthesising its mapping, and interop drawing its boundary. Actor hops, async makespans and every count here are modelled traces in `scripts/diagrams/swift_course.py` — labelled modelled or fragment on every answer, with zero timing and zero observed runtime claimed anywhere. That discipline is itself a tested answer in this round.

## Concurrency

### Walk the actor hop trace
<!-- q: interview id="df281ef6" level="advanced" hot="2" -->

Two tasks call an actor's cache, one after the other. Narrate the modelled trace, step by step.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The modelled trace has $8$ steps: A calls, A enters the actor, A reads storage, A leaves with the value; then B calls, B enters, B writes storage, B leaves.
- Entry is serial in the trace: the two `enters actor` steps are the $2$nd and $6$th steps, never adjacent — one inside at a time is the actor's whole guarantee.
- The cache reads back what was stored: modelled as a one-entry store returning `sunset` for the key present and no value for a missing key.
- An actor hop is an `await` boundary for the outside caller: the call suspends the caller until the actor admits it, enters, and hands back a value.
- Reentrancy is the trap inside that guarantee: a count read as $1$ before an `await` inside the actor can be $2$ on re-read after it, because another task ran during the suspension.
- Modelled, explicitly: this is a serial Python trace of the stated isolation rule, not a scheduler observation from a Swift runtime.

```swift
// Fragment — written not run; each call should hop and return one value.
let image = await cache.image(for: "u1")   // modelled read: sunset
await cache.store("sunset", for: "u1")     // modelled write after entry
```

**Follow-up:** Your actor method reads a count, awaits, then acts on the count. What is wrong?

**Detail worth adding:** The count you acted on is the pre-await $1$, while the actor may have moved to $2$ during the suspension — the modelled re-read exists to make exactly that visible. Re-read after every suspension, or restructure so the decision and the act share one uninterrupted stretch inside the actor.

**Revise:** [[languages/08-swift/10-concurrency-and-actors|Concurrency and Actors]].

</details>

### `Sendable` as stated rules
<!-- q: interview id="da3622d2" level="advanced" hot="1" -->

What makes a value safe to hand across an actor boundary, stated as rules rather than slogans?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A value type whose parts are all `Sendable` is `Sendable`: the modelled rule table states this arm as true, with the parts carrying the guarantee.
- A class generally is not: shared mutable state behind references is exactly what crossing boundaries must not smuggle.
- An immutable class, or one synchronising its own access, can be `Sendable`: stated as the second true arm, safety bought by never mutating or by guarding mutation.
- Three rules are counted in the lesson's table, and Swift $6$ strict checking makes a race a compile error rather than a runtime surprise — stated as a rule, not observed on this machine.
- `@MainActor` is the same idea pointed at the UI: fetch off the main actor, assign items back on it — $2$ modelled phases, the second flagged on-main.
- No concurrency was run here: every arm is a stated rule with its modelled boolean, and the honest answer names the compiler as the checker you would run it on.

**Follow-up:** Why does immutability satisfy the rule when `Sendable` classes are otherwise refused?

**Detail worth adding:** Because the hazard is concurrent mutation, and an immutable value presents no mutation to race on — handlers can read it from any side. The rule tracks the failure mode, not the keyword `class`: whatever removes uns synchronised mutation earns the crossing.

**Revise:** [[languages/08-swift/10-concurrency-and-actors|Concurrency and Actors]].

</details>

### `async`/`await` shapes and modelled makespans
<!-- q: interview id="0fb5b0b3" level="advanced" hot="2" -->

A profile load waits on a user fetch of $2$ units and a posts fetch of $3$. Sequential or parallel — what does each cost in the model, and what is not being claimed?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Sequential `await`s run one wait to completion before starting the next: $2 + 3 = 5$ modelled work steps for user then posts.
- `async let` starts both children before either is awaited, so the modelled makespan is the larger step: $\max(2, 3) = 3$ units — overlap shape only, with $2$ children started counted in the model.
- The unit is a model step, not time: no duration, speedup percentage or scheduling behaviour is claimed from $5$ against $3$, and a real run's order is never asserted here.
- Cancellation is cooperative: the modelled loop checks before each item, and a flag raised after the first of $3$ items stops the second check — $1$ processed, nothing forcibly stopped.
- Structured concurrency bounds the scope: it can exit $3$ ways — normal, throwing, cancellation — and on every way children are cancelled and awaited, modelled as no child outliving the parent.
- The shapes replaced are counted as listed: $6$ rows from `DispatchQueue.async` through Combine for one-shot work.

```swift
// Fragment — written not run; sequential shape below should cost 5 modelled steps.
let user = await loadUser()     // modelled 2 units, waited on in full
let posts = await loadPosts()   // modelled 3 units, started only after
```

**Follow-up:** Rewrite that fragment so the passes overlap, and say what the model counts instead.

**Detail worth adding:** Two `async let` bindings started together, then awaited: both children are running before the first suspension point, and the model replaces the sum with a maximum. The discipline that survives the rewrite unchanged is honesty about units — modelled steps become conclusions only after a profile on your target measures real waits.

**Revise:** [[languages/08-swift/10-concurrency-and-actors|Concurrency and Actors]].

</details>

### Task groups: bounded, unordered, collected by name
<!-- q: interview id="0446f27b" level="advanced" hot="1" -->

You fan out three fetches in a task group. What may you claim about the results' order, and how do you emit them safely?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The bound is the named set: $3$ ids added as children, $3$ results collected — the modelled group over `i1`, `i2`, `i3` ends with the same $3$ keys, no more spawned.
- Order is not asserted: the lesson states no order for group results, and the model deliberately avoids claiming one — results arrive as children finish.
- The safe collection shape is by name into a dictionary, then emission in an order you choose, such as ranked-path order; completion order never reaches the output unexamined.
- A child that throws surfaces at the gather: the scope cannot exit early, because children are cancelled and awaited on every exit path.
- Modelled makespans stay shapes: overlapping three waits replaces a sum with a maximum in the model, and no timing is quoted for any real scheduler.
- Fragments labelled: the `withTaskGroup` spelling is a stated shape from [[languages/08-swift/10-concurrency-and-actors|lesson 10]], composed here, not a run.

```swift
// Fragment — written not run; collect by id, never trust arrival order.
await withTaskGroup(of: (String, String).self) { group in
    for id in ids { group.addTask { (id, await fetch(id)) } }
    var byId: [String: String] = [:]
    for await (id, value) in group { byId[id] = value }
}
```

**Follow-up:** A teammate iterates the group straight into the report lines. What breaks, and when?

**Detail worth adding:** The report's order becomes whoever finished first — correct output on a lucky day, wrong order on a slow Tuesday. Collecting by id and emitting in ranked order moves the guarantee from scheduler luck into code you wrote, which is the whole structured-concurrency bargain.

**Revise:** [[languages/08-swift/10-concurrency-and-actors|Concurrency and Actors]].

</details>

## Codable

### Synthesis does the mapping for you
<!-- q: interview id="76db5ed9" level="intermediate" hot="1" -->

A `User` struct with three fields must round-trip through JSON. What do you write by hand?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Nothing, in the synthesised case: conformance derives encoding and decoding from the three stored fields — `id`, `name`, `email` — modelled as the decoded dictionary equalling the three-field payload.
- Synthesis covers the nested shapes as listed: nested structs, arrays, optionals and raw-value enums, $4$ kinds counted in the lesson.
- Key conversion is a stated setting, modelled one key at a time: `display_name` becomes `displayName`, `user_id` becomes `userId`, a single word is unchanged.
- Only listed keys are coded when `CodingKeys` narrows the surface: $2$ keyed properties stay, and an unlisted `secret` property is not carried into the decoded model.
- Dates are the named exception that needs a strategy: $4$ named setups counted from the default through custom, with fractional-seconds behaviour under `iso8601` stated as reference, not observed.
- Custom decoding earns its keep at the seams: a price string decoded to `Decimal`, and `decodeIfPresent` collapsing missing and null tags alike to an empty list — both asserted in the model.

```swift
// Fragment — written not run; should decode the 3-field payload wholly.
struct User: Codable {
    let id: String
    let name: String
    let email: String
}
```

**Follow-up:** The server renames `display_name` to `displayName` next release. What breaks, and what setting absorbs it?

**Detail worth adding:** Nothing, if the key strategy converts snake case on the way in — the model shows both spellings landing on the same property. The general rule: synthesis plus a stated key strategy covers naming drift, while a renamed field with no strategy is a key-not-found error with a coding path, `user.email` in the model's join.

**Revise:** [[languages/08-swift/09-codable-and-json|Codable and JSON]].

</details>

### Unknown enum cases: strict loses, fallback keeps
<!-- q: interview id="e3f072d6" level="advanced" hot="2" -->

The server sends a status your enum has never heard of, `archived`. Walk me through what strict decoding does with it, and the alternative.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Strictly, `archived` is not one of the $2$ cases `active` and `suspended`, so the modelled strict decode returns no value for it — the whole payload is refused on one unknown word.
- With an `unknown` fallback case the same word decodes to that third case: $2$ strict cases plus the fallback make $3$, and the payload survives.
- The trade is stated plainly: strictness turns server evolution into failures you notice; the fallback turns it into data you must handle deliberately at every switch.
- Safe list decoding is the per-element version of the same choice: over $3$ raw elements with the middle one malformed, the model keeps $2$ values — `a` and `c` — after dropping the `nil`.
- Exhaustiveness returns through the back door: the fallback case must appear in every switch, so new server values arrive as a case you are forced to handle.
- Modelled, not run: case counts and kept-element counts are Python assertions over the lesson's traces, and no JSON was decoded by Swift here.

```swift
// Fragment — written not run; archived should land on unknown, not refuse.
enum Status: String, Codable {
    case active, suspended, unknown
}
```

**Follow-up:** When is strict decoding the right choice despite losing the payload?

**Detail worth adding:** When a wrong status is worse than no payload — payments, permissions, anything acted on without review. The fallback is for data you display or tally, where keeping the record and marking it unknown beats dropping the row beside it.

**Revise:** [[languages/08-swift/09-codable-and-json|Codable and JSON]].

</details>

## Testing, interop and performance honesty

### XCTest fragments with modelled verdicts
<!-- q: interview id="3f695e46" level="intermediate" hot="2" -->

Show me how [[languages/08-swift/11-testing-and-tooling|lesson 11]]'s test target is laid out, and state honestly what its $7$ checks are.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The package names $2$ targets: one `Feed` source target and one `FeedTests` test target, laid out as `Sources/Feed` and `Tests/FeedTests` in the modelled fragment shape.
- Swift Testing and XCTest work in the same test target: both frameworks in one target is a stated rule of the fragment, not a run result.
- The shown fragment's modelled checks total $7$: $2$ parse expects over a sample user named Ada with $3$ tags, $4$ parameterised cases doubling $1, 2, 3, 100$ all positive, and $1$ throws expect for the missing id's `notFound`.
- Each verdict is predicted before any run: parse expectations, four positive doubles, one thrown case — counted in Python, the Swift spellings labelled fragments.
- No coverage number is claimed: coverage-measured is explicitly false in the model, because no collector ran and modelled expectations are not a percentage.
- The $5$ stated advantages of Swift Testing over XCTest — actual values shown, parameterised in one line, async naturally, parallel by default, no `XCTestCase` subclassing — are counted as listed, as reference claims.
- Five test aims are also counted as listed: view models heavily, repositories, parsing, a few UI tests, snapshot tests.

```swift
// Fragment — written not run; modelled verdicts are 7 checks, no coverage %.
final class FeedTests: XCTestCase {
    func testUserParsesCorrectly() {
        let user = sampleUser        // modelled: name Ada, 3 tags
        XCTAssertEqual(user.name, "Ada")
        XCTAssertEqual(user.tags.count, 3)
    }
}
```

**Follow-up:** A stakeholder asks for this target's coverage percentage. What is the honest answer today?

**Detail worth adding:** That there isn't one: the $7$ are modelled expectations over written cases, and a percentage requires a coverage collector on a real run that has not happened on this machine. Quoting modelled arms as measured coverage is the exact upgrade this course refuses — the first compile-and-run is queued in every lesson's About.

**Revise:** [[languages/08-swift/11-testing-and-tooling|Testing and Tooling]].

</details>

### The `@objc` boundary: one kind in three bridges
<!-- q: interview id="2e274eba" level="advanced" hot="1" -->

Which Swift types can Objective-C see, and what does the modelling say about the boundary's cost shape?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The rule is stated whole: if Objective-C needs to see it, it must be a class inheriting from `NSObject` and exposed with `@objc`.
- The non-bridging list counts $5$ kinds: structs, enums with associated values, generics, protocols with associated types, and tuples.
- Modelled over $3$ example kinds, exactly $1$ bridges — the `@objc` Analytics class — while a struct and a tuple do not, whatever their contents.
- `@objc` is required for $3$ named uses: selectors, KVO, and older delegate protocols — the runtime features, never style.
- The cost is a counted shape, not a timing: $3$ direct calls cross $0$ modelled Objective-C hops, where $3$ `@objc dynamic` calls cross $3$ message-send hops, one per call.
- Spellings stay fragments: attribute, bridging header and `dynamic` dispatch behaviour beyond the modelled counts are labelled reference, and no cross-language build was compiled here.

```swift
// Fragment — written not run; the class bridges, a struct would not.
@objc final class Analytics: NSObject {
    @objc func track(_ name: String) { }
}
```

**Follow-up:** Why not annotate the whole API `@objc` to be safe?

**Detail worth adding:** Because every dynamic crossing pays the message-send shape and defeats inlining — $3$ modelled hops against $0$ for direct calls is the miniature. Marking classes `final` and keeping dispatch static is the free shape; `@objc` is spent only where a selector, KVO or an old delegate actually requires the runtime to see the member.

**Revise:** [[languages/08-swift/12-interop-and-performance|Interop and Performance]].

</details>

### Performance honesty: profile first, on release
<!-- q: interview id="4a1c3686" level="advanced" hot="2" -->

A teammate wants to micro-optimise boxing, dispatch and copy-on-write before measuring anything. Put the work in the right order.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Profile first: Instruments' Time Profiler on a release build, with the workload and target named — $1$ of the $7$ counted practical rules, and the one that gates the other $6$.
- The $3$ costs in the lesson's order are dynamic dispatch, reference counting, and copy-on-write — shapes to look for in a profile, not numbers to quote from a lesson.
- Copy-on-write modelled as arithmetic: whole-buffer copies at sizes $1, 2, 3, 4$ sum to $10$, against `reserveCapacity` needing $0$ modelled reallocations for $4$ appended items.
- Boxing modelled against its stated $3$-word threshold: values over $3$ words are boxed, $3$ boxes modelled for an existential collection against $0$ for a concrete one.
- Never benchmark a debug build: $3$ settings are counted — `-Onone`, `-O`, whole-module `-O` — and the order-of-magnitude debug warning stays a labelled reference claim, measured nowhere here.
- For a mobile app the $3$ dominators usually outrank all of this — image decoding, main-thread I/O, network round trips — which is why micro-optimising Swift while decoding a $4000$px image on the main thread is the wrong order.
- Zero observed-runtime claims: every figure in this answer is a modelled shape, and the measurement discipline (release, named workload, your target) is the extension that turns shapes into conclusions.

```swift
// Fragment — written not run; the reservation shape is lesson 12's fix.
var result = [Item]()
result.reserveCapacity(items.count)
```

**Follow-up:** The profile is taken. It shows main-thread image decoding dominating, and boxing is noise. What do you fix first?

**Detail worth adding:** The decode, off the main thread — the dominators lesson, not the Swift lesson. The six remaining rules (`final`, structs, `some`, `reserveCapacity`, `lazy`, deliberate `@inlinable`) each wait for a profile that names them; a shape without a measurement is a guess wearing a number.

**Revise:** [[languages/08-swift/12-interop-and-performance|Interop and Performance]] and [[languages/08-swift/11-testing-and-tooling|Testing and Tooling]].

</details>

## Related
<!-- bite: 141fdf19-8dec-4f73-95f8-bd83434822c2 -->
- [[languages/08-swift/index|the Swift course]]
- [[languages/08-swift/interview/02-memory-protocols-and-errors|memory, protocols and errors]] — the previous round
- [[languages/13-javascript/interview/index|JavaScript interview prep]] — the event-loop contrast for the async round
- [[INTERVIEW|Interview Prep Index]]

*Source: [reference] — assembled Dec 2026; every count modelled in the course's diagram script, no Swift run on the authoring machine.*
