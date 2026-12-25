---
id: 3909f061-380d-4a23-8e23-507ba0276682
---

# Collections and LINQ

**A collection is a type that holds many values, like a list or a dictionary, and LINQ is C#'s built-in way of searching, filtering and sorting them with short queries — finding all orders above 10,000 naira, sorted by date, is a typical LINQ job.**

## Before you start
<!-- bite: 9b01da21-a177-4fbe-b2a6-a827c2dcfae7 -->

You should have `menu/` from [[languages/07-csharp/03-classes-records-and-structs|03 — Classes, Records and Structs]]: a `Dish` record carrying name, price and availability, a readonly `Serving` record struct, and the three-dish list printing from their records.

After this lesson you will be able to:

1. Pick a collection by its cost — list, dictionary, set, queue, sorted map — and say what each operation costs.
2. Write a LINQ query (filter, group, project, order, take) and read it as a pipeline.
3. Trace deferred execution: when the predicate actually runs, why a second enumeration runs it again, and where `.ToList()` stops that.
4. Tell `IEnumerable<T>` (in memory) from `IQueryable<T>` (translated to SQL) — and spot the `.ToList()` that silently moves a filter across that line.

The only earlier ideas this lesson spends are records from the last lesson and the loop costs from programming fundamentals: a list scan is proportional to its length, a hash lookup is not.

## What collections and LINQ are
<!-- bite: 0df99447-536d-45f3-a261-2219c6a7e9e2 -->

A collection is a type that holds many values, like a list or a dictionary, and LINQ is C#'s built-in way of searching, filtering and sorting them with short queries. LINQ is one of the features C# developers use most, so it pays to know how it really runs — especially the part where building a query and running it are two different events, separated in time. That separation is this lesson's centrepiece.

## Think of it like this
<!-- bite: abc7d0c2-49ea-4e88-bdcc-69c101859848 -->

Think of a market-stall ordering sheet. Writing "all paid orders over $2000$, grouped by customer, dearest total first, top one" on the sheet does not fetch or add anything — it is instructions waiting for the stall hand. The fetching starts only when someone actually reads the sheet aloud and walks the orders, line by line, collecting what matches. Read the sheet twice and the stall hand walks the whole basket twice, unless someone writes the answer down the first time and reads from the writing after that.

**Where the analogy stops working.** A real sheet reads whatever is current when it is read, and LINQ behaves exactly that way — which is the trap, not a difference. The honest stop is cost: the walk creates iterator objects and closures as it goes, invisible on paper, measurable in a hot loop. The deferred picture is exact; the free-lunch implication is not.

## Where we stopped
<!-- bite: f29dcf92-57b1-40c6-8f25-c735c540fcd0 -->

`menu/` can print its dishes and add two prices by hand since [[languages/07-csharp/02-the-type-system|lesson 02]]. Asking it anything general — every available dish under a price, the dearest first, the total of what a paying customer ordered — still means a fresh handwritten loop per question, plus a manual dictionary for grouping. This lesson replaces the per-question loops with collections chosen by cost and one composable LINQ pipeline over the same dish and order data.

## Terms used in this lesson
<!-- bite: 6b130e81-d576-4af0-bb51-04c72d44b541 -->

1. **Collection**: A type holding many values — `T[]`, `List<T>`, `Dictionary<K,V>`, `HashSet<T>`, `Queue<T>`, `Stack<T>`, `LinkedList<T>`, `SortedDictionary<K,V>`, immutable and concurrent variants. The choice is a cost choice.
2. **LINQ (language-integrated query)**: A uniform query syntax over anything enumerable — `Where`, `Select`, `GroupBy`, `OrderBy`, `Take` and friends, chained as a pipeline.
3. **Deferred execution**: Building a LINQ query runs nothing. Enumeration (a `foreach`, a `ToList()`, a terminal operator) runs it, against the source as it stands at that moment — and a second enumeration runs it again.
4. **Materialisation**: `.ToList()`, `.ToArray()` or `.ToDictionary()` — forcing enumeration now and storing the results, so later reads cost no re-execution.
## Terms used in this lesson: the query interfaces
<!-- bite: 1168f9a5-9547-4987-88a6-ba294506199b -->

