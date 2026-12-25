---
id: 9b61cff3-1f00-48aa-9ba6-65fedda287d7
kind: interview-bank
---

# C# Interview Questions: LINQ, Testing and Performance

The practice round: deferred queries, the `IQueryable` boundary, what tests prove and what benchmarks may claim. Deferred counts, theory rows and allocation bars are modelled traces asserted in the course's diagram script; EF query shapes are modelled counts with the live subject linked; xUnit and BenchmarkDotNet spellings are labelled fragments — no test run, benchmark or profiler executed on the authoring machine.

## Queries, deferred and translated

### Deferred execution, counted
<!-- q: interview id="95b475b2" level="intermediate" hot="2" -->

`var q = items.Where(Expensive);` — when does `Expensive` run, and how often?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Not when the query is built: the modelled build runs the predicate $0$ times — LINQ composes a description, it does not execute it.
- The first enumeration runs the predicate once per source item: over $1$ to $6$, $6$ calls yielding $2$, $4$, $6$.
- Enumerating the same un-materialised query again re-runs everything: $6$ more calls, $12$ in all — the data may even have changed under it.
- `ToList()` materialises at the boundary: the stored list answers later reads with $0$ new predicate calls.
- The paid-orders trace extends it: $4$ paid of $6$ orders group to Ada $3900$, Kemi $3000$, Bayo $2000$ — grouping is enumeration work, paid per walk.

```csharp
// fragment — spelling only; 0, 6, 12 and 0-more are the modelled counts
var evens = numbers.Where(n => n % 2 == 0);   // predicate calls: 0
var first = evens.ToList();                    // 6 calls, yields 2, 4, 6
var again = evens.ToList();                    // 6 more: 12 in all unless materialised once
```

**Follow-up:** You enumerate twice "just to check the count". What did the check cost?

**Detail worth adding:** A full second walk — $6$ more predicate calls in the trace, $12$ in all — plus any side effects doubled. `ToList()` at the boundary, or `Count()` on the materialised list, answers the same question for $0$ new calls; the deferred shape is a tool, and re-enumeration is its price ([[languages/07-csharp/04-collections-and-linq|note 04]]).

**Revise:** [[languages/07-csharp/04-collections-and-linq|Collections and LINQ]].

</details>

### `IEnumerable` against `IQueryable`: where filtering leaves SQL
<!-- q: interview id="378b6423" level="advanced" hot="2" -->

Same LINQ syntax, two very different costs. What changes between `IEnumerable<T>` and `IQueryable<T>`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `IEnumerable<T>` executes in memory: operators run as C# delegates over objects already hauled home.
- `IQueryable<T>` composes an expression tree the provider translates to SQL: filtering stays in the database until materialisation — the boundary [[languages/07-csharp/04-collections-and-linq|lesson 04]] and ASP.NET Core's data-access lesson both draw.
- Materialising first inverts it: `ToList()` then `Where` over a $1000$-row table hauls $1000$ rows home to keep $7$ matches — $993$ unwanted rows, modelled from the two query shapes.
- Query shape is counted the same way: the naive per-order loop costs $1 + 4 = 5$ queries over $4$ orders against $1$ eager query — watch the count, not the wall clock.
- The EF shapes here are modelled counts over those shapes, labelled as such; the live subject that runs them is linked in the detail.

```csharp
// fragment — spellings only; 1000 rows keeping 7 and 5-against-1 queries are modelled
var inSql = db.Orders.Where(o => o.Status == "Ready");       // stays SQL until materialised
var inMemory = db.Orders.ToList().Where(o => o.Status == "Ready");  // every row hauled home first
```

**Follow-up:** The query works and returns correct results. Why is it still wrong?

**Detail worth adding:** Correctness hides the cost: the `ToList()`-first version returns the same $7$ rows after moving $1000$. The fix is composing before materialising — and reading the generated SQL or query count to prove the filter stayed in the database, as [[backend/frameworks/aspnet-core/02-the-core-backend/016-data-access|ASP.NET Core 016 — Data Access]] counts it live ([[languages/07-csharp/04-collections-and-linq|note 04]]).

**Revise:** [[languages/07-csharp/04-collections-and-linq|Collections and LINQ]].

</details>

### Variance `in`/`out` and the array wart
<!-- q: interview id="e5e86c8c" level="intermediate" hot="2" -->

