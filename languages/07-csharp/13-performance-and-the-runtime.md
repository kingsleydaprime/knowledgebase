---
id: a7e8cb68-b688-466e-99c2-f0ad64281756
---

# Performance and the Runtime

**The runtime is the part of .NET that turns compiled C# into machine instructions and runs it — tiered JIT first, optimised code for hot paths later — so what a programme costs is decided as much by its allocations and warm-up as by its algorithms.**

## Before you start
<!-- bite: f0517e38-6c51-4b8b-8a5e-048b64e1a15e -->

You should have `menu/` from [[languages/07-csharp/12-testing-and-tooling|12 — Testing and Tooling]]: eleven files with a test project beside them, facts and theories over the switches, and every number so far a modelled count awaiting a run.

After this lesson you will be able to:

1. Trace the pipeline from C# source to running machine code, and say why a method's first timings are Tier 0 timings.
2. Count modelled allocations for string building — concatenation against `StringBuilder` — one operation per line, and state what the model omits.
3. Count boxed values into an object list against a reified generic list, and name the other allocation hot-spots as rules.
4. Place C#'s reported performance position honestly — JIT against Native AOT against native languages — without upgrading any of it to measured.

`menu/` is correct under test and built under the library. What it costs, per receipt and per price, has never been priced. This lesson prices it in the only currency available here: modelled counts, labelled as such on every line.

## What performance and the runtime are
<!-- bite: 3dab94cc-249e-4a60-9557-9472430a8bc4 -->

Remember warmup from [[languages/07-csharp/12-testing-and-tooling|lesson 12]] — a benchmark timed cold measures Tier 0 code, the compiler's quick first draft, not the method. Warmup is not a testing quirk; it is the runtime's normal way of working, visible anywhere a programme runs long enough to matter. This lesson follows a `menu/` method from source to machine code, prices the allocations its everyday shapes create — in a model whose counts are asserted, whose omissions are named — and sets C#'s speed claims where they belong: reported positioning, with the instruments that would measure them named and not run.

## Think of it like this
<!-- bite: 9315c4e5-cf20-4b47-bed0-c7637a28c237 -->

Think of a caterer arriving at a hall. The first pass around the tables is fast and rough — trays down, gaps unfilled — just to get everyone fed while the real service is set up properly behind them. Anything requested again and again gets the full treatment: the station rebuilt, the garnish done right. And a caterer who counts every single plate as a new purchase to wash up afterwards is spending a different budget than one who reuses trays: the work is the same, the washing-up bill is not.

**Where the analogy stops working.** A hall's first pass is the same caterer throughout; Tier 0 really is worse code, compiled quickly, then replaced wholesale by Tier 1 for hot methods — the second service is a different build, not a tidier one. And modelled allocation counts are the caterer's *tally sheet*, not a stopwatch: they count objects a defined model creates, while a real run's bytes and pauses depend on the machine, which no tally here observed.

## Where we stopped
<!-- bite: 01f2bd6d-25cb-4afe-8291-0a2ab9c32a4f -->

`menu/` builds its receipt line, lists its prices, and sums its bills with no account taken of what each shape allocates along the way — the concatenation habit from its early report code creates a fresh string per step, and anything stored as `object` quietly boxes its values. The tests pin the decisions; nothing prices them. This lesson makes the optimisation pass over that code: a `StringBuilder` receipt, an unboxed price bag, and the ladder of cheaper wins — algorithm, I/O, allocation, knobs, vectorisation — each step counted in the model or labelled reference, none of it timed.

## Terms used in this lesson
<!-- bite: 9941cc32-2010-4bb7-bcb5-93ca1dc84e34 -->

1. **Intermediate language (IL)**: The bytecode-like form C# compiles to, with metadata describing its types. The runtime compiles IL to machine code per method, which is why the next term exists.
2. **Just-in-time compilation (JIT)**: Compiling IL to machine code at run time, method by method, on or near first call — so the compiler knows the actual machine it is compiling for.
3. **Tiered compilation**: Compiling fast and poorly first (Tier 0), then recompiling hot methods properly (Tier 1). The trade is startup time against steady-state speed.
4. **Allocation**: Creating an object on the heap — a new string, a boxed value, a captured closure — which the garbage collector must later reclaim. In this lesson, allocation is the currency every optimisation is priced in.

## Terms used in this lesson: tiers, tools and the native build
<!-- bite: f0bc9c2e-1310-442d-b579-da6889f112f9 -->

