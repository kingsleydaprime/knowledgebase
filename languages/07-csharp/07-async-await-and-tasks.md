---
id: a112cb8a-1e6c-4407-8aa8-c2450ddef3cf
---

# Async, Await and Tasks

**`async`/`await` lets a method wait on something slow without holding its thread — the compiler turns the method into a state machine that suspends at each `await`, returns an unfinished `Task` to its caller, and resumes where it left off when the wait finishes.**

## Before you start
<!-- bite: 72ee4f29-efce-4955-a747-b9c7fb423444 -->

You should have `menu/` from [[languages/07-csharp/06-delegates-events-and-lambdas|06 — Delegates, Events and Lambdas]]: named handlers answering an order-ready event, closures capturing live variables, and `OrderDesk.cs` raising `OrderReady`.

After this lesson you will be able to:

1. Describe the compiler's state-machine transform: suspend at `await`, return an incomplete `Task`, resume at the saved state.
2. Tell sequential awaits from concurrent ones, and choose `Task.WhenAll` or `Task.WhenAny` on purpose.
3. Name the four classic async failures — `.Result`, `async void`, blocking inside async, unobserved fire-and-forget — and the shape each one takes.
4. Decide on `ConfigureAwait(false)`, pass a `CancellationToken` all the way down, and say when `ValueTask<T>` is worth its restrictions.

Everything timed in this lesson is a labelled model of the mechanism, not a measurement: no .NET SDK exists on the authoring machine, and the "About this lesson" section says exactly which claims are modelled and which are reference.

## What async and await are
<!-- bite: 83b18db4-f9f1-4b6a-b050-98c42daa6cee -->

Remember the order desk from [[languages/07-csharp/06-delegates-events-and-lambdas|lesson 06]]: it shouts, handlers answer, all of it now, on the calling thread. Now imagine a handler whose job is to wait — for a kitchen printer, a file, a network answer — while the thread it sits on could be doing other work. That waiting-without-holding is what `async` sells: the method starts, reaches an `await` on something unfinished, hands its caller an incomplete `Task` promising the answer later, and arranges to resume itself when the answer arrives. The thread is never parked inside the wait.

## Think of it like this
<!-- bite: 51e8240c-54a7-467f-86b1-8dd328f2acd8 -->

Think of a cook who puts a pot on to boil and, instead of standing staring at it, goes and chops vegetables, setting a mental note — "back to the pot when it boils". The kitchen has one cook working on many pots: the waiting happens on the stove, not in the cook. The note of where to return to is the saved state; going back to the pot is the continuation resuming.

**Where the analogy stops working.** A cook can glance at a pot early, or rush it; a continuation resumes only when the awaited operation signals completion, and the compiler's saved state is exact — local values, position, everything needed to continue mid-method. And the pot picture hides the failure modes below: standing in front of a `.Result` pot blocks the whole kitchen, which no real cook would choose but plenty of code does.

## Where we stopped
<!-- bite: 0183d9d2-522c-4a1c-b1b8-428561725922 -->

`menu/` reacts instantly and completely: the desk raises, handlers run, done. The next thing a menu programme wants — a report assembled from two slow fetches, dish names from one source and prices from another — would, written plainly, hold a thread still for the whole of both waits. This lesson fetches both without holding anything, models what the compiler does to such a method, and keeps the waits from silently going sequential.

## Terms used in this lesson
<!-- bite: 3cf9f07b-3f24-4dc5-a656-dc7f12627aa2 -->

1. **Task**: A promise of a result later. An `async Task<T>` method returns its `Task<T>` immediately — complete if it finished without waiting, incomplete if it suspended — and the caller who awaits it gets the value when it completes.
2. **Await**: The suspension point. `await` on an unfinished operation saves the method's state, returns control to the caller, and registers a continuation to resume from that exact point when the operation completes. Awaiting a finished operation continues without suspending.
3. **Continuation**: The saved remainder of the method — where it was, with its locals — scheduled to run when the awaited thing finishes. The state machine holds one per suspension point.
4. **Synchronisation context**: The captured "where to resume" an `await` carries in classic contexts — a UI thread or a legacy request context that pins continuations to one thread. ASP.NET Core has none; that absence drives the `.Result` and `ConfigureAwait` stories below.

