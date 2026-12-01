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
