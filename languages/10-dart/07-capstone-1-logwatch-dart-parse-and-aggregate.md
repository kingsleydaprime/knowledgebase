---
id: a22dfd3f-69cc-4c00-ae00-84fc25bf42b8
---

# Capstone 1: Logwatch-Dart — Parsing and Aggregating

**Logwatch-dart is this subject's capstone: a small Dart tool that parses a web access log, aggregates it, fetches stub-fed summaries, and writes its report atomically.**

## Before you start
<!-- bite: 18bc76c9-4c05-458e-899c-1f9d1046c465 -->

You should have [[languages/10-dart/01-installing-and-setting-up-dart|lesson 01]]–[[languages/10-dart/06-tooling-and-codegen|lesson 06]] complete: the hello and greet programs from [[languages/10-dart/01-installing-and-setting-up-dart|01]], the maybe snippet and records from [[languages/10-dart/02-types-and-null-safety|02]], the `User` and users collection snippets from [[languages/10-dart/03-classes-and-collections|03]], the fetch, stream and isolate snippets from [[languages/10-dart/04-async-and-isolates|04]], the sealed `Result` and test-group snippets from [[languages/10-dart/05-testing-and-errors|05]], and the `freezed` and JSON shapes from [[languages/10-dart/06-tooling-and-codegen|06]]. Every programme in those lessons was written-not-run, and this capstone keeps the same honesty exactly.

After this lesson you will be able to:

1. Locate the host, quoted request, status and bytes fields of one CLF line, and say which searches find each boundary.
2. Parse a line into a record entry through a null-returning fragment, and count valid against refused lines over a fixture.
3. Aggregate parsed entries in one walk by host and by path with `fold` and `groupBy` shapes, then order the paths by bytes served.
4. Classify status codes with a `switch` expression over ranges, including the discard arm for unlisted codes.

This capstone gathers, it does not continue a folder: the course threaded by named snippets rather than one cumulative project, and logwatch-dart gathers those named mechanisms into one independent programme, as the JavaScript and Swift capstones gathered theirs before it. The filling-in — above all the position arithmetic on your own machine — is left to you by contract.

## What logwatch-dart is
<!-- bite: d531740a-1a5d-4da1-b6ee-567cf5c95f39 -->

Remember where [[languages/10-dart/06-tooling-and-codegen|lesson 06]] left the subject: the toolchain round complete, ending with code generation named as the tax Dart pays for having no macros, and the beast-tier phase named as what comes next with no Dart capstone yet existing. A capstone is that promise kept — one larger programme, given by contract, assembled from everything taught so far rather than walked through step by step. But what does logwatch-dart actually do? It reads a file of web access log lines in the common log format, turns each well-formed line into a typed record entry, counts traffic by host and by path in a single pass, orders the paths by bytes served, and — in the next two capstone lessons — fetches stub-fed names through `Future.wait`, sums bytes across an isolate copy boundary, writes its report by temp-and-rename, tests itself on paper, and prices its own report-building shapes in modelled counts. This first capstone lesson builds the front half: the parse and the aggregate.

## Think of it like this
<!-- bite: 7402d2e5-be63-4649-bc01-64e3a3e14b98 -->

Think of a market gatekeeper with a tally book. Lorries roll past one by one, each with its load written on the side in chalk: who sent it, what it carries, whether it was let through, and how heavy it is. The gatekeeper tallies as they pass — so many from each sender, so much weight of each kind of goods — and at the end of the day the heaviest goods can be listed first. One lorry arrives with its chalk smeared beyond reading; the gatekeeper notes "refused" and waves the next one through, rather than stopping the whole market over one bad sign.

**Where the analogy stops working.** A tally book remembers counts a human wrote down, while the maps here hold pairs a programme updates by rule — and a garbled line is not refused by judgement but by a parser whose refusal rule you write in Step 1, returning null. The gatekeeper also never searches: the boundary searches that find each field inside the line are the programme's own, traced below by character position in the model.