5. **`IEnumerable<T>`**: "I can be walked once, in memory" — LINQ to Objects. Accept this when iterating, `IReadOnlyList<T>` when indexing is needed, `ICollection<T>` when adding is required.
6. **`IQueryable<T>`**: The query is an expression tree a provider (Entity Framework) translates into SQL and the database executes. Filter before materialising, or the whole table comes home.
7. **`First` against `Single`**: `First` takes the first match; `Single` demands exactly one and throws otherwise. The choice is a statement about the data.

## The collections
<!-- bite: 51e8b64b-63fb-4c71-894f-a6e27a5e772b -->

| Type | Is | Cost |
|---|---|---|
| `T[]` | Fixed-size array | O(1) index |
| `List<T>` | Dynamic array | O(1) index, amortised O(1) add |
| `Dictionary<K,V>` | Hash map | **O(1)** average lookup |
| `HashSet<T>` | Hash set | **O(1)** membership |
| `Queue<T>` / `Stack<T>` | FIFO / LIFO | O(1) |
| `LinkedList<T>` | Doubly linked | O(1) insert given a node; **rarely the right answer** |
| `SortedDictionary<K,V>` | Tree-backed | O(log n), ordered |
| `ImmutableArray<T>` etc. | Immutable | Cheap reads, copy on write |
| `ConcurrentDictionary<K,V>` | Thread-safe | For concurrent access |

**Same costs as everywhere.** And the same commonest mistake: `list.Contains(x)` in a loop is $O(n \cdot m)$; a `HashSet<T>` makes it $O(n)$.

## Accept the least specific interface
<!-- bite: ccdec7cf-c8cb-4b7a-bb6a-3704c9830f2a -->

**Interfaces matter here.** Accept the least specific thing that works — `IEnumerable<T>` for "I'll iterate it once", `IReadOnlyList<T>` for "I need indexing", `ICollection<T>` if you must add. **Returning `IEnumerable<T>` from a method that does I/O is how you accidentally re-query.**

## Step 1: buy membership with a set
<!-- bite: ed7bd6ed-6745-4f2c-8176-dd3b6584419b -->

On `menu/`, the sold-out check is membership, so it belongs in a `HashSet<string>` next to the dish list — built once, asked many times:

```csharp
var soldOut = new HashSet<string> { "Moi moi" };
bool gone = soldOut.Contains("Moi moi");   // O(1) average, not a scan
Console.WriteLine(gone);
```

**Done when** the programme should print `True` for the sold-out dish, and you can say which row of the collections table funded it: $O(1)$ average membership instead of a list scanned once per question.

## LINQ
<!-- bite: 4f3f6e31-f4e1-4728-82d0-680120dc6b22 -->

**Language-Integrated Query** — a uniform query syntax over anything enumerable.

```csharp
var topSpenders = orders
    .Where(o => o.Status == Status.Paid)
    .GroupBy(o => o.CustomerId)
    .Select(g => new { CustomerId = g.Key, Total = g.Sum(o => o.Amount) })
    .OrderByDescending(x => x.Total)
    .Take(10)
    .ToList();
```

**In most languages that's twenty lines of loops and a dictionary.** LINQ is the single feature that C# developers miss most when they leave.

**The operators worth knowing cold:** `Where`, `Select`, `SelectMany` (flatten), `OrderBy`/`ThenBy`, `GroupBy`, `Join`, `Any`/`All`, `First`/`FirstOrDefault`, `Single`/`SingleOrDefault`, `Sum`/`Count`/`Average`/`Min`/`Max`, `Distinct`, `Take`/`Skip`, `Zip`, `Aggregate`, `ToList`/`ToArray`/`ToDictionary`.

