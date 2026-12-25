---
id: 5d308180-abe4-4300-9288-6d5a56a76594
---

# Capstone 3: Logwatch — Testing and Pricing

**Logwatch's closing pass pins its parser and status switch with XCTest fragments whose expected counts are modelled in advance, then prices the report's building — concatenation against the joined shape, growth against reservation — in modelled creations, so the capstone ends proved in counts and honest about every count it could not observe.**

## Before you start
<!-- bite: a1f3c504-463a-401d-8906-de74125dadcc -->

You should have [[languages/08-swift/14-capstone-2-logwatch-swift-fetch-and-report|14 — Capstone 2]]: `logwatch-swift` fetching three stub summaries concurrently through the actor shape, collecting them by name, and writing a $55$-character report atomically — beside the parse and aggregate of capstone 1.

After this lesson you will be able to:

1. Write XCTest fragments over the fixture totals, the ranking and the status switch, stating each case's expected verdict before any run.
2. Count the modelled checks across the three test methods, and say which capstone numbers each assert pins.
3. Count modelled creations for the report both ways — concatenation against the joined shape — and for its line buffer, growth against reservation, naming each omission beside the count.
4. State honestly what modelled arms hit does and does not prove about coverage, and what would prove it.

The test spellings below are labelled fragments and the allocation pairs labelled modelled — no test run, benchmark or profiler touched this machine, for the same reason every lesson in this subject gives. The capstone's proof is its models, asserted in the diagram script and re-run to verify this lesson's fences.

## What testing and pricing the capstone are
<!-- bite: 348c0042-2655-4a27-ad6a-69ab66de4e38 -->

Remember [[languages/08-swift/11-testing-and-tooling|lesson 11]]'s test target: Swift Testing and XCTest working in the same target, modelled checks counted at $7$ — four parameterised cases, two parse expects, one throws expect — with no coverage number claimed because no collector ran. And remember [[languages/08-swift/12-interop-and-performance|lesson 12]]'s priced shapes: copy sizes $1, 2, 3, 4$ summing to $10$ modelled copies against a reservation needing $0$ reallocations, and an existential over $3$ words boxing $3$ elements against $0$ for a concrete array. The capstone's last pass gathers those two closings into one place. Testing logwatch means pinning its contract numbers — $7$ valid entries, $5465$ bytes, five ranked paths, four status bands plus the discard — as XCTest fragments written before any run exists. Pricing logwatch means running [[languages/08-swift/12-interop-and-performance|lesson 12]]'s counting discipline over its own five-line report and its own fetch units. Both halves end the same way the spine's did: proved in a model, labelled as modelled, with the instrument that would observe them named and queued.

## Think of it like this
<!-- bite: 2ce8b3db-030d-448f-bbb1-6f97d4d5d370 -->

Think of an examiner and an accountant sharing one desk at the end of the market day. The examiner sets the gatekeeper known loads — a lorry of exactly this weight, a chalk line with exactly this gap — and checks the tally book against the weights he set, before any stranger's lorry is allowed through. The accountant, meanwhile, counts not the goods but the loose sheets of paper the drafting consumed: one fresh sheet per line backwards, against one pad written through to the end. Both dubious habits are exactly the point: the examiner's weights are chosen, and the accountant's sheets are paper, not the market's real costs.

**Where the analogy stops working.** An examiner's surprise weights test a system that exists; here the system has never run, so the "checks" are predictions written in the shape of tests, verified against a Python model of the same logic — the fence is the model, and the lesson says so. And the accountant's paper count omits the pad's own growth: collections and builders in Swift grow their buffers as they fill, a runtime detail this count deliberately leaves out and names beside every zero it quotes.

## Where we stopped
<!-- bite: 91ad3199-0dcd-4f8a-859b-44a5fdfe21e3 -->

Logwatch-swift parses, aggregates, fetches and reports on paper — and nothing has pinned any of it. The ranking's numbers ($5465$ bytes, `/menu` at $4652$) live only as fragment outputs a reader should see. This lesson adds the test-target spec as XCTest fragments, gathering [[languages/08-swift/11-testing-and-tooling|lesson 11]]'s same-target shape and its modelled-checks honesty, then makes the pricing pass with [[languages/08-swift/12-interop-and-performance|lesson 12]]'s discipline — concatenation counted against the joined shape over the same five lines, the reservation counted against growth, the omissions named both times. The helpers the fragments call — the fixture parse, the ranking — are capstone 1's filling-in on your machine; the contract they must meet is the modelled counts.

