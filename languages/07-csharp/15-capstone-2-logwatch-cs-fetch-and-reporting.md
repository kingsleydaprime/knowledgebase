---
id: 5c2c1300-56a0-4481-bd02-14e82cf73c51
---

# Capstone 2: Logwatch — Fetching and Reporting

**Logwatch's second half fetches three summaries concurrently through a handler you inject rather than a network you call, gathers their results in request order, and writes its report by writing a neighbour file and moving it over the destination in one step — so a reader never sees half a report.**

## Before you start
<!-- bite: 5934cd9f-0f38-40f7-a52f-5f348904bc71 -->

You should have [[languages/07-csharp/14-capstone-1-logwatch-cs-parse-and-aggregate|14 — Capstone 1]]: `logwatch-cs/` holding `LogEntry.cs` and `Aggregator.cs`, seven valid entries totalling $5465$ bytes over the eight-line fixture, one line skipped.

After this lesson you will be able to:

1. Run three fetches concurrently behind an injected handler abstraction and state the modelled cost against sequential fetching.
2. Gather concurrent results with `Task.WhenAll` and explain why the result order is the request order, however the fetches finish.
3. Build the five-line report with the `Receipts` builder shape and state its length in characters.
4. Write that report atomically — temp file in the same folder, then a move overwrite — and name the crash points where the old file survives.

Fetching here is a shape with a stand-in: the handler is injected and faked, in the `TestDoubles` habit, so no network call is made or claimed anywhere in this lesson. The capstone stays base-only, as `menu/` did.

## What fetching and reporting are
<!-- bite: e007e2fb-e18e-499d-8aa3-9f06e869067b -->

Remember the gatekeeper's tally book from capstone 1: seven entries counted, paths ranked, `/menu` leading at $4652$ bytes. But a tally of the log file alone misses half the programme — the summaries of neighbouring services that the report carries beside its own counts. Fetching those summaries means waiting on work outside this process, and waiting three times over is where async earns its place: started together, the three waits overlap; started one after another, every wait is paid in full. Reporting is the other half: the built text must reach its file without a crash ever leaving an empty or half-written report behind. This lesson teaches both halves as shapes — the concurrent fetch through an injected handler, and the atomic write through a same-folder temp file and a move.

## Think of it like this
<!-- bite: bcfb3aa2-4fa2-43d8-9306-f9d3a6b60da8 -->

Think of three errands sent out at once instead of one after another. Three runners leave the gate together; the fastest — the salad errand, a short walk — is back long before the others, but the notice pinned to the board lists the errands in the order they were sent, not the order the runners returned. And think of the day's notice itself: it is drafted on scrap paper first, and only when the drafting is finished does the gatekeeper pin the scrap over yesterday's notice in one motion. Nobody ever reads half a notice, because the pinning is one act.

**Where the analogy stops working.** Runners are people; fetches are state machines that suspend at an await and hand the thread back, as [[languages/07-csharp/07-async-await-and-tasks|lesson 07]] traced — the "returning early" is a saved state on a heap, not a person drinking water. And the pinning motion is a filesystem rename: one step on the same folder, a copy-and-delete across folders, which is why the temp file must live beside its destination.

## Where we stopped
<!-- bite: 6904fa05-2f9a-4460-b66f-880726916d9b -->

`logwatch-cs/` parses and aggregates; its ranked paths exist only on the console, and nothing has been fetched from anywhere. The `MenuReport` shape from [[languages/07-csharp/07-async-await-and-tasks|lesson 07]] — fetchers started together, results assembled in given order — is the gathering source for the fetch half, and `MenuFiles`' receipt-line habit, carried one step further with `Receipts`' builder, is the source for the report half. This lesson adds `Fetcher.cs` and `Reporter.cs`: three concurrent fetches through an injected handler, five report lines built by a builder, one atomic move.

## Terms used in this lesson
<!-- bite: 3e9badc7-db69-4f26-9963-b2fc4abbb01c -->

1. **Handler abstraction**: An interface — here `ILogFetchHandler` with one `FetchAsync` method — standing where real transport would sit. Logwatch calls the abstraction; a fake in a test, or a real client in production, answers it. Nothing in the capstone names a network type.
2. **Bounded fetch**: A fixed, named set of concurrent operations — here exactly three fetches, started together and gathered by one `Task.WhenAll`. The bound is the count: no loop spawns work without limit, and the gather knows when it is done.
3. **Atomic replace**: Writing the new contents to a temp file in the same folder as the destination, then moving it over the destination in a single overwrite step. Readers see the old file or the new one, never part of either.

