---
id: 4c620561-f439-43db-81e2-62741c12df46
---

# Capstone 2: Bounded Fetch and Atomic Report

**Keep yesterday's programme; add a generic bounded fetcher, an atomic report, and tests that lock every total in — all under the flagged strict compile.**

## Before you start
<!-- bite: f34b2f0b-ffd3-4209-ae87-54a3b6d253f7 -->

You should be able to run the interim command from [[languages/14-typescript/18-capstone-1-spec-parser-and-aggregator|18 — Capstone 1: Spec, Parser and Aggregator]], launch promises before awaiting them from [[languages/13-javascript/17-promises-and-async-await|17 — Promises and Async/Await]], and trace generic inference from [[languages/14-typescript/09-generics|09 — Generics]].

After this lesson you will be able to:

1. Run named URLs through your own generic `mapBounded<T, R>` helper over `fetch`, against a local stub only, with the result type a discriminated `FetchSummary` union.
2. Write a report file atomically: temp file in the same folder, sync, rename.
3. Replace the interim command with the full one: `--url`, `--concurrency`, `--out`, argument values narrowed from `string | undefined` by the flagged compile.
4. Prove parser, aggregator, fetcher and report with a typed `node:test` suite run on the emitted JavaScript.

Study route: build Steps 1 to 3, then the two test files, then replace the command and run it against the stub.

## What the second half is
<!-- bite: 97b49afe-0fe9-408b-aa26-8e9fd65a03f4 -->

The interim command reads logs and prints. A finished tool also summarises named URLs — here, only URLs you list explicitly, and in every run of this course only the local stub — and writes its summary to a file that a crash cannot leave half-written. This lesson adds those two halves plus the tests that pin the first half's behaviour before anything gets faster. Timing comes last lesson; correctness locks first.

## Think of it like this
<!-- bite: f03ae79c-dd8c-4b35-b1fd-10cce43c5ba4 -->

Think of a workshop with only three phone lines. Jobs are pinned to a board in order. Three workers each take the next unclaimed job, ring, wait for the answer, then take the next. One worker ringing longer than the others does not stop the other two, and no fourth worker exists to grab a fourth line. When the board is empty, the tickets are read back in board order, not in the order the calls finished.

**Where the analogy stops working.** Workers are people and could claim a job at the same instant. The JavaScript runners cannot: taking the next item from the shared iterator and incrementing the results index happen with no `await` between them, and the event loop runs that stretch atomically. The bound is not diligence — it is arithmetic on the stack, and in this typed version the iterator's `done` flag is what the checker narrows on before any worker is called.

## Where we stopped
<!-- bite: 717ac407-8d0a-4cfd-a74e-3aeb6163c4e7 -->

`logwatch-ts/` holds the spec, the sample log, `src/parser.ts`, the list-scan `src/aggregate.ts`, and the interim `src/logwatch.ts` printing the Step 7 totals from the previous lesson. Nothing is renamed or deleted. This lesson adds three files beside them, two test files, and replaces `src/logwatch.ts` in full — the interim version's behaviour (totals, exit codes) is what the tests now protect while the command grows.

## Terms used in this lesson
<!-- bite: 870dec3f-d10b-464a-9bb7-3304586c968f -->

1. **Bounded concurrency**: Running several workers at once, with a hard ceiling on how many. The ceiling, not the hope of politeness, is the point.
2. **Runner**: One async loop that repeatedly claims the next item and awaits its worker. Exactly `limit` runners exist, so at most `limit` workers are ever in flight.
3. **Worker**: The async function a runner calls for one item. In `fetchSummaries` the worker is one `fetch` plus reading its body, typed `(item: T, index: number) => Promise<R>`.
4. **Fetch summary**: One result record per URL, as a discriminated union: an `ok: true` member with status and bytes, or an `ok: false` member carrying an `error` string too. Failures are records, not throws — and the union makes the error field exist only where it means something.
5. **Stub server**: A tiny local HTTP server standing in for the real thing. Every fetch in this course targets it and nothing else.

## Terms used in this lesson: the write
<!-- bite: 6fdb9d85-d64a-463e-844c-8f569c5d2284 -->

6. **Atomic write**: Writing a temp file completely, then renaming it over the destination in one step. Readers see the old file or the new file, never half of either.
7. **Rename**: The filesystem operation moving a path over another. Within one folder it is a single metadata step, not a copy.
8. **Sync**: `handle.sync()` flushing the temp file's bytes to storage before the rename, so the renamed file is complete on disk, not merely written into a buffer.
9. **Test suite**: The `node:test` files run with `node --test` on the emitted JavaScript. Each test is a claim the programme must keep making after future edits — and in this typed version the checker guards the tests themselves, so a test that reads `entry.ip` on an un-narrowed union member refuses to compile.

## Step 1: `src/bounded-fetch.ts` — part 1: the result union
<!-- bite: 2beea7f9-9c72-4eff-8382-d4be14ad2d87 -->

Create `src/bounded-fetch.ts`. The result type is a discriminated union on `ok` before any machinery: the failure member is the only one carrying `error`, so `result.error` is readable exactly where the tag test narrowed it — under `exactOptionalPropertyTypes` there is no optional-field fudge to lean on. Below it, `FetchLike` names the three response members the worker actually uses; that small structural type is the seam the tests inject a fake through.

```ts
export type FetchSummary =
  | { url: string; ok: true; status: number; bytes: number }
  | { url: string; ok: false; status: number; bytes: number; error: string };

type FetchLike = (
  url: string,
  init?: { signal?: AbortSignal },
) => Promise<Pick<Response, "ok" | "status" | "text">>;
```

**Done when** you can say which member makes `result.error` legal to read, and what the checker says if you read it before testing `result.ok`.

## Step 1: `src/bounded-fetch.ts` — part 2: the generic runners
<!-- bite: 8db76abc-b5ec-42ec-b7a3-78f9a6ec04dc -->

Continue with `mapBounded<T, R>`. Inference at the call site will settle `T` from the items and `R` from the worker's return; the signature states the contract now. Runners share one iterator: claiming is `iterator.next()` plus the counter increment, no `await` between, so no item is claimed twice.

