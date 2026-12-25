---
id: 752d5d87-72ad-4ddd-9cfa-070c07ca9079
---

# Capstone 3: Tests, Timing and Shipping

**Measure first, swap one line-shape, prove nothing moved, then ship a clean copy a stranger can run.**

## Before you start
<!-- bite: f5fbf533-30cd-4a72-b72b-02b7d29f44cf -->

You should be able to run the full command and its ten tests from [[languages/14-typescript/19-capstone-2-bounded-fetch-and-atomic-report|19 — Capstone 2: Bounded Fetch and Atomic Report]], explain why `Set` membership beats a list scan from [[languages/13-javascript/18-maps-sets-and-weak-collections|18 — Maps, Sets and Weak Collections]], and read a sequential-versus-concurrent result from [[languages/13-javascript/17-promises-and-async-await|17 — Promises and Async/Await]].

After this lesson you will be able to:

1. Build a workload large enough for the list-scan IP check to feel, and time it with `performance.now()`.
2. Replace the `includes` list with a `Set<string>` in `summarise`, changing no behaviour the tests can see.
3. Measure sequential against bounded fetching on the local stub and state the result as an inequality with its run attached.
4. Ship `logwatch-ts/` as a clean copy: README, tests green from a fresh folder, no hidden state.

Study route: workload and probe first, then the one-shape swap and its re-measure, then the fetch timing, then the clean copy.

## What shipping means here
<!-- bite: 28652777-4554-4533-a263-4c7f0df10267 -->

A programme you have only ever run in its birth folder is a claim, not a tool. Shipping here means three verifiable things: the whole folder copies to a fresh place, rebuilds there from its own sources with its pinned compiler, and runs there; a stranger can follow the README without you in the room; and the numbers on the tin are measured, with the workload and the run named next to them. The tests already lock the behaviour — this lesson earns the speed claims the same way, by measuring before and after.

## Think of it like this
<!-- bite: 056a15a3-771d-4cb8-b544-d4e3713c9f53 -->

Think of timing a relay team. You do not guess who is slow; you stopwatch each leg, find the leg where time actually goes, and fix that leg. Then you run the whole race again, because a fix that helps one leg and tangles the handover is not a fix — and the stopwatch, not enthusiasm, decides whether the second run was faster.

**Where the analogy stops working.** Relay legs are fixed and the track is the same every run. Here the "track" includes fetch overhead and machine noise, so elapsed times wobble between runs. The honest claim is therefore an inequality that held on the run you printed — bounded under sequential — with the delay model beside it, never an exact millisecond promised to the next runner.

## Where we stopped
<!-- bite: 9bc38b82-375b-4ba4-b7d9-3b92bebbf6f0 -->

`logwatch-ts/` holds the complete programme from the previous lesson: spec, sample, parser, aggregator, bounded fetcher, report, full command, stub server, and ten passing tests. Two known debts were left on purpose and named in that lesson: the aggregator still scans a list for every IP, and nothing has been timed. This lesson pays both debts in order — measure, swap, re-measure — and otherwise changes no behaviour.

## Terms used in this lesson
<!-- bite: 9435094e-813b-4033-8109-1febc3bf6b40 -->

1. **Workload**: A deliberately sized input — here $60{,}000$ entries over $2{,}000$ distinct IPs — large enough that the cost under examination can be felt at all.
2. **Elapsed time**: One `performance.now()` reading subtracted from a later one. In synchronously timed code it measures that code plus whatever the machine did meanwhile, which is why single runs are quoted with their workload.
3. **List scan**: Testing membership with `includes`, which walks the seen list until it finds the value or reaches the end. Worst case per entry grows with the number of distinct IPs already seen.

## Terms used in this lesson: reading the output
<!-- bite: 0002a7d9-b0e8-456c-a2b9-4d01d7ae94a3 -->

4. **Set membership**: Testing with `add` on a `Set<string>`, where membership does not walk the collection. The aggregator's contract changes nothing; only the checking shape does — and the `Summary` interface the rest of the programme reads never moves.
5. **Inequality claim**: A result stated as one side under the other — bounded time under sequential time — which survives run-to-run wobble that exact numbers would not.
6. **Clean copy**: The project folder copied to a fresh location and rebuilt there with its pinned `typescript` and `@types/node` from `package.json`. Anything that only worked by accident of the birth folder fails loudly in a clean copy, which is its purpose.

