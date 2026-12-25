---
id: 5345ba83-cce7-482a-acf3-53d1bf629972
---

# Concurrency and Actors

**Concurrency is a program doing several things at once, and an actor is a Swift type that protects its data so only one task can change it at a time.**

## Before you start
<!-- bite: a961359c-477a-4b7a-b087-451b50bbc298 -->

You should already be able to read a throwing call with `try` and say what a `throws` function hands back from [[languages/08-swift/06-error-handling|06 — Error Handling]], and name the four `LoadState` cases from [[languages/08-swift/05-enums-and-pattern-matching|05 — Enums and Pattern Matching]].

After this lesson you will be able to:

1. Trace sequential awaits against `async let` starts, and say when a task group fits instead.
2. Model an actor hop — outside call, inside alone, back outside — and spot state going stale across an `await`.
3. Say where `@MainActor` puts a UI assignment, and what `Sendable` asks of a type crossing a boundary.
4. Name the three structured-concurrency exits and what happens to child tasks on each.

Every trace here is modelled in Python beside the rule it illustrates — actor isolation, suspension and `Sendable` are stated language rules, and the Swift snippets are written-not-run (see "About this lesson").

## What concurrency and actors are
<!-- bite: 9f739883-9077-4bb3-8acd-44712c8996df -->

[[languages/08-swift/09-codable-and-json|Lesson 09]] left every model round-tripping through JSON, finished and at rest. But the work that fills a model is rarely finished when the screen asks for it: pictures load while you keep scrolling, and a screen can go away while its work is still running. What keeps several pieces of work moving at once without stepping on each other's data? An app loading pictures while you keep scrolling is the everyday shape of it. Swift's `async`/`await` lets a function pause at a call and let other work use the thread meanwhile, structured concurrency keeps child tasks inside their parent's lifetime, and an actor guards its state so only one task touches it at a time. This lesson traces each of those shapes as modelled steps, with the compiler's guarantees stated as rules rather than observed runs.

## Think of it like this
<!-- bite: 2aea9ad7-345f-44ca-b1c0-fd0df6d10ace -->

Think of one clerk behind a counter with a locked cabinet of photos. Only one customer may be served from the cabinet at a time: you hand in your request, the clerk steps into the cabinet, finds or files the photo, steps out, and hands it back. While the clerk is fetching something slow, the clerk steps out of the cabinet to let the next customer be served, and comes back to the desk afterwards. An actor is that cabinet and clerk in one type: outside calls queue for their turn, inside code works on the stored photos freely, and crossing the counter is the `await` you write.

**Where the analogy stops working.** A real clerk who steps out still holds the customer's place in mind, and the desk does not rearrange itself. An actor releases its protection at every `await` inside its own methods, so the state read before the pause may be different after it — the reentrancy trap later in this lesson. Nor does a real counter resume you on a different clerk: a suspended Swift function may resume on another thread.

## Where we stopped
<!-- bite: ac6c2680-29ee-421b-b845-4e8edb67a393 -->

The `LoadState` snippet from [[languages/08-swift/05-enums-and-pattern-matching|lesson 05]] is the thread so far, reached by name; this lesson adds standalone snippets of its own — the `loadProfile` fragment, the parallel and task-group fragments, the cancellation loop, the `ImageCache` actor and the `@MainActor` view model. No cumulative project folder was invented for them. A snippet shown in full is a whole programme; a snippet leaning on an `api`, a `Profile`, an `Image` or a repository defined elsewhere is labelled a fragment. Outputs are what each snippet should print or return, modelled in `scripts/diagrams/swift_course.py`; nothing here was run on the authoring machine.

## Terms used in this lesson
<!-- bite: 84e7b012-4f70-4744-96d0-ed2b431c33b2 -->

1. **Suspension point**: A place marked `await` where a function pauses, releases its thread to other work, and resumes later.
2. **Structured concurrency**: Child tasks started inside a scope, which cannot outlive that scope — the parent waits for, or cancels and awaits, every child.
3. **Actor**: A Swift type whose mutable state is touched by only one task at a time. Calls from outside cross to the actor and may wait their turn.
4. **`@MainActor`**: An annotation placing a type's work on the main actor, so UI-facing state changes happen on the main thread by construction.

## Terms used in this lesson: cancellation and sharing
<!-- bite: 1d2b6ce7-728a-4d98-bb12-929bebf029ab -->

