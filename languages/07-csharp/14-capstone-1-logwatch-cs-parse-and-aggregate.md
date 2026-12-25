---
id: 61f4dcf4-97cc-45aa-ad27-8b14e9088dbc
---

# Capstone 1: Logwatch — Parsing and Aggregating

**Logwatch is the capstone programme for this subject: a small typed command-line tool that reads a web access log, parses each line without copying it, aggregates the traffic in one pass, and writes a report — every mechanism gathered from the `menu/` spine and assembled independently, with the filling-in left to you.**

## Before you start
<!-- bite: 224514c6-de1e-4bc9-a0df-2910453b9161 -->

You should have `menu/` complete from [[languages/07-csharp/13-performance-and-the-runtime|13 — Performance and the Runtime]]: twelve files in `menu/` and three beside it, every count a modelled count awaiting a run, `[reference]` and unmeasured exactly as that lesson's honest note states.

After this lesson you will be able to:

1. Slice one log line by offsets — host, quoted request, status, bytes — and say which fields each slice covers.
2. Parse a line into a `readonly record struct` through a `TryParse` shape, and count valid against skipped lines over a fixture.
3. Aggregate parsed entries in one pass with a dictionary, then order the paths with LINQ and state the deferred-execution counts.
4. Classify status codes with a switch expression in the `OrderRules` style, including the discard arm.

This capstone gathers, it does not continue: `menu/` stays as it stands, and `logwatch-cs/` is a new programme whose files borrow named mechanisms from `MenuFiles`, `BillBuffer`, `OrderRules`, `Receipts` and `MenuErrors` — the borrowing is stated file by file so nothing is smuggled in unnamed.

## What logwatch is
<!-- bite: 6b5325f9-45d9-4c44-a7d5-a0fdf3073513 -->

Remember the closing sentence of [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]]: `menu/` complete as a teaching programme, with the capstone named as the next phase. A capstone is that promise kept — one larger programme, given by contract, assembled from everything taught so far rather than walked through step by step. But what does logwatch actually do? It reads a file of web access log lines in the common log format, turns each well-formed line into a typed entry, counts traffic by host and by path in a single pass, orders the paths by bytes served, and — in the next two capstone lessons — fetches summaries concurrently, writes its report atomically, tests itself, and prices its own allocations in modelled counts. This first capstone lesson builds the front half: the parse and the aggregate.

## Think of it like this
<!-- bite: 0c7fa982-b589-4c23-b22f-64f3974d8b41 -->

Think of a market gatekeeper with a tally book. Lorries roll past one by one, each with its load written on the side in chalk: who sent it, what it carries, whether it was let through, and how heavy it is. The gatekeeper does not photocopy the lorry — he reads the chalk where it stands — and he tallies as they pass: so many from each sender, so much weight of each kind of goods. At the end of the day the book holds the totals, and the heaviest goods can be listed first.

**Where the analogy stops working.** A tally book remembers counts a human wrote down, while the dictionary here holds pairs a programme updates by rule — and a garbled chalk line is not "skipped by judgement" but refused by a parser whose refusal rule you write in Step 1. The gatekeeper also never slices: the offset arithmetic that finds each field inside the line is the programme's own, counted below.

## Where we stopped
<!-- bite: 0ddd4511-0fd0-4c21-8789-3a9295fb0bd3 -->

`menu/` reads dish names from disk (`MenuFiles`), totals a bill through span views (`BillBuffer`), decides discounts by pattern (`OrderRules`), builds receipt lines with a builder (`Receipts`), and fails with typed exceptions (`MenuErrors`). Logwatch needs every one of those mechanisms at once, on text that arrives as lines rather than as bill entries. This lesson creates `logwatch-cs/` beside `menu/` and gathers the first three mechanisms into it: span slicing over lines, the typed `TryParse` refusal, and the one-pass dictionary aggregate finished with an ordered LINQ read.

## Terms used in this lesson
<!-- bite: b28a4e68-27cd-46da-a560-9bc16aad7b65 -->

