---
id: c2a48922-8b68-41f4-aa54-c9c05a330d69
---

# Memory, GC and Spans

**The garbage collector frees memory your programme no longer uses, and `Span<T>` is a stack-only view over a run of memory that slices it without copying — together they are how C# makes less garbage instead of merely collecting more of it.**

## Before you start
<!-- bite: ada202c3-77d1-4fbf-bdcb-d2caa3c5d7a4 -->

You should have `menu/` from [[languages/07-csharp/07-async-await-and-tasks|07 — Async, Await and Tasks]]: the awaited report, cooperative cancellation, and `MenuReport.cs` joining the project.

After this lesson you will be able to:

1. Describe the generational collector — generations, compaction, the large-object heap — as labelled reference, with no pause figure claimed.
2. Name the allocations nobody notices: string concatenation, boxing, a capturing lambda built per call.
3. Slice one buffer with `Span<T>` and predict the offsets and values of `[..2]`, `[2..]` and `[1..3]`.
4. State the four `ref struct` refusals — class field, boxed, captured, across an `await` — and reach for `Memory<T>` where they bite.
5. Release non-memory resources deterministically with `using`/`await using` and `IDisposable`.

No .NET SDK exists on the authoring machine, so every programme here is labelled written-not-run, every slice is asserted in the diagram script's model, and every runtime figure from the source text is softened to labelled reference in place.

## What memory, the GC and spans are
<!-- bite: 8f03d75f-20d8-43f1-b642-297d8459522b -->

Remember the bill the menu keeps adding up — $2500$, $1400$, $900$ at a time, in strings joined for printing and in lists copied for questions? Every one of those intermediate objects was memory the programme made and then abandoned for the collector to find. This lesson splits that story in two: how the collector earns its keep when garbage exists anyway, and how `Span<T>` stops the copying that makes so much of it — a view over the same buffer, cut by offsets, costing no new memory at all.

## Think of it like this
<!-- bite: 1f75fc47-2157-40da-a561-ce7486f6f359 -->

Think of a restaurant kitchen at the end of service. Used pans pile up all evening; periodically someone sweeps the pile away, and at the deep clean everything that survived gets washed, dried and racked in order so the next service starts tidy. Old stock that keeps proving useful stops being swept and earns a permanent shelf. A `Span<T>` slice is like pointing at part of one tray already on the counter — "this half is the starters" — instead of plating a copy of it onto a second tray.

**Where the analogy stops working.** A kitchen sweep happens at chosen moments and everyone sees it coming; a collection pauses the programme's threads on the collector's schedule, and its cost depends on heap size and survival, not on anyone's timetable — which is why this lesson claims no pause figures at all. And a tray-view you can point at is harmless in a kitchen but dangerous in code if it outlives the tray: the `ref struct` rules below exist to refuse exactly that.

## Where we stopped
<!-- bite: 50e6a256-9302-4cf4-a623-d706d9776f73 -->

`menu/` builds a report from fetched pieces and totals bills by summing whole lists. Add up the first two lines of a bill and the programme, written plainly, copies a sub-list to do it; print a label beside a score and it builds a fresh string every time. This lesson totals the bill through slices of one buffer instead — same numbers, no copies — and prices the garbage the plainer shapes make.

## Terms used in this lesson
<!-- bite: c0bc5ad0-d3ed-49a6-abb3-7a375320e923 -->

1. **Garbage collection (GC)**: The runtime's sweeping of heap objects no longer reachable — "garbage" — so the programme never frees memory by hand. It reclaims memory only; file handles, sockets and locks are not its job, which is what `IDisposable` is for.
2. **Generation**: The collector's age bands. Gen $0$ holds the newly allocated, Gen $1$ those that survived one collection, Gen $2$ the long-lived. Most objects die in Gen $0$, so sweeping the young is frequent and the old are swept rarely — the design intent, stated as reference.
3. **Compaction**: After a collection, survivors are slid together so the freed holes close up and the next allocation is a simple bump of a pointer, instead of a hunt for a fitting gap.
4. **Boxing**: Wrapping a value type in a heap object so it can sit where a reference is expected — assigning a struct to `object`, or using it through an interface. Every box is an allocation, made invisibly at the assignment.

## Terms used in this lesson: views and cleanup
<!-- bite: 4c841520-4d3b-4ce8-962a-e868273c798a -->