5. **Warmup**: Running a method enough times that it leaves Tier 0 before anyone times it. A measurement taken before warmup is a measurement of Tier 0.
6. **On-stack replacement (OSR)**: Promoting a long-running loop from Tier 0 to Tier 1 mid-execution, so a loop entered once does not run quick-and-poor code forever.
7. **Native AOT**: Ahead-of-time compilation to a self-contained native binary — no JIT at run time, no runtime install, and no runtime code generation.
8. **Boxing**: Converting a value type into a heap object so it can sit where a reference is expected — one allocation per boxed value, invisible at the call site.
9. **SIMD**: Single instruction, multiple data — one machine instruction operating on several values at once, which C# exposes through its vector types.
10. **Profiler**: An instrument that observes a running programme — counters, traces, heap snapshots. `dotnet-counters` and `dotnet-trace` below are named as instruments, not run here.

## The pipeline
<!-- bite: 93d5ca1f-7965-4659-aa86-b94a02c360e6 -->

1. **C# → IL** (Intermediate Language) by Roslyn, plus metadata
2. **IL → machine code** by the **JIT**, at runtime, per method, on first call
3. **Tiered compilation** — Tier 0 compiles fast and badly; hot methods are **re-JITted** at Tier 1 with full optimisation

**Why tiering exists:** it trades startup time against steady-state speed. Tier 0 gets the app running quickly; anything called enough gets recompiled properly.

## Tier 0 first, Tier 1 for hot code
<!-- bite: 8ed949f0-0506-4911-bb03-2298409be841 -->

**Two consequences that catch people out:**

**Your first measurements are wrong.** A method timed on its first invocations is running Tier 0 code. **This is exactly why BenchmarkDotNet warms up before measuring**, and why hand-rolled `Stopwatch` benchmarks routinely report nonsense → [[languages/07-csharp/12-testing-and-tooling|note 12]].

**On-stack replacement (OSR)** lets a long-running loop be promoted to Tier 1 *mid-execution* — without it, a hot loop entered once would run Tier 0 code forever.

Both consequences are stated as runtime rules, labelled reference: no method was JIT-compiled on this machine, no tier transition was observed, and the promotion threshold is the runtime's, not a number this lesson asserts.

## What the JIT can do that AOT can't
<!-- bite: ef073e23-d581-4980-bf00-2a995015479b -->

**It knows the actual machine.** It emits AVX-512 (Advanced Vector Extensions, the wide vector instruction set) if the CPU has it, without you shipping multiple binaries.

**It devirtualises and inlines using runtime information.** If an interface only ever has one implementation loaded, the JIT can inline through it — a static compiler generally cannot.

## The reported position, labelled reported
<!-- bite: 5696ff23-ecf0-40ab-a5f8-abf60cdc69b0 -->

**Which is the real answer to "is C# slow?"**: for long-running server workloads, JIT-compiled .NET is typically **within ~1.5–3× of optimised C++**, and sometimes matches it. **It is not an interpreted language** → [[languages/06-python/14-performance-and-the-runtime|contrast with CPython]].

That positioning is *reported*, in the original text's own terms, and this subject's honest note carries it the same way: **read from sources, not measured here**. No workload, machine or benchmark behind the $1.5$–$3$ range was reproduced in this vault, so the range is a claim about the literature to be checked against a named workload — never a result of `menu/`.

**Where it loses:** startup time (JIT work upfront), memory footprint (runtime + GC headroom), and **latency predictability** — GC pauses → [[languages/07-csharp/08-memory-gc-and-spans|note 08]].

## Native AOT
<!-- bite: cf9a03c3-593a-4f23-a03f-6f37c680f13b -->

```xml
<PublishAot>true</PublishAot>
```

Compiles to a **self-contained native binary** ahead of time. No JIT, no runtime install.

**What you gain:** millisecond startup (vs tens/hundreds of ms), much smaller memory footprint, a single file, no warmup.

Every gain in that sentence is a *reported* shape of the feature, labelled reference: this vault published no AOT binary, timed no startup, and measured no footprint. The spelling above is the whole claim made here — one project switch.

## Native AOT: the losses, honestly
<!-- bite: 1679fe32-e509-4fb1-ad80-a05935b977b2 -->

**What you give up:**
- **No runtime code generation** — `Reflection.Emit`, dynamic proxies, and anything building types at runtime
- **Reflection is restricted** — reflection-based serialisers, DI containers and ORMs may break. **`System.Text.Json` source generators exist precisely for this**
- **Bigger binaries than a framework-dependent build** (though smaller than self-contained JIT)
- **No profile-guided runtime optimisation** — you lose the JIT's machine-specific tricks

## Native AOT: where it wins and where it doesn't
<!-- bite: 16782d1d-00b5-434d-b64a-1d220baf55d1 -->

The losses priced, the wins are about *when* a process lives, not how fast its loop runs.

**Where it wins clearly:** serverless functions (cold start is the whole cost model → [[devops/08-cloud/02-serverless|serverless]]), CLI tools, containers where image size matters, short-lived processes.

**Where it doesn't:** long-running servers, where the JIT's advantages compound and startup is amortised to nothing.