1. **Common log format (CLF)**: The standard web access-log line shape. Each line names the host, two placeholder fields, a timestamp in brackets, the quoted request (`METHOD path protocol`), the status code and the bytes served. The first field and the last two are the ones this capstone reads.
2. **Capstone**: A larger build at the end of a subject that assembles everything taught into one programme, with a contract given and the filling-in left to the learner. A capstone proves independent assembly where the spine taught by guided steps.
3. **Slice**: A `Span<T>` or `ReadOnlySpan<T>` view named by start offset and length — or start and end — over an existing buffer. A slice aliases the buffer: changing the buffer shows through every view, as [[languages/07-csharp/08-memory-gc-and-spans|lesson 08]] traced.
4. **Offset**: The index position of a character inside a string or buffer, counted from $0$. Field boundaries in a log line are offsets, found by searching, then named as slices.

## Terms used in this lesson: the shapes
<!-- bite: 4db97bde-6444-4354-a00a-331d0933b01d -->

5. **One-pass aggregate**: A single walk over the entries that updates every running total as it goes, so no second enumeration is ever needed. The dictionary in Step 2 is one-pass: each entry lands once and updates its host and path counters together.
6. **Discard arm**: The `_` arm of a switch expression, matching whatever no earlier arm matched. In an open-ended classification like status codes it is not decoration — it is the arm that decides what an unlisted code means.
7. **Gathering**: Taking a mechanism from a spine file into the capstone programme — copied in shape, renamed where the new programme's words differ, and credited where it came from. Gathering is stated per file below; nothing arrives by inheritance or by reference to `menu/` at run time.

## Step 1: the fixture and the slices
<!-- bite: 80c2b06c-a67a-4e11-ba25-9e4c2c369591 -->

Create `logwatch-cs/` as a console programme in the shape [[languages/07-csharp/01-installing-and-setting-up-csharp|lesson 01]] scaffolded, copy the project-file habits (`Nullable` and implicit usings on), and put the eight-line fixture in `access.log`:

```text
127.0.0.1 - - [10/Oct/2024:13:55:36 +0000] "GET /menu HTTP/1.1" 200 2326
127.0.0.1 - - [10/Oct/2024:13:55:37 +0000] "GET /beans HTTP/1.1" 200 612
10.0.0.2 - - [10/Oct/2024:13:55:38 +0000] "POST /orders HTTP/1.1" 201 48
10.0.0.2 - - [10/Oct/2024:13:55:39 +0000] "GET /missing HTTP/1.1" 404 153
127.0.0.1 - - [10/Oct/2024:13:55:40 +0000] "GET /menu HTTP/1.1" 200 2326
192.168.1.5 - - [10/Oct/2024:13:55:41 +0000] "GET /salad HTTP/1.1" 304 0
10.0.0.2 - - [10/Oct/2024:13:55:42 +0000] "GET /menu HTTP/1.1" 500 0
garbage line without fields
```

The last line is deliberately garbled: a parser that cannot refuse it has no refusal rule at all. Read line $1$ by offsets before writing any C#: the host slice is offsets $0$ to $9$, the quoted request sits between the quote characters at offsets $43$ and $62$, and the status field begins at offset $64$ — Worked example 1 traces all three, asserted in the model.

## Step 1 continued: the entry and its refusal
<!-- bite: f90f518c-7c77-4ad1-af63-65ab88daee07 -->

Put the entry shape and its slice helpers in `LogEntry.cs` — a struct, because an entry is a small values-only record of five fields, in the `Serving` shape [[languages/07-csharp/03-classes-records-and-structs|lesson 03]] taught:

```csharp
public readonly record struct LogEntry(string Host, string Method, string Path, int Status, int Bytes);

public static class LogLineParser
{
    public static ReadOnlySpan<char> HostOf(ReadOnlySpan<char> line)
        => line[..line.IndexOf(' ')];

    public static (ReadOnlySpan<char> Request, ReadOnlySpan<char> Tail) SplitAtQuotes(ReadOnlySpan<char> line)
    {
        int open = line.IndexOf('"');
        int closeRel = line.Slice(open + 1).IndexOf('"');
        return (line.Slice(open + 1, closeRel), line.Slice(open + 1 + closeRel + 2));
    }
}
```

## Step 1 continued: assembling the entry
<!-- bite: 31ff4e2b-c653-4ff9-a52e-2ee1482c459c -->

Now the `TryParse` method itself, because a garbled line is an expected miss, in the shape [[languages/07-csharp/09-error-handling|lesson 09]] taught — guards first, entry last:

```csharp
public static bool TryParseLine(ReadOnlySpan<char> line, out LogEntry entry)
{
    entry = default;
    if (line.IndexOf(' ') < 0 || line.IndexOf('"') < 0) return false;
    var host = HostOf(line);
    var (request, tail) = SplitAtQuotes(line);
    if (request.IsEmpty || tail.IndexOf(' ') < 0) return false;
    if (!int.TryParse(tail[..tail.IndexOf(' ')], out int status)) return false;
    if (!int.TryParse(tail.Slice(tail.IndexOf(' ') + 1), out int bytes)) return false;
    int mSpace = request.IndexOf(' ');
    if (mSpace < 0) return false;
    var path = request.Slice(mSpace + 1);
    int pSpace = path.IndexOf(' ');
    if (pSpace < 0) return false;
    entry = new(host.ToString(), request[..mSpace].ToString(), path[..pSpace].ToString(), status, bytes);
    return true;
}
```

## Step 1 continued: the refusal, read
<!-- bite: 73963b1e-f1e4-4e91-b53f-ae51571296c7 -->

**Done when** `LogEntry.cs` holds both shapes, the parser should accept $7$ of the fixture's $8$ lines and refuse the garbled one with `false` rather than an exception, and you can point at each slice and name its offsets on line $1$. The three `ToString()` calls are the honest seam: slicing is free, handing strings to the entry is not — the same boundary `MenuFiles` crossed when it joined its receipt line.

## Seeing the pipeline
<!-- bite: d4d7b1ba-1a76-4e3b-ab05-4874445f1bc3 -->

The whole front half of the capstone in one flow, with the fixture's modelled counts on the nodes:

![The logwatch pipeline traced: eight log lines enter the parser and seven valid entries come out while one malformed line is skipped, the one pass aggregate totals 5465 bytes with /menu leading at 4652 across five paths, and the report reaches its file by an atomic move overwrite](images/cs-capstone-pipeline.svg)

Read it left to right: lines in, slices over each line, one aggregate walk, paths ordered by size. The last node is next capstone's work and is drawn here only so the pipeline's destination is visible from the start.

## Step 2: one pass, two dictionaries
<!-- bite: b4f84ca4-563c-4ee5-ae18-e2cb164bade3 -->

Aggregate in `Aggregator.cs` — one walk, two dictionaries updated in place, the `BillBuffer` view habit applied to entries:

```csharp
public static class Aggregator
{
    public static (Dictionary<string, (int Count, long Bytes)> ByHost,
                   Dictionary<string, (int Count, long Bytes)> ByPath,
                   int Skipped) Aggregate(IEnumerable<LogEntry> entries)
    {
        var byHost = new Dictionary<string, (int Count, long Bytes)>();
        var byPath = new Dictionary<string, (int Count, long Bytes)>();
        int skipped = 0;
        foreach (var entry in entries)
            { Add(byHost, entry.Host, entry.Bytes); Add(byPath, entry.Path, entry.Bytes); }
        return (byHost, byPath, skipped);
    }

    private static void Add(Dictionary<string, (int Count, long Bytes)> table, string key, int bytes)
        => table[key] = table.TryGetValue(key, out var pair)
            ? (pair.Count + 1, pair.Bytes + bytes) : (1, bytes);
}
```

## Step 2: reading the totals
<!-- bite: 7ba79629-3daf-43c7-a269-9f1f14b386c9 -->

**Done when** the aggregate over the fixture should hold $3$ hosts — `127.0.0.1` with $3$ requests and $5264$ bytes, `10.0.0.2` with $3$ and $201$, `192.168.1.5` with $1$ and $0$ — and $5$ paths with `/menu` leading at $3$ requests and $4652$ bytes. The skipped count is wired through the parse loop that feeds this method; where it lands is your filling-in, its modelled value is $1$.

## Step 2 continued: ordering the paths
<!-- bite: 70d23621-96ff-4276-bdd4-30ab9a123323 -->

Order the path table by bytes descending with LINQ, in the deferred shape [[languages/07-csharp/04-collections-and-linq|lesson 04]] taught — building the query runs nothing, each enumeration walks it:

```csharp
var ranked = byPath.OrderByDescending(kv => kv.Value.Bytes).ToList();
foreach (var (path, (count, bytes)) in ranked)
    Console.WriteLine($"{path}: {count} requests, {bytes} bytes");
```

