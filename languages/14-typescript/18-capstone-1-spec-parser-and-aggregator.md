---
id: 69d7b743-d991-419d-b5c7-cc0f865f919c
---

# Capstone 1: Spec, Parser and Aggregator

**Logwatch-ts is a small typed Node programme: parse access logs into a discriminated union, aggregate them, fetch named URLs with a bound, and write the report atomically.**

## Before you start
<!-- bite: 5c563b3e-ca56-4dfa-bb26-62024067f011 -->

You need [[languages/14-typescript/15-tooling-emit-and-testing|15 — Tooling, Emit and Testing]] for the strict-plus-flags compile and the emitted-JavaScript test habit, discriminated unions and strict null checks from [[languages/14-typescript/06-unions-literals-and-null|06 — Unions, Literals and Null]], and narrowing control flow from [[languages/14-typescript/07-narrowing-and-control-flow|07 — Narrowing and Control Flow]]. The runtime behaviour underneath — strings, arrays, promises — is the [[languages/13-javascript/index|JavaScript course]]'s, and its version of this same programme is its capstone 1.

After this lesson you will be able to:

1. State logwatch-ts's input, output and refusal cases as a written spec before writing code.
2. Parse a line of the Common Log Format into one member of a `ParsedLine` union — an entry, or a malformed record — and never crash on a malformed line.
3. Aggregate entries into totals, status classes, top paths and unique IPs in one pass, narrowing the union by its `kind` tag at every step.
4. Run an interim version end to end under strict `tsc` and check its printed totals against your own prediction.

Study route: set up the folder, read the spec and the everyday picture, write your prediction for the sample log, then build Steps 1 to 6 in order, running each step before the next. Stop after the interim run; fetching, the atomic report and the tests are the next lesson's work.

## What logwatch-ts is
<!-- bite: 4a2767b2-f0f5-468e-a35b-a24da15725dd -->

Until now every lesson built one mechanism on the `menu-card` spine — a dishes file here, a prices file there, each compiling, each left at the state that lesson needed. This capstone does the opposite. It gathers those mechanisms into one named programme with a spec, a folder that stays on disk, and files the next two lessons keep editing. This lesson builds the first half — the spec, the typed parser and the aggregator, printing to the terminal. The next lesson adds bounded fetching, the atomic report file and the test suite; the last lesson measures the result and ships it.

## Think of it like this
<!-- bite: 0b8e66f8-2983-42fd-9445-7a9c6c0c7564 -->

Think of the night-duty officer at a busy depot, reading the gate log. Every entry gets copied into the duty book in the same handwriting: who came, what they took, whether they were let through. A smudged line is not a crisis; it gets marked "unreadable" and the count moves on, because one bad line at night must never stop the book being finished by morning. At the end of the shift the officer can say how many vehicles passed, how many lines were smudged, and which gate was busiest.

**Where the analogy stops working.** The officer decides what a smudged line looks like by looking at it. The programme decides by one fixed pattern matched against the whole line, and then stamps the result with a tag — `entry` or `malformed` — that every later reader is forced to check. The tag is a promise the checker enforces; the pattern is what earns it, which is why the spec comes before the code.

## Where we stopped
<!-- bite: 71bcdfd2-4889-467a-adc7-ec455e73370b -->

Honest shape first, because the capstone's job depends on it: the creation course did carry one project spine, `menu-card`, through its lessons — the project map in [[languages/14-typescript/index|the subject index]] shows its eight files, and every lesson's "Your project so far" tree grows that same folder. But no single runnable programme ever assembled those pieces end to end: each lesson's files prove its own mechanism and stop. So this capstone is an independent assembly, not a continuation — a fresh folder, `logwatch-ts/`, built from the mechanisms those lessons taught, proving they compose into one programme with a spec. Nothing in `menu-card` is edited or deleted.

You start the fresh folder now, beside wherever `menu-card` lives, with the pinned compiler and Node types from [[languages/14-typescript/01-installing-and-setting-up-typescript|lesson 01]].

## Terms used in this lesson
<!-- bite: e1b9fa17-7c0f-4cd2-9e5d-5f6026b66808 -->

