// No services needed: the backends and the balancer are HTTP servers inside this process.
import { test } from "node:test";
import assert from "node:assert/strict";
import { request, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { backend } from "./backend.ts";
import { balancer, roundRobin, type Options } from "./balancer.ts";

const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const listen = (s: Server) => new Promise<string>((ok) =>
  s.listen(0, "127.0.0.1", () => ok(`http://127.0.0.1:${(s.address() as AddressInfo).port}`)));
const status = (url: string) => new Promise<number>((ok) =>
  request(url, { agent: false }, (r) => { r.resume(); r.on("end", () => ok(r.statusCode!)); })
    .on("error", () => ok(0)).end());   // 0: the connection itself failed

const CHECK_MS = 200;

// 3 backends behind the balancer, and a steady 100 requests a second for 1.5 seconds. `during` runs after
// `atMs`, with the backends. Returns each request's start time and status.
async function scenario(ms: number, o: Options, during: (bs: ReturnType<typeof backend>[]) => unknown, atMs = 0) {
  const bs = ["b0", "b1", "b2"].map((n) => backend(n, ms));
  const lb = balancer(await Promise.all(bs.map((b) => listen(b.server))), roundRobin(), o);
  const url = await listen(lb.server);
  await sleep(CHECK_MS * 3);                                  // let the first checks pass
  const results: Promise<{ at: number; status: number }>[] = [];
  const start = performance.now();
  setTimeout(() => during(bs), atMs);
  for (let i = 0; i < 150; i++) {
    const at = Math.round(performance.now() - start);
    results.push(status(url).then((s) => ({ at, status: s })));
    await sleep(10);
  }
  const out = await Promise.all(results);
  lb.stop();
  for (const b of bs) b.kill();
  return out;
}
const failed = (rs: { status: number }[]) => rs.filter((r) => r.status !== 200).length;

test("no health checks: a dead backend fails every third request, for as long as it's dead", async () => {
  const rs = await scenario(20, {}, (bs) => bs[2].kill());
  report(`no checks: ${failed(rs)} of ${rs.length} failed`);
  assert.equal(failed(rs), 50);
});

test("health checks take the dead backend out within two checks", async () => {
  const rs = await scenario(20, { checkEveryMs: CHECK_MS }, (bs) => bs[2].kill());
  const late = rs.filter((r) => r.at > 3 * CHECK_MS);
  report(`checks every ${CHECK_MS} ms: ${failed(rs)} of ${rs.length} failed, ${failed(late)} after ${3 * CHECK_MS} ms`);
  assert.ok(failed(rs) > 0 && failed(rs) < 25, `${failed(rs)}`);
  assert.equal(failed(late), 0);
});

test("health checks and one retry for a GET: no request fails", async () => {
  const rs = await scenario(20, { checkEveryMs: CHECK_MS, retry: true }, (bs) => bs[2].kill());
  report(`checks and retry: ${failed(rs)} failed`);
  assert.equal(failed(rs), 0);
});

test("a deploy: killing a backend cuts the requests it was doing; draining it fails none", async () => {
  const killed = await scenario(300, { checkEveryMs: CHECK_MS }, (bs) => bs[0].kill(), 500);
  const drained = await scenario(300, { checkEveryMs: CHECK_MS }, (bs) => bs[0].drain(3 * CHECK_MS), 500);
  report(`300 ms requests, stopped at 500 ms: killed ${failed(killed)} failed, drained ${failed(drained)} failed`);
  assert.ok(failed(killed) > 0);
  assert.equal(failed(drained), 0);
});