**Done when** the programme should print `/menu` first at $4652$ bytes, then `/beans` at $612$, `/missing` at $153$, `/orders` at $48$ and `/salad` at $0$, and you can state the deferred counts: the key selector has run $0$ times when the query is built, $5$ times after the first enumeration over the $5$ paths, and $10$ times after a second — the lesson $04$ trace with $5$ entries in place of $6$ numbers.

## Worked example 1: line 1 by offsets
<!-- bite: faf7236d-4f6f-4788-840a-f1246094c54a -->

Parsing `127.0.0.1 - - [10/Oct/2024:13:55:36 +0000] "GET /menu HTTP/1.1" 200 2326`, whose length is $72$ characters, one search at a time:

| Step | Search | Offset found | Slice named |
|---|---|---|---|
| Host | first space | $9$ | offsets $0$ to $9$: `127.0.0.1` |
| Request open | first `"` | $43$ | — |
| Request close | next `"` after $44$ | $62$ | offsets $44$ to $62$: `GET /menu HTTP/1.1` |
| Status | after close quote and one space | $64$ | offsets $64$ onward: `200 2326` |

**Answer:** host at $(0, 9)$, request content between $43$ and $62$, status field beginning at $64$, bytes field `2326` — asserted in the model. Line $4$ shifts every later offset because `/missing` is three characters longer than `/menu`: quotes at $42$ and $64$, status at $66$, length $73$.

## Worked example 2: the aggregate totals
<!-- bite: e224343e-9a66-4169-8e2e-88eaf37460c3 -->

The seven valid entries, added into the dictionaries one at a time:

1. **Hosts.** `127.0.0.1` gathers $2326$, then $2326 + 612 = 2938$, then $2938 + 2326 = 5264$ bytes across $3$ requests. `10.0.0.2` gathers $48$, then $48 + 153 = 201$, then $201 + 0 = 201$ across $3$. `192.168.1.5` holds $1$ request at $0$ bytes.
2. **Paths.** `/menu` gathers $2326 + 2326 + 0 = 4652$ across $3$ hits. The rest are single hits: `/beans` $612$, `/missing` $153$, `/orders` $48$, `/salad` $0$.
3. **The day's total.** $5264 + 201 = 5465$, then $5465 + 0 = 5465$ bytes in all, over $7$ valid lines with $1$ skipped.

**Answer:** $5465$ bytes total, host leaders $5264$ and $201$, path leader `/menu` at $4652$ — asserted in the model, one addition per line.

## Worked example 3: status classes
<!-- bite: 38524e28-f188-4c8f-b906-7130c7fcbc80 -->

Classify each valid entry's status with a switch expression in the `OrderRules` style — relational arms in order, discard last:

```csharp
public static string StatusClass(int status) => status switch
{
    >= 200 and < 300 => "2xx",
    >= 300 and < 400 => "3xx",
    >= 400 and < 500 => "4xx",
    >= 500 and < 600 => "5xx",
    _ => "other"
};
```

The seven statuses $200$, $200$, $201$, $404$, $200$, $304$, $500$ fall as $4$ in `2xx`, $1$ in `3xx`, $1$ in `4xx` and $1$ in `5xx`. The discard arm is not dead code awaiting a code: $199$ and $600$ both land in `other`, which is the model's boundary check — a status below the first arm or at the top arm's excluded end has nowhere else to go, and the discard says so plainly.

**Answer:** classes $4$--$1$--$1$--$1$ over the fixture, discards at $199$ and $600$ — asserted in the model.

## The C# in this lesson
<!-- bite: e203f638-aa56-45cc-af28-64d960f5f1ad -->

1. **Slices find fields without copying**: host, request and tail are views named by offsets ($0$ to $9$, quotes at $43$ and $62$, status at $64$ on line $1$), the `BillBuffer` view habit spent on text instead of bills.
2. **Entries are values, refusals are booleans**: a `readonly record struct` carries the five fields, and `TryParseLine` returns `false` for the garbled line — an expected miss reported in the `TryX` shape, never thrown.
3. **One pass aggregates, LINQ orders**: a single dictionary walk totals $5465$ bytes over $7$ entries, then a deferred `OrderByDescending` ranks $5$ paths (`/menu` $4652$ first) with key-selector calls counted $0$, $5$, $10$.