5. **Cooperative cancellation**: Cancellation takes effect only where running code checks for it. Nothing forcibly stops your task.
6. **Reentrancy**: An actor letting another task in at an `await` inside its own method, so state read before that suspension can change under it.
7. **`Sendable`**: A mark on a type saying it is safe to pass across concurrency boundaries.
8. **Data race**: Two tasks touching shared mutable state without the isolation that keeps them apart — the bug Swift 6 strict checking turns into a compile error.

## async/await
<!-- bite: 85be550d-a37f-455f-b9af-511f93414c44 -->

```swift
func loadProfile(id: String) async throws -> Profile {
    let user = try await api.user(id: id)
    let posts = try await api.posts(for: id)     // sequential — waits for user first
    return Profile(user: user, posts: posts)
}
```

**`await` is a suspension point** — the thread is released to do other work, and your function resumes later, possibly on a different thread. **It is not blocking.**

## async/await: the sequential steps modelled
<!-- bite: 0bb61730-71df-467f-9983-4e7b84ce81c5 -->

This fragment leans on an `api` and a `Profile` defined elsewhere, so it stays a labelled fragment at the originals' depth. Modelled as work steps over the $2$ calls — user first, then posts — the sequential shape runs $2$ steps totalling $5$ modelled units, $2 + 3 = 5$, with the posts call only starting after the user call has returned, exactly as its comment says. The suspension itself is a stated rule, not a modelled schedule: at each `await` the thread is released to do other work, the function resumes later possibly on a different thread, and nothing blocks. The units count steps in the model; they claim no timing.

## Step 1: predict the cache
<!-- bite: 191a3810-9de0-409b-94fe-69774353802f -->

The actor fragment later in this lesson leans on a `URL` and an `Image`. Write its cache as a whole programme instead — literal string keys spelled out in the programme — and predict the two printed lines before you look at the code:

## Step 1: the programme
<!-- bite: 4b3def2b-4b92-4e66-b1ee-65331eb753a5 -->

```swift
actor ImageCache {
    private var storage: [String: String] = [:]

    func image(for key: String) -> String? { storage[key] }
    func store(_ image: String, for key: String) { storage[key] = image }
}

let cache = ImageCache()
await cache.store("sunset", for: "u1")
let cached = await cache.image(for: "u1")
print(cached ?? "missing")
print(await cache.image(for: "u2") ?? "missing")
```

**Done when** the programme should print `sunset` and then `missing`, in that order — written-not-run here, so on your machine the lines either match that or they do not, and deleting the `store` call should move the first line to `missing` by the same absent-key read modelled below.

## Running things in parallel
<!-- bite: ed66f9ed-ab68-4e27-ac5c-a114f88f7940 -->

The code above is sequential. To overlap independent work:

```swift
async let user = api.user(id: id)          // starts immediately
async let posts = api.posts(for: id)       // starts immediately
return Profile(user: try await user, posts: try await posts)
```

Or for a dynamic number:

```swift
let results = try await withThrowingTaskGroup(of: Item.self) { group in
    for id in ids { group.addTask { try await api.item(id) } }
    return try await group.reduce(into: []) { $0.append($1) }
}
```

**`async let` for a fixed known set; a task group for a variable number.** Using sequential `await`s where the work is independent is the most common performance mistake here.

## Running things in parallel: starts modelled
<!-- bite: 50d40335-6741-4574-bc0a-5e83d0581e92 -->

Modelled one start at a time. Under `async let`, both children — user and posts — start immediately, $2$ starts before either result is awaited, so in the model the makespan is the larger step, $\max(2, 3) = 3$ modelled units against the sequential $5$. That is an overlap shape in the model, not a timing claim: no clock was run. The task-group fragment is the same idea for a variable number: modelled over $3$ ids, it adds $3$ children and collects $3$ results, and this lesson claims no result order for the group. The rule for choosing stays as written: a fixed known set takes `async let`, a variable number takes a task group, and sequential `await`s on independent work are the common performance mistake.

## Structured concurrency
<!-- bite: 155f734d-e8b8-4729-928f-2ba62a8abdbe -->

**Child tasks cannot outlive their parent.** When the scope exits — normally, by throwing, or by cancellation — **all children are cancelled and awaited.**

That's the guarantee that makes this different from raw threads or unstructured callbacks: **no orphaned work, no leaked tasks.** It's the same insight as `defer` and RAII, applied to concurrency.

