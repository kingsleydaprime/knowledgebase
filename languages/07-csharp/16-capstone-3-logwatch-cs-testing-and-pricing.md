---
id: 29afb29c-fae8-4691-93f7-a883e5b93037
---

# Capstone 3: Logwatch — Testing and Pricing

**Logwatch's closing pass tests the parser and the status switch with facts and theories whose expected counts are modelled in advance, then prices the report's building — concatenation against the builder — in modelled allocations, so the capstone ends proved in counts and honest about every count it could not observe.**

## Before you start
<!-- bite: c8319132-e909-4064-b32e-224c4e788b80 -->

You should have [[languages/07-csharp/15-capstone-2-logwatch-cs-fetch-and-reporting|15 — Capstone 2]]: `logwatch-cs/` fetching three summaries concurrently behind `ILogFetchHandler` and writing a $55$-character report atomically, beside the parse and aggregate of capstone 1.

After this lesson you will be able to:

1. Write xUnit facts over the fixture totals and a theory over the status switch, stating each case's expected verdict before any run.
2. Count fresh test-class instances against the one shared fixture, and reuse the hand-rolled clock double with its reads counted.
3. Count modelled allocations for the report both ways — concatenation against builder — and name the omission beside the count.
4. State honestly what modelled arms hit does and does not prove about coverage, and what would.

The test spellings below are labelled fragments and the allocation bars labelled modelled — no test run, benchmark or profiler touched this machine, for the same reason every lesson in this subject gives. The capstone's proof is its models, asserted in the diagram script and re-run to verify this lesson's fences.

## What testing and pricing the capstone are
<!-- bite: 5b6f4c46-2938-4354-8fdc-f480f3a03865 -->

Remember [[languages/07-csharp/12-testing-and-tooling|lesson 12]]'s `menu.Tests/` beside `menu/`: facts over the switches, a theory over the discount arms, a fake clock counting its reads — every verdict modelled, none observed. And remember [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]]'s priced receipt: $6$ modelled strings by concatenation against $0$ intermediate by builder, buffer growth named as the omission. The capstone's last pass gathers those two closings into one place. Testing logwatch means pinning its contract numbers — $7$ valid entries, $5465$ bytes, five ranked paths, four status classes plus the discard — as facts and theory rows written before any run exists. Pricing logwatch means running [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]]'s counting discipline over its own five-line report. Both halves end the same way `menu/`'s did: proved in a model, labelled as modelled, with the instrument that would observe them named and queued.

## Think of it like this
<!-- bite: 7382f062-9230-48ae-b919-c847002b1d23 -->

Think of an examiner and an accountant sharing one desk at the end of the market day. The examiner sets the gatekeeper known loads — a lorry of exactly this weight, a chalk line with exactly this gap — and checks the tally book against the weights he set, before any stranger's lorry is allowed through. The accountant, meanwhile, counts not the goods but the loose sheets of paper the drafting consumed: one fresh sheet per line backwards, against one pad reused to the end. Both dubious habits are exactly the point: the examiner's weights are chosen, and the accountant's sheets are paper, not the market's real costs.

**Where the analogy stops working.** An examiner's surprise weights test a system that exists; here the system has never run, so the "checks" are predictions written in the shape of tests, verified against a Python model of the same logic — the fence is the model, and the lesson says so. And the accountant's paper count omits the pad's own growth: a real builder's buffer doubles as it fills, a runtime detail this count deliberately leaves out and names.

## Where we stopped
<!-- bite: e5e30fc4-1639-401d-8113-d1ab82c3f93b -->

`logwatch-cs/` parses, aggregates, fetches and reports — and nothing has pinned any of it. The ranking's numbers ($5465$ bytes, `/menu` at $4652$) live only as console output a reader should see. This lesson adds `logwatch-cs.Tests/` beside the programme, gathering [[languages/07-csharp/12-testing-and-tooling|lesson 12]]'s fact/theory/fixture shapes and `FakeClock`, then makes the pricing pass over `Reporter.cs` with [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]]'s allocation discipline — the concatenation trace and the builder trace counted over the same five lines, the omission named both times.

