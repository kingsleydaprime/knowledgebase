import { test } from "node:test";
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { busyWait, fastLatenciesDuringWork, lagProbe } from "./loop.ts";

const report = (s: string) => console.log(`  # ${s}`);
const LOOP = new URL("./loop.ts", import.meta.url).pathname;
const ms = (xs: number[]) => xs.map(Math.round).join(", ");

// Starts the server in its own process, so blocking it can't block this one.
async function serverProcess(mode: "inline" | "worker") {
  const child = spawn(process.execPath, [LOOP, "serve", mode], { stdio: ["ignore", "pipe", "inherit"] });
  const [line] = await once(child.stdout!, "data");
  return { port: Number(String(line).trim()), stop: () => child.kill() };
}

test("one blocked event loop stalls every request: 300 ms of work on the loop delays ten fast requests", async () => {
  const server = await serverProcess("inline");
  try {
    const latencies = await fastLatenciesDuringWork(server.port);
    report(`on the loop: ${ms(latencies)} ms`);
    assert.ok(Math.min(...latencies) > 200, `fastest was ${Math.min(...latencies)} ms`); // every one waited for the work
  } finally {
    server.stop();
  }
});

test("the same work in a worker thread: the loop stays free and the fast requests stay fast", async () => {
  const server = await serverProcess("worker");
  try {
    const latencies = await fastLatenciesDuringWork(server.port);
    report(`in a worker: ${ms(latencies)} ms`);
    assert.ok(Math.max(...latencies) < 100, `slowest was ${Math.max(...latencies)} ms`);
  } finally {
    server.stop();
  }
});

test("finding out the loop is blocked: timers fire late by as long as it was blocked", async () => {
  const quiet = lagProbe();
  await new Promise((resolve) => setTimeout(resolve, 200));
  const free = quiet.stop();
  assert.ok(free.worstLagMs < 50, `worst lag ${free.worstLagMs} ms with nothing running`);

  const probe = lagProbe();
  await new Promise((resolve) => setTimeout(resolve, 30));
  busyWait(250);
  await new Promise((resolve) => setTimeout(resolve, 30));
  const blocked = probe.stop();
  report(`worst lag: ${Math.round(free.worstLagMs)} ms free, ${Math.round(blocked.worstLagMs)} ms blocked; built-in max ${Math.round(blocked.monitorMaxMs)} ms`);
  assert.ok(blocked.worstLagMs > 200, `worst lag ${blocked.worstLagMs} ms`); // the hand-made probe sees it
  assert.ok(blocked.monitorMaxMs > 200, `monitorEventLoopDelay max ${blocked.monitorMaxMs} ms`); // and so does the built-in
});
