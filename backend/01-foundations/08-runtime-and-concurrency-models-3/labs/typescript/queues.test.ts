import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { stepsBeforeTimer } from "./queues.ts";

const report = (s: string) => console.log(`  # ${s}`);
const QUEUES = new URL("./queues.ts", import.meta.url).pathname;

test("libuv's thread pool: with one thread, four hashes queue up one after another", () => {
  const run = (env: Record<string, string>) =>
    JSON.parse(execFileSync(process.execPath, [QUEUES, "hashes", "4"], { env: { ...process.env, ...env }, encoding: "utf8" })) as number[];
  const oneThread = run({ UV_THREADPOOL_SIZE: "1" });
  const fourThreads = run({}); // the default is 4
  report(`1 thread: ${oneThread.map(Math.round).join(", ")} ms | 4 threads: ${fourThreads.map(Math.round).join(", ")} ms`);
  const spread = (times: number[]) => times[times.length - 1] / times[0]; // last finish ÷ first finish
  assert.ok(spread(oneThread) >= 2.5, `one thread: ${oneThread.map(Math.round)}`); // a queue: about 1×, 2×, 3×, 4×
  assert.ok(spread(oneThread) > spread(fourThreads), `four threads: ${fourThreads.map(Math.round)}`); // roughly together
});

test("microtasks run before timers: a long chain of awaits starves a 0 ms timer until it ends", async () => {
  const starved = await stepsBeforeTimer(1_000_000);
  const yielding = await stepsBeforeTimer(1_000_000, 1_000);
  report(`timer fired after ${starved} steps with await null, after ${yielding} with a setImmediate every 1,000`);
  assert.equal(starved, 1_000_000); // the timer fired only after every step
  assert.ok(yielding < 100_000); // yielding with setImmediate lets it in early
});