**`First` vs `Single`** is a real distinction: `First` takes the first match; **`Single` throws if there isn't exactly one.** Using `Single` where you mean `First` turns a data anomaly into an exception — which is sometimes exactly what you want, and should be deliberate.

## Step 2: one pipeline answers the menu's questions
<!-- bite: 3c0c4756-b1ae-4065-8602-750d459659cb -->

Over [[languages/07-csharp/03-classes-records-and-structs|lesson 03]]'s dish list, answering three questions with one shape each — filter, order, total — and materialising at the boundary where the answer is used:

```csharp
var available = menu
    .Where(d => d.Available && d.Price < 2000m)
    .OrderBy(d => d.Price)
    .ToList();
foreach (var dish in available) Console.WriteLine(dish.Name);
Console.WriteLine(menu.Where(d => d.Available).Sum(d => d.Price));
```

**Done when** the programme should print `Beans and plantain` (moi moi is unavailable, jollof is at $2500$ over the $2000$ line) followed by $3900$ — the available dishes' total, $2500 + 1400$, recomputed by the pipeline rather than carried from [[languages/07-csharp/02-the-type-system|lesson 02]]'s hand sum.

## Deferred execution — the part that bites
<!-- bite: deecf3e3-8f43-409f-bf01-f98a95533ae1 -->

**LINQ queries are lazy.** Building one executes nothing; enumerating it does.

```csharp
var query = items.Where(x => Expensive(x));   // nothing has run
foreach (var x in query) { }                  // runs now
foreach (var x in query) { }                  // runs AGAIN — the whole thing
```

**Three consequences, and all three cause real bugs:**

**Re-enumeration re-executes.** If the source is a database or a file, you've done the work twice. **Materialise with `.ToList()` when you'll use it more than once.**

**The query sees the source's state at enumeration time.** Modify the collection between building and enumerating and the result reflects the modification — or throws.

**Closures capture variables, not values** — the same late-binding trap. Building queries in a loop over a mutable loop variable captures the variable.

**The rule: return `IEnumerable<T>` for composability, but materialise at the boundary where the work should actually happen.**

## Step 3: count the predicate with your own eyes
<!-- bite: c1565125-be76-4d0d-b764-fa8ed8588746 -->

Make the laziness measurable on `menu/` with a counting predicate over six numbers:

```csharp
int calls = 0;
bool Even(int x) { calls++; return x % 2 == 0; }
var evens = new[] { 1, 2, 3, 4, 5, 6 }.Where(Even);
Console.WriteLine(calls);                    // 0 — built, not run
var first = evens.ToList();
Console.WriteLine(calls);                    // 6 — one walk
Console.WriteLine(string.Join(",", first));  // 2,4,6
var again = evens.ToList();
Console.WriteLine(calls);                    // 12 — a second walk, un-materialised source
```

**Done when** the four printed values should read $0$, $6$, `2,4,6`, $12$ in that order — proof, on your own machine, that building ran nothing and each un-materialised enumeration paid the whole walk again. (The materialised variant in worked example 1 reads the stored list the second time instead: $0$ new calls.)

## Seeing the deferred pipeline
<!-- bite: 18bbfc6b-b9eb-420f-bd7c-214b040341b5 -->

The step-3 trace as one picture: $0$ calls at build, $6$ at the first walk, $12$ after re-enumerating, $0$ more once materialised.

![The deferred LINQ pipeline traced: building a Where query over the numbers 1 to 6 runs the predicate 0 times, the first enumeration runs it 6 times and yields 2, 4 and 6, enumerating the same query again runs 6 more for 12 in all, while a materialised list answers the second walk with 0 new calls](images/cs-linq-deferred.svg)

## LINQ to Objects vs IQueryable
<!-- bite: 0f3c77be-f80e-4d0a-a1ad-f6cfe30223eb -->