## Terms used in this lesson: the waiting rules
<!-- bite: 4c9d16d1-0704-400c-93d7-d5e13c4eb2cb -->

4. **Cancellation token**: A cooperative stop signal passed into the fetches. The token does not interrupt running work; each fetch checks it and stops at its next opportunity, surfacing `OperationCanceledException` when it does — the [[languages/07-csharp/07-async-await-and-tasks|lesson 07]] rule, spent here unchanged.
5. **`ConfigureAwait`**: The await option that chooses whether the continuation resumes on the captured context or on a thread-pool thread. Its rule is a host rule, stated as reference from [[languages/07-csharp/07-async-await-and-tasks|lesson 07]]: libraries default to `ConfigureAwait(false)`; this console programme has no synchronisation context to capture, so the choice is inert here and labelled as such, never observed.
6. **Temp file**: A scratch file on the same filesystem as its destination, written in full before the move. Same-folder is the load-bearing word: a move across filesystems is copy-then-delete, which is two steps and not atomic.

## Step 1: the handler and its fake
<!-- bite: 1abfa29e-055f-41a2-91f1-8b48be876283 -->

Create `Fetcher.cs` with the abstraction and its counting fake — the `TestDoubles` habit from [[languages/07-csharp/12-testing-and-tooling|lesson 12]]. The fake answers fixed payloads and counts its calls:

```csharp
public interface ILogFetchHandler
{
    Task<string> FetchAsync(string name, CancellationToken token);
}

// Fetcher.cs — the stand-in this lesson runs against, labelled fake on the page
public sealed class FakeFetchHandler : ILogFetchHandler
{
    public int Calls { get; private set; }

    public Task<string> FetchAsync(string name, CancellationToken token)
    {
        token.ThrowIfCancellationRequested();
        Calls++;
        return Task.FromResult(name switch {
            "menu" => "3 paths, 4652 bytes for /menu",
            "beans" => "1 path, 612 bytes",
            "salad" => "1 path, 0 bytes",
            _ => throw new InvalidOperationException($"unknown fetch '{name}'") });
    }
}
```

## Step 1: the seam, stated
<!-- bite: 7af1e111-ab5c-43b4-ab65-3db1bf8838d5 -->

**Done when** the abstraction and the fake stand in `Fetcher.cs`, the fake should answer its three payloads verbatim, and `Calls` should read $3$ after three fetches. A real handler would sit behind the same interface carrying a reused client; that spelling is deliberately absent — `menu/` stayed base-only and this capstone keeps the promise, so no HTTP type is named, run or claimed.

## Step 1 continued: three waits, overlapped
<!-- bite: dbf4b7da-1ec9-4a3b-b9b0-96f6d068924d -->

Fetch concurrently in the `MenuReport` shape — start all three, then gather once:

```csharp
public static class Fetcher
{
    public static async Task<string[]> FetchSummariesAsync(
        ILogFetchHandler handler, CancellationToken token = default)
    {
        var names = new[] { "menu", "beans", "salad" };
        var tasks = new Task<string>[names.Length];
        for (int i = 0; i < names.Length; i++)
            tasks[i] = handler.FetchAsync(names[i], token);
        return await Task.WhenAll(tasks);
    }
}
```

**Done when** the three fetches are started before any await gathers them, the result array should hold the menu payload first, beans second and salad third — the request order — and you can state the modelled units: sequential fetching pays $1 + 1 + 1 = 3$ units, concurrent fetching pays $\max(1, 1, 1) = 1$, the [[languages/07-csharp/07-async-await-and-tasks|lesson 07]] trace with three fetchers in place of two.

## Seeing the fetch
<!-- bite: c197bdcb-74f6-44c9-8244-6d2e1e1076be -->

The modelled fetch flow with its span discipline beside it:

![Fetching through the injected handler and slicing without copying: three fetches start together through one handler abstraction, the await suspends and resumes at the saved state, results return in request order however they finish, and each line is read by Span slices that alias the one buffer](images/cs-capstone-fetch-span.svg)

Two lessons meet in this picture: the async suspend-and-resume of [[languages/07-csharp/07-async-await-and-tasks|lesson 07]] along the top path, and [[languages/07-csharp/08-memory-gc-and-spans|lesson 08]]'s rule underneath — slices alias one buffer and never cross an await, which is why the handler returns finished strings and the slicing stays synchronous in the parser.