## Terms used in this lesson
<!-- bite: 25b1a77a-b91f-4047-b982-6732395d207a -->

1. **Fact**: An xUnit test case with one chosen input and one asserted verdict, run once — the Ready-state fact of [[languages/07-csharp/12-testing-and-tooling|lesson 12]] is the shape. A fact over the fixture below asserts totals the model already computed.
2. **Theory**: An xUnit test method fed by rows of inputs, each row an independent case of the same assertion — the four-row discount theory of [[languages/07-csharp/12-testing-and-tooling|lesson 12]] is the shape, re-spent here on status classes.
3. **Fixture**: Shared setup created once for a test class, against which each test runs in a fresh test-class instance. One fixture, many instances: the counts are modelled in Step 1.
4. **Modelled arm**: A switch arm the model shows exercised by the written cases, counted by hand in the diagram script. Modelled arms hit is a statement about the cases as written — never a measured coverage percentage from a collector.

## Terms used in this lesson: the pricing words
<!-- bite: 666107d0-0cdb-4ac6-93dd-5ea26026d48f -->

5. **Intermediate string**: A string a building shape creates and discards on the way to its final text — every successive line in a concatenation loop. Intermediate strings are the modelled currency: $10$ of them against $0$ in this lesson's pair.
6. **Buffer growth**: A real `StringBuilder`'s habit of doubling its internal buffer when full, copying its contents — allocations this model deliberately omits, named beside the $0$ every time the count is quoted, exactly as [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]] named it.
7. **Extraction**: In this lesson, and only this, the re-verification of the lesson's fences by re-running the diagram script's models — the modelled traces checked against the numbers printed here. No C# was extracted, compiled or run to check them; without an SDK no such run can happen, and the About section states that in full.

## Step 1: facts over the fixture
<!-- bite: 8990db31-cd71-47c8-81dc-fcfd7768678a -->

Create `logwatch-cs.Tests/` beside `logwatch-cs/`, referencing it as `menu.Tests/` referenced `menu/`, and write the facts as labelled fragments — spellings with modelled verdicts:

```csharp
// LogwatchTests.cs — fragments: expected verdicts are the modelled counts
public class LogwatchTests
{
    [Fact]
    public void FixtureTotals()
    {
        var parsed = LogwatchFixture.ParseAll();
        Assert.Equal(7, parsed.ValidCount);
        Assert.Equal(1, parsed.SkippedCount);
        Assert.Equal(5465L, parsed.TotalBytes);
    }

    [Fact]
    public void RankedFirstPath()
    {
        var ranked = LogwatchFixture.Aggregate().ByPath;
        Assert.Equal("/menu", ranked.First().Key);
        Assert.Equal(4652L, ranked.First().Value.Bytes);
    }
}
```

## Step 1: what the facts pin
<!-- bite: 589f8861-0859-4b7d-b030-2766fcef75ba -->

**Done when** both facts stand as fragments with their modelled verdicts — $7$ valid, $1$ skipped, $5465$ bytes total, `/menu` first at $4652$ — and you can say which capstone-1 numbers each fact pins. No `dotnet test` verdict is claimed for either: the counts are asserted in the diagram model, and the fragment's job is the spelling a real run will judge.

## Step 1 continued: the status theory and its boundaries
<!-- bite: bac53738-3053-452b-88b2-0db925c33528 -->

Add the theory over capstone 1's switch, with the boundary facts beside it hitting the discard arm:

```csharp
// LogwatchTests.cs — continued
public class StatusClassTests
{
    [Theory]
    [InlineData(200, "2xx")]
    [InlineData(304, "3xx")]
    [InlineData(404, "4xx")]
    [InlineData(500, "5xx")]
    public void Classifies(int status, string expected)
        => Assert.Equal(expected, LogRules.StatusClass(status));

    [Fact] public void BelowFirstBandIsOther() => Assert.Equal("other", LogRules.StatusClass(199));
    [Fact] public void AtTopEndIsOther() => Assert.Equal("other", LogRules.StatusClass(600));
}
```