5. **Span (`Span<T>`)**: A view over one contiguous run of memory — an array segment, a string's interior, a stack buffer — described by where it starts and how long it is. Slicing a span makes a shorter view of the same memory; nothing is copied and nothing is allocated.
6. **`ref struct`**: A struct with a promise attached: it may only ever live on the stack, never boxed, never a class field, never captured by a lambda, never carried across an `await`. `Span<T>` is a `ref struct`, and the compiler enforces the promise.
7. **`Memory<T>`**: The heap-friendly sibling of `Span<T>`, for exactly the cases the `ref struct` rules refuse — async methods, fields, captured state. It trades the span's directness for freedom of movement.
8. **`IDisposable`**: The cleanup contract. A type holding something the GC cannot release — a file, a connection — implements it, and a `using` block guarantees `Dispose` runs at the end of the scope, however the block was left.

## The GC
<!-- bite: 9ed2947c-4f62-43ef-8a97-19336aabdadd -->

.NET uses a **generational, tracing, compacting** collector. This whole section is labelled reference: it states the collector's documented design, and no collection time, pause length or throughput figure is claimed or measured in this lesson.

**Generational** — most objects die young, so the heap is split into **Gen 0** (new), **Gen 1** (survived one collection), **Gen 2** (long-lived). Gen 0 collections are the frequent, cheap kind by design; Gen 2 collections are the rare, expensive kind by design. Cheaper and dearer relative to each other — no numbers attached.

**Compacting** — after collection, survivors are moved together, eliminating fragmentation and making allocation a pointer bump.

## The large object heap and the two GC shapes
<!-- bite: 28bfdf8a-f082-4e8a-bbbd-dc9427b8729f -->

**The Large Object Heap (LOH)** holds anything ≥ $85{,}000$ bytes — the documented threshold, kept as reference. **It is not compacted by default**, so it fragments — which is why repeatedly allocating large arrays or buffers is a genuine problem and why pooling them matters. In the diagram model the threshold is asserted as arithmetic ($90{,}000 \geq 85{,}000$ is large; $1{,}000$ is not); what a real fragmented heap costs is a measurement this lesson does not make.

**Server GC vs Workstation GC** — server GC uses per-core heaps and threads for throughput; workstation GC optimises for latency. A default worth checking on a busy service, stated as the documented choice between the two shapes.

## Why allocation matters in a game loop
<!-- bite: b6889559-4bc4-46dd-9e2d-db810fc34972 -->

**Not the allocation — the collection.** A collection pauses your threads, and within a **16 ms frame budget** → [[game-development/01-what-game-development-actually-is|note 01]] — the budget being roughly a sixtieth of a second, arithmetic rather than measurement — a pause at the wrong moment is a visible stutter. Allocate every frame and you're inviting one regularly. How long any given collection pauses is workload-dependent and is deliberately not quantified here: no run in this vault measured one.

**Unity makes this worse.** Its historical GC is **non-generational and non-compacting** (Boehm), so collections scan the whole heap and cost grows with heap size. Unity's incremental GC helps; the underlying advice stands: **do not allocate in `Update`** → [[game-development/engines/unity/index|Unity]]. That is labelled reference about Unity's collector, carried from the source text, not observed here.

## Allocations nobody notices
<!-- bite: b1de1e14-7ab4-4305-bb0e-eeea81646bd1 -->

```csharp
void Update()
{
    var s = "Score: " + score;        // string concat → allocation, every frame
    foreach (var x in someList) { }   // fine for List<T>; boxes for some collections
    var arr = new float[10];          // obviously allocates
    DoThing(x => x + offset);         // CAPTURING lambda → closure allocation
    obj.GetComponent<Rigidbody>();    // Unity: a lookup, and can allocate
}
```

**Strings are immutable, so every concatenation allocates.** Use `StringBuilder`, or `string.Create`, or cache the result.

**Boxing** is the subtle one: assigning a value type to `object` or a non-generic interface allocates a heap box → [[languages/07-csharp/02-the-type-system|note 02]]. `Dictionary<int, X>` doesn't box; the old non-generic `Hashtable` does. `struct` implementing an interface, then used *through* that interface, boxes.

## `Span<T>` — the modern answer
<!-- bite: 1b8bb7c7-2b9a-4be4-a631-9fc52df9ed42 -->