`IEnumerable<Dog>` assigns to `IEnumerable<Animal>`. `List<Dog>` to `List<Animal>`? And arrays?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `out T` marks a producer: values only come out, so `IEnumerable<Dog>` is an `IEnumerable<Animal>` — safe, allowed by the modelled verdict.
- `in T` marks a consumer: values only go in, so an `IComparer<Animal>` can compare dogs — contravariance, allowed.
- `List<T>` is invariant: it both produces and consumes, so `List<Dog>` is not a `List<Animal>` — a cat added through the Animal view would corrupt the Dog list.
- Arrays keep the historical wart: `Animal[]` as `Dog[10]` compiles by covariance, then a cat store fails at run time — the unsound exception generics declined to repeat.
- Generic sums beside the verdicts: $1 + 2 + 3 = 6$, prices $2500 + 1400 + 900 = 4800$ — modelled substitutions, stated as the language rule.

```csharp
// fragment — spellings only; allowed/refused are the modelled verdicts
IEnumerable<Animal> animals = dogs;    // out: allowed
IComparer<Animal> comparer = dogComparer;  // in: allowed
// List<Animal> bad = dogs;            // invariant: refused at compile time
```

**Follow-up:** Why did arrays get covariance if it is unsound?

**Detail worth adding:** Arrays predate generics, and covariance made old code type-check without casts — the wart was inherited, not designed. Generics learned the lesson: variance is declared per interface (`out`/`in`) where the compiler can verify the producer/consumer discipline the array case could only promise ([[languages/07-csharp/05-generics-and-constraints|note 05]]).

**Revise:** [[languages/07-csharp/05-generics-and-constraints|Generics and Constraints]].

</details>

## Tests as fragments with modelled verdicts

### Facts, theories and discounts
<!-- q: interview id="09bf9d3f" level="intermediate" hot="1" -->

Sketch the xUnit shape for the discount switch. What does each case assert?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A fact pins one case: Ready state maps to "notify order ready", Cancelled to "check the refund" — the modelled status facts from [[languages/07-csharp/12-testing-and-tooling|lesson 12]].
- A theory carries rows: VIP $1200$ at $0.20$ worth $240$, non-VIP $1200$ at $0.10$ worth $120$, VIP $400$ at $0$, VIP $800$ at $0.10$ worth $80$ — $4$ rows in the model.
- The boundary belongs beside the rows: exactly $500$ is not over $500$, so it takes the discard arm at $0$; exactly $1000$ takes the $0.10$ arm at $100$.
- Every spelling here is a labelled fragment: the verdicts are modelled counts asserted in the diagram script, and no `dotnet test` run observed any of them pass or fail.

```csharp
// fragment — spelling only; 240, 120, 0, 80 are the modelled verdicts
[Theory]
[InlineData(true, 1200, "0.20")]
[InlineData(false, 1200, "0.10")]
[InlineData(true, 400, "0")]
[InlineData(true, 800, "0.10")]
public void Discounts(bool isVip, decimal total, string expected)
    => Assert.Equal(expected, OrderRules.Discount(new Bill(new Customer("Ada", isVip), total)).ToString());
```

**Follow-up:** The theory passes locally. What have you actually proved?

**Detail worth adding:** On a real run, that those four inputs produce those outputs through that code — no more. The modelled version here proves the counts cohere: the rows' expected amounts ($240$, $120$, $0$, $80$) are the model's arithmetic over [[languages/07-csharp/10-pattern-matching-and-modern-csharp|lesson 10]]'s arms. A green run is an observation; a fragment is a prediction in test shape, and the bank labels it so ([[languages/07-csharp/12-testing-and-tooling|note 12]]).

**Revise:** [[languages/07-csharp/12-testing-and-tooling|Testing and Tooling]].

</details>

### Fixtures, fresh instances and the fake clock
<!-- q: interview id="e076870c" level="intermediate" hot="1" -->

How do xUnit lifetimes work, and how do you fake a clock by hand?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A fresh test-class instance is created per test — $3$ modelled tests, $3$ instances — so instance state never leaks between cases.
- The fixture is the shared exception: created once for the class ($1$ instance), holding the expensive setup every test reuses.
- `IClock` is the testable seam: production composes `SystemClock`, the test composes a hand-rolled fake answering a fixed $12{:}30$ and counting reads — $1$ after one read, $2$ after two, modelled.
- Hand-rolled first: the fake is ten lines, its counter is the assertion surface, and a mocking framework earns its place only after the seam is understood.
- Instance and read counts are modelled traces; no test class was instantiated by a runner on this machine.

```csharp
// fragment — spelling only; 3 instances, 1 fixture, 2 reads are modelled
public sealed class FakeClock : IClock
{
    public int Calls { get; private set; }
    public DateTimeOffset Now { get { Calls++; return Fixed; } }
    private static readonly DateTimeOffset Fixed = new(2024, 10, 10, 12, 30, 0, TimeSpan.FromHours(1));
}
```

