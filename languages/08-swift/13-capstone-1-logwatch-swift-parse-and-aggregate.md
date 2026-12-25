---
id: 7060fa2d-8dda-428b-99b5-e709290379a7
---

# Capstone 1: Logwatch — Parsing and Aggregating

**Logwatch is the capstone programme for this subject: a small typed command-line tool that reads a web access log, parses each well-formed line into a struct value or refuses it as nil, aggregates the traffic in one dictionary pass, and — in the next two capstone lessons — fetches summaries through an actor, writes its report atomically, tests itself on paper, and prices its own shapes in modelled counts.**

## Before you start
<!-- bite: a7ce1d9f-1500-48f9-bb81-1d92381d907e -->

You should have lessons 01–12 of [[languages/08-swift/index|Swift]] complete: the profile snippet of [[languages/08-swift/01-installing-and-setting-up-swift|01]], Point and Node from [[languages/08-swift/02-values-references-and-optionals|02]], Person and Apartment from [[languages/08-swift/03-memory-and-arc|03]], Greeter from [[languages/08-swift/04-protocols-and-generics|04]], `LoadState` from [[languages/08-swift/05-enums-and-pattern-matching|05]], and the actor, Codable, testing and interop shapes of 09–12. Every programme in those lessons was written-not-run, and this capstone keeps the same honesty exactly.

After this lesson you will be able to:

1. Locate the host, quoted request, status and bytes fields of one CLF line, and say which searches find each boundary.
2. Parse a line into a `LogEntry` struct through an optional-returning fragment, and count valid against refused lines over a fixture.
3. Aggregate parsed entries in one dictionary walk by host and by path, then order the paths by bytes served.
4. Classify status codes with a `switch` over ranges, including the discard arm for unlisted codes.

This capstone gathers, it does not continue a folder: the course threaded by named snippets rather than one cumulative project, and logwatch gathers those named mechanisms into one independent programme, as the JavaScript capstone gathered its spec, parser and aggregator before it. The filling-in — above all the position arithmetic on your own machine — is left to you by contract.

## What logwatch is
<!-- bite: b20683f4-41fa-4be3-b9b1-71d38b6447fb -->

Remember where [[languages/08-swift/12-interop-and-performance|lesson 12]] left the subject: the conversion complete, ending at the boundary with older code, with the beast-tier phase named as what comes next and no Swift capstone yet existing. A capstone is that promise kept — one larger programme, given by contract, assembled from everything taught so far rather than walked through step by step. But what does logwatch actually do? It reads a file of web access log lines in the common log format, turns each well-formed line into a typed entry, counts traffic by host and by path in a single pass, orders the paths by bytes served, and — in the next two capstone lessons — fetches summaries through an actor-isolated fetcher with a local stub, writes its report by temp-and-replace, tests itself with XCTest fragments, and prices its own allocations and modelled units. This first capstone lesson builds the front half: the parse and the aggregate.

## Think of it like this
<!-- bite: 317031c8-3609-476f-bc27-feda9a6360d6 -->

Think of a market gatekeeper with a tally book. Lorries roll past one by one, each with its load written on the side in chalk: who sent it, what it carries, whether it was let through, and how heavy it is. The gatekeeper tallies as they pass — so many from each sender, so much weight of each kind of goods — and at the end of the day the heaviest goods can be listed first. One lorry arrives with its chalk smeared beyond reading; the gatekeeper notes "refused" and waves the next one through, rather than stopping the whole market over one bad sign.

**Where the analogy stops working.** A tally book remembers counts a human wrote down, while the dictionary here holds pairs a programme updates by rule — and a garbled line is not refused by judgement but by a parser whose refusal rule you write in Step 1, returning nil. The gatekeeper also never searches: the boundary searches that find each field inside the line are the programme's own, traced below by character position in the model. Real Swift `String` indices are not integer offsets, and that gap is stated plainly where it matters.

## Where we stopped
<!-- bite: 77f2a27b-ffaa-44bd-8d65-900e3a5203eb -->