**`Span<T>` is a view over contiguous memory** — array, string, stack, or unmanaged — with no copy and no allocation.

```csharp
ReadOnlySpan<char> text = "hello world";
var word = text[..5];                       // NO allocation — a view
int sum = 0;
Span<int> nums = stackalloc int[64];        // on the STACK, no heap at all
```

**Compare with `Substring`**, which allocates a new string and copies. In a parser processing a million lines, that's a million allocations you can delete by switching to spans — the count being the point ($1$ copy avoided per line), not a timed saving claimed here.

## `Span<T>`: the ref struct price
<!-- bite: fe5e65bf-ed14-40c9-a346-8c791ef0c1b9 -->

Those views arrive with a price, enforced by the compiler rather than by convention:

**The restrictions are the price**, and they're enforced by the compiler: `Span<T>` is a **`ref struct`** — it lives on the stack only. It **cannot** be a field of a class, be boxed, be captured by a lambda, or be used across an `await`. **`Memory<T>` is the heap-friendly sibling** for exactly those async cases. These four refusals are stated as language rules: the worked examples model their shapes, and no compiler run in this vault observed a refusal.

**Related tools:** `ArrayPool<T>.Shared` for renting large buffers instead of allocating them; `stackalloc` for small fixed buffers; `ref struct` for your own stack-only types.

## Step 1: slice the bill buffer on `menu/`
<!-- bite: 5ebcb6ee-3695-41ee-abc5-0c417527609e -->

Create `BillBuffer.cs` in `menu/` — one summing helper that accepts a view, never a copy:

```csharp
public static class BillBuffer
{
    public static decimal Sum(Span<decimal> bill)
    {
        decimal total = 0m;
        foreach (decimal line in bill) total += line;
        return total;
    }
}
```

In `Program.cs`, keep one bill and view its halves:

```csharp
decimal[] bill = new decimal[] { 2500m, 1400m, 900m, 600m, 400m };
Console.WriteLine(BillBuffer.Sum(bill.AsSpan()[..2]));
Console.WriteLine(BillBuffer.Sum(bill.AsSpan()[2..]));
```

**Done when** the programme should print $3900$ then $1900$ — the first two lines, then the rest — from one buffer of length $5$, with the two sums added by the same helper over two different views and no sub-list ever built.

## Seeing the slices over one buffer
<!-- bite: ae05c4d2-50f7-4996-aabe-9ae449b8438e -->

The model asserts every offset before drawing: `[..2]` is offsets $0$ to $2$ holding $2500, 1400$; `[2..]` is offsets $2$ to $5$ holding $900, 600, 400$; `[1..3]` is offsets $1$ to $3$ holding $1400, 900$. Change the buffer at index $2$ and a fresh slice from index $2$ reads the new value — the view follows the buffer, because it *is* a window on it, not a copy of it.

![Span slicing over one bill buffer of 2500, 1400, 900, 600 and 400: the slice to index 2 covers offsets 0 to 2 with 2500 and 1400, the slice from index 2 covers offsets 2 to 5 with 900, 600 and 400, and both views read the same buffer with no copy made](images/cs-span-slices.svg)

## Struct vs class, decided by allocation
<!-- bite: 77718446-36f9-453e-beae-d2b8a77eae5f -->

**The performance argument for structs** → [[languages/07-csharp/03-classes-records-and-structs|note 03]]:

- A `List<Vector3>` of structs is **one contiguous block** — cache-friendly, no per-element allocation
- A `List<Vector3>` of classes is a pointer array plus N scattered heap objects — a cache miss per element

The cache-miss cost itself is hundreds of cycles against a handful for a hit → [[computer-architecture/10-caches-in-depth|caches]] — a reported hardware argument, softened here from the source's multiplier: this lesson claims the direction (contiguous beats scattered when the data does not fit in cache), not a fold-count nobody measured. **This is why game engines use structs for maths types**, and it's the same data-oriented argument as [[game-development/02-engines-and-the-game-loop|ECS]].

## Step 2: a bill on the stack, and the refusals it carries
<!-- bite: e539755c-1e6d-4edf-915d-a522eb478c3e -->

The same five lines, `stackalloc`'d — no heap buffer at all:

```csharp
Span<decimal> bill = stackalloc decimal[5];
bill[0] = 2500m; bill[1] = 1400m; bill[2] = 900m; bill[3] = 600m; bill[4] = 400m;
Console.WriteLine(BillBuffer.Sum(bill[..2]));   // 3900, same view, stack memory
```

And the refusal shapes, written to be refused — each line below is a compiler refusal stated as a language rule, modelled in the diagram script, not observed:

```csharp
class Holder { public Span<decimal> Bill; }        // ✗ Span cannot be a class field
object boxed = bill;                               // ✗ Span cannot be boxed
Func<int> read = () => bill.Length;                // ✗ lambda cannot capture a Span
// await Task.Delay(1); ... use bill after ...     // ✗ no use across an await
```

**Done when** the programme should print $3900$ from stack memory, and you can name all four refusals and the sibling — `Memory<T>` — that lifts them for the async case.

## `IDisposable` — deterministic cleanup
<!-- bite: a63fd853-390f-45c6-83d5-c34ebf87c4cb -->

**The GC handles memory. It does not handle file handles, sockets, database connections or locks** — those need releasing at a known time.

```csharp
using var file = File.OpenRead(path);      // disposed at end of scope
// or
await using var conn = new SqlConnection(cs);
```

**`using` is C#'s RAII** → [[languages/05-cpp/04-classes-and-raii|C++ RAII]] and [[languages/06-python/07-decorators-and-context-managers|Python's `with`]] — same problem, same shape of solution.

**Finalizers (`~MyClass()`) are a last-resort backstop**, not a cleanup mechanism: they run non-deterministically, they promote the object to the next generation (making collection *more* expensive), and you generally shouldn't write one. **If you hold an unmanaged resource, implement `IDisposable` and let the caller `using` it.**

## Measuring
<!-- bite: 8c9503e8-822c-459d-aee7-76b675d4b985 -->

```bash
dotnet-counters monitor --process-id <pid>     # live GC and allocation rates
dotnet-trace collect --process-id <pid>        # traces for analysis
```

These commands are shown as the documented instruments, not run here — no SDK and no target process exist on the authoring machine.

**BenchmarkDotNet** is the standard for microbenchmarks and reports **allocations per operation** alongside time — which is exactly the number you're optimising here.

**Measure before optimising.** Allocation-free C# is meaningfully harder to read, and most code has no reason to be → [[computer-architecture/13-performance|performance method]].

## Worked example 1: slice offsets over the bill, one at a time
<!-- bite: 63be3fc1-6d00-4c5c-8ae3-39b349b7c43c -->

One buffer, $2500, 1400, 900, 600, 400$ at indices $0$ through $4$, length $5$. Each slice is a start and an end:

1. **Full buffer.** $[0..5]$: start $0$, end $5$, length $5 - 0 = 5$. Every line, no cut.
2. **Head.** $[..2]$: start $0$, end $2$, length $2 - 0 = 2$. Values $2500, 1400$.
3. **Tail.** $[2..]$: start $2$, end $5$, length $5 - 2 = 3$. Values $900, 600, 400$.
4. **Middle.** $[1..3]$: start $1$, end $3$, length $3 - 1 = 2$. Values $1400, 900$.
5. **Changed under a view.** Set index $2$ to $950$, then slice $[2..3]$ again: the offset range has not moved, so the view reads $950$ — a copy would still show $900$.

**Answer:** slices are offsets, lengths are end minus start, and views read the buffer as it stands — asserted in the model, drawn above.

## Worked example 2: the bill totalled through views, one addition per line
<!-- bite: 7486c182-eab4-427f-87db-c184e3b80777 -->

`BillBuffer.Sum` over the two halves of Step 1, `total` starting at $0$ each time:

1. **Head.** $0 + 2500 = 2500$, then $2500 + 1400 = 3900$. Head answer: $3900$.
2. **Tail.** $0 + 900 = 900$, then $900 + 600 = 1500$, then $1500 + 400 = 1900$. Tail answer: $1900$.
3. **Whole bill.** $3900 + 1900 = 5800$ — and directly: $0 + 2500 = 2500$, $2500 + 1400 = 3900$, $3900 + 900 = 4800$, $4800 + 600 = 5400$, $5400 + 400 = 5800$.

**Answer:** $5800$ either way, the halves summing to the whole — the same lines the helper walked, with a slice in place of a copied sub-list.