```ts

export async function mapBounded<T, R>(
  items: readonly T[],
  limit: number,
  worker: (item: T, index: number) => Promise<R>,
): Promise<R[]> {
  if (!Number.isInteger(limit) || limit < 1) {
    throw new RangeError("limit must be a positive integer");
  }
  const results: R[] = new Array<R>(items.length);
  const iterator = items[Symbol.iterator]();
  let nextIndex = 0;
```

**Done when** you can explain why the limit, not the loop, bounds the workers in flight.

## Step 1: `src/bounded-fetch.ts` — part 2 continued: the claim
<!-- bite: 50e031c4-a3f5-4594-b28a-27abab35aeb0 -->

Continue with the runner loop. `step.done` narrowing is what gives the checker a real `T` for the worker call — no indexed read, no assertion, even with the flagged compile on.

```ts
  async function runner(): Promise<void> {
    for (;;) {
      const index = nextIndex;
      const step = iterator.next();
      if (step.done) {
        return;
      }
```

**Done when** you can say why `step.done`, not an index check, is the narrowing that matters here.

## Step 1: `src/bounded-fetch.ts` — part 3: claiming and the pool
<!-- bite: 472855e9-a49c-46b5-aaaf-ec243d633e16 -->

Continue the runner. Past the `done` test, `step.value` is a `T` the checker has actually narrowed, so the worker receives a real item with no assertion. Exactly `Math.min(limit, items.length)` runners start — no runner is created for work that does not exist — and `Promise.all` waits for the pool, not the items. A limit below $1$ is rejected up front, since a pool of zero runners would silently return holes.

```ts
      nextIndex += 1;
      results[index] = await worker(step.value, index);
    }
  }
  const runnerCount = Math.min(limit, items.length);
  const runners = Array.from({ length: runnerCount }, () => runner());
  await Promise.all(runners);
  return results;
}
```

**Done when** you can trace who claims the first item, and why no second runner can claim it too.

## Step 1: `src/bounded-fetch.ts` — part 4: one fetch, as a record
<!-- bite: 3cc9dbf2-993b-4d52-baa6-588a788c12c3 -->

Now the worker half. Each URL gets one guarded `fetch` (five-second timeout), its body is read for a byte count, and every outcome becomes one `FetchSummary` member — the `ok` test selects the member, so `error` exists only on failures, by construction.

```ts

export async function fetchSummaries(
  urls: readonly string[],
  limit: number,
  fetchFn: FetchLike = fetch,
): Promise<FetchSummary[]> {
  return mapBounded(urls, limit, async (url): Promise<FetchSummary> => {
    try {
      const response = await fetchFn(url, {
        signal: AbortSignal.timeout(5000),
      });
      const text = await response.text();
      const bytes = Buffer.byteLength(text);
      if (response.ok) {
        return { url, ok: true, status: response.status, bytes };
      }
```

**Done when** you can say what `T` and `R` inference settles at this call: `string` and `FetchSummary`.

## Step 1: `src/bounded-fetch.ts` — part 5: the failure record
<!-- bite: 94ff5dba-0bd8-476a-ae96-5b7f82a17a83 -->

Finish the file with the HTTP-failure return and the catch branch. A thrown fetch becomes `status` $0$ with the error's message kept, narrowed by `instanceof Error`.

```ts
      return {
        url,
        ok: false,
        status: response.status,
        bytes,
        error: `HTTP ${response.status}`,
      };
```

## Step 1: `src/bounded-fetch.ts` — part 5 continued: the catch
<!-- bite: 0cb75a06-c368-4541-a0ae-472859c9500c -->

Continue with the thrown-failure branch. Failures are demoted to data where they occur, so one refused URL never rejects the batch.

```ts
    } catch (error) {
      return {
        url,
        ok: false,
        status: 0,
        bytes: 0,
        error: error instanceof Error ? error.message : String(error),
      };
    }
  });
}
```

**Done when** `bounded-fetch.ts` is complete, and you can name the one place a batch-level rejection can still originate: the invalid-limit guard.

## Seeing runners and the write
<!-- bite: ac5d4a20-5ef8-4a07-8b91-7c2bccce1a0b -->

The two mechanisms this lesson adds, side by side — here shown as their types flow through the generic.

![Bounded fetching in logwatch-ts where the generic mapBounded infers T as string and R as the fetch summary union at its call site, exactly 2 runners share one iterator claim with no await in between so at most the limit workers run at once, results are stored by input index, and the suite asserted a measured peak of exactly 2, beside the atomic report write that writes and syncs a same-folder temp file then renames it over the destination](images/ts-capstone-bounded-types.svg)

Left side next, right side after it: runners claim by iterator step, results land by index, and the report file appears all at once or not at all.

## Step 2: `src/report.ts` — part 1: rendering begins
<!-- bite: ab4eea46-9ef8-47bb-a8aa-510135f6d22c -->

Create `src/report.ts`. `renderReport` is a pure function of a typed `ReportInput`, returning one string — pure, so tests assert on text without a disk, and print/write can never drift. With `exactOptionalPropertyTypes` on, `fetchResults` is omit-or-supply, never explicit `undefined`.

```ts
import { open, rename, unlink } from "node:fs/promises";
import { topPaths } from "./aggregate.js";
import type { Summary } from "./aggregate.js";
import type { FetchSummary } from "./bounded-fetch.js";

export interface ReportInput {
  sources: readonly string[];
  summary: Summary;
  fetchResults?: readonly FetchSummary[];
}
```

## Step 2: `src/report.ts` — part 1 continued: rendering begins
<!-- bite: e1cd045c-27ba-43e4-9aad-b0ef0e731bb9 -->

Continue with the renderer itself.

```ts

export function renderReport(input: ReportInput): string {
  const { sources, summary, fetchResults = [] } = input;
  const lines: string[] = [];
  lines.push(`sources: ${sources.join(", ")}`);
  lines.push(`valid lines: ${summary.total}`);
  lines.push(`malformed lines: ${summary.malformed}`);
  lines.push(`bytes served: ${summary.bytesTotal}`);
  lines.push(`unique IPs: ${summary.uniqueIps}`);
```

**Done when** you can say why rendering is kept separate from writing.

## Step 2: `src/report.ts` — part 2: classes and top paths
<!-- bite: 3f1bd1b7-eebd-4ea8-a786-7aaf6fd6c62f -->