The course threaded by named snippets, reached by name and never by one cumulative folder: the `profile` snippet from [[languages/08-swift/01-installing-and-setting-up-swift|lesson 01]], `Point` and `Node` from [[languages/08-swift/02-values-references-and-optionals|lesson 02]], `Person` and `Apartment` from [[languages/08-swift/03-memory-and-arc|lesson 03]], `Greeter` from [[languages/08-swift/04-protocols-and-generics|lesson 04]], `LoadState` from [[languages/08-swift/05-enums-and-pattern-matching|lesson 05]], then the error, closure, initialisation, Codable, actor, testing and interop snippets of [[languages/08-swift/06-error-handling|lesson 06]]–[[languages/08-swift/12-interop-and-performance|lesson 12]]. Logwatch needs those mechanisms at once, on text that arrives as lines. This lesson states that honestly: logwatch-swift is a new programme assembled on paper from fragments composing the spine snippets — no files are built by this lesson, nothing was run on the authoring machine, and outputs are what each fragment should print or return, modelled in `scripts/diagrams/swift_course.py`.

## Terms used in this lesson
<!-- bite: 91134333-6c91-413f-af13-6a3328a1da7f -->

1. **Common log format (CLF)**: The standard web access-log line shape. Each line names the host, two placeholder fields, a timestamp in brackets, the quoted request (`METHOD path protocol`), the status code and the bytes served. The first field and the last two are the ones this capstone reads.
2. **Capstone**: A larger build at the end of a subject that assembles everything taught into one programme, with a contract given and the filling-in left to the learner. A capstone proves independent assembly where the spine taught by guided steps.
3. **LogEntry**: This capstone's entry shape, a struct of five fields — host, method, path, status, bytes. A struct, in the Point lesson's shape: a small value with no identity beyond its fields, copied freely and compared by value.
4. **Nil refusal**: A parse that returns `nil` for a line it cannot read, the optional doing the refusing. The garbled line is an expected miss reported as absence, in the optionals lesson's shape — never a force-unwrap, never a thrown trap for data.

## Terms used in this lesson: the shapes
<!-- bite: 09220012-519d-42ce-a59d-719c9f9bc68d -->

5. **One-pass aggregate**: A single walk over the entries that updates every running total as it goes, so no second enumeration is ever needed. Each entry lands once and updates its host and path counters together.
6. **Ranked order**: The path table sorted by bytes served, largest first, decided by a comparison you state once in `sorted(by:)`. Swift's `sorted` walks and materialises its result at the call — there is no deferred query here to re-run silently.
7. **Gathering**: Taking a mechanism from a named snippet into the capstone programme — copied in shape, renamed where the new programme's words differ, and credited where it came from. Gathering is stated per mechanism below; nothing arrives by inheritance from a snippet that was never a project.

## Step 1: the fixture
<!-- bite: 5f25d98a-651d-49ae-84b6-afd102e704d0 -->

Put the eight-line fixture in a file your programme will read — on your machine, in the filling-in this lesson leaves open — and read line $1$ by character position before writing any Swift:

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

The last line is deliberately garbled: a parser that cannot refuse it has no refusal rule at all. On line $1$, whose length is $72$ characters in the model, the host ends at the first space, position $9$; the quoted request sits between the quote characters at positions $43$ and $62$; the status field begins at position $64$ — Worked example 1 traces all three, asserted in the model. These positions are the Python model's character indices for ASCII text; Swift `String` indices are opaque positions, not integers, and the fragment below uses ranges and searches rather than counting to them.

## Step 1 continued: the entry and its refusal
<!-- bite: 11003e6f-6318-454d-a9ad-5cc27c8a3b68 -->

The entry shape and the optional-returning parse, as a labelled fragment composing [[languages/08-swift/02-values-references-and-optionals|lesson 02]]'s struct and optionals with [[languages/08-swift/07-closures-and-collections|lesson 07]]'s `compactMap` habit — written not run, and the two quote searches are its stated steps:

```swift
// Fragment — written not run; should return an entry or nil per line.
struct LogEntry {
    let host: String
    let method: String
    let path: String
    let status: Int
    let bytes: Int
}

func parseLine(_ line: String) -> LogEntry? {
    guard let firstSpace = line.range(of: " "),
          let openQuote = line.range(of: "\""),
          let closeQuote = line.range(of: "\"", range: openQuote.upperBound..<line.endIndex)
    else { return nil }
    let host = String(line[..<firstSpace.lowerBound])
    let request = line[openQuote.upperBound..<closeQuote.lowerBound]
    let requestFields = request.split(separator: " ")
    let tailFields = line[closeQuote.upperBound...].split(separator: " ")
    guard requestFields.count == 3, tailFields.count == 2,
          let status = Int(tailFields[0]), let bytes = Int(tailFields[1])
    else { return nil }
    return LogEntry(host: host, method: String(requestFields[0]),
                    path: String(requestFields[1]), status: status, bytes: bytes)
}
```

