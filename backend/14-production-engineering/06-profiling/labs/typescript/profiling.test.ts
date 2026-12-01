// No services needed: the server runs as a child process under the profiler, and in this process.
import { after, test } from "node:test";
import assert from "node:assert/strict";
import { fork } from "node:child_process";
import { mkdtempSync, readdirSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { loopDelayDuring, selfTimeByFunction } from "./profile.ts";
import { relatedDishesIndexed, searchMenu } from "./server.ts";

const report = (s: string) => console.log(`  # ${s}`);
const dir = mkdtempSync(join(tmpdir(), "mama-put-prof-"));
after(() => rmSync(dir, { recursive: true, force: true }));
const port = () => 20000 + Math.floor(Math.random() * 40000);

// Start server.ts in its own process with extra Node flags and settings; returns its URL and a stop function.
async function start(execArgv: string[], env: Record<string, string>) {
  const p = port();
  const child = fork(new URL("./server.ts", import.meta.url).pathname, [], { execArgv, env: { ...process.env, PORT: String(p), ...env } });
  await new Promise<void>((ok, fail) => { child.once("message", () => ok()); child.once("exit", fail); });
  const stop = () => new Promise<void>((ok) => { child.once("exit", () => ok()); child.kill("SIGTERM"); });
  return { url: `http://127.0.0.1:${p}`, stop };
}

test("a CPU profile of 10 searches names the planted loop as where the time goes", async () => {
  const s = await start(["--cpu-prof", "--cpu-prof-dir", dir], {});
  for (let i = 0; i < 10; i++) await fetch(`${s.url}/menu?q=dish%201`);
  await s.stop();
  const file = readdirSync(dir).find((f) => f.endsWith(".cpuprofile"))!;
  const top = selfTimeByFunction(JSON.parse(readFileSync(join(dir, file), "utf8")))
    .filter(([name]) => !/^\((idle|program|garbage collector|root)\)/.test(name));
  const total = top.reduce((t, [, ms]) => t + ms, 0);
  const planted = top.filter(([name]) => /^(hasTag|sharesTag|relatedDishes|includes|some|filter) /.test(name))
    .reduce((t, [, ms]) => t + ms, 0);
  report(`top 3 by self time: ${top.slice(0, 3).map(([n, ms]) => `${n} ${ms.toFixed(0)} ms`).join("; ")}; the related-dishes loop: ${(planted / total * 100).toFixed(0)}% of busy time`);
  assert.ok(planted / total > 0.5, `${planted} of ${total}`);
});

test("the slow search blocks the event loop for every other request; the indexed one doesn't", async () => {
  const run = (related?: (id: number) => number[]) => loopDelayDuring(async () => {
    for (let i = 0; i < 5; i++) { searchMenu("dish 1", related); await new Promise((z) => setImmediate(z)); }
  });
  const slow = await run(), fast = await run(relatedDishesIndexed);
  report(`event loop delay: slow search max ${slow.maxMs.toFixed(0)} ms, indexed max ${fast.maxMs.toFixed(1)} ms`);
  assert.ok(slow.maxMs > 50, `${slow.maxMs}`);
  assert.ok(fast.maxMs * 5 < slow.maxMs, `${fast.maxMs} vs ${slow.maxMs}`);
  assert.deepEqual(searchMenu("dish 19").map((d) => d.id), searchMenu("dish 19", relatedDishesIndexed).map((d) => d.id));
});

test("keeping every result: live memory climbs with each request; without it, it stays flat", async () => {
  const grow = async (leak: string) => {
    const s = await start(["--expose-gc"], { LEAK: leak });
    const heaps: number[] = [];
    for (let i = 0; i < 200; i++) heaps.push((await (await fetch(`${s.url}/menu?q=dish%2019`)).json()).heap);
    await s.stop();
    return (heaps.at(-1)! - heaps[10]) / 1e6;
  };
  const leaking = await grow("1"), fixed = await grow("0");
  report(`live heap over 190 requests: ${leaking.toFixed(1)} MB more when keeping results, ${fixed.toFixed(2)} MB when not`);
  assert.ok(leaking > 1.5, `${leaking}`);
  assert.ok(Math.abs(fixed) * 10 < leaking, `${fixed} vs ${leaking}`);
});