## Terms used in this lesson: tokens and hot-path tasks
<!-- bite: 35564d03-2f1e-4af9-bb88-6c8f71f8971a -->

5. **CancellationToken**: A cooperative stop signal passed down an async call chain. Code checks it, or passes it to operations that do; nothing is forcibly stopped, so a token ignored is a token that does nothing.
6. **`Task.WhenAll`**: Starts several tasks and completes when all have, handing back an array of results in the order the tasks were given. One task's exception surfaces first; the rest ride inside the task's aggregate exception.
7. **`ValueTask<T>`**: A lighter promise for results that are usually already available — a cache hit — avoiding the `Task` allocation on that path, at the price of strict single-use rules stated below.

## What it actually does
<!-- bite: cfbadf37-e3d3-4e4b-9747-7116adb07fd6 -->

```csharp
public async Task<User> GetUserAsync(int id)
{
    var response = await _http.GetAsync($"/users/{id}");    // suspends here
    var json = await response.Content.ReadAsStringAsync();
    return JsonSerializer.Deserialize<User>(json)!;
}
```

**The compiler rewrites the method into a state machine.** At each `await`, if the awaited thing isn't finished, the method **returns** to its caller and registers a continuation. When the operation completes, the continuation resumes from that point. That transform is the labelled model for this lesson — stated as what the compiler does, drawn below, and asserted only as a shape: no scheduling order in this lesson is claimed as observed runtime behaviour.

**The crucial consequence: `await` does not block a thread.** The thread is released back to the pool. That's the entire point — a server handling 10,000 concurrent requests doesn't need 10,000 threads → [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|runtime models]].

## Async is not parallel
<!-- bite: d888e019-f39e-4ec5-b1b9-5e0551ef6f91 -->

**The most common misunderstanding, and the same one as everywhere:**

```csharp
var a = await FetchA();      // sequential — modelled below as 2 units
var b = await FetchB();

var ta = FetchA();           // both start
var tb = FetchB();
var (a, b) = (await ta, await tb);   // modelled as 1 unit

var results = await Task.WhenAll(FetchA(), FetchB());   // idiomatic
```

**`await` means "wait here".** Sequential awaits are async syntax with synchronous behaviour → [[languages/06-python/17-asyncio-in-depth|the same bug in Python]]. The calls in the second block start before either is awaited, so their waits overlap; `WhenAll` is that shape with a name.

**`Task.WhenAll` vs `Task.WhenAny`:** all, or the first to complete. **`WhenAll` throws only the *first* exception** — the `Task`'s `Exception` property holds the rest as an `AggregateException`, and it's easy to lose them.

## Step 1: two fetches, sequential and concurrent, counted in units
<!-- bite: a360ee09-0729-4161-8f3c-e6725e75fe9a -->

Model each fetch as $1$ unit of waiting — an illustration, asserted as arithmetic in `scripts/diagrams/csharp_course.py`, never as a measured duration:

1. **Sequential.** Start A, await A ($1$ unit passes), start B, await B ($1$ more). Total modelled waiting: $1 + 1 = 2$ units.
2. **Concurrent.** Start A, start B, await both. Both waits run at once, so the model waits $\max(1, 1) = 1$ unit.
3. **Results order.** `WhenAll` hands results back in the order the tasks were *given*, whatever order they finished in — a stated library rule, so the report can rely on position, not on finishing order.

**Done when** you can point at the two blocks above and say which lines start work and which lines merely wait for it — and your predicted totals are $2$ units sequential against $1$ unit concurrent, in the model.

## Seeing the modelled state machine
<!-- bite: 8c97921e-8483-499e-935f-7a148045abcf -->

The transform from "What it actually does", as one labelled model. The diagram script asserts this five-state shape before drawing; it asserts the shape, not any order in which a real runtime schedules the pieces.

![The modelled async state machine shape: the method runs to the first await, returns an incomplete task to its caller when the wait is not finished, resumes at the saved state when the continuation runs, waits again, then returns the result](images/cs-async-state-machine.svg)

## The four ways to get this wrong
<!-- bite: e6b9d17d-ce12-4b18-8805-9153c193e30b -->