## Step 1 continued: the refusal, read
<!-- bite: 7ff2fa74-7b92-4e8a-9314-c60de5a13651 -->

**Done when** the fragment stands as written, the parser should accept $7$ of the fixture's $8$ lines and refuse the garbled one with `nil` rather than a crash, and you can point at each boundary search and name the character position it finds on line $1$: first space at $9$, quotes at $43$ and $62$, status field from $64$. Where a search fails, the `guard` returns `nil` on that same line — the refusal is the happy path's neighbour, not an unwinding. The fragment's index spellings are composed from the spine snippets and labelled as such: no line was sliced by a Swift runtime here, and on your machine the range steps are the filling-in the contract leaves to you.

## Seeing the pipeline
<!-- bite: a906b748-2744-4e03-aed9-40b09cc68b24 -->

The whole front half of the capstone in one flow, with the fixture's modelled counts on the nodes:

![The logwatch pipeline traced as a labelled model: eight log lines enter the parser and seven valid entries come out while one garbled line is refused as nil, the one pass aggregate totals 5465 bytes over seven entries with menu leading at 4652 across five paths, hosts total 5264 and 201 and 0, and status classes fall four in the 200 band and one each in the 300 and 400 and 500 bands](images/sw-capstone-pipeline.svg)

Read it top to bottom: lines in, entries out or refused, one aggregate walk, paths ordered by size. The fetch and the atomic report are next capstone's work and are not drawn here; this picture is the parse half only, labelled modelled on its nodes.

## Step 2: one pass, two dictionaries
<!-- bite: 34dba9e6-82b7-4a93-a54d-d7f61fca0d69 -->

Aggregate with the parse feeding it in the `compactMap` shape [[languages/08-swift/07-closures-and-collections|lesson 07]] taught — the nils drop out at the boundary, and one walk updates both tables:

```swift
// Fragment — written not run; totals below are the model's, on the fixture.
func aggregate(_ lines: [String]) -> (byHost: [String: (count: Int, bytes: Int)],
                                      byPath: [String: (count: Int, bytes: Int)],
                                      skipped: Int) {
    var byHost: [String: (count: Int, bytes: Int)] = [:]
    var byPath: [String: (count: Int, bytes: Int)] = [:]
    var skipped = 0
    for entry in lines.compactMap(parseLine) {
        let h = byHost[entry.host] ?? (0, 0)
        byHost[entry.host] = (h.count + 1, h.bytes + entry.bytes)
        let p = byPath[entry.path] ?? (0, 0)
        byPath[entry.path] = (p.count + 1, p.bytes + entry.bytes)
    }
    skipped = lines.count - byHost.values.reduce(0) { $0 + $1.count }
    return (byHost, byPath, skipped)
}
```

## Step 2: reading the totals
<!-- bite: 24efe8ab-c3c1-462c-88e7-eb24a5fb5511 -->

**Done when** the aggregate over the fixture should hold $3$ hosts — `127.0.0.1` with $3$ requests and $5264$ bytes, `10.0.0.2` with $3$ and $201$, `192.168.1.5` with $1$ and $0$ — and $5$ paths with `/menu` leading at $3$ requests and $4652$ bytes, with the skipped count at $1$. That last line is your filling-in to verify on your machine: the contract fixes its modelled value, and the fragment shows one way to earn it from the walk itself. Every number quoted came from tracing the fixture in the model before the fragment was written to match it.

## Step 2 continued: ordering the paths
<!-- bite: 13a2a299-00de-4357-b650-fd074b8684b1 -->

Order the path table by bytes descending, in the eager `sorted` shape [[languages/08-swift/07-closures-and-collections|lesson 07]] spelled four ways — the sorting runs once, at the call, and materialises the ranking:

```swift
// Fragment — written not run; should rank /menu first at 4652 bytes.
let ranked = byPath.sorted { $0.value.bytes > $1.value.bytes }
for (path, value) in ranked {
    print("\(path) \(value.bytes)")
}
```

**Done when** the programme should print `/menu` first at $4652$ bytes, then `/beans` at $612$, `/missing` at $153$, `/orders` at $48$ and `/salad` at $0$ — $5$ lines, $5$ paths, one modelled day total of $5465$ bytes behind them. Unlike a deferred query, there is no second enumeration hiding a second walk: `sorted` pays its comparisons at the call, and the ranking it returns is a finished array you may read as often as you like.

## Worked example 1: line 1 by positions
<!-- bite: 72e0f67e-5804-4ba6-9408-6bcc9c309d5a -->

Parsing `127.0.0.1 - - [10/Oct/2024:13:55:36 +0000] "GET /menu HTTP/1.1" 200 2326`, whose length is $72$ characters, one search at a time:

| Step | Search | Position found | Field named |
|---|---|---|---|
| Host | first space | $9$ | positions $0$ to $9$: `127.0.0.1` |
| Request open | first quote | $43$ | — |
| Request close | next quote after $44$ | $62$ | positions $44$ to $62$: `GET /menu HTTP/1.1` |
| Status | after close quote and one space | $64$ | positions $64$ onward: `200 2326` |

**Answer:** host ending at $9$, request content between $43$ and $62$, status field beginning at $64$, bytes field `2326` — asserted in the model. Line $4$ shifts every later position because its host is one character shorter and `/missing` is three characters longer than `/menu`: length $73$, spaces and quotes at $8$, $42$ and $64$, status at $66$. In Swift these are search results on opaque indices; the integer positions are the model's way of naming where each search lands on ASCII text.

## Worked example 2: the aggregate totals
<!-- bite: 021e1b71-cde5-4b36-9be7-7b8c5dc87df0 -->

The seven valid entries, added into the dictionaries one at a time:

1. **Hosts.** `127.0.0.1` gathers $2326$, then $2326 + 612 = 2938$, then $2938 + 2326 = 5264$ bytes across $3$ requests. `10.0.0.2` gathers $48$, then $48 + 153 = 201$, then $201 + 0 = 201$ across $3$. `192.168.1.5` holds $1$ request at $0$ bytes.
2. **Paths.** `/menu` gathers $2326 + 2326 = 4652$, then $4652 + 0 = 4652$ across $3$ hits. The rest are single hits: `/beans` $612$, `/missing` $153$, `/orders` $48$, `/salad` $0$.
3. **The day's total.** $5264 + 201 = 5465$, then $5465 + 0 = 5465$ bytes in all, over $7$ valid lines with $1$ refused.

**Answer:** $5465$ bytes total, host leaders $5264$ and $201$, path leader `/menu` at $4652$ — asserted in the model, one addition per line.

## Worked example 3: status classes
<!-- bite: 6cc4e5bf-8e37-45d8-be7d-4936da69a562 -->

Classify each valid entry's status with a `switch` over ranges, in the shape [[languages/08-swift/05-enums-and-pattern-matching|lesson 05]]'s exhaustiveness teaches — named bands first, discard last:

```swift
// Fragment — written not run; counts below are the model's over the fixture.
func statusClass(_ status: Int) -> String {
    switch status {
    case 200..<300: return "2xx"
    case 300..<400: return "3xx"
    case 400..<500: return "4xx"
    case 500..<600: return "5xx"
    default: return "other"
    }
}
```

The seven statuses $200$, $200$, $201$, $404$, $200$, $304$, $500$ fall as $4$ in `2xx`, $1$ in `3xx`, $1$ in `4xx` and $1$ in `5xx`, with $0$ in the discard on this fixture. The discard is not dead code awaiting a code: $199$ and $600$ both land in `other`, which is the model's boundary check — $299$ stays `2xx` and $300$ opens `3xx` — and a status below the first band or at the top band's excluded end has nowhere else to go, so the default says so plainly.

**Answer:** classes $4$–$1$–$1$–$1$ over the fixture, discards at $199$ and $600$ — asserted in the model.

## The Swift in this lesson
<!-- bite: 10119b7a-e95a-43c1-8662-afa8daea6829 -->