This is also where [[languages/07-csharp/11-the-standard-library-and-ecosystem|lesson 11]]'s reflection honesty lands: the restriction above is why a serialiser's source generator exists, and why reflection-heavy library code is a stated risk under AOT rather than a surprise later.

## The optimisation ladder
<!-- bite: 91b34f0e-da48-42f2-91d9-4ac4c2091eaa -->

**Same order as everywhere** → [[computer-architecture/13-performance|performance method]]:

**1. Algorithm.** `List.Contains` in a loop → `HashSet`. No runtime feature rescues $O(n^2)$ → [[dsa/index|DSA]].

**2. I/O.** Most "slow C#" in production is an N+1 query, a missing index, or serial HTTP calls that should be `Task.WhenAll` → [[databases/38-practice-exercises|databases]] · [[languages/07-csharp/07-async-await-and-tasks|note 07]].

**3. Allocation.** Then `Span<T>`, `ArrayPool<T>`, structs, avoiding boxing and capturing lambdas → [[languages/07-csharp/08-memory-gc-and-spans|note 08]].

## The optimisation ladder: knobs, vectors and pointers
<!-- bite: d58a0e6b-4534-406e-ae14-158c0278bfd6 -->

The top rungs, after algorithm, I/O and allocation have had their counted say.

**4. The runtime knobs** — Server GC for throughput, `<TieredPGO>` (on by default now), `<ReadyToRun>` for faster startup without full AOT.

**5. Vectorise.** `System.Numerics.Vector<T>` and the `System.Runtime.Intrinsics` namespaces give you portable SIMD from C#:
```csharp
var sum = Vector<float>.Zero;
for (int i = 0; i < span.Length; i += Vector<float>.Count)
    sum += new Vector<float>(span.Slice(i));
```
**This is unusual for a managed language** and genuinely closes much of the gap with C for numeric loops → [[gpu-and-parallel-computing/index|parallel computing]].

**6. `unsafe` and pointers** — available, rarely necessary, and you've left the safety guarantees.

## Allocation, the currency of the GC
<!-- bite: f8dacbeb-0723-4e3a-b75f-8ade5a0e1afd -->

Rungs 1 and 2 are decided by counting operations and queries. Rung 3 is priced differently: every heap object a shape creates is a future garbage-collection event, so the question stops being "how fast is this line" and becomes "how much did this line *allocate*". That is the allocations-as-currency argument, and `menu/`'s two everyday shapes price it exactly:

- **String building by concatenation**: each `+=` step builds a new string and discards the previous one. A loop over $3$ dish names creates intermediate strings the model counts at $2$ per item — Worked example 1.
- **Boxing**: each value stored as `object` is wrapped in a heap object. $5$ prices stored that way are $5$ allocations the generic list never makes — Worked example 3.

`Span<T>` already taught the zero-copy half of this in [[languages/07-csharp/08-memory-gc-and-spans|08 — Memory, GC and Spans]]: a slice is a view, not a copy. This lesson's addition is the counting half, and its honesty rule: modelled counts assert the *shape* — how many objects a defined model creates — never bytes or pauses on a real machine.

## Step 1: Receipts.cs — the receipt the slow way, named
<!-- bite: 2c3cc3bf-5485-4455-9243-917289d7534a -->

The first optimisation step is naming the old shape so it can be replaced. On `menu/`, the receipt line built the concatenating way — the shape the early report code used — spelled as a fragment whose counts Worked example 1 traces:

```csharp
public static class Receipts
{
    public static string LineByConcatenation(string[] names)
    {
        var line = "";
        foreach (var name in names)
            line += name + ";";
        return line;
    }
}
```

Create `Receipts.cs` with this shape first, and read it as a price list: every `+=` is a new string, every previous line is garbage the moment the next is built. That reading, not a benchmark, is the step's deliverable.

## Step 1 continued: StringBuilder, the same line
<!-- bite: c57a6b3b-49a9-4e2c-98e3-d89ac27382d2 -->

Now the replacement, in the same file — one builder, mutated in place, one final string:

```csharp
public static string LineByBuilder(string[] names)
{
    var builder = new StringBuilder();
    foreach (var name in names)
        builder.Append(name).Append(';');
    return builder.ToString();
}
```

**Done when** both methods stand in `Receipts.cs`, both should return `Jollof;Beans;Salad;` for Step 1's names through `MenuFiles.ReceiptLine`'s twin, and you can recite the modelled difference from the worked examples: $6$ intermediate strings against $0$, with $1$ final string either way — builder buffer growth being the runtime detail the model omits, named next to the count every time it is quoted.

## Seeing the modelled hot-spots
<!-- bite: dc3dbe87-8148-4be9-ab7b-d1888d736a94 -->

The two worked traces and the boxing count, drawn as bars at their modelled heights. The picture's title carries its label: these are counts asserted in the diagram model — objects a simplified Python trace creates — not bytes a profiler read off a heap.