## Step 2: building the report lines
<!-- bite: a6588402-ee54-4bb6-9c37-3252fef0b422 -->

Build the report in `Reporter.cs` with the `Receipts` builder shape from [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]] — one builder appends each ranked line, one final string comes out. Over capstone 1's ranking the five lines are `/menu 4652`, `/beans 612`, `/missing 153`, `/orders 48` and `/salad 0`:

```csharp
public static class Reporter
{
    public static string BuildReport(IReadOnlyList<KeyValuePair<string, (int Count, long Bytes)>> ranked)
    {
        var builder = new StringBuilder();
        foreach (var (path, (_, bytes)) in ranked)
            builder.Append(path).Append(' ').Append(bytes).Append('\n');
        return builder.ToString();
    }
}
```

**Done when** `BuildReport` should return the five lines each ending in a newline — $50$ characters of line text plus $5$ newlines, $55$ characters in all, Worked example 2 below. What that shape costs in allocations against concatenation is capstone 3's pricing pass; here the builder is used because [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]] established it, and its counts are quoted there, not assumed.

## Step 2 continued: writing it atomically
<!-- bite: 49b9d904-006e-464a-aa75-49fda1210fde -->

Write the report by temp-and-move, the two steps the model asserts in order:

```csharp
public static void WriteReportAtomic(string destination, string report)
{
    string tempPath = destination + ".tmp";
    File.WriteAllText(tempPath, report);
    File.Move(tempPath, destination, overwrite: true);
}
```

**Done when** the temp path sits beside the destination (same folder, by construction), the write completes before the move is attempted, and you can name the three modelled moments: crash during the temp write leaves the old report untouched; crash after the move leaves the new report whole; no moment leaves half a report at the destination. The stray `.tmp` a crash can leave behind is cleaned by the next run's overwrite of the same path — or by your own cleanup in Practice.

## Worked example 1: overlapped waits, ordered results
<!-- bite: a233478b-24ee-4ddc-af04-ab6ccea91277 -->

The three fetchers under the model, each costing $1$ unit:

1. **Sequential.** Menu, then beans, then salad, each waited on before the next starts: $1 + 1 = 2$, then $2 + 1 = 3$ units in all.
2. **Concurrent.** All three started, then one gather: the waits overlap, so the modelled cost is $\max(1, 1, 1) = 1$ unit.
3. **Completion against result order.** In the trace the salad fetch finishes first, then menu, then beans — completion order `salad, menu, beans`. `Task.WhenAll` nevertheless returns its array in the order the tasks were handed to it: menu payload, beans payload, salad payload. The fake's call counter reads $3$.

**Answer:** $3$ units sequential against $1$ concurrent, results in request order `menu, beans, salad` with $3$ handler calls — asserted in the model. Durations are model units, and completion order is a trace choice here, not a scheduling claim about any real run.

## Worked example 2: the report's length
<!-- bite: 558aa20d-fd2f-4c88-97a1-d421914fe166 -->

The five ranked lines, measured character by character:

1. `/menu 4652` is $10$ characters: $5$ for the path, $1$ for the space, $4$ for the digits.
2. `/beans 612` is $10$; `/missing 153` is $12$ — $8$ for the path, $1$ space, $3$ digits; `/orders 48` is $10$; `/salad 0` is $8$.
3. Line text sums $10 + 10 = 20$, $20 + 12 = 32$, $32 + 10 = 42$, $42 + 8 = 50$. One newline per line adds $5$: $50 + 5 = 55$.

**Answer:** $55$ characters in the finished report — $50$ of text and $5$ newlines, asserted in the model. Capstone 3 prices how many strings are created building it both ways; the text itself is identical either way.

## Worked example 3: the atomic moments
<!-- bite: 3285859a-f352-407d-bc03-ef3e31f6c339 -->

Walk the write at its three crash points, with yesterday's report standing at the destination:

1. **During the temp write.** The half-written `.tmp` exists; the destination still holds yesterday's report, whole.
2. **After the write, before the move.** The temp is complete but unmoved; the destination is still yesterday's.
3. **The move itself.** One overwrite step replaces the destination. After it, the new report stands whole and the temp path is gone.

**Answer:** at no modelled moment does the destination hold part of a report — the old file or the new one, never a mixture. Direct writing (`File.WriteAllText` on the destination) would truncate first and fail the middle moment entirely: a crash then leaves the destination empty.