1. **Entries are values, refusals are nil**: a struct carries the five fields, and `parseLine` returns `nil` for the garbled line — an expected miss reported in the optionals shape, never force-unwrapped and never thrown for data.
2. **One pass aggregates, sorted ranks once**: a single dictionary walk totals $5465$ bytes over $7$ entries, then an eager `sorted(by:)` ranks $5$ paths with `/menu` at $4652$ first and no deferred walk hiding behind it.
3. **Gathered, not continued**: the struct is Point's lesson, the nil is [[languages/08-swift/02-values-references-and-optionals|lesson 02]]'s, the `compactMap` is [[languages/08-swift/07-closures-and-collections|lesson 07]]'s, the exhaustive switch is [[languages/08-swift/05-enums-and-pattern-matching|lesson 05]]'s — stated per mechanism, with the capstone's own contract (CLF boundaries, $7$ and $1$ over the fixture) given above them.

## Common pitfalls and traps
<!-- bite: 906bd1fa-90a5-4e2c-b9b1-dc082cc3f937 -->

1. **Splitting the whole line on spaces first.** The timestamp contains a space inside its brackets, so a naive token split shifts every later field. The fragment searches for boundaries — host space, the two quotes — and splits only the request and tail, where spaces mean what they should.
2. **Throwing, or force-unwrapping, on the garbled line.** A malformed log line is data, not a failure of the programme. Returning `nil` keeps the expected miss on the cheap path; a force-unwrap there converts one bad line into a crash, the accidental-nil failure optionals exist to prevent.
3. **Making the entry a class.** An entry is five fields of values with no identity beyond them; a struct copies cheaply into the aggregate walk and compares by value. A class per line invites shared mutation the tally never wants and a retain count per entry for nothing.
4. **Forgetting the discard arm.** Without `default: return "other"`, a status of $199$ or $600$ has no arm — the compiler's exhaustiveness working as designed. Thank it, name the discard's meaning, and keep the named bands checked.

## Check your understanding
<!-- bite: 4625835d-327d-42ec-9b1c-4532bbe80715 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e63ed168" -->
   On fixture line $1$, the status field begins at character position $64$. What put it there?

   - [ ] Splitting the whole line on spaces extracts it as the eighth token
   - [x] Finding the closing quote at position $62$, then stepping past the quote and one space to $64$
   - [ ] Counting $72$ characters back from the end of the line

   <details><summary>Answer</summary>

   The closing-quote search. Line $1$ is $72$ characters long with quotes at $43$ and $62$; the tail begins just past the closing quote, where `200 2326` stands from $64$.

   </details>

2. <!-- q: exact id="404ebc62" answer="1" -->
   The parser refuses the fixture's last line by returning `nil`. Over $8$ lines, how many lines are refused in the model?

   <details><summary>Answer</summary>

   $1$ — $7$ valid entries and $1$ refused, the `nil` return of `parseLine` standing in for absence rather than any error.

   </details>

3. <!-- q: gap id="7c87d193" answers="other" -->
   A status of $600$ matches no range arm of `statusClass`. It lands in the default arm, which returns `___`.

   <details><summary>Answer</summary>

   `other` — the same arm takes $199$ below the first band; the discard is the classification for everything unlisted.

   </details>

4. <!-- q: open id="10797495" -->
   Why is `LogEntry` a struct here rather than a class? Answer in terms of copying, identity and equality.

   <details><summary>Answer</summary>

   Model answer: an entry is five fields of values with no identity beyond them, so copying into the walk is cheap and correct in the Point lesson's shape, there is no heap object per line to reference-count, and two entries with equal fields are interchangeable values — where a class would compare by reference and invite shared mutation the aggregate never wants.

   </details>

5. <!-- q: mcq id="cce3ddf4" -->
   The ranking is produced with `sorted(by:)`. When does its sorting work happen?

   - [ ] Each time the ranked array is read, deferred like a query
   - [x] Once, at the `sorted(by:)` call, which materialises the ranking
   - [ ] Never, until a path table is printed to the console

   <details><summary>Answer</summary>

   Once, at the call. Swift's `sorted` is eager: it walks and returns a finished array, so reading the ranking again costs no second walk — the contrast with a deferred query is the lesson's point.

   </details>

