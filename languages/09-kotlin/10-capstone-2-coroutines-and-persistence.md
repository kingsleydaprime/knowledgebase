---
id: 0372ecff-f41d-489a-bb1d-d4fb72836d0f
---

# Capstone 2: Coroutines and Persistence

**Status changes become asynchronous with coroutines, and orders are saved as they change — the till stays responsive while orders move through the kitchen.**

## Before you start
<!-- bite: f847db69-f810-49af-95bc-65d185a1edeb -->

You need coroutines and Flow from [[languages/09-kotlin/05-coroutines-and-flow|05 — Coroutines and Flow]], structured concurrency and `CancellationException` from the same lesson, and the `Order`/`OrderStatus` model from capstone 1. You should be able to launch a coroutine and say why `CancellationException` must not be swallowed. This lesson adds an `OrderService` that moves an order through states inside a coroutine and persists each change to `orders.json`.

## What this capstone adds
<!-- bite: ae650ca3-883b-493f-9cb3-f58a106d1b15 -->

A till that blocks while saving an order is a till that freezes. This lesson makes status changes run in a coroutine so the caller does not wait on disk, and writes each order to disk as it changes. Structured concurrency keeps the pending saves bounded: the service tracks its jobs and cancels them on shutdown.

## Think of it like this
<!-- bite: 69760f36-f87a-4646-9d0d-0d2a5d4a4408 -->

Think of the kitchen's order board. When a ticket moves from "ordered" to "preparing", someone erases it and rewrites it in the new column. Doing that by hand, one ticket at a time, blocks the board while the eraser is in motion. Coroutines are the assistant who updates the board in the background while the kitchen keeps calling out orders, and saving to disk is the eraser — slow, but it does not have to stop the whole kitchen.

## Where we stopped
<!-- bite: a9dd8e9d-0a67-4c60-9bb5-30710a96e949 -->

`kt-till/` holds `Dish`, `OrderStatus` and `Order` from capstone 1, with serialisation but no runtime state and no asynchrony. Orders exist only as values in memory. This lesson adds `OrderService`, a mutable collection of orders, and the coroutine that moves them.

## Terms used in this lesson
<!-- bite: 42d09b57-6928-43a6-ae54-7d8f83fe9ad3 -->

1. **Structured concurrency**: Coroutines tied to a scope so a parent waits for children and failures propagate.
2. **`launch`**: Starts a coroutine without blocking the caller; returns a `Job` you can join or cancel.
3. **`withContext`**: Switches the coroutine to a different dispatcher (for example `Dispatchers.IO` for disk work) without blocking the thread.
4. **`CancellationException`**: The signal that stops a coroutine; must never be swallowed by a generic `catch`.

## OrderService
<!-- bite: 9bdd472a-8c11-40c4-b4ad-70783fe2bf00 -->

`kt-till/src/OrderService.kt`:

```kotlin
import kotlinx.coroutines.*
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import java.io.File

class OrderService(private val scope: CoroutineScope = CoroutineScope(SupervisorJob())) {

    private val orders = mutableMapOf<Int, Order>()
    private val saveJobs = mutableSetOf<Job>()

    fun place(order: Order) {
        orders[order.id] = order
        scheduleSave(order)
    }

    fun setStatus(orderId: Int, status: OrderStatus) {
        val order = orders[orderId] ?: return
        val updated = order.copy(status = status)
        orders[orderId] = updated
        scheduleSave(updated)
    }

    private fun scheduleSave(order: Order) {
        val job = scope.launch {
            saveOrderToDisk(order)
        }
        saveJobs.add(job)
        job.invokeOnCompletion { saveJobs.remove(job) }
    }

    private suspend fun saveOrderToDisk(order: Order) {
        withContext(Dispatchers.IO) {
            File("orders.json").writeText(Json.encodeToString(order))
        }
    }

    fun shutdown() {
        scope.cancel()
    }
}
```

`SupervisorJob()` means one failing save does not cancel its siblings — each order's persistence is independent, matching the kitchen where one slow ticket does not hold up the others. `scheduleSave` launches each save and tracks the `Job` so the service knows what is still in flight. `saveOrderToDisk` suspends on `Dispatchers.IO` so the disk write never blocks the calling thread.

Saving one order at a time to the same file overwrites earlier orders — a deliberate simplification for this stage; a real till would append or use a proper store. The next lesson can replace `writeText` with an append or a batch.