## Terms used in this lesson
<!-- bite: c96e25e8-11a8-461f-ae67-f630997d20b7 -->

1. **Test method**: One `XCTestCase` method with one chosen subject and its asserted verdicts — the [[languages/08-swift/11-testing-and-tooling|lesson 11]] test-target shape, re-spent here on the fixture totals, the ranking and the status switch. Three methods carry this capstone's spec below.
2. **Modelled check**: One assertion or case whose expected verdict the diagram model computed in advance — a prediction in test spelling. Eleven modelled checks are counted in Step 1; a check becomes an observation only when a test run prints its verdict.
3. **Modelled arm**: A `switch` arm the written cases show exercised, counted by hand in the diagram script. Modelled arms hit is a statement about the cases as written — never a measured coverage percentage from a collector, and this lesson claims no such percentage.
4. **Fixture**: The eight-line file from capstone 1, with its modelled contract: $7$ valid, $1$ refused, $5465$ bytes. The facts below pin the fixture; they do not re-derive it.

## Terms used in this lesson: the pricing words
<!-- bite: a11cc6eb-1992-46d3-ab55-ca14de1da4fa -->

5. **Intermediate string**: A string a building shape creates and discards on the way to its final text — every successive accumulated report in a concatenation loop. Intermediate strings are the modelled currency: $10$ creations counted in this lesson's concatenation trace against $0$ intermediate in the joined trace.
6. **Buffer growth**: A collection's or builder's habit of allocating a larger buffer when full, copying its contents — allocations this model deliberately omits, named beside the $0$ every time the count is quoted, exactly as [[languages/08-swift/12-interop-and-performance|lesson 12]] named it for `reserveCapacity`.
7. **Extraction**: In this lesson, and only this, the re-verification of the lesson's fences by re-running the diagram script's models — the modelled traces checked against the numbers printed here. No Swift was extracted, compiled or run to check them; without a compiler no such run can happen, and the About section states that in full.

## Step 1: facts over the fixture
<!-- bite: 668a2e38-33bf-4393-8d2a-8f7684e29c33 -->

Write the test-target spec as XCTest fragments beside the programme, in the same-target shape [[languages/08-swift/11-testing-and-tooling|lesson 11]] stated — spellings with modelled verdicts, the helper calls being capstone 1's contract on your machine:

```swift
// Fragment — written not run; expected verdicts are the modelled counts.
final class LogwatchTests: XCTestCase {
    func testFixtureTotals() {
        let parsed = parseFixture()          // capstone 1 filling-in
        XCTAssertEqual(parsed.validCount, 7)
        XCTAssertEqual(parsed.skippedCount, 1)
        XCTAssertEqual(parsed.totalBytes, 5465)
    }

    func testRankedFirstPath() {
        let ranked = rankedPaths()           // capstone 1 filling-in
        XCTAssertEqual(ranked.first?.path, "/menu")
        XCTAssertEqual(ranked.first?.bytes, 4652)
    }
}
```

## Step 1: what the facts pin
<!-- bite: f5f56286-6a6b-4db9-bacb-642f8a2a4832 -->

**Done when** both methods stand as fragments with their modelled verdicts — $7$ valid, $1$ skipped, $5465$ bytes total, `/menu` first at $4652$ — which is $3 + 2 = 5$ modelled checks, and you can say which capstone-1 numbers each assert pins. No `swift test` verdict is claimed for either: the counts are asserted in the diagram model, and the fragment's job is the spelling a real run on your machine will judge. Swift Testing shares this same test target by [[languages/08-swift/11-testing-and-tooling|lesson 11]]'s stated rule; the spec is written in XCTest spelling because the capstone contract names it, and the choice of framework changes no modelled count.

## Step 1 continued: the status cases and their boundaries
<!-- bite: 8e715ffd-c186-4dda-826d-6ceef05ee87f -->

Add the status method over capstone 1's switch, with the boundary cases hitting the discard arm in the same counted set:

```swift
// Fragment — written not run; six cases, five arms, no coverage claimed.
func testStatusClasses() {
    let cases: [(Int, String)] = [
        (200, "2xx"), (304, "3xx"), (404, "4xx"), (500, "5xx"),
        (199, "other"), (600, "other"),
    ]
    for (status, expected) in cases {
        XCTAssertEqual(statusClass(status), expected)
    }
}
```

## Step 1 continued: arms and the honest count
<!-- bite: 23944e27-ff7d-4b61-a5e9-f32a38b43143 -->

**Done when** the status method carries $6$ cases — one per named band plus the two discard boundaries at $199$ and $600$ — the three methods together carry $5 + 6 = 11$ modelled checks, and you can count the modelled arms hit: $4$ band arms plus the discard make $5$ arms exercised by the written cases. That count is a model of arms hit, in the [[languages/08-swift/11-testing-and-tooling|lesson 11]] honesty shape: a coverage collector on a real run would report its own measured percentage, and no such percentage is quoted here — modelled expectations over written cases are not a collector's number, however tidy the $5$ of $5$ looks.

## Seeing the allocation pairs
<!-- bite: fae37654-00ba-4a77-8480-bd61a6dee3ed -->

The report priced both ways, and the pairs it sits beside, drawn at modelled counts:

![Modelled-not-measured pairs for the logwatch capstone, counted in the diagram model and not observed: eleven modelled test checks over three methods hitting five modelled status arms with no coverage number claimed, report concatenation making ten modelled creations against a joined report with zero intermediate strings, reserving room for five lines needing zero reallocations against three growth steps, existential boxing three boxes against zero for a concrete array, and sequential fetch six modelled units against a concurrent maximum of three](images/sw-capstone-pricing.svg)

The picture carries its label in its title, as [[languages/08-swift/12-interop-and-performance|lesson 12]]'s did: these are counts asserted in the model — objects a simplified Python trace creates — not bytes a profiler read and not a timing from any run. The instrument is named in Step 2 and queued in the About.

## Step 2: the report the slow way, counted
<!-- bite: 37534331-f22b-4c49-94b5-23f7d65970f0 -->

Price the report by writing its concatenation twin beside capstone 2's joined shape — the successive-accumulation loop [[languages/08-swift/12-interop-and-performance|lesson 12]]'s copy shape warns about, spent on report lines:

```swift
// Fragment — written not run; should build the same 55-character report.
func reportByConcatenation(_ lines: [String]) -> String {
    var report = ""
    for line in lines {
        report += line + "\n"
    }
    return report
}
```

## Step 2 continued: the slow way, read
<!-- bite: 9dd1a63a-2279-408e-8b7b-4a79dcdce6e3 -->

**Done when** both builders stand as fragments, both should return the same $55$-character report, and you can recite the modelled difference before the worked examples count it: $10$ modelled creations against $0$ intermediate strings, one final string either way — the joined shape's internal buffer growth being the runtime detail the model omits, named beside the count as always.

## Step 2 continued: the joined shape, and what the count omits
<!-- bite: ca017d59-64bb-424c-90e0-eb7e37b2b7a1 -->

The joined half stands already from capstone 2; this step's work is the honest sentence beside its count. Under the stated counting rule — strings the trace code creates as values — the one `joined` call creates $0$ intermediate accumulated strings across all $5$ lines, then the one final string of $55$ characters. The buffer the joined call manages internally, and any growth or copying inside it, is the named omission: real allocations the model sets beside the $0$ rather than inside it. The modelled pair ($10$ against $0$, final strings $1$ against $1$) asserts the *shape* — how many strings each defined trace creates — and a profiler on a release build remains the instrument that would price the real bytes. The line buffer tells the same story one level down: appending $5$ lines while growing through capacities $1$, $2$, $4$, $8$ takes $3$ growth reallocations after the first allocation ($4$ allocations in all), while `reserveCapacity(5)` first takes $1$ allocation and $0$ reallocations after the reservation. Extraction for this lesson means exactly this much: the traces above re-verified by re-running the script models, never by running the Swift.

**Done when** you can state both omissions unprompted — internal buffer growth beside the joined $0$, growth reallocations beside every reservation claim — and quote the pair in the modelled form: $10$ against $0$ creations, $0$ modelled reallocations after reserving against $3$ growth steps, with buffer mechanics labelled reference beyond the counts.