6. <!-- q: exact id="95d6f45e" answer="5465" -->
   The fixture's seven valid entries serve $2326$, $612$, $48$, $153$, $2326$, $0$ and $0$ bytes. Their modelled total is `___`? Type the number.

   <details><summary>Answer</summary>

   $5465$ — $2326 + 612 = 2938$, $2938 + 48 = 2986$, $2986 + 153 = 3139$, $3139 + 2326 = 5465$, then two zeros change nothing.

   </details>

## Check your understanding: worked problems
<!-- bite: ba17bae4-df65-45e2-99da-801626bc476e -->

1. <!-- q: exact id="73077213" answer="5264" -->
   Host `127.0.0.1` appears on lines $1$, $2$ and $5$ with byte counts $2326$, $612$ and $2326$. Its modelled byte total is `___`? Type the number.

   <details><summary>Answer</summary>

   $5264$ — $2326 + 612 = 2938$, then $2938 + 2326 = 5264$.

   </details>

2. <!-- q: exact id="e1a7d144" answer="4652" -->
   Path `/menu` is hit three times serving $2326$, $2326$ and $0$ bytes. Its modelled byte total is `___`? Type the number.

   <details><summary>Answer</summary>

   $4652$ — $2326 + 2326 = 4652$, then $4652 + 0 = 4652$.

   </details>

3. <!-- q: gap id="80a28a87" answers="4xx" -->
   `statusClass` is called with $418$. The first matching arm is the $400$ band, which returns `___`.

   <details><summary>Answer</summary>

   `4xx` — $400 \le 418 < 500$, so the third range arm matches before the default is considered.

   </details>

4. <!-- q: open id="107ce509" -->
   A ninth fixture line arrives: `10.0.0.2 - - [10/Oct/2024:13:55:43 +0000] "GET /beans HTTP/1.1" 200 612`. Predict, before running anything: the valid count, the new `/beans` byte total, and the day's total bytes.

   <details><summary>Answer</summary>

   Model answer: valid lines rise to $8$ with refused still $1$; `/beans` doubles its single hit, $612 + 612 = 1224$; the day's total becomes $5465 + 612 = 6077$. The ranking's second place is unchanged in kind — `/beans` at $1224$ still trails `/menu` at $4652$ — and host `10.0.0.2` rises to $201 + 612 = 813$ bytes.

   </details>

## Practice — independent task
<!-- bite: b1dac98a-5efa-4f73-acc4-500f8693880d -->

1. Extend the fixture on paper with the ninth line from the check above, then state the new host total for `10.0.0.2` and whether `/beans` overtakes any ranked path — predicting counts first, as the capstone contract requires.
2. Write the parse loop that feeds the aggregate on your own machine: read lines, call `parseLine` on each, collect the non-nil entries, and count the refused — deciding yourself where the skipped value in the aggregate is earned, since the contract fixes the value ($1$ on this fixture) but not the line that produces it. The range spellings in the fragment are the contract; the position steps on a real `String` are your filling-in.

**Done when** the parse and aggregate stand as your own fragments composed from the named snippets, the modelled fixture aggregates $7$ valid entries totalling $5465$ bytes with $1$ refused, the ranking should print `/menu` $4652$ first and `/salad` $0$ last, and every number you quoted came from tracing the fixture by hand before the code agreed with it.

## Gathering, stated plainly — and why there is no tree here
<!-- bite: 16295abb-6762-4481-9067-c9618e6fd1be -->

There is deliberately no "Your project so far" tree in this lesson, and the reason is the honest one: the spine was threaded by named snippets, not built as files. A tree would fabricate a folder of programmes that no lesson created and no machine misran — the profile snippet, Point, Node, Person, Apartment, Greeter and `LoadState` exist as named snippets in their lessons, not as files a learner typed into one project. When your own machine holds the filling-in, your own folder is the tree; this page's map is the gathering list instead: the entry struct from Point ([[languages/08-swift/02-values-references-and-optionals|lesson 02]]), the nil refusal from optionals ([[languages/08-swift/02-values-references-and-optionals|lesson 02]]), the `compactMap` boundary from closures and collections ([[languages/08-swift/07-closures-and-collections|lesson 07]]), the exhaustive status switch from `LoadState` ([[languages/08-swift/05-enums-and-pattern-matching|lesson 05]]), and the dictionary walk those four make possible. Nothing was smuggled in unnamed, and nothing pretends to have been built here.