## Structured concurrency: three exits
<!-- bite: d96450ac-11e0-496c-b604-45067fd9e316 -->

Counted as listed, $3$ exits: normal, throwing, and cancellation. On each of the three, the modelled rule is the same shape — every child is cancelled and awaited, and no child outlives the exiting scope. That is the whole guarantee the notes claim over raw threads or unstructured callbacks: no orphaned work and no leaked tasks, the `defer` and RAII insight applied to concurrency. It is stated here as the language rule the fragments are written against, modelled as a boolean — child outliving parent is false on all $3$ exits — not as an observed schedule of any real run.

## Cancellation is cooperative
<!-- bite: 69b44164-0c99-47d8-a7b1-27984d4bbcfc -->

```swift
for item in items {
    try Task.checkCancellation()          // throws CancellationError
    await process(item)
}
```

**Nothing forcibly stops your task.** You must check. Most `async` standard-library functions check for you, so an `await`-heavy loop is usually fine — but **a long synchronous loop ignores cancellation entirely.**

**Don't swallow `CancellationError`** with `try?` — you'll keep working for a screen the user left → [[mobile/11-performance-and-battery|battery]].

## Cancellation is cooperative: the check modelled
<!-- bite: 75e82f44-8b6f-4522-b40f-bb4a3866cb53 -->

Modelled over $3$ items, $[10, 20, 30]$, with the check before each one. In the model the flag is raised after the first item is processed, so the check before the second item ends the loop: $1$ item processed, $2$ left unprocessed, and the `CancellationError` thrown by the check is the outcome the caller sees. That is the cooperative rule working as stated — nothing forcibly stopped anything; the check is the mechanism, most `async` standard-library functions check for you, and a long synchronous loop that never checks ignores cancellation entirely. Swallowing the error with `try?` would keep the loop working for a screen the user has left.

## Actors
<!-- bite: dd44b93d-5a48-4e7f-aa50-49062b3aa634 -->

An actor protects its mutable state — only one task touches it at a time:

```swift
actor ImageCache {
    private var storage: [URL: Image] = [:]

    func image(for url: URL) -> Image? { storage[url] }
    func store(_ image: Image, for url: URL) { storage[url] = image }
}

let cached = await cache.image(for: url)   // `await` — crossing into the actor
```

**Calls from outside are `async`**, because you may have to wait your turn. **Inside the actor, code is synchronous** and can touch state freely.

**Actor reentrancy is the subtle part:** an actor releases its lock at every `await` inside its own methods, so another task can enter. **State you read before an `await` may have changed after it.** Re-check invariants across suspension points — this is the actor equivalent of a check-then-act race.

## Actors: the hop trace modelled
<!-- bite: 2117b17e-adc7-4546-a0cc-9053ca1560b0 -->

Modelled over the Step 1 programme's one stored entry. Two outside calls queue through the actor in $8$ modelled steps: `A` calls `image`, enters the actor alone, reads storage, and leaves with the value; then `B` calls `store`, enters alone, writes storage, and leaves. One entry is held, `u1` mapping to `sunset`, and an absent key, `u2`, reads back no value. That serial trace is the modelled shape of the stated rule: calls from outside are `async` because the caller may wait its turn, while inside the actor code is synchronous and touches state freely. The original fragment leans on `URL` and `Image` types defined elsewhere, so its spelling stays a labelled fragment; the hop-by-hop isolation is the modelled part.

## Actors: reentrancy across an await
<!-- bite: ddf92e18-722d-4048-ba8d-8ad89591432a -->

Modelled as one count through one suspension. Inside an actor method the count is read as $1$ before an `await`. While the method is suspended, the actor's lock is released, another task enters and changes the count to $2$. On resuming, the method re-reads $2$ — not the $1$ it acted on. So the state read before the `await` may have changed after it, and any invariant built on the first reading has to be re-checked after the suspension point. That is the actor equivalent of a check-then-act race, stated as the language rule and traced here with two values; nothing in the model schedules a real task.

## `@MainActor`
<!-- bite: 91097e58-b4f1-42f5-bf23-f29b61d18a6d -->

```swift
@MainActor
final class FeedViewModel: ObservableObject {
    @Published private(set) var items: [Item] = []

    func load() async {
        let fetched = await repository.fetch()   // off the main actor
        items = fetched                          // back on main, guaranteed
    }
}
```