![Modelled allocation hot-spots on menu code, counted in the diagram model and not measured: concatenation makes 6 intermediate strings for one receipt line, StringBuilder makes 0 intermediate strings, five ints boxed into an object list make 5 boxed values, and five ints in a generic list make 0 boxed values](images/cs-allocation-hotspots.svg)

## Step 2: unbox the price bag
<!-- bite: 6ecd5f43-6cc5-4ac4-81db-5698109291c3 -->

The second step removes the other invisible allocation on `menu/` — prices held as `object`. The bag, first as the costly shape, then as the reified one:

```csharp
var boxedPrices = new ArrayList { 2500, 1400, 900, 600, 400 };   // 5 boxed values
var plainPrices = new List<int> { 2500, 1400, 900, 600, 400 };   // the same 5, unboxed
```

Add the plain shape where `menu/` keeps its prices. **Done when** the price list is a `List<int>` — or over the bill buffer's `Span` from [[languages/07-csharp/08-memory-gc-and-spans|lesson 08]] — the modelled boxed count drops from $5$ to $0$, and the sum is unchanged: $2500 + 1400 = 3900$, $3900 + 900 = 4800$, and with the buffer's remaining $600 + 400 = 1000$, $4800 + 1000 = 5800$ in all.

## Boxing and other hot-spots, as rules
<!-- bite: 943e5568-68b9-4a01-a9a1-d73f495e3717 -->

Boxing is the hot-spot this lesson counts; the rest are stated as rules, labelled reference, because no heap was dumped to observe them:

- **Capturing lambdas allocate** when they capture: the closure object [[languages/07-csharp/06-delegates-events-and-lambdas|lesson 06]] built is a heap allocation per capture site executed. Prefer a named local or a parameterised shape on a hot path — a rule of thumb, not a measurement here.
- **LINQ on hot paths enumerates**: each operator's lazy machinery is work per element, cheaper to materialise once or loop over directly where the buffer is already a `Span`. [[languages/07-csharp/04-collections-and-linq|Lesson 04]]'s deferred-execution counts are the mechanism; the price is stated, not timed.
## Boxing and other hot-spots, as rules: the everyday shapes
<!-- bite: de54272f-3116-42d5-9b9f-ba34cab16f3e -->

The remaining two shapes `menu/` meets weekly, stated the same labelled way.

- **Interfaces over arrays invite casts and boxes**: an `object` slot or a non-generic collection is where box number $5$ above was born. Reified generics — [[languages/07-csharp/02-the-type-system|lesson 02]]'s whole point — are the standing fix.
- **Exceptions are expensive when thrown**: [[languages/07-csharp/09-error-handling|lesson 09]]'s typed failures are control flow by exception, correct for the rare path and costly on the hot one. `TryX` exists for the expected miss.

Each rule is a place to *look* with an instrument, not a number this lesson asserts. The instruments are named two bites below.

## Measuring
<!-- bite: 2d8de086-7011-43d6-ba19-c49baec4aa40 -->

```bash
dotnet-counters monitor -p <pid>          # live GC, allocation, thread pool
dotnet-trace collect -p <pid>             # traces for PerfView / speedscope
dotnet-dump collect -p <pid>              # heap analysis
```

**BenchmarkDotNet for microbenchmarks. A profiler for real workloads.** Never `Stopwatch` in a loop and never trust a number from a debug build → [[languages/07-csharp/12-testing-and-tooling|note 12]].

## Instruments, not yet run
<!-- bite: fd9a5fca-c38e-4fe2-8d3c-557f6d7e9d4f -->

The three commands above are *instruments-not-run*, and the distinction is the bite: `dotnet-counters` watches live GC and allocation counters for a running process, `dotnet-trace` records the events a profiler later draws, `dotnet-dump` freezes a heap for inspection — each needs a running `menu/` on a machine with the SDK, and this vault has neither the SDK nor a measured run to attach them to. No counter value, trace file or heap figure is claimed anywhere in this lesson.

What *is* claimed, and where: the modelled counts — $6$ intermediate strings against $0$, $5$ boxed against $0$, $6000$ modelled creations across $1000$ receipts against $0$ intermediate — asserted in the diagram script. A real optimisation pass runs the instruments first and only then spends effort; this lesson teaches the pass's order and labels its evidence honestly until that run happens.

## Vectorising and the knobs, as fragments
<!-- bite: 9ac5a9e2-7588-4d49-80d1-aefc915aae8b -->

Rungs 4 and 5 in one place, as labelled fragments — spellings, not results:

```csharp
var sum = Vector<float>.Zero;
for (int i = 0; i < span.Length; i += Vector<float>.Count)
    sum += new Vector<float>(span.Slice(i));
```