Continue rendering. The interim command's inline printing moves here unchanged in shape — sorted status classes, then top paths through the same `topPaths` — so the printed summary and the written report can never drift into two formats.

```ts
  const classes = [...summary.byStatusClass.entries()]
    .sort((a, b) => (a[0] < b[0] ? -1 : 1))
    .map(([name, count]) => `${name}=${count}`)
    .join(" ");
  lines.push(`status classes: ${classes}`);
  lines.push("top paths:");
  for (const [path, count] of topPaths(summary)) {
    lines.push(`  ${String(count).padStart(6)}  ${path}`);
  }
```

**Done when** the first half of a sample report reads exactly like last lesson's printed output.

## Step 2: `src/report.ts` — part 3: the fetched section
<!-- bite: 3b65b1cf-2979-406a-9ed1-4f42b024448f -->

Continue with the fetched-URLs section, present only when URLs were named. The `result.ok` test narrows the union, making `result.error` readable in the else branch and refused in the if branch.

```ts
  if (fetchResults.length > 0) {
    lines.push("fetched URLs:");
    for (const result of fetchResults) {
      if (result.ok) {
        lines.push(
          `  ${result.status}  ${result.bytes} bytes  ${result.url}`,
        );
      } else {
        lines.push(
          `  ${result.status}  ${result.bytes} bytes  ${result.error}  ${result.url}`,
        );
      }
    }
  }
  return `${lines.join("\n")}\n`;
}
```

**Done when** you can predict the three fetched lines for one ok URL, one $404$, and one refused connection.

## Step 2: `src/report.ts` — part 4: the atomic write
<!-- bite: aa21aca5-b387-4706-afc5-053e61415d33 -->

Now `writeAtomic`. The temp path lives in the *same folder* as the destination — that is what makes the final `rename` one metadata step, not a cross-filesystem copy — and the handle closes in a `finally`.

```ts

export async function writeAtomic(
  path: string,
  text: string,
): Promise<void> {
  const tempPath = `${path}.tmp-${process.pid}`;
  try {
    const handle = await open(tempPath, "w");
    try {
      await handle.writeFile(text, "utf8");
      await handle.sync();
    } finally {
      await handle.close();
    }
    await rename(tempPath, path);
```

**Done when** you can say what a reader sees if the process dies between the sync and the rename.

## Step 2: `src/report.ts` — part 5: cleanup on failure
<!-- bite: 52b31ded-c03e-4f08-8f80-3bd67508afe1 -->

Finish the file. On any failure the temp file is unlinked (and a missing temp file is not itself an error), then the original error rethrows: the caller reports it, the old destination — if one existed — is untouched, and no `.tmp` litter remains. `report.ts` is now complete.

```ts
  } catch (error) {
    await unlink(tempPath).catch(() => undefined);
    throw error;
  }
}
```

**Done when** you can name the three states a destination file can be in after this function returns or throws.

## Step 3: `stub-server.ts` — part 1: the stub itself
<!-- bite: 3fb21b80-54d7-4ec9-b38a-7bdd806c2dd5 -->

Create `stub-server.ts` at the project root: a loopback-only server answering $200$ JSON after $60$ ms, except `/missing` ($404$, $10$ ms). `request.url` is `string | undefined`; the equality test handles that honestly.

```ts
import { createServer } from "node:http";
import type { Server } from "node:http";

export function createStubServer(): Server {
  return createServer((request, response) => {
    const isMissing = request.url === "/missing";
    const delayMs = isMissing ? 10 : 60;
```

## Step 3: `stub-server.ts` — part 1 continued: the answers
<!-- bite: 835a93cb-597a-4214-ad2b-06c6718cc697 -->

Continue with the delayed answers themselves.

```ts
    setTimeout(() => {
      if (isMissing) {
        response.writeHead(404, { "content-type": "text/plain" });
        response.end("no such page");
      } else {
        response.writeHead(200, { "content-type": "application/json" });
        response.end(JSON.stringify({ path: request.url, ok: true }));
      }
    }, delayMs);
  });
}
```

**Done when** you can predict `/a` and `/missing` before running.

## Step 3: `stub-server.ts` — part 2: running it by hand
<!-- bite: e7e6ccd7-7676-4853-99c2-0b1888627441 -->

Finish the file with the entry guard, the same shape as the command's. Run directly, it listens on the port named on the command line (default $4317$) and prints one line; imported, it only exports `createStubServer`, which the timing script in the final lesson uses to start its own instance on an ephemeral port. The `process.argv[2]` read is `string | undefined` under the flagged compile, and `?? 4317` is the honest default, not an assertion.

```ts

const isMain =
  process.argv[1] !== undefined &&
  import.meta.url === new URL(`file://${process.argv[1]}`).href;
if (isMain) {
  const port = Number(process.argv[2] ?? 4317);
  const server = createStubServer();
  server.listen(port, "127.0.0.1", () => {
    console.log(`stub listening on http://127.0.0.1:${port}`);
  });
}
```

**Done when** `node dist/stub-server.js 4317` in a spare terminal prints its listening line, and `Ctrl-C` stops it cleanly.

## Step 4: `test/parser-aggregate.test.ts` — part 1: imports and the sample
<!-- bite: 42511ea6-11dc-405c-a8ec-b318f1b2c403 -->

Create `test/parser-aggregate.test.ts`, using only `node:test` and `node:assert/strict`. The sample is embedded as a template literal ending in a newline, on purpose. The tests import the `.js` names the emitted tree will carry, exactly as [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]] taught.

```ts
import assert from "node:assert/strict";
import { describe, test } from "node:test";
import { summarise, topPaths } from "../src/aggregate.js";
import { parseLine, parseText } from "../src/parser.js";
import type { LogEntry, ParsedLine } from "../src/parser.js";