## Step 1: The workload that can feel the flaw
<!-- bite: 4e51733c-5e7a-4364-8b55-ca79b2d3cf0b -->

The list scan's cost is $O(n \times u)$ in the worst case — $n$ entries, each scanning up to $u$ distinct IPs already seen. At sample scale ($8$ lines) that is invisible; at $60{,}000$ entries over $2{,}000$ distinct IPs it is the difference between a boring pass and a visible one. Build that workload in a probe beside the shipped sources, timed around one call each: a list-scan copy of the aggregator's logic kept inside the probe itself, against the project's current `summarise`. The probe is measurement tooling, printed in full over the next four bites, so the comparison survives the swap.

**Done when** the workload's size is written down — entries, distinct IPs — before any timing is quoted.

## Step 1: `scripts/probe.ts` — part 1: the list-scan copy begins
<!-- bite: 2bb5a382-a7b2-4fc5-b1e8-41cecc8654fc -->

Create `scripts/probe.ts`. Its first half is the pre-swap aggregator's logic as a local typed function over plain `LogEntry[]` values — no tag test needed, since the workload entries are entries by construction.

```ts
import { summarise } from "../src/aggregate.js";
import type { Summary } from "../src/aggregate.js";
import type { LogEntry } from "../src/parser.js";

function summariseListScan(
  entries: readonly LogEntry[],
): Summary {
  const summary: Summary = {
    total: 0,
    malformed: 0,
    bytesTotal: 0,
    byStatusClass: new Map<string, number>(),
    byPath: new Map<string, number>(),
    uniqueIps: 0,
  };
```

## Step 1: `scripts/probe.ts` — part 1 continued: the pass begins
<!-- bite: abd949ff-de59-43a2-b3a2-13a13bdd2d5e -->

Continue inside the function. Keeping the before-logic inside the probe means it cannot drift when the shipped aggregator changes — the whole point of a before-copy.

```ts
  const seenIps: string[] = [];
  for (const entry of entries) {
```

**Done when** you can say why the probe needs its own copy instead of importing the current aggregator twice.

## Step 1: `scripts/probe.ts` — part 2: the scan itself
<!-- bite: 8ba99a26-f6a1-444c-81e6-ec315dd8fdf0 -->

Continue the probe function: same five updates per entry, same `includes` walk, without the tag branch.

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

**Done when** you can point at the one line — the `includes` test — whose cost this probe exists to expose.

## Step 1: `scripts/probe.ts` — part 3: building the workload
<!-- bite: 74028213-0382-4382-845d-9d66b012fae1 -->

Continue the probe with the workload itself: $60{,}000$ entries cycling $250$ addresses in each of $8$ third-octet values, every entry a plain `LogEntry` object exactly as the parser would produce one (minus the freeze, which timing does not care about and the probe does not claim).

```ts

const entries: LogEntry[] = [];
for (let i = 0; i < 60000; i += 1) {
  entries.push({
    kind: "entry",
    ip: `10.0.${Math.floor(i / 250) % 8}.${i % 250}`,
    timestamp: "t",
    method: "GET",
    path: "/index.html",
    protocol: "HTTP/1.1",
    status: 200,
    nbytes: 10,
  });
}
```

**Done when** the probe builds $60{,}000$ entries spanning $2{,}000$ distinct IPs.

## Step 1: `scripts/probe.ts` — part 4: timing the list side
<!-- bite: 8056631d-0dc0-449c-a733-c6d50853d5de -->

Continue with the before-timing. One assertion of honesty is built in: the unique count prints beside the milliseconds, because a fast wrong answer would be a worse bug than a slow right one.

```ts

let started = performance.now();
const beforeSummary = summariseListScan(entries);
console.log(
  "list includes()",
  Math.round(performance.now() - started),
  "ms unique",
  beforeSummary.uniqueIps,
);
```

**Done when** you can say which number in this chunk would expose a timing run over the wrong entries.

## Step 1: `scripts/probe.ts` — part 5: timing the current one
<!-- bite: 01780de4-a8ef-446e-a206-b31c73e01170 -->