The vector loop needs a `Span<float>` in scope and a machine whose JIT emits the wide instructions — AVX-512 in the original claim's words — which is precisely the JIT-knows-the-machine rule from the second bite of this lesson. The knobs beside it — Server GC for throughput, `<TieredPGO>` on by default now, `<ReadyToRun>` for faster startup without full AOT — are project-file spellings from the ladder. No vector sum was executed, no knob was flipped on a real build, and no speedup is quoted: the fragment's job is to show the shape a reader will meet, with [[languages/07-csharp/08-memory-gc-and-spans|lesson 08]]'s `Span` already in hand.

## Where C# sits
<!-- bite: 82963be2-b9ac-4319-9028-d28ce58a74b2 -->

| | Startup | Throughput | Latency predictability | Memory |
|---|---|---|---|---|
| **C/C++/Rust** | Instant | Best | **Best** — no GC | Lowest |
| **C# (JIT)** | ms–100s ms | **Very good** | GC pauses | Moderate |
| **C# (AOT)** | **Instant** | Good | GC pauses | Low |
| **Java** | Slower | Very good | GC pauses | Higher |
| **Python** | Fast | **Poor** | GIL | Moderate |

The whole table is *reported positioning* — the literature's summary carried from the original text, in this subject's honest terms read from sources and not measured in the vault. No cell was timed here.

**The honest summary: C# gives you most of the performance of a native language with most of the productivity of a managed one**, and the price is a GC you must respect in latency-sensitive code — which is exactly why game code avoids allocation in `Update` → [[game-development/engines/unity/index|Unity]].

## Worked example 1: concatenation, counted
<!-- bite: 69227e2e-19dc-4a5b-9a8d-497c6b5bd5dd -->

Building `Jollof;Beans;Salad;` the concatenating way, one modelled creation per line:

1. **Start.** `line` is the empty string. Modelled creations so far: $0$.
2. **First name.** Piece `Jollof;` is made: creations $0 + 1 = 1$. Line becomes `Jollof;`: creations $1 + 1 = 2$, length $7$.
3. **Second name.** Piece `Beans;` is made: creations $2 + 1 = 3$. Line becomes `Jollof;Beans;`: creations $3 + 1 = 4$, length $7 + 6 = 13$.
4. **Third name.** Piece `Salad;` is made: creations $4 + 1 = 5$. Line becomes `Jollof;Beans;Salad;`: creations $5 + 1 = 6$, length $13 + 6 = 19$.

**Answer:** $6$ modelled string creations for one receipt line — $3$ pieces and $3$ successive lines, the earlier lines discarded — asserted in the model. Amplified over a day's $1000$ receipts: $6 \times 1000 = 6000$ modelled creations, the currency argument in one multiplication.

## Worked example 2: StringBuilder, counted
<!-- bite: f02958f0-b8aa-486e-b686-85828868f2a4 -->

The same line through one builder, counted the same way:

1. **Start.** One builder object exists. Intermediate strings so far: $0$.
2. **First append.** `Jollof;` goes into the builder's buffer, in place. Intermediate strings: $0 + 0 = 0$.
3. **Second append.** `Beans;` appended in place. Intermediate strings stay $0$.
4. **Third append, then build.** `Salad;` appended in place, still $0$ intermediate strings — then `ToString()` makes the one final string, `Jollof;Beans;Salad;`, length $19$.

**Answer:** $0$ intermediate strings and $1$ final string, against the concatenation trace's $6$ — asserted in the model, with its omission named beside it: real builder buffer growth is a runtime detail this count deliberately leaves out, which is why the bars are labelled modelled and a `[MemoryDiagnoser]` run remains the instrument that would price the real bytes.

## Worked example 3: five boxed prices against none
<!-- bite: e82ee461-41c7-4ffc-b533-f08e118d4edd -->

Storing the bill buffer's five prices, $2500$, $1400$, $900$, $600$, $400$, counted per value:

1. **Into an `object` list.** $2500$ boxes: $1$. $1400$ boxes: $1 + 1 = 2$. $900$: $2 + 1 = 3$. $600$: $3 + 1 = 4$. $400$: $4 + 1 = 5$ heap objects.
2. **Into a `List<int>`.** The same five values sit reified in the array: boxed count $0 + 0 + 0 + 0 + 0 = 0$ — adding one zero at a time, five times.
3. **The sum either way.** $2500 + 1400 = 3900$; $3900 + 900 = 4800$; the tail $600 + 400 = 1000$; total $4800 + 1000 = 5800$.

**Answer:** $5$ boxed allocations against $0$, for an identical $5800$ total — asserted in the model. The optimisation is not arithmetic; it is refusing the wrapper.

## The C# in this lesson
<!-- bite: a7c4133c-28bc-43e6-a585-30ed603edbfe -->

