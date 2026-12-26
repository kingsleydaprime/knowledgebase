---
id: cd320359-d049-4719-9347-c567378d5726
kind: interview-bank
---

# Kotlin Interview Questions: Coroutines and Flow

Coroutines and Flow are the most important lesson in the subject: structured concurrency, dispatchers, cooperative cancellation, and the difference between `StateFlow` and `SharedFlow`. Each question links back to [[languages/09-kotlin/index|the Kotlin course]].

## Structured concurrency

### Structured concurrency
<!-- q: interview id="83a65b50" level="beginner" hot="2" -->

What is structured concurrency in Kotlin, and why does it matter?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Structured concurrency ties coroutines to a scope: a parent coroutine waits for its children, and if a child fails, the parent is cancelled too.
- Coroutines cannot outlive their scope, so work is never orphaned and leaks are bounded.
- `coroutineScope` waits for all children; `supervisorScope` lets siblings fail independently without cancelling each other.

**Follow-up:** What is the difference between `coroutineScope` and `supervisorScope`?

**Detail worth adding:** `coroutineScope` propagates failure — one failing child cancels the rest — while `supervisorScope` isolates siblings so one failure does not take down its brothers and sisters ([[languages/09-kotlin/05-coroutines-and-flow|lesson 05]]).

**Revise:** [[languages/09-kotlin/05-coroutines-and-flow|Coroutines and Flow]].

</details>

### Dispatchers
<!-- q: interview id="24e53d1b" level="beginner" hot="1" -->

What are `Dispatchers.Default`, `Dispatchers.IO` and `Dispatchers.Main`, and when do you use each?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `Dispatchers.Default` is for CPU-intensive work, backed by a thread pool sized to the CPU cores.
- `Dispatchers.IO` is for blocking I/O (disk, network), backed by a larger thread pool that parks blocked threads.
- `Dispatchers.Main` is the Android/UI thread: only UI work goes there, and it must never be blocked.
- Long-running or blocking work must leave `Main` with `withContext(Dispatchers.IO)` or `Default`, or the UI freezes.

**Follow-up:** What happens if you block `Dispatchers.Main`?

**Detail worth adding:** The UI thread stops processing frames and touch events, so the app freezes and Android may show an "Application Not Responding" dialog ([[languages/09-kotlin/05-coroutines-and-flow|lesson 05]]).

**Revise:** [[languages/09-kotlin/05-coroutines-and-flow|Coroutines and Flow]].

</details>

### CancellationException
<!-- q: interview id="fea4a430" level="intermediate" hot="2" -->

Why must you never catch `CancellationException` in a generic `catch`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `CancellationException` is the signal that a coroutine was cancelled; throwing it is how the coroutine stops.
- A generic `catch (e: Exception)` catches `CancellationException`, swallows the cancellation, and prevents the coroutine from stopping — breaking structured concurrency.
- The fix is to catch only the exceptions you can handle, or to use `catch (e: CancellationException) { throw e }` / rethrow, and to clean up in `finally` instead.

**Follow-up:** Where does cleanup belong if you cannot put it in a generic catch?

**Detail worth adding:** In a `finally` block, which runs whether the coroutine completes normally or is cancelled, so resources are released either way ([[languages/09-kotlin/05-coroutines-and-flow|lesson 05]]).

**Revise:** [[languages/09-kotlin/05-coroutines-and-flow|Coroutines and Flow]].

</details>

## Flow

### Cold versus hot
<!-- q: interview id="d8a2780b" level="beginner" hot="1" -->

What is the difference between a cold flow and a hot flow, and which is `StateFlow`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A cold flow (`flow { }`) does nothing until collected; each collector gets its own independent execution of the upstream block.
- A hot flow emits independently of collectors; new collectors may miss emissions that happened before they started.
- `StateFlow` is hot and stateful: it always holds the latest value, and a new collector immediately receives it.
- `SharedFlow` is hot and stateless: it replays a configurable history but has no mandatory "current" value.

**Follow-up:** When would you pick `StateFlow` over `SharedFlow`?

**Detail worth adding:** Use `StateFlow` for UI state that always has a current value to show; use `SharedFlow` for one-off events such as navigation or analytics where late subscribers should not necessarily replay old events ([[languages/09-kotlin/05-coroutines-and-flow|lesson 05]]).

**Revise:** [[languages/09-kotlin/05-coroutines-and-flow|Coroutines and Flow]].

</details>

### Flow collection and backpressure
<!-- q: interview id="098e2159" level="intermediate" hot="1" -->

How does `collect` work, and what is backpressure in a flow?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `collect` is a suspending function: it pauses the coroutine while the flow emits, and resumes for each value.
- A flow is sequential by default: each value is processed fully before the next is emitted.
- Backpressure means a slow collector naturally slows the producer, because `collect` suspends until the collector is ready — no buffer overflows unless you explicitly add one with `buffer` or `conflate`.

**Follow-up:** What does `buffer` do to backpressure?

**Detail worth adding:** `buffer` decouples producer and collector by adding an internal channel, so the producer can run ahead — at the cost of memory and the possibility of stale values being dropped by `conflate` ([[languages/09-kotlin/05-coroutines-and-flow|lesson 05]]).

**Revise:** [[languages/09-kotlin/05-coroutines-and-flow|Coroutines and Flow]].

</details>
