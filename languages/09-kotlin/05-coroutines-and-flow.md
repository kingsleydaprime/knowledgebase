---
id: 610c9bd1-c5d6-4fb6-9359-5a2af81eac08
---

# Coroutines and Flow

**A coroutine pauses at a slow wait without holding a thread, and Flow is a cold stream of values over time.**

## Before you start
<!-- bite: e1bd7cbc-b98d-4619-8860-581080404ff1 -->

You should already be able to trace the scope functions and the users collection operations from [[languages/09-kotlin/04-functions-and-idioms|04 — Functions and Idioms]], including why an `inline` lambda can carry behaviour into a call. That suspending-lambda idea is the door into this lesson.

After this lesson you will be able to:

1. Trace a `suspend` call that pauses without blocking its thread, and say where a `suspend` function may be called from.
2. Predict a parent-scope cancellation: every child it owns is cancelled, and none outlives it.
3. Distinguish `launch` from `async`, sequential awaiting from parallel starting, and the three dispatcher shapes named here.
4. Collect a cold Flow on paper, say when its producer runs, and choose between `StateFlow` and `SharedFlow` for a stated job.

The scheduling and cancellation traces below are explicit state models in the diagram script, labelled modelled; the Kotlin snippets leaning on Android types are labelled fragments, and nothing here was run on the authoring machine (see "About this lesson").

## What coroutines and Flow are
<!-- bite: 64fbb609-7c38-4cc0-ae40-2ea65c30c155 -->

But what runs while a screen waits for a network reply? In [[languages/09-kotlin/04-functions-and-idioms|lesson 04]] a function call finished before the next line ran. Background work is different: the reply may take a long time, and freezing the screen until it arrives is not an option. A coroutine is the piece of work that can pause at that wait. Flow is the stream-shaped version of the same idea: values arriving one after another, produced only when somebody is collecting them.

## Think of it like this
<!-- bite: 947c68f6-3587-485b-ad28-b744ec84c476 -->

Think of a cook who puts a pot on to simmer and, instead of standing stirring it until it is done, goes to chop vegetables at another board. The pot is not being watched every second, and the cook's hands are free. When the pot needs attention again, the cook picks it up where it left off. A coroutine pauses at a slow wait in the same way, and other work uses the meantime.

**Where the analogy stops working.** A cook chooses when to switch and can be interrupted mid-chop. A coroutine only pauses where the code says it may suspend, and it only notices cancellation where a suspending call or an explicit check looks for it. That edge is the whole cancellation section below, and forgetting it is a common bug.

## Where we stopped
<!-- bite: 2c56efa3-3197-4cc6-bac3-211c09983c15 -->

By name, the thread so far is the greet snippet and User preview, the maybe snippets, the UiState snippet, and the extension, scope-function and users-collection programmes from [[languages/09-kotlin/04-functions-and-idioms|lesson 04]]. This lesson adds standalone snippets of its own — the `loadProfile` suspend snippet, the parallel `async` snippet, the cooperative-cancellation loop and the cold `observeUsers` Flow — plus labelled fragments leaning on Android types (`ViewModel`, its scope, repositories and Compose collection). No cumulative project folder is claimed for any of them, and nothing was run on the authoring machine: outputs are what each snippet should do, modelled as explicit state traces in `scripts/diagrams/kotlin_course.py`.

## Terms used in this lesson
<!-- bite: 06c13684-dfda-46a7-8f8b-eea73622873b -->

1. **Coroutine**: A computation that can suspend — pause at a wait — without blocking a thread. Other work runs in the meantime, and the coroutine resumes when its result is ready.
2. **`suspend` function**: A function marked `suspend` that may pause at a slow call. It may only be called from another suspending function or from a coroutine.
3. **Scope**: The owner of a set of coroutines. Work started in a scope is tied to that scope's life, so children cannot outlive their parent.
4. **Dispatcher**: The label saying which kind of thread pool a coroutine runs on — blocking work, CPU work or the UI thread. Three shapes are named below.

## Terms used in this lesson: launching, cancelling and streaming
<!-- bite: 94ac505b-9a96-4ec8-a760-38a84ff1225f -->

