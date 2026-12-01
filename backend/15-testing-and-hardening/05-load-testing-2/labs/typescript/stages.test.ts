// No services needed: the menu server runs as a child process.
import { test } from "node:test";
import assert from "node:assert/strict";
import { fork } from "node:child_process";
import { run, window } from "./stages.ts";

const report = (s: string) => console.log(`  # ${s}`);
async function server(env: Record<string, string> = {}) {
  const port = 20000 + Math.floor(Math.random() * 40000);
  const p = fork(new URL("./server.ts", import.meta.url).pathname, [String(port)], { env: { ...process.env, ...env } });
  await new Promise((ok) => p.once("message", ok));
  return { url: `http://127.0.0.1:${port}/menu`, stop: () => p.kill() };
}
const ms = (x: number) => (Number.isNaN(x) ? "-" : `${x.toFixed(0)} ms`);

test("stress in steps of 20 a second: fine up to 40, then the p99 runs away past capacity", async () => {
  const s = await server();
  const steps = [20, 40, 60, 80];
  const rs = await run(s.url, steps.map((perSecond) => ({ perSecond, seconds: 4 })));
  s.stop();
  const per = steps.map((r, i) => ({ r, ...window(rs, i * 4, i * 4 + 4) }));
  report(`stress: ${per.map((p) => `${p.r}/s p99 ${ms(p.p99)}`).join(", ")}`);
  assert.ok(per[1].p99 < 150, `${per[1].p99}`);
  assert.ok(per[2].p99 > 500, `${per[2].p99}`);
  assert.ok(per[3].p99 > per[2].p99);
});

test("breakpoint: ramp by 5 a second each second and find where the p99 first passes 200 ms", async () => {
  const s = await server();
  const rates = Array.from({ length: 14 }, (_, i) => 10 + 5 * i);   // 10 … 75 a second
  const rs = await run(s.url, rates.map((perSecond) => ({ perSecond, seconds: 1 })));
  s.stop();
  const broke = rates.find((_, i) => window(rs, i, i + 1).p99 > 200);
  report(`breakpoint: p99 first passed 200 ms at ${broke} a second (capacity 50)`);
  assert.ok(broke! >= 45 && broke! <= 70, `${broke}`);
});

test("a spike of 150 a second for 2 seconds: queueing takes seconds to recover; shedding recovers at once", async () => {
  const profile = [{ perSecond: 10, seconds: 3 }, { perSecond: 150, seconds: 2 }, { perSecond: 10, seconds: 6 }];
  const results: Record<string, { during: ReturnType<typeof window>; after: ReturnType<typeof window>[] }> = {};
  for (const [name, env] of [["queueing", {}], ["shedding", { MAX_IN_FLIGHT: "20" }]] as const) {
    const s = await server(env);
    const rs = await run(s.url, profile);
    s.stop();
    results[name] = { during: window(rs, 3, 5), after: [5, 6, 7, 8, 9, 10].map((t) => window(rs, t, t + 1)) };
  }
  for (const [name, r] of Object.entries(results)) {
    report(`${name}: during the spike p99 ${ms(r.during.p99)}, ${(r.during.failed * 100).toFixed(0)}% refused; each second after: ${r.after.map((a) => ms(a.p99)).join(", ")}`);
  }
  assert.ok(results.queueing.after[1].p99 > 1000, `${results.queueing.after[1].p99}`);   // still slow a second after
  assert.ok(results.shedding.after[1].p99 < 100, `${results.shedding.after[1].p99}`);   // already normal
  assert.ok(results.shedding.during.failed > 0.3);
  assert.equal(results.queueing.during.failed, 0);
});