Finish the probe. Run it now, at baseline, and predict: both sides are the list-scan algorithm, so the two lines should land in the same neighbourhood. That baseline is what makes the after-swap run believable — the probe is not rigged to flatter the new code.

```ts

started = performance.now();
const currentSummary = summarise(entries);
console.log(
  "current summarise()",
  Math.round(performance.now() - started),
  "ms unique",
  currentSummary.uniqueIps,
);
console.log("same totals:", beforeSummary.total === currentSummary.total);
```

Compile and run the baseline:

```bash
npx tsc
node dist/scripts/probe.js
```

**Done when** your baseline prediction is written before the swap, you can say what equality of the two lines proves about the probe, and the file is complete.

## Step 2: `src/aggregate.ts` — part 1: the Set arrives
<!-- bite: 547f0444-1f10-474a-b0cc-758f490cdad2 -->

Now the swap, printed whole. Three lines change shape: the seen list becomes a `Set<string>`, the `includes`/`push` pair becomes one `add`, and the count reads `.size`. Everything else is unchanged.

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

## Step 2: `src/aggregate.ts` — part 1 continued: the tag test
<!-- bite: ee08dbe6-1347-4b0e-859e-aa8349678a03 -->

Continue inside the pass — the tag test and its narrowing are untouched by the swap.

```ts
  const seenIps = new Set<string>();
  for (const entry of entries) {
    if (entry.kind === "malformed") {
      summary.malformed += 1;
      continue;
    }
```

**Done when** you can point at the three changed lines and name the one that carries the whole idea.

## Step 2: `src/aggregate.ts` — part 2: add, don't scan
<!-- bite: 6c7eaef4-8c83-4d3d-9f7f-a228d9eeb107 -->

Continue the file. Every entry now does constant-shape work for membership: `seenIps.add(entry.ip)` either inserts or finds the value already present, with no walk whose length grows with distinct IPs. The counters above it are untouched — correctly, since a `Map` was never the bottleneck. And the tag narrowing is untouched too, so the flagged compile still proves every field read.

```ts
    summary.total += 1;
    summary.bytesTotal += entry.nbytes;
    const statusClass = `${Math.floor(entry.status / 100)}xx`;
    summary.byStatusClass.set(
      statusClass,
      (summary.byStatusClass.get(statusClass) ?? 0) + 1,
    );
    summary.byPath.set(entry.path, (summary.byPath.get(entry.path) ?? 0) + 1);
    seenIps.add(entry.ip);
  }
  summary.uniqueIps = seenIps.size;
  return summary;
}
```

**Done when** you can state the worst-case shape before and after, in the $O(n \times u)$ versus per-entry shape.

## Step 2: `src/aggregate.ts` — part 3: size, and the file closes
<!-- bite: d001b828-fb4f-434b-8383-10eeb8ae547b -->

Finish the file with `topPaths`, unchanged from [[languages/14-typescript/18-capstone-1-spec-parser-and-aggregator|lesson 18]] — the swap's proof is that nothing but the three named lines moved.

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

## Step 2: `src/aggregate.ts` — part 3 continued: the file closes
<!-- bite: 4e785676-166c-4e0c-a514-73f24ecac809 -->

Continue the comparator and close the file.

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

**Done when** `src/aggregate.ts` is complete in its new shape, and the only differences from the old printing are the three named lines.

## Step 2: Measure again — the pair, and the unchanged answers
<!-- bite: 01a304ce-d53d-4e3f-8e82-496cc2814fbe -->

Recompile, run the probe again (its "current" side now resolves to the `Set` version) and the suite:

```bash
npx tsc
node dist/scripts/probe.js
node --test dist/test/
```

What the probe printed here after the swap:

```text
list includes() 278 ms unique 2000
current summarise() 17 ms unique 2000
same totals: true
```

## Step 2: Measure again — reading the pair
<!-- bite: db65afad-6acb-4859-be18-2997c31017ea -->

Read it as the lesson teaches: same entries, same totals, same unique count — and $278 \div 17 \approx 16$, about sixteen times faster on this workload, on this run. The pre-swap baseline printed $282$ against $283$, both sides list-scan, which is what makes this pair believable.