## Worked example 1: concatenation, counted over five lines
<!-- bite: 40efb814-ecea-4703-b24c-2e892d5b8ecc -->

Building the report from its $5$ lines the concatenating way, one modelled creation per string the loop forms:

1. **First line.** Piece `/menu 4652` plus newline is made: creations $0 + 1 = 1$. The report becomes that piece: creations $1 + 1 = 2$, length $11$.
2. **Second line.** Piece made: $2 + 1 = 3$. Report lengthens: $3 + 1 = 4$, length $11 + 11 = 22$.
3. **Third line.** Piece: $4 + 1 = 5$. Report: $5 + 1 = 6$, length $22 + 13 = 35$.
4. **Fourth line.** Piece: $6 + 1 = 7$. Report: $7 + 1 = 8$, length $35 + 11 = 46$.
5. **Fifth line.** Piece: $8 + 1 = 9$. Report: $9 + 1 = 10$, length $46 + 9 = 55$.

**Answer:** $10$ modelled creations for one report — $5$ pieces and $5$ successive reports, earlier ones discarded — at lengths $11$, $22$, $35$, $46$, $55$, asserted in the model.

## Worked example 2: the joined shape, counted
<!-- bite: 662596a9-019f-48f4-ac85-58056b368630 -->

The same five lines through the one joined call:

1. **Start.** The five line strings stand already, from capstone 2's ranked map. Intermediate strings so far: $0$.
2. **The join.** One call concatenates the lines with their newlines into the final text in a single pass of the trace: intermediate strings stay $0$.
3. **Build.** The result is the one final string — the $55$-character report, identical to the concatenation trace's output.

**Answer:** $0$ intermediate strings and $1$ final string, against $10$ — asserted in the model under its stated counting rule, with its omission named beside it: the joined call's internal buffer and growth are a runtime detail this count deliberately leaves out, which is why the bars say modelled and a release-build profile stays the instrument for real bytes. The reservation pair stands beside it in the same model: $0$ reallocations after reserving for $5$, against $3$ growth steps through capacities $1$, $2$, $4$, $8$.

## Worked example 3: the status arms, and the honest count
<!-- bite: d01426d2-1db7-427d-bf07-e2a1177467c6 -->

Walk the written cases over `statusClass` one at a time:

| Case | Input | Arm taken | Modelled verdict |
|---|---|---|---|
| Band case 1 | $200$ | $200$ band | `2xx` |
| Band case 2 | $304$ | $300$ band | `3xx` |
| Band case 3 | $404$ | $400$ band | `4xx` |
| Band case 4 | $500$ | $500$ band | `5xx` |
| Boundary case | $199$ | discard | `other` |
| Boundary case | $600$ | discard | `other` |

**Answer:** the $4$ band cases hit $4$ arms and the boundaries hit the discard — $5$ modelled arms of $5$, asserted in the model, inside the $11$ modelled checks over $3$ test methods. What this does not prove: a line-coverage percentage. The model counts arms the written cases exercise; a collector on a real run would measure lines and branches actually executed, and until that run happens every coverage sentence about logwatch must say *modelled*.

## The Swift in this lesson
<!-- bite: 87f6e37a-9e12-4cc5-b60e-fc9d98ae05ca -->

1. **Fragments pin contract numbers, cases pin arms**: $7$ valid and $5465$ bytes as facts, a first-ranked path at $4652$, $6$ status cases over $5$ arms — $11$ modelled checks across $3$ methods whose expected verdicts are the model counts, judged by a real `swift test` run that has not happened here.
2. **Creations are the price, omission named**: concatenation creates $10$ modelled strings at lengths $11$ to $55$; the joined shape creates $0$ intermediate and $1$ final — internal buffer growth omitted by definition, a release-build profile queued as the measuring instrument.
3. **Reservation and boxing stand beside them, still modelled**: reserving for $5$ lines needs $0$ reallocations against $3$ growth steps, an existential over $3$ words boxes $3$ modelled elements against $0$ concrete — [[languages/08-swift/12-interop-and-performance|lesson 12]]'s pairs re-spent on logwatch's own report, with fetch units $6$ sequential against $\max(2, 3, 1) = 3$ concurrent quoted beside them as modelled, never measured.

## Common pitfalls and traps
<!-- bite: f022368c-4d2b-4afb-a801-004b8af7c181 -->