## Step 1 continued: arms and lifetimes
<!-- bite: 573b6c36-feb5-44ae-b486-4fbe43d39a3f -->

**Done when** the theory carries $4$ rows — one per relational arm — the two boundary facts pin the discard at $199$ and $600$, and you can count the modelled arms hit: $4$ theory arms plus the discard fact make $5$ arms exercised by the written cases. That count is a model of arms hit, in the [[languages/07-csharp/12-testing-and-tooling|lesson 12]] honesty shape: a coverage collector would report its own measured percentage on a real run, and no such percentage is quoted here. The lifetimes are the [[languages/07-csharp/12-testing-and-tooling|lesson 12]] counts spent again — a fresh test-class instance per test ($3$ modelled tests, $3$ instances) against the one shared fixture, and `FakeClock` from `TestDoubles` answering its fixed $12{:}30$ with reads counted $1$, then $2$.

## Seeing the allocation pairs
<!-- bite: 341a113d-bda6-4726-937c-350cd0d00d1f -->

The report priced both ways, drawn at modelled heights:

![Modelled allocation pairs for the logwatch report, counted in the diagram model and not measured: concatenation makes 10 intermediate strings for five report lines, StringBuilder makes 0 intermediate strings and one final string of 55 characters](images/cs-capstone-allocation.svg)

The picture carries its label in its title, as [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]]'s did: these bars are counts asserted in the model — objects a simplified Python trace creates — not bytes a profiler read, and not a `[MemoryDiagnoser]` result. The instrument is named in Step 2 and queued in the About.

## Step 2: the report the slow way, counted
<!-- bite: 4d32e222-a406-4f92-94bb-974e6d094607 -->

Price `Reporter.cs` by first writing its slow twin beside the builder — the `Receipts.LineByConcatenation` shape from [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]] spent on report lines:

```csharp
public static string ReportByConcatenation(string[] lines)
{
    var report = "";
    foreach (var line in lines)
        report += line + "\n";
    return report;
}
```

**Done when** both builders stand in `Reporter.cs`, both should return the same $55$-character report, and you can recite the modelled difference before the worked examples count it: $10$ intermediate strings against $0$, one final string either way — builder buffer growth being the runtime detail the model omits, named next to the count as always.

## Step 2 continued: the builder, and what the count omits
<!-- bite: d36c1fe0-8c5a-4508-ad8e-4d12be23d388 -->

The builder half stands already from capstone 2; this step's work is the honest sentence beside its count. Appends mutate the one builder in place: $0$ intermediate strings across all $5$ lines, then one `ToString()` makes the final $55$-character report.

**Done when** you can state the omission unprompted: a real builder grows its buffer by doubling, copying contents — real allocations the model sets to zero by definition. The modelled pair ($10$ against $0$, final strings $1$ against $1$) asserts the *shape* — how many objects each defined trace creates — and the `[MemoryDiagnoser]` run remains the instrument that would price the real bytes. Extraction for this lesson means exactly this much: the traces above re-verified by re-running the script models, never by running the C#.

## Worked example 1: concatenation, counted over five lines
<!-- bite: 3a10137b-ec3d-49cb-aed8-078f1127faaa -->

Building the report from its $5$ lines the concatenating way, one modelled creation per line of the trace:

1. **First line.** Piece `/menu 4652\n` is made: creations $0 + 1 = 1$. Report becomes that piece: creations $1 + 1 = 2$, length $11$.
2. **Second line.** Piece made: $2 + 1 = 3$. Report lengthens: $3 + 1 = 4$, length $11 + 11 = 22$.
3. **Third line.** Piece: $4 + 1 = 5$. Report: $5 + 1 = 6$, length $22 + 13 = 35$.
4. **Fourth line.** Piece: $6 + 1 = 7$. Report: $7 + 1 = 8$, length $35 + 11 = 46$.
5. **Fifth line.** Piece: $8 + 1 = 9$. Report: $9 + 1 = 10$, length $46 + 9 = 55$.