**Done when** the probe shows both unique counts at $2000$ with the current side far under the list side, and the suite still prints ten pass, zero fail — unedited.

## Step 3: `scripts/measure.ts` — part 1: its own stub, ephemeral port
<!-- bite: d15c508e-f510-40c9-a8f8-1a4b0ff3de4d -->

Create `scripts/measure.ts`. It starts its own stub on port $0$, reads back the assigned port, and builds the six URLs. The address guard narrows `AddressInfo | string | null` before `.port` is touched — the flagged compile allows no other honest spelling.

```ts
import { fetchSummaries } from "../src/bounded-fetch.js";
import { createStubServer } from "../stub-server.js";

const server = createStubServer();
await new Promise<void>((resolve) => {
  server.listen(0, "127.0.0.1", () => resolve());
});
const address = server.address();
if (address === null || typeof address === "string") {
  throw new Error("stub server has no TCP address");
}
const urls = ["/a", "/b", "/c", "/d", "/e", "/f"].map(
  (path) => `http://127.0.0.1:${address.port}${path}`,
);
```

**Done when** you can say why port $0$ makes the script safe to run anywhere, including twice at once.

## Step 3: `scripts/measure.ts` — part 2: sequential, then bounded
<!-- bite: 22b31a74-1105-4b9e-b753-138196d42676 -->

Continue the file. The sequential leg deliberately goes through `fetchSummaries([url], 1)` one URL at a time — the same code path, starved of concurrency — so the comparison isolates scheduling, not implementation. The bounded leg is the same six URLs at limit $3$.

```ts

try {
  let started = performance.now();
  const sequential = [];
  for (const url of urls) {
    const [result] = await fetchSummaries([url], 1);
    sequential.push(result);
  }
  const sequentialMs = Math.round(performance.now() - started);

  started = performance.now();
  const bounded = await fetchSummaries(urls, 3);
  const boundedMs = Math.round(performance.now() - started);
```

**Done when** you can name the single difference between the two legs.

## Step 3: `scripts/measure.ts` — part 3: saying it as an inequality
<!-- bite: 093eaafd-fceb-4d12-892b-8334cca4d814 -->

Finish the file. The `finally` closes the stub server even if a fetch leg throws, so the script never leaves a listener behind. The third printed line is the claim, stated as a boolean the run itself computes — honest in a way a hardcoded sentence never is.

```ts

  console.log(`sequential: ${sequential.length} fetches in ${sequentialMs} ms`);
  console.log(`bounded(3): ${bounded.length} fetches in ${boundedMs} ms`);
  console.log(`bounded < sequential: ${boundedMs < sequentialMs}`);
} finally {
  await new Promise<void>((resolve) => {
    server.close(() => resolve());
  });
}
```

**Done when** `scripts/measure.ts` is complete and its closing `finally` is explained in one breath.

## Step 3: Run the measurement
<!-- bite: 066182d0-3b67-4d2d-b8b9-87f4960fd49a -->

From `logwatch-ts/`:

```bash
npx tsc
node dist/scripts/measure.js
```

What it printed here (TypeScript 5.9.3 build, Node `v26.13.1`, stub delays $60$ ms per ok fetch):

```text
sequential: 6 fetches in 433 ms
bounded(3): 6 fetches in 149 ms
bounded < sequential: true
```

The delay model alone says $6 \times 60 = 360$ against $2 \times 60 = 120$; the measured pair carries fetch and server overhead on top of both, and keeps the same inequality. A second complete run here printed $443$ against $137$ — the numbers wobble, the inequality did not. Quote yours the same way: workload, both sides, one run.

**Done when** your run prints `bounded < sequential: true`, and you can reconcile its pair with the $360$/$120$ delay model.

## Seeing the measured pair
<!-- bite: 672db4b0-7fde-44d5-8efd-4ee38655eebc -->

The same pairs, drawn with the modelled delay sums beside the measured elapsed times, and the probe pair beneath them.

![Measured timing in capstone 3 of logwatch-ts where six sequential stub fetches took 433 milliseconds and the same six at concurrency 3 took 149 milliseconds on the drawn run, with the modelled delay-only sums 360 and 120 milliseconds beside them, and the aggregator probe over 60000 entries took 278 milliseconds with a list scan against 17 milliseconds with a Set](images/ts-capstone-timing.svg)

Model first, measurement second: the shape agrees, the overhead is labelled, and the claim drawn is the inequality, not either exact pair.

## Step 4: `README.md` — part 1: what it is and how to run it
<!-- bite: 19827e67-1126-4575-82d3-cc1d618c20b8 -->

Create `README.md` at the project root. The first part says what the tool is and gives the run commands a stranger needs, stub terminal included:

```text
# logwatch-ts

