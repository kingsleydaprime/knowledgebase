---
id: 48375182-8c1f-4c27-b6bb-b1b452793274
---

# Profiling: Where the Time and Memory Go

**Profiling measures a running program from inside: a CPU profile samples which function is running thousands of times a second and so names the code that uses the time, event loop delay shows how long every request waits behind that code, and heap measurements show memory that grows and never comes back.**

## What profiling is
<!-- bite: 27d1c44f-5171-47c9-ab82-5c1103e958a0 -->

Tracing in [[backend/14-production-engineering/03-distributed-tracing/index|Distributed Tracing]] says the time went in the orders service. It doesn't say which line. Guessing is how teams spend a week optimising the wrong function. A **profiler** measures instead.

A **CPU profile** stops the program about a thousand times a second and records which function was running. A function that was on top of the stack in 60% of samples used 60% of the CPU: its **self time**. Node writes one with `node --cpu-prof`, as a `.cpuprofile` file that Chrome's DevTools can draw as a flame chart, and that the lab reads with code.

In Node, CPU time has a second cost. One process runs one piece of JavaScript at a time, so a request doing 200 ms of work delays every other request on that process by 200 ms: that's **event loop delay**. And memory has its own failure: a **leak**, data kept by mistake, so memory climbs until the container hits its limit and is `OOMKilled`, as in [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|Kubernetes 2]]. This lesson plants one of each in Mama Put's menu search and finds them.

## Before you start
<!-- bite: 44799024-5d06-4fb3-8da2-e92815f77d81 -->

You should have finished [[backend/14-production-engineering/05-chaos-testing/index|Chaos Testing]], and know the event loop from [[backend/frameworks/node/index|Node.js]].

After this lesson you will be able to:

1. Record a CPU profile of a running server and find its hot functions.
2. Measure event loop delay, and explain why one slow request slows all of them.
3. Tell a leak from normal memory use by measuring live memory over time.
4. Fix a hot loop with an index and confirm the fix with the same measurement.

## Where we stopped
<!-- bite: 365973a4-a262-450f-a8c9-65b81fb770d3 -->

`ops/` can see a slow service from outside. Today `server.ts` is a menu search with two planted problems: finding related dishes compares every dish with every other, and an option keeps every result in memory. `profile.ts` reads a CPU profile and measures event loop delay.

## Think of it like this
<!-- bite: ad74831b-cb7b-4a15-ae1f-15d436690dac -->

The kitchen is slow and nobody knows why. Mama Put stands at the door with a notebook and, every minute, writes down what each cook is doing. By evening, one line stands out: half the minutes, the cooks were looking through the whole storeroom for each ingredient. So she puts labels on the shelves.

There's only one stove, too. While one cook stirs a huge pot for twenty minutes, every other order waits for the stove, even orders that need a minute's cooking.

And the storeroom fills up. Every day someone keeps "just in case" a bowl of every dish served, and never throws any away. One day there's no room left to cook.

**Where the picture stops working.** Mama Put's notebook disturbs nobody. A profiler slows a program down a little, so profile a copy, or briefly, rather than leave it on everywhere.

## Terms used in this lesson
<!-- bite: d2d7335e-70d4-4ac7-9958-0a3d529dd9f0 -->

1. **CPU profile**: This is a record of which function was running at each of many sampled moments.
2. **Self time**: This is the time a function was running itself, not counting functions it called.
3. **Flame chart**: This is a picture of a profile with time across and calls stacked up, where wide bars are where the time went.
4. **Event loop delay**: This is how late callbacks run because the one JavaScript thread was busy. In a server it's added to every waiting request.
5. **Heap**: This is the memory JavaScript objects live in. Live heap is what's still reachable after garbage collection.
6. **Memory leak**: This is memory kept reachable by mistake, so it's never collected and grows with use.

## Step 1: the search, with its problems
<!-- bite: ea84ce87-429f-445f-a45d-1a64a1399aea -->

Create `server.ts`:

