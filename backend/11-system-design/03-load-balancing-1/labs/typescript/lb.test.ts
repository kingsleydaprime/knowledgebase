// No services needed: the kitchens and the balancer are HTTP servers inside this process.
import { test } from "node:test";
import assert from "node:assert/strict";
import { request, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { kitchen } from "./kitchen.ts";
import { balancer, leastConnections, roundRobin, type Pick } from "./balancer.ts";

const report = (s: string) => console.log(`  # ${s}`);
const listen = (s: Server) => new Promise<string>((ok) =>
  s.listen(0, "127.0.0.1", () => ok(`http://127.0.0.1:${(s.address() as AddressInfo).port}`)));
const get = (url: string) => new Promise<void>((ok, fail) =>
  request(url, { agent: false }, (r) => { r.resume(); r.on("end", () => ok()); }).on("error", fail).end());

const CLIENTS = 9, EACH = 10;  // 9 customers, each placing 10 requests one after another: 90 in all
const SPEEDS = [20, 20, 200];  // two fast kitchens and one slow one, in ms a request

async function run(pick: Pick) {
  const kitchens = SPEEDS.map((ms, i) => kitchen(`k${i}`, ms));
  const urls = await Promise.all(kitchens.map(listen));
  const lb = balancer(urls, pick);
  const url = await listen(lb.server);
  const times: number[] = [];
  const start = performance.now();
  await Promise.all(Array.from({ length: CLIENTS }, async () => {
    for (let i = 0; i < EACH; i++) {
      const t = performance.now();
      await get(url);
      times.push(performance.now() - t);
    }
  }));
  const total = Math.round(performance.now() - start);
  for (const s of [lb.server, ...kitchens]) s.close();
  times.sort((a, b) => a - b);
  return { total, served: lb.backends.map((b) => b.served), p95: Math.round(times[Math.floor(times.length * 0.95)]) };
}

test("round robin gives the slow kitchen a third of the work, and everyone waits for it", async () => {
  const r = await run(roundRobin());
  report(`round robin: served ${r.served.join("/")}, ${r.total} ms in all, p95 ${r.p95} ms`);
  assert.deepEqual(r.served, [30, 30, 30]);
  assert.ok(r.total >= 30 * 200, `${r.total}`);
});

test("least connections sends the slow kitchen far less, and finishes several times sooner", async () => {
  const rr = await run(roundRobin());
  const lc = await run(leastConnections());
  report(`least connections: served ${lc.served.join("/")}, ${lc.total} ms in all, p95 ${lc.p95} ms (round robin ${rr.total} ms, p95 ${rr.p95})`);
  assert.ok(lc.served[2] < 15, `${lc.served[2]}`);
  assert.ok(lc.total < rr.total / 3, `${lc.total} vs ${rr.total}`);
  assert.ok(lc.p95 < rr.p95, `${lc.p95} vs ${rr.p95}`);
});