const SAMPLE = `203.0.113.7 - frank [10/Oct/2024:13:55:36 +0000] "GET /index.html HTTP/1.1" 200 2326
198.51.100.9 - - [10/Oct/2024:13:56:01 +0000] "GET /a.css HTTP/1.1" 200 845
203.0.113.7 - frank [10/Oct/2024:13:56:40 +0000] "GET /missing HTTP/1.1" 404 153
192.0.2.44 - - [10/Oct/2024:13:57:02 +0000] "POST /login HTTP/1.1" 302 -
203.0.113.7 - frank [10/Oct/2024:13:57:31 +0000] "GET /index.html HTTP/1.1" 200 2326
this line is not a log line and must be counted, not crash the run
198.51.100.9 - - [10/Oct/2024:13:58:10 +0000] "GET /api/items HTTP/1.1" 500 87
192.0.2.44 - - [10/Oct/2024:13:59:44 +0000] "GET /index.html HTTP/1.1" 200 2326
`;
```

**Done when** the first chunk exists and you can say why the sample is data inside the test, not a read of `data/sample.log`.

## Step 4: `test/parser-aggregate.test.ts` — part 2: helpers and the first test
<!-- bite: 6f5af2aa-7405-4cdb-8570-4783de562946 -->

Continue with two typed helpers: `lineAt` narrows the flagged read, `asEntry` narrows by failing on a malformed record.

```ts

function lineAt(index: number): string {
  const line = SAMPLE.split("\n")[index];
  if (line === undefined) {
    assert.fail(`sample line ${index} is missing`);
  }
  return line;
}

function asEntry(value: ParsedLine): LogEntry {
  if (value.kind !== "entry") {
    assert.fail("expected a parsed entry");
  }
  return value;
}
```

**Done when** you can say why `entry.ip` will compile after `asEntry` but refuse on the raw `ParsedLine`.

## Step 4: `test/parser-aggregate.test.ts` — part 2 continued: the first test
<!-- bite: e7c2a9ea-6b42-4c13-a9ee-0a6770b5487e -->

Continue with the parser describe and its first claim. Each `test` is one claim, so a failure names the broken rule instead of a pile of them.

```ts

describe("parser", () => {
  test("parses a valid line into fields", () => {
    const entry = asEntry(parseLine(lineAt(0)));
    assert.equal(entry.ip, "203.0.113.7");
    assert.equal(entry.method, "GET");
    assert.equal(entry.path, "/index.html");
    assert.equal(entry.status, 200);
    assert.equal(entry.nbytes, 2326);
  });
```

**Done when** you can say which claim each line of the first test protects, and why `entry.ip` compiles here but would refuse on the raw `ParsedLine`.

## Step 4: `test/parser-aggregate.test.ts` — part 3: dash, junk and the newline test
<!-- bite: 4d7e512c-7198-4585-aeaf-211c76960432 -->

Continue with the dash-plus-trailing-junk pair, then the trailing-newline test that would have caught the phantom-line bug if `parseText`'s pop were ever deleted. The malformed assertions read `.kind` on the union — the one property both members carry — instead of assuming a record shape.

```ts

  test("a dash byte count is zero, and junk after the line is malformed", () => {
    const dash = asEntry(parseLine(lineAt(3)));
    assert.equal(dash.nbytes, 0);
    assert.equal(parseLine(`${lineAt(0)} trailing`).kind, "malformed");
    assert.equal(parseLine("not a log line").kind, "malformed");
  });

  test("a trailing newline adds no extra malformed line", () => {
    const entries = parseText(SAMPLE);
    assert.equal(entries.length, 8);
    assert.equal(entries.filter((entry) => entry.kind === "malformed").length, 1);
  });
});
```

**Done when** the parser half of the file is complete: fields, dash and junk, newline.

## Step 4: `test/parser-aggregate.test.ts` — part 4: the count test
<!-- bite: c3824852-997e-4380-a5cb-1781efff0832 -->

Now the aggregator half. The count test pins last lesson's printed totals as values — valid, malformed, bytes, unique IPs, two status classes — so the coming internals change in the final lesson cannot move them silently.

```ts

describe("aggregator", () => {
  test("counts the sample exactly", () => {
    const summary = summarise(parseText(SAMPLE));
    assert.equal(summary.total, 7);
    assert.equal(summary.malformed, 1);
    assert.equal(summary.bytesTotal, 8063);
    assert.equal(summary.uniqueIps, 3);
    assert.equal(summary.byStatusClass.get("2xx"), 4);
    assert.equal(summary.byStatusClass.get("5xx"), 1);
  });
```

**Done when** you can name which printed number each assertion protects.

## Step 4: `test/parser-aggregate.test.ts` — part 5: ties and empty input
<!-- bite: df85a26c-960c-4e75-bb66-e46c94890af7 -->

Finish the file. `deepEqual` on the top-two pairs pins the tie-break (alphabetical path inside equal counts), and the empty-input half pins the zeros: forwarding the whole suite through an empty iterable must be boring, because production logs can be empty too. The file is now complete at five tests.

```ts

  test("top paths break ties by path, and empty input is zeros", () => {
    const summary = summarise(parseText(SAMPLE));
    assert.deepEqual(topPaths(summary, 2), [
      ["/index.html", 3],
      ["/a.css", 1],
    ]);
    const empty = summarise([]);
    assert.equal(empty.total, 0);
    assert.deepEqual(topPaths(empty), []);
  });
});
```

**Done when** `test/parser-aggregate.test.ts` holds five tests and you can run just it with `node --test dist/test/parser-aggregate.test.js` after a compile.

## Step 5: `test/fetch-report.test.ts` — part 1: imports
<!-- bite: b284b98e-e937-4d59-b5a1-ddb19db33ea6 -->

Create `test/fetch-report.test.ts` for the new halves. The fetcher tests inject a fake `fetch` function — the `fetchFn: FetchLike` parameter exists for exactly this — so the suite needs no server, no network and no timing luck beyond short real delays. The report tests use a real temporary directory, because atomicity is a filesystem claim and deserves filesystem evidence.

```ts
import assert from "node:assert/strict";
import { mkdtemp, readdir, readFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, test } from "node:test";
import { summarise } from "../src/aggregate.js";
import { fetchSummaries, mapBounded } from "../src/bounded-fetch.js";
import { parseText } from "../src/parser.js";
import { renderReport, writeAtomic } from "../src/report.js";

const delay = (ms: number): Promise<void> =>
  new Promise((resolve) => setTimeout(resolve, ms));
```

**Done when** you can say why the concurrency bound is tested with a fake, while the atomic write is tested with real files.

## Step 5: `test/fetch-report.test.ts` — part 2: the bound, measured
<!-- bite: 6c89ac37-f69d-4d80-b708-5530703bb4c2 -->

Continue with the bound test. The worker counts active invocations; the peak must be exactly the limit $2$ — a secretly serial pool would also be a bug, and this test would know. Inference at this call: `T` and `R` are both `number`, with no annotation anywhere.

```ts