**This distinction is the source of most LINQ performance disasters.**

**`IEnumerable<T>`** — LINQ to Objects. Runs **in memory**, in your process.

**`IQueryable<T>`** — the query is built as an **expression tree** and translated by a provider (Entity Framework) into SQL, executed by the database.

```csharp
db.Orders.Where(o => o.Total > 100).ToList();        // ✓ WHERE clause in SQL
db.Orders.ToList().Where(o => o.Total > 100);        // ✗ loads EVERY order, filters in C#
```

**Those two lines look almost identical and differ by the entire table.** The second is the C# equivalent of `SELECT *` and a client-side filter.

**And not everything translates.** A C# method inside a `Where` on an `IQueryable` either throws or — in older EF versions — silently fell back to client-side evaluation. **Know which of the two you're holding.**

## Worked example 1: the deferred trace, counted
<!-- bite: d77b3c33-3de0-46e2-a832-37aa59fd8bab -->

Step 3's numbers, walked one operation at a time over $[1, 2, 3, 4, 5, 6]$:

1. **Build.** `Where(Even)` creates the query object. Predicate calls: $6 - 6 = 0$ — no item has been visited.
2. **First enumeration.** The walk visits each of the $6$ items once, calling `Even` per item: calls $0 + 6 = 6$. Matches collect: $2$, $4$, $6$.
3. **Second enumeration of the un-materialised query.** The source is walked again: $6 + 6 = 12$ calls, same three results recomputed.
4. **Materialised instead.** Entry 3's `ToList()` stores $[2, 4, 6]$; a second read walks the stored list: $12 - 12 = 0$ new predicate calls.

**Answer:** $0$, then $6$, then $12$ — and materialisation is the difference between paying per read and paying once.

## Worked example 2: paid totals through the pipeline
<!-- bite: bcb8fe24-7ee0-4fdf-93d6-a1285ef49a60 -->

Six orders — name, amount, paid — through `Where(paid)`, `GroupBy(customer)`, `Sum(amount)` and `OrderByDescending(total)`:

| Customer | Paid orders | Amounts |
|---|---|---|
| Ada | $2$ | $2500 + 1400 = 3900$ |
| Kemi | $1$ | $3000$ |
| Bayo | $1$ | $2000$ |

One operation per line, reading the table: keep only paid rows ($6 \to 4$ rows remain; the $900$ and $600$ unpaid rows drop). Group: Ada, Kemi, Bayo. Sum each group: $3900$, $3000$, $2000$. Order descending: Ada first.

**Answer:** the top spender is Ada at $3900$ — worked out by the pipeline's four stages, each visible in the table, not by one combined leap.

## Worked example 3: the membership loop against the set
<!-- bite: 6087f896-2754-4a3c-993a-e123c7215204 -->

Asking membership for $1000$ names against a $1000$-name list, two ways:

1. **List scan.** $1000$ questions against a $1000$-name list: $1000 \times 1000 = 1000000$ worst-case comparisons — around a million.
2. **Hash set.** The same $1000$ questions at one average-constant lookup each: about $1000$ operations.

**Answer:** the same questions cost $O(n \cdot m)$ by scan and $O(n)$ by set — the table's cost row, multiplied out. The `IQueryable` twin of this example: $1000$ rows in the table with $7$ matching the filter, `.ToList()` first hauls $1000 - 7 = 993$ unwanted rows into memory to discard them in C#.

## Performance, honestly
<!-- bite: 56e9cc01-e2dc-4d8b-8f85-e980c1fa8120 -->

**LINQ allocates.** Each operator creates an iterator object, and lambdas capturing variables create closure objects. In ordinary application code this is irrelevant. **In a per-frame game loop or a hot server path it is not.**

**Unity code frequently bans LINQ in `Update`** for exactly this reason, and that's a legitimate rule — not a general indictment.