**Answer:** $10$ modelled creations for one report — $5$ pieces and $5$ successive reports, earlier ones discarded — at lengths $11$, $22$, $35$, $46$, $55$, asserted in the model.

## Worked example 2: the builder, counted
<!-- bite: ef835a49-2847-46cd-8e5a-e722a9e2d5d1 -->

The same five lines through the one builder:

1. **Start.** One builder exists. Intermediate strings so far: $0$.
2. **Appends.** Each line plus its newline goes into the buffer in place: intermediate strings stay $0$ after the first, second, third, fourth and fifth appends.
3. **Build.** `ToString()` makes the one final string — the $55$-character report, identical to the concatenation trace's output.

**Answer:** $0$ intermediate strings and $1$ final string, against $10$ — asserted in the model, with its omission named beside it: real buffer growth is a runtime detail this count deliberately leaves out, which is why the bars say modelled and a `[MemoryDiagnoser]` run stays the instrument for real bytes.

## Worked example 3: the theory's arms, and the honest count
<!-- bite: ad4686e9-8e33-4721-b830-2114a2e31dd9 -->

Walk the written cases over `StatusClass` one at a time:

| Case | Input | Arm taken | Modelled verdict |
|---|---|---|---|
| Theory row 1 | $200$ | $200$ band | `2xx` |
| Theory row 2 | $304$ | $300$ band | `3xx` |
| Theory row 3 | $404$ | $400$ band | `4xx` |
| Theory row 4 | $500$ | $500$ band | `5xx` |
| Boundary fact | $199$ | discard | `other` |
| Boundary fact | $600$ | discard | `other` |

**Answer:** the $4$ rows hit $4$ relational arms and the boundaries hit the discard — $5$ modelled arms of $5$, asserted in the model. What this does not prove: a line-coverage percentage. The model counts arms the written cases exercise; a collector on a real run would measure lines and branches actually executed, and until that run happens every coverage sentence about logwatch must say *modelled*.

## The C# in this lesson
<!-- bite: 49d25647-ab47-4411-88a4-ab5a7e9b9577 -->

1. **Facts pin contract numbers, theories pin arms**: $7$ valid and $5465$ bytes as facts, $4$ theory rows plus $2$ boundary facts over the status switch — fragments whose expected verdicts are the modelled counts, judged by a real `dotnet test` run that has not happened here.
2. **Lifetimes are counts, doubles are counters**: $3$ fresh test-class instances against $1$ fixture in the model, `FakeClock`'s fixed $12{:}30$ read $1$, then $2$ — the [[languages/07-csharp/12-testing-and-tooling|lesson 12]] shapes spent unchanged on the capstone.
3. **Allocations are the price, omission named**: concatenation creates $10$ modelled strings at lengths $11$ to $55$; the builder creates $0$ intermediate and $1$ final — buffer growth omitted by definition, `[MemoryDiagnoser]` queued as the measuring instrument.

## Common pitfalls and traps
<!-- bite: a16286a3-0aa8-42c8-870f-276238618733 -->

1. **Quoting modelled arms as measured coverage.** Five of five modelled arms says the written cases exercise every arm of one switch. It is not a coverlet percentage, and upgrading it in a report or an interview answer is the exact dishonesty this capstone labels against.
2. **Claiming the benchmark ran.** The $10$-against-$0$ bars count objects in a Python trace. No `[MemoryDiagnoser]` table, allocation byte count or timing exists in this vault; the instrument is named, queued, and unrun — as are `dotnet-counters` and `dotnet-trace` from [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]].
3. **Treating fragments as runs.** The test spellings above are what those programmes should do when compiled. A fragment with a modelled verdict is a prediction with good formatting; only a `dotnet test` exit code is an observation, and there is none here.
4. **Forgetting the buffer in the builder count.** Zero intermediate strings is the model's definition, not a claim that a real builder allocates nothing: its buffer doubles and copies. The omission is named beside the count in every lesson that quotes it, this one included — keep it named.