## The C# in this lesson
<!-- bite: 1e9d744f-9797-4ea4-9ed3-3060f5307007 -->

1. **Fetches overlap by starting before awaiting**: three `FetchAsync` calls start through the injected handler, one `Task.WhenAll` gathers — $3$ modelled units sequential against $\max(1, 1, 1) = 1$ concurrent, results in request order.
2. **The handler is the seam**: `ILogFetchHandler` carries the count ($3$ calls on the fake) and the cancellation token; no network type enters the programme, and the awaits inside library-shaped code carry `ConfigureAwait` as a labelled host rule from [[languages/07-csharp/07-async-await-and-tasks|lesson 07]], inert in this console host.
3. **Reports land atomically**: a builder makes one $55$-character string, a same-folder temp file receives it whole, and `File.Move` with overwrite swaps it in — old report or new report, never half of either.

## Common pitfalls and traps
<!-- bite: a4609b52-f401-444b-ae61-4b63f8de6e0a -->

1. **Sequential awaits dressed as concurrency.** `await`ing each fetch before starting the next pays $3$ units and gains nothing — [[languages/07-csharp/07-async-await-and-tasks|lesson 07]]'s first trap, here with numbers: start all three tasks, then await the gather.
2. **Reaching for a network client inside the capstone.** The handler abstraction is the point: a reused client would sit behind `ILogFetchHandler` in a real programme, but this capstone stays base-only, so no client is constructed, no request run, and no DNS or socket behaviour claimed — the fake's $3$ calls are the whole observed surface, modelled.
3. **Temp file in the wrong folder.** `Path.GetTempPath()` puts the scratch file on another part of the filesystem, where the "move" becomes copy-then-delete and the atomic moment dissolves. The temp path here is the destination plus `.tmp` — beside it, by construction.
4. **Spans across awaits.** A `ReadOnlySpan<char>` cannot be held over an await — one of [[languages/07-csharp/08-memory-gc-and-spans|lesson 08]]'s four refusals. The handler returns finished strings for exactly this reason; slicing stays in the synchronous parser where it belongs.

## Check your understanding
<!-- bite: 92c59315-f4ab-446f-9678-99bdc756ffa5 -->

Try each one before you open the answer.

1. <!-- q: exact id="d28a5ab2" answer="1" -->
   Three fetches each cost $1$ modelled unit and are started together, then gathered with `Task.WhenAll`. The concurrent modelled cost is `___` unit? Type the number.

   <details><summary>Answer</summary>

   $1$ — $\max(1, 1, 1) = 1$, against $1 + 1 + 1 = 3$ sequential.

   </details>

2. <!-- q: mcq id="8e321c46" -->
   The salad fetch finishes first in the trace. Which payload stands first in the `WhenAll` result array?

   - [ ] The salad payload, because it finished first
   - [x] The menu payload, because the array follows the order the tasks were handed in
   - [ ] Whichever fetch the scheduler completes next

   <details><summary>Answer</summary>

   The menu payload. Completion order was salad, menu, beans; the result array is request order — menu, beans, salad — however the fetches finish.

   </details>

3. <!-- q: gap id="0e01bbd3" answers="3" -->
   The fake handler counts its calls. After fetching menu, beans and salad once each, `Calls` reads `___`.

   <details><summary>Answer</summary>

   $3$ — one counted call per named fetch, the modelled surface of the abstraction.

   </details>

4. <!-- q: open id="399a4216" -->
   A crash strikes while `WriteReportAtomic` is writing the temp file. State exactly what stands at the destination afterwards, and why.

   <details><summary>Answer</summary>

   Model answer: yesterday's report stands whole at the destination. The temp file beside it may be half-written, but nothing has moved; the destination is only touched by the single overwrite step, which has not run. Direct writing would have truncated the destination first, leaving it empty.

   </details>

5. <!-- q: mcq id="e65e09a1" -->
   Why must the temp file live in the same folder as the destination?

   - [ ] So the filename stays short
   - [x] A move within one filesystem is a single rename step; across filesystems it degrades to copy-then-delete, two steps with a torn moment between them
   - [ ] Because the destination folder holds the only writable permissions

   <details><summary>Answer</summary>

   Same-folder is what makes the swap one step. The model's step order — write temp, flush, move overwrite — only guarantees old-or-new when the move itself is atomic, which a cross-volume copy is not.

   </details>