**Follow-up:** Why not just call `DateTimeOffset.Now` in the code under test?

**Detail worth adding:** Because then the test asserts against whatever the wall clock happens to say — unverifiable, flaky at midnight boundaries, and unmockable after the fact. The seam (`IClock`, singleton-registered because it holds no per-request state) turns time into an input the test chooses and counts ([[languages/07-csharp/12-testing-and-tooling|note 12]]).

**Revise:** [[languages/07-csharp/12-testing-and-tooling|Testing and Tooling]].

</details>

### Coverage honesty: modelled arms are not a percentage
<!-- q: interview id="8d2d5e28" level="intermediate" hot="1" -->

Your tests hit every arm of the discount switch. What is your coverage?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Modelled: the $4$ theory rows exercise all $3$ arms — VIP, over-$500$, discard — $3$ of $3$ arms hit, counted by hand in the diagram model.
- Not measured: no coverage collector ran. A percentage from coverlet on a real run would count lines and branches actually executed, including the test code's own paths — a different number answering a different question.
- The honest sentence names the instrument pending: modelled arms hit now, measured line coverage on the first SDK run.
- Coverage of arms also says nothing about assertion quality: four rows can hit every arm while asserting nothing — the verdicts are the test, the arms are bookkeeping.

```csharp
// fragment — spelling only; the 3-of-3 arms count is modelled, not collected
[Theory] public void EveryArmIsHit() { /* rows from the facts question */ }
```

**Follow-up:** A coverage report says $92\%$. Can the code still be broken in the uncovered $8\%$?

**Detail worth adding:** Yes — and in the covered $92\%$ too, wherever assertions are weak. Coverage measures execution, not correctness; it finds dead code and untested regions, it never proves the tested regions behave. Modelled arms, measured lines, and asserted verdicts are three different claims, and the interview answer keeps them separate ([[languages/07-csharp/12-testing-and-tooling|note 12]]).

**Revise:** [[languages/07-csharp/12-testing-and-tooling|Testing and Tooling]].

</details>

## Performance: modelled, reported, never measured

### BenchmarkDotNet honesty
<!-- q: interview id="9695bdd2" level="advanced" hot="1" -->

"BenchmarkDotNet proved the builder allocates nothing." Grade that sentence.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- False as stated: no benchmark ran on the authoring machine — the $6$-against-$0$ bars are modelled counts from a Python trace, and no `[MemoryDiagnoser]` table exists in this vault.
- What BenchmarkDotNet would add on a real run: warmup past Tier $0$, statistics over repeated runs, and with `[MemoryDiagnoser]` the allocated bytes per operation — instruments named, unrun.
- The modelled claim survives grading intact: concatenation creates $6$ strings at lengths $7$, $13$, $19$ for one receipt line; the builder creates $0$ intermediate strings — with buffer growth the named omission.
- Hand-rolled `Stopwatch` loops without warmup measure Tier $0$ hurry, not the method — the exact nonsense the tool exists to prevent.

```csharp
// fragment — spelling only; no attribute here ever executed
[MemoryDiagnoser]
public class ReceiptBench
{
    [Benchmark] public string ByConcat() => Receipts.LineByConcatenation(Sample.Names);
    [Benchmark] public string ByBuilder() => Receipts.LineByBuilder(Sample.Names);
}
```

**Follow-up:** The modelled bars say $6$ against $0$. What would the diagnoser plausibly add?

**Detail worth adding:** Builder buffer growth: a real `StringBuilder` doubles its buffer as it fills, copying contents — allocations the model sets to zero by definition. The shape claim (intermediates discarded per step versus one final string) survives; the byte claim awaits the instrument ([[languages/07-csharp/13-performance-and-the-runtime|note 13]]).

**Revise:** [[languages/07-csharp/13-performance-and-the-runtime|Performance and the Runtime]].

</details>

### Allocations as currency
<!-- q: interview id="b1863af3" level="intermediate" hot="2" -->

Why price code in allocations instead of nanoseconds?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Every heap object is a future garbage-collection event: allocation count is the part of cost reproducible without a machine, where a nanosecond claim needs workload, machine and method attached.
- The amplification makes it bite: $6$ modelled creations per receipt line become $6 \times 1000 = 6000$ across a day's $1000$ receipts, against $0 \times 1000 = 0$ intermediate for the builder.
- The ladder orders the spending: algorithm first ($O(n^2)$ rescues nothing downstream), then I/O (the N+1, serial HTTP), then allocation — counted in operations, queries, objects, in that order.
- Boxing is the same currency: $5$ boxed prices against $0$ generic, identical $5800$ totals — the wrapper is the cost, never the arithmetic.
- Modelled counts assert shapes, not bytes or pauses: real pricing is `dotnet-counters`, a trace, or `[MemoryDiagnoser]` on a warmed Release run — named, unrun.