describe("bounded concurrency", () => {
  test("keeps input order and never runs more than the limit at once", async () => {
    let active = 0;
    let peak = 0;
    const results = await mapBounded([30, 5, 20, 5, 10], 2, async (ms) => {
      active += 1;
      peak = Math.max(peak, active);
      await delay(ms);
      active -= 1;
      return ms;
    });
    assert.deepEqual(results, [30, 5, 20, 5, 10]);
    assert.equal(peak, 2);
  });
```

**Done when** you can explain why `peak` is asserted equal to the limit, not just less than or equal.

## Step 5: `test/fetch-report.test.ts` — part 3: the guard and the fake
<!-- bite: 3ac0ced9-da09-494c-b9c7-88b5801c7c4a -->

Continue with the limit-guard test, pinned by error class rather than message text.

```ts

  test("a limit below one is a RangeError", async () => {
    await assert.rejects(
      mapBounded([1], 0, async (x) => x),
      RangeError,
    );
  });
```

**Done when** you can say why the guard is asserted by class.

## Step 5: `test/fetch-report.test.ts` — part 3 continued: the fake
<!-- bite: 2b4e9604-36b9-46c1-991b-7133a3819175 -->

Continue with the fake fetch, answering in three shapes: ok, HTTP failure, thrown failure. It is annotated with the same `Pick<Response, ...>` return the `FetchLike` seam expects, so the test is checked against the real contract.

```ts

  test("fetchSummaries reports ok, HTTP failure and thrown failure", async () => {
    const fakeFetch = async (
      url: string,
    ): Promise<Pick<Response, "ok" | "status" | "text">> => {
      if (url.endsWith("/missing")) {
        return {
          ok: false,
          status: 404,
          text: async () => "no such page",
        };
      }
      if (url.endsWith("/down")) {
        throw new Error("connection refused");
      }
```

**Done when** you have predicted the three `[ok, status]` pairs the next chunk asserts.

## Step 5: `test/fetch-report.test.ts` — part 4: three outcomes as records
<!-- bite: 32445622-78ac-44ea-80de-34c6e99bb552 -->

Finish the fake and call it: three records arrive as data, one per outcome shape.

```ts
      return { ok: true, status: 200, text: async () => '{"ok":true}' };
    };
    const results = await fetchSummaries(
      ["http://stub.test/a", "http://stub.test/missing", "http://stub.test/down"],
      2,
      fakeFetch,
    );
    assert.deepEqual(
      results.map((result) => [result.ok, result.status]),
      [
        [true, 200],
        [false, 404],
        [false, 0],
      ],
    );
```

## Step 5: `test/fetch-report.test.ts` — part 4 continued: reading the failure
<!-- bite: 5020fcde-1cc0-4a15-ac70-fd5b98d5dbd4 -->

Continue with the thrown error's message, kept on the third record. Reading it is narrowing in miniature: `results[2]` is `FetchSummary | undefined`, and `error` exists only on the `ok: false` member, so `assert.fail`'s `never` return narrows both facts away before the read.

```ts
    const third = results[2];
    if (third === undefined || third.ok) {
      assert.fail("expected a failure record for the refused URL");
    }
    assert.equal(third.error, "connection refused");
  });
});
```

**Done when** the bounded-concurrency describe holds three tests and the file's fake has covered all three outcome shapes.

## Step 5: `test/fetch-report.test.ts` — part 5: rendering test
<!-- bite: 7b72646d-df39-446e-81bc-5bfb2ed818a1 -->

Open the report describe with the pure half: rendering a one-malformed-line summary must print the zero and the one. `renderReport` is called without `fetchResults` — omission, which `exactOptionalPropertyTypes` accepts, in place of an explicit `undefined`, which it would refuse. `assert.match` against the rendered string checks the lines without pinning the whole document byte for byte.

```ts

describe("report", () => {
  test("renders the summary lines", () => {
    const summary = summarise(parseText("bad line\n"));
    const report = renderReport({ sources: ["x.log"], summary });
    assert.match(report, /valid lines: 0/);
    assert.match(report, /malformed lines: 1/);
  });
```

**Done when** you can say why this half needs no filesystem at all.

## Step 5: `test/fetch-report.test.ts` — part 6: the atomic write, on disk
<!-- bite: b87ccfc1-6d9a-4b86-83b5-d58c580c360e -->

Finish the file with the filesystem half: write twice into a fresh temporary directory, read back the second content, and list the directory. Exactly one file — the destination — may exist: the temp file was renamed away both times, which is the observable form of "no torn file, no litter". The suite now holds ten tests.

```ts

  test("writeAtomic replaces the file and leaves no temp file", async () => {
    const dir = await mkdtemp(join(tmpdir(), "logwatch-test-"));
    const path = join(dir, "report.txt");
    await writeAtomic(path, "first\n");
    await writeAtomic(path, "second\n");
    assert.equal(await readFile(path, "utf8"), "second\n");
    assert.deepEqual(await readdir(dir), ["report.txt"]);
  });
});
```

**Done when** the file is complete at ten tests.

## Step 5 continued: compile and run the suite
<!-- bite: 063488c4-fe5c-4652-bf63-936aceed09c4 -->

Compile, then run the whole typed suite on its emitted JavaScript before touching the command:

```bash
npx tsc
node --test dist/test/
```

**Done when** all ten tests pass, and the summary line reads ten pass, zero fail.

## Step 6: `src/logwatch.ts` — part 1: imports, usage and options
<!-- bite: cdf028f4-b19f-4e0a-bb1d-984a7ec569dc -->

Now replace `src/logwatch.ts` in full. First chunk: imports, usage line, and the typed `Options` record — `out` is `string | null`, stated as a value, never an absent or explicitly-undefined optional.

```ts
import { readFile } from "node:fs/promises";
import { summarise } from "./aggregate.js";
import { fetchSummaries } from "./bounded-fetch.js";
import { parseText } from "./parser.js";
import { renderReport, writeAtomic } from "./report.js";

const USAGE =
  "usage: node logwatch.mjs <log-file>... [--url URL]... " +
  "[--concurrency N] [--out FILE]";