## Common pitfalls and traps
<!-- bite: ebffb1f8-cd7c-4600-8e18-f53fa83daf39 -->

1. **Splitting the line first.** `line.Split(' ')` allocates every token to save four offset searches. The slice-first parse above crosses into strings only at the entry boundary, where three fields become strings by design — the allocation lesson $13$ priced, applied before it is counted.
2. **Throwing on the garbled line.** A malformed log line is data, not a failure of the programme. `TryParseLine` returning `false` keeps the expected miss on the cheap path; a typed exception here would be control flow by exception, the cost lesson $09$ named.
3. **Enumerating the ranking twice without noticing.** The deferred query re-runs its key selector per enumeration — $5$ calls, then $10$. Materialise once with `ToList()` at the boundary, as the fragment does, or pay the walk again in silence.
4. **Forgetting the discard arm.** Without `_ => "other"`, a status of $199$ or $600$ has no arm and the switch expression refuses to compile — which is the compiler doing exhaustiveness work you should thank, not silence by widening an arm.

## Check your understanding
<!-- bite: c0192aa9-f521-42b7-8df3-c43515682060 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c6a47b0c" -->
   On fixture line $1$, the status field begins at offset $64$. What two searches put it there?

   - [ ] Splitting the whole line on spaces extracts it as the eighth token
   - [x] Finding the closing quote at offset $62$, then stepping past the quote and one space to $64$
   - [ ] Counting $72$ characters back from the end of the line

   <details><summary>Answer</summary>

   The closing-quote search. Line $1$ is $72$ characters long with quotes at $43$ and $62$; the tail slice starts at $62 + 2 = 64$, where `200 2326` stands.

   </details>

2. <!-- q: exact id="b76a42a0" answer="1" -->
   The parser refuses the fixture's last line without throwing. Over $8$ lines, how many lines are skipped in the model?

   <details><summary>Answer</summary>

   $1$ — $7$ valid entries and $1$ skipped, the `false` return of `TryParseLine` standing in for any exception.

   </details>

3. <!-- q: gap id="80f40c4c" answers="other" -->
   A status of $600$ matches no relational arm of `StatusClass`. It lands in the discard arm, which returns `___`.

   <details><summary>Answer</summary>

   `other` — the same arm takes $199$ below the first band; the discard is the classification for everything unlisted.

   </details>