**UI updates must be on the main thread**, and `@MainActor` makes that a compile-time guarantee instead of a runtime crash. **Annotate view models and UI-facing types** → [[mobile/frameworks/ios/index|iOS]].

## `@MainActor`: two phases modelled
<!-- bite: 70d91a83-0235-4655-9e7f-e6e917a285d5 -->

Modelled as $2$ phases in order. The fetch runs off the main actor, producing the fetched value elsewhere. The assignment `items = fetched` then runs back on main, guaranteed — the stated compile-time guarantee the annotation buys, in place of a runtime crash for a wrong-thread UI update. The fragment leans on a view-model type, a repository and framework spellings defined elsewhere, so it stays a labelled fragment at the originals' depth, and the two phases are the modelled part: off main to fetch, on main to assign, every time. That is why the notes say to annotate view models and UI-facing types.

## `Sendable` and Swift 6
<!-- bite: 5ff9b587-7061-40ac-9186-1421d70e961b -->

`Sendable` marks a type as safe to pass across concurrency boundaries. Value types of `Sendable` parts are automatically `Sendable`; classes generally are not unless they're immutable or internally synchronised.

**Swift 6's strict concurrency checking turns data races into compile errors.** That's a genuinely significant guarantee — data races are among the hardest bugs to reproduce — and **migrating an existing codebase is substantial work**, mostly consisting of auditing shared mutable state you'd forgotten about.

**Enable it incrementally**, module by module, rather than all at once.

## `Sendable` and Swift 6: counted rules
<!-- bite: 4d4b6ae2-554e-4ba2-9848-ef0870fd76d5 -->

Counted as stated rules, $3$ of them. A value type whose parts are `Sendable` is automatically `Sendable`. A class generally is not, unless it is immutable or internally synchronised. And under Swift 6 strict checking a data race is a compile error — stated as the language rule, with no race compiled or observed here. The migration consequence from the notes stands with the rule: existing codebases take substantial work, mostly auditing shared mutable state that had been forgotten, so strict checking is enabled incrementally, module by module, rather than all at once.

## What replaced what
<!-- bite: 86869b60-690b-4306-8c9e-fbe57cc25cfa -->

| Old | Now |
|---|---|
| `DispatchQueue.async` | `Task { }` / `async let` |
| Completion handlers | `async throws` |
| `DispatchQueue.main.async` | `@MainActor` |
| `NSLock`, serial queues | `actor` |
| `DispatchGroup` | `withTaskGroup` |
| Combine (for one-shot) | `async/await` |

**Combine is still used** for streams and in existing codebases, but `AsyncSequence` covers much of it, and Apple's direction is clear.

## What replaced what: six rows
<!-- bite: 3e60e23e-e567-4f9a-94c9-a951c86811d7 -->

Counted as listed, $6$ rows: `DispatchQueue.async` to `Task { }` or `async let`; completion handlers to `async throws`; `DispatchQueue.main.async` to `@MainActor`; `NSLock` and serial queues to `actor`; `DispatchGroup` to `withTaskGroup`; and Combine for one-shot work to `async`/`await`. The table is the notes' map of where each older spelling lives now, kept whole. Its one exception is named in the notes and kept whole too: Combine is still used for streams and in existing codebases, while `AsyncSequence` covers much of it and Apple's direction is clear — a labelled reference at the originals' depth, not a modelled replacement.

## Seeing the actor trace
<!-- bite: 1e559afd-2f07-4a49-b036-67adcf74233c -->

One picture for the lesson: the sequential and parallel starts, the task group, the actor hop trace, reentrancy, and the `@MainActor` phases:

![Actor isolation traced as a labelled model: sequential awaits run user 2 then posts 3 for five modelled steps where parallel starts overlap to three, a task group collects three results, an actor admits one caller at a time through eight hop steps and reads back sunset, a reentrant read sees 1 before an await and 2 after, and a MainActor view model fetches off main then assigns on main](images/sw-actor-isolation.svg)

## Key insight
<!-- bite: f97c048b-be50-4314-b2f2-72178265bedc -->

**Swift's concurrency model makes the compiler responsible for what used to be discipline** — structured concurrency means no orphaned tasks, `@MainActor` means no wrong-thread UI updates, and `Sendable` means no data races. The cost is that the compiler now argues with you about ownership of shared state, which is the same trade Rust makes and worth the same acceptance.