**The judgement:** write LINQ by default because it's clearer; replace it with a loop where a profiler says it matters. **Not before.**

## The C# in this lesson
<!-- bite: 010368ad-75e8-42df-8071-e32fec82b49f -->

1. **`HashSet<T>` membership**: `Contains` at average $O(1)$ replaces a scanned list per question — the set is built once, next to the data it describes.
2. **Pipeline shape**: `Where` → `OrderBy` → `ToList` reads as filter, sort, realise. Each operator is lazy until the terminal materialisation, which is why the `ToList()` placement is a design decision, not punctuation.
3. **`GroupBy` accumulating**: Each group carries its members, so `g.Sum(...)` and `g.Key` (the grouping value) are the two moves every grouped query makes.
4. **`First` against `Single`**: First-match tolerance against exactly-one strictness. `Single` throwing on a data anomaly is a feature when the anomaly should be loud, a bug when it shouldn't.
5. **Expression trees on `IQueryable`**: The lambda is captured as data for a provider to translate — which is why a C# helper method inside the predicate can fail to translate at all.
6. **Interface minimalism**: `IEnumerable<T>` to iterate, `IReadOnlyList<T>` to index, `ICollection<T>` to add — returning the least that works keeps enumeration honest and re-querying rare.

## Common pitfalls and traps
<!-- bite: 92ca82db-e178-46b9-8584-b47611e3eebd -->

1. **Enumerating twice and paying twice.** An un-materialised query over a file or database source redoes the work per enumeration. Materialise with `.ToList()` at the boundary where the answer is consumed.
2. **`.ToList()` before the filter on a database source.** `db.Orders.ToList().Where(...)` loads the entire table and filters in C# — the twin lines that differ by the whole table. Filter while it is still an `IQueryable`.
3. **`list.Contains(x)` in a loop.** $O(n \cdot m)$ hiding in plain sight; a `HashSet<T>` makes membership questions $O(n)$.
4. **`Single` where `First` was meant.** The first duplicate in the data becomes an exception instead of an answer — deliberate only, never by habit.
5. **Captured loop variables in built queries.** Closures capture the variable, not its value at build time; a query built in a loop over a mutating variable sees the variable's later state.
6. **Returning the queryable sequence from an I/O method.** `IEnumerable<T>` defers the I/O to whoever enumerates, whenever that happens — re-querying by accident.

## Check your understanding
<!-- bite: 2a92d0f7-cb2b-4f24-bdf3-40f2ffc74132 -->

Try each one before you open the answer.

1. <!-- q: mcq id="50d4cf2f" -->
   A LINQ `Where` is built but never enumerated. How many times did its predicate run?

   - [ ] Once per source item
   - [x] Zero — building executes nothing; enumeration runs it
   - [ ] Once, at build time, to validate

   <details><summary>Answer</summary>

   Zero. Deferred execution: the query is instructions until a `foreach`, `ToList()` or terminal operator walks it — worked example 1's first line.

   </details>

2. <!-- q: exact id="35dbe862" answer="12" -->
   The counting predicate ran $6$ calls on the first enumeration of an un-materialised query. Total calls after enumerating the same query a second time?

   <details><summary>Answer</summary>

   $6 + 6 = 12$ — re-enumeration re-executes the whole pipeline against the source as it then stands.

   </details>

3. <!-- q: gap id="7c0787b3" answers="ToList" -->
   To stop a twice-used query re-running, materialise it once with ___ at the boundary.

   <details><summary>Answer</summary>

   `.ToList()` (or `ToArray`/`ToDictionary`). The stored list answers later reads with zero new predicate calls.

   </details>

4. <!-- q: mcq id="dae7d324" -->
   Which line filters in SQL rather than in memory?

   - [ ] `db.Orders.ToList().Where(o => o.Total > 100)`
   - [x] `db.Orders.Where(o => o.Total > 100).ToList()` on an `IQueryable<T>`
   - [ ] Both — they are the same query

   <details><summary>Answer</summary>

   The second-written one: on `IQueryable<T>` the predicate is an expression tree the provider translates to a `WHERE` clause before any row travels. Materialising first moves the filter into C# and hauls the table home.

   </details>

