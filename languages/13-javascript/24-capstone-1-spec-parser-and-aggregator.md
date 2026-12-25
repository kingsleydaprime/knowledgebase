---
id: 10c72adb-9d28-4f9c-8a13-067dea2286df
---

# Capstone 1: Spec, Parser and Aggregator

**Logwatch-js is a small Node programme: parse access logs, aggregate them, fetch named URLs with a bound, and write the report atomically.**

## Before you start
<!-- bite: 2c89f0f0-66d5-4e5e-9d11-7d55a56f05d1 -->

You should be able to run `.mjs` files and record `node --version` from [[languages/13-javascript/01-installing-and-setting-up-javascript|01 — Installing and Setting Up JavaScript]], slice and `split` strings from [[languages/13-javascript/05-strings|05 — Strings]], sort with an explicit comparator from [[languages/13-javascript/08-arrays-and-their-caveats|08 — Arrays and Their Caveats]], and keep counters in a `Map` from [[languages/13-javascript/18-maps-sets-and-weak-collections|18 — Maps, Sets and Weak Collections]].

After this lesson you will be able to:

1. State logwatch-js's input, output and refusal cases as a written spec before writing code.
2. Parse a line of the Common Log Format into one frozen entry object, and count — never crash on — a malformed line.
3. Aggregate entries into totals, status classes, top paths and unique IPs in one pass.
4. Run an interim version end to end on the sample log and check its printed totals against your own prediction.

Study route: read the spec and the everyday picture, write your prediction for the sample log, then build Steps 1 to 5 in order, running each step before the next. Stop after the interim run; fetching, the atomic report and the tests are the next lesson's work.

## What logwatch-js is
<!-- bite: bb3340e6-1190-4f2b-a81e-b233b3a6640c -->

Until now every lesson built one mechanism and proved it in a scratch file: a coercion ladder here, an event-loop puzzle there, each finished and left behind. This capstone does the opposite. It gathers those standalone experiments into one named programme with a spec, a folder that stays on disk, and files the next two lessons keep editing. This lesson builds the first half — the spec, the parser and the aggregator, printing to the terminal. The next lesson adds bounded fetching, the atomic report file and the test suite; the last lesson measures the result and ships it.

## Think of it like this
<!-- bite: 671ae950-fc00-486b-973b-a0a4a94a2fa6 -->

Think of the night-duty officer at a busy depot, reading the gate log. Every entry gets copied into the duty book in the same handwriting: who came, what they took, whether they were let through. A smudged line is not a crisis; it gets marked "unreadable" and the count moves on, because one bad line at night must never stop the book being finished by morning. At the end of the shift the officer can say how many vehicles passed, how many lines were smudged, and which gate was busiest.

**Where the analogy stops working.** The officer decides what a smudged line looks like by looking at it. The programme decides by one fixed pattern matched against the whole line, and that pattern can only enforce decisions somebody already wrote down — which is why the spec comes before the code.

## Where we stopped
<!-- bite: 41bd2690-1e73-4f86-bd21-7413f1f26ae2 -->

Honest shape first: the creation course taught by standalone experiments rather than one project spine, so `js-lab/` holds one scratch file per lesson idea — puzzle files from [[languages/13-javascript/16-the-event-loop|lesson 16]], promise probes from [[languages/13-javascript/17-promises-and-async-await|lesson 17]], exercise files from lessons 22 and 23 — with no single programme running through them. This capstone gathers those experiments into one programme instead of pretending they were one all along. You start a fresh folder, `logwatch-js/`, in the same working area as `js-lab/`, and nothing in `js-lab/` is edited or deleted. The earlier files stay as the record of how each mechanism was learned; the capstone is where they assemble.

## Terms used in this lesson
<!-- bite: 855b0d9f-7f4f-4346-8e5a-b0a17b28e5a9 -->