interface Options {
  paths: string[];
  urls: string[];
  concurrency: number;
  out: string | null;
}
```

**Done when** you can say why `out: string | null` compiles everywhere the optional spelling would start refusing under the flagged tsconfig.

## Step 6: `src/logwatch.ts` — part 2: parseArgs begins
<!-- bite: c94d28e0-d429-43e7-ac31-86ef72da1f0d -->

Continue with `parseArgs`. Under `noUncheckedIndexedAccess`, `argv[index]` and the value `argv[index + 1]` are honestly `string | undefined` — the guards below turn that honesty into branches, not boilerplate.

```ts

function parseArgs(argv: readonly string[]): Options {
  const options: Options = {
    paths: [],
    urls: [],
    concurrency: 3,
    out: null,
  };
  for (let index = 0; index < argv.length; index += 1) {
    const arg = argv[index];
    if (arg === undefined) {
      continue;
    }
    if (!arg.startsWith("--")) {
      options.paths.push(arg);
    } else if (arg === "--url" || arg === "--concurrency" || arg === "--out") {
```

## Step 6: `src/logwatch.ts` — part 2 continued: the option value
<!-- bite: 9df2c6d1-3cf8-4a34-aa2f-2ccd2e089d0d -->

Continue inside the valued-option branch. A missing or dashed value is an error rather than a guess.

```ts
      const value = argv[index + 1];
      if (value === undefined || value.startsWith("--")) {
        throw new Error(`${arg} needs a value`);
      }
      index += 1;
```

**Done when** you can predict the message for `--url` given with nothing after it.

## Step 6: `src/logwatch.ts` — part 3: option values and refusals
<!-- bite: c9cb030f-b044-437c-86e9-e449cbba65f5 -->

Finish `parseArgs`. `--concurrency` must parse to a positive integer here, before any file is read, so a typo fails at the door.

```ts
      if (arg === "--url") {
        options.urls.push(value);
      } else if (arg === "--out") {
        options.out = value;
      } else {
        const parsed = Number(value);
        if (!Number.isInteger(parsed) || parsed < 1) {
          throw new Error("--concurrency must be a positive integer");
        }
        options.concurrency = parsed;
      }
```

## Step 6: `src/logwatch.ts` — part 3 continued: refusals close the parser
<!-- bite: 2e48a205-c86a-4b02-b321-59c684a08793 -->

Continue with the unknown-option refusal and the empty-paths check.

```ts
    } else {
      throw new Error(`unknown option: ${arg}`);
    }
  }
  if (options.paths.length === 0) {
    throw new Error("at least one log file is required");
  }
  return options;
}
```

**Done when** you can sort three failures into exit $2$ and exit $1$ without looking.

## Step 6: `src/logwatch.ts` — part 4: read, fetch, render
<!-- bite: 22ff11e9-7b2a-42ce-8d53-c581101bbdc9 -->

Continue `main`. The argument parse runs in its own `try`, so usage errors print the usage line and return $2$ before any file is touched.

```ts

export async function main(argv: readonly string[]): Promise<number> {
  let options: Options;
  try {
    options = parseArgs(argv);
  } catch (error) {
    console.error(USAGE);
    console.error(
      `logwatch: ${error instanceof Error ? error.message : String(error)}`,
    );
    return 2;
  }
```

## Step 6: `src/logwatch.ts` — part 4 continued: read, fetch, render
<!-- bite: e93e37d3-c167-4e4f-abec-00c487d6063b -->

Continue with the work itself. Log reading is unchanged; fetching happens only if URLs were named; one `renderReport` string then prints or writes, so they cannot disagree.

```ts
  try {
    const entries = [];
    for (const path of options.paths) {
      const text = await readFile(path, "utf8");
      entries.push(...parseText(text));
    }
    const fetchResults =
      options.urls.length > 0
        ? await fetchSummaries(options.urls, options.concurrency)
        : [];
    const report = renderReport({
      sources: options.paths,
      summary: summarise(entries),
      fetchResults,
    });
```

**Done when** you can name the moment the fetch results enter the report: once, as an array, before rendering.

## Step 6: `src/logwatch.ts` — part 5: print or write
<!-- bite: 5696f4c2-1625-4872-bb5d-d81b130acf1b -->

Finish the success path. With `--out`, the command prints one confirmation line and nothing else; the report itself lives only in the file. The `options.out === null` test narrows the `string | null` field for the branch that writes it.

```ts
    if (options.out === null) {
      process.stdout.write(report);
    } else {
      await writeAtomic(options.out, report);
      console.log(`wrote ${options.out}`);
    }
    return 0;
  } catch (error) {
    console.error(
      `logwatch: ${error instanceof Error ? error.message : String(error)}`,
    );
    return 1;
  }
}
```

**Done when** you can predict stdout for a run with `--out`, before running it.

## Step 6: `src/logwatch.ts` — part 6: the guard closes the file
<!-- bite: be6508e4-7cf4-4b80-83d8-41747caa6997 -->

The final chunk is the guard you already know from the interim file — kept unchanged, so importing `main` in a test still runs nothing. The replacement is complete, and the ten tests from Steps 4 and 5 are its specification.

```ts

const isMain =
  process.argv[1] !== undefined &&
  import.meta.url === new URL(`file://${process.argv[1]}`).href;
if (isMain) {
  process.exitCode = await main(process.argv.slice(2));
}
```

**Done when** `node dist/src/logwatch.js data/sample.log` still prints last lesson's totals, now through `renderReport`. Compile first: `npx tsc`.

## Step 7: Two terminals — the stub and the full run
<!-- bite: 3bbef999-d894-4042-97e2-cc1a8d3df7bd -->

Terminal one starts the stub; leave it running. In terminal two, name three stub URLs — two ok, one missing — with concurrency $2$ and an output file:

```bash
npx tsc
node dist/stub-server.js 4317
```

```bash
node dist/src/logwatch.js data/sample.log --url http://127.0.0.1:4317/a --url http://127.0.0.1:4317/missing --url http://127.0.0.1:4317/b --concurrency 2 --out report.txt
```

**Done when** terminal two prints `wrote report.txt` and exits $0$.

## Step 7: What the report holds
<!-- bite: baa1748d-4049-40f9-953b-ce4312019a63 -->

What it printed here (TypeScript 5.9.3 build, Node `v26.13.1`), read back from `report.txt`:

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
fetched URLs:
  200  23 bytes  http://127.0.0.1:4317/a
  404  12 bytes  HTTP 404  http://127.0.0.1:4317/missing
  200  23 bytes  http://127.0.0.1:4317/b
```