5. <!-- q: open id="3658c799" -->
   Why is `First` against `Single` a design decision rather than a style preference?

   <details><summary>Answer</summary>

   Model answer: `First` tolerates the data as it is and takes the first match; `Single` asserts the data's shape — exactly one — and throws when reality disagrees. Choosing `Single` converts a data anomaly into an exception, which is correct only when the anomaly should be loud. The choice states what the code believes about its data.

   </details>

6. <!-- q: exact id="dd8c88b0" answer="3900" -->
   Ada paid $2500$ and $1400$. Through the paid-grouping pipeline, what is her total?

   <details><summary>Answer</summary>

   $2500 + 1400 = 3900$ — the top-spender total of worked example 2, ahead of Kemi's $3000$ and Bayo's $2000$.

   </details>

## Check your understanding: worked problems
<!-- bite: fe2b4013-4e9f-4345-bad9-a698fb414ad4 -->

1. <!-- q: exact id="948a03e5" answer="4" -->
   A counting predicate over $8$ items is built ($0$ calls), enumerated once ($8$ calls), and the *materialised* list is read again ($0$ new calls). How many calls in all?

   <details><summary>Answer</summary>

   $8 + 0 = 8$ in all. Build cost $0$, first walk $8$, and the stored list answers the second read for free — the materialisation dividend, on fresh numbers.

   </details>

2. <!-- q: exact id="da66c0d5" answer="993" -->
   A table holds $1000$ orders and $7$ match a filter. `.ToList()` runs before the filter. How many unwanted rows were hauled into memory?

   <details><summary>Answer</summary>

   $1000 - 7 = 993$ unwanted rows travelled to be discarded in C#. Filtering on the `IQueryable` first would have sent only the $7$ matches.

   </details>

3. <!-- q: exact id="cbefd50f" answer="1000000" -->
   $1000$ membership questions against a $1000$-name list, scanned linearly each time. Worst-case comparisons?

   <details><summary>Answer</summary>

   $1000 \times 1000 = 1000000$ comparisons — the $O(n \cdot m)$ scan. A `HashSet<T>` answers the same questions in about $1000$ average-constant lookups.

   </details>

4. <!-- q: open id="52255e81" -->
   A query is built, then the source list gains an item, then the query is enumerated. Predict whether the new item can appear in the result, and name the materialisation point that would have prevented the surprise.

   <details><summary>Answer</summary>

   Model answer: yes — deferred execution walks the source as it stands at enumeration time, so the added item is eligible (or the walk throws, if the collection forbids concurrent modification). Materialising with `.ToList()` at build time would have frozen the result set at the moment the query was built.

   </details>

## Practice — independent task
<!-- bite: 0b30c446-1a55-4ecb-b0a3-bf66b4abe3a1 -->

1. On `menu/`, build the available-under-$2000$ query *without* `.ToList()`, enumerate it twice with a counting predicate in the `Where`, and record the call total; then add `.ToList()` at the first enumeration and repeat the two reads. Compare against the $0$/$6$/$12$ trace.
2. Re-ask the paid-totals question over the six example orders with `Single` on a group you know has two members, and observe the throw; then swap to `First` semantics where the question actually asks for one.

**Done when** your counting run reproduces the build-$0$/first-walk/second-walk pattern on the menu data, the materialised variant pays $0$ on its second read, the paid pipeline still ranks Ada's $3900$ first, and you can point at the exact `.ToList()` placement that decides SQL-versus-memory on a database source.

## Your project so far
<!-- bite: 3277e79e-61a6-4d7a-8ca5-3d6a8cdd65d0 -->