1. **Quoting modelled arms as measured coverage.** Five of five modelled arms says the written cases exercise every arm of one switch. It is not a collector percentage, and upgrading it in a report or an interview answer is the exact dishonesty this capstone labels against.
2. **Claiming the test or the benchmark ran.** The $11$ checks are modelled expectations and the $10$-against-$0$ bars count objects in a Python trace. No `swift test` exit code, allocation byte count or timing exists in this vault; the instruments are named, queued, and unrun — as are the sanitizers and Time Profiler of [[languages/08-swift/11-testing-and-tooling|lesson 11]].
3. **Treating fragments as runs.** The test spellings above are what those programmes should do when compiled, with capstone 1's helpers as the filling-in. A fragment with a modelled verdict is a prediction with good formatting; only a real test run is an observation, and there is none here.
4. **Forgetting the buffer in the joined count.** Zero intermediate strings is the model's counting rule, not a claim that a real joined call allocates nothing internally: its buffer grows and copies. The omission is named beside the count in every lesson that quotes it, this one included — keep it named.

## Check your understanding
<!-- bite: 9b76d7f6-732e-48f1-8c42-ae953d4f5712 -->

Try each one before you open the answer.

1. <!-- q: exact id="90593e86" answer="10" -->
   Concatenation makes $2$ modelled creations per report line over $5$ lines. The modelled total is `___`? Type the number.

   <details><summary>Answer</summary>

   $10$ — $2$ per line, counted one addition at a time up to $10$, at lengths $11$, $22$, $35$, $46$, $55$.

   </details>

2. <!-- q: gap id="f87381d7" answers="other" -->
   The boundary case at status $199$ lands in the discard arm. `statusClass(199)` returns `___`.

   <details><summary>Answer</summary>

   `other` — below the $200$ band, so the default arm decides; the $600$ case confirms the same arm at the top end.

   </details>

3. <!-- q: mcq id="3d5e96c2" -->
   The status cases plus the two facts exercise $5$ of $5$ arms in the model. What may you honestly claim from that?

   - [ ] Logwatch has $100\%$ measured line coverage
   - [x] The written cases exercise every arm of the one switch — a modelled arms count, not a measured coverage percentage
   - [ ] The collector ran and reported no uncovered lines

   <details><summary>Answer</summary>

   The modelled claim only. No collector ran on this machine; $5$ of $5$ is the model counting arms the written cases hit, inside $11$ modelled checks, and a measured percentage awaits a real `swift test` with coverage collection.

   </details>

4. <!-- q: open id="1f949b8f" -->
   A colleague writes "profiling proved the joined report allocates nothing" under this capstone's picture. Correct the claim in one or two sentences.

   <details><summary>Answer</summary>

   Model answer: nothing was profiled — the bars are modelled counts from the diagram script, with internal buffer growth omitted by definition and named beside the $0$. A release-build profile with Instruments' Time Profiler on a machine with a toolchain is the instrument that could price real bytes; it has not run, because no `swiftc` exists on the authoring machine.

   </details>

5. <!-- q: exact id="9159c714" answer="0" -->
   In the modelled joined trace over five lines, how many intermediate strings are created before the one final report string?

   <details><summary>Answer</summary>

   $0$ — the single join creates the final string directly under the stated counting rule; the internal buffer is the named omission, not a counted intermediate.

   </details>

6. <!-- q: mcq id="cec48747" -->
   The spec carries the fixture facts, the ranked-first fact and the status cases. How many modelled checks does the model count across the three methods?

   - [ ] $5$ checks — the two fact methods only
   - [x] $11$ checks — $3$ totals, $2$ ranked, $6$ status cases
   - [ ] $3$ checks — one per method

   <details><summary>Answer</summary>

   $11$ — $3 + 2 = 5$ in the fact methods, then $5 + 6 = 11$ with the status cases, over $3$ methods hitting $5$ modelled arms.

   </details>

## Check your understanding: worked problems
<!-- bite: 8aff872e-2ef6-45fb-99d4-c0181bfa21cf -->

1. <!-- q: exact id="805d8ba5" answer="1000" -->
   One report costs $10$ modelled concatenation creations. Over $100$ reports in a day, the modelled creations total `___`? Type the number.

   <details><summary>Answer</summary>

   $1000$ — $10 \times 100 = 1000$, against $0 \times 100 = 0$ intermediate strings for the joined shape. The amplification is the argument.

   </details>