## Where we stopped
<!-- bite: 0497e327-d43a-47ae-8827-f1d111c7657b -->

The course threaded by named snippets, reached by name and never by one cumulative folder: the hello and greet programs from [[languages/10-dart/01-installing-and-setting-up-dart|lesson 01]], the maybe snippet from [[languages/10-dart/02-types-and-null-safety|lesson 02]], the `User` and users collection snippets from [[languages/10-dart/03-classes-and-collections|lesson 03]], the fetch and isolate snippets from [[languages/10-dart/04-async-and-isolates|lesson 04]], the sealed `Result` and test-group snippets from [[languages/10-dart/05-testing-and-errors|lesson 05]], and the `freezed` and JSON snippets from [[languages/10-dart/06-tooling-and-codegen|lesson 06]]. Logwatch-dart needs those mechanisms at once, on text that arrives as lines. This lesson states that honestly: logwatch-dart is a new programme assembled on paper from fragments composing the snippet thread — no files are built by this lesson, nothing was run on the authoring machine, and outputs are what each fragment should print or return, modelled in `scripts/diagrams/dart_course.py`.

## Terms used in this lesson
<!-- bite: 80dc80ea-404d-4bf3-b1ff-5a44cd3a9ee1 -->

1. **Common log format (CLF)**: The standard web access-log line shape. Each line names the host, two placeholder fields, a timestamp in brackets, the quoted request (`METHOD path protocol`), the status code and the bytes served. The first field and the last two are the ones this capstone reads.
2. **Capstone**: A larger build at the end of a subject that assembles everything taught into one programme, with a contract given and the filling-in left to the learner. A capstone proves independent assembly where the spine taught by guided steps.
3. **Record entry**: This capstone's entry shape, a Dart record of five fields — host, method, path, status, bytes. A record, in [[languages/10-dart/02-types-and-null-safety|lesson 02]]'s shape: a small value with no identity beyond its fields, destructured where it is read.
4. **Null refusal**: A parse that returns null for a line it cannot read, the nullable type doing the refusing. The garbled line is an expected miss reported as absence, in the maybe snippet's shape — never a bang assertion, never a thrown trap for data.

## Terms used in this lesson: the shapes
<!-- bite: d482a505-3247-4bf8-bdae-574346b66a5a -->

5. **One-pass aggregate**: A single walk over the entries that updates every running total as it goes, so no second enumeration is ever needed. Each entry lands once and updates its host and path counters together.
6. **Ranked order**: The path table sorted by bytes served, largest first, decided by a comparison you state once. Dart's `sort` walks and materialises its result at the call — there is no deferred query here to re-run silently, and a lazy `Iterable` must be materialised with `toList()` before its order can be read, as [[languages/10-dart/03-classes-and-collections|lesson 03]] taught.
7. **Gathering**: Taking a mechanism from a named snippet into the capstone programme — copied in shape, renamed where the new programme's words differ, and credited where it came from. Gathering is stated per mechanism below; nothing arrives by inheritance from a snippet that was never a project.

## Step 1: the fixture
<!-- bite: 159ef7ac-62fd-4f84-80af-933a923e075c -->

Put the eight-line fixture in a file your programme will read — on your machine, in the filling-in this lesson leaves open — and read line $1$ by character position before writing any Dart:

```text
127.0.0.1 - - [10/Oct/2024:13:55:36 +0000] "GET /menu HTTP/1.1" 200 1000
127.0.0.1 - - [10/Oct/2024:13:55:37 +0000] "GET /beans HTTP/1.1" 200 500
10.0.0.2 - - [10/Oct/2024:13:55:38 +0000] "POST /orders HTTP/1.1" 201 100
10.0.0.2 - - [10/Oct/2024:13:55:39 +0000] "GET /missing HTTP/1.1" 404 50
127.0.0.1 - - [10/Oct/2024:13:55:40 +0000] "GET /menu HTTP/1.1" 200 1000
192.168.1.5 - - [10/Oct/2024:13:55:41 +0000] "GET /salad HTTP/1.1" 304 0
10.0.0.2 - - [10/Oct/2024:13:55:42 +0000] "GET /menu HTTP/1.1" 500 0
garbage line without fields
```