**1. `.Result` / `.Wait()` — deadlock.**

```csharp
var user = GetUserAsync(1).Result;      // ✗ deadlocks in some contexts
```

In a **synchronisation context** that pins continuations to one thread (classic ASP.NET, WinForms, WPF), the continuation waits for that thread, which is blocked waiting for the task. **Deadlock.** ASP.NET Core removed the context, so it often *appears* to work now — but it still consumes a pool thread doing nothing. That "appears to work" is exactly why the trap survives: absence of deadlock in one host is not safety in any host.

**The rule: async all the way down.** If you're calling async code, be async. `GetAwaiter().GetResult()` only at the true top of a console app.

## The four ways: `async void` cannot be caught
<!-- bite: d6aa76fe-039b-48ec-bc72-98aceb054341 -->

The second way needs no synchronisation context at all:

**2. `async void` — uncatchable exceptions.**

```csharp
public async void DoWork()      // ✗ almost always wrong
```

An exception in `async void` cannot be caught by the caller — there's no Task to observe — and it **crashes the process**. Use `async Task`. **The single legitimate exception is an event handler**, whose signature forces `void`; wrap its body in try/catch.

## The other two ways: blocking in, and forgetting to watch
<!-- bite: 1738b75d-15aa-4276-9377-c36dc9449b32 -->

**3. Blocking inside async.** `Thread.Sleep`, synchronous file I/O, or a CPU-heavy loop inside an async method occupies the thread and defeats the purpose. The method suspends on paper and parks a real thread in fact — the worst of both shapes under load.

**4. Fire-and-forget without observing.** An unawaited `Task` whose exception is never observed is silently swallowed. Keep a reference, or `await` it. An `async void` handler from way 2 is this trap with the volume turned up: unobserved, and process-fatal.

## `ConfigureAwait(false)`
<!-- bite: 9a831e50-c682-40d5-a501-012106b07ad8 -->

```csharp
await SomethingAsync().ConfigureAwait(false);
```

**"Don't bother resuming on the original synchronisation context."** In **library** code this avoids needless context capture and removes a deadlock vector — so libraries should use it consistently. This paragraph is labelled reference, following the original text and the ASP.NET Core batches' established wording — for instance [[backend/frameworks/aspnet-core/02-the-core-backend/013-data-with-postgres-2|Data with Postgres 2]]'s sync-over-async pitfall, where blocking on a task starves the very pool async exists to save — not behaviour re-derived or run here.

**In ASP.NET Core application code it's unnecessary** (there's no context). In UI code you *need* the context to touch controls, so don't use it there.

**The short version: libraries yes, ASP.NET Core apps no, UI code no.**

## Cancellation
<!-- bite: 10ce4ac8-1135-4bcf-9f3c-64271c84b752 -->

**Every async API that can take a `CancellationToken` should**, and you should pass it down:

```csharp
public async Task<Data> LoadAsync(CancellationToken ct = default)
{
    var res = await _http.GetAsync(url, ct);
    ct.ThrowIfCancellationRequested();
    return await Parse(res, ct);
}

using var cts = new CancellationTokenSource(TimeSpan.FromSeconds(5));
await LoadAsync(cts.Token);        // a timeout, expressed as cancellation
```

**Cancellation is cooperative** — nothing is forcibly stopped. A token ignored is a token that does nothing, which is why "pass it all the way down" matters.

**`OperationCanceledException` is expected**, not a failure. Don't log it as an error.

## `ValueTask` and hot paths
<!-- bite: fdd06bbb-7b48-4f67-978e-c877a978b683 -->

`Task` is a class — every async call allocates one. **`ValueTask<T>` avoids the allocation when the result is already available** (a cache hit, say).

**Use it only when profiling says so.** It has real restrictions: **await it exactly once**, never `.Result` it, don't store it. Misuse produces subtle corruption. **`Task` is the default; `ValueTask` is an optimisation**, as the performance ground later in the subject puts it.

The choice, stated as rules rather than taste: a result already in hand, awaited once, on a path a profiler has flagged — `ValueTask<T>`. Anything stored, awaited twice, returned to a caller who might do either, or simply unprofiled — plain `Task`. The diagram model asserts this table as the lesson states it; which side a real hot path lands on is a measurement this lesson does not claim.