## The concurrency in this lesson
<!-- bite: 5972527f-48cb-4aa5-9df5-fe5955a7c52b -->

1. **Sequential against parallel**: $2$ awaits in order, $5$ modelled units in all, against $2$ `async let` starts overlapping to $\max(2, 3) = 3$ modelled units — a shape, not a timing.
2. **Dynamic fan-out**: a task group over $3$ ids adding $3$ children and collecting $3$ results, order not claimed.
3. **Structured exits**: $3$ ways out — normal, throwing, cancellation — children cancelled and awaited on every one.
4. **Actor hops and reentrancy**: an $8$-step modelled trace, one task inside at a time, a stored `sunset` read back — and a count read as $1$ before an `await` re-read as $2$ after it.
5. **Boundaries**: `@MainActor` assigning on main after an off-main fetch, $2$ phases; `Sendable` rules counted, $3$; Swift 6 strict checking making a data race a compile error.

## Worked example 1: sequential against parallel starts
<!-- bite: 4cae27e5-6e01-49d6-b72e-90cfb678f852 -->

Trace the `loadProfile` work two ways, one operation at a time. The modelled steps are user $2$ units and posts $3$ units.

1. **Sequentially, the steps add.** $2 + 3 = 5$ modelled units, user first and posts second, because the posts `await` waits for the user call to return.
2. **In parallel, both start.** The two `async let` children start before either is awaited, so the modelled makespan is the larger step alone.
3. **The larger step.** $\max(2, 3) = 3$ modelled units.

**Answer:** $5$ modelled units sequential, $3$ modelled units overlapped — the same two results, with the starts overlapped in the model and no timing claimed.

## Worked example 2: a task group over three ids
<!-- bite: 5508c2f1-b0e5-484e-ab13-9cd6dc0055b0 -->

Run the group fragment over the ids `i1`, `i2` and `i3`, one child at a time:

1. **Add the children.** The loop adds $3$ tasks, one per id — `i1`, `i2`, `i3` — a variable number, which is the group case rather than `async let`.
2. **Collect the results.** Each child fetches its item, giving $3$ results in the modelled set.
3. **Exit the scope.** Normal exit, like the other $2$ exits, cancels and awaits every child, so none outlives the group.

**Answer:** $3$ children added, $3$ results collected, $0$ children outliving the scope — with no result order promised by this lesson's model.

## Worked example 3: the actor hop, store then read
<!-- bite: 4b850bb5-f31d-413c-a2f7-4f6ff46431ef -->

Trace the Step 1 programme's cache calls, one crossing at a time:

1. **Store `sunset` for `u1`.** The call crosses from outside into the actor, writes the entry inside, and leaves.
2. **Read `u1`.** The call crosses in again, reads the one stored entry, and leaves with `sunset`.
3. **Read `u2`.** No entry was ever stored under `u2`, so the read inside finds nothing and the programme prints the missing marker.

**Answer:** `sunset` on the first line and `missing` on the second — one entry stored, one absent key read back as no value, modelled in the diagram script.

## Worked example 4: reentrancy changes the count
<!-- bite: 2ab9ba49-9fac-415f-8137-d8e50239ea00 -->

Trace an actor method that reads a count, suspends, and re-reads it:

1. **Read before the suspension.** The count is $1$ inside the actor, and the method builds on that reading.
2. **Suspend at the `await`.** The actor releases its lock, so another task can enter in the meantime.
3. **The other task writes.** The count becomes $2$ while the first method is suspended.
4. **Re-read after resuming.** The method now sees $2$, where it expected the $1$ from step 1.

**Answer:** $1$ before the `await`, $2$ after it — the invariant must be re-checked across the suspension point, modelled in the diagram script.

## Common pitfalls and traps
<!-- bite: 824cd12d-4132-40f4-b5c3-d81afcd0f10c -->

1. **Sequential `await`s on independent work.** When the calls do not depend on each other, sequential awaits are the most common performance mistake here — start them together with `async let`, or use a group for a variable number.
2. **Treating an actor method as atomic.** An actor releases its lock at every `await` inside its own methods, so state read before a suspension may have changed after it. Re-check invariants across suspension points.
3. **Letting cancellation be swallowed.** Nothing forcibly stops a task, and a long synchronous loop ignores cancellation entirely. Checking with `Task.checkCancellation()` is the mechanism, and `try?` on `CancellationError` keeps working for a screen the user left.
4. **Hopping to the main actor by hand.** UI updates belong on the main thread, and `@MainActor` makes that a compile-time guarantee. Annotate view models and UI-facing types instead of relying on runtime discipline.
5. **Flipping strict checking on everywhere at once.** Swift 6 turns data races into compile errors, and migrating is substantial work. Enable it incrementally, module by module, auditing the shared mutable state it surfaces.

