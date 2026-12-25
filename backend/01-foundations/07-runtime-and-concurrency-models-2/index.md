---
id: e61acef9-44f8-4dad-8800-264d290df041
---

# Runtime and Concurrency Models 2: The Event Loop, Measured

**Node's event loop is one thread that runs every request's code, one piece at a time, so any piece that computes for a long time without waiting makes every other request wait behind it.**

## What blocking the event loop means
<!-- bite: 7c7f2a75-8de7-4414-bf86-f4d8aa179e7e -->

In [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime and Concurrency Models 1]] the event loop came out well: a waiting request costs almost nothing, so one thread serves thousands. The catch was one line: **work that doesn't wait, blocks everything.** That was Mama Put's Node API on its bad day: a sales report built in one go, and the slowest requests jumping from 20 ms to 400 ms while the averages looked fine.

This lesson makes that happen on purpose and measures it, moves the work off the loop and measures again, and shows how you'd spot it in production, where you can't see the code that's blocking.

## Before you start
<!-- bite: 63569687-a785-4874-8057-6f0e57333f92 -->

You should have finished [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime and Concurrency Models 1]], and be able to use `async`/`await` and `Promise.all`.

After this lesson you will be able to:

1. Describe how Node's loop takes turns, and why 300 ms of calculation delays requests that have nothing to do with it.
2. Recognise the signature of a blocked loop in latency numbers: a p99 jump with a flat median.
3. Name the usual things that block the loop, and the fixes.
4. Measure event-loop delay, and use it to find a blocked loop in production.

## Think of it like this
<!-- bite: 641d2838-78fa-477f-9ebb-de674256df74 -->

Back to the one waiter from [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|part 1]]. He's brilliant: he takes an order, hands it to the kitchen, and is off to the next table before the cook has picked up a pan. Twenty tables, no problem.

Then table 7 asks him to add up their bill for the whole month, by hand. While he sits there with a pen, nobody gets served. Table 3's food goes cold at the hatch. New customers stand at the door. And from outside, if you only looked at the *average* time per table over the evening, you'd barely notice: most tables were fine.

**Where the analogy stops working.** You'd see a waiter sitting at a table. You can't see a blocked event loop: the machine's CPU looks modest (one core busy out of eight), the average response time barely moves, and the only sign is that the slowest few requests got much slower.

## Terms used in this lesson
<!-- bite: bc854954-2d27-42d1-b10a-eac7d30ca70f -->

1. **Callback**: This is a piece of code handed to the runtime to run later, such as "when this socket has data, run this". In Node, the code after an `await` is one too.
2. **Event-loop delay**: This is how late a timer fires compared with when it was due. It's the direct measure of how long the loop was busy and couldn't run anything else.
3. **Worker thread**: In Node, this is a second JavaScript thread with its own event loop, used for heavy calculation. It shares no variables with the main thread and talks to it by messages.
4. **Latency**: This is how long one request takes, from sending it to getting the answer.
5. **Percentile**: This is the value below which a given share of measurements fall. The **p50** (median) is the latency half the requests beat; the **p99** is the one 99% beat, so it describes the slowest 1%.

## How the loop takes turns
<!-- bite: f31b4142-35c4-4028-9c9d-94ce0e27462a -->

Node's loop goes round and round. Each time, it runs the timers that are due, then the callbacks for connections that have data, then a few other kinds, and round again. It runs **one callback at a time, each one to its end.** It never stops a callback halfway to let another have a turn.

That's fine when each callback is short: a handler reads the request, starts a database query, and returns at its `await`. A few microseconds. When the database answers, the rest of the handler is another short callback.

But if a handler runs 300 ms of calculation with no `await` in it, the loop can't do anything else for 300 ms: no other request is read, no response is written, no timer fires. Let's watch.

## Step 1: a server that blocks
<!-- bite: 87b8683f-af7f-4bd1-b92d-0680d6aedd6a -->

Create `server/loop.ts`:

```ts
// One blocked event loop stalling every request, the same work moved to a worker thread, and how to see a blocked
// loop from outside: a timer that fires late by as long as the loop was busy.
import http from "node:http";
import { monitorEventLoopDelay } from "node:perf_hooks";
import { Worker } from "node:worker_threads";

// Synchronous CPU work: the loop can do nothing else until it returns.
export function busyWait(ms: number): void {
  const end = performance.now() + ms;
  while (performance.now() < end);
}

const WORKER_SOURCE = `
const { parentPort } = require("node:worker_threads");
parentPort.on("message", (ms) => {
  const end = performance.now() + ms;
  while (performance.now() < end);
  parentPort.postMessage("done");
});`;

// A server with a fast route and a slow, CPU-bound one. "inline" does the slow work on the event loop; "worker"
// sends it to a worker thread and awaits the reply, so the loop stays free.
export async function startServer(mode: "inline" | "worker", workMs = 300) {
  const worker = mode === "worker" ? new Worker(WORKER_SOURCE, { eval: true }) : undefined;
  const offLoop = (ms: number) => new Promise<void>((resolve) => {
    worker!.once("message", () => resolve());
    worker!.postMessage(ms);
  });
  const server = http.createServer(async (req, res) => {
    if (req.url === "/work") {
      if (worker) await offLoop(workMs);
      else busyWait(workMs);
      res.end("worked");
    } else {
      res.end("fast");
    }
  });
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  const { port } = server.address() as { port: number };
  return {
    port,
    close: async () => {
      server.closeAllConnections();
      await new Promise((resolve) => server.close(resolve));
      await worker?.terminate();
    },
  };
}

function get(port: number, path: string): Promise<string> {
  return new Promise((resolve, reject) => {
    http.get({ port, path, host: "127.0.0.1", agent: false }, (res) => {
      let body = "";
      res.on("data", (chunk) => (body += chunk));
      res.on("end", () => resolve(body));
    }).on("error", reject);
  });
}

// Starts one /work request, then ten /fast ones 20 ms later; returns how long each fast one took, in ms.
// Run it against a server in another process (see the end of this file).
export async function fastLatenciesDuringWork(port: number): Promise<number[]> {
  const work = get(port, "/work");
  await new Promise((resolve) => setTimeout(resolve, 20));
  const fast = Array.from({ length: 10 }, async () => {
    const start = performance.now();
    await get(port, "/fast");
    return performance.now() - start;
  });
  const latencies = await Promise.all(fast);
  await work;
  return latencies;
}

// Ask for a timer every intervalMs and measure how late it fires. A free loop fires it on time; a blocked one fires
// it late by however long it was blocked. perf_hooks.monitorEventLoopDelay measures the same thing, built in.
export function lagProbe(intervalMs = 10) {
  let expected = performance.now() + intervalMs;
  let worst = 0;
  const timer = setInterval(() => {
    const now = performance.now();
    worst = Math.max(worst, now - expected);
    expected = now + intervalMs;
  }, intervalMs);
  const histogram = monitorEventLoopDelay({ resolution: intervalMs });
  histogram.enable();
  return {
    stop: () => {
      clearInterval(timer);
      histogram.disable();
      return { worstLagMs: worst, monitorMaxMs: histogram.max / 1e6 };
    },
  };
}

// The tests start the server in a child process: a server in the test's own process would block the test's client
// too, and the stall would never show in its timings. `node loop.ts serve inline` prints the port and keeps serving.
if (process.argv[2] === "serve") {
  const { port } = await startServer(process.argv[3] as "inline" | "worker");
  console.log(port);
}
```

`busyWait(300)` stands in for the sales report: 300 ms of calculation that never waits. In `"inline"` mode the `/work` route runs it on the loop; in `"worker"` mode it sends it to a worker thread and `await`s the answer, so the loop is free.

The test starts the server in a **child process**. Why? If the server ran in the test's own process, blocking it would block the test's client too: the client would send its requests late and measure nothing. (The first version of this lab made exactly that mistake and reported 15 ms.)

**Done when** `server/loop.ts` exists.

## Step 2: measure the stall
<!-- bite: 464169d7-dbb6-4443-add1-1f63661ff766 -->

The test sends one `/work`, waits 20 ms, then sends ten `/fast` requests, which have no work to do at all. Predict how long the fast requests take, first with the work on the loop, then in a worker.

<details><summary>What you should see</summary>

On the loop: every one of the ten takes about **300 ms** (the earlier, verified lab measured 300 to 305 ms). They arrived while the loop was busy, so they waited for someone else's work. In a worker: about **8 ms** (8 to 15 ms measured). Same work, same server; only where it ran changed.

</details>

![Ten fast requests arrive 20 ms into 300 ms of work: with the work on the loop, each fast request takes about 300 ms; with the work in a worker thread, each takes about 8 ms](../../images/bf-blocked-loop.svg)

**Done when** the first two tests pass.

## The signature in production
<!-- bite: 80bad055-5e61-41fb-87e8-29049cb3c69e -->

Now picture Mama Put in production: 1,000 requests a minute, one every 60 ms. Every hundredth is the sales report, 300 ms of calculation on the loop. Every other request needs 2 ms. What happens to the ordinary requests' latency?

Most arrive when the loop is free and take 2 ms. But the few that arrive just after a report starts wait behind it: 242 ms, 184 ms, 126 ms, 68 ms, 10 ms, one every 60 ms until the backlog clears. Over the minute, 45 of the 990 ordinary requests are caught like that.