## Step 2: the menu report, fetched concurrently
<!-- bite: 1cb47760-345f-47a1-b328-34c1f827c8c7 -->

Create `MenuReport.cs` in `menu/`. The fetchers are stubs: each waits a modelled moment and hands back its piece, so the report's shape — starts overlapping, results in given order — is the teaching content, with no network involved:

```csharp
public class MenuReport
{
    private static async Task<string> FetchAsync(string piece)
    {
        await Task.Delay(1);
        return piece;
    }

    public async Task<string[]> BuildAsync()
        => await Task.WhenAll(FetchAsync("3 dishes"), FetchAsync("total 5800"));
}
```

## Step 2 continued: await the report
<!-- bite: 0e95cdc8-105c-4a06-a13b-08797e0541fb -->

Now await the report from `Program.cs`:

```csharp
string[] report = await new MenuReport().BuildAsync();
Console.WriteLine(string.Join(" | ", report));
```

**Done when** the programme should print `3 dishes | total 5800` — the order the fetches were given to `WhenAll`, regardless of which stub finished first — and you can rewrite `BuildAsync` with two sequential awaits and say, in model units, what the change costs: $2$ units of waiting where the concurrent shape spends $1$.

## Where the model actually helps
<!-- bite: 77bbe3e1-bdcd-402a-8758-90977c37a35e -->

**The one-sentence justification:** on a server, `await` frees the thread while waiting on I/O, so throughput is bounded by the work rather than by the thread count. The original text put thread-per-request ceilings in the low thousands against async scaling past them on the same hardware — kept here as labelled reference positioning, not a figure measured in this vault, since no SDK run stands behind any number in this lesson.

**And where it doesn't:** CPU-bound work. `Task.Run` moves it to a pool thread so the caller isn't blocked, but the work still costs a thread — async doesn't create parallelism, it releases threads during waits → [[languages/06-python/12-concurrency-and-the-gil|the same distinction in Python]].

## Worked example 1: sequential against concurrent, one unit at a time
<!-- bite: f80a2e5c-c867-4de3-a098-1118f472d906 -->

Two fetches, each modelled as $1$ unit of waiting, run the two ways. No duration here is a measurement; the units only count suspensions.

1. **Sequential start.** FetchA starts and runs to its await. Nothing else has started.
2. **Sequential wait.** Await FetchA: $1$ unit of modelled waiting passes. FetchB has not started, so it cannot be overlapping anything.
3. **Sequential second wait.** FetchB starts, awaited: $1 + 1 = 2$ units in all.
4. **Concurrent start.** FetchA starts, then FetchB starts — both are in flight before either await.
5. **Concurrent wait.** Awaiting both spends $\max(1, 1) = 1$ unit, the longer of the overlapping waits.

**Answer:** $2$ units sequential, $1$ unit concurrent — softened from the original's seconds to model units, because the seconds were an illustration of the shape, not a result anyone ran.

## Worked example 2: the state machine, suspending and resuming
<!-- bite: 6c3b187e-2ee5-4634-8173-d99ff55b713d -->

`GetUserAsync` traced through its transform, step by step:

1. **Enter state $0$.** The method runs until `await _http.GetAsync(...)`. The HTTP call starts.
2. **Suspend.** The call has not finished, so the state machine saves state $1$ — $id$, the locals so far, and where to resume — and returns an incomplete `Task<User>` to the caller. The thread is free.
3. **Resume state $1$.** The operation completes and the continuation runs: `response` is in hand, `ReadAsStringAsync` starts, and the method suspends again at the second await, saving the next state.
4. **Finish in state $2$.** The string arrives, deserialisation runs synchronously, and the state machine completes the `Task<User>` with the user. The caller's await now yields that user.

**Answer:** one method, three moments of running and two suspensions between them — the shape the picture asserts, labelled modelled throughout, because no run observed it.

## Worked example 3: choosing the token, the await and the task type
<!-- bite: 7afbe7a4-ec90-4a9d-8d5c-963cd7bc71b2 -->

Three small verdicts, each against the rules stated above:

1. **A library method awaits a fetch.** It is called from hosts that may carry a synchronisation context. Verdict: `ConfigureAwait(false)` — libraries yes, so continuations never need the caller's context back.
2. **A $5$-second timeout on a load.** Verdict: a `CancellationTokenSource` with `TimeSpan.FromSeconds(5)`, token passed into the load — cooperative cancellation, with `OperationCanceledException` treated as expected, not logged as an error.
3. **A cache-hit lookup awaited once on a profiled hot path.** Verdict: `ValueTask<T>` earns its place — result already available, single await, measured need. The same lookup stored in a field for later would take plain `Task`.

**Answer:** context to the library, timeout to the token, hot path to `ValueTask` — three rules, three different mechanisms, none of them a default.

## The C# in this lesson
<!-- bite: 3f57ef0a-83e7-4faf-97c7-1aaa770e6a74 -->

1. **The state-machine transform**: suspension at each await, an incomplete `Task` returned, continuations resuming from saved states — the compiler's shape, taught here as a labelled model.
2. **Sequential-await syntax**: starting and awaiting one fetch at a time spends the waits end to end; starting both before awaiting either overlaps them, and `Task.WhenAll` names that overlap.
3. **`WhenAll`'s first-exception rule**: the first failure throws from the await, the rest are held in the aggregate — easy to lose, so the surfaced one is not the whole story.
## The C# in this lesson: continued
<!-- bite: 82314263-8efe-4d94-b99f-46df33b3c142 -->

The remaining points are the host rules and the token habit:

4. **Async all the way down**: `.Result` and `.Wait()` block threads and deadlock under a synchronisation context; `async void` leaves exceptions uncatchable and process-fatal outside the event-handler exception.
5. **`ConfigureAwait(false)` by host**: libraries consistently, ASP.NET Core applications not at all, UI code never — labelled reference, cross-linked to the ASP.NET batches in its section.
6. **Cooperative cancellation and `ValueTask` discipline**: tokens passed all the way down with `OperationCanceledException` expected; `ValueTask<T>` awaited exactly once, never stored, only where profiling asked.

## Common pitfalls and traps
<!-- bite: fd844f95-4d49-4e75-aeb3-0933e45f94c9 -->

1. **Reading sequential awaits as concurrency.** `await` waits; it does not start the next thing. Start the tasks first, await afterwards — or `Task.WhenAll` — when waits should overlap.
2. **Blocking on `.Result` to keep a signature synchronous.** Under a synchronisation context it deadlocks outright; under ASP.NET Core it merely parks a pool thread. Either way the signature is the bug: go async all the way down.
3. **`async void` outside an event handler.** No `Task` means no catchable failure: the exception crashes the process. `async Task` everywhere the signature allows it.
4. **Fire-and-forget without a handle.** An unawaited, unstored `Task` swallows its exceptions in silence. Keep the reference and observe it, or await it.
## Common pitfalls and traps: continued
<!-- bite: f3393ddd-d873-40b5-afe1-0ee106a4aaca -->

The remaining traps are about where threads are held and promises misused:

5. **Blocking inside an async method.** `Thread.Sleep` and synchronous I/O hold the thread the `await` was supposed to free.
6. **Dropping the token at the first hop.** Cancellation is cooperative and only reaches as far as it is passed; one parameter left off and the timeout governs nothing.
7. **Storing or re-awaiting a `ValueTask`.** Awaited exactly once, never `.Result`-ed, never stored — the restrictions are the price of skipping the allocation, and misuse corrupts quietly.

## Check your understanding
<!-- bite: 2a119587-ab64-4141-9955-ab52a6de0080 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3faa748b" -->
   At an `await` on an unfinished operation, what does the method do?

   - [ ] Blocks its thread until the operation finishes
   - [x] Saves its state, returns an incomplete `Task` to the caller, and resumes via a continuation when the operation completes
   - [ ] Spawns a new thread and waits on it

   <details><summary>Answer</summary>

   It suspends. The compiler's state machine stores where it was, hands back an incomplete `Task`, and a continuation resumes it from that state — the thread is released, not parked.

   </details>