## Worked example 3: the four refusals, one per shape
<!-- bite: 2daeb4fc-c003-4e82-90a3-27182d791886 -->

Each shape asks the `ref struct` promise a different favour. The verdicts are stated language rules, modelled as a set of four in the diagram script:

1. **Class field.** `class Holder { public Span<decimal> Bill; }` — a heap object would hold a pointer to stack memory that vanishes when the method returns. **Refused.**
2. **Boxing.** `object boxed = bill;` — boxing copies the span into a heap box, which is exactly the escape the promise forbids. **Refused.**
3. **Lambda capture.** `() => bill.Length` — the closure could outlive the stack frame the span points into. **Refused.**
4. **Across an await.** Using the span after an `await` — the method may resume on another thread, long after the frame that owned the stack buffer ended. **Refused** — `Memory<T>` over the same buffer is the sanctioned shape here.

**Answer:** four refusals, one reason — a stack view must never outlive its stack. `Memory<T>` is the sibling built for the cases that need to.

## The C# in this lesson
<!-- bite: bb1b3c4c-78d6-4adc-9bfd-0868dd0ad954 -->

1. **Generational, compacting collection**: young objects swept often, survivors promoted and slid together, allocation as a pointer bump — documented design, labelled reference here.
2. **The large object heap**: at or over the documented $85{,}000$-byte threshold, un-compacted by default, so large buffers are pooled rather than churned.
3. **Invisible allocation shapes**: string concatenation, boxing through `object`/interfaces, and capturing lambdas each build heap objects inside innocent-looking lines.
4. **Span as offset view**: slicing names start and end over one buffer, reads follow the buffer's current contents, and `Substring`-style copying disappears from the hot path.
5. **`ref struct` refusals**: no class fields, no boxing, no lambda capture, no use across an `await` — compiler-enforced, with `Memory<T>` and `ArrayPool<T>` as the sanctioned escapes.
6. **Deterministic cleanup**: `using` and `await using` dispose at scope end however the block is left; finalizers stay a last-resort backstop, never the plan.

## Common pitfalls and traps
<!-- bite: 9075faf3-478e-4350-bd88-8ce3bacafd88 -->

1. **Allocating inside a per-frame loop to "save" a copy later.** String concatenation, fresh arrays and capturing lambdas in `Update` each feed the collector; the pause bill arrives during play, on the collector's schedule.
2. **Expecting a `Span` to behave like a small array you can keep.** It behaves like a pointer with a length: no fields, no boxing, no captures, no awaits. Every attempt is refused at compile time — plan `Memory<T>` for anything that must travel.
3. **Slicing, then assuming the slice froze the values.** A view reads the buffer as it stands; mutate the buffer and every view sees it. Freeze with an explicit copy when a snapshot is meant.
## Common pitfalls and traps: continued
<!-- bite: fb89ce72-6920-4014-b93e-f895ebdaf216 -->

The remaining traps are about heaps, finalizers and measuring by eye:

4. **Churning large buffers through the large object heap.** Repeated ≥ $85{,}000$-byte allocations fragment the heap that never compacts by default; rent from `ArrayPool<T>.Shared` instead.
5. **Reaching for a finalizer as cleanup.** Finalizer timing is the collector's, promotion makes the next collection dearer, and the resource sits unreleased meanwhile. `IDisposable` plus `using`, every time.
6. **Optimising allocations by eye.** Allocation-free code costs readability and is pointless where nothing measures hot; BenchmarkDotNet's allocations-per-operation row, not taste, decides.

## Check your understanding
<!-- bite: 0ea33e14-0377-4d75-96b8-1ca53f838ef3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d12ed1fa" -->
   What does slicing a `Span<T>` with `[2..]` do to the buffer's memory?

   - [ ] Copies everything from index 2 into a new array
   - [x] Makes a view starting at offset 2 over the same memory — no copy, no allocation
   - [ ] Moves the tail to the large object heap

   <details><summary>Answer</summary>

   It names a window: start $2$, end at the length, same buffer underneath. Worked example 1's tail, $900, 600, 400$ at offsets $2$ to $5$.

   </details>

2. <!-- q: exact id="da29ed4a" answer="2" -->
   A slice `[1..3]` is taken over a $5$-line bill. How long is the slice?

   <details><summary>Answer</summary>

   $3 - 1 = 2$ — end minus start, holding the $1400$ and $900$ lines.

   </details>