## Seeing the signature
<!-- bite: 4a851053-ca11-48d2-9c3e-87090cb25900 -->

Here are the ordinary requests' latencies for that minute, as percentiles.

![Latency of the 990 ordinary requests with the report on the loop: the median and p95 are 2 ms, the mean is 8 ms, the p99 is 184 ms and the slowest is 242 ms; 45 of 990 arrive while the loop is busy](../../images/bf-p99-signature.svg)

That's **the signature of a blocked event loop: the median doesn't move and the p99 jumps.** The mean, 8 ms, looks harmless. The machine's CPU looks modest, because one core out of eight at 100% is 12.5%. This is why you watch p99, not averages. → [[backend/interview/01-production-debugging|p99 debugging]]

## What blocks the event loop
<!-- bite: 59084843-d646-4253-8fab-f2e021f3eab7 -->

Anything slow that doesn't wait, on the request path:

1. **Calculation in JavaScript**: big loops, sorting or filtering large arrays, building reports.
2. **`JSON.parse` and `JSON.stringify` of large data**: tens of megabytes take hundreds of milliseconds.
3. **The `Sync` functions**: `fs.readFileSync`, `crypto.pbkdf2Sync`, `zlib.gzipSync`. A `Sync` call on a server is a warning sign.
4. **A regular expression that backtracks badly** on hostile input (ReDoS), which can run for seconds on a 30-character string.
5. **Native add-ons without an async API**, such as some image libraries.

The fixes: move heavy calculation to a **worker thread** (what Step 2 did), or out of the process into a job queue ([[backend/10-messaging-and-async/index|10. Messaging and Async]]). Break long loops into chunks and give the loop a turn between them. Stream large JSON instead of parsing it whole. Use the async version of every function.

## How to find out the loop is blocked
<!-- bite: a032701f-00fd-4c8d-bc8a-92591cc1c849 -->

You can't see a blocked loop from the code that blocks it: while it runs, nothing else runs, including any code that would measure it. You see it from outside, in timing.

Ask for a timer every 10 ms and note how late each one fires. A free loop fires it on time, give or take a millisecond. A loop blocked for 250 ms fires it about 250 ms late. That lateness is **event-loop delay**, and it's what `lagProbe` in `loop.ts` measures. Node has the same thing built in, `perf_hooks.monitorEventLoopDelay()`, and the lab checks the two agree.

![A timer asked for every 10 ms fires on time until busyWait of 250 ms starts; the tick due at 50 ms fires only when the loop is free again at 290 ms, 240 ms late](../../images/bf-lag-probe.svg)

## Event-loop delay in production
<!-- bite: e6658327-eb52-4282-978e-d9c227c8f310 -->

In production, three habits turn that measurement into a fix:


1. **Export event-loop delay as a metric** (the p99 and max of `monitorEventLoopDelay`; most Node metrics libraries already offer it) and alert on it. A blocked loop shows there before customers complain.
2. **Match** delay spikes with the requests in flight at the time: the slow-request log by route usually names the culprit.
3. **Profile** to find the exact function: `node --cpu-prof` writes a profile you open in Chrome DevTools, where a wide, flat bar shows where the loop spent its time.

## Step 3: catch it with the probe
<!-- bite: bb0d0c31-611b-4007-bbe5-c28803ed4ad7 -->

The last test runs `lagProbe` for 200 ms with nothing happening, then again around a `busyWait(250)`. Predict the worst lag each time.

<details><summary>What you should see</summary>

A few milliseconds with nothing running, and over 200 ms around the `busyWait`, with `monitorEventLoopDelay`'s maximum agreeing.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py runtime-and-concurrency-models-2/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node, and starts a child process. Its timing checks have wide margins (a blocked request must take over 200 ms, a free one under 100 ms) so they pass on a busy laptop.

**Done when** all three tests pass.

## Check your understanding
<!-- bite: 2c4fc1e7-25d5-4baa-8eb9-f2dac1f76953 -->

Try each one before you open the answer.

1. <!-- q: mcq id="331089d5" -->
   A Node server's median latency is steady at 5 ms, but its p99 jumped from 20 ms to 350 ms after a release. CPU is at 15% on an 8-core machine. What's the first thing you suspect?

   - [ ] the database is slow for every query
   - [x] something in the new release calculates for a long time on the event loop
   - [ ] the network is dropping packets
   - [ ] the server needs more memory

   <details><summary>Answer</summary>

   A flat median with a p99 jump, and one core's worth of CPU, is the blocked-loop signature. A slow database would move the median too.

   </details>