1. **Access log**: The file a web server appends one line to per request. Each line records who asked, when, for what, what the server answered, and how many bytes it sent.
2. **Common Log Format (CLF)**: The standard shape of those lines: host, identity, user, a timestamp in square brackets, the quoted request line, a three-digit status, and a byte count or a dash. Logwatch-js parses exactly this shape and nothing wider.
3. **Malformed line**: A line that is not in CLF shape — truncated, hand-edited, or from another format. Logwatch-js counts malformed lines and carries on; it never throws on one.
4. **Aggregate**: To fold many entries into running totals in a single pass, without keeping every entry's facts beyond what the totals need.
5. **Status class**: The first digit of the three-digit status, written like `2xx`. It groups answers by kind: `2xx` served, `3xx` redirected, `4xx` the client's fault, `5xx` the server's.

## Terms used in this lesson: the spec and the pattern
<!-- bite: a2b4c8c1-58d0-4867-9d8e-aa3f2a9c4d11 -->

6. **Spec**: The written contract before code — inputs, outputs, and the refusal cases (what gets skipped, what gets counted, what is an error). The parser's pattern is the spec made executable.
7. **Pattern**: A regular expression: a template a string either matches whole or does not. The caps are `^` (start) and `$` (end); `\S` means any non-space character, `\d` any digit.
8. **Capture group**: A bracketed part of the pattern, `(...)`, whose matched text can be read back by position. Each field of a log line becomes one group.
9. **Frozen entry**: A parsed line turned into an object with `Object.freeze`, so no later code can quietly rewrite history. Assigning to it in strict module code throws instead.

## Step 1: Write the spec before the code
<!-- bite: 74de2b18-9a03-4c61-b8e5-3f7a1d2e90b4 -->

Every earlier lesson could afford to discover its contract by running. A programme that grows across three lessons cannot. Create `logwatch-js/` and write this spec into `logwatch-js/SPEC.md` first, one screen, no code:

```text
logwatch-js — spec v1
Input:  one or more CLF access-log files (UTF-8, named explicitly).
Output (v1): a summary printed to stdout. Malformed lines are counted,
  never fatal. A missing input file is an error (exit non-zero, banner).
Counts: valid lines, malformed lines, bytes served ('-' counts as 0),
  unique IPs, per-status-class totals, top-5 paths (ties by path).
Later (spec v2, next lesson): --url summaries fetched concurrently with
  a bound, and the same summary written as a report file atomically.
Refusals: unknown flags are usage errors; unparseable LINES are data
  (counted), unparseable FILES are the caller's error (reported).
```

**Done when** the spec file exists and names the CLF shape, the counted-not-fatal rule for malformed lines, and the v2 additions as later work — before any `.mjs` file is written.

## Step 2: The sample log, and your prediction
<!-- bite: c19e5a72-4d88-4a03-9f21-6b3c8d07e5a9 -->

Create `data/sample.log` inside `logwatch-js/` — eight lines, one of them deliberately not a log line, one with a dash for its byte count:

```text
203.0.113.7 - frank [10/Oct/2024:13:55:36 +0000] "GET /index.html HTTP/1.1" 200 2326
198.51.100.9 - - [10/Oct/2024:13:56:01 +0000] "GET /a.css HTTP/1.1" 200 845
203.0.113.7 - frank [10/Oct/2024:13:56:40 +0000] "GET /missing HTTP/1.1" 404 153
192.0.2.44 - - [10/Oct/2024:13:57:02 +0000] "POST /login HTTP/1.1" 302 -
203.0.113.7 - frank [10/Oct/2024:13:57:31 +0000] "GET /index.html HTTP/1.1" 200 2326
this line is not a log line and must be counted, not crash the run
198.51.100.9 - - [10/Oct/2024:13:58:10 +0000] "GET /api/items HTTP/1.1" 500 87
192.0.2.44 - - [10/Oct/2024:13:59:44 +0000] "GET /index.html HTTP/1.1" 200 2326
```

Before building anything, write your prediction: valid lines, malformed lines, bytes served, unique IPs. The worked run below checks it.

**Done when** you have a written prediction for all four numbers. (The run will show $7$ valid, $1$ malformed, $8063$ bytes, $3$ unique IPs. Do not peek until you have yours.)