```ts
import { createServer } from "node:http";

// Mama Put's menu search, with two problems planted in it, as real code has.
type Dish = { id: number; name: string; tags: string[] };
const MENU: Dish[] = Array.from({ length: 2000 }, (_, i) => ({ id: i, name: `dish ${i}`, tags: [`tag${i % 40}`, `tag${i % 7}`] }));

// Problem 1, CPU: for each dish found, look through every dish again for others sharing a tag.
// Up to 2,000 × 2,000 comparisons a request.
export function relatedDishes(id: number) {
  const dish = MENU[id];
  const hasTag = (t: string) => dish.tags.includes(t);
  const sharesTag = (d: Dish) => d.id !== id && d.tags.some(hasTag);
  return MENU.filter(sharesTag).slice(0, 5).map((d) => d.id);
}
// The fix: build an index from tag to dishes once, and look up instead of searching.
const byTag = new Map<string, number[]>();
for (const d of MENU) for (const t of d.tags) byTag.set(t, [...(byTag.get(t) ?? []), d.id]);
export function relatedDishesIndexed(id: number) {
  const out = new Set<number>();
  for (const t of MENU[id].tags) for (const other of byTag.get(t)!) { if (other !== id) out.add(other); if (out.size === 5) break; }
  return [...out].slice(0, 5);
}
export function searchMenu(q: string, related = relatedDishes) {
  return MENU.filter((d) => d.name.includes(q)).map((d) => ({ ...d, related: related(d.id) }));
}

// Problem 2, memory: every search result is kept "for later", and nothing ever removes them.
export const recent: unknown[] = [];

const server = createServer((req, res) => {
  const q = new URL(req.url!, "http://x").searchParams.get("q") ?? "";
  const result = searchMenu(q);
  if (process.env.LEAK === "1") recent.push(result);
  (globalThis as { gc?: () => void }).gc?.();            // with --expose-gc: measure live memory, not garbage
  res.setHeader("content-type", "application/json");
  res.end(JSON.stringify({ count: result.length, heap: process.memoryUsage().heapUsed }));
});

if (process.argv[1] === import.meta.filename) {
  server.listen(Number(process.env.PORT), "127.0.0.1", () => process.send?.("ready"));
  process.on("SIGTERM", () => server.close(() => process.exit(0)));   // a clean exit writes the CPU profile
}
```

The callbacks are named (`hasTag`, `sharesTag`) so the profile can name them too; anonymous functions show up as `(anonymous)`, which is one reason to name them.

**Done when** `server.ts` exists.

## Step 2: reading profiles and measuring delay
<!-- bite: f0a345f1-84ed-4f0f-909a-4351b9d3232e -->

Create `profile.ts`:

```ts
import { monitorEventLoopDelay } from "node:perf_hooks";

// A V8 CPU profile (.cpuprofile, written by `node --cpu-prof`) is a tree of call frames and, every sample
// interval, which frame was on top of the stack. A function's self time is how many samples it was on top for.
type ProfileNode = { id: number; callFrame: { functionName: string; url: string }; hitCount?: number };
export function selfTimeByFunction(profile: { nodes: ProfileNode[]; samples: number[]; timeDeltas: number[] }) {
  const byNode = new Map<number, number>();
  profile.samples.forEach((id, i) => byNode.set(id, (byNode.get(id) ?? 0) + (profile.timeDeltas[i] ?? 0)));
  const byName = new Map<string, number>();
  for (const n of profile.nodes) {
    const name = `${n.callFrame.functionName || "(anonymous)"} ${n.callFrame.url.split("/").pop()}`;
    byName.set(name, (byName.get(name) ?? 0) + (byNode.get(n.id) ?? 0) / 1000);   // microseconds → ms
  }
  return [...byName].sort((a, b) => b[1] - a[1]);
}

// How long callbacks waited to run while `work` ran: the event loop's delay. A busy loop delays every
// request on the process, not just the one doing the work.
export async function loopDelayDuring(work: () => Promise<void>) {
  const h = monitorEventLoopDelay({ resolution: 10 });
  h.enable();
  await work();
  h.disable();
  return { p99ms: h.percentile(99) / 1e6, maxMs: h.max / 1e6 };
}
```