## Check your understanding
<!-- bite: 3ab3ab71-04e9-45b4-88b1-255866de59ce -->

Try each one before you open the answer.

1. <!-- q: mcq id="54ba5441" -->
   What does `await` do to the thread the calling function was running on?

   - [x] It releases the thread to do other work while the function is suspended
   - [ ] It blocks the thread until the awaited call returns
   - [ ] It stops the function permanently

   <details><summary>Answer</summary>

   It releases the thread. `await` is a suspension point: the function resumes later, possibly on a different thread, and it is not blocking.

   </details>

2. <!-- q: exact id="8158eaf3" answer="5" -->
   A modelled load runs a user step of $2$ units and then a posts step of $3$ units sequentially, waiting for the first to return before starting the second. How many modelled units is that in all?

   <details><summary>Answer</summary>

   $5$ modelled units — $2 + 3 = 5$, user first, exactly the sequential trace in Worked example 1.

   </details>

3. <!-- q: gap id="d5b28bdf" answers="parent" -->
   Under structured concurrency, child tasks cannot outlive their ___.

   <details><summary>Answer</summary>

   Parent. When the scope exits, normally, by throwing, or by cancellation, all children are cancelled and awaited.

   </details>

4. <!-- q: mcq id="7fc63c8d" -->
   A `@MainActor` view model awaits a fetch and then assigns the result to its published items. Where does that assignment run?

   - [ ] Off the main actor, wherever the fetch finished
   - [x] Back on the main actor, guaranteed
   - [ ] On whichever thread happened to resume the function

   <details><summary>Answer</summary>

   Back on main, guaranteed. The fetch runs off the main actor and the assignment returns to it — the compile-time guarantee `@MainActor` buys.

   </details>

5. <!-- q: open id="d1109c30" -->
   Why must an actor method re-check its invariants after an `await` inside the actor?

   <details><summary>Answer</summary>

   Model answer: the actor releases its lock at that suspension point, so another task can enter and change the state in between. A value read before the `await` may therefore be stale after it — the check-then-act race traced in Worked example 4.

   </details>

6. <!-- q: exact id="fea72dee" answer="4" -->
   A task group is modelled over the four ids `a`, `b`, `c` and `d`, adding one child per id. How many results should the modelled group collect?

   <details><summary>Answer</summary>

   $4$ results — one per child, the variable-number case the group exists for.

   </details>

## Check your understanding: worked problems
<!-- bite: fb3d8821-98e4-4a0f-84a3-3004012a03b1 -->

1. <!-- q: exact id="e7c52d59" answer="4" -->
   Two independent calls are modelled with step sizes $4$ units and $1$ unit. Started together with `async let`, what should the modelled makespan be, as the larger step alone?

   <details><summary>Answer</summary>

   $4$ modelled units — $\max(4, 1) = 4$, the overlap shape from Worked example 1 with fresh sizes and no timing claimed.

   </details>

2. <!-- q: exact id="a87225f3" answer="2" -->
   A cancellation loop checks before each of $5$ items, and cancellation is flagged after $2$ items have been processed. How many items should have been processed when the next check stops the loop?

   <details><summary>Answer</summary>

   $2$ items — the check before the third item ends the loop cooperatively, as the $[10, 20, 30]$ trace shows with $1$ of $3$.

   </details>

3. <!-- q: mcq id="0a9e9d3f" -->
   Which types are `Sendable` under the rules in this lesson?

   - [x] A value type whose parts are `Sendable`
   - [x] A class that is immutable or internally synchronised
   - [ ] A class with ordinary shared mutable state

   <details><summary>Answer</summary>

   The value type and the immutable or internally synchronised class. Classes generally are not `Sendable` unless they meet one of those conditions.

   </details>

4. <!-- q: open id="6a663284" -->
   A programme stores `"harbour"` for key `"k1"` in an actor cache, then prints the read for `"k1"` and the read for `"k2"`, each falling back to `"missing"`. Predict, from this lesson, the two lines it should print.

   <details><summary>Answer</summary>

   Model answer: `harbour` on the first line and `missing` on the second — the stored key reads back, the never-stored key reads as no value, exactly the Step 1 trace with fresh keys.

   </details>