## Check your understanding
<!-- bite: 9ea6791b-c314-4dd3-8a2d-c36633bd003b -->

Try each one before you open the answer.

1. <!-- q: exact id="7498d6b0" answer="10" -->
   Concatenation makes $2$ modelled creations per report line over $5$ lines. The modelled total is `___`? Type the number.

   <details><summary>Answer</summary>

   $10$ — $2$ per item, counted one addition at a time up to $10$, at lengths $11$, $22$, $35$, $46$, $55$.

   </details>

2. <!-- q: gap id="b49b1b55" answers="other" -->
   The boundary fact at status $199$ lands in the discard arm. `StatusClass(199)` returns `___`.

   <details><summary>Answer</summary>

   `other` — below the $200$ band, so the discard arm decides; the $600$ fact confirms the same arm at the top end.

   </details>

3. <!-- q: mcq id="3078ff89" -->
   The theory rows plus boundary facts exercise $5$ of $5$ arms in the model. What may you honestly claim from that?

   - [ ] Logwatch has $100\%$ measured line coverage
   - [x] The written cases exercise every arm of the one switch — a modelled arms count, not a measured coverage percentage
   - [ ] The collector ran and reported no uncovered lines

   <details><summary>Answer</summary>

   The modelled claim only. No collector ran on this machine; $5$ of $5$ is the model counting arms the written cases hit, and a measured percentage awaits a real `dotnet test` with coverage collection.

   </details>

4. <!-- q: open id="b97381c6" -->
   A colleague writes "BenchmarkDotNet proved the builder allocates nothing" under this capstone's picture. Correct the claim in one or two sentences.

   <details><summary>Answer</summary>

   Model answer: nothing was benchmarked — the bars are modelled counts from the diagram script, with buffer growth omitted by definition and named beside the $0$. A `[MemoryDiagnoser]` run on a machine with the SDK is the instrument that could price real bytes; it has not run.

   </details>

5. <!-- q: exact id="bc76405d" answer="0" -->
   In the modelled builder trace over five lines, how many intermediate strings are created before the final `ToString()`?

   <details><summary>Answer</summary>

   $0$ — appends mutate the one builder; the single string created is the final report, length $55$.

   </details>

6. <!-- q: mcq id="6bcdca85" -->
   Three modelled tests run in one class with one shared fixture. How many fresh test-class instances does the model count?

   - [x] $3$ — a fresh instance per test, against the $1$ shared fixture
   - [ ] $1$ — the fixture serves every test
   - [ ] $0$ — instances are created only by failures

   <details><summary>Answer</summary>

   $3$ fresh instances against $1$ fixture — xUnit's per-test isolation shape, counted in the model exactly as [[languages/07-csharp/12-testing-and-tooling|lesson 12]] counted it.

   </details>

## Check your understanding: worked problems
<!-- bite: dd629614-f99a-46bd-b69f-2bafaa9cda0a -->

1. <!-- q: exact id="19d7dde3" answer="1000" -->
   One report costs $10$ modelled concatenation creations. Over $100$ reports in a day, the modelled creations total `___`? Type the number.

   <details><summary>Answer</summary>

   $1000$ — $10 \times 100 = 1000$, against $0 \times 100 = 0$ intermediate strings for the builder. The amplification is the argument.

   </details>

2. <!-- q: exact id="e43fb959" answer="55" -->
   The report's lines are $10$, $10$, $12$, $10$ and $8$ characters, one newline per line. The finished length is `___`? Type the number.

   <details><summary>Answer</summary>

   $55$ — text $10 + 10 = 20$, $20 + 12 = 32$, $32 + 10 = 42$, $42 + 8 = 50$, then $50 + 5 = 55$ with newlines.

   </details>