4. <!-- q: open id="0bde5115" -->
   Why is `LogEntry` a struct here rather than a class? Answer in terms of copying, lifetime and equality.

   <details><summary>Answer</summary>

   Model answer: an entry is five fields of values with no identity beyond them, so copying is cheap and correct (`Serving`'s lesson), there is no heap object per line to reclaim, and two entries with equal fields are interchangeable — record-struct equality over values, where a class would compare by reference and invite shared mutation the aggregate never wants.

   </details>

5. <!-- q: mcq id="70531cac" -->
   The ranked query is built but not yet enumerated. How many times has its key selector run?

   - [x] $0$ times — LINQ is deferred until enumeration
   - [ ] $5$ times, once per path
   - [ ] $1$ time, for the first path only

   <details><summary>Answer</summary>

   $0$. Building runs nothing; the first enumeration runs the selector $5$ times over the $5$ paths, a second enumeration brings the modelled total to $10$.

   </details>

6. <!-- q: exact id="bfc62df3" answer="5465" -->
   The fixture's seven valid entries serve $2326$, $612$, $48$, $153$, $2326$, $0$ and $0$ bytes. Their modelled total is `___`? Type the number.

   <details><summary>Answer</summary>

   $5465$ — $2326 + 612 = 2938$, $2938 + 48 = 2986$, $2986 + 153 = 3139$, $3139 + 2326 = 5465$, then two zeros change nothing.

   </details>

## Check your understanding: worked problems
<!-- bite: 67c7f9bc-8774-41dd-b980-dd04ca3ed85c -->

1. <!-- q: exact id="2b259659" answer="5264" -->
   Host `127.0.0.1` appears on lines $1$, $2$ and $5$ with byte counts $2326$, $612$ and $2326$. Its modelled byte total is `___`? Type the number.

   <details><summary>Answer</summary>

   $5264$ — $2326 + 612 = 2938$, then $2938 + 2326 = 5264$.

   </details>

2. <!-- q: exact id="dee0a918" answer="4652" -->
   Path `/menu` is hit three times serving $2326$, $2326$ and $0$ bytes. Its modelled byte total is `___`? Type the number.

   <details><summary>Answer</summary>

   $4652$ — $2326 + 2326 = 4652$, then $4652 + 0 = 4652$.

   </details>

3. <!-- q: gap id="b3d6dab9" answers="4xx" -->
   `StatusClass` is called with $418$. The first matching arm is the $400$ band, which returns `___`.

   <details><summary>Answer</summary>

   `4xx` — $400 \le 418 < 500$, so the third relational arm matches before the discard is considered.

   </details>

4. <!-- q: open id="afa974f5" -->
   A ninth fixture line arrives: `10.0.0.2 - - [10/Oct/2024:13:55:43 +0000] "GET /beans HTTP/1.1" 200 612`. Predict, before running anything: the valid count, the new `/beans` byte total, and the day's total bytes.

   <details><summary>Answer</summary>

   Model answer: valid lines rise to $8$ with skipped still $1$; `/beans` doubles its single hit, $612 + 612 = 1224$; the day's total becomes $5465 + 612 = 6077$. The ranking's second place is unchanged in kind — `/beans` at $1224$ still trails `/menu` at $4652$.

   </details>

## Practice — independent task
<!-- bite: 30f7a883-7dcd-4a51-9566-5f2445baca64 -->

1. Extend the fixture on paper with the ninth line from the check above, then state the new host total for `10.0.0.2` and whether `/beans` overtakes any ranked path — predicting counts first, as the capstone contract requires.
2. Write the parse loop that feeds `Aggregator.Aggregate`: read lines from disk in the `MenuFiles` shape, call `TryParseLine` on each, collect entries, and count the skipped — deciding yourself where the `skipped` value the aggregate returns is incremented, since the contract fixes the value ($1$ on this fixture) but not the line that produces it.

**Done when** `logwatch-cs/` holds `LogEntry.cs` and `Aggregator.cs`, the programme should aggregate $7$ valid entries totalling $5465$ bytes with $1$ skipped, the ranking prints `/menu` $4652$ first and `/salad` $0$ last, and every number you quoted came from tracing the fixture by hand before the code agreed with it.

## Your project so far
<!-- bite: e506d323-c5cf-4f92-8c10-276b09d6b680 -->

```text
logwatch-cs/
├── logwatch-cs.csproj   ← the capstone project beside menu/, same project-file habits
├── access.log           ← the eight-line fixture: seven valid lines, one garbled
├── LogEntry.cs          ← readonly record struct LogEntry and the Span-slicing TryParseLine
└── Aggregator.cs        ← one-pass dictionaries by host and path, LINQ order deferred
menu/                    ← unchanged: twelve files, the spine this programme gathers from
```

The gathering, stated plainly: slices from `BillBuffer`'s view habit ([[languages/07-csharp/08-memory-gc-and-spans|lesson 08]]), the entry shape from `Dish.cs`'s `Serving` ([[languages/07-csharp/03-classes-records-and-structs|lesson 03]]), the refusal shape from `MenuErrors`' `TryX` ([[languages/07-csharp/09-error-handling|lesson 09]]), the switch arms from `OrderRules` ([[languages/07-csharp/10-pattern-matching-and-modern-csharp|lesson 10]]), the file reading from `MenuFiles` ([[languages/07-csharp/11-the-standard-library-and-ecosystem|lesson 11]]). Nothing in `menu/` was edited to make room; `logwatch-cs/` is a new programme that owes its mechanisms to named files.

## Tradeoffs, limits and extensions
<!-- bite: b9358fe9-9cdc-4eb6-b941-aab99d2596ea -->

The parse chooses slices over splitting and pays three `ToString()` calls at the entry boundary — the modelled trade, stated rather than measured, since no SDK on the authoring machine ran this code: every count here ($7$ valid, $1$ skipped, $5465$ bytes, offsets $9$, $43$, $62$, $64$) is asserted in the diagram model, and the C# fragments are what the programme should do. The one-pass aggregate spends two dictionaries to avoid a second walk — memory for enumeration, the standard exchange — and the deferred ranking re-walks its $5$ keys per enumeration unless materialised, which the fragment does with `ToList()`. Extensions deferred on the record: a streaming `IAsyncEnumerable` reader over large files, timestamp parsing beyond skipping the bracketed field, and virtual-host fields — each a later lesson's contract, none needed to prove this assembly.

## Before moving on
<!-- bite: 9cf75010-765f-4bdc-b861-d005c265388f -->

Logwatch parses and aggregates: $8$ lines in, $7$ typed entries counted, $5465$ bytes ranked. Parsing is only the front half — the report those totals belong in does not exist yet, and neither does any fetching beyond the log file itself.

**Next:** [[languages/07-csharp/15-capstone-2-logwatch-cs-fetch-and-reporting|15 — Capstone 2: Fetching and Reporting]]. Fetching three summaries concurrently through an injected handler and writing the report atomically need the aggregate you now hold, and the atomic write needs `MenuFiles`' file habits carried one step further than the spine took them.

## Related
<!-- bite: 05321da6-ad3b-4ee9-bd94-aaf3b0cfb689 -->
- [[languages/07-csharp/08-memory-gc-and-spans|memory, GC and spans]] — the slice discipline spent here
- [[languages/07-csharp/04-collections-and-linq|collections and LINQ]] — the deferred ranking
- [[languages/07-csharp/10-pattern-matching-and-modern-csharp|pattern matching]] — the status switch
- [[languages/07-csharp/13-performance-and-the-runtime|performance and the runtime]] — the modelled-count honesty this capstone inherits

## About this lesson
<!-- bite: ddd1efc6-5c35-4eab-98d0-516db86a0dec -->

- **Not run yet:** no .NET SDK exists on the authoring machine (`which dotnet` found nothing; `dotnet --version` answered "command not found"; `~/.dotnet/sdk/*/dotnet`, `/usr/share/dotnet/dotnet` and `/opt/dotnet/dotnet` do not exist; nothing was installed), so every programme above is what it should do when compiled, modelled in `scripts/diagrams/csharp_course.py` (line $1$ host slice $(0, 9)$, quotes at $43$ and $62$, status at $64$; line $4$ length $73$ with status at $66$; $7$ valid and $1$ skipped; total bytes $5465$; hosts $3$ at $5264$, $3$ at $201$, $1$ at $0$; paths ranked `/menu` $4652$, `/beans` $612$, `/missing` $153$, `/orders` $48$, `/salad` $0$; LINQ key-selector calls $0$, then $5$, then $10$; status classes $4$--$1$--$1$--$1$ with discards at $199$ and $600$) — asserted there before drawing, not observed .NET behaviour, and the picture is labelled modelled, not measured. The `ReadOnlySpan<char>` spellings, the `TryParseLine` fragment and the aggregate interfaces are written-not-run compositions of spine shapes from [[languages/07-csharp/03-classes-records-and-structs|lesson 03]], [[languages/07-csharp/08-memory-gc-and-spans|lesson 08]], [[languages/07-csharp/09-error-handling|lesson 09]], [[languages/07-csharp/10-pattern-matching-and-modern-csharp|lesson 10]] and [[languages/07-csharp/11-the-standard-library-and-ecosystem|lesson 11]], labelled as such on the page: no line was sliced by the runtime, no dictionary aggregated by a compiled programme, and no output observed. A LIVE-style queue entry for this subject puts the slice offsets and the $5465$ total first among this lesson's risks on the first real SDK run.
- **Level:** Advanced. Capstone 1 of 3 in [[languages/07-csharp/index|C#]]: the independent assembly begins — parse and aggregate gathered from the `menu/` spine. `[reference]` — no C# projects in this vault.
- **Sources:** the .NET documentation and the spine lessons of this subject ([[languages/07-csharp/03-classes-records-and-structs|lesson 03]], [[languages/07-csharp/04-collections-and-linq|lesson 04]], [[languages/07-csharp/08-memory-gc-and-spans|lesson 08]], [[languages/07-csharp/09-error-handling|lesson 09]], [[languages/07-csharp/10-pattern-matching-and-modern-csharp|lesson 10]], [[languages/07-csharp/11-the-standard-library-and-ecosystem|lesson 11]]), Aug–Dec 2026.