**Done when** `profile.ts` exists.

## Step 3: a CPU profile
<!-- bite: 2356e803-e440-4dcf-a60a-cfb861a87e7a -->

Start the server with `--cpu-prof`, send 10 searches for "dish 1", stop it cleanly, and read the profile.

<details><summary>What you should see</summary>

The top of the list is the related-dishes loop: `hasTag`, `sharesTag` and the built-ins they call (`includes`, `some`, `filter`), together well over half the busy time, likely most of it. The rest is small: JSON, HTTP. Open the same `.cpuprofile` in Chrome DevTools' Performance panel to see it as a flame chart, where `relatedDishes` is a wide bar under every request. In production, profile one copy for 30 seconds under real traffic rather than guessing from a laptop.

</details>

![A CPU profile's self time by function: the related-dishes loop takes most of the busy time; JSON and HTTP are thin slices](../../images/bo-profile.svg)

**Done when** the profile named the planted loop.

## Step 4: what one slow request costs the others
<!-- bite: a7a962e8-e2f4-4cd4-97d3-32d5157f63f9 -->

Measure event loop delay while running the slow search 5 times, then the search with `relatedDishesIndexed`.

<details><summary>What you should see</summary>

The slow search: a maximum delay of tens to hundreds of milliseconds, the time one search holds the thread. Every request arriving during it, even a `/health` check, waited that long. The indexed search: about a millisecond, and the same results. If the probe in Kubernetes 2 had timed out during that delay, the pod would have been taken out for being busy. The fix for CPU work in a Node server is less work (an index, a cache), or moving it off the request path: a worker thread, or a job from section 10.

</details>

**Done when** the index cut the delay at least fivefold.

## Step 5: a leak
<!-- bite: 7b11aa98-46b2-4efd-80a1-ef69de0ff0a9 -->

Start the server with `--expose-gc` and `LEAK=1`, send 200 searches, and read the live heap after each. Then do the same with `LEAK=0`.

<details><summary>What you should see</summary>

With the leak, live memory climbs steadily: a few megabytes over 190 requests, about 17 KB a search, for ever. Without it, flat. In production it looks like memory rising in a straight line between deploys and dropping at each restart, a sawtooth. To find what's kept, take two heap snapshots a few minutes apart (`v8.writeHeapSnapshot()` or DevTools' Memory panel) and compare them: the objects whose count only grows, here arrays of search results held by `recent`, point at the code. Caches are the usual cause; give every one a size limit or an expiry.

</details>

