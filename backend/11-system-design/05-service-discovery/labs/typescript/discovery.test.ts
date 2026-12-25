// Run through ../shared/with-stores.sh (it starts a throwaway Redis; the PostgreSQL it also starts isn't used).
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { createServer, request, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { createClient } from "redis";
import { follow, instances, register } from "./registry.ts";
import { balancer, roundRobin } from "./balancer.ts";

const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const r = createClient({ url: process.env.REDIS_URL });
const TTL = 3000, POLL = 500;

const listen = (s: Server) => new Promise<string>((ok) =>
  s.listen(0, "127.0.0.1", () => ok(`http://127.0.0.1:${(s.address() as AddressInfo).port}`)));
const menuServer = (name: string) => createServer((_, res) => res.end(name));
const get = (url: string) => new Promise<string>((ok) =>
  request(url, { agent: false }, (res) => { let b = ""; res.on("data", (c) => (b += c)); res.on("end", () => ok(res.statusCode === 200 ? b : "error")); })
    .on("error", () => ok("error")).end());

// Time from now until `ok()` is true, checking every 50 ms.
async function timeUntil(ok: () => Promise<boolean> | boolean, limit = 10_000) {
  const t = performance.now();
  while (!(await ok())) { if (performance.now() - t > limit) throw new Error("timed out"); await sleep(50); }
  return Math.round(performance.now() - t);
}

before(async () => { await r.connect(); });
after(async () => { await r.quit(); });

test("a new instance registers itself and gets traffic within one poll", async () => {
  const servers = ["menu-a", "menu-b", "menu-c"].map(menuServer);
  const urls = await Promise.all(servers.map(listen));
  const regs = [await register(r, "menu", urls[0], TTL), await register(r, "menu", urls[1], TTL)];
  const lb = balancer([], roundRobin());
  const lbUrl = await listen(lb.server);
  const stop = follow(r, "menu", POLL, lb.update);
  await sleep(POLL * 2);
  regs.push(await register(r, "menu", urls[2], TTL));
  const ms = await timeUntil(async () => (await get(lbUrl)) === "menu-c");
  report(`new instance answered through the balancer after ${ms} ms (poll every ${POLL} ms)`);
  assert.ok(ms <= POLL * 2, `${ms}`);
  stop(); lb.server.close();
  for (const g of regs) await g.stop();
  for (const s of servers) s.close();
});

test("a clean stop leaves the list at once; a crash leaves it when its entry runs out", async () => {
  const a = await register(r, "kitchen", "http://127.0.0.1:1/a", TTL);
  const b = await register(r, "kitchen", "http://127.0.0.1:1/b", TTL);
  await a.stop();
  const clean = await timeUntil(async () => !(await instances(r, "kitchen")).includes("http://127.0.0.1:1/a"));
  b.crash();
  const crashed = await timeUntil(async () => !(await instances(r, "kitchen")).includes("http://127.0.0.1:1/b"));
  report(`left the list: clean stop after ${clean} ms, crash after ${crashed} ms (TTL ${TTL} ms)`);
  assert.ok(clean < 100, `${clean}`);
  assert.ok(crashed >= TTL - TTL / 3 - 100 && crashed <= TTL + 200, `${crashed}`);
});

test("between a crash and its entry running out, requests to it fail", async () => {
  const servers = ["menu-a", "menu-b"].map(menuServer);
  const urls = await Promise.all(servers.map(listen));
  const regs = [await register(r, "orders", urls[0], TTL), await register(r, "orders", urls[1], TTL)];
  const lb = balancer([], roundRobin());
  const lbUrl = await listen(lb.server);
  const stop = follow(r, "orders", POLL, lb.update);
  await sleep(POLL * 2);
  regs[1].crash();
  servers[1].close();
  servers[1].closeAllConnections();
  let failed = 0, lastFailure = 0;
  const t = performance.now();
  while (performance.now() - t < TTL + POLL * 3) {
    if ((await get(lbUrl)) === "error") { failed++; lastFailure = Math.round(performance.now() - t); }
    await sleep(20);
  }
  report(`after a crash: ${failed} requests failed, the last at ${lastFailure} ms`);
  assert.ok(failed > 0);
  assert.ok(lastFailure <= TTL + POLL + 200, `${lastFailure}`);
  stop(); lb.server.close();
  await regs[0].stop();
  servers[0].close();
});