## Tradeoffs, limits and extensions
<!-- bite: 507316f5-be43-49ac-8f97-bb2867d8e612 -->

The parse chooses boundary searches over splitting the whole line and pays string conversions only at the entry boundary — the modelled trade, stated rather than measured, since no `swiftc` on the authoring machine ran this code: every count here ($7$ valid, $1$ refused, $5465$ bytes, positions $9$, $43$, $62$, $64$) is asserted in the diagram model, and the Swift fragments are what the programme should do. The one-pass aggregate spends two dictionaries to avoid a second walk — memory for enumeration, the standard exchange — and the eager ranking pays its comparisons once at the `sorted` call rather than per read. Extensions deferred on the record: timestamp parsing beyond skipping the bracketed field, streaming a large log line by line from disk rather than holding the line array, and virtual-host fields — each a later contract, none needed to prove this assembly.

## Before moving on
<!-- bite: c83fbdec-f4ad-4fd8-82ad-f2480c14588c -->

Logwatch parses and aggregates: $8$ lines in, $7$ typed entries counted, $5465$ bytes ranked. Parsing is only the front half — the report those totals belong in does not exist yet, and neither does any fetching beyond the log file itself.

**Next:** [[languages/08-swift/14-capstone-2-logwatch-swift-fetch-and-report|14 — Capstone 2: Fetching and Reporting]]. Fetching three summaries concurrently through an actor-isolated fetcher and writing the report atomically need the aggregate you now hold, and the atomic write needs file habits stated one step beyond anything the spine modelled.

## Related
<!-- bite: caff50a1-ab0a-4e71-9d9e-822066f16ccd -->
- [[languages/08-swift/02-values-references-and-optionals|values, references and optionals]] — the struct and the nil refusal
- [[languages/08-swift/07-closures-and-collections|closures and collections]] — the `compactMap` boundary and eager `sorted`
- [[languages/08-swift/05-enums-and-pattern-matching|enums and pattern matching]] — the exhaustive status switch
- [[languages/08-swift/12-interop-and-performance|interop and performance]] — the modelled-count honesty this capstone inherits

## About this lesson
<!-- bite: 1ba40ae9-7730-4ce9-b28d-4f06289afd0f -->

- **Not run yet:** no Swift compiler exists on the authoring machine (one bounded recheck: `which swift swiftc` found nothing; `/usr/bin/swift*`, `/opt/swift*/usr/bin/swiftc` and `~/.swiftly/bin/swift` do not exist; nothing was installed or downloaded), so every programme above is what it should print or return when compiled, modelled in `scripts/diagrams/swift_course.py` (line $1$ host ending at position $9$, quotes at $43$ and $62$, status from $64$; line $4$ length $73$ with status from $66$; $7$ valid and $1$ refused; total bytes $5465$; hosts at $5264$, $201$ and $0$; paths ranked `/menu` $4652$, `/beans` $612$, `/missing` $153$, `/orders` $48$, `/salad` $0$; status classes $4$–$1$–$1$–$1$ with discards at $199$ and $600$) — asserted there before drawing, not observed Swift behaviour, and the picture is labelled modelled, not measured. The character positions are the model's ASCII indices: Swift `String` position spellings in the fragments are written-not-run compositions of spine shapes from [[languages/08-swift/02-values-references-and-optionals|lesson 02]], [[languages/08-swift/05-enums-and-pattern-matching|lesson 05]] and [[languages/08-swift/07-closures-and-collections|lesson 07]], labelled as such on the page, and the position arithmetic on a learner's machine is the filling-in the contract leaves open. No line was sliced by a Swift runtime, no dictionary aggregated by a compiled programme, and no output observed. A LIVE-style queue entry for this subject puts the quote searches and the $5465$ total first among this lesson's risks on the first real compile-and-run.
- **Level:** Advanced. Capstone 1 of 3 in [[languages/08-swift/index|Swift]]: the independent assembly begins — parse and aggregate gathered from the named-snippet thread. `[reference]` — from the pre-conversion notes (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Swift subject's pre-conversion lessons 01–12 and subject page (reference, Aug 2026).