![Live heap over 200 requests: with every result kept, it rises in a straight line; without, it stays flat after warming up](../../images/bo-leak.svg)

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py profiling/typescript` runs the server under the profiler, runs the checks, and checks this page still shows the same code. It needs nothing but Node.

**Done when** you've seen the heap climb only with the leak.

## Step 6: your turn
<!-- bite: 812ac47e-db93-407e-9131-160cb804f6eb -->

On your own, without the lab: Mama Put's order endpoint has a p99 of 900 ms, and the trace shows 700 ms of it is the orders service's own time, with no database or network spans to explain it. Write the steps you'd take to find the cause, in order, and what each would show.

<details><summary>What you should see</summary>

First, check event loop delay on the orders service (expose it as a metric from `monitorEventLoopDelay`): if it's high, something is blocking the thread, and the slow time may belong to other requests' work, not this one's. Second, take a CPU profile of one copy for 30 to 60 seconds under real traffic and sort by self time; look for your own functions near the top (a loop, a regex, `JSON.stringify` of something huge, a synchronous crypto or compression call). Third, check garbage collection: if `(garbage collector)` is large in the profile and memory is high, allocation or a leak is the cause, which heap snapshots then pin down. Fix the top item only, measure again with the same tool, and stop when the p99 meets the SLO, not when the profile is empty.

</details>

**Done when** you have three steps, each with what it would show.

## Check your understanding
<!-- bite: 9f5876b5-d7e8-42bf-9eab-d36ded03c5ed -->

Try each one before you open the answer.

1. <!-- q: mcq id="685b0b04" -->
   What does a function's self time in a CPU profile mean?

   - [ ] how long the function took including everything it called
   - [x] how often it was the function actually running when a sample was taken, not counting the functions it called
   - [ ] how many times it was called
   - [ ] its memory use

   <details><summary>Answer</summary>

   Self time points at the code doing the work. Total time (with children) points at where to start looking down the tree.

   </details>

2. <!-- q: exact id="5be6cefa" answer="200" -->
   A Node server spends 200 ms of CPU on one report request. A `/menu` request that normally takes 5 ms arrives at the start of it. About how many milliseconds does the `/menu` request wait before its code starts?

   <details><summary>Answer</summary>

   The thread is busy with the report for 200 ms, so `/menu` waits about 200 ms, then takes its own 5.

   </details>

3. <!-- q: mcq id="e14d4d65" -->
   A service's memory rises steadily between deploys and drops to the same level after each restart. What's the most likely cause?

   - [ ] normal garbage collection
   - [x] a leak: something keeps objects reachable, usually a cache or list with no limit
   - [ ] the container's memory limit is too high
   - [ ] too many CPU cores

   <details><summary>Answer</summary>

   Normal use levels off. A straight climb reset only by restarts is the sawtooth of a leak.

   </details>

4. <!-- q: mcq id="913b166c" -->
   The profile shows the search's related-dishes loop at 80% of busy time. What's the best fix?

   - [ ] a bigger machine
   - [x] an index built once (tag to dishes), so each lookup is a map read instead of a scan of every dish
   - [ ] running more copies
   - [ ] a longer timeout

   <details><summary>Answer</summary>

   More machines or copies buy time at a cost; removing the 2,000 × 2,000 comparisons removes the work.

   </details>

5. <!-- q: open id="c9bdfa25" -->
   A teammate rewrites the JSON serialisation "for performance" because JSON is "known to be slow". The p99 doesn't change. Explain what went wrong in how the work was chosen, and how you'd choose next time.

   <details><summary>Answer</summary>

   They optimised from a belief instead of a measurement. If serialisation was a small share of the time, even making it free couldn't move the p99 much; the time was somewhere else. Next time: measure first, with a CPU profile under realistic load (and event loop delay, and the trace's own-time spans), take the function with the largest self time, estimate how much a fix could save (if it's 10% of the time, the most you can gain is 10%), change that one thing, and measure again with the same tool. Keep the before and after numbers in the pull request, so the change is justified by data and can be checked later.

   </details>

## Before moving on
<!-- bite: 1b72b38f-de54-4810-b252-f43cb7eac4a9 -->

That completes the section: logs, metrics and traces that answer what happened, SLOs that say whether it was good enough, chaos tests that check the defences, and profiles that find where the time and memory go. Section 15, [[backend/15-testing-and-hardening/index|Testing and Hardening]], turns to proving it works before customers find out: tests at every level, load tests, and breaking it on purpose in all the ways real users will.

## Related
<!-- bite: e0e9593f-9747-4f10-828f-e65e1b156906 -->

- [[backend/14-production-engineering/03-distributed-tracing/index|Distributed Tracing]]: which service to profile.
- [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|Kubernetes 2]]: memory limits and `OOMKilled`.
- [[backend/frameworks/node/index|Node.js]]: the event loop.

## About this lesson
<!-- bite: 163fc435-a516-48e5-900a-35f04d876cd3 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 14.
- **Checked (once run):** the lab runs `server.ts` as a child process and asserts: under `--cpu-prof`, after 10 searches for "dish 1", the related-dishes functions and the built-ins they call take more than half the busy self time; in the test process, the slow search's maximum event loop delay is over 50 ms and the indexed search's is under a fifth of it, with the same results; with `--expose-gc`, 190 requests with `LEAK=1` grow the live heap by more than 1.5 MB, and with `LEAK=0` by less than a tenth of that. "About 17 KB a search" is worked out, not measured. Step 6 is the learner's own and isn't in the lab.