1. **Source to machine in two compilations**: Roslyn writes IL with metadata, the JIT writes machine code per method at run time, and tiering splits that second step into a fast Tier 0 and an optimised Tier 1 for hot code — the reason cold timings lie and warmup exists.
2. **Allocations as currency**: concatenation's discarded intermediates, boxing's wrappers and captured closures are all future GC work; the modelled counts here price two of them exactly — $6$ strings against $0$, $5$ boxes against $0$ — over $1000$ receipts, $6000$ against $0$.
3. **The JIT's runtime knowledge**: machine-specific vector instructions and devirtualisation from observed implementations are the reported basis for C# sitting within $1.5$–$3×$ of optimised C++ on long-running workloads — reported, not measured in this vault.

## The C# in this lesson: native, knobs and instruments
<!-- bite: 64c333cf-ec24-4d7d-97c4-d2ab83b9a5d7 -->

The remaining points are the native build, the ladder's top rungs and the instruments:

4. **Native AOT trades runtime tricks for startup**: millisecond cold starts and one binary, against no runtime code generation, restricted reflection and bigger binaries than framework-dependent builds — gains and losses both stated as reported shapes, with source generators existing precisely for the reflection loss.
5. **The ladder's order**: algorithm before allocation, I/O before vectorisation, knobs (`<TieredPGO>`, `<ReadyToRun>`, Server GC) and `Vector<T>` SIMD as labelled fragments, `unsafe` last and rarely.
6. **Instruments named, not run**: `dotnet-counters` for live GC and allocation, `dotnet-trace` for profiler traces, `dotnet-dump` for heap snapshots, BenchmarkDotNet for microbenchmarks — each a spelling here, its evidence pending a machine with the SDK.

## Common pitfalls and traps
<!-- bite: e420e735-a1d7-479a-994b-b7bb57424dae -->