1. **Access log**: The file a web server appends one line to per request. Each line records who asked, when, for what, what the server answered, and how many bytes it sent.
2. **Common Log Format (CLF)**: The standard shape of those lines: host, identity, user, a timestamp in square brackets, the quoted request line, a three-digit status, and a byte count or a dash. Logwatch-ts parses exactly this shape and nothing wider.
3. **Malformed line**: A line that is not in CLF shape — truncated, hand-edited, or from another format. Logwatch-ts counts malformed lines and carries on; it never throws on one.
4. **ParsedLine**: The discriminated union this parser returns per line — `LogEntry | MalformedLine`, tagged by `kind: "entry"` or `kind: "malformed"`. The aggregator narrows on that tag, so a malformed record can never be read as an entry.
5. **Aggregate**: To fold many entries into running totals in a single pass, without keeping every entry's facts beyond what the totals need.
6. **Status class**: The first digit of the three-digit status, written like `2xx`. It groups answers by kind: `2xx` served, `3xx` redirected, `4xx` the client's fault, `5xx` the server's.

## Terms used in this lesson: the spec and the pattern
<!-- bite: 920d1ef5-1a98-46be-b0b8-5dbb775d5f17 -->

7. **Spec**: The written contract before code — inputs, outputs, and the refusal cases (what gets skipped, what gets counted, what is an error). The parser's pattern is the spec made executable.
8. **Pattern**: A regular expression: a template a string either matches whole or does not. The caps are `^` (start) and `$` (end); `\S` means any non-space character, `\d` any digit.
9. **Capture group**: A bracketed part of the pattern, `(...)`, whose matched text can be read back by position. Each field of a log line becomes one group.

## Step 1: `logwatch-ts/` — the folder, package and tsconfig
<!-- bite: c746462f-9775-45c7-ab29-453c7573038a -->

Create `logwatch-ts/` and write `package.json` first. The pinned devDependencies are [[languages/14-typescript/01-installing-and-setting-up-typescript|lesson 01]]'s install; at run time the programme needs only Node's standard library.

```json
{
  "name": "logwatch-ts",
  "private": true,
  "type": "module",
  "scripts": {
    "build": "tsc",
    "check": "tsc --noEmit"
  },
  "devDependencies": {
    "@types/node": "20.19.43",
    "typescript": "5.9.3"
  }
}
```

**Done when** `package.json` exists with `"type": "module"` and both pinned devDependencies named.

## Step 1: `logwatch-ts/tsconfig.json` — strict, plus both flags
<!-- bite: 74a18fe9-cb3a-4199-a0cf-dff50531d43e -->

Write `tsconfig.json`: [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]]'s discipline in a new folder — `strict` plus both flagged options, and `NodeNext` settings matching the `.js` import extensions.

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "NodeNext",
    "moduleResolution": "NodeNext",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "noEmitOnError": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true,
    "outDir": "dist",
    "rootDir": "."
  },
  "include": ["src", "test", "scripts", "stub-server.ts"]
}
```

**Done when** the folder holds `package.json` and `tsconfig.json`, and `npx tsc --version` inside it prints the pinned compiler's version.

## Step 2: Write the spec before the code
<!-- bite: 0609e338-3d85-45ce-995f-b3987a80a7e7 -->

Every earlier lesson could afford to discover its contract by running. A programme that grows across three lessons cannot. Write this spec into `logwatch-ts/SPEC.md` first, one screen, no code:

```text
logwatch-ts — spec v1
Input:  one or more CLF access-log files (UTF-8, named explicitly).
Output (v1): a summary printed to stdout. Malformed lines are counted,
  never fatal. A missing input file is an error (exit non-zero, banner).
Counts: valid lines, malformed lines, bytes served ('-' counts as 0),
  unique IPs, per-status-class totals, top-5 paths (ties by path).
Later (spec v2, next lesson): --url summaries fetched concurrently with
  a bound, and the same summary written as a report file atomically.
Refusals: unknown flags are usage errors; unparseable LINES are data
  (counted), unparseable FILES are the caller's error (reported).
Types: every line becomes one discriminated ParsedLine: an entry with
  kind "entry", or a malformed record with kind "malformed". No line
  is trusted past the pattern, and no assertion labels unparsed text.