5. **`launch` and `async`**: The two ways to start coroutine work. `launch` fires and forgets, for side effects; `async` returns a `Deferred` whose result you take with `await`.
6. **Cooperative cancellation**: Cancellation takes effect only where the running code checks for it — at a suspension point, or where `ensureActive()` is called. Nothing forcibly stops a coroutine.
7. **Flow**: A cold asynchronous stream of values over time — the coroutine equivalent of a sequence. Nothing runs until a collector collects it.
8. **`StateFlow` and `SharedFlow`**: Hot counterparts to Flow. They exist whether or not anyone is collecting: `StateFlow` always holds a current value for state, `SharedFlow` carries events.

## The idea
<!-- bite: 5415b643-5eab-4713-a85a-8f7c4b7adebb -->

**A coroutine is a computation that can suspend without blocking a thread.**

```kotlin
suspend fun loadProfile(id: String): Profile {
    val user = api.user(id)          // suspends. The THREAD is released.
    val posts = api.posts(id)
    return Profile(user, posts)
}
```

**Sequential-looking code that doesn't block.** No callbacks, no `CompletableFuture` chains. `suspend` marks a function that may suspend, and it can only be called from another suspending function or a coroutine.

**Thousands of coroutines can run on a handful of threads**, because a suspended coroutine isn't holding one. That is the stated shape of the model: a paused coroutine is saved state waiting to resume, not a parked thread. The diagram script models $1{,}000$ such states against a handful of modelled threads as a count only; no scheduling, timing or thread behaviour was observed on this machine.

## Structured concurrency — the guarantee
<!-- bite: 7df0b81c-da6f-4665-9d6f-fc44ff5b0606 -->

**Every coroutine has a scope, and children cannot outlive the parent.**

```kotlin
class FeedViewModel : ViewModel() {
    fun load() {
        viewModelScope.launch {          // cancelled when the ViewModel clears
            val items = repo.fetch()
            _state.value = Success(items)
        }
    }
}
```

A labelled fragment leaning on Android types (`ViewModel`, `repo`, `Success`) defined elsewhere. **`viewModelScope` cancels everything when the screen goes away** — as a language and lifecycle rule stated in the notes, modelled below as an explicit state trace, not as a run observed here. That's the guarantee that makes this different from raw threads: **no leaked work, no callbacks firing into a dead screen** → [[mobile/03-the-app-lifecycle|the lifecycle]].

## Structured concurrency: how parent and children end together
<!-- bite: 45359ee8-8c3b-4155-88ff-ab108f0e767c -->

Model the tree as states. The picture below is labelled modelled: a parent owns a fetch child and a render child, and cancelling the parent puts both children into the cancelled state — $2$ cancelled, $0$ complete.

![Structured concurrency cancellation traced as a labelled state model: a parent scope launching a fetch child and a render child is cancelled, both children end cancelled with none complete, and the scope is cleaned up so no child outlives the parent](images/kt-structured-concurrency.svg)

**The scopes you'll use:** `viewModelScope`, `lifecycleScope`, `coroutineScope { }` (inside a suspend function), and `GlobalScope` — **which you should essentially never use**, because it has no lifecycle and leaks by design. That is $4$ named scopes: three tied to a life, and one deliberately left out of the normal path.

## Parallel work
<!-- bite: 15799b89-407a-43f5-bd09-dabbf0f6fbb6 -->

```kotlin
// Sequential — waits for user before starting posts
val user = api.user(id)
val posts = api.posts(id)

// Parallel
coroutineScope {
    val user = async { api.user(id) }
    val posts = async { api.posts(id) }
    Profile(user.await(), posts.await())
}
```

**`launch` fires and forgets; `async` returns a `Deferred` you `await`.** Writing sequential `await`s where the work is independent is the most common performance mistake.

## Step 1: predict sequential against parallel, on paper
<!-- bite: 5e5b1269-a85e-4e8f-a8a3-2dd9c9ec1420 -->

Model each shape in whole awaited units — one unit per piece of work, no timing claimed. Sequentially, `user` starts and completes before `posts` starts: the trace ends at unit $2$. In parallel, both `async` bodies start at unit $0$ and complete at unit $1$: the trace ends at unit $1$. The two `await` calls on the `Deferred` values are counted at $2$ in the model.