3. <!-- q: gap id="1948bbcf" answers="2xx" -->
   A theory row feeds status $200$ into `StatusClass`. The first relational arm matches and returns `___`.

   <details><summary>Answer</summary>

   `2xx` — $200 \le 200 < 300$; the remaining rows take `3xx` at $304$, `4xx` at $404$ and `5xx` at $500$.

   </details>

4. <!-- q: open id="f11267e8" -->
   A sixth report line `/extra 7` ($8$ characters with its newline) is appended. Predict both modelled intermediate-string counts — concatenation and builder — with the per-item rule stated.

   <details><summary>Answer</summary>

   Model answer: concatenation makes $2$ creations per item, so $6$ items cost $12$ modelled creations and the report lengthens to $55 + 9 = 64$ characters (the $8$-character line plus its newline). The builder appends in place, so intermediate strings stay $0$ and only the final `ToString()` creates a string. The final length moves; the creation rule does not.

   </details>

## Practice — independent task
<!-- bite: 70bd02f9-c649-4b36-9498-376f108e9ceb -->

1. Add one boundary fact of your choosing beside the status theory — a status just inside an arm's edge, such as $300$ or $299$ — and state its modelled verdict and arm before writing the assertion, in the predict-first habit this capstone runs on.
2. Price a third report shape on paper: `string.Join` over the five lines plus trailing newlines, deciding from the two worked traces whether its modelled intermediate count is concatenation's kind or the builder's — and why, naming the buffer-growth omission if you claim the builder's side.

**Done when** `logwatch-cs.Tests/` holds the facts and theory as fragments with modelled verdicts ($7$, $1$, $5465$, $4652$; $4$ rows, $2$ boundaries, $5$ modelled arms), `Reporter.cs` carries both builders with the $10$-against-$0$ counts and the omission named, and every sentence you write about the capstone says *modelled* or *fragment* — never *measured* or *ran*.

## Your project so far
<!-- bite: 5173b21f-5ea5-465d-8668-6619052874aa -->

```text
logwatch-cs/
├── logwatch-cs.csproj   ← the capstone project beside menu/, same project-file habits
├── access.log           ← the eight-line fixture: seven valid lines, one garbled
├── LogEntry.cs          ← readonly record struct LogEntry and the Span-slicing TryParseLine
├── Aggregator.cs        ← one-pass dictionaries by host and path, LINQ order deferred
├── Fetcher.cs           ← ILogFetchHandler, its counting fake, and the WhenAll gather
└── Reporter.cs          ← both report builders and the temp-then-move atomic write
logwatch-cs.Tests/
├── logwatch-cs.Tests.csproj  ← the test project beside logwatch-cs/, referencing it
└── LogwatchTests.cs          ← fixture facts, the status theory, and the boundary facts
menu/                    ← unchanged throughout: twelve files, the gathered-from spine
```

The capstone is complete as an assembly: parse, aggregate, fetch, report, test shapes and pricing gathered from `menu/`'s twelve files into a programme of its own — tested in modelled verdicts, priced in modelled counts, and honest on every line about which of those a real run has yet to observe.

## Tradeoffs, limits and extensions
<!-- bite: d3e41224-b075-4564-a149-33be3647dfa1 -->

