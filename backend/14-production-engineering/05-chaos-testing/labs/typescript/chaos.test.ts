// No services needed: payments and the chaos proxy in front of it are HTTP servers inside this process.
import { after, before, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { breaker, chaosProxy, withRetries, withTimeout } from "./chaos.ts";

const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
let payments: Server, proxy: Awaited<ReturnType<typeof chaosProxy>>;
const charge = () => `${proxy.url}/charges`;
const timed = async (f: () => Promise<unknown>) => {
  const t = performance.now();
  const ok = await f().then(() => true, () => false);
  return { ok, ms: performance.now() - t };
};
const median = (xs: number[]) => [...xs].sort((a, b) => a - b)[Math.floor(xs.length / 2)];

before(async () => {
  payments = createServer((_, res) => { setTimeout(() => res.end("{}"), 20); });
  await new Promise<void>((ok) => payments.listen(0, "127.0.0.1", () => ok()));
  proxy = await chaosProxy(`http://127.0.0.1:${(payments.address() as AddressInfo).port}`);
});
beforeEach(() => Object.assign(proxy.faults, { latencyMs: 0, failRate: 0, down: false, calls: 0 }));
after(() => { proxy.close(); payments.close(); });

test("payments slowed by 2 s: without a timeout every order waits 2 s; with a 300 ms timeout it fails fast", async () => {
  proxy.faults.latencyMs = 2000;
  const plain = await Promise.all(Array.from({ length: 10 }, () => timed(() => fetch(charge()))));
  const bounded = await Promise.all(Array.from({ length: 10 }, () => timed(() => withTimeout(charge(), 300))));
  report(`2 s of latency: no timeout median ${median(plain.map((r) => r.ms)).toFixed(0)} ms; 300 ms timeout median ${median(bounded.map((r) => r.ms)).toFixed(0)} ms, all failed: ${bounded.every((r) => !r.ok)}`);
  assert.ok(median(plain.map((r) => r.ms)) >= 2000);
  assert.ok(median(bounded.map((r) => r.ms)) < 400);
});

test("30% of calls failing: about 70% succeed alone, nearly all with two retries", async () => {
  proxy.faults.failRate = 0.3;
  const once = await Promise.all(Array.from({ length: 200 }, () => timed(() => withTimeout(charge(), 1000))));
  const retried = await Promise.all(Array.from({ length: 200 }, () => timed(() => withRetries(() => withTimeout(charge(), 1000), 2))));
  const rate = (rs: { ok: boolean }[]) => rs.filter((r) => r.ok).length / rs.length;
  report(`30% failing: ${(rate(once) * 100).toFixed(0)}% succeed with no retry, ${(rate(retried) * 100).toFixed(0)}% with 2 retries`);
  assert.ok(rate(once) > 0.55 && rate(once) < 0.85, `${rate(once)}`);
  assert.ok(rate(retried) > 0.9, `${rate(retried)}`);
});

test("payments down: retries alone triple the load on it; a breaker stops calling after 5 failures", async () => {
  proxy.faults.down = true;
  for (let i = 0; i < 100; i++) await withRetries(() => withTimeout(charge(), 300), 2, 1).catch(() => {});
  const withoutBreaker = proxy.faults.calls;
  proxy.faults.calls = 0;
  const b = breaker(5, 500);
  const results = [];
  for (let i = 0; i < 100; i++) results.push(await timed(() => b.call(() => withRetries(() => withTimeout(charge(), 300), 2, 1))));
  const fast = results.slice(10).filter((r) => r.ms < 5).length;
  report(`payments down, 100 orders: ${withoutBreaker} calls reached it with retries alone, ${proxy.faults.calls} with a breaker (state ${b.state}); ${fast} of the last 90 failed in under 5 ms`);
  assert.equal(withoutBreaker, 300);
  assert.equal(proxy.faults.calls, 15);
  assert.equal(b.state, "open");
  assert.equal(fast, 90);
});

test("once payments is back, the half-open breaker lets one call through and closes", async () => {
  const b = breaker(5, 300);
  proxy.faults.down = true;
  for (let i = 0; i < 5; i++) await b.call(() => withTimeout(charge(), 300)).catch(() => {});
  const opened = b.state;
  proxy.faults.down = false;
  const tooSoon = await b.call(() => withTimeout(charge(), 300)).then(() => "ok", (e) => e.message);
  await sleep(350);
  const probe = await b.call(() => withTimeout(charge(), 300)).then(() => "ok", (e) => e.message);
  report(`breaker ${opened}; straight after recovery: "${tooSoon}"; after the cool-down: "${probe}", now ${b.state}`);
  assert.equal(opened, "open");
  assert.equal(tooSoon, "circuit open");
  assert.equal(probe, "ok");
  assert.equal(b.state, "closed");
});