The last line is deliberately garbled: a parser that cannot refuse it has no refusal rule at all. On line $1$, whose length is $72$ characters in the model, the host ends at the first space, position $9$; the quoted request sits between the quote characters at positions $43$ and $62$; the status field begins at position $64$ — Worked example 1 traces all three, asserted in the model. These positions are the Python model's character indices for ASCII text; the Dart fragment below uses searches rather than counting to them, and the position spellings on a real machine are your filling-in.

## Step 1 continued: the entry and its refusal
<!-- bite: 2f06a505-44bd-4dcb-80fd-2dc800f9e823 -->

The entry shape and the null-returning parse, as a labelled fragment composing [[languages/10-dart/02-types-and-null-safety|lesson 02]]'s records with [[languages/10-dart/03-classes-and-collections|lesson 03]]'s collection habits — written not run, and the two quote searches are its stated steps:

```dart
// Fragment — written not run; should return a record entry or null per line.
typedef LogEntry = ({String host, String method, String path, int status, int bytes});

LogEntry? parseLine(String line) {
  final firstSpace = line.indexOf(' ');
  final openQuote = line.indexOf('"');
  if (firstSpace < 0 || openQuote < 0) return null;
  final closeQuote = line.indexOf('"', openQuote + 1);
  if (closeQuote < 0) return null;
  final host = line.substring(0, firstSpace);
  final request = line.substring(openQuote + 1, closeQuote).split(' ');
  final tail = line.substring(closeQuote + 1).trim().split(' ');
  if (request.length != 3 || tail.length != 2) return null;
  final status = int.tryParse(tail[0]);
  final bytes = int.tryParse(tail[1]);
  if (status == null || bytes == null) return null;
  return (host: host, method: request[0], path: request[1],
          status: status, bytes: bytes);
}
```

## Step 1 continued: the refusal, read
<!-- bite: 0295493f-c17a-45da-bb63-95e3b1cf98d9 -->

**Done when** the fragment stands as written, the parser should accept $7$ of the fixture's $8$ lines and refuse the garbled one with null rather than a crash, and you can point at each boundary search and name the character position it finds on line $1$: first space at $9$, quotes at $43$ and $62$, status field from $64$. Where a search fails, the guard returns null on that same line — the refusal is the happy path's neighbour, not an unwinding. The fragment's index spellings are composed from the snippet thread and labelled as such: no line was sliced by a Dart runtime here, and on your machine the search steps are the filling-in the contract leaves to you.

## Seeing the pipeline
<!-- bite: fe94e126-5559-44b2-9711-7892ac25f8ce -->

The whole front half of the capstone in one flow, with the fixture's modelled counts on the nodes:

![The logwatch-dart pipeline traced as a labelled model: eight log lines enter the parser and seven valid entries come out while one garbled line is refused as null, the one pass aggregate totals 2650 bytes over seven entries with menu leading at 2000 across five paths, hosts total 2500 and 150 and 0, and status classes fall four in the 200 band and one each in the 300 and 400 and 500 bands](images/dt-capstone-pipeline.svg)

Read it top to bottom: lines in, entries out or refused, one aggregate walk, paths ordered by size. The fetch and the atomic report are the next capstone's work and are not drawn here; this picture is the parse half only, labelled modelled on its nodes.

## Step 2: one pass, two maps
<!-- bite: e2df8a5d-7546-40c0-816f-a21b8e3ededd -->

Aggregate with the parse feeding it — the nulls drop out at the boundary, and one walk updates both tables, with a `fold` earning the day's total and `groupBy` from `package:collection` earning the same groupings as a cross-check:

```dart
// Fragment — written not run; totals below are the model's, on the fixture.
final entries = lines.map(parseLine).whereType<LogEntry>().toList();
final byHost = <String, (int count, int bytes)>{};
final byPath = <String, (int count, int bytes)>{};
for (final entry in entries) {
  final h = byHost[entry.host] ?? (0, 0);
  byHost[entry.host] = (h.$1 + 1, h.$2 + entry.bytes);
  final p = byPath[entry.path] ?? (0, 0);
  byPath[entry.path] = (p.$1 + 1, p.$2 + entry.bytes);
}
final totalBytes = entries.fold<int>(0, (sum, e) => sum + e.bytes);
final skipped = lines.length - entries.length;
```

## Step 2: reading the totals
<!-- bite: a4a7f3fb-541b-4c43-93b2-76ff7fac158f -->

**Done when** the aggregate over the fixture should hold $3$ hosts — `127.0.0.1` with $3$ requests and $2500$ bytes, `10.0.0.2` with $3$ and $150$, `192.168.1.5` with $1$ and $0$ — and $5$ paths with `/menu` leading at $3$ requests and $2000$ bytes, with the skipped count at $1$ and the `fold` total at $2650$. That last check is your filling-in to verify on your machine: the contract fixes its modelled value, and the fragment shows one way to earn it from the walk itself. Every number quoted came from tracing the fixture in the model before the fragment was written to match it.

## Step 2 continued: ordering the paths
<!-- bite: 104fd458-3561-4592-bf94-aece7fcd79aa -->

Order the path table by bytes descending — the sorting runs once, at the call, and materialises the ranking:

```dart
// Fragment — written not run; should rank /menu first at 2000 bytes.
final ranked = byPath.entries.toList()
  ..sort((a, b) => b.value.$2.compareTo(a.value.$2));
for (final row in ranked) {
  print('${row.key} ${row.value.$2}');
}
```

**Done when** the programme should print `/menu` first at $2000$ bytes, then `/beans` at $500$, `/orders` at $100$, `/missing` at $50$ and `/salad` at $0$ — $5$ lines, $5$ paths, one modelled day total of $2650$ bytes behind them. Unlike a lazy `Iterable` left unmaterialised, there is no second enumeration hiding a second walk waiting to surprise you: `sort` pays its comparisons at the call, and the ranking it returns is a finished list you may read as often as you like.

## Worked example 1: line 1 by positions
<!-- bite: c14d2313-93ff-4782-9aa9-028dc2f4e3a5 -->

Parsing `127.0.0.1 - - [10/Oct/2024:13:55:36 +0000] "GET /menu HTTP/1.1" 200 1000`, whose length is $72$ characters, one search at a time:

| Step | Search | Position found | Field named |
|---|---|---|---|
| Host | first space | $9$ | positions $0$ to $9$: `127.0.0.1` |
| Request open | first quote | $43$ | — |
| Request close | next quote after $44$ | $62$ | positions $44$ to $62$: `GET /menu HTTP/1.1` |
| Status | after close quote and one space | $64$ | positions $64$ onward: `200 1000` |

**Answer:** host ending at $9$, request content between $43$ and $62$, status field beginning at $64$, bytes field $1000$ — asserted in the model. Line $4$ shifts the searches because its host is one character shorter and its path is three characters longer than `/menu`'s: length $72$, first quote at $42$, status `404 50` from $66$. In Dart these are search results on string indices; the integer positions are the model's way of naming where each search lands on ASCII text.

## Worked example 2: the aggregate totals
<!-- bite: ab569a2b-3265-47bf-937f-9dcdf935c7ab -->

The seven valid entries, added into the maps one at a time:

1. **Hosts.** `127.0.0.1` gathers $1000$, then $1000 + 500 = 1500$, then $1500 + 1000 = 2500$ bytes across $3$ requests. `10.0.0.2` gathers $100$, then $100 + 50 = 150$, then $150 + 0 = 150$ across $3$. `192.168.1.5` holds $1$ request at $0$ bytes.
2. **Paths.** `/menu` gathers $1000 + 1000 = 2000$, then $2000 + 0 = 2000$ across $3$ hits. The rest are single hits: `/beans` $500$, `/orders` $100$, `/missing` $50$, `/salad` $0$.
3. **The day's total.** $2500 + 150 = 2650$, then $2650 + 0 = 2650$ bytes in all, over $7$ valid lines with $1$ refused — the same $2650$ the `fold` earns entry by entry.

**Answer:** $2650$ bytes total, host leaders $2500$ and $150$, path leader `/menu` at $2000$ — asserted in the model, one addition per line.

## Worked example 3: status classes
<!-- bite: 7947c719-db6b-4d7c-b717-aafe4fdf2e1b -->

Classify each valid entry's status with a `switch` expression over ranges, in the shape [[languages/10-dart/02-types-and-null-safety|lesson 02]]'s exhaustiveness teaches — named bands first, discard last:

```dart
// Fragment — written not run; counts below are the model's over the fixture.
String statusClass(int status) => switch (status) {
      >= 200 && < 300 => '2xx',
      >= 300 && < 400 => '3xx',
      >= 400 && < 500 => '4xx',
      >= 500 && < 600 => '5xx',
      _ => 'other',
    };
```

## Worked example 3 continued: reading the classes
<!-- bite: cb7fc8d0-f0b5-480a-8f28-bd717ca7b765 -->

The seven statuses $200$, $200$, $201$, $404$, $200$, $304$, $500$ fall as $4$ in `2xx`, $1$ in `3xx`, $1$ in `4xx` and $1$ in `5xx`, with $0$ in the discard on this fixture. The discard is not dead code awaiting a code: $199$ and $600$ both land in `other`, which is the model's boundary check — $299$ stays `2xx` and $300$ opens `3xx` — and a status below the first band or at the top band's excluded end has nowhere else to go, so the discard says so plainly. The same grouping cross-checks as a `groupBy` over the entries, modelled at $4$–$1$–$1$–$1$, and by method at $6$ `GET` against $1$ `POST`.

**Answer:** classes $4$–$1$–$1$–$1$ over the fixture, discards at $199$ and $600$ — asserted in the model.

## The Dart in this lesson
<!-- bite: 3f1b3916-cd3f-4b06-b2d4-e259f01adb72 -->

1. **Entries are records, refusals are null**: a record carries the five fields, and `parseLine` returns null for the garbled line — an expected miss reported in the maybe shape, never bang-asserted and never thrown for data.
2. **One pass aggregates, `sort` ranks once**: a single map walk totals $2650$ bytes over $7$ entries, then a materialised `sort` ranks $5$ paths with `/menu` at $2000$ first and no lazy re-walk hiding behind it.
3. **Gathered, not continued**: the record is [[languages/10-dart/02-types-and-null-safety|lesson 02]]'s, the null refusal is the maybe snippet's, the `toList()` materialisation and `groupBy` are [[languages/10-dart/03-classes-and-collections|lesson 03]]'s, the exhaustive switch is [[languages/10-dart/02-types-and-null-safety|lesson 02]]'s sealed habit — stated per mechanism, with the capstone's own contract (CLF boundaries, $7$ and $1$ over the fixture) given above them.

## Common pitfalls and traps
<!-- bite: 32199ac0-f458-4fae-a3be-de71505ec0a6 -->