The test fragments trade observed verdicts for modelled ones — the only currency this machine holds — and the trade is stated wherever a verdict is quoted: $7$ and $5465$ are model assertions over the fixture, $5$ modelled arms are a hand count over written cases, and both await a `dotnet test` on an SDK machine for observation. The pricing pass trades real bytes for modelled objects, omitting buffer growth by definition and naming the omission beside every count; the amplification ($10$ per report, $1000$ across $100$) is arithmetic over the model, not a heap measurement. Extensions deferred on the record: streaming the log with `IAsyncEnumerable` (the languages projects list's C# entry), a real handler behind `ILogFetchHandler` in an ASP.NET Core host, and the `[MemoryDiagnoser]` run that would replace every modelled bar in this lesson with measured bytes.

## Before moving on
<!-- bite: 47c247e9-9628-401e-9dc6-ea2edf11d026 -->

Logwatch is finished as a capstone: assembled independently from the spine's mechanisms, pinned by modelled tests, priced in modelled allocations — and C#'s beast phase is finished with it, bank and capstones both standing under the subject's unupgraded `[reference]` honesty.

**Next:** two ways onward, both named under Related. The [[languages/07-csharp/interview/index|C# interview bank]] turns this subject's models into spoken answers — value copies, deferred LINQ, the async shape, modelled-versus-measured honesty — and [[languages/projects|the languages projects list]] names the builds that would close the gap: an async pipeline with `IAsyncEnumerable`, a Unity game jam entry, and zero-allocation `Span<T>` parsing under a profiler. The capstone proved assembly in counts; the projects would prove it in runs.

## Related
<!-- bite: 7ea3a2f4-478d-458d-891f-0a097564f8fa -->
- [[languages/07-csharp/12-testing-and-tooling|testing and tooling]] — the shapes spent here
- [[languages/07-csharp/13-performance-and-the-runtime|performance and the runtime]] — the pricing discipline
- [[languages/07-csharp/interview/index|interview bank]] — the spoken form of these counts
- [[languages/projects|the languages projects list]] — the C# builds that close the gap

## About this lesson
<!-- bite: c5cdb413-cb47-4467-8d4d-06dc5694ca97 -->

- **Not run yet:** no .NET SDK exists on the authoring machine (`which dotnet` found nothing; `dotnet --version` answered "command not found"; `~/.dotnet/sdk/*/dotnet`, `/usr/share/dotnet/dotnet` and `/opt/dotnet/dotnet` do not exist; nothing was installed), so every programme above is what it should do when compiled and run, modelled in `scripts/diagrams/csharp_course.py` (fixture facts $7$ valid, $1$ skipped, $5465$ bytes, `/menu` first at $4652$; status theory $4$ rows over $4$ arms with boundary facts at $199$ and $600$ hitting the discard for $5$ modelled arms of $5$; fresh instances $3$ against fixture $1$; `FakeClock` fixed at $12{:}30$ counting $2$ reads; report concatenation creations $10$ at lengths $11$, $22$, $35$, $46$, $55$ against builder intermediate strings $0$ and one final string of length $55$; $100$ reports modelled as $1000$ creations against $0$) — asserted there before drawing, not observed .NET behaviour, and the picture is titled modelled, not measured. "Extraction" in this lesson means exactly one thing: the lesson fences' modelled traces re-verified by re-running those script models — no C# extraction, compilation or test run happened or could happen without an SDK, and no such run is claimed anywhere on this page. The xUnit spellings are labelled fragments with modelled verdicts; no `dotnet test` executed them, no coverage collector measured a percentage (modelled arms hit is a hand count over written cases, [[languages/07-csharp/12-testing-and-tooling|lesson 12]]'s honesty shape), and no BenchmarkDotNet or `[MemoryDiagnoser]` run priced a byte — buffer growth is the named omission beside the builder's $0$. The subject's honest note stands unupgraded: `[reference]`, no C# projects in this vault, performance reported-not-measured. A LIVE-style queue entry for this subject puts the four theory rows' verdicts, the fake clock's counter and the `[MemoryDiagnoser]` allocation pair (concatenation against `StringBuilder` against `string.Create`) first among this lesson's risks on the first real SDK run.
- **Level:** Advanced. Capstone 3 of 3 in [[languages/07-csharp/index|C#]]: testing and pricing close the independent assembly. `[reference]` — no C# projects in this vault.
- **Sources:** the .NET and xUnit documentation and the spine lessons of this subject ([[languages/07-csharp/12-testing-and-tooling|lesson 12]], [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]]), Aug–Dec 2026.