3. <!-- q: gap id="19b58ec2" answers="Memory" -->
   A span must survive an `await`, which the `ref struct` rules refuse. The heap-friendly sibling built for that case is `___<T>`.

   <details><summary>Answer</summary>

   `Memory<T>` — the same view idea without the stack-only promise, for async methods, fields and captured state.

   </details>

4. <!-- q: mcq id="20acb02a" -->
   Which line is a compile-time refusal under the `ref struct` rules?

   - [ ] `Span<decimal> head = bill[..2];`
   - [ ] `BillBuffer.Sum(bill[2..]);`
   - [x] `class Holder { public Span<decimal> Bill; }`

   <details><summary>Answer</summary>

   The class field. A heap object holding a stack view could outlive the frame it points into — refused, along with boxing, lambda capture and use across an `await`.

   </details>

5. <!-- q: open id="f21e55b7" -->
   The GC section of this lesson attaches no pause figure to any generation. Is that a gap in the lesson, or the honest shape?

   <details><summary>Answer</summary>

   Model answer: the honest shape. Collection cost depends on heap size, survival and machine, and no SDK run in this vault measured any of it — a figure carried over from the source text would be a claim nobody made. So the generations, compaction and the $85{,}000$-byte threshold are stated as documented design (labelled reference), and the numbers asserted here are the countable ones: offsets, lengths and sums.

   </details>

6. <!-- q: exact id="12ad0573" answer="3900" -->
   `foreach` totalling runs `total += line` over a bill held in a span, starting `total` at $0$, and the lines are $2500$ then $1400$. What is `total` after both?

   <details><summary>Answer</summary>

   $0 + 2500 = 2500$, then $2500 + 1400 = 3900$ — the head half of worked example 2, one addition per line.

   </details>

## Check your understanding: worked problems
<!-- bite: 79e2398d-3d30-49e1-8c55-7850a2ab9e72 -->

1. <!-- q: exact id="4dbceb48" answer="2" -->
   Over the bill $[2500, 1400, 900, 600, 400]$, slice $[3..]$ and give its length.

   <details><summary>Answer</summary>

   $5 - 3 = 2$ — the $600$ and $400$ lines, at offsets $3$ to $5$.

   </details>

2. <!-- q: exact id="81ca4881" answer="1000" -->
   `BillBuffer.Sum` over the slice $[3..]$ of that bill, one addition per line from $0$. What total?

   <details><summary>Answer</summary>

   $0 + 600 = 600$, then $600 + 400 = 1000$.

   </details>

3. <!-- q: exact id="f1880082" answer="1" -->
   An allocation is $90{,}000$ bytes. Is it over the large-object threshold of $85{,}000$ bytes? Give $1$ for yes, $0$ for no.

   <details><summary>Answer</summary>

   $1$ — $90{,}000 \geq 85{,}000$, so it lands on the large object heap, with its no-default-compaction consequences.

   </details>

4. <!-- q: open id="6f6b7ce7" -->
   A parsed line is sliced to its first word with a span, then the buffer line is replaced with new text and the slice is read again. Predict what the second read shows, and why a `Substring` version would differ.

   <details><summary>Answer</summary>

   Model answer: the span still names the same offsets, so it reads the new text's characters at those offsets — a view follows its buffer. A `Substring` made its own copied string at slice time, so it would go on showing the old word. Views are windows; substrings are photocopies.

   </details>

## Practice — independent task
<!-- bite: d0cacb72-9607-4c6d-aa1c-178bfa93814f -->

1. On `menu/`, total the middle slice `[1..3]` through `BillBuffer.Sum` and predict its two-line accumulation before running; then re-slice `[2..3]` after writing $950$ into index $2$ and confirm the view reads $950$.
2. Write the four refusal shapes from worked example 3 into a scratch file, compile once, and read the four compiler refusals; then change the across-`await` case to `Memory<T>` and note which refusal lifts.

**Done when** `menu/` should print $3900$, $1900$ and the middle $2300$, the re-sliced view shows $950$, and you can recite the four refusals with their one shared reason — a stack view must never outlive its stack.

## Your project so far
<!-- bite: d19e0305-b3a1-47c3-9cdb-f7c7b3c3c4af -->