## Practice — independent task
<!-- bite: d646c9bf-06fe-4009-9dd4-d470043a2c46 -->

1. Take the Step 1 programme and change the stored value. Predict both printed lines on paper first, then run the programme on your machine and compare.
2. On paper, trace the reentrancy example with the count starting at $1$ and the other task setting it to $2$. Write the two readings the suspended method sees, in order, then check them against Worked example 4.

**Done when** both predictions match what the programme should do — the new stored value on the first line, `missing` on the second — and you can trace $1$ before the `await` and $2$ after it without running anything.

## Tradeoffs, limits and extensions
<!-- bite: 261315b8-6523-4db6-af88-d7bd428c3766 -->

The bargain is stated in the original notes and kept whole: Swift's concurrency model makes the compiler responsible for what used to be discipline — structured concurrency with no orphaned tasks, `@MainActor` with no wrong-thread UI updates, `Sendable` with no data races — and the cost is that the compiler now argues with you about ownership of shared state, the same trade Rust makes. Around that bargain sit the two honest limits this lesson modelled rather than hid. Reentrancy means an actor is not a lock held across an `await`: protection pauses at every suspension point inside the actor, so invariants need re-checking there. And migration is substantial work, so strict checking is enabled incrementally, module by module, instead of all at once. Combine stays in the picture for streams and existing codebases, with `AsyncSequence` covering much of it — the direction is clear, the older spelling is not gone.

## Before moving on
<!-- bite: 31d36b78-a28b-48f7-8cce-d2acad012138 -->

Work now starts in parallel without outliving its scope, actors guard their state with reentrancy named plainly, and the main thread is a compile-time promise rather than a hope. One question remains open: how do you know any of that still holds after the next change? That is the next lesson's whole subject — tests that check the logic cheaply, and the tools that catch the races the compiler cannot see.

**Next:** [[languages/08-swift/11-testing-and-tooling|11 — Testing and Tooling]]. Swift Testing, what is worth testing, the sanitizers, and Thread Sanitizer's target in this lesson's races.

## Related
<!-- bite: c8197edd-30ab-4bee-bf4c-b41b37ed79c3 -->
- [[languages/08-swift/06-error-handling|error handling]] — cancellation is an error
- [[languages/09-kotlin/index|Kotlin coroutines]] — the same problem, similar shape
- [[os/06-concurrency-primitives|concurrency primitives]] — what's underneath
- [[languages/03-rust/13-concurrency|Rust's Send/Sync]] — the direct analogue of `Sendable`

## About this lesson
<!-- bite: a713cd4b-33f6-4ff6-b772-8df10d45688b -->

- **Not run yet:** no Swift compiler exists on the authoring machine (one bounded recheck: `which swift swiftc` found nothing; `/usr/bin/swift*`, `/opt/swift*/usr/bin/swiftc` and `~/.swiftly/bin/swift` do not exist; nothing was installed or downloaded), so the Step 1 programme and every trace above are what they should print or return, modelled in `scripts/diagrams/swift_course.py` (sequential steps $2 + 3 = 5$ against parallel starts overlapping to $\max(2, 3) = 3$ modelled units; a task group over $3$ ids collecting $3$ results; $3$ structured exits with no child outliving its parent; cancellation stopping after $1$ of $3$ items; an $8$-step actor hop trace reading back `sunset`; a reentrant count read as $1$ before an `await` and $2$ after; two `@MainActor` phases, fetch off main then assign on main; $3$ `Sendable` rules and $6$ replaced-what rows) — asserted there before drawing, not observed Swift behaviour. Suspension and resumption scheduling, actor-isolation mechanics beyond the modelled trace, `@MainActor` and view-model spellings, `Sendable` checking and the `AsyncSequence` direction stay labelled reference at the originals' depth. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/08-swift/06-error-handling|lesson 06]]–[[languages/08-swift/09-codable-and-json|lesson 09]]'s risks, ahead of any actor timing fixture.
- **Level:** Advanced. Part of [[languages/08-swift/index|Swift]]: structured concurrency, actors and reentrancy, `@MainActor`, and Swift 6 making data races a compile error. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Swift subject's pre-conversion lesson 10 notes and subject page (reference, Aug 2026).