Reads access-log files, totals them, optionally fetches summaries of URLs
you name (bounded, against a local stub here), and writes the report
atomically. TypeScript sources compiled with a strict `tsc` (plus
`noUncheckedIndexedAccess` and `exactOptionalPropertyTypes`), standard
library only at run time, Node 26.

## Run

    npx tsc
    node dist/src/logwatch.js data/sample.log
    node dist/stub-server.js 4317   # terminal 1: the local stub, Ctrl-C to stop
    node dist/src/logwatch.js data/sample.log --url http://127.0.0.1:4317/a --url http://127.0.0.1:4317/missing --concurrency 2 --out report.txt
```

**Done when** the README's first part lets a stranger run the sample without asking you anything.

## Step 4: `README.md` — part 2: tests and timing
<!-- bite: ab065aad-1f18-4e3d-bf47-fdf0d0b17d7b -->

Continue the README with the test and timing commands:

```text

## Test

    npx tsc
    node --test dist/test/
    node dist/scripts/measure.js   # sequential against bounded(3) timing
    node dist/scripts/probe.js     # list-scan against current aggregator

## Layout

```

**Done when** both commands are present and named for what they prove.

## Step 4: `README.md` — part 3: the layout
<!-- bite: 7fca7f78-923f-4bd1-9fe7-c32131cfc241 -->

Finish the README with the layout, one line per file. A stranger who reads this can find every mechanism from the course in the file that owns it — which is the closest thing to a map of the whole subject this folder will ever be.

```text
- `src/parser.ts` — one anchored pattern, `ParsedLine` union per line
- `src/aggregate.ts` — one-pass totals with `Map` counters, `Set` IPs
- `src/bounded-fetch.ts` — generic shared-iterator runners over `fetch`
- `src/report.ts` — rendering, then temp-file + sync + rename
- `stub-server.ts` — local-only stub: 60 ms ok, 10 ms 404 on `/missing`
- `test/` — the `node:test` suite (10 tests)
```

**Done when** `README.md` is complete and every file in the folder appears in its layout.

## Step 5: Ship it — run it from a clean copy
<!-- bite: 2bc0b086-095a-4fcc-8163-3ab40fc2859b -->

Copy the whole folder somewhere fresh and run it there — compile, tests, sample, measurement. Nothing may be fetched from anywhere beyond the folder's own pinned installs, and generated output from your working runs does not come along:

```bash
cp -r logwatch-ts /tmp/logwatch-ts-clean
rm -rf /tmp/logwatch-ts-clean/dist /tmp/logwatch-ts-clean/report.txt
cd /tmp/logwatch-ts-clean
npx tsc
node --test dist/test/
node dist/src/logwatch.js data/sample.log
node dist/scripts/measure.js
```

**Done when** the clean copy prints ten pass, the sample totals, and `bounded < sequential: true` — from a folder that did not exist a minute ago.

## Step 5: What the clean copy proved here
<!-- bite: f0ca5308-b7d3-47fc-b0b1-269c368b6734 -->

Here the clean copy was the extraction re-run reported in About this lesson: the programme assembled back out of the three written capstone lessons, compiled in a fresh folder, printed $10$ tests with $10$ pass and $0$ fail, the sample totals ($7$ valid, $8063$ bytes), and a measurement pair in the same shape as Step 3's. The birth folder could not have proved that — it had `dist/`, `report.txt` and a month of habits leaning on it. The clean copy leans on `package.json`'s pins and nothing else, which is precisely what shipping means for a typed programme.

**Done when** you have named, in one sentence, what your clean copy proved that your working folder could not.

## The TypeScript in this lesson
<!-- bite: b4ccc3a2-0923-4f6d-95c6-31467478470a -->

1. **`Set<string>` for membership**: `add`/`size` replaces a linear `includes` scan behind the unchanged `Summary` interface — the outward types never move, so callers, tests and the flagged compile all see the same programme.
2. **`performance.now()`**: monotonic elapsed timing for the probe and the measurement legs — quoted always with workload and run, never as a universal constant.
3. **Stub on port $0$ with address narrowing**: `server.address()` narrowed past `null` and `string` before `.port` is read — the flagged compile forcing the honest line, in tooling as in the programme.
4. **Sequential through the same helper**: `fetchSummaries([url], 1)` in a loop isolates concurrency as the only variable between the legs, inferred types unchanged.
5. **Inequality as output**: the script prints the computed comparison itself, so the claim on the tin is generated by the run beside it.

## Common pitfalls and traps
<!-- bite: 625ac923-e9d0-4ed8-b514-f886201d7633 -->

1. **Optimising before measuring.** The list scan was a named suspicion, not a known cost, until the workload made it visible. Swapping first would have taught nothing and proved less.
2. **Quoting one elapsed pair as a law.** Timings wobble run to run ($433$/$149$, then $443$/$137$). The inequality is the claim; the pair is its evidence, attached.
3. **Declaring victory on speed with wrong totals.** The probe prints unique counts and same-totals beside the milliseconds. A fast miscount is a bug with good marketing.
4. **Editing internals and tests together.** The swap's proof is that the untouched suite still passes. Changing assertions to fit new innards converts a lock into a rubber stamp.
5. **Shipping the birth folder's accidents.** A clean copy exposes hidden state — generated `dist/`, reports, absolute paths, installed extras — that a working folder forgives. Copy first, celebrate after.

## Check your understanding
<!-- bite: 128601ed-9934-410e-aabf-df9602c1d43d -->

Try each one before you open the answer.

1. <!-- q: mcq id="d142f60a" -->
   Why does replacing `includes` with a `Set` speed up `summarise` on many-IP logs?

   - [ ] Sets iterate faster than arrays
   - [x] Membership no longer walks the seen values, so per-entry cost stops growing with distinct IPs
   - [ ] Sets skip the totals

   <details><summary>Answer</summary>

   The second. `includes` is a linear scan whose worst case grows with the distinct-IP count already seen; `Set.add` answers membership without that walk. The totals code is unchanged.

   </details>

2. <!-- q: exact id="afb70494" answer="284" -->
   The Step 3 run printed $433$ ms sequential and $149$ ms bounded. By how many milliseconds was the bounded run under the sequential one?

   <details><summary>Answer</summary>

   $\text{gap} = 433 - 149$ (put the values in)

   $\text{gap} = 284$ (subtract)

   $284$ ms on that run — a gap reported with its run, not promised to the next one.

   </details>

3. <!-- q: gap id="cd4731ba" answers="Set" -->
   The final aggregator keeps seen IPs in a `___`, and reads the settled count from its `size`.

   <details><summary>Answer</summary>

   `Set`. One collection-shape change: membership becomes `add`, cardinality becomes `size`, and no outward field moves.

   </details>

## Check your understanding: three more
<!-- bite: 852d833a-931b-48d7-b37e-13524e4a3dd4 -->

Try these before opening an answer.

1. <!-- q: mcq id="c1f7bce8" -->
   What does running the programme from a clean copy prove that running it in the birth folder cannot?

   - [ ] That the code is faster there
   - [x] That it rebuilds and runs from its own sources and pins, with no generated output or birth-folder accidents to lean on
   - [ ] That the stub is unnecessary

   <details><summary>Answer</summary>

   The second. A fresh folder has no leftover state to lean on, so a green run there is evidence the folder is self-contained — the working folder cannot distinguish that from habit.

   </details>

2. <!-- q: open id="2da8d7f4" -->
   The suite passed before the `Set` swap and after it, unedited. Why is that stronger evidence than the timing pair alone?

   <details><summary>Answer</summary>

   The timing pair says the new code is faster on one workload; the untouched suite says it is still the same programme — same totals, same ties, same records — on every behaviour the course pinned down. Speed with a behaviour change would be a different tool wearing the old one's name.

   </details>

3. <!-- q: open id="4eb482a3" -->
   Why does `scripts/measure.ts` print the comparison as a computed boolean instead of a sentence you wrote into it?

   <details><summary>Answer</summary>

   Because the claim must be generated by the run it describes. A hardcoded sentence stays printed even on a machine where the inequality flips; the computed boolean flips with it, so the output can never assert what its own run contradicted.

   </details>

## Check your understanding: worked problems
<!-- bite: c9fa6791-7afc-4178-a826-892ece52ae93 -->

Work each one before you open the answer.

1. <!-- q: exact id="783e2494" answer="400" -->
   Eight ok fetches at $50$ ms each run strictly sequentially. What is the modelled wait from the delays alone?

   <details><summary>Answer</summary>

   $\text{wait} = 8 \times 50$ (eight fetches, each waiting for the last)

   $\text{wait} = 400$ (multiply)

   $400$ ms modelled — measured elapsed would add fetch overhead on top.

   </details>

2. <!-- q: exact id="838d82ee" answer="150" -->
   The same eight fetches at concurrency $3$, modelled from delays alone: what is the wait?

   <details><summary>Answer</summary>

   $\text{rounds} = 8 \div 3$ (eight fetches, three at a time, rounded up)

   $\text{rounds} = 3$ (divide and round up)

   $\text{wait} = 3 \times 50$ (three rounds, each one delay)

   $\text{wait} = 150$ (multiply)

   $150$ ms modelled — the ceiling shape: two full rounds and a short final one still costs a full round's wait.

   </details>

3. <!-- q: exact id="5c0d2974" answer="2000" -->
   The probe workload cycles $60{,}000$ entries over $250$ addresses in each of $8$ third-octet values. How many distinct IPs does `summarise` report?

   <details><summary>Answer</summary>

   $\text{distinct} = 250 \times 8$ (addresses per group, times groups)

   $\text{distinct} = 2000$ (multiply)

   $2000$ — printed beside both timings in the probe, which is how a fast run is kept honest.

   </details>

4. <!-- q: gap id="0cfee514" answer="performance.now" -->
   Both the probe and the measurement script take their readings from `___()`.

   <details><summary>Answer</summary>

   `performance.now`. Subtracting a later reading from an earlier one gives the leg's elapsed time on the monotonic clock.

   </details>

## Practice — independent task
<!-- bite: d8759f44-130b-4012-9f71-a041f4960c24 -->

In your `logwatch-ts/`:

1. Re-run `node dist/scripts/measure.js` twice more and record both pairs beside Step 3's. Then re-run the probe and record its pair.
2. Change one stated parameter only — concurrency $4$ in a copy of the measurement, or a $90{,}000$-entry probe — predict its modelled shape first, and check the run against the prediction.

**Done when** you hold at least three measured pairs for the fetch claim, state it as an inequality with all pairs attached, and your changed-parameter prediction matches its run's shape.

## Your project so far
<!-- bite: 74c77eb2-abae-444b-85a6-b0411b12bac1 -->

The finished folder, end to end:

```text
logwatch-ts/
├── SPEC.md                              ← the written contract from capstone 1
├── README.md                            ← run, test, measure, layout: for a stranger
├── package.json
├── tsconfig.json                        ← strict plus both flagged options
├── data/sample.log                      ← eight lines: one malformed, one dash
├── src/
│   ├── parser.ts                        ← anchored CLF pattern, ParsedLine union
│   ├── aggregate.ts                     ← one-pass totals, Set IPs (final shape)
│   ├── bounded-fetch.ts                 ← generic runners, FetchSummary union
│   ├── report.ts                        ← rendering + atomic temp-sync-rename
│   └── logwatch.ts                      ← full command: --url/--concurrency/--out
├── stub-server.ts                       ← local stub: 60 ms ok, 10 ms 404
├── scripts/
│   ├── measure.ts                       ← sequential against bounded(3), own stub
│   └── probe.ts                         ← list-scan against current aggregator
└── test/
    ├── parser-aggregate.test.ts         ← five tests: fields, counts, ties
    └── fetch-report.test.ts             ← five tests: bound, outcomes, atomicity