```text
menu/
├── menu.csproj          ← LTS target; Nullable and ImplicitUsings on
├── Program.cs           ← menu, LINQ, generics, events, report, and the bill slices
├── Dish.cs              ← record Dish and readonly record struct Serving
├── Helpers.cs           ← Max<T>, Sum<T> and Swap<T>, constrained and reused
├── OrderDesk.cs         ← OrderStatus, Order, and the desk raising OrderReady
├── MenuReport.cs        ← concurrent fetches assembled with Task.WhenAll
└── BillBuffer.cs        ← Sum over a Span view, no copied sub-bills
```

$7$ files. The menu now totals a bill through views of one buffer — heap array or stackalloc, the helper never sees a copy — and knows which memory tricks the compiler will refuse outright. When something in it fails, openly and by an exception, instead of quietly, is the next lesson.

## Tradeoffs, limits and extensions
<!-- bite: d62bfa52-0abf-4b58-9a1a-bd62ed0e798d -->

The collector trades deterministic timing for freedom from manual freeing: generations and compaction make the common case cheap by design, while pauses remain workload-dependent and are claimed nowhere here. `Span<T>` trades freedom of movement for zero-copy slicing — the four `ref struct` refusals are the price, and `Memory<T>`/`ArrayPool<T>` pay it back where the span cannot go. Deterministic cleanup splits the difference: the GC owns memory, `using` owns everything else. The behaviour modelled here — slice offsets, view-follows-buffer, the refusal set — is queued for the first real SDK run in "About this lesson".

## Before moving on
<!-- bite: 5b4a09c9-0110-4437-b23b-00c450ae7883 -->

`menu/` totals bills through copy-free views, refuses the four unsafe span shapes on sight, and releases what it holds with `using`. The last unexamined failure shape is the loud one: operations that cannot complete — a dish that is not on the menu, an amount that makes no sense — and how C# reports them so callers must answer. Typed errors for menu operations are next.

**Next:** [[languages/07-csharp/09-error-handling|09 — Error Handling]]. The exception hierarchy, `throw;` against `throw ex;`, filters, custom typed errors, guards, and when a result is better than a throw.

## Related
<!-- bite: 8be581ad-79c2-4d2a-8058-c27cf291615a -->

- [[languages/07-csharp/02-the-type-system|the type system]] — boxing
- [[languages/07-csharp/13-performance-and-the-runtime|performance and the runtime]]
- [[os/05-memory-allocation|memory allocation]] · [[game-development/engines/unity/index|Unity]]

## About this lesson
<!-- bite: f87c6245-76ba-40d9-8ec8-604b122427a9 -->

- **Not run yet:** no .NET SDK exists on the authoring machine (`which dotnet` found nothing; `dotnet --version` answered "command not found"; `~/.dotnet/sdk/*/dotnet`, `/usr/share/dotnet/dotnet` and `/opt/dotnet/dotnet` do not exist; nothing was installed), so the collector description, every allocation claim and the `BillBuffer` programme above are what they should do when compiled, modelled in `scripts/diagrams/csharp_course.py` (slices $[0..2]$, $[2..5]$, $[1..3]$ over the length-$5$ bill; head $2500 + 1400 = 3900$, tail $900 + 600 + 400 = 1900$, whole $5800$; index-$2$ change to $950$ read back through a fresh slice; $64$-slot stackalloc; $90{,}000 \geq 85{,}000$ over the large-object threshold; the four `ref struct` refusals as a set) — asserted there before drawing, not observed .NET behaviour. Generations, compaction, Unity's collector, frame-budget framing and cache costs are labelled reference, softened from the source where they carried figures: no pause length, multiplier or millisecond figure is claimed as measured anywhere in this lesson. A LIVE-style queue entry for this subject puts the slice-view semantics and one refusal shape first among this lesson's risks on the first real SDK run.
- **Level:** Advanced. Lesson 08 of [[languages/07-csharp/index|C#]]: how the garbage collector works, why allocation matters in a game loop, and the tools for writing allocation-free C#. `[reference]` — from the .NET GC documentation, Aug 2026; no C# projects in this vault, and `dotnet-counters`/`dotnet-trace` are shown as documented instruments, not run.
- **Sources:** the .NET GC documentation (reference, Aug 2026).