2. <!-- q: exact id="d5089322" answer="55" -->
   The report's lines are $10$, $10$, $12$, $10$ and $8$ characters, one newline per line. The finished length is `___`? Type the number.

   <details><summary>Answer</summary>

   $55$ — text $10 + 10 = 20$, $20 + 12 = 32$, $32 + 10 = 42$, $42 + 8 = 50$, then $50 + 5 = 55$ with newlines.

   </details>

3. <!-- q: gap id="8d25896c" answers="2xx" -->
   A status case feeds $200$ into `statusClass`. The first band arm matches and returns `___`.

   <details><summary>Answer</summary>

   `2xx` — $200 \le 200 < 300$; the remaining cases take `3xx` at $304$, `4xx` at $404$ and `5xx` at $500$, with $199$ and $600$ on the discard.

   </details>

4. <!-- q: open id="9374174a" -->
   A sixth report line `/extra 7` ($8$ characters with its newline) is appended. Predict both modelled intermediate-string counts — concatenation and joined — with the per-line rule stated.

   <details><summary>Answer</summary>

   Model answer: concatenation makes $2$ creations per line, so $6$ lines cost $12$ modelled creations and the report lengthens to $55 + 9 = 64$ characters (the $8$-character line plus its newline). The joined shape still creates $0$ intermediate strings and one final string under the counting rule, its internal buffer growth still omitted and named. The final length moves; the creation rules do not.

   </details>

## Practice — independent task
<!-- bite: c7bca611-2c7d-49dc-86df-24e29cc1cdb8 -->

1. Add one boundary case of your choosing beside the status cases — a status just inside an arm's edge, such as $300$ or $299$ — and state its modelled verdict and arm before writing the assertion, in the predict-first habit this capstone runs on.
2. Price the growth trace for the line buffer on paper: append the five report lines starting from an empty array with no reservation, and state the growth reallocations and total allocations your trace counts — then state the same two numbers with `reserveCapacity(5)` first, naming the buffer-growth omission in both.

**Done when** the test spec stands as fragments with modelled verdicts ($7$, $1$, $5465$, $4652$; $6$ status cases, $5$ modelled arms, $11$ checks over $3$ methods), the report carries both builders with the $10$-against-$0$ counts and the omission named, the reservation pair reads $0$ against $3$ growth steps, and every sentence you write about the capstone says *modelled* or *fragment* — never *measured* or *ran*.

## Gathering, stated plainly
<!-- bite: 6887fdc5-5a28-4a75-8553-caea896c3ab9 -->

The capstone is complete as an assembly, and its gathering stays stated plainly: the struct and nil from Point and the optionals lesson (02), the exhaustive switch from `LoadState` (05), the `compactMap` boundary from closures and collections (07), the actor hops and group gather from concurrency (10), the same-target test shape and modelled-checks honesty from testing (11), and the boxing, copy and reservation counts from interop and performance (12) — gathered into logwatch-swift's parse, aggregate, fetch, report, test spec and pricing. As in the two capstone lessons before it there is no project tree here: [[languages/08-swift/01-installing-and-setting-up-swift|lesson 01]]–[[languages/08-swift/12-interop-and-performance|lesson 12]] threaded by named snippets and these fragments compose them on paper, so a tree would fabricate files no lesson built and no machine ran. When your toolchain exists, your folder is the tree; this page's map is the gathering list, and every number on it is labelled modelled.

## Tradeoffs, limits and extensions
<!-- bite: 4bbc1674-64e8-4262-8b91-8b1695c290aa -->

The test fragments trade observed verdicts for modelled ones — the only currency this machine holds — and the trade is stated wherever a verdict is quoted: $7$ and $5465$ are model assertions over the fixture, $5$ modelled arms are a hand count over written cases, and both await a `swift test` on a toolchain machine for observation. The pricing pass trades real bytes for modelled objects, omitting internal buffer growth by definition and naming the omission beside every count; the amplification ($10$ per report, $1000$ across $100$) is arithmetic over the model, not a heap measurement, and the fetch pair ($6$ sequential against $3$ concurrent) is modelled units, not a duration. Extensions deferred on the record: the first real compile-and-run of every fragment in this subject, a coverage collector's measured percentage to replace the modelled arms, a Time Profiler release-build run to price the real bytes, and streaming a large log rather than holding its lines — each named in the About queue, none claimed here.