## Check your understanding
<!-- bite: c66d0ef2-c70b-4c25-a3cf-5762dba7c655 -->

1. <!-- q: mcq id="placeholder" -->
   Why is `SupervisorJob()` used instead of a plain `Job`?

   - [ ] So one slow save blocks all others
   - [x] So one failing save does not cancel its siblings
   - [ ] To make saves run on the Main dispatcher

   <details><summary>Answer</summary>
   With a supervisor, a child's failure does not propagate to cancel its siblings — each order's save is isolated, like one slow ticket not holding up the whole kitchen.
   </details>

2. <!-- q: gap id="placeholder" answers="Dispatchers.IO|IO" -->
   Disk writing runs on ___, so it never blocks the calling thread.

   <details><summary>Answer</summary>
   `Dispatchers.IO` — the dispatcher for blocking disk and network work.
   </details>

3. <!-- q: mcq id="placeholder" -->
   What must you never do with `CancellationException`?

   - [ ] Throw it
   - [x] Catch it in a generic `catch (e: Exception)` and swallow it
   - [ ] Rethrow it

   <details><summary>Answer</summary>
   Swallowing it in a generic catch prevents the coroutine from stopping and breaks structured concurrency; it must be allowed to propagate or rethrown.
   </details>

4. <!-- q: open id="placeholder" -->
   In your own words: what goes wrong if `saveOrderToDisk` runs on the caller's thread instead of `withContext(Dispatchers.IO)`?

   <details><summary>Answer</summary>
   Model answer: the disk write blocks the thread that launched it. If that is the UI thread, the till freezes while the file is written; moving it to `Dispatchers.IO` parks the thread and keeps the caller responsive.
   </details>

## Practice — independent task
<!-- bite: d4ecd103-8470-4fb3-80ee-c40fa4b92bd5 -->

In `kt-till/src/`, without looking back:

1. Add a `getOrder(id: Int): Order?` method and confirm it reads from the mutable map.
2. Change `scheduleSave` to save all orders as one JSON array after each change, instead of one file per order.
3. Add `shutdown()` to a `main` function that places two orders, changes their status, then cancels the scope — confirm no save jobs leak (track `saveJobs`).

**Done when** orders can be read by id, all orders save together, and `shutdown()` cancels the scope without leaking jobs.

## Your project so far
<!-- bite: 6e6a556f-e2c4-4093-a51d-de04d893d2dd -->

```text
kt-till/
├── src/
│   ├── Dish.kt            ← capstone 1
│   ├── OrderStatus.kt     ← capstone 1
│   ├── Order.kt           ← capstone 1
│   └── OrderService.kt    ← this lesson: mutable map, coroutine saves, SupervisorJob
└── orders.json            ← written by OrderService
```

## Tradeoffs, limits and extensions
<!-- bite: 55d3aa4f-e39f-4565-9040-07bc83c477e9 -->

Writing one JSON file per order overwrites itself — fine for one order, wrong for a shift. The honest next step is an append-only log or a batch save on a timer. Coroutines make the till responsive but add a lifecycle to manage: `shutdown()` must be called, or save jobs outlive the program. The service is still single-file and in-memory; a database or proper file format is beyond this lesson.

## Before moving on
<!-- bite: ccc44f51-c4f2-4177-ac4e-fb73470376a4 -->

The till now takes orders, moves them through states asynchronously, and persists each change without freezing. A shift report — totals, status breakdown — turns the live data into something useful, and that is the last capstone lesson.

**Next:** [[languages/09-kotlin/11-capstone-3-report-and-interop|11 — Capstone 3: Report and Interop]]. Add a shift report and a Java interop seam.

## Related
<!-- bite: 8634a7cf-6aa3-48d2-93f0-d48080db1d9e -->

- [[languages/09-kotlin/05-coroutines-and-flow|Coroutines and Flow]] — `launch`, `withContext`, `CancellationException`
- [[languages/09-kotlin/09-capstone-1-orders-and-serialisation|Capstone 1: Orders and Serialisation]] — the model this service persists
- [[languages/09-kotlin/index|Kotlin course map]]

## About this lesson
<!-- bite: 5e371bfd-c7bd-4cb0-b342-34ff038cb705 -->

- **Not run:** no Kotlin compiler was available on the authoring machine, so the program was written but not compiled or executed, and every snippet is labelled accordingly.
- **Level:** Intermediate → Advanced. **Covers:** coroutines, `SupervisorJob`, `withContext`, structured concurrency, persistence.