1. **Timing Tier 0.** A method timed on first call is timed in quick-and-poor code; the number describes the compiler's hurry, not the method. Warm up — or use the tool that does, BenchmarkDotNet.
2. **Stopwatch in a loop, debug build numbers.** Hand-rolled timing without warmup, significance or a Release build is the routine source of nonsense performance claims. The modelled counts in this lesson at least say what they are.
3. **Optimising allocation before algorithm.** No `StringBuilder` rescues an $O(n^2)$ scan or an N+1 query → [[dsa/index|the ladder's first rungs]], which are counted in operations and queries, not allocations.

## Common pitfalls and traps: continued
<!-- bite: cf97e010-a768-46d8-9a84-163ee0ac4e45 -->

The remaining traps are about claims quoted past their evidence:

4. **Upgrading reported positioning to measured.** "Within $1.5$–$3×$ of C++" and the whole placement table are the literature's summary, read from sources. Quoting them as this vault's results — or as guarantees for a particular workload — is the exact dishonesty this lesson labels against.
5. **Assuming AOT is a free startup win.** Restricted reflection breaks serialisers, DI containers and ORMs that were never measured in this vault; the source-generator remedy exists precisely because the loss is real.
6. **Counting modelled bars as bytes.** The $6$-against-$0$ bars count objects in a defined Python trace. Real allocation bytes, buffer growth and GC pauses need `dotnet-counters`, a trace or `[MemoryDiagnoser]` on a running programme — instruments named here, run on the first SDK machine.
7. **Reaching for `unsafe` first.** Pointers and `unsafe` leave the safety guarantees for gains the ladder's lower rungs usually provide first, counted in ordinary operations.

## Check your understanding
<!-- bite: 8aa3b9e9-cc92-4829-81ed-fde18c4833f7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="aea7ff7e" -->
   Why is a method's first timing treated as wrong?

   - [ ] The clock starts before the method is loaded, adding a constant to every run
   - [x] First invocations run Tier 0 code — compiled fast and poorly — before hot methods are recompiled at Tier 1, so the timing measures the quick build, not the optimised one
   - [ ] Timers cannot measure methods shorter than a receipt line

   <details><summary>Answer</summary>

   Tiering. Warmup exists to push the method to Tier 1 before anyone reads a number — which is BenchmarkDotNet's whole warmup stage in one sentence.

   </details>

2. <!-- q: exact id="de6861f7" answer="6" -->
   In the modelled concatenation trace, each of $3$ dish names makes a piece string and a new line string. How many modelled string creations for one receipt line?

   <details><summary>Answer</summary>

   $6$ — $2$ creations per item, counted one addition at a time: $2$, then $4$, then $6$.

   </details>

3. <!-- q: gap id="cc02f66c" answers="boxing" -->
   Storing an `int` where an `object` is expected wraps it in a heap object — one allocation per value. The wrapping is called `___`.

   <details><summary>Answer</summary>

   Boxing — $5$ prices into an `object` list are $5$ boxed values in the model, against $0$ in a `List<int>`.

   </details>

4. <!-- q: open id="bcf48a5d" -->
   A report quotes this lesson's C# placement table as measured results from this vault. Correct the claim in one or two sentences.

   <details><summary>Answer</summary>

   Model answer: the table is reported positioning read from sources, with no SDK on the authoring machine and no workload timed in the vault; the only numbers this lesson asserts are modelled allocation counts in the diagram script. Measured cells need BenchmarkDotNet and the profiler instruments on a real run.

   </details>

5. <!-- q: mcq id="80e122a2" -->
   Which instrument watches live GC and allocation counters for a running process?

   - [ ] `dotnet format`
   - [x] `dotnet-counters monitor -p <pid>`
   - [ ] `dotnet list package --vulnerable`

   <details><summary>Answer</summary>

   `dotnet-counters`. It is named here as an instrument-not-run: the spelling is taught, and no counter value from `menu/` exists in this vault.

   </details>

6. <!-- q: exact id="3c65c933" answer="0" -->
   In the modelled `StringBuilder` trace, how many intermediate strings are created while appending three dish names?

   <details><summary>Answer</summary>

   $0$ intermediate strings — appends mutate the one builder; the single string created is the final `ToString()` result, length $19$.

   </details>

## Check your understanding: worked problems
<!-- bite: 7aff8759-3e15-427c-8279-af2831cecf2b -->

1. <!-- q: exact id="2eb87289" answer="6000" -->
   The concatenated receipt line costs $6$ modelled string creations. Over $1000$ receipts in a day, how many modelled creations in all?

   <details><summary>Answer</summary>

   $6000$ — $6 \times 1000 = 6000$, the amplification that turns a per-line shape into a day's garbage.

   </details>

2. <!-- q: exact id="da4fb8d0" answer="5800" -->
   The bill buffer's prices are $2500$, $1400$, $900$, $600$ and $400$. Their modelled total, added one price at a time in any order, is `___`? Type the number.

   <details><summary>Answer</summary>

   $5800$ — $2500 + 1400 = 3900$, $3900 + 900 = 4800$, $4800 + 600 = 5400$, $5400 + 400 = 5800$.

   </details>

3. <!-- q: gap id="b599bb86" answers="Tier 1" -->
   A hot method recompiled with full optimisation after its Tier 0 draft is promoted to `___`.

   <details><summary>Answer</summary>

   Tier 1 — the recompilation tiering applies to anything called enough, with OSR doing the same promotion mid-loop for long-running loops.

   </details>

4. <!-- q: open id="e2c4d4f0" -->
   A receipt is built for $5$ dish names instead of $3$, once by concatenation and once by `StringBuilder`. Predict both modelled intermediate-string counts, with the per-item rule stated.

   <details><summary>Answer</summary>

   Model answer: concatenation makes $2$ creations per item, so $5$ items cost $10$ modelled creations; the builder appends in place, so intermediate strings stay $0$ and only the final `ToString()` creates a string. The final line's length changes with the names; the creation *rule* does not.

   </details>

## Practice — independent task
<!-- bite: b1780c3c-7c3d-4b5f-a698-711d57c3ce1e -->

1. On `menu/`, price a fourth receipt shape on paper before writing it: `string.Join` over the names plus the trailing separator, deciding from the two worked traces whether its modelled intermediate count is concatenation's or the builder's kind — and why.
2. Take the price bag from Step 2 and count boxed values for a $6$-price variant (add a $300$ price), then name one hot-spot rule from this lesson you would check with `dotnet-counters` first on a real machine, and what counter you would watch.

**Done when** `menu/` carries `Receipts.cs` with both line builders, the price list holds no boxed values in the model ($0$ boxed for $6$ prices against $6$ in an `object` list), the total reads $6100$ with your added price ($5800 + 300$), and every performance sentence you write about the menu says *modelled* or *reported* — never *measured*.

## Your project so far
<!-- bite: aa14c7fe-c86f-4495-9218-b7dfc75effd0 -->

```text
menu/
├── menu.csproj          ← LTS target; Nullable and ImplicitUsings on
├── Program.cs           ← menu, LINQ, generics, events, report, slices, errors, decisions, library calls
├── Dish.cs              ← record Dish and readonly record struct Serving
├── Helpers.cs           ← Max<T>, Sum<T> and Swap<T>, constrained and reused
├── OrderDesk.cs         ← OrderStatus, Order, and the desk raising OrderReady
├── MenuReport.cs        ← concurrent fetches assembled with Task.WhenAll
├── BillBuffer.cs        ← Sum over a Span view, no copied sub-bills
├── MenuErrors.cs        ← DishNotFoundException, MenuSession, and the throwing lookup
├── OrderRules.cs        ← Customer, Bill, and the status and discount switches
├── MenuFiles.cs         ← receipt line joined by the library, UTF-8 bytes counted
├── Clocks.cs            ← IClock and SystemClock, the composable time
└── Receipts.cs          ← the receipt line priced: concatenation against StringBuilder
menu.Tests/
├── menu.Tests.csproj    ← the test project beside menu/, referencing it
├── MenuRulesTests.cs    ← the Ready fact and the four discount theory rows
└── TestDoubles.cs       ← FakeClock, hand-rolled, counting its reads
```

$12$ files in `menu/`, $3$ beside it. The greeting of [[languages/07-csharp/01-installing-and-setting-up-csharp|lesson 01]] is now tested, composed and priced in modelled counts — measured runs still to come, and the subject's conversion complete.

## Tradeoffs, limits and extensions
<!-- bite: 33b63535-6710-4554-b4aa-063bac5a2de0 -->

Tiered JIT trades startup against steady-state speed and makes every cold measurement a suspect; Native AOT reverses the trade and pays in reflection, runtime code generation and machine-specific optimisation — both directions stated here as reported runtime rules, because no SDK on the authoring machine compiled, timed or published anything. The optimisation ladder is the lesson's real claim: algorithm and I/O wins are counted in operations and queries, allocation wins in modelled objects ($6$ against $0$, $5$ against $0$, $6000$ across a day's receipts), and everything above rung 3 — knobs, vectorisation, `unsafe` — is a labelled fragment until BenchmarkDotNet, `dotnet-counters` and `dotnet-trace` price it on a warmed, Release, real run. The placement table against C++, Java and Python is reported positioning carried from the original text under this subject's honest note, softened exactly where the original spoke flatly: "within $1.5$–$3×$" and every cell beside it await a named workload this vault has not run. Extensions deferred on the record: profile-guided optimisation in depth, `System.Runtime.Intrinsics` beyond the one fragment, and Unity's older-runtime constraints from [[languages/07-csharp/01-installing-and-setting-up-csharp|lesson 01]], which reprice several of these rules at that boundary.

## Before moving on
<!-- bite: 37f056b3-3c26-4db5-83aa-8e9ccd781e92 -->

`menu/` is complete as a teaching programme — decided, composed, tested, and priced in modelled allocations — and C#'s conversion is complete with it: thirteen lessons from the toolchain to the runtime, every count asserted in a model, every unrun claim labelled, and no `.NET` SDK anywhere in this vault's history to contradict or confirm them.

**Next:** the beast-tier phase for this subject — a capstone that assembles the whole language independently, and an interview bank built from these lessons — the next phase of the languages thread, starting from [[languages/projects.md|the languages projects list]], where C#'s entries are an async pipeline, a Unity game jam and zero-allocation parsing. No C# interview bank exists in this vault yet: that absence is part of what the phase is for, stated plainly rather than papered over.

## Related
<!-- bite: ae23a78e-b1aa-4c50-8b61-f2e325ef08c7 -->
- [[languages/07-csharp/08-memory-gc-and-spans|memory, GC and spans]]
- [[computer-architecture/13-performance|performance method]]
- [[languages/01-java/index|Java]] — the closest comparison

## About this lesson
<!-- bite: 727a91eb-1714-493f-acc4-5fa280c9c450 -->

- **Not run yet:** no .NET SDK exists on the authoring machine (`which dotnet` found nothing; `dotnet --version` answered "command not found"; `~/.dotnet/sdk/*/dotnet`, `/usr/share/dotnet/dotnet` and `/opt/dotnet/dotnet` do not exist; nothing was installed), so every programme above is what it should do when compiled, modelled in `scripts/diagrams/csharp_course.py` (concatenation creations $6$ at lengths $7$, $13$, $19$ against builder intermediate strings $0$ and one final string; $1000$ receipts modelled as $6000$ creations against $0$ intermediate; boxed prices $5$ against generic-list $0$; prices summing to $5800$) — asserted there before drawing, not observed .NET behaviour, and the picture is labelled modelled, not measured. Tiered compilation, OSR promotion, the JIT's machine-specific instructions and devirtualisation, Native AOT's gains and losses, the runtime knobs, vectorisation, and the whole placement table — including the reported "within ~1.5–3× of optimised C++" — are stated as runtime rules and reported positioning following the original text, labelled reference: no method was JIT-compiled, no binary published ahead of time, no process counted or traced, and no BenchmarkDotNet run timed anything on this machine. The subject's honest note stands unupgraded: performance positioning here is reported rather than measured, and `[reference]` — no C# projects in this vault. A LIVE-style queue entry for this subject puts the `[MemoryDiagnoser]` allocation comparison (concatenation against `StringBuilder` against `string.Create`) and a warmed Release timing first among this lesson's risks on the first real SDK run.
- **Level:** Advanced. Part of [[languages/07-csharp/index|C#]]: what the CLR does with your IL, tiered JIT, AOT, and where C# actually sits between Java and C++. `[reference]` — from the .NET runtime documentation, Aug 2026; no C# projects in this vault.
- **Sources:** the .NET runtime documentation (reference, Aug 2026).
