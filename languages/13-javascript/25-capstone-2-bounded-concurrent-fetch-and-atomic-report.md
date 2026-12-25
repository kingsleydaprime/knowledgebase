---
id: f77294dc-3878-4d4d-8657-03d41766cdf2
---

# Capstone 2: Bounded Concurrent Fetch and Atomic Report

**Keep yesterday's programme; add bounded fetching, an atomic report, and tests that lock every total in.**

## Before you start
<!-- bite: 1c8d35a9-72b4-4e06-9a53-6d2f84b107ce -->

You should be able to run the interim command from [[languages/13-javascript/24-capstone-1-spec-parser-and-aggregator|24 — Capstone 1: Spec, Parser and Aggregator]], launch promises before awaiting them from [[languages/13-javascript/17-promises-and-async-await|17 — Promises and Async/Await]], and trace microtask drains from [[languages/13-javascript/16-the-event-loop|16 — The Event Loop]].

After this lesson you will be able to:

1. Run named URLs through your own bounded-concurrency helper over `fetch`, against a local stub only.
2. Write a report file atomically: temp file in the same folder, sync, rename.
3. Replace the interim command with the full one: `--url`, `--concurrency`, `--out`.
4. Prove parser, aggregator, fetcher and report with a `node:test` suite.

Study route: build Steps 1 to 3, then the two test files, then replace the command and run it against the stub.

## What the second half is
<!-- bite: 4e71b9d2-8a35-4f60-bd27-91c45e06a738 -->

The interim command reads logs and prints. A finished tool also summarises named URLs — here, only URLs you list explicitly, and in every run of this course only the local stub — and writes its summary to a file that a crash cannot leave half-written. This lesson adds those two halves plus the tests that pin the first half's behaviour before anything gets faster. Timing comes last lesson; correctness locks first.

## Think of it like this
<!-- bite: 9b63d1c7-2e48-4a15-8f06-3c7d52a91b84 -->

Think of a workshop with only three phone lines. Jobs are pinned to a board in order. Three workers each take the next unclaimed job, ring, wait for the answer, then take the next. One worker ringing longer than the others does not stop the other two, and no fourth worker exists to grab a fourth line. When the board is empty, the tickets are read back in board order, not in the order the calls finished.

**Where the analogy stops working.** Workers are people and could claim a job at the same instant. The JavaScript runners cannot: taking the next index and incrementing it happen with no `await` between them, and the event loop runs that stretch atomically. The bound is not diligence — it is arithmetic on the stack.

## Where we stopped
<!-- bite: 63a7e50f-5d21-4b89-ae74-0c9f3126b85d -->

`logwatch-js/` holds the spec, the sample log, `logwatch/parser.mjs`, the list-scan `logwatch/aggregate.mjs`, and the interim `logwatch.mjs` printing the Step 6 totals from the previous lesson. Nothing is renamed or deleted. This lesson adds three files beside them, two test files, and replaces `logwatch.mjs` in full — the interim version's behaviour (totals, exit codes) is what the tests now protect while the command grows.

## Terms used in this lesson
<!-- bite: 27f04bde-91c3-4a65-b802-6e5d17a38f49 -->

1. **Bounded concurrency**: Running several workers at once, with a hard ceiling on how many. The ceiling, not the hope of politeness, is the point.
2. **Runner**: One async loop that repeatedly claims the next item and awaits its worker. Exactly `limit` runners exist, so at most `limit` workers are ever in flight.
3. **Worker**: The async function a runner calls for one item. In `fetchSummaries` the worker is one `fetch` plus reading its body.
4. **Fetch summary**: One result record per URL — ok or not, status, body size in bytes, and an error string when there is one. Failures are records, not throws.
5. **Stub server**: A tiny local HTTP server standing in for the real thing. Every fetch in this course targets it and nothing else.

## Terms used in this lesson: the write
<!-- bite: 85c29a14-46d0-4f73-a961-2b7e30d5f184 -->

6. **Atomic write**: Writing a temp file completely, then renaming it over the destination in one step. Readers see the old file or the new file, never half of either.
7. **Rename**: The filesystem operation moving a path over another. Within one folder it is a single metadata step, not a copy.
8. **Sync**: `handle.sync()` flushing the temp file's bytes to storage before the rename, so the renamed file is complete on disk, not merely written into a buffer.
9. **Test suite**: The `node:test` files run with `node --test`. Each test is a claim the programme must keep making after future edits.