## Seeing the whole pipeline
<!-- bite: 8f14d6a3-2b77-4e09-a1c5-5d9b0e37f246 -->

The shape the three lessons build, in one picture. This lesson builds the left half; the right half arrives next lesson.

![Logwatch-js pipeline: access-log files feed a parser that yields a frozen entry or a malformed marker per line, an aggregator folds them into totals, status classes, top paths and unique IPs, then bounded URL fetching and an atomic report writer complete the programme in the next lesson](images/js-capstone-pipeline.svg)

Read it left to right: files in, one item per line out of the parser (entry or malformed marker), one summary out of the aggregator. Everything after that summary is the next lesson's half of the same pipeline.

## Step 3: `logwatch/parser.mjs` — part 1: the pattern and the match
<!-- bite: d5a7c910-63e2-4b18-8f04-2a6d91c573be -->

Create `logwatch/parser.mjs`. The pattern encodes the CLF shape: anchored with `^` and `$` so the *whole* trimmed line must match, one capture group per field. The byte count allows `-`, CLF's dash for "no body sent".

```js
const LOG_PATTERN =
  /^(\S+) \S+ \S+ \[([^\]]+)\] "(\S+) (\S+) (\S+)" (\d{3}) (\d+|-)$/;

export function parseLine(line) {
  const match = LOG_PATTERN.exec(line.trim());
  if (match === null) {
    return null;
  }
  const [, ip, timestamp, method, path, protocol, statusText, bytesText] =
    match;
  return Object.freeze({
```

**Done when** you can point at the two anchors and say which sample word would break the match if it were appended to a good line.

## Step 3: `logwatch/parser.mjs` — part 2: the frozen entry
<!-- bite: 0e83b157-71c9-4d52-a604-9b2f6e81d430 -->

Continue the same file with the rest of `parseLine`. A non-match returns `null` rather than throwing — the spec's counted-not-fatal rule as code. The dash branch converts `-` to the number $0$, and `Object.freeze` seals the entry: a parsed line is a fact, and later code reads it or ignores it, never edits it.

```js
    ip,
    timestamp,
    method,
    path,
    protocol,
    status: Number(statusText),
    nbytes: bytesText === "-" ? 0 : Number(bytesText),
  });
}
```

**Done when** calling `parseLine` on the sample's sixth line by hand returns `null`, while the first line returns an entry with `status` $200$ and `nbytes` $2326$.

## Step 3: `logwatch/parser.mjs` — part 3: text into entries
<!-- bite: b46fd208-5c19-4a73-9e07-3d81f5a2c694 -->

Finish the file with `parseText`, which turns a whole file's text into one item per line. Splitting text that ends with a newline leaves a final empty string that was never a line, so it is popped before mapping — the one place the trailing newline is accounted for, instead of every caller re-explaining it. The file is now complete.

```js

export function parseText(text) {
  const lines = text.split("\n");
  if (lines[lines.length - 1] === "") {
    lines.pop();
  }
  return lines.map((line) => parseLine(line));
}
```

**Done when** `logwatch/parser.mjs` exists complete, and the sample text maps to eight items: seven entries and one `null`.

## Step 4: `logwatch/aggregate.mjs` — part 1: the counters
<!-- bite: 93e1a6f4-08bd-4c27-b5e9-7a2d03f16c58 -->

Create `logwatch/aggregate.mjs`. `summarise` folds entries in one pass with `Map` counters. The seen-IP list is deliberately slow this lesson. A `null` entry increments only the malformed count.

```js
export function summarise(entries) {
  const summary = {
    total: 0,
    malformed: 0,
    bytesTotal: 0,
    byStatusClass: new Map(),
    byPath: new Map(),
    uniqueIps: 0,
  };
  const seenIps = [];
  for (const entry of entries) {
    if (entry === null) {
      summary.malformed += 1;
      continue;
    }
```

**Done when** you can say which fields grow during the pass, and which one settles only at the end.

## Step 4: `logwatch/aggregate.mjs` — part 2: folding each entry
<!-- bite: 5d92c7b1-36a4-4e80-9c15-81f0a264d739 -->