2. <!-- q: mcq id="344e84e0" -->
   Which of these blocks Node's event loop?

   - [ ] `await db.query("SELECT …")`
   - [x] `JSON.parse` of a 40 MB string
   - [ ] `await fetch("https://pay.example/charge")`
   - [x] `crypto.pbkdf2Sync(password, salt, 600000, 32, "sha256")`

   <details><summary>Answer</summary>

   `JSON.parse` of a big string and any `Sync` function run to the end on the loop. The two `await`s hand the waiting to the operating system and free the loop.

   </details>

3. <!-- q: exact id="0401dea9" answer="240" -->
   A timer is due every 10 ms. The loop is busy calculating from 100 ms to 350 ms. The tick due at 110 ms fires as soon as the loop is free, at 350 ms. How many milliseconds late is it?

   <details><summary>Answer</summary>

   350 − 110 = 240 ms. Over a block, the worst lag is about the length of the block, which is why event-loop delay measures how long the loop was stuck.

   </details>

4. <!-- q: gap id="0524604f" answers="worker thread|worker|worker threads;setImmediate|chunks" -->
   To keep heavy calculation off Node's event loop, move it to a ___, or break it into chunks and give the loop a turn between them with ___.

   <details><summary>Answer</summary>

   A worker thread; `setImmediate` ([[backend/01-foundations/08-runtime-and-concurrency-models-3/index|part 3]] shows why `await` alone isn't enough).

   </details>

5. <!-- q: open id="8be39175" -->
   Why did the lab start the server in a child process? What would the test have measured if the server ran in the test's own process?

   <details><summary>Answer</summary>

   Because blocking the server's loop would also block the test's client, which shares that loop. The client couldn't send its fast requests or start its timers until the work finished, so it would start the clock late and measure only the few milliseconds after the block, about 15 ms, hiding the stall completely.

   </details>

## Your turn
<!-- bite: bf40af54-735b-463f-9663-a989f832072a -->

**Find and fix a blocked event loop, the way you would in production.**

1. Start from `startServer`, and add a `/report` route that builds a 50,000-item array of orders, sorts it, and returns it with `JSON.stringify`, all in one go.
2. Add a `/metrics` route that reports the p50, p99 and max of `monitorEventLoopDelay` since the last call.
3. Write a load script, in another process, that sends 50 `/fast` requests a second for 10 seconds, plus one `/report` a second. Record the p50 and p99 of the `/fast` latencies, and the event-loop delay.
4. Fix it twice: first by moving the report into a worker thread, then by building it in chunks that give the loop a turn with `setImmediate`. Measure both.

**Done when** you have a table of `/fast` p50, `/fast` p99 and event-loop delay p99 for the three versions; the p99 drops at least five times from the original to the worker version; and you can say in two sentences which fix you'd choose for a report that took 5 seconds, and why.

## Before moving on
<!-- bite: 0a105e9b-f9e9-40ad-ab3f-fb1e5772a2f6 -->

You can block the loop on purpose and measure it, recognise the p99 signature, name what blocks the loop and the fixes, and find a blocked loop with event-loop delay.

But Node has queues that even a free event loop can be stuck behind, and that event-loop delay doesn't show: a small pool of threads for files and passwords, and a queue of promise callbacks that can starve every timer. [[backend/01-foundations/08-runtime-and-concurrency-models-3/index|Runtime and Concurrency Models 3]] measures both.

## Related
<!-- bite: 360ea61c-b87d-4266-872b-6be99f0af11e -->

- [[backend/interview/02-node-runtime-and-api|Node runtime interview]]: "what blocks the event loop, and how would you find out?"
- [[backend/14-production-engineering/index|14. Production Engineering]]: profiling and metrics in depth.
- [[os/10-io-models|I/O models]]: how the operating system tells the loop which connections have data.

## About this lesson
<!-- bite: 48b3e048-13ba-49cf-b7c2-18464573d23b -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet". Its code is the earlier lab's, which was run: the 300 ms and 8 ms figures are from that run.
- **Level:** intermediate. Backend section 01, part 2 of 4 on runtime and concurrency models.
- **Checked (once run):** the lab asserts that the fastest of ten fast requests takes over 200 ms with the work on the loop, the slowest under 100 ms with it in a worker; and that the worst lag is under 50 ms with nothing running and over 200 ms around a 250 ms block, by the hand-made probe and by `monitorEventLoopDelay`. The p50, p95, p99, slowest and mean in the production picture come from a simulation in `scripts/diagrams/backend_foundations.py`, which asserts them.
- **Correction:** the August 2026 lesson said the unlucky 1% of requests arrive during a block; in that example it's about 4.5% (45 of 990), which is why the p99 moves and the p95 doesn't.
- **History:** split on 2026-12-01 from sections 4 and 5 of the August 2026 lesson "Runtime and Concurrency Models".