**Done when** your prediction says sequential totals $2$ units with posts starting only after user completes, parallel totals $1$ unit with both starting together, and you can point at the two `async` lines as the start of the work and the two `await` lines as only where the results are taken.

## Dispatchers
<!-- bite: 2d0d2e55-36bb-4010-b266-d6d85cf41d4e -->

```kotlin
withContext(Dispatchers.IO)      { database.query() }   // blocking I/O
withContext(Dispatchers.Default) { heavyComputation() } // CPU work
withContext(Dispatchers.Main)    { updateUi() }         // Android UI thread
```

Labelled fragments: `database`, `heavyComputation` and `updateUi` are spelled shapes for the three jobs, not programmes run here. The three dispatcher shapes are $3$: blocking work, CPU work and the UI thread.

## Dispatchers: main-safety as a stated convention
<!-- bite: b8020f7f-fcc9-47fc-8ab0-b52223807a99 -->

**A suspending function should be safe to call from any dispatcher** — it should switch internally rather than requiring the caller to know. That's the "main-safety" convention, and Retrofit and Room both follow it, so you rarely need `withContext(Dispatchers.IO)` around them.

That paragraph is a stated convention from the notes, labelled `[reference]` here: this lesson neither calls Retrofit or Room nor observes a dispatcher switch. What you can check on paper is only the shape — a caller invoking a suspending function without first naming a dispatcher, and the function doing its own internal switch at the boundary its author chose.

## Cancellation is cooperative
<!-- bite: ed13d0f3-2897-46e1-8758-da4aa8a14306 -->

```kotlin
suspend fun process(items: List<Item>) {
    for (item in items) {
        ensureActive()            // throws CancellationException if cancelled
        heavyWork(item)
    }
}
```

**Nothing forcibly stops a coroutine.** Suspending functions in the standard library check for cancellation, so an `await`-heavy loop is fine — **but a long CPU-bound loop with no suspension points ignores cancellation completely.**

Modelled down to counts over items $1$, $2$, $3$ and $4$: with `ensureActive()` checked before each item, cancelling after the second processed item stops the trace at $2$ processed. The same loop with no check processes all $4$ in the model. The counts are the model's; the rule they stand for is the stated one above.

## Cancellation is cooperative: never swallow it
<!-- bite: 8e4648f3-d9c1-4a39-a9bb-e74983e400af -->

**Never catch `CancellationException` and swallow it:**

```kotlin
try { work() }
catch (e: CancellationException) { throw e }    // ← rethrow, ALWAYS
catch (e: Exception) { handle(e) }
```

**A generic `catch (e: Exception)` swallows cancellation** and breaks structured concurrency. This is a real and common bug. In the model, the generic catch returns a handled state with the cancellation lost; the rethrow branch carries the cancellation out. That modelled difference is the whole point of the two catch blocks: order them with the specific rethrow first, or the generic one will eat the signal.

## Flow
<!-- bite: edb7431f-e1a2-47f7-9961-4b53d8727c3c -->

**A cold asynchronous stream** — the coroutine equivalent of a sequence.

```kotlin
fun observeUsers(): Flow<List<User>> = flow {
    while (true) {
        emit(api.users())
        delay(30_000)
    }
}

viewModelScope.launch {
    repo.observeUsers()
        .map { it.filter(User::isActive) }
        .catch { emit(emptyList()) }
        .collect { _state.value = it }
}
```

Labelled fragments leaning on `api`, `repo` and `_state` defined elsewhere. **Cold** means nothing runs until you `collect`, and each collector gets its own execution.

## Flow: collecting a cold stream on paper
<!-- bite: 87525454-18c1-461a-939b-f07226a572e3 -->

Model the producer with a run counter. Building the flow runs it $0$ times. A first collection runs it once and yields two polls: the active names from the first poll, then the active names from the second. The `map` step keeps only active users, so the modelled emissions are the Ada-only list first and the Ada-and-Kemi list second. A second collector runs the producer again — the counter reaches $2$ — and sees the same two emissions, because cold means each collector gets its own execution.