Continue the function. Each valid entry bumps the total, the bytes, and two `Map` counters — `(map.get(key) ?? 0) + 1` creates on first sight. The IP line scans the seen list linearly for every entry: note it, and leave it for now.

```js
    summary.total += 1;
    summary.bytesTotal += entry.nbytes;
    const statusClass = `${Math.floor(entry.status / 100)}xx`;
    summary.byStatusClass.set(
      statusClass,
      (summary.byStatusClass.get(statusClass) ?? 0) + 1,
    );
    summary.byPath.set(entry.path, (summary.byPath.get(entry.path) ?? 0) + 1);
    if (!seenIps.includes(entry.ip)) {
      seenIps.push(entry.ip);
    }
  }
  summary.uniqueIps = seenIps.length;
  return summary;
}

```

**Done when** you can trace one sample entry through all five updates in order: total, bytes, status class, path, seen-IP check.

## Step 4: `logwatch/aggregate.mjs` — part 3: top paths
<!-- bite: e71b3f09-24d6-49a8-b317-6029c5d84a71 -->

Finish the file with `topPaths`. The comparator is explicit in both halves: count descending, then path ascending — never the default string sort, and never count alone, which would leave ties unstable. The file is now complete.

```js
export function topPaths(summary, limit = 5) {
  return [...summary.byPath.entries()]
    .sort((a, b) => {
      if (b[1] !== a[1]) {
        return b[1] - a[1];
      }
      if (a[0] < b[0]) {
        return -1;
      }
      if (a[0] > b[0]) {
        return 1;
      }
      return 0;
    })
    .slice(0, limit);
}
```

**Done when** the four-way tie at count $1$ in the sample resolves alphabetically (`/a.css` before `/login`), so the printed order is stable run to run.

## Step 5: `logwatch.mjs` — part 1: arguments and reading
<!-- bite: 2a64d8e5-91f3-4b07-8d62-5c1e790ab423 -->

Create the interim command at `logwatch-js/logwatch.mjs`. It is deliberately small — the next lesson replaces it in full. For now it takes log-file names, and no files is a usage error with exit code $2$.

```js
import { readFile } from "node:fs/promises";
import { summarise, topPaths } from "./logwatch/aggregate.mjs";
import { parseText } from "./logwatch/parser.mjs";

const USAGE = "usage: node logwatch.mjs <log-file>...";

export async function main(argv) {
  const paths = argv.filter((arg) => !arg.startsWith("--"));
  if (paths.length === 0) {
    console.error(USAGE);
    return 2;
  }
```

**Done when** you can say why the no-files case returns $2$ instead of throwing into the `catch` below.

## Step 5: `logwatch.mjs` — part 1 continued: reading the files
<!-- bite: c47e8b21-05d3-4a96-83f0-19b6d52a7e04 -->

Continue inside `main`: read each named file as UTF-8 and collect every entry into one array.

```js
  try {
    const entries = [];
    for (const path of paths) {
      const text = await readFile(path, "utf8");
      entries.push(...parseText(text));
    }
```

## Step 5: `logwatch.mjs` — part 2: printing the summary
<!-- bite: 70c5e19a-4b26-4d91-ae58-3f0d72b5c618 -->

Continue with the aggregation and printing. Status classes sort by name, so `2xx` always prints before `3xx`.

```js
    const summary = summarise(entries);
    console.log(`sources: ${paths.join(", ")}`);
    console.log(`valid lines: ${summary.total}`);
    console.log(`malformed lines: ${summary.malformed}`);
    console.log(`bytes served: ${summary.bytesTotal}`);
    console.log(`unique IPs: ${summary.uniqueIps}`);
    const classes = [...summary.byStatusClass.entries()]
      .sort((a, b) => (a[0] < b[0] ? -1 : 1))
      .map(([name, count]) => `${name}=${count}`)
      .join(" ");
    console.log(`status classes: ${classes}`);
    console.log("top paths:");
    for (const [path, count] of topPaths(summary)) {
      console.log(`  ${String(count).padStart(6)}  ${path}`);
    }
```