Fetched lines keep command-line order although `/missing` answered first — results are placed by index. Stop the stub with `Ctrl-C` when done.

**Done when** the fetched lines match your prediction, and the stub is stopped.

## The TypeScript in this lesson
<!-- bite: e333d27b-914e-4e1c-bf95-dfe6c451d59a -->

1. **Generic `mapBounded<T, R>`**: `T` settles from the items, `R` from the worker's return — `string`/`FetchSummary` at the fetch call, `number`/`number` in the bound test, no annotation at either site.
2. **Iterator claiming with `done` narrowing**: `iterator.next()` claims in the same synchronous stretch as the counter increment, and `step.done` gives the checker a real `T` — no indexed read, no assertion.
3. **Discriminated `FetchSummary` union**: `error` exists only on the `ok: false` member, so failures are typed data, never a property tacked on afterwards.
4. **A structural seam for tests**: `FetchLike` is the whole surface the worker needs, so a fake fetch is checked against the real contract.
5. **Flagged-compile narrowing in the CLI**: `argv` reads arrive as `string | undefined` and are guarded; `out: string | null` replaces optional spelling.
6. **Tests the checker guards**: `asEntry` and the `results[2]` guard narrow by `assert.fail`'s `never` return.

## Common pitfalls and traps
<!-- bite: 8d7631c6-e87f-46f8-8f26-9966c156aeeb -->

1. **Unbounded fan-out.** Launching a thousand `fetch` calls because `Promise.all` allows it floods the target and holds a thousand bodies in memory. The bound is a design decision, placed where the work is launched.
2. **Letting a worker throw.** One rejected runner rejects `Promise.all` and can strand the batch. Demote failures to records inside the worker — the union member is where they land.
3. **Tacking `error` onto the ok record afterwards.** `summary.error = ...` on a union member that has no such field refuses to compile, and under the flagged tsconfig that refusal is the design working: return the failure member instead.
4. **Temp file in the wrong folder.** A rename across filesystems is copy-then-delete, not atomic. Same folder as the destination, always.
5. **Assuming result order is finish order.** It is input order, by construction. Code that expects the fastest answer first has chosen `race`, whether it knows it or not.
6. **Testing concurrency with real timing alone.** Sleeps make suites flaky. Count active workers instead — the peak assertion is exact on every run.

## Check your understanding
<!-- bite: 65c0b482-7eb0-43b7-a3cf-882c4ddc3212 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b2f13aa0" -->
   `mapBounded` starts exactly three runners for twenty items at limit $3$. How many workers can be in flight at once?

   - [ ] Twenty, one per item
   - [x] At most three — one per runner
   - [ ] Three per item

   <details><summary>Answer</summary>

   At most three. Each runner awaits its worker before claiming the next item, and there are only three runners, so a fourth worker cannot start until one of the three finishes.

   </details>

2. <!-- q: exact id="3789dad8" answer="RangeError" -->
   Calling `mapBounded` with limit $0$ rejects with what error type?

   <details><summary>Answer</summary>

   `RangeError` — the guard at the top of `mapBounded`, asserted by class in the suite.

   </details>

3. <!-- q: gap id="501d9b3a" answers="rename|renames" -->
   `writeAtomic` finishes by calling ___ to move the synced temp file over the destination in one step.

   <details><summary>Answer</summary>

   `rename`. Same-folder rename is the atomic step; everything before it is preparation in a file nobody reads yet.

   </details>

## Check your understanding: three more
<!-- bite: 817191a8-18d6-4f01-ad39-82f70da33bc0 -->

Try these before opening an answer.

1. <!-- q: mcq id="47e9407c" -->
   `/missing` answers in $10$ ms; `/a` and `/b` take $60$ ms. In the report, which fetched line prints first?

   - [ ] `/missing`, because it finished first
   - [x] `/a`, because results keep input order
   - [ ] Whichever the network order gives

   <details><summary>Answer</summary>

   `/a`. Results are stored by input index and rendered in that order; completion order decided only which runner became free first.

   </details>

2. <!-- q: open id="484b3d52" -->
   Why must the claim step — `iterator.next()` and the counter increment — contain no `await`?

   <details><summary>Answer</summary>

   Because the atomicity of that stretch is the whole claiming mechanism. JavaScript runs synchronous stretches to completion on one stack; the moment an `await` sits between the claim and the increment, a second runner can observe the same index and both workers process one item while another item is skipped.

   </details>

3. <!-- q: open id="bef613d5" -->
   A crash strikes during `writeAtomic` after the sync but before the rename. What does the destination hold, and what litter can remain, where?

   <details><summary>Answer</summary>

   The destination still holds its previous complete contents, because nothing has renamed over it yet. The one piece of litter is the synced temp file sitting beside it in the same folder — visible, harmless to readers of the destination, and removable by hand; the function's own cleanup path only runs when the process lives to catch the failure.

   </details>

## Check your understanding: worked problems
<!-- bite: eb8b25a9-f7ec-447b-af1b-5ca3fc153622 -->

Work each one before you open the answer.

1. <!-- q: exact id="2280719e" answer="120" -->
   The stub delays every ok path by $60$ ms. Six ok fetches at concurrency $3$: what is the modelled wait from the delays alone?

   <details><summary>Answer</summary>

   $\text{rounds} = 6 \div 3$ (six fetches, three at a time)

   $\text{rounds} = 2$ (divide)

   $\text{wait} = 2 \times 60$ (two rounds, each one delay)

   $\text{wait} = 120$ (multiply)

   $120$ ms — modelled from the delays only. The final lesson measures the real elapsed time, overhead included.

   </details>

2. <!-- q: exact id="94fe24e9" answer="360" -->
   The same six fetches run one at a time. What is the modelled wait from the delays alone?

   <details><summary>Answer</summary>

   $\text{wait} = 6 \times 60$ (six fetches, each waiting for the last to finish)

   $\text{wait} = 360$ (multiply)

   $360$ ms — exactly the sum the bounded version above divides into rounds.

   </details>