1. **Splitting the whole line on spaces first.** The timestamp contains a space inside its brackets, so a naive token split shifts every later field. The fragment searches for boundaries — host space, the two quotes — and splits only the request and tail, where spaces mean what they should.
2. **Throwing, or bang-asserting, on the garbled line.** A malformed log line is data, not a failure of the programme. Returning null keeps the expected miss on the cheap path; a bang assertion there converts one bad line into a crash, the accidental-null failure null safety exists to prevent.
3. **Reading a lazy pipeline without materialising it.** `map` and `whereType` run nothing until iterated, as [[languages/10-dart/03-classes-and-collections|lesson 03]] counted — $0$ closure calls before materialising. Forgetting `toList()` leaves an empty-seeming walk, not a wrong total you can debug from the output.
4. **Forgetting the discard arm.** Without `_ => 'other'`, a status of $199$ or $600$ has no arm — the compiler's exhaustiveness working as designed for the ranged switch. Thank it, name the discard's meaning, and keep the named bands checked.

## Check your understanding
<!-- bite: 8296a4b7-edc1-4a62-987b-1fd7b8c92cb5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4633dce0" -->
   On fixture line $1$, the status field begins at character position $64$. What put it there?

   - [ ] Splitting the whole line on spaces extracts it as the eighth token
   - [x] Finding the closing quote at position $62$, then stepping past the quote and one space to $64$
   - [ ] Counting $72$ characters back from the end of the line

   <details><summary>Answer</summary>

   The closing-quote search. Line $1$ is $72$ characters long with quotes at $43$ and $62$; the tail begins just past the closing quote, where `200 1000` stands from $64$.

   </details>

2. <!-- q: exact id="add5f145" answer="1" -->
   The parser refuses the fixture's last line by returning null. Over $8$ lines, how many lines are refused in the model?

   <details><summary>Answer</summary>

   $1$ — $7$ valid entries and $1$ refused, the null return of `parseLine` standing in for absence rather than any error.

   </details>

3. <!-- q: gap id="74f51b90" answers="other" -->
   A status of $600$ matches no range arm of `statusClass`. It lands in the discard arm, which returns `___`.

   <details><summary>Answer</summary>

   `other` — the same arm takes $199$ below the first band; the discard is the classification for everything unlisted.

   </details>

4. <!-- q: open id="1a7a7256" -->
   Why is `LogEntry` a record here rather than a hand-written class with equality and `copyWith`? Answer in terms of fields, copying and what [[languages/10-dart/06-tooling-and-codegen|lesson 06]] generates.

   <details><summary>Answer</summary>

   Model answer: an entry is five fields of values with no behaviour beyond them, so a record carries them with no class declared, destructuring reads them where they are used, and there is no equality or copying burden to generate — where a class would invite the [[languages/10-dart/03-classes-and-collections|lesson 03]] identity-equality problem and the [[languages/10-dart/06-tooling-and-codegen|lesson 06]] `freezed` tax for members the aggregate never calls.

   </details>

5. <!-- q: mcq id="6ea294d4" -->
   The ranking is produced by materialising the entries and calling `sort`. When does its sorting work happen?

   - [ ] Each time the ranked list is read, deferred like a lazy `Iterable`
   - [x] Once, at the `sort` call, which materialises the ranking
   - [ ] Never, until a path table is printed to the console

   <details><summary>Answer</summary>

   Once, at the call. `sort` is eager: it walks and returns a finished list, so reading the ranking again costs no second walk — the contrast with the lazy pipeline [[languages/10-dart/03-classes-and-collections|lesson 03]] counted is the lesson's point.

   </details>

6. <!-- q: exact id="b48fe658" answer="2650" -->
   The fixture's seven valid entries serve $1000$, $500$, $100$, $50$, $1000$, $0$ and $0$ bytes. Their modelled total is `___`? Type the number.

   <details><summary>Answer</summary>

   $2650$ — $1000 + 500 = 1500$, $1500 + 100 = 1600$, $1600 + 50 = 1650$, $1650 + 1000 = 2650$, then two zeros change nothing.

   </details>

## Check your understanding: worked problems
<!-- bite: 759cd558-e859-4df4-b992-67b88e776ad6 -->