2. <!-- q: exact id="65d7b2ef" answer="2" -->
   Two fetches are modelled at $1$ unit each and awaited one after another. Total modelled waiting, in units?

   <details><summary>Answer</summary>

   $1 + 1 = 2$ units — sequential awaits spend their waits end to end, which is why the concurrent shape exists.

   </details>

3. <!-- q: gap id="bb6a6ca6" answers="WhenAll" -->
   Starting both fetches before awaiting either — or, idiomatically, `Task.___` — overlaps their waits.

   <details><summary>Answer</summary>

   `Task.WhenAll` — it starts every task given to it and completes when all have, results in the order given.

   </details>

4. <!-- q: mcq id="1a5d4962" -->
   Which shape deadlocks under a synchronisation context?

   - [ ] `await GetUserAsync(1)`
   - [x] `GetUserAsync(1).Result`
   - [ ] `await Task.WhenAll(a, b)`

   <details><summary>Answer</summary>

   `.Result` — it blocks the pinned thread while the continuation waits for that same thread. Async all the way down is the fix, not a careful choice of where to block.

   </details>

5. <!-- q: open id="0001f291" -->
   Why does `async void` crash the process on an exception where `async Task` would not?

   <details><summary>Answer</summary>

   Model answer: an `async Task` method reports its exception through the returned `Task`, where the caller's await observes and can catch it. `async void` returns no handle at all, so there is nowhere for the exception to go except the process's unhandled-exception path. The one legitimate `async void` is an event handler whose signature forces `void` — and its body gets its own try/catch for exactly this reason.

   </details>

6. <!-- q: mcq id="885e77ca" -->
   Where does `ConfigureAwait(false)` belong?

   - [ ] Everywhere, unconditionally
   - [ ] In UI code, to free the UI thread
   - [x] In library code — not in ASP.NET Core applications, and not in UI code that must resume on its context

   <details><summary>Answer</summary>

   Libraries yes, ASP.NET Core apps no, UI code no. It opts out of resuming on a captured synchronisation context: valuable inside a library, pointless where no context exists, harmful where the context is needed to touch controls.

   </details>

## Check your understanding: worked problems
<!-- bite: 04c0cc35-b85f-436c-a8fb-81bc0f093893 -->

1. <!-- q: exact id="5a0688e6" answer="6" -->
   Three fetches modelled at $1$ unit, $2$ units and $3$ units are awaited sequentially. Total modelled waiting?

   <details><summary>Answer</summary>

   $1 + 2 = 3$, then $3 + 3 = 6$ units — one addition per line, the waits end to end.

   </details>

2. <!-- q: exact id="5ec7db12" answer="3" -->
   The same three fetches, all started before any await. Modelled waiting is the longest single wait. How many units?

   <details><summary>Answer</summary>

   $\max(1, 2, 3) = 3$ units — the overlapping waits finish together at the longest one's end.

   </details>

3. <!-- q: exact id="2a23b94f" answer="1" -->
   `Task.WhenAll` is given three tasks and two of them fail. How many exceptions does awaiting it throw?

   <details><summary>Answer</summary>

   $1$ — `WhenAll` surfaces the first exception from the await; the rest stay held in the task's aggregate exception, easy to lose if nobody looks.

   </details>

4. <!-- q: open id="7126b56f" -->
   A `ValueTask<T>` from a cache lookup is stored in a field and awaited on two later requests. Predict the problem, and name the two honest alternatives.

   <details><summary>Answer</summary>

   Model answer: a `ValueTask<T>` may be awaited exactly once and never stored — a second await can return a consumed or wrong result, quietly. The honest alternatives are plain `Task<T>` when the promise must be stored and re-awaited, or re-running the lookup per request if the allocation is the concern and profiling agrees it matters.

   </details>

## Practice — independent task
<!-- bite: 319298d5-a633-40f9-af7b-288deeff3ae7 -->

1. On `menu/`, rewrite `BuildAsync` sequentially — `await` the first fetch, then the second — and predict the model-unit cost against the `WhenAll` version before touching the code; then switch back and confirm the report line is unchanged.
2. Give one fetcher a token parameter end to end and cancel it before the await; observe the `OperationCanceledException` path and confirm nothing misleading is logged.