**Done when** your prediction says $0$ runs before collecting, $1$ run for the first collector with $2$ emissions after filtering, and a second run for a second collector giving the same emissions again. The `catch` step above is modelled only at the depth the original states it: a failure recovers to an empty list. No channel machinery is claimed in this lesson beyond that, because the original depth does not go there.

## Flow: `StateFlow` and `SharedFlow` are hot
<!-- bite: 6714ba2d-f773-4f4e-9c61-29c878e60a40 -->

**`StateFlow` and `SharedFlow` are hot** — they exist independently of collectors:

```kotlin
private val _state = MutableStateFlow<UiState>(Loading)
val state: StateFlow<UiState> = _state.asStateFlow()      // always has a current value
```

**`StateFlow` for state** (always has a value, conflates, deduplicates equal values). **`SharedFlow` for events** (no initial value, doesn't deduplicate) → [[mobile/05-state-and-architecture|architecture]].

Modelled as histories: three offered state values — Loading, Success, then Success again — leave a `StateFlow` history of $2$, because the equal value is deduplicated. Two equal events through a `SharedFlow` history stay $2$, because events are not deduplicated. The histories are the Python model's; the deduplication contrast is the stated rule they illustrate.

## Flow: the Android idiom, `stateIn` and Compose
<!-- bite: 8b248cba-4f8e-4751-abbc-b068108df19b -->

**The Android idiom:**

```kotlin
val uiState: StateFlow<UiState> = repo.observeItems()
    .map { UiState.Success(it) }
    .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), UiState.Loading)
```

**The 5-second grace period keeps the upstream alive through a configuration change** instead of restarting the query on every rotation. Modelled as a stated countdown: resubscribing inside $5{,}000$ milliseconds restarts upstream $0$ times in the trace; after the grace expires, upstream stops once. The milliseconds are the original's number for the rule, not a measured wait.

**And in Compose: `collectAsStateWithLifecycle()`, not `collectAsState()`** — the latter keeps collecting while backgrounded, wasting work and battery. **This is one of the most common Android mistakes.** Labelled `[reference]` here: no Compose code was run, and the battery cost is the original's stated claim, softened to the shape of the warning rather than a measurement.

## Exceptions
<!-- bite: 9b8f9aa6-177f-40b9-a657-61d74471dcbd -->

**`launch` propagates exceptions up and cancels the scope; `async` holds them until you `await`.**

```kotlin
supervisorScope {
    launch { mayFail() }     // failure does NOT cancel siblings
    launch { alsoRuns() }
}
```

**`coroutineScope` cancels all children if one fails; `supervisorScope` doesn't.** Use supervisor when children are independent.

## Exceptions: which scope for which job
<!-- bite: d0a2beca-78f3-4b53-8b2a-5050a5fbf731 -->

Model the two scopes over the same pair of children, `mayFail` and `alsoRuns`. Under the modelled `coroutineScope` rule, one failure cancels the sibling: $1$ cancelled, $0$ completed. Under the modelled `supervisorScope` rule, the sibling completes: $0$ cancelled, $1$ completed. Those are state traces of the stated rules, not exceptions observed from a run.

Reach for the plain scope when the children are one job in pieces, so a failure should take the whole job down. Reach for the supervisor when the children are independent errands that happen to share a parent, so one errand failing must not cancel the others.

## Key insight
<!-- bite: 65ffbffe-1e01-428d-a865-f19b8eee28b3 -->

**Coroutines make asynchronous code look sequential, and structured concurrency makes it impossible to leak** — a scope that dies takes its work with it. The two things that bite are **swallowing `CancellationException` in a generic catch**, and **CPU-bound loops with no suspension points that ignore cancellation entirely.** Get those right and the model mostly disappears.

## Worked example 1: sequential, then parallel
<!-- bite: 1f060dc3-f821-4180-9326-aca36a638777 -->

Trace the original pair one step per line, in modelled units:

1. **Sequential start.** `api.user(id)` runs first and must complete — unit $1$ — before the next line is reached.
2. **Sequential second.** `api.posts(id)` starts after that completion and ends the trace at unit $2$.
3. **Parallel start.** Inside `coroutineScope`, both `async` bodies start at unit $0$; neither waits for the other's completion.
4. **Parallel take.** `user.await()` and `posts.await()` each take their result: $2$ awaits, trace ending at unit $1$.

**Answer:** the work is the same two pieces either way; only the starting order changes, and starting independent work together is the whole improvement.

## Worked example 2: cancelling the parent
<!-- bite: f6bc7d42-8bbb-416e-8f1c-ff50e301d59d -->

Trace the modelled tree from the picture, one state at a time:

1. **Owned.** The parent scope holds the fetch child and the render child; both are running under it.
2. **Cancelled.** The parent is cancelled — in the fragment, the screen's scope clearing is the stated trigger.
3. **Propagated.** Each child moves to the cancelled state: fetch cancelled, render cancelled.
4. **Counted.** Cancelled children total $2$; completed children total $0$. Nothing is left running under a dead parent.

**Answer:** $2$ cancelled and $0$ complete — that is the no-leak guarantee drawn as states. A `GlobalScope` child would sit outside this tree entirely, which is exactly why the lesson says essentially never to use it.

## Worked example 3: collecting a cold Flow twice
<!-- bite: 62cb25ee-3484-4d79-a827-0fbe1ad45223 -->

Trace `observeUsers` through the modelled counter:

1. **Built, not run.** The `flow { }` builder returns a cold stream; the producer counter is still $0$.
2. **First collector.** Collecting runs the producer once. The `map` filter keeps active users only: first emission the Ada-only list.
3. **Second emission.** The next poll keeps Ada and Kemi: second emission has $2$ names.
4. **Second collector.** A fresh collection runs the producer a second time — counter $2$ — and receives the same emissions, because each collector gets its own execution.
5. **Failure shape.** If the source fails, the stated `catch` recovers to an empty list in the model.

**Answer:** $0$ runs cold, $1$ run per collector, $2$ emissions per run in this trace, and filtering happens on the way to the collector.

## The Kotlin in this lesson
<!-- bite: 36522541-07de-4c0c-9f05-f1e3e73d8727 -->

1. **Suspending functions**: `suspend` marks work that may pause without blocking a thread, callable only from a suspending context (modelled state counts, a labelled rule for any observed scheduling).
2. **Structured concurrency**: scopes own children — `viewModelScope`, `lifecycleScope`, `coroutineScope`, never `GlobalScope` — and cancelling a parent cancels its $2$ modelled children with $0$ completing.
3. **Parallel work**: `launch` fires and forgets, `async` returns a `Deferred` to `await`; independent work started together traces $1$ modelled unit against $2$ sequential.
4. **Dispatchers**: IO, Default and Main as labelled fragment shapes, with main-safety a stated convention labelled `[reference]`.
5. **Cooperative cancellation**: checks at suspension points stop a modelled loop at $2$ of $4$ items; no-check loops ignore it, and a generic catch that swallows it breaks the signal.
6. **Flow**: cold streams run per collector ($0$ runs until collected, then $1$ per collector in the model); `StateFlow` holds and deduplicates a current value, `SharedFlow` carries non-deduplicated events, and supervisor scopes isolate independent children.

## Common pitfalls and traps
<!-- bite: bcb8d635-53d8-428f-8e10-9e520c66dcf0 -->

1. **Swallowing `CancellationException` in a generic catch.** It turns a cancelled scope into a running one. Catch it first and rethrow it, always.
2. **Writing a long CPU loop with no suspension point and expecting cancellation.** Nothing checks, so nothing stops. Check with `ensureActive()` or suspend inside the loop.
3. **Sequentially awaiting independent work.** Two `await`s in a row where the work could start together doubles the modelled trace. Start both with `async`, then await.
4. **Starting work in `GlobalScope`.** With no owning scope there is nothing to cancel it and nothing to stop it outliving its screen. Use the smallest scope that owns the job.
5. **Expecting a cold Flow to run before anyone collects, or a `StateFlow` to replay events like a stream.** Cold means $0$ runs until collection; state flows hold a current value instead. Pick hot or cold for the job, not by habit.

## Check your understanding
<!-- bite: 0adcc783-60d5-4970-99db-ee8fc4a528e8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ec5417f1" -->
   Where may a `suspend` function be called from?

   - [ ] Anywhere, including ordinary non-suspending code
   - [x] Only from another suspending function or a coroutine
   - [ ] Only from `GlobalScope`

   <details><summary>Answer</summary>

   Only from a suspending function or a coroutine. The mark is a promise the caller must be able to pause too — a plain caller has nowhere to put the pause.

   </details>

2. <!-- q: exact id="25afca9b" answer="2" -->
   A parent scope owning a fetch child and a render child is cancelled. In the modelled trace, how many children end cancelled?

   <details><summary>Answer</summary>

   $2$ cancelled, $0$ complete — the whole owned tree takes the parent's cancellation.

   </details>

3. <!-- q: gap id="9f833ef9" answers="async" -->
   `launch` fires and forgets for side effects; ___ returns a Deferred whose result you take with await.

   <details><summary>Answer</summary>

   `async`. It starts the work and hands back a handle, so independent pieces can start before either result is taken.

   </details>

4. <!-- q: mcq id="d43ac64c" -->
   A critical screen job must stop when its screen goes away, and a CPU-bound loop inside it ignores a cancellation signal. What is wrong?

   - [x] The loop never reaches a suspension point or check, so cooperative cancellation never takes effect
   - [ ] The dispatcher is Main rather than Default
   - [ ] The job should have been started with async

   <details><summary>Answer</summary>

   Cancellation is cooperative: with no suspension point and no `ensureActive()`, nothing ever looks at the signal. In the model such a loop processed all $4$ items despite cancellation.

   </details>

5. <!-- q: open id="fef3191a" -->
   Why is `GlobalScope` essentially never the right answer, stated in scope terms?

   <details><summary>Answer</summary>

   Model answer: work in `GlobalScope` has no owning scope, so nothing cancels it when its screen or job ends and its children can outlive the thing that started them — the leak structured concurrency exists to prevent. Start the work in the smallest scope that owns its life.

   </details>

6. <!-- q: exact id="40b02ee9" answer="0" -->
   A cold Flow is built but not yet collected. How many times has its producer run in the model?

   <details><summary>Answer</summary>

   $0$ times. Cold means the builder only describes the stream; a collector is what runs it.

   </details>

## Check your understanding: worked problems
<!-- bite: d8662538-e8cf-4d5c-8a81-bc2ba93d2827 -->

1. <!-- q: exact id="f2e37f4b" answer="1" -->
   Sequential awaiting of two equal pieces of work traces $2$ modelled units. Started in parallel with two `async` bodies, the same trace ends at how many units?

   <details><summary>Answer</summary>

   $1$ unit — both start at unit $0$, so the trace ends when both have completed one unit of work.

   </details>

2. <!-- q: exact id="36b94be9" answer="2" -->
   A modelled `StateFlow` is offered Loading, then Success, then Success again. How many values in its deduplicated history?

   <details><summary>Answer</summary>

   $2$ values — Loading and one Success. The repeated equal Success is deduplicated because a state flow holds a current value.

   </details>

3. <!-- q: exact id="44f00861" answer="2" -->
   Two equal events are sent through the modelled `SharedFlow`. How many events in its history?

   <details><summary>Answer</summary>

   $2$ events. Events are not deduplicated, unlike a current state value.

   </details>

4. <!-- q: open id="e261adbf" -->
   A loop checks `ensureActive()` before each of four items and is cancelled after the second item. Walk the trace: how many items are processed, and what does the unchecked version of the same loop do instead?

   <details><summary>Answer</summary>

   Model answer: the checked loop processes items $1$ and $2$, then the next check throws the modelled cancellation, so $2$ processed. The unchecked loop never looks at the signal and processes all $4$ — the stated rule, modelled, not a timed run.

   </details>

## Practice — independent task
<!-- bite: 58866353-0fbe-4fd8-84ad-671015aba018 -->

1. On paper, retrace the sequential and parallel pair with the posts piece starting first. Predict both modelled totals before checking them against Step 1.
2. Draw the cancellation tree for a parent with three children of your own naming, then count cancelled and completed states when the parent is cancelled.
3. Write out the `observeUsers` collection for a third poll of your own choosing. Predict the filtered emission and the producer-run count after two collectors.

**Done when** every prediction matches the modelled traces — $2$ units sequential against $1$ parallel, $3$ cancelled and $0$ complete in your tree, $0$ producer runs before collecting and $1$ per collector — and you can say which scope owns each piece of work you traced.

## Tradeoffs, limits and extensions
<!-- bite: 2fb81440-014f-4a85-9097-808fce75e195 -->

Sequential-looking suspension buys readable asynchronous code at the price of discipline the compiler cannot fully supply: cancellation only lands where code checks, a generic catch can silently eat it, and independent work awaited in order quietly serialises. Structured scopes trade the freedom of unowned background work for a tree that always cleans up after its parent, which is why the unowned scope is the one named as never. Every scheduling, timing, dispatcher-switch and battery claim in this lesson stays labelled: traces are explicit state models, dispatcher and main-safety shapes are stated `[reference]`, and no coroutine here ran on this machine.

## Before moving on
<!-- bite: 6b69b228-cd55-4ccf-8e0d-a252612a9ee2 -->

The suspend snippet pauses without holding a thread, the scope tree cancels $2$ modelled children with none completing, the parallel trace finishes in $1$ modelled unit against $2$, and the cold Flow runs $0$ times until collected. One habit from the earlier lessons has not been opened yet: how the types themselves are declared — open or closed, visible or hidden, delegated or inherited — and what happens where Kotlin meets Java in the same file tree.

**Next:** [[languages/09-kotlin/06-classes-objects-and-interop|06 — Classes, Objects and Java Interop]]. The object model with its inverted defaults, delegation by `by`, and the annotations Java callers need.

## Related
<!-- bite: 24c0685a-fde1-44f2-a7c5-c8ed5fc15cbc -->
- [[languages/09-kotlin/04-functions-and-idioms|functions]] — `inline` and suspending lambdas
- [[languages/08-swift/10-concurrency-and-actors|Swift concurrency]] — the same problem, similar shape
- [[mobile/frameworks/android/index|Android]] — where this is used daily
- [[languages/01-java/index|Java concurrency]] — what this replaces

## About this lesson
<!-- bite: c0b53b8a-bbd9-4cbc-98d0-a0c155ddb644 -->

- **Not run yet:** no Kotlin compiler exists on the authoring machine (one bounded recheck: `which kotlinc kotlin` found nothing; `~/.sdkman/candidates/kotlin/*/bin/kotlinc`, `/opt/kotlin*/bin/kotlinc` and `/usr/share/kotlin/bin/kotlinc` do not exist; nothing was installed or downloaded), so the suspend, parallel, cancellation and Flow snippets above are what they should do, modelled in `scripts/diagrams/kotlin_course.py` ($3$ dispatcher shapes and $4$ named scopes with `GlobalScope` excluded; sequential $2$ modelled units against parallel $1$; a parent cancellation cancelling $2$ children with $0$ complete; a checked cancellation loop stopping at $2$ of $4$ items while an unchecked loop processes $4$; `coroutineScope` cancelling $1$ sibling against `supervisorScope` completing it; a cold producer running $0$ times before collection and once per collector thereafter, counter $2$ after two collectors; `StateFlow` deduplicating a repeated Success to a history of $2$ while two equal `SharedFlow` events stay $2$; the stateIn grace modelled at $5{,}000$ milliseconds with $0$ restarts inside it) — asserted there before drawing, not observed Kotlin behaviour, and every scheduling trace is labelled modelled. Dispatcher switching, main-safety, the `stateIn` grace-period outcome at runtime and the Compose collection cost are stated as language or framework rules from the original notes, labelled `[reference]` where they go beyond the modelled traces, not measured here. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/09-kotlin/01-installing-and-setting-up-kotlin|lesson 01]]–[[languages/09-kotlin/08-multiplatform-and-performance|lesson 08]]'s risks, ahead of any dispatcher-timing check.
- **Level:** Advanced. Part of [[languages/09-kotlin/index|Kotlin]]: structured concurrency, dispatchers, cooperative cancellation, and `StateFlow` against `SharedFlow` — the most important note in the subject. The subject stays deliberately shorter than the Java subject because the Java course covers the shared JVM; this lesson covers what Kotlin adds. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Kotlin subject's pre-conversion lesson 05 notes and subject page (reference, Aug 2026).