```text
menu/
├── menu.csproj          ← LTS target; Nullable and ImplicitUsings on
├── Program.cs           ← dish list, sold-out set, LINQ questions, counting-predicate trace
└── Dish.cs              ← record Dish and readonly record struct Serving
```

Still $3$ files — the shapes changed handlers, not structure. The menu can now filter, order and total itself in one pipeline, and the deferred trap has been measured on its own data. Repeated shapes — cheapest, dearest, total, first available — are still copy-pasted per question, which is generics' cue.

## Tradeoffs, limits and extensions
<!-- bite: e9d9afa2-919d-4c7b-a04e-99738f646010 -->

LINQ trades iterator-and-closure allocation per operator for readability in one pipeline — irrelevant in ordinary application code, a legitimate ban inside a per-frame game loop, and never a reason to abandon it before a profiler objects. Deferred execution trades predictability of *when* for composability of *what*: the same laziness that lets queries stack cleanly is what re-runs on re-enumeration and sees mutated sources. `IQueryable` trades translatability for reach — only expression shapes the provider understands become SQL, and the `.ToList()` placement is the whole performance story. All counts here are modelled on six-item and thousand-row traces; the live timings are queued in "About this lesson".

## Before moving on
<!-- bite: 0c2920b0-569a-4cfc-a5ca-2fd7c9fe7041 -->

`menu/` filters, groups and totals itself, the deferred walk has been counted ($0$ at build, $6$ per enumeration, $12$ across two), and the one line that moves work between SQL and memory is identified. The pipeline still names concrete types everywhere — `decimal` sums, `Dish` filters — while the questions repeat: cheapest *of anything comparable*, total *of any numeric*, first *of any sequence*. Naming that "anything" once, with rules for what it must provide, is generics.

**Next:** [[languages/07-csharp/05-generics-and-constraints|05 — Generics and Constraints]]. Reified type arguments, the constraint table (`class`, `struct`, `new()`, `unmanaged`), generic maths with `INumber<T>`, and variance: `out` for producers, `in` for consumers.

## Related
<!-- bite: 7c8d224a-7735-46ce-a55d-5c3cef81925b -->

- [[languages/07-csharp/06-delegates-events-and-lambdas|delegates and lambdas]] — what LINQ is built on
- [[languages/07-csharp/08-memory-gc-and-spans|memory and GC]] — LINQ's cost
- [[programming-fundamentals/07-collections|collections]] · [[databases/index|databases]]

## About this lesson
<!-- bite: ea92a736-ccd3-4aa8-8318-dfec59886b97 -->

- **Not run yet:** no .NET SDK exists on the authoring machine (`which dotnet` found nothing; `dotnet --version` answered "command not found"; `~/.dotnet/sdk/*/dotnet`, `/usr/share/dotnet/dotnet` and `/opt/dotnet/dotnet` do not exist; nothing was installed), so the collection costs, the LINQ pipeline and the deferred trace above are what those programmes should do, modelled in `scripts/diagrams/csharp_course.py` (build $0$ predicate calls, first enumeration $6$ yielding $2, 4, 6$, second enumeration $12$ in all, materialised re-read $0$ new calls; paid groups Ada $3900$, Kemi $3000$, Bayo $2000$; $1000$-row table with $7$ matches hauls $993$ unwanted rows when materialised first) — asserted there before drawing, not observed .NET behaviour. A LIVE-style queue entry for this subject puts the counting-predicate trace first among this lesson's risks on the first real SDK run, ahead of any allocation timing.
- **Level:** Beginner → Intermediate. Part of [[languages/07-csharp/index|C#]]: the standard collections, and LINQ — the feature that most distinguishes C# from its neighbours. `[reference]` — from the .NET documentation, Aug 2026; the `IQueryable`/Entity Framework behaviour follows the ASP.NET Core batches' established wording and is not re-derived as run here.
- **Sources:** the .NET documentation (reference, Aug 2026).