## Step 1: `logwatch/bounded-fetch.mjs` — part 1: the runners
<!-- bite: 3a57c820-64e1-4b39-9f02-81d6a247c53b -->

Create `logwatch/bounded-fetch.mjs`. `mapBounded` is the [[languages/13-javascript/17-promises-and-async-await|lesson 17]] launch-first shape with a ceiling: a fixed pool of runner loops shares one `nextIndex`, and the claim step — take the shared counter, then increment it — contains no `await`, so two runners can never claim the same item. Results are written by index, which is how input order survives any completion order.

```js
export async function mapBounded(items, limit, worker) {
  if (!Number.isInteger(limit) || limit < 1) {
    throw new RangeError("limit must be a positive integer");
  }
  const results = new Array(items.length);
  let nextIndex = 0;
  async function runner() {
    while (nextIndex < items.length) {
      const index = nextIndex;
      nextIndex += 1;
      results[index] = await worker(items[index], index);
    }
  }
```

**Done when** you can explain why the limit, not the loop, is what bounds the workers in flight.

## Step 1: `logwatch/bounded-fetch.mjs` — part 2: starting the pool
<!-- bite: 71d9c406-25b8-4e53-8c17-40a95d61e204 -->

Continue the function. Exactly `Math.min(limit, items.length)` runners start — no runner is created for work that does not exist — and `Promise.all` waits for the pool, not the items. A limit below $1$ is rejected up front, since a pool of zero runners would silently return holes.

```js
  const runnerCount = Math.min(limit, items.length);
  const runners = Array.from({ length: runnerCount }, () => runner());
  await Promise.all(runners);
  return results;
}

```

**Done when** you can trace who claims index $0$, and why no second runner can claim it too.

## Step 1: `logwatch/bounded-fetch.mjs` — part 3: one fetch, as a record
<!-- bite: e04a8b73-39c2-4d65-a728-51f90c3647d5 -->

Now the worker half. Each URL gets one guarded `fetch` (five-second timeout), its body is read for an honest byte count, and every outcome becomes a record. No throw escapes the worker.

```js
export async function fetchSummaries(urls, limit, fetchFn = fetch) {
  return mapBounded(urls, limit, async (url) => {
    try {
      const response = await fetchFn(url, {
        signal: AbortSignal.timeout(5000),
      });
      const text = await response.text();
      const summary = {
        url,
        ok: response.ok,
        status: response.status,
        bytes: Buffer.byteLength(text),
      };
      if (!response.ok) {
        summary.error = `HTTP ${response.status}`;
      }
      return summary;
```

**Done when** you can say which of the three outcomes each field of the record describes.

## Step 1: `logwatch/bounded-fetch.mjs` — part 4: the failure record
<!-- bite: 98b2f65a-54d0-4a21-9e83-67c310b54a29 -->

Finish the file with the catch branch. A thrown fetch becomes `status` $0$ with the error's message kept — searchable later, instead of a stack trace naming whichever runner happened to lose. The totals in a report stay readable because failures were demoted to data at the boundary where they occurred.

```js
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

**Done when** `bounded-fetch.mjs` is complete, and you can name the one place a batch-level rejection can still originate: the invalid-limit guard.

## Seeing runners and the write
<!-- bite: c6d81f30-18a4-4e07-b392-5f4a20d6891e -->

The two mechanisms this lesson adds, side by side.

![Bounded fetching with a fixed number of runner loops sharing one next index so at most the limit workers run at once and results keep input order, beside the atomic report write that writes and syncs a same-folder temp file then renames it over the destination](images/js-capstone-semaphore-atomic.svg)

Left side next, right side after it: runners claim by index, results land by index, and the report file appears all at once or not at all.

## Step 2: `logwatch/report.mjs` — part 1: rendering begins
<!-- bite: 0b94e52d-73a6-4c18-8e25-41d709a6b372 -->

Create `logwatch/report.mjs`. `renderReport` is a pure function of its inputs — sources, summary, fetch results — returning one string. Pure rendering is what lets the tests assert on report text without touching a disk, and lets the command print or write the identical bytes.

```js
import { open, rename, unlink } from "node:fs/promises";
import { topPaths } from "./aggregate.mjs";