6. <!-- q: exact id="ce9a3d5e" answer="55" -->
   The report's five lines hold $50$ characters of text between them, one newline per line. The finished report's length is `___`? Type the number.

   <details><summary>Answer</summary>

   $55$ — $50 + 5 = 55$, five newlines added one per line.

   </details>

## Check your understanding: worked problems
<!-- bite: 9eb48b99-b35f-42b4-b87c-91cede2d453c -->

1. <!-- q: exact id="ceb23c27" answer="4" -->
   Four fetches of $1$ unit each are awaited one at a time, each started only after the previous finished. The sequential modelled cost is `___` units? Type the number.

   <details><summary>Answer</summary>

   $4$ — $1 + 1 + 1 + 1 = 4$. Started together and gathered with `Task.WhenAll`, the same four would cost $\max(1, 1, 1, 1) = 1$.

   </details>

2. <!-- q: gap id="03e23b00" answers="salad" -->
   Fetches are requested in the order menu, beans, salad. The trace completes them salad, menu, beans. The last entry of the `WhenAll` array is the `___` payload.

   <details><summary>Answer</summary>

   The salad payload. Result order is request order — menu, beans, salad — regardless of the completion trace salad, menu, beans.

   </details>

3. <!-- q: exact id="69a5d5ee" answer="96" -->
   Path `/orders` has one hit serving $48$ bytes. One extra hit of $48$ bytes arrives. Its modelled byte total becomes `___`? Type the number.

   <details><summary>Answer</summary>

   $96$ — $48 + 48 = 96$: the existing hit plus the new one, added once each.

   </details>

4. <!-- q: open id="ceb6bfd4" -->
   `/beans` gains a second hit of $612$ bytes, so its line becomes `/beans 1224` ($11$ characters in place of $10$). Predict the finished report's new length and whether the ranking's second place changes.

   <details><summary>Answer</summary>

   Model answer: line text rises by $1$ character to $51$, so the report becomes $51 + 5 = 56$ characters. `/beans` at $1224$ bytes still trails `/menu` at $4652$, so second place is unchanged — the length moved, the order did not.

   </details>

## Practice — independent task
<!-- bite: 9808afb3-ec48-4092-a99c-339802d21fdd -->

1. Add the stray-temp cleanup: at the start of `WriteReportAtomic`, delete a leftover `.tmp` beside the destination if one stands, then predict — crash-by-crash as in Worked example 3 — why the destination's old-or-new guarantee survives your addition.
2. Cancel the token before the beans fetch. Predict, from [[languages/07-csharp/07-async-await-and-tasks|lesson 07]]'s rules, what `FetchSummariesAsync` surfaces and which modelled units the programme has paid — the cancelled fetch costs its check, not its wait.

**Done when** `logwatch-cs/` holds `Fetcher.cs` and `Reporter.cs`, the three fetches start together behind the injected handler with `Calls` reading $3$, the report measures $55$ characters, and the atomic write's three crash moments each name exactly what stands at the destination.

## Your project so far
<!-- bite: 8d67cf86-ae1f-432c-bc5c-0439227387d4 -->

```text
logwatch-cs/
├── logwatch-cs.csproj   ← the capstone project beside menu/, same project-file habits
├── access.log           ← the eight-line fixture: seven valid lines, one garbled
├── LogEntry.cs          ← readonly record struct LogEntry and the Span-slicing TryParseLine
├── Aggregator.cs        ← one-pass dictionaries by host and path, LINQ order deferred
├── Fetcher.cs           ← ILogFetchHandler, its counting fake, and the WhenAll gather
└── Reporter.cs          ← builder-made report lines and the temp-then-move atomic write
menu/                    ← unchanged: twelve files, the spine this programme gathers from
```

The gathering, continued and still stated plainly: the started-together gather from `MenuReport` ([[languages/07-csharp/07-async-await-and-tasks|lesson 07]]), the counting fake from `TestDoubles` ([[languages/07-csharp/12-testing-and-tooling|lesson 12]]), the builder lines from `Receipts` ([[languages/07-csharp/13-performance-and-the-runtime|lesson 13]]), the file habits from `MenuFiles` ([[languages/07-csharp/11-the-standard-library-and-ecosystem|lesson 11]]) carried one step into atomicity. `menu/` was not edited; the handler seam is where a real transport would sit in production, and no network type stands in the capstone.

## Tradeoffs, limits and extensions
<!-- bite: ce8e8dcc-c155-446d-a9d4-e1462dc6a5a1 -->