**Done when** you have predicted, line by line, what this chunk prints for the sample log — before the file is finished. That prediction is Step 6's check.

## Step 5: `logwatch.mjs` — part 3: errors and the entry guard
<!-- bite: f381ab26-6d04-4c93-b720-95e1a647d2b5 -->

Finish the file. A missing input file lands in the `catch` and returns $1$: unparseable *files* are the caller's error, while unparseable *lines* were data. The guard runs `main` only when this file was invoked, so tests can import it freely. The file is now complete.

```js
    return 0;
  } catch (error) {
    console.error(`logwatch: ${error.message}`);
    return 1;
  }
}

const isMain =
  process.argv[1] !== undefined &&
  import.meta.url === new URL(`file://${process.argv[1]}`).href;
if (isMain) {
  process.exitCode = await main(process.argv.slice(2));
}
```

**Done when** `logwatch.mjs` exists complete and you can explain the guard's job in one sentence: importable without side effects, runnable as a command.

## Step 6: Run it, and check your prediction
<!-- bite: 08d47c13-1b95-43e6-a372-6f2e58c490d6 -->

From `logwatch-js/`, with Node recording its version first:

```bash
node --version
node logwatch.mjs data/sample.log
```

What it printed here (Node `v26.13.1`):

```text
sources: data/sample.log
valid lines: 7
malformed lines: 1
bytes served: 8063
unique IPs: 3
status classes: 2xx=4 3xx=1 4xx=1 5xx=1
top paths:
       3  /index.html
       1  /a.css
       1  /api/items
       1  /login
       1  /missing