3. <!-- q: exact id="85914ec5" answer="1" -->
   A run names one ok URL, one stub $404$, and one URL whose connection is refused. How many of the three fetch records have `ok` equal to `true`?

   <details><summary>Answer</summary>

   $\text{ok} = 1$ (the ok URL)

   $\text{ok} = 1 + 0$ (the $404$ record is not ok)

   $\text{ok} = 1$ (add)

   $\text{ok} = 1 + 0$ (the refused record is not ok)

   $\text{ok} = 1$ (add)

   $1$ — the other two are records too, with `ok` false and an error kept on the failure member.

   </details>

4. <!-- q: gap id="87cd37db" answers="own|same" -->
   A secretly serial pool peaks at $1$ active worker. Against an assertion of `peak` exactly $2$, it would ___ the test.

   <details><summary>Answer</summary>

   Fail. `peak` asserted equal to $2$ catches a pool degraded to one-at-a-time execution, which a `<=` assertion would wave through while the programme quietly lost its concurrency.

   </details>

## Practice — independent task
<!-- bite: f3b24313-8176-4051-8625-cab5f88229de -->

In your `logwatch-ts/`, with the stub running in terminal one:

1. Run the full command twice on `data/sample.log` naming the same three stub URLs: once with `--concurrency 1`, once with `--concurrency 3`, writing to two different `--out` files. Predict both fetched sections before running.
2. Diff the two reports (print both) and name every line that differs — and every line that must not.

**Done when** both reports carry identical totals and identical fetched lines in identical order, any difference is confined to nothing but file choice, and you can explain why order survived a concurrency change.

## Your project so far
<!-- bite: 7dfdeaa8-7106-4f4e-86ac-011a52421a51 -->

```text
logwatch-ts/
├── SPEC.md                              ← the written contract from capstone 1
├── package.json
├── tsconfig.json                        ← strict plus both flagged options
├── data/sample.log                      ← eight lines: one malformed, one dash
├── src/
│   ├── parser.ts                        ← anchored CLF pattern, ParsedLine union
│   ├── aggregate.ts                     ← one-pass totals (list-scan IPs still)
│   ├── bounded-fetch.ts                 ← generic runners, FetchSummary union
│   ├── report.ts                        ← rendering + atomic temp-sync-rename
│   └── logwatch.ts                      ← full command: --url/--concurrency/--out
├── stub-server.ts                       ← local stub: 60 ms ok, 10 ms 404
└── test/
    ├── parser-aggregate.test.ts         ← five tests: fields, counts, ties
    └── fetch-report.test.ts             ← five tests: bound, outcomes, atomicity
```

The generated `report.txt` exists only where a run's `--out` put it, and is output, not source. The `dist/` tree beside it is the emitted JavaScript the runner actually executed.

## Tradeoffs, limits and extensions
<!-- bite: 19c7fc3f-7109-4330-9ccb-167ee978a082 -->

The ceiling is chosen by the caller (`--concurrency`, default $3$) and enforced by construction, which is the right shape for a tool whose targets are user-named: the bound travels with the invocation, not the code. The honest limits: `fetchSummaries` reads each body fully to count bytes, so an enormous body is held in memory once per in-flight worker; the five-second timeout is fixed, not an option; and the atomic write's durability claim stops at the rename — directory-entry syncing after rename is platform territory this course does not enter. Each is a named extension point, not a hidden one.

One typed limit worth naming: the iterator-claim runner gives each worker its item through the iterator's own `done` narrowing, which is exact for `readonly T[]` inputs — but a worker signature that fixed `R` by annotation, as `fetchSummaries` does, is what keeps the failure member's `error` field honest. Loosen that annotation and the union widens with it; the types travel together.

## Before moving on
<!-- bite: 0b07fcb7-fd10-4489-a4c2-7f41fd24f632 -->

The programme now fetches with a bound, writes atomically, and carries ten tests that passed before the command was replaced and still pass after — compiled, not just run, so the tests' own reads are proved too. What remains unmeasured is everything the tests deliberately do not claim: how much faster bounded fetching actually is than sequential, and whether the aggregator's deliberate list scan matters at log scale.

**Done when** `npx tsc && node --test dist/test/` prints ten pass and zero fail, the Step 7 report matches your prediction, and you can state the peak-concurrency claim your suite proves.

**Next:** [[languages/14-typescript/20-capstone-3-tests-timing-and-shipping|20 — Capstone 3: Tests, Timing and Shipping]]. Measure sequential against bounded, swap the list scan for a `Set` with the tests unchanged, and ship a clean copy.

## Related
<!-- bite: 88e2ccc5-40c3-4c30-ab2c-5e7449afc217 -->

- [[languages/14-typescript/18-capstone-1-spec-parser-and-aggregator|Previous: Capstone 1 — Spec, Parser and Aggregator]]
- [[languages/13-javascript/17-promises-and-async-await|Promises and Async/Await]] — the launch-first shape this lesson bounds
- [[languages/14-typescript/09-generics|Generics]] — the inference this lesson's call sites rely on

## About this lesson
<!-- bite: 535a4a70-2699-4105-94df-29e7b0568314 -->

- **Run-verified:** the complete programme assembled from this lesson's steps (bounded fetcher, report with atomic write, stub server, both `node:test` files, and the full command replacing the interim one) was compiled and run on this machine during the capstone build, with TypeScript 5.9.3 (run from the neighbouring project's local `node_modules`, as [[languages/14-typescript/18-capstone-1-spec-parser-and-aggregator|lesson 18]]'s About records) under the strict-plus-flagged `tsconfig.json`: the compile was clean, the suite printed $10$ tests, $10$ pass, $0$ fail, and the Step 7 stub run wrote the printed report (fetched lines $200$/$23$ bytes, $404$/$12$ bytes, $200$/$23$ bytes, in input order) with exit $0$. The extraction re-check of the assembled programme as printed here is reported in the final capstone lesson.
- **Level:** Intermediate. **Covers:** Capstone part 2 of 3 — generic bounded concurrent fetch over a local stub only, discriminated fetch summaries, atomic report write, typed `node:test` suite, full command.
- **Reported, not run:** any non-local URL — every fetch here targeted `127.0.0.1` or an injected fake, by design.