export function renderReport({ sources, summary, fetchResults = [] }) {
  const lines = [];
  lines.push(`sources: ${sources.join(", ")}`);
  lines.push(`valid lines: ${summary.total}`);
  lines.push(`malformed lines: ${summary.malformed}`);
  lines.push(`bytes served: ${summary.bytesTotal}`);
  lines.push(`unique IPs: ${summary.uniqueIps}`);
```

**Done when** you can say why rendering is kept separate from writing.

## Step 2: `logwatch/report.mjs` — part 2: classes and top paths
<!-- bite: 42dd8175-6b3e-4a91-95c0-27f6a038d514 -->

Continue rendering. The interim command's inline printing moves here unchanged in shape — sorted status classes, then top paths through the same `topPaths` — so the printed summary and the written report can never drift into two formats.

```js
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

## Step 2: `logwatch/report.mjs` — part 3: the fetched section
<!-- bite: 95e1c607-2d84-4b17-a549-63f208b7651c -->

Continue with the fetched-URLs section, present only when URLs were named. Ok results print status and bytes; failures print status, bytes and the error before the URL, so a scanning eye meets the $404$ before the address that caused it.

```js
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

## Step 2: `logwatch/report.mjs` — part 4: the atomic write
<!-- bite: 6ac39d18-58b2-4f04-9d36-10e7b453f8a0 -->

Now `writeAtomic`. The temp path lives in the *same folder* as the destination — that is what makes the final `rename` a single metadata step instead of a cross-filesystem copy. The handle is written, synced, and closed in a `finally`, so a failed write still releases the file before the cleanup below runs.

```js

export async function writeAtomic(path, text) {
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

## Step 2: `logwatch/report.mjs` — part 5: cleanup on failure
<!-- bite: b634c820-f252-47cd-96c8-e6f5493d17c4 -->

Finish the file. On any failure the temp file is unlinked (and a missing temp file is not itself an error), then the original error rethrows: the caller reports it, the old destination — if one existed — is untouched, and no `.tmp` litter remains. `report.mjs` is now complete.

```js
  } catch (error) {
    await unlink(tempPath).catch(() => {});
    throw error;
  }
}
```

**Done when** you can name the three states a destination file can be in after this function returns or throws.

## Step 3: `stub-server.mjs` — part 1: the stub itself
<!-- bite: f7a1c903-4d68-4b52-9e14-82b6035f9d47 -->

Create `stub-server.mjs`. A loopback-only `node:http` server: every path answers $200$ JSON after $60$ ms, except `/missing` ($404$, $10$ ms). Local only — no external network in this course.

```js
import { createServer } from "node:http";

export function createStubServer() {
  return createServer((request, response) => {
    const isMissing = request.url === "/missing";
    const delayMs = isMissing ? 10 : 60;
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

## Step 3: `stub-server.mjs` — part 2: running it by hand
<!-- bite: a53d8e20-6f91-4b38-c975-208ea41d96b3 -->

Finish the file with the entry guard, the same shape as the command's. Run directly, it listens on the port named on the command line (default $4317$) and prints one line; imported, it only exports `createStubServer`, which the timing script in the final lesson uses to start its own instance on an ephemeral port.

```js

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

**Done when** `node stub-server.mjs 4317` in a spare terminal prints its listening line, and `Ctrl-C` stops it cleanly.

## Step 4: `test/parser-aggregate.test.mjs` — part 1: imports and the sample
<!-- bite: 29b5d064-71e8-4c42-8f19-5a03d6e97b42 -->

Create `test/parser-aggregate.test.mjs`, using only `node:test` and `node:assert/strict`. The sample is embedded as a template literal ending in a newline, on purpose.

```js
import assert from "node:assert/strict";
import { describe, test } from "node:test";
import { summarise, topPaths } from "../logwatch/aggregate.mjs";
import { parseLine, parseText } from "../logwatch/parser.mjs";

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

## Step 4: `test/parser-aggregate.test.mjs` — part 2: two parser tests
<!-- bite: 8e04b197-5c6d-4a85-bd31-72f90a54e613 -->

Continue with the parser claims: a valid line's fields, and the dash-plus-trailing-junk pair from the previous lesson's pitfalls. Each `test` is one claim, so a failure names the broken rule instead of a pile of them.

```js
describe("parser", () => {
  test("parses a valid line into fields", () => {
    const entry = parseLine(SAMPLE.split("\n")[0]);
    assert.equal(entry.ip, "203.0.113.7");
    assert.equal(entry.method, "GET");
    assert.equal(entry.path, "/index.html");
    assert.equal(entry.status, 200);
    assert.equal(entry.nbytes, 2326);
  });

  test("a dash byte count is zero, and junk after the line is malformed", () => {
    const dash = parseLine(SAMPLE.split("\n")[3]);
    assert.equal(dash.nbytes, 0);
    assert.equal(parseLine(`${SAMPLE.split("\n")[0]} trailing`), null);
    assert.equal(parseLine("not a log line"), null);
  });
```

**Done when** you can say which claim each of the two tests would catch if it failed.

## Step 4: `test/parser-aggregate.test.mjs` — part 3: the newline test
<!-- bite: d70a52c9-16b3-4e08-9f47-83021b5c6e95 -->

Add the trailing-newline test and close the parser describe. This is the test that would have caught the phantom-line bug if `parseText`'s pop were ever deleted.

```js

  test("a trailing newline adds no extra malformed line", () => {
    const entries = parseText(SAMPLE);
    assert.equal(entries.length, 8);
    assert.equal(entries.filter((entry) => entry === null).length, 1);
  });
});
```

**Done when** the parser half of the file is complete: fields, dash and junk, newline.

## Step 4: `test/parser-aggregate.test.mjs` — part 4: the count test
<!-- bite: 014be835-4a97-4d61-8e02-63c5f07a41b8 -->

Now the aggregator half. The count test pins last lesson's printed totals as values — valid, malformed, bytes, unique IPs, two status classes — so the coming internals change in the final lesson cannot move them silently.

```js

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

## Step 4: `test/parser-aggregate.test.mjs` — part 5: ties and empty input
<!-- bite: b962d6a1-3f74-4c90-ae28-51d8079e42c6 -->

Finish the file. `deepEqual` on the top-two pairs pins the tie-break (alphabetical path inside equal counts), and the empty-input half pins the zeros: forwarding the whole suite through an empty iterable must be boring, because production logs can be empty too. The file is now complete at five tests.

```js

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

**Done when** `test/parser-aggregate.test.mjs` holds five tests and you can run just it with `node --test test/parser-aggregate.test.mjs`.

## Step 5: `test/fetch-report.test.mjs` — part 1: imports
<!-- bite: 5c18e740-9d24-4b67-8f03-42a61d5e90b7 -->

Create `test/fetch-report.test.mjs` for the new halves. The fetcher tests inject a fake `fetch` function — the `fetchFn` parameter exists for exactly this — so the suite needs no server, no network and no timing luck beyond short real delays. The report tests use a real temporary directory, because atomicity is a filesystem claim and deserves filesystem evidence.

```js
import assert from "node:assert/strict";
import { readdir, readFile, mkdtemp } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, test } from "node:test";
import { summarise } from "../logwatch/aggregate.mjs";
import { fetchSummaries, mapBounded } from "../logwatch/bounded-fetch.mjs";
import { parseText } from "../logwatch/parser.mjs";
import { renderReport, writeAtomic } from "../logwatch/report.mjs";

const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

```

**Done when** you can say why the concurrency bound is tested with a fake, while the atomic write is tested with real files.

## Step 5: `test/fetch-report.test.mjs` — part 2: the bound, measured
<!-- bite: 47e9a3d5-1b62-4c08-9d35-60f214a87c93 -->

Continue with the bound test. The worker counts active invocations; five items at clearly different delays finish out of order, yet the results must come back in input order, and the peak active count must be exactly the limit $2$ — not merely at most: a pool that secretly ran one at a time would also be a bug, and this test would know.

```js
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

## Step 5: `test/fetch-report.test.mjs` — part 3: the guard and the fake
<!-- bite: c83091f4-556d-4a72-8e19-0d641985b207 -->

Add the limit-guard test and the fake fetch, answering in three shapes: ok, HTTP failure, thrown failure. The guard is pinned by error class, not message text.

```js

  test("a limit below one is a RangeError", async () => {
    await assert.rejects(mapBounded([1], 0, async (x) => x), RangeError);
  });

  test("fetchSummaries reports ok, HTTP failure and thrown failure", async () => {
    const fakeFetch = async (url) => {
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
      return { ok: true, status: 200, text: async () => '{"ok":true}' };
```

**Done when** you have predicted the three `[ok, status]` pairs the next chunk asserts.

## Step 5: `test/fetch-report.test.mjs` — part 4: three outcomes as records
<!-- bite: 92d6b805-3a47-4e61-bc08-71f453a90d26 -->

Finish the describe. Three records arrive as data, with the thrown error's message kept on the third. One refused URL did not reject the batch: that sentence is the test.

```js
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
    assert.equal(results[2].error, "connection refused");
  });
});
```

**Done when** the bounded-concurrency describe holds three tests and the file's fake has covered all three outcome shapes.

## Step 5: `test/fetch-report.test.mjs` — part 5: rendering test
<!-- bite: 65b0e218-8c39-4d54-a716-09e234f85d61 -->

Open the report describe with the pure half: rendering a one-malformed-line summary must print the zero and the one. `assert.match` against the rendered string checks the lines without pinning the whole document byte for byte.

```js

describe("report", () => {
  test("renders the summary lines", () => {
    const summary = summarise(parseText("bad line\n"));
    const report = renderReport({ sources: ["x.log"], summary });
    assert.match(report, /valid lines: 0/);
    assert.match(report, /malformed lines: 1/);
  });
```

**Done when** you can say why this half needs no filesystem at all.

## Step 5: `test/fetch-report.test.mjs` — part 6: the atomic write, on disk
<!-- bite: 1f84a690-4b65-4e23-9c80-57d302a61e94 -->

Finish the file with the filesystem half: write twice into a fresh temporary directory, read back the second content, and list the directory. Exactly one file — the destination — may exist: the temp file was renamed away both times, which is the observable form of "no torn file, no litter". The suite now holds ten tests.

```js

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

Run the whole suite before touching the command:

```bash
node --test test/
```

**Done when** all ten tests pass, and the summary line reads ten pass, zero fail.

## Step 6: `logwatch.mjs` — part 1: imports and parseArgs begins
<!-- bite: ad92f501-6c14-4d83-9e25-83b1075a2c46 -->

Now replace `logwatch.mjs` in full with the finished command. First chunk: the imports it gains, the usage line naming all three options, and the start of the hand-rolled argument parser — paths, repeated `--url` values, and a concurrency defaulting to $3$.

```js
import { readFile } from "node:fs/promises";
import { summarise } from "./logwatch/aggregate.mjs";
import { fetchSummaries } from "./logwatch/bounded-fetch.mjs";
import { parseText } from "./logwatch/parser.mjs";
import { renderReport, writeAtomic } from "./logwatch/report.mjs";

const USAGE =
  "usage: node logwatch.mjs <log-file>... [--url URL]... " +
  "[--concurrency N] [--out FILE]";

function parseArgs(argv) {
  const options = { paths: [], urls: [], concurrency: 3, out: null };
  for (let index = 0; index < argv.length; index += 1) {
    const arg = argv[index];
    if (!arg.startsWith("--")) {
      options.paths.push(arg);
```

**Done when** you can say why the parser is a loop with an index rather than a `--flag=value` split.

## Step 6: `logwatch.mjs` — part 2: option values
<!-- bite: 304ac77e-25d8-4f91-bc46-91e2035a7f18 -->

Continue `parseArgs`. Each valued option consumes the next argument, and a missing or dashed value is an error rather than a guess; `--concurrency` must parse to a positive integer here, before any file is read, so a typo fails at the door with exit code $2$.

```js
    } else if (arg === "--url" || arg === "--concurrency" || arg === "--out") {
      const value = argv[index + 1];
      if (value === undefined || value.startsWith("--")) {
        throw new Error(`${arg} needs a value`);
      }
      index += 1;
      if (arg === "--url") {
        options.urls.push(value);
      } else if (arg === "--out") {
        options.out = value;
      } else {
```

**Done when** you can predict the message for `--url` given with nothing after it.

## Step 6: `logwatch.mjs` — part 3: refusal shapes
<!-- bite: 6e51b9c4-17a2-4c83-ae59-40d8062f35a9 -->

Finish `parseArgs` and open `main`. Unknown options and a missing log file are usage errors — printed with the usage line and exit code $2$ — while failures after parsing (a missing file, a failed write) take the other branch below with $1$. The two codes are the command's whole error vocabulary.

```js
        const parsed = Number(value);
        if (!Number.isInteger(parsed) || parsed < 1) {
          throw new Error("--concurrency must be a positive integer");
        }
        options.concurrency = parsed;
      }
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

## Step 6: `logwatch.mjs` — part 4: read, fetch, render
<!-- bite: bd03f7e5-9a46-4c70-9571-62e8043c19b5 -->

Continue `main`. Log reading is unchanged; fetching happens only if URLs were named; one `renderReport` string then prints or writes. They cannot disagree.

```js

export async function main(argv) {
  let options;
  try {
    options = parseArgs(argv);
  } catch (error) {
    console.error(USAGE);
    console.error(`logwatch: ${error.message}`);
    return 2;
  }
  try {
    const entries = [];
    for (const path of options.paths) {
      const text = await readFile(path, "utf8");
      entries.push(...parseText(text));
    }
```

**Done when** you can name the moment the fetch results enter the report: once, as an array, before rendering.

## Step 6: `logwatch.mjs` — part 5: print or write
<!-- bite: e5f70a29-314b-4d58-a926-74c105e83f67 -->

Finish the success path and the error branch, then the entry guard — identical to the interim file's, so the replacement changed behaviour without changing importability. With `--out`, the command prints one confirmation line and nothing else; the report itself lives only in the file.

```js
    const fetchResults =
      options.urls.length > 0
        ? await fetchSummaries(options.urls, options.concurrency)
        : [];
    const report = renderReport({
      sources: options.paths,
      summary: summarise(entries),
      fetchResults,
    });
    if (options.out === null) {
      process.stdout.write(report);
    } else {
      await writeAtomic(options.out, report);
      console.log(`wrote ${options.out}`);
    }
```

**Done when** you can predict stdout for a run with `--out`, before running it.

## Step 6: `logwatch.mjs` — part 6: the guard closes the file
<!-- bite: 88c4d102-2b59-4e06-a371-59f0136d45a8 -->

The final chunk is the guard you already know from the interim file — kept byte-for-byte, so importing `main` in a test still runs nothing. The replacement is complete at eighty-six lines, and the ten tests from Steps 4 and 5 are its specification.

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

**Done when** `node logwatch.mjs data/sample.log` still prints last lesson's totals, now through `renderReport`.

## Step 7: Two terminals — the stub and the full run
<!-- bite: 17d5a248-6b83-4a07-9f52-28c490d73e15 -->

Terminal one starts the stub; leave it running. In terminal two, name three stub URLs — two ok, one missing — with concurrency $2$ and an output file:

```bash
node stub-server.mjs 4317
```

```bash
node logwatch.mjs data/sample.log --url http://127.0.0.1:4317/a --url http://127.0.0.1:4317/missing --url http://127.0.0.1:4317/b --concurrency 2 --out report.txt
```

**Done when** terminal two prints `wrote report.txt` and exits $0$.

## Step 7: What the report holds
<!-- bite: 4a96e031-7d25-4b80-9e48-61c302a57f93 -->

What it printed here (Node `v26.13.1`), read back from `report.txt`:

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

## The JavaScript in this lesson
<!-- bite: 62f3a810-95d2-4b47-ae16-38c1085c74f9 -->

1. **Shared-index runner pool**: claiming `nextIndex` with no `await` in between is atomic on the event loop, so `limit` runners bound in-flight workers exactly.
2. **Results by index**: `results[index] = ...` decouples completion order from report order — the `/missing` line proves it in the run.
3. **`fetch` with `AbortSignal.timeout`**: a hanging server is bounded to $5$ seconds and becomes a failure record, not a frozen command.
4. **`node:fs/promises` handle with `sync()`**: write, flush to storage, close, then `rename` — the atomic pattern in promise form, with the temp file in the destination's folder.
5. **`node:test` with injected fakes**: the `fetchFn` parameter is the seam the suite drives; no server, no network, deterministic outcomes.
6. **Exit codes $2$ and $1$**: usage errors before any work, runtime failures after — set through `process.exitCode` so queued work drains.

## Common pitfalls and traps
<!-- bite: f08c5d74-26a9-4b53-9c71-15e8304a62d8 -->

1. **Unbounded fan-out.** Launching a thousand `fetch` calls because `Promise.all` allows it floods the target and holds a thousand bodies in memory. The bound is a design decision, placed where the work is launched.
2. **Letting a worker throw.** One rejected runner rejects `Promise.all` and can strand the batch — or worse, surface as an unhandled rejection from a runner nobody awaits. Demote failures to records inside the worker.
3. **Temp file in the wrong folder.** A rename across filesystems is copy-then-delete, not atomic. Same folder as the destination, always — the temp path here is built from the destination path for that reason.
4. **Writing straight to the destination.** `writeFile(destination, ...)` truncates first; a crash mid-write leaves neither the old report nor the new one. Temp, sync, rename.
5. **Assuming result order is finish order.** It is input order, by construction. Code that expects the fastest answer first has chosen `race`, whether it knows it or not.
6. **Testing concurrency with real timing alone.** Sleeps make suites flaky. Count active workers instead — the peak assertion is exact on every run.

## Check your understanding
<!-- bite: 3d62a751-8e04-4b39-a572-51f09c264e83 -->

Try each one before you open the answer.

1. <!-- q: mcq id="68db1e22" -->
   `mapBounded` starts exactly three runners for twenty items at limit $3$. How many workers can be in flight at once?

   - [ ] Twenty, one per item
   - [x] At most three — one per runner
   - [ ] Three per item

   <details><summary>Answer</summary>

   At most three. Each runner awaits its worker before claiming the next index, and there are only three runners, so a fourth worker cannot start until one of the three finishes.

   </details>

2. <!-- q: exact id="9175411e" answer="RangeError" -->
   Calling `mapBounded` with limit $0$ rejects with what error type?

   <details><summary>Answer</summary>

   `RangeError` — the guard at the top of `mapBounded`, asserted by class in the suite.

   </details>

3. <!-- q: gap id="8f404209" answers="rename|renames" -->
   `writeAtomic` finishes by calling ___ to move the synced temp file over the destination in one step.

   <details><summary>Answer</summary>

   `rename`. Same-folder rename is the atomic step; everything before it is preparation in a file nobody reads yet.

   </details>

## Check your understanding: three more
<!-- bite: 71a9c504-52d8-4b66-ae91-03f7c492b815 -->

Try these before opening an answer.

1. <!-- q: mcq id="daecb225" -->
   `/missing` answers in $10$ ms; `/a` and `/b` take $60$ ms. In the report, which fetched line prints first?

   - [ ] `/missing`, because it finished first
   - [x] `/a`, because results keep input order
   - [ ] Whichever the network order gives

   <details><summary>Answer</summary>

   `/a`. Results are stored by input index and rendered in that order; completion order decided only which runner became free first.

   </details>

2. <!-- q: open id="15192c14" -->
   Why must the claim step — read `nextIndex`, then increment it — contain no `await`?

   <details><summary>Answer</summary>

   Because the atomicity of that stretch is the whole claiming mechanism. JavaScript runs synchronous stretches to completion on one stack; the moment an `await` sits between the read and the increment, a second runner can observe the same index and both workers process one item while another item is skipped.

   </details>

3. <!-- q: open id="2f4e0ae6" -->
   A crash strikes during `writeAtomic` after the sync but before the rename. What does the destination hold, and what litter can remain, where?

   <details><summary>Answer</summary>

   The destination still holds its previous complete contents, because nothing has renamed over it yet. The one piece of litter is the synced temp file sitting beside it in the same folder — visible, harmless to readers of the destination, and removable by hand; the function's own cleanup path only runs when the process lives to catch the failure.

   </details>

## Check your understanding: worked problems
<!-- bite: 59a31f08-47c5-4d82-b609-13e8a07542f6 -->

Work each one before you open the answer.

1. <!-- q: exact id="184a23be" answer="120" -->
   The stub delays every ok path by $60$ ms. Six ok fetches at concurrency $3$: what is the modelled wait from the delays alone?

   <details><summary>Answer</summary>

   $\text{rounds} = 6 \div 3$ (six fetches, three at a time)

   $\text{rounds} = 2$ (divide)

   $\text{wait} = 2 \times 60$ (two rounds, each one delay)

   $\text{wait} = 120$ (multiply)

   $120$ ms — modelled from the delays only. The final lesson measures the real elapsed time, overhead included.

   </details>

2. <!-- q: exact id="cb093372" answer="360" -->
   The same six fetches run one at a time. What is the modelled wait from the delays alone?

   <details><summary>Answer</summary>

   $\text{wait} = 6 \times 60$ (six fetches, each waiting for the last to finish)

   $\text{wait} = 360$ (multiply)

   $360$ ms — exactly the sum the bounded version above divides into rounds.

   </details>

3. <!-- q: exact id="4b0d318f" answer="2" -->
   A run names one ok URL, one stub $404$, and one URL whose connection is refused. How many of the three fetch records have `ok` equal to `true`?

   <details><summary>Answer</summary>

   $\text{ok} = 1$ (the ok URL)

   $\text{ok} = 1 + 0$ (the $404$ record is not ok)

   $\text{ok} = 1$ (add)

   $\text{ok} = 1 + 0$ (the refused record is not ok)

   $\text{ok} = 1$ (add)

   $1$ — the other two are records too, with `ok` false and an error kept.

   </details>

4. <!-- q: gap id="19f76127" answers="own|same" -->
   A secretly serial pool peaks at $1$ active worker. Against an assertion of `peak` exactly $2$, it would ___ the test.

   <details><summary>Answer</summary>

   Fail. `peak` asserted equal to $2$ catches a pool degraded to one-at-a-time execution, which a `<=` assertion would wave through while the programme quietly lost its concurrency.

   </details>

## Practice — independent task
<!-- bite: c53e7b19-26a4-4d85-bc39-51f07a264d83 -->

In your `logwatch-js/`, with the stub running in terminal one:

1. Run the full command twice on `data/sample.log` naming the same three stub URLs: once with `--concurrency 1`, once with `--concurrency 3`, writing to two different `--out` files. Predict both fetched sections before running.
2. Diff the two reports (print both) and name every line that differs — and every line that must not.

**Done when** both reports carry identical totals and identical fetched lines in identical order, any difference is confined to nothing but file choice, and you can explain why order survived a concurrency change.

## Your project so far
<!-- bite: 9e07c4b5-61a3-4d28-b950-37c210486f3a -->

```text
logwatch-js/
├── SPEC.md                              ← the written contract from capstone 1
├── data/sample.log                      ← eight lines: one malformed, one dash
├── logwatch/parser.mjs                  ← anchored CLF pattern, frozen entries
├── logwatch/aggregate.mjs               ← one-pass totals (list-scan IPs still)
├── logwatch/bounded-fetch.mjs           ← shared-index runners, fetch records
├── logwatch/report.mjs                  ← rendering + atomic temp-sync-rename
├── logwatch.mjs                         ← full command: --url/--concurrency/--out
├── stub-server.mjs                      ← local stub: 60 ms ok, 10 ms 404
└── test/
    ├── parser-aggregate.test.mjs        ← five tests: fields, counts, ties
    └── fetch-report.test.mjs            ← five tests: bound, outcomes, atomicity
```

The generated `report.txt` exists only where a run's `--out` put it, and is output, not source.

## Tradeoffs, limits and extensions
<!-- bite: 2d65f98b-48c1-4e73-b516-80f20739a4c6 -->

The ceiling is chosen by the caller (`--concurrency`, default $3$) and enforced by construction, which is the right shape for a tool whose targets are user-named: the bound travels with the invocation, not the code. The honest limits: `fetchSummaries` reads each body fully to count bytes, so an enormous body is held in memory once per in-flight worker; the five-second timeout is fixed, not an option; and the atomic write's durability claim stops at the rename — directory-entry syncing after rename is platform territory this course does not enter. Each is a named extension point, not a hidden one.

## Before moving on
<!-- bite: 74b80d52-1f95-4a63-c802-58e30417d629 -->

The programme now fetches with a bound, writes atomically, and carries ten tests that passed before the command was replaced and still pass after. What remains unmeasured is everything the tests deliberately do not claim: how much faster bounded fetching actually is than sequential, and whether the aggregator's deliberate list scan matters at log scale.

**Done when** `node --test test/` prints ten pass and zero fail, the Step 7 report matches your prediction, and you can state the peak-concurrency claim your suite proves.

**Next:** [[languages/13-javascript/26-capstone-3-tests-timing-and-shipping|26 — Capstone 3: Tests, Timing and Shipping]]. Measure sequential against bounded, swap the list scan for a `Set` with the tests unchanged, and ship a clean copy.

## Related
<!-- bite: 5d91b273-83c4-4e57-ae26-64f310582a94 -->

- [[languages/13-javascript/24-capstone-1-spec-parser-and-aggregator|Previous: Capstone 1 — Spec, Parser and Aggregator]]
- [[languages/13-javascript/17-promises-and-async-await|Promises and Async/Await]] — the launch-first shape this lesson bounds
- [[languages/13-javascript/16-the-event-loop|The Event Loop]] — why the claim step has no `await` in it

## About this lesson
<!-- bite: 0c47e18b-95a6-4d31-b748-1e5f09c263d7 -->

- **Run-verified:** the complete programme assembled from this lesson's steps (bounded fetcher, report with atomic write, stub server, both `node:test` files, and the full command replacing the interim one) was run on this machine during the capstone build, on Node `v26.13.1`: the suite printed $10$ tests, $10$ pass, $0$ fail, and the Step 7 stub run wrote the printed report (fetched lines $200$/$23$ bytes, $404$/$12$ bytes, $200$/$23$ bytes, in input order) with exit $0$. The extraction re-check of the assembled programme as printed here is reported in the final capstone lesson.
- **Level:** Intermediate. **Covers:** Capstone part 2 of 3 — bounded concurrent fetch over a local stub only, atomic report write, `node:test` suite, full command.
- **Reported, not run:** any non-local URL — every fetch here targeted `127.0.0.1` or an injected fake, by design.