```

## Seeing your prediction checked
<!-- bite: e056c0b2-3110-4135-ac3d-c572c95c1651 -->

The pipeline picture again, now with your run's numbers on it: seven valid lines and one malformed, $8063$ bytes, three unique IPs.

![Logwatch-js pipeline with the sample run totals: the parser yields seven frozen entries and one malformed marker, the aggregator reports 8063 bytes and 3 unique IPs](images/js-capstone-pipeline.svg)

## Step 6: The byte check, one operation per line
<!-- bite: 5f4ce8dd-c07a-468d-93ed-0a472ae110e1 -->

Compare the run with your Step 2 prediction. The byte total, each line changing exactly one thing:

$$\begin{aligned}
\text{total} &= 2326 + 845 &&\text{(add the first two)} \\
\text{total} &= 3171 &&\text{(add)} \\
\text{total} &= 3171 + 153 &&\text{(add the third)} \\
\text{total} &= 3324 &&\text{(add)} \\
\text{total} &= 3324 + 0 &&\text{(the dash counts as 0)} \\
\text{total} &= 3324 &&\text{(add)} \\
\text{total} &= 3324 + 2326 &&\text{(add the fifth valid line)} \\
\text{total} &= 5650 &&\text{(add)} \\
\text{total} &= 5650 + 87 &&\text{(add the sixth)} \\
\text{total} &= 5737 &&\text{(add)} \\
\text{total} &= 5737 + 2326 &&\text{(add the seventh)} \\
\text{total} &= 8063 &&\text{(add)}
\end{aligned}$$

Eight lines in, $7 + 1$ accounted for; three distinct IPs. If a number disagrees, find which line before continuing — that check *is* the exercise.

**Done when** the run matches your prediction, or you have named the line where it did not.


## The JavaScript in this lesson
<!-- bite: 46bf09d3-85a2-4b31-8e67-1c3d90a2f547 -->

1. **Anchored pattern with capture groups**: `^...$` plus `(...)` groups turns the CLF spec into one executable test per line, and `exec` returning `null` — not throwing — is the malformed case.
2. **`Object.freeze` on entries**: a parsed line cannot be edited later, in strict module code by throwing. Facts stay facts.
3. **`Map` counters with `?? 0`**: `(map.get(key) ?? 0) + 1` creates on first sight and increments after, with no `has` pre-check and no race, because nothing awaits between the read and the write.
4. **Explicit sort comparators**: count descending, then path ascending by `<`/`>` — the [[languages/13-javascript/08-arrays-and-their-caveats|lesson 08]] string-default sort, deliberately refused.
5. **Top-level `await` and the `isMain` guard**: `.mjs` entry files may await at top level, and comparing `import.meta.url` to the invoked file's URL keeps import side-effect-free.
6. **`process.exitCode`**: setting the code and letting the loop drain ends the process with that code, instead of killing queued work mid-flight.

## Common pitfalls and traps
<!-- bite: 19e6a3c8-42d5-4a97-b306-5f8c71d294a6 -->

1. **Throwing on a malformed line.** One bad line must become a count, not a crash. `parseLine` returns `null`; `summarise` decides what a `null` means. A parser that throws turns a dirty log into no report at all.
2. **Dropping the anchors.** Without `^` and `$`, a line with trailing junk matches its valid prefix and silently loses the rest. Whole line, or it did not parse.
3. **Forgetting the dash.** CLF writes `-` for zero bytes, and `Number("-")` is `NaN`, which would poison every total after it. The `0` branch is spec, not decoration.
4. **Counting the trailing newline as a line.** `text.split("\n")` on text ending in a newline yields a final empty string. `parseText` pops exactly that one; a blank line in the middle still counts malformed, which is correct.
5. **Default-sorting the top paths.** `[path, count]` pairs sort as strings by default, and count-only comparators leave ties unstable. Both halves of the comparator are load-bearing.
6. **Mutating a frozen entry in a test.** Assignments to frozen objects throw in strict code. If a test needs a different entry, parse a different line.

## Check your understanding
<!-- bite: b2c81f74-57a0-4e93-9d46-2a7f105c8e39 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ff0d2009" -->
   A ninth sample line is `10.0.0.1 - - [10/Oct/2024:14:00:00 +0000] "GET /index.html HTTP/1.1" 200 100 trailing`. What does logwatch-js count it as?

   - [ ] A valid line, because the prefix matched
   - [x] A malformed line — the pattern is anchored to the whole line
   - [ ] An exception that stops the run

   <details><summary>Answer</summary>

   Malformed. The closing `$` requires the pattern to consume the entire trimmed line, so `parseLine` returns `null` and the line is counted. Without the anchors it would have been accepted with its trailing word silently ignored — exactly the silent-truncation bug the spec forbids.

   </details>

2. <!-- q: exact id="66b3a8c3" answer="8063" -->
   The sample log's byte counts over its seven valid lines are $2326, 845, 153, -, 2326, 87, 2326$. How many bytes does the summary report?

   <details><summary>Answer</summary>

   $\text{total} = 2326 + 845$ (add the first two)

   $\text{total} = 3171$ (add)

   $\text{total} = 3171 + 153$ (add the third)

   $\text{total} = 3324$ (add)

   $\text{total} = 3324 + 0$ (the dash counts as $0$)

   $\text{total} = 3324$ (add)

   $\text{total} = 3324 + 2326$ (add the fifth)

   $\text{total} = 5650$ (add)

   $\text{total} = 5650 + 87$ (add the sixth)

   $\text{total} = 5737$ (add)

   $\text{total} = 5737 + 2326$ (add the seventh)

   $\text{total} = 8063$ (add)

   $\mathbf{8063}$ bytes — matching the Step 6 run.

   </details>

3. <!-- q: gap id="c21c992b" answers="malformed" -->
   In `summarise`, an entry that `=== null` increments only the `___` count and nothing else.

   <details><summary>Answer</summary>

   `malformed`. The `null` sentinel is the parser's not-a-log-line marker; counting it (and only counting it) is the whole branch.

   </details>

## Check your understanding: three more
<!-- bite: 58331033-e547-4c8f-ac9c-525270ca6461 -->

Try these before opening an answer.

1. <!-- q: mcq id="5be7e558" -->
   Why is each entry passed through `Object.freeze` at parse time?

   - [ ] Frozen objects parse faster
   - [x] A parsed line is a fact; later code reads it, and accidental edits throw in strict code instead of rewriting totals quietly
   - [ ] Freeze makes the pattern anchored

   <details><summary>Answer</summary>

   The second. Freezing states the entry's immutability where it is created, so no aggregator bug or test helper can rewrite a line after counting began.

   </details>

2. <!-- q: open id="9405fb05" -->
   `parseText` pops a single trailing empty string after splitting. What goes wrong if it does not, and what still counts malformed afterwards?

   <details><summary>Answer</summary>

   Without the pop, every file ending in a newline — which is to say, every normal text file — gains one phantom malformed line that was never in the log. With the pop, a genuinely blank line in the middle of the file still reaches `parseLine` as an empty string, fails the anchored pattern, and counts malformed. The pop accounts for the file terminator, not for content.

   </details>

3. <!-- q: open id="c4408ba4" -->
   The spec was written before any code. Name one decision in the finished programme that the spec, not the coding, actually settled.

   <details><summary>Answer</summary>

   Any one of: malformed lines are counted, never fatal (that became `parseLine` returning `null`); a dash byte count is $0$ (the branch in `parseLine`); top-path ties break by path (the second half of the comparator); or a missing file is an error while a bad line is data (the `catch` returning $1$ versus the parser's `null`). Each was a sentence in `SPEC.md` before it was a line of code — that ordering is the lesson's point.

   </details>

## Check your understanding: worked problems
<!-- bite: d97a2e60-6f31-4b85-9c02-41e8b6a5d307 -->

Work each one before you open the answer.

1. <!-- q: exact id="9928cf60" answer="45" -->
   A log has $45$ lines: $42$ match CLF and $3$ do not. The summary's `total` and `malformed` read $42$ and $3$. How many lines were read in all?

   <details><summary>Answer</summary>

   $\text{read} = 42 + 3$ (valid plus malformed, put the values in)

   $\text{read} = 45$ (add)

   $45$ — every line is accounted for exactly once. That accounting is the spec's core promise.

   </details>

2. <!-- q: exact id="dbe8e1c6" answer="4" -->
   Status codes $200, 301, 404, 500, 204$ are aggregated. To how many distinct status classes do they contribute?

   <details><summary>Answer</summary>

   $\text{first} = 200 \to 2xx$ (first digit of the first code)

   $\text{set} = \{2xx\}$ (one class so far)

   $\text{set} = \{2xx, 3xx\}$ (add the class of $301$)

   $\text{set} = \{2xx, 3xx, 4xx\}$ (add the class of $404$)

   $\text{set} = \{2xx, 3xx, 4xx, 5xx\}$ (add the class of $500$)

   $\text{set} = \{2xx, 3xx, 4xx, 5xx\}$ ($204$ is already $2xx$, nothing added)

   $\text{distinct} = 4$ (count the set)

   $4$ — two of the five codes share the $2xx$ class.

   </details>

3. <!-- q: exact id="1094b677" answer="1260" -->
   Valid lines carry byte counts $512, -, 300, 448$. What does the summary report for bytes served?

   <details><summary>Answer</summary>

   $\text{total} = 512 + 0$ (the dash counts as $0$)

   $\text{total} = 512$ (add)

   $\text{total} = 512 + 300$ (add the third)

   $\text{total} = 812$ (add)

   $\text{total} = 812 + 448$ (add the fourth)

   $\text{total} = 1260$ (add)

   $1260$ bytes.

   </details>

4. <!-- q: gap id="f7e77532" answers="null|return null" -->
   `parseLine` reports a non-matching line by returning `___`, so the caller can count it instead of catching.

   <details><summary>Answer</summary>

   `null`. Returning a sentinel value keeps malformed lines as data flowing through the same pass as valid entries.

   </details>

## Practice — independent task
<!-- bite: 83ac4d16-2e60-4b79-a195-0d3f6c82b740 -->

In your `logwatch-js/`:

1. Copy `data/sample.log` to `data/mine.log` and append three lines of your own: one valid `POST` with a dash byte count, one line with trailing junk after a valid prefix, and one line missing the bracketed timestamp. Predict each line's classification *before* running.
2. Run `node logwatch.mjs data/mine.log` and check the three predictions against the printed totals, naming the anchor or group rule responsible for each refusal.

**Done when** all three lines are classified as predicted — valid-with-zero-bytes, malformed-for-trailing-junk, malformed-for-missing-timestamp — and the printed totals match your hand count.

## Your project so far
<!-- bite: 6b15e908-3a47-4d82-ae06-51c9b7f03d28 -->

`js-lab/` is unchanged, holding the earlier lessons' standalone experiments. The capstone folder now holds:

```text
logwatch-js/
├── SPEC.md                  ← the written contract, before any code
├── data/sample.log          ← eight lines: one malformed, one dash count
├── logwatch/parser.mjs      ← anchored CLF pattern, frozen entries, parseText
├── logwatch/aggregate.mjs   ← one-pass totals, list-scan IPs for now
└── logwatch.mjs             ← interim command: aggregate and print
```

## Tradeoffs, limits and extensions
<!-- bite: f02d9c84-57b1-4c36-9e84-21a5d703b6f0 -->

The pattern is deliberately narrow: CLF only, space-separated fields, a host token that may be a name or an address. Real servers also emit the combined variant with referrer and user-agent fields appended, and each such variant is a spec change first and a pattern change second — which is why the spec exists. Two honest limits of this stage: the interim command reads each file whole (`readFile` then `parseText`), so a log larger than memory is this version's ceiling, and the seen-IP list scan is $O(n \times u)$ in the worst case for $n$ entries and $u$ distinct IPs. Both are named here, measured or repaired in the lessons that follow — the streaming shape and the final lesson's timing pass among them.

## Before moving on
<!-- bite: 94b6a20f-4e85-4a19-bd63-08f27c51e3a6 -->

The spec is written, the sample is predicted and matched, and the left half of the pipeline runs end to end: files read in, every line classified (entry or malformed, never a crash), and one summary out with stable ordering. What the programme cannot yet do is everything the spec deferred — fetching URL summaries without flooding or freezing, writing the report so a crash cannot tear it, and proving all of it with tests that survive the next lesson's edits.

**Done when** `node logwatch.mjs data/sample.log` prints the Step 6 totals from your own prediction, and you can classify a fresh line as valid or malformed by naming the anchor or group rule it satisfies or breaks.

**Next:** [[languages/13-javascript/25-capstone-2-bounded-concurrent-fetch-and-atomic-report|25 — Capstone 2: Bounded Concurrent Fetch and Atomic Report]]. Bounded fetching against a local stub, the atomic report writer, and the `node:test` suite that locks the behaviour in.

## Related
<!-- bite: ac731e55-9d02-4f64-b531-72a8e4903d16 -->

- [[languages/13-javascript/05-strings|Strings]] — the text handling this parser builds on
- [[languages/13-javascript/18-maps-sets-and-weak-collections|Maps, Sets and Weak Collections]] — the counters behind the totals
- [[languages/13-javascript/21-the-caveats-collected|The Caveats Collected]] — the traps this programme must not fall into

## About this lesson
<!-- bite: 30e9a7c4-6b58-4d21-af97-14c805e963d2 -->

- **Run-verified:** the complete stage programme assembled from this lesson's steps (the scratch originals of `parser.mjs`, `aggregate.mjs` at its list-scan stage, the interim `logwatch.mjs` and the printed `data/sample.log`) was run on this machine during the capstone build, on Node `v26.13.1`; the printed totals ($7$ valid, $1$ malformed, $8063$ bytes, $3$ unique IPs, classes $4/1/1/1$, `/index.html` at $3$) are that run's output. The extraction re-check of the assembled programme as printed in these lessons is reported in the final capstone lesson.
- **Level:** Intermediate. **Covers:** Capstone part 1 of 3 — spec, CLF parser with one anchored pattern, one-pass aggregation, interim printed summary.
- **Reported, not run:** combined-log variants, and any real server's log — the sample is the lesson's own fixture, and your practice log is yours.