1. <!-- q: exact id="95dbdf0b" answer="2500" -->
   Host `127.0.0.1` appears on lines $1$, $2$ and $5$ with byte counts $1000$, $500$ and $1000$. Its modelled byte total is `___`? Type the number.

   <details><summary>Answer</summary>

   $2500$ — $1000 + 500 = 1500$, then $1500 + 1000 = 2500$.

   </details>

2. <!-- q: exact id="edc03164" answer="2000" -->
   Path `/menu` is hit three times serving $1000$, $1000$ and $0$ bytes. Its modelled byte total is `___`? Type the number.

   <details><summary>Answer</summary>

   $2000$ — $1000 + 1000 = 2000$, then $2000 + 0 = 2000$.

   </details>

3. <!-- q: gap id="6a5d2ecd" answers="4xx" -->
   `statusClass` is called with $418$. The first matching arm is the $400$ band, which returns `___`.

   <details><summary>Answer</summary>

   `4xx` — $400 \le 418 < 500$, so the third range arm matches before the discard is considered.

   </details>

4. <!-- q: open id="f83bf21a" -->
   A ninth fixture line arrives: `10.0.0.2 - - [10/Oct/2024:13:55:43 +0000] "GET /beans HTTP/1.1" 200 500`. Predict, before running anything: the valid count, the new `/beans` byte total, and the day's total bytes.

   <details><summary>Answer</summary>

   Model answer: valid lines rise to $8$ with refused still $1$; `/beans` doubles its single hit, $500 + 500 = 1000$; the day's total becomes $2650 + 500 = 3150$. The ranking's second place is unchanged in kind — `/beans` at $1000$ still trails `/menu` at $2000$ — and host `10.0.0.2` rises to $150 + 500 = 650$ bytes.

   </details>

## Practice — independent task
<!-- bite: dec00c72-8514-4eda-880e-112656e2acbb -->

1. Extend the fixture on paper with the ninth line from the check above, then state the new host total for `10.0.0.2` and whether `/beans` overtakes any ranked path — predicting counts first, as the capstone contract requires.
2. Write the parse loop that feeds the aggregate on your own machine: read lines, call `parseLine` on each, collect the non-null entries with `whereType` and `toList()`, and count the refused — deciding yourself where the skipped value in the aggregate is earned, since the contract fixes the value ($1$ on this fixture) but not the line that produces it. The search spellings in the fragment are the contract; the position steps on a real string are your filling-in.

**Done when** the parse and aggregate stand as your own fragments composed from the named snippets, the modelled fixture aggregates $7$ valid entries totalling $2650$ bytes with $1$ refused, the ranking should print `/menu` $2000$ first and `/salad` $0$ last, and every number you quoted came from tracing the fixture by hand before the code agreed with it.

## Gathering, stated plainly — and why there is no tree here
<!-- bite: 0028d392-e113-4cdc-ad57-160ce453ac63 -->

There is deliberately no "Your project so far" tree in this lesson, and the reason is the honest one: the spine was threaded by named snippets, not built as files. A tree would fabricate a folder of programmes that no lesson created and no machine ran — the syntax snippet, greet, the maybe snippet, `User`, the fetch and isolate snippets, the sealed `Result` and the `freezed` shapes exist as named snippets in their lessons, not as files a learner typed into one project. When your own machine holds the filling-in, your own folder is the tree; this page's map is the gathering list instead: the record entry from [[languages/10-dart/02-types-and-null-safety|lesson 02]], the null refusal from the maybe snippet, the materialised pipeline and `groupBy` from [[languages/10-dart/03-classes-and-collections|lesson 03]], the exhaustive switch from [[languages/10-dart/02-types-and-null-safety|lesson 02]]'s sealed habit, and the map walk those four make possible. Nothing was smuggled in unnamed, and nothing pretends to have been built here.

## Tradeoffs, limits and extensions
<!-- bite: 34a2ac61-443c-4443-b0b8-1444a90bc9b8 -->