```

**Done when** the spec file exists and names the CLF shape, the counted-not-fatal rule for malformed lines, the union the parser returns, and the v2 additions as later work — before any `.ts` file is written.

## Step 3: `data/sample.log` — and your prediction
<!-- bite: a0d65c3f-537c-45bc-a59c-5166f40a149c -->

Create `data/sample.log` inside `logwatch-ts/` — eight lines, one of them deliberately not a log line, one with a dash for its byte count:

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
<!-- bite: df355793-c89f-4a3e-84f8-cfb59a7f1375 -->

The shape the three lessons build, in one picture. This lesson builds the left half; the right half arrives next lesson.

![The typed logwatch-ts pipeline: access-log files feed a parser that yields a discriminated union per line, an entry tagged entry or a malformed record tagged malformed, an aggregator folds them into 8063 bytes and 3 unique IPs over 7 valid and 1 malformed line, then bounded URL fetching and an atomic report writer complete the programme in the next lesson](images/ts-capstone-pipeline.svg)

Read it left to right: files in, one `ParsedLine` per line out of the parser, one summary out of the aggregator. Everything after that summary is the next lesson's half of the same pipeline.

## Step 4: `src/parser.ts` — part 1: the union and the pattern
<!-- bite: 0b94f453-362b-4250-b5dc-16f7661f98d3 -->

Create `src/parser.ts`. The pattern encodes the CLF shape: anchored with `^` and `$` so the *whole* trimmed line must match, one capture group per field. Below it, the two union members — the tag `kind` is the whole narrowing mechanism, so it comes first in each.

```ts
const LOG_PATTERN =
  /^(\S+) \S+ \S+ \[([^\]]+)\] "(\S+) (\S+) (\S+)" (\d{3}) (\d+|-)$/;

export interface LogEntry {
  kind: "entry";
  ip: string;
  timestamp: string;
  method: string;
  path: string;
  protocol: string;
  status: number;
  nbytes: number;
}
```

**Done when** you can point at the two anchors and say which sample word would break the match if it were appended to a good line.

## Step 4: `src/parser.ts` — part 2: the malformed member
<!-- bite: f63b0f8a-e20c-4632-881e-aed17d72968c -->

Continue the same file with the second union member and the union type itself. A malformed record carries the original line text — evidence, kept instead of thrown away, so a later report can show what was skipped.

```ts

export interface MalformedLine {
  kind: "malformed";
  line: string;
}

export type ParsedLine = LogEntry | MalformedLine;
```

**Done when** you can say, before any function exists, how code holding a `ParsedLine` asks which member it has — and why the checker can then refuse the other member's fields.

## Step 4: `src/parser.ts` — part 3: parseLine begins
<!-- bite: eb52d99d-9b49-48cb-9ec0-4066c38b61f7 -->

Continue with `parseLine`. A non-match returns a malformed record rather than throwing — the spec's counted-not-fatal rule as code.

```ts

export function parseLine(line: string): ParsedLine {
  const match = LOG_PATTERN.exec(line.trim());
  if (match === null) {
    return { kind: "malformed", line };
  }
  const [, ip, timestamp, method, path, protocol, statusText, bytesText] =
    match;
```

**Done when** you can predict the result for the sample's sixth line already: a malformed record, no throw.

## Step 4: `src/parser.ts` — part 3 continued: the group guard
<!-- bite: a8117a61-ca4c-4d8e-b595-5505b7b6d087 -->

With `noUncheckedIndexedAccess` on, each destructured group is honestly `string | undefined`; this guard tests every one before use, converting that honesty into plain strings the rest of the function can build on.

```ts
  if (
    ip === undefined ||
    timestamp === undefined ||
    method === undefined ||
    path === undefined ||
    protocol === undefined ||
    statusText === undefined ||
    bytesText === undefined
  ) {
    return { kind: "malformed", line };
  }
```

**Done when** you can name the one promise this chunk makes: past this guard, every group is a `string`.

## Step 4: `src/parser.ts` — part 4: the frozen entry
<!-- bite: 0c8772cd-e504-4030-864a-e1902f4e3a3a -->

Finish `parseLine`. The dash branch converts `-` to the number $0$, and `Object.freeze` seals the entry: a parsed line is a fact, and later code reads it or ignores it, never edits it. The annotation `LogEntry` is earned here — every field was just narrowed or converted — not asserted.

```ts
  const entry: LogEntry = Object.freeze({
    kind: "entry",
    ip,
    timestamp,
    method,
    path,
    protocol,
    status: Number(statusText),
    nbytes: bytesText === "-" ? 0 : Number(bytesText),
  });
  return entry;
}
```

**Done when** calling `parseLine` on the sample's sixth line by hand returns a malformed record, while the first line returns an entry with `status` $200$ and `nbytes` $2326$.

## Step 4: `src/parser.ts` — part 5: text into entries
<!-- bite: 98b00c52-e771-462b-a41f-3da94bca988b -->

Finish the file with `parseText`, which turns a whole file's text into one `ParsedLine` per line. Splitting text that ends with a newline leaves a final empty string that was never a line, so it is popped before mapping — the one place the trailing newline is accounted for. The file is now complete.

```ts