```csharp
// fragment — spellings only; 6000 against 0 is the modelled amplification
for (int day = 0; day < 1000; day++)
    Print(Receipts.LineByConcatenation(names));   // 6 modelled creations each
```

**Follow-up:** A shape allocates least but runs the algorithm twice. Cheaper or not?

**Detail worth adding:** Unanswerable from allocation counts alone — which is the ladder's point: algorithm rung first, counted in operations. Currency arguments compare one dimension honestly; they never excuse skipping the rungs above them ([[languages/07-csharp/13-performance-and-the-runtime|note 13]]).

**Revise:** [[languages/07-csharp/13-performance-and-the-runtime|Performance and the Runtime]].

</details>

### `StringBuilder` counts and the named omission
<!-- q: interview id="5ca998ef" level="intermediate" hot="1" -->

Count both builders over `Jollof`, `Beans`, `Salad`. What does the model leave out?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Concatenation: each item makes a piece then a new line — $2$ creations per item, $6$ in all — at lengths $7$, $13$, $19$, earlier lines discarded.
- Builder: appends mutate the one buffer in place — $0$ intermediate strings — then one `ToString()` makes the final `Jollof;Beans;Salad;`, length $19$.
- The omission, named beside the $0$ every time: real buffer growth. A builder that outgrows its initial capacity doubles and copies — allocations this model deliberately excludes.
- The final text is identical either way; only the creation count differs, which is why the argument is about garbage, not output.

```csharp
// fragment — spellings only; 6 at lengths 7, 13, 19 against 0 are modelled
var builder = new StringBuilder();
foreach (var name in names) builder.Append(name).Append(';');
return builder.ToString();   // the one string this shape creates at the end
```

**Follow-up:** When is concatenation actually fine?

**Detail worth adding:** Short, cold, few-item builds — two or three pieces once — where the intermediates are noise and the builder's ceremony buys nothing measurable. The discipline is not "never `+=`"; it is knowing the per-item cost is $2$ creations and spending it deliberately ([[languages/07-csharp/13-performance-and-the-runtime|note 13]]).

**Revise:** [[languages/07-csharp/13-performance-and-the-runtime|Performance and the Runtime]].

</details>

### Tiered JIT and why first timings lie
<!-- q: interview id="904b1ea0" level="advanced" hot="1" -->

Your method clocks terribly on its first runs and fine later. Is the method faster now?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The method is the same; the code changed underneath it. Tiered compilation compiles fast and poorly first (Tier $0$), then recompiles hot methods properly at Tier $1$.
- A first timing therefore measures the compiler's hurry, not the method — the reason BenchmarkDotNet warms up before measuring, and hand-rolled timers routinely lie.
- On-stack replacement promotes a long-running loop mid-execution, so a loop entered once does not run Tier $0$ code forever.
- The JIT's compensations are reported positioning, labelled reference: machine-specific emissions and devirtualisation behind the "within $1.5$–$3\times$ of optimised C++" literature range — read from sources, not measured in this vault, and no tier transition was observed here.

```csharp
// fragment — spelling only; no tier transition was observed for any programme here
[Benchmark] public int SumPrices() => prices.Sum();   // the tool warms this past Tier 0 first
```

**Follow-up:** Native AOT removes warmup entirely. What does it give up for that?

**Detail worth adding:** The runtime tricks themselves: no runtime code generation, restricted reflection — the reason source generators exist for serialisation — and no profile-guided optimisation. Startup becomes milliseconds and the binary self-contained; long-running servers, where warmup amortises to nothing, keep the JIT's side of the trade ([[languages/07-csharp/13-performance-and-the-runtime|note 13]]).

**Revise:** [[languages/07-csharp/13-performance-and-the-runtime|Performance and the Runtime]].

</details>

## Related
- [[languages/07-csharp/index|the C# course]]
- [[languages/07-csharp/interview/01-types-and-values|types and values]] — the language round
- [[languages/07-csharp/interview/02-async-memory-and-errors|async, memory and errors]] — the runtime round
- [[backend/frameworks/aspnet-core/02-the-core-backend/016-data-access|ASP.NET Core 016 — Data Access]] — the `IQueryable` boundary lived

*Source: [reference] — assembled Dec 2026; counts modelled in the course's diagram script, EF shapes modelled, xUnit and BenchmarkDotNet spellings fragments, no .NET SDK or benchmark run on the authoring machine.*