The parse chooses boundary searches over splitting the whole line and pays string conversions only at the entry boundary — the modelled trade, stated rather than measured, since no Dart toolchain on the authoring machine ran this code: every count here ($7$ valid, $1$ refused, $2650$ bytes, positions $9$, $43$, $62$, $64$) is asserted in the diagram model, and the Dart fragments are what the programme should do. The one-pass aggregate spends two maps to avoid a second walk — memory for enumeration, the standard exchange — and the materialised ranking pays its comparisons once at the `sort` call rather than per read. Extensions deferred on the record: timestamp parsing beyond skipping the bracketed field, streaming a large log line by line from disk rather than holding the line list, and virtual-host fields — each a later contract, none needed to prove this assembly.

## Before moving on
<!-- bite: 3887b79a-2f41-47ee-b6ac-ff8cd212e67c -->

Logwatch-dart parses and aggregates: $8$ lines in, $7$ typed entries counted, $2650$ bytes ranked. Parsing is only the front half — the report those totals belong in does not exist yet, and neither does any fetching beyond the log file itself.

**Next:** [[languages/10-dart/08-capstone-2-logwatch-dart-fetch-and-report|08 — Capstone 2: Fetching and Reporting]]. Fetching three stub-fed names through `Future.wait` and writing the report atomically need the aggregate you now hold, and the atomic write needs file habits stated one step beyond anything the spine modelled.

## Related
<!-- bite: 564f179f-61f4-44af-a065-26b25d8f4763 -->
- [[languages/10-dart/02-types-and-null-safety|types and null safety]] — the record entry and the null refusal
- [[languages/10-dart/03-classes-and-collections|classes and collections]] — the materialised pipeline, `fold` and `groupBy`
- [[languages/10-dart/06-tooling-and-codegen|tooling and codegen]] — why the entry is a record, not a generated class

## About this lesson
<!-- bite: d4e25a94-c909-4349-b897-4bd78f4518ab -->

- **Not run yet:** no Dart or Flutter toolchain exists on the authoring machine (one bounded recheck: `which dart flutter` found nothing; `/opt/flutter/bin/dart`, `~/flutter/bin/dart`, `~/.pub-cache/bin/dart` and `/usr/lib/dart/bin/dart` do not exist; nothing was installed or downloaded), so every programme above is what it should print or return when compiled, modelled in `scripts/diagrams/dart_course.py` (line $1$ host ending at position $9$, quotes at $43$ and $62$, status from $64$; line $4$ first quote at $42$ with status `404 50` from $66$; $7$ valid and $1$ refused; total bytes $2650$; hosts at $2500$, $150$ and $0$; paths ranked `/menu` $2000$, `/beans` $500$, `/orders` $100$, `/missing` $50$, `/salad` $0$; status classes $4$–$1$–$1$–$1$ with discards at $199$ and $600$; methods $6$ `GET` and $1$ `POST`) — asserted there before drawing, not observed Dart behaviour, and the picture is labelled modelled, not measured. The character positions are the model's ASCII indices: Dart string spellings in the fragments are written-not-run compositions of thread shapes from [[languages/10-dart/02-types-and-null-safety|lesson 02]] and [[languages/10-dart/03-classes-and-collections|lesson 03]], labelled as such on the page, and the position arithmetic on a learner's machine is the filling-in the contract leaves open. No line was sliced by a Dart runtime, no map aggregated by a compiled programme, and no output observed. A LIVE-style queue entry for this subject puts the quote searches and the $2650$ total first among this lesson's risks on the first real compile-and-run.
- **Level:** Advanced. Capstone 1 of 3 in [[languages/10-dart/index|Dart]]: the independent assembly begins — parse and aggregate gathered from the named-snippet thread. `[reference]` — read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence, and Dart-for-Flutter depth stays in the mobile track.
- **Sources:** the Dart subject's [[languages/10-dart/01-installing-and-setting-up-dart|lesson 01]]–[[languages/10-dart/06-tooling-and-codegen|lesson 06]] and subject page (reference, Aug 2026).