```

`report.txt` appears only where a run's `--out` named it, and `dist/` is rebuilt by `npx tsc` wherever the folder lands.

## Tradeoffs, limits and extensions
<!-- bite: 7313cd23-e803-4e74-ad32-1dbc51953c6c -->

The shipped tool is deliberately small: standard library only at run time, loopback fetches in every course run, whole-file reads in the command (a streaming reader is the named next step for logs larger than memory), and a fixed five-second fetch timeout. What it demonstrates is the course assembled — anchored parsing into a discriminated union, one-pass aggregation, generic bounded concurrency with results by index, atomic writes, a typed test suite the checker guards, and measured claims stated as inequalities with their workloads attached. Extending any single axis (streaming input, combined-log formats, a `--timeout` option) starts from the spec file, exactly as this programme did.

## Before moving on
<!-- bite: e7817ea1-7bd6-4f34-9c77-8f70a736cc9d -->

The capstone is complete: a spec written before code, a parser that counts malformed lines instead of crashing on them, bounded fetching proven by a peak assertion, an atomic report proven on a real filesystem, ten tests that survived an internals change unedited, and timings stated the way measurements deserve — with workloads attached. The clean copy runs cold.

**Done when** a clean copy prints ten pass, the sample totals, and `bounded < sequential: true`, and you can state both measured claims (probe and fetch) with their workloads and runs.

**Next:** [[languages/14-typescript/interview/index|TypeScript interview prep]] — two bank files covering types-and-narrowing and generics-and-advanced, every question traced back to its lesson — and [[languages/projects|Languages — Projects]] for the projects that reuse these same traps at portfolio scale.

## Related
<!-- bite: 400a8e97-47b7-4604-8880-0e9121d901cb -->

- [[languages/14-typescript/19-capstone-2-bounded-fetch-and-atomic-report|Previous: Capstone 2 — Bounded Fetch and Atomic Report]]
- [[languages/14-typescript/interview/index|TypeScript interview prep]] — say it out loud, question by question
- [[languages/14-typescript/13-the-caveats-collected|The Caveats Collected]] — the traps, one repro each, to keep at hand

## About this lesson
<!-- bite: 478cb9d9-0b2a-4e7d-a294-8aac191e0651 -->

- **Run-verified:** the complete final programme assembled from the three capstone lessons' steps was compiled and run on this machine during the capstone build, with TypeScript 5.9.3 (run from a neighbouring project's local `node_modules` as `node <path>/typescript/bin/tsc`, the offline substitute for [[languages/14-typescript/01-installing-and-setting-up-typescript|lesson 01]]'s `npx tsc` install; `@types/node` 20.19.43 from the same source) under the strict-plus-flagged `tsconfig.json`, on Node `v26.13.1`: the `node:test` suite printed $10$ pass and $0$ fail, the probe printed the list side at $278$ ms and the current side at $17$ ms over $60{,}000$ entries with $2{,}000$ unique IPs and equal totals (baseline before the swap: $282$ against $283$), `scripts/measure.ts` printed $433$ ms sequential against $149$ ms bounded on its first post-swap run (a second run $443$ against $137$). **Extraction:** the complete programmes were then extracted back out of the three written lessons (each file's fenced chunks, gathered under its headings in order, chunks joined with a single newline) and compared byte for byte with the scratch originals that ran — every final file (`parser.ts`, the `Set` `aggregate.ts`, `bounded-fetch.ts`, `report.ts`, the full `logwatch.ts`, `stub-server.ts`, `measure.ts`, `probe.ts`, both test files, `package.json`, `tsconfig.json`, `SPEC.md`, `README.md`, `data/sample.log`) and the stage-18 interim command with its list-scan aggregator came out identical, so this extraction is byte-identical in the same sense as the Python and JavaScript capstones'. The extracted tree itself was re-run in a fresh folder: strict-plus-flagged `tsc` clean, $10$ tests pass, the sample totals match, its probe printed $278$ ms list against $16$ ms current, and its measurement printed $441$ ms sequential against $149$ ms bounded.
- **Level:** Intermediate. **Covers:** Capstone part 3 of 3 — workload and probe, the `Set` swap with tests unchanged, measured sequential-versus-bounded timing, README, clean-copy shipping.
- **Reported, not run:** any non-local target, log-scale input through the command itself (the $60{,}000$-entry workload was the probe's, in memory), and timings on any other machine — yours will differ in pair, and should keep the inequality.