## Before moving on
<!-- bite: f12609e8-1898-49de-8394-23df77cffd33 -->

Logwatch is finished as a capstone: assembled independently from the named-snippet thread, pinned by modelled test fragments, priced in modelled creations — and Swift's beast phase is finished with it, bank and capstones both standing under the subject's unupgraded `[reference]` honesty.

**Next:** two ways onward, both named under Related. The [[languages/08-swift/interview/index|Swift interview bank]] turns this subject's models into spoken answers — value copies, the ARC cage, the actor hop trace, modelled-versus-measured honesty — and [[languages/projects|the languages projects list]] is where builds that would close the gap are named for the other language subjects; it holds no Swift entry yet, so the first Swift build on that list would be the compile-and-run this whole subject queues: install a toolchain, record `swift --version`, and run every fragment these fifteen lessons modelled. The capstone proved assembly in counts; that run would prove it in observations.

## Related
<!-- bite: d691c7b9-a017-417e-b36b-c1b6302b1030 -->
- [[languages/08-swift/11-testing-and-tooling|testing and tooling]] — the shapes spent here
- [[languages/08-swift/12-interop-and-performance|interop and performance]] — the pricing discipline
- [[languages/08-swift/interview/index|interview bank]] — the spoken form of these counts
- [[languages/projects|the languages projects list]] — where the closing build would be named

## About this lesson
<!-- bite: 3faa7e4a-23cf-4b56-b8c6-2d9e482f63f2 -->

- **Not run yet:** no Swift compiler exists on the authoring machine (one bounded recheck: `which swift swiftc` found nothing; `/usr/bin/swift*`, `/opt/swift*/usr/bin/swiftc` and `~/.swiftly/bin/swift` do not exist; nothing was installed or downloaded), so every programme above is what it should do when compiled and run, modelled in `scripts/diagrams/swift_course.py` (fixture facts $7$ valid, $1$ skipped, $5465$ bytes, `/menu` first at $4652$; status cases $6$ over $5$ arms with boundary cases at $199$ and $600$ hitting the discard; $11$ modelled checks over $3$ test methods; report concatenation creations $10$ at lengths $11$, $22$, $35$, $46$, $55$ against joined intermediate strings $0$ and one final string of length $55$; line-buffer growth $3$ reallocations through capacities $1$, $2$, $4$, $8$ against $0$ after `reserveCapacity(5)`; $100$ reports modelled as $1000$ creations against $0$; existential boxing $3$ boxes against $0$ concrete at the stated $3$-word threshold; fetch units $6$ sequential against $\max(2, 3, 1) = 3$ concurrent; copy sizes $1$ to $4$ summing to $10$) — asserted there before drawing, not observed Swift behaviour, and the picture is titled modelled-not-measured. "Extraction" in this lesson means exactly one thing: the lesson fences' modelled traces re-verified by re-running those script models — no Swift extraction, compilation or test run happened or could happen without a compiler, and no such run is claimed anywhere on this page. The XCTest spellings are labelled fragments with modelled verdicts over capstone 1's helper contract; no `swift test` executed them, no coverage collector measured a percentage (modelled arms hit is a hand count over written cases, [[languages/08-swift/11-testing-and-tooling|lesson 11]]'s honesty shape), and no Instruments profile priced a byte — internal buffer growth is the named omission beside the joined $0$, and actor scheduling and allocation behaviour beyond the modelled traces stay labelled reference. The subject's honest note stands unupgraded: `[reference]`, mobile depth owned by [[mobile/index|the mobile track]], performance modelled-not-measured. A LIVE-style queue entry for this subject puts the status cases' verdicts, the $11$-check count and the allocation pairs (concatenation against joined against reservation) first among this lesson's risks on the first real compile-and-run.
- **Level:** Advanced. Capstone 3 of 3 in [[languages/08-swift/index|Swift]]: testing and pricing close the independent assembly. `[reference]` — from the pre-conversion notes (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Swift subject's pre-conversion lessons 11 and 12 and capstones 1–2 of this subject (reference, Aug 2026).