export function parseText(text: string): ParsedLine[] {
  const lines = text.split("\n");
  if (lines[lines.length - 1] === "") {
    lines.pop();
  }
  return lines.map((line) => parseLine(line));
}
```

**Done when** `src/parser.ts` exists complete, and the sample text maps to eight items: seven entries and one malformed record.

## Step 5: `src/aggregate.ts` — part 1: the counters
<!-- bite: abbb284a-e2bf-4141-ada3-0388c1a3bf9d -->

Create `src/aggregate.ts`. `summarise` folds a `readonly ParsedLine[]` in one pass with typed `Map` counters. The seen-IP list is deliberately slow this lesson; [[languages/14-typescript/20-capstone-3-tests-timing-and-shipping|lesson 20]] swaps it.

```ts
import type { ParsedLine } from "./parser.js";

export interface Summary {
  total: number;
  malformed: number;
  bytesTotal: number;
  byStatusClass: Map<string, number>;
  byPath: Map<string, number>;
  uniqueIps: number;
}
```

## Step 5: `src/aggregate.ts` — part 1 continued: the counters initialise
<!-- bite: f67e4675-f412-4a98-aee6-e3baa7273893 -->

Continue with `summarise` itself and its five zeroed counters.

```ts

export function summarise(entries: readonly ParsedLine[]): Summary {
  const summary: Summary = {
    total: 0,
    malformed: 0,
    bytesTotal: 0,
    byStatusClass: new Map<string, number>(),
    byPath: new Map<string, number>(),
    uniqueIps: 0,
  };
```

**Done when** you can say which fields grow during the pass, and which one settles only at the end.

## Step 5: `src/aggregate.ts` — part 1 continued: the tag test
<!-- bite: 9a06dcbe-a636-48b6-8422-1282acb49f77 -->

Continue inside the pass. A malformed record increments only the malformed count, narrowed by its `kind` tag.

```ts
  const seenIps: string[] = [];
  for (const entry of entries) {
    if (entry.kind === "malformed") {
      summary.malformed += 1;
      continue;
    }
```

**Done when** you can say which fields grow during the pass, and which one settles only at the end.

## Step 5: `src/aggregate.ts` — part 2: folding each entry
<!-- bite: de2bfa61-6994-4f62-8116-e3857d032c29 -->

Past the tag test the checker has narrowed `entry` to `LogEntry`, so its fields read with no assertion. `(map.get(key) ?? 0) + 1` creates on first sight, doing the flagged `undefined` work in the open; the IP line still scans the list — note it, leave it for now.

```ts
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

## Step 5: `src/aggregate.ts` — part 3: top paths
<!-- bite: b47f82d7-ab14-4e8f-a946-353518a408ca -->

Finish the file with `topPaths`. The comparator is explicit in both halves: count descending, then path ascending — never the default string sort, and never count alone, which would leave ties unstable.

```ts

export function topPaths(
  summary: Summary,
  limit = 5,
): ReadonlyArray<readonly [string, number]> {
  return [...summary.byPath.entries()]
    .sort((a, b) => {
      if (b[1] !== a[1]) {
        return b[1] - a[1];
      }
```

## Step 5: `src/aggregate.ts` — part 3 continued: the tie-break
<!-- bite: a90b108e-a29e-4a19-a2a8-c2875dbe9c6f -->

Continue the comparator: equal counts fall through to the path comparison, so ties resolve alphabetically and the printed order is stable run to run.

```ts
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

**Done when** the four-way tie at count $1$ in the sample resolves alphabetically (`/a.css` before `/login`), and the file is complete.

## Step 6: `src/logwatch.ts` — part 1: arguments and reading
<!-- bite: 154c59bd-c69e-4d46-9a20-3726e1fc4eb7 -->

Create the interim command at `logwatch-ts/src/logwatch.ts`. It is deliberately small — the next lesson replaces it in full. For now it takes log-file names, and no files is a usage error with exit code $2$.

```ts
import { readFile } from "node:fs/promises";
import { summarise, topPaths } from "./aggregate.js";
import { parseText } from "./parser.js";

const USAGE = "usage: node logwatch.mjs <log-file>...";

export async function main(argv: readonly string[]): Promise<number> {
  const paths = argv.filter((arg) => !arg.startsWith("--"));
  if (paths.length === 0) {
    console.error(USAGE);
    return 2;
  }
```

**Done when** you can say why the no-files case returns $2$ instead of throwing into the `catch` below.

## Step 6: `src/logwatch.ts` — part 2: reading the files
<!-- bite: 02701899-ba2a-4926-a054-a1e4b65fbb1e -->

Continue inside `main`: read each named file as UTF-8 and collect every parsed line into one array. The annotation on `entries` is inferred from what is pushed — `ParsedLine[]` — which is inference earning its keep, and the aggregator's parameter accepts it as `readonly ParsedLine[]` unchanged.

```ts
  try {
    const entries = [];
    for (const path of paths) {
      const text = await readFile(path, "utf8");
      entries.push(...parseText(text));
    }
```

## Step 6: `src/logwatch.ts` — part 3: printing the summary
<!-- bite: ea537de7-926e-4cba-a2db-a07c694bc523 -->

Continue with the aggregation and printing. Status classes sort by name, so `2xx` always prints before `3xx`.

```ts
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

**Done when** you have predicted, line by line, what this chunk prints for the sample log — before the file is finished. That prediction is Step 7's check.

## Step 6: `src/logwatch.ts` — part 4: errors and the entry guard
<!-- bite: 5e2340c9-a85a-4b10-96e8-efd258bf58cf -->

Finish the file. A missing input file lands in the `catch` and returns $1$ — unparseable *files* are the caller's error, *lines* were data — and `instanceof Error` narrows the catch variable before `.message` is read. The guard runs `main` only when invoked directly, so tests can import it freely.

```ts
    return 0;
  } catch (error) {
    console.error(
      `logwatch: ${error instanceof Error ? error.message : String(error)}`,
    );
    return 1;
  }
}
```

## Step 6: `src/logwatch.ts` — part 4 continued: the entry guard
<!-- bite: dfe787ec-1419-4743-90d9-3b0c5fcc0d95 -->

Continue with the guard that runs `main` only when the file was invoked directly.

```ts

const isMain =
  process.argv[1] !== undefined &&
  import.meta.url === new URL(`file://${process.argv[1]}`).href;
if (isMain) {
  process.exitCode = await main(process.argv.slice(2));
}
```

**Done when** `src/logwatch.ts` is complete: importable without side effects, runnable as a command.

## Step 7: Compile, run it, and check your prediction
<!-- bite: fbe9a4db-244e-4156-8c48-8f5c16ec0b59 -->

From `logwatch-ts/`, with the compiler and Node recording their versions first:

```bash
npx tsc --version
node --version
npx tsc
node dist/src/logwatch.js data/sample.log
```

What it printed here (TypeScript 5.9.3, Node `v26.13.1`; see About this lesson for how that run was made):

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
<!-- bite: 4f51846a-d126-4dc8-8668-561bd0d07ee4 -->

The pipeline picture again, now with your run's numbers on it: seven valid lines and one malformed, $8063$ bytes, three unique IPs.

![The typed logwatch-ts pipeline with the sample run totals: the parser yields seven entries tagged entry and one malformed record, the aggregator reports 8063 bytes and 3 unique IPs](images/ts-capstone-pipeline.svg)

## Step 7: The byte check, one operation per line
<!-- bite: 2ee9762e-c7cf-4e02-bdba-817ac6e2a917 -->

Compare the run with your Step 3 prediction. The byte total, each line changing exactly one thing:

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

## The TypeScript in this lesson
<!-- bite: 376b6fd5-30f4-425e-8979-dcfc2000afe5 -->

1. **Discriminated union for parse results**: `ParsedLine = LogEntry | MalformedLine`, tagged by `kind`, turns "entry or not" from a convention into a checker-enforced branch — the aggregator literally cannot read `entry.ip` on a malformed record.
2. **Guarded capture groups**: with `noUncheckedIndexedAccess`, match-array reads are `string | undefined`, so each group is `undefined`-tested before `Number(...)` — narrowing at the parse boundary, [[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]'s rule.
3. **`Object.freeze` into an annotated variable**: the freeze seals the object at run time while the `LogEntry` annotation states the shape the guards just earned — annotation as a checked claim, not an assertion.
4. **`readonly` parameters and `Map<string, number>` counters**: `summarise` promises not to mutate its input and names its counter types, so `(map.get(k) ?? 0) + 1` is typed work, not hope.
5. **`instanceof Error` narrowing in `catch`**: the catch variable is `unknown`; only the narrowed branch may read `.message`.
6. **Explicit return types on the public surface**: `parseLine(...): ParsedLine`, `main(...): Promise<number>` — the promises later lessons and tests compose against.

## Common pitfalls and traps
<!-- bite: 884461e9-d59f-419a-80f1-81e67d0387c3 -->

1. **Throwing on a malformed line.** One bad line must become a malformed record, not a crash. `parseLine` returns the union; `summarise` decides what the malformed member means. A parser that throws turns a dirty log into no report at all.
2. **Dropping the anchors.** Without `^` and `$`, a line with trailing junk matches its valid prefix and silently loses the rest. Whole line, or it did not parse.
3. **Forgetting the dash.** CLF writes `-` for zero bytes, and `Number("-")` is `NaN`, which would poison every total after it. The $0$ branch is spec, not decoration.
4. **Counting the trailing newline as a line.** `text.split("\n")` on text ending in a newline yields a final empty string. `parseText` pops exactly that one; a blank line in the middle still counts malformed, which is correct.

## Common pitfalls and traps: the last three
<!-- bite: 50925a42-9ac4-4298-b78f-400995ba0c6c -->

5. **Reaching for `as LogEntry` on the match groups.** Under the flagged tsconfig the groups are honestly `string | undefined`; an assertion would compile the interim programme while spending the boundary proof the spec demands. Guard, then convert — the guard is two lines.
6. **Default-sorting the top paths.** `[path, count]` pairs sort as strings by default, and count-only comparators leave ties unstable. Both halves of the comparator are load-bearing.

## Check your understanding
<!-- bite: f17e5faa-b048-4577-a5e6-b95b3758dc7e -->

Try each one before you open the answer.

1. <!-- q: mcq id="0cdb00c5" -->
   A ninth sample line is `10.0.0.1 - - [10/Oct/2024:14:00:00 +0000] "GET /index.html HTTP/1.1" 200 100 trailing`. What does logwatch-ts make of it?

   - [ ] An entry, because the prefix matched
   - [x] A malformed record — the pattern is anchored to the whole line
   - [ ] An exception that stops the run

   <details><summary>Answer</summary>

   Malformed. The closing `$` requires the pattern to consume the entire trimmed line, so `parseLine` returns `{kind: "malformed", line}` and the line is counted. Without the anchors it would have been accepted with its trailing word silently ignored — exactly the silent-truncation bug the spec forbids.

   </details>

2. <!-- q: exact id="c874407d" answer="8063" -->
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

   $\mathbf{8063}$ bytes — matching the Step 7 run.

   </details>

3. <!-- q: gap id="34ba1a8c" answers="malformed" -->
   In `summarise`, a record whose `kind` is `"malformed"` increments only the `___` count and nothing else.

   <details><summary>Answer</summary>

   `malformed`. The tag test is the whole branch: the malformed member carries no `nbytes`, `path` or `ip` for the counters to read, and the checker enforces that by narrowing.

   </details>

## Check your understanding: three more
<!-- bite: 34e191f3-6aeb-4659-8066-51dda7183959 -->

Try these before opening an answer.

1. <!-- q: mcq id="bfe73219" -->
   Why return a discriminated `ParsedLine` union instead of `LogEntry | null`?

   - [ ] Unions are faster than `null` checks
   - [x] The malformed member carries the offending line as evidence, and the `kind` tag makes every consumer branch explicitly — the checker refuses entry fields on the malformed member
   - [ ] `null` is banned under strict mode

   <details><summary>Answer</summary>

   The second. `null` would also typecheck, but it throws the evidence away and leaves the branch implicit. The tagged union states both outcomes, keeps the line text for a later report, and narrows by `kind` everywhere — which is why `summarise` reads cleanly under the flagged tsconfig instead of sprinkling assertions.

   </details>

2. <!-- q: open id="7166fd07" -->
   `parseLine` tests every destructured capture group against `undefined` before building the entry. What flag makes that test necessary, and what would reaching for `as string` have spent?

   <details><summary>Answer</summary>

   Model answer: `noUncheckedIndexedAccess` — with the flag on, match-array reads are honestly `string | undefined`, so the compiler refuses `Number(statusText)` until each group is narrowed. An `as string` assertion would compile by relabelling without proof, spending exactly the boundary discipline the spec's "no assertion labels unparsed text" line exists to protect. The guard costs one `if` and converts honesty into a usable type.

   </details>

3. <!-- q: open id="0cee020d" -->
   The spec was written before any code. Name one decision in the finished interim programme that the spec, not the coding, actually settled.

   <details><summary>Answer</summary>

   Any one of: malformed lines are counted, never fatal (that became the malformed union member); a dash byte count is $0$ (the branch in `parseLine`); top-path ties break by path (the second half of the comparator); or a missing file is an error while a bad line is data (the `catch` returning $1$ versus the parser's malformed record). Each was a sentence in `SPEC.md` before it was a line of code — that ordering is the lesson's point.

   </details>

## Check your understanding: worked problems
<!-- bite: b1194b9c-c87b-4efc-a4ae-0c88a1983ed3 -->

Work each one before you open the answer.

1. <!-- q: exact id="5bb83ece" answer="45" -->
   A log has $45$ lines: $42$ match CLF and $3$ do not. The summary's `total` and `malformed` read $42$ and $3$. How many lines were read in all?

   <details><summary>Answer</summary>

   $\text{read} = 42 + 3$ (valid plus malformed, put the values in)

   $\text{read} = 45$ (add)

   $45$ — every line is accounted for exactly once. That accounting is the spec's core promise, and the union is what makes the two kinds exhaustive in the type.

   </details>

2. <!-- q: exact id="adb3de01" answer="4" -->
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

3. <!-- q: exact id="3e0c464e" answer="1260" -->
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

4. <!-- q: gap id="3e427652" answers="malformed" -->
   `parseLine` reports a non-matching line by returning a record tagged `"___"`, so the caller can count it instead of catching.

   <details><summary>Answer</summary>

   `malformed`. Returning a tagged union member keeps malformed lines as data flowing through the same pass as valid entries, with the original line preserved.

   </details>

## Practice — independent task
<!-- bite: 8b23aeda-2bb5-4146-891e-543b83a0403b -->

In your `logwatch-ts/`:

1. Copy `data/sample.log` to `data/mine.log` and append three lines of your own: one valid `POST` with a dash byte count, one line with trailing junk after a valid prefix, and one line missing the bracketed timestamp. Predict each line's classification *before* running.
2. Run `npx tsc && node dist/src/logwatch.js data/mine.log` and check the three predictions against the printed totals, naming the anchor or group rule responsible for each refusal.

**Done when** all three lines are classified as predicted — entry-with-zero-bytes, malformed-for-trailing-junk, malformed-for-missing-timestamp — and the printed totals match your hand count.

## Your project so far
<!-- bite: 14751a30-addf-46eb-96ec-b7d344a11f37 -->

`menu-card/` is unchanged, holding the creation course's spine. The capstone folder now holds:

```text
logwatch-ts/
├── package.json             ← pinned devDependencies, type module
├── tsconfig.json            ← strict plus both flagged options
├── SPEC.md                  ← the written contract, before any code
├── data/sample.log          ← eight lines: one malformed, one dash count
├── src/
│   ├── parser.ts            ← anchored CLF pattern, ParsedLine union
│   ├── aggregate.ts         ← one-pass totals, list-scan IPs for now
│   └── logwatch.ts          ← interim command: aggregate and print
└── dist/
    └── src/logwatch.js      ← emitted JavaScript, the runner's input
```

## Tradeoffs, limits and extensions
<!-- bite: 3ea6a243-67cf-41a1-9daf-61f1e8a83b18 -->

The pattern is deliberately narrow: CLF only, space-separated fields, a host token that may be a name or an address. Real servers also emit the combined variant with referrer and user-agent fields appended, and each such variant is a spec change first and a pattern change second — which is why the spec exists. Two honest limits of this stage: the interim command reads each file whole (`readFile` then `parseText`), so a log larger than memory is this version's ceiling, and the seen-IP list scan is $O(n \times u)$ in the worst case for $n$ entries and $u$ distinct IPs. Both are named here, measured or repaired in the lessons that follow — the streaming shape and the final lesson's timing pass among them.

One boundary this programme does not cross, deliberately: everything here is our own TypeScript, so no `.d.ts` declaration file is needed or written. The one external typing surface is `@types/node`, consumed from the lesson-01 pin — and lesson 18's spec line ("no assertion labels unparsed text") is the discipline that keeps that surface honest.

## Before moving on
<!-- bite: 4b9f01ba-9afc-4331-9e4a-3c720e8e229b -->

The spec is written, the sample is predicted and matched, and the left half of the pipeline runs end to end: files read in, every line classified (entry or malformed, never a crash), and one summary out with stable ordering — all under a flagged strict compile. What the programme cannot yet do is everything the spec deferred — fetching URL summaries without flooding or freezing, writing the report so a crash cannot tear it, and proving all of it with tests that survive the next lesson's edits.

**Done when** `npx tsc && node dist/src/logwatch.js data/sample.log` prints the Step 7 totals from your own prediction, and you can classify a fresh line as entry or malformed by naming the anchor or group rule it satisfies or breaks.

**Next:** [[languages/14-typescript/19-capstone-2-bounded-fetch-and-atomic-report|19 — Capstone 2: Bounded Fetch and Atomic Report]]. A generic bounded fetcher over a local stub, the atomic report writer, and the `node:test` suite that locks the behaviour in.

## Related
<!-- bite: af7ab90c-07e8-4fea-b9aa-5087682b4d98 -->

- [[languages/13-javascript/24-capstone-1-spec-parser-and-aggregator|JavaScript Capstone 1]] — the same spec, untyped
- [[languages/14-typescript/07-narrowing-and-control-flow|Narrowing and Control Flow]] — the guards this parser relies on
- [[languages/14-typescript/13-the-caveats-collected|The Caveats Collected]] — the traps this programme must not fall into

## About this lesson
<!-- bite: a985be83-9442-4874-9b1d-3902add501e4 -->

- **Run-verified:** the complete stage programme assembled from this lesson's steps (the scratch originals of `parser.ts`, the list-scan `aggregate.ts`, the interim `logwatch.ts`, `package.json`, `tsconfig.json` and the printed `data/sample.log`) was compiled and run on this machine during the capstone build: `tsc` (TypeScript 5.9.3, found in a neighbouring project's local `node_modules` and run as `node <that path>/typescript/bin/tsc`, because `npx tsc` offline is the placeholder package — [[languages/14-typescript/01-installing-and-setting-up-typescript|lesson 01]]'s install is what a learner with network runs instead) with the project's strict-plus-flagged `tsconfig.json` compiled it clean, and Node `v26.13.1` printed the Step 7 totals ($7$ valid, $1$ malformed, $8063$ bytes, $3$ unique IPs, classes $4/1/1/1$, `/index.html` at $3$). The extraction re-check of the assembled programme as printed in these lessons is reported in the final capstone lesson.
- **Level:** Intermediate. **Covers:** Capstone part 1 of 3 — spec, CLF parser returning a discriminated union, one-pass aggregation, interim printed summary.
- **Reported, not run:** combined-log variants, and any real server's log — the sample is the lesson's own fixture, and your practice log is yours.