**Done when** `menu/` should print `3 dishes | total 5800` from the concurrent report, your sequential rewrite predicts $2$ units against $1$, and you can walk the state machine aloud — suspend, incomplete task, resume — without reaching for `.Result` anywhere.

## Your project so far
<!-- bite: 6f23ff1b-048d-4327-b8e4-9ed97699d949 -->

```text
menu/
├── menu.csproj          ← LTS target; Nullable and ImplicitUsings on
├── Program.cs           ← menu, LINQ, generics, events, and the awaited report
├── Dish.cs              ← record Dish and readonly record struct Serving
├── Helpers.cs           ← Max<T>, Sum<T> and Swap<T>, constrained and reused
├── OrderDesk.cs         ← OrderStatus, Order, and the desk raising OrderReady
└── MenuReport.cs        ← concurrent fetches assembled with Task.WhenAll
```

$6$ files. The menu now waits without holding: fetches overlap, results arrive in given order, and the token habit is in place for the slow calls still to come. Waiting, though, is not the only cost of the programme — the objects it keeps creating while it works are next.

## Tradeoffs, limits and extensions
<!-- bite: bacba79a-9d9a-40d6-9184-aa5184c83109 -->

Async trades a state machine's worth of compiler machinery — saved states, continuations, a `Task` allocation per call unless `ValueTask<T>` is earned — for threads that never park on I/O, and it buys nothing at all for CPU-bound work, which still costs a thread however it is scheduled. Sequential-await code reads like concurrency and behaves like a queue; `WhenAll` fixes the overlap but surfaces only its first exception. Everything timed here is a labelled model in units, the state machine is labelled modelled rather than observed, and the host-scale positioning is labelled reference: the behaviour modelled here is queued for the first real SDK run in "About this lesson".

## Before moving on
<!-- bite: 87fb126b-bcc7-4a72-ab21-f1630ab15035 -->

`menu/` fetches concurrently without holding threads, cancels cooperatively, and chooses its task types on stated rules. But every `Task`, handler and report string in it was an allocation, and allocations in a busy loop or a game frame are paid for in collections. Making less garbage — and the views that slice memory without copying it — is next.

**Next:** [[languages/07-csharp/08-memory-gc-and-spans|08 — Memory, GC and Spans]]. Generational collection as labelled reference, the allocations nobody notices, `Span<T>` slicing over one buffer, and deterministic cleanup with `using`.

## Related
<!-- bite: 4991fee5-753d-4754-986f-172ecacb46ec -->

- [[languages/07-csharp/06-delegates-events-and-lambdas|delegates]] — `IAsyncEnumerable`
- [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|runtime and concurrency models]]
- [[languages/06-python/17-asyncio-in-depth|asyncio]] · [[languages/01-java/index|Java's virtual threads]]

## About this lesson
<!-- bite: 308c6624-53fd-4484-bdda-8bbe6cf2469e -->

- **Not run yet:** no .NET SDK exists on the authoring machine (`which dotnet` found nothing; `dotnet --version` answered "command not found"; `~/.dotnet/sdk/*/dotnet`, `/usr/share/dotnet/dotnet` and `/opt/dotnet/dotnet` do not exist; nothing was installed), so the state-machine transform, sequential-versus-concurrent shapes, `MenuReport` output, cancellation and `ValueTask` rules above are what those programmes should do when compiled, modelled in `scripts/diagrams/csharp_course.py` (sequential units $1 + 1 = 2$ against concurrent $\max(1, 1) = 1$; the five-state suspend-and-resume shape; `ValueTask` choice table as stated; cancelled-token parse refused) — asserted there before drawing, not observed .NET behaviour. No scheduling order, duration or host-scale figure is claimed as measured: durations are model units, the state machine is labelled modelled, `ConfigureAwait` and the thread-count positioning are labelled reference following the original text and the ASP.NET Core batches. A LIVE-style queue entry for this subject puts the state-machine suspension and the `WhenAll` first-exception rule first among this lesson's risks on the first real SDK run.
- **Level:** Intermediate → Advanced. Part of [[languages/07-csharp/index|C#]]: the model everyone copied, and the four ways to deadlock with it. `[reference]` — from the .NET async documentation, Aug 2026; no C# projects in this vault.
- **Sources:** the .NET async documentation (reference, Aug 2026).