Bounded here means a fixed three: the bound is the named set, and a production version facing a thousand summaries would bound concurrency itself — a semaphore admitting a fixed number of fetches at once — rather than starting a thousand tasks. That extension is named, not modelled, because the modelled units ($3$ sequential against $\max(1, 1, 1) = 1$) only price the fixed set. The atomic write guarantees, in the model, that no crash in the process leaves a torn destination; power-loss durability would further need the directory entry flushed, a filesystem rule stated as reference and not claimed here. `ConfigureAwait` stays a labelled host rule: inert in this console host, load-bearing in library code, observed in neither. The handler seam costs one interface and buys the fake, the count and the cancellation check — the `TestDoubles` exchange, carried into production shape.

## Before moving on
<!-- bite: 528f4804-9b2a-4797-b3a4-4e571a51763b -->

Logwatch fetches and reports: three summaries gathered in request order, a $55$-character report landed atomically. What remains unproven is the programme itself — nothing has tested the parser against its fixture, and the report's building cost has been used but never priced in this capstone's own counts.

**Next:** [[languages/07-csharp/16-capstone-3-logwatch-cs-testing-and-pricing|16 — Capstone 3: Testing and Pricing]]. The test project and the allocation pass close the capstone: facts and theories over the parse and the status switch, and the builder's modelled counts set against concatenation's — the two proofs the spine's lessons each half-made, made here in one place.

## Related
<!-- bite: 222a215a-1ada-4a59-8c8f-bcf8d0364018 -->
- [[languages/07-csharp/07-async-await-and-tasks|async, await and tasks]] — the started-together gather
- [[languages/07-csharp/08-memory-gc-and-spans|memory, GC and spans]] — why no span crosses an await
- [[languages/07-csharp/12-testing-and-tooling|testing and tooling]] — the counting fake's origin
- [[languages/07-csharp/13-performance-and-the-runtime|performance and the runtime]] — the builder whose cost capstone 3 prices

## About this lesson
<!-- bite: 4c9cfff3-6849-4254-9e85-19bd07cc75c9 -->

- **Not run yet:** no .NET SDK exists on the authoring machine (`which dotnet` found nothing; `dotnet --version` answered "command not found"; `~/.dotnet/sdk/*/dotnet`, `/usr/share/dotnet/dotnet` and `/opt/dotnet/dotnet` do not exist; nothing was installed), so every programme above is what it should do when compiled, modelled in `scripts/diagrams/csharp_course.py` (fetch units sequential $1 + 1 + 1 = 3$ against concurrent $\max(1, 1, 1) = 1$; handler calls $3$ on the fake; result order the request order menu, beans, salad against completion trace salad, menu, beans; five modelled suspend-and-resume states; report line lengths $10$, $10$, $12$, $10$, $8$ summing $50$ with $5$ newlines for $55$ characters; atomic step order write temp, flush, move overwrite) — asserted there before drawing, not observed .NET behaviour, and the picture is labelled modelled, not measured. The handler abstraction, the `WhenAll` gather and the temp-and-move write are written-not-run compositions of spine shapes from [[languages/07-csharp/07-async-await-and-tasks|lesson 07]], [[languages/07-csharp/08-memory-gc-and-spans|lesson 08]], [[languages/07-csharp/11-the-standard-library-and-ecosystem|lesson 11]], [[languages/07-csharp/12-testing-and-tooling|lesson 12]] and [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]], labelled as such on the page: no fetch was started by the runtime, no payload returned by a handler, and no file moved. No `HttpClient` spelling is run or claimed — the capstone stays base-only behind `ILogFetchHandler` — and `ConfigureAwait` is stated as a labelled host rule from [[languages/07-csharp/07-async-await-and-tasks|lesson 07]], inert in this console host. A LIVE-style queue entry for this subject puts the result-order rule and the atomic moments first among this lesson's risks on the first real SDK run.
- **Level:** Advanced. Capstone 2 of 3 in [[languages/07-csharp/index|C#]]: bounded concurrent fetch and atomic reporting gathered from the `menu/` spine. `[reference]` — no C# projects in this vault.
- **Sources:** the .NET documentation and the spine lessons of this subject ([[languages/07-csharp/07-async-await-and-tasks|lesson 07]], [[languages/07-csharp/08-memory-gc-and-spans|lesson 08]], [[languages/07-csharp/11-the-standard-library-and-ecosystem|lesson 11]], [[languages/07-csharp/12-testing-and-tooling|lesson 12]], [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]]), Aug–Dec 2026.
