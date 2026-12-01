// No services needed: the gateway, orders and payments are HTTP servers inside this process.
import { after, before, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { collected, parseTraceparent, span, slowestStep, traceparent } from "./trace.ts";

const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const servers: Server[] = [];
const listen = async (s: Server) => {
  servers.push(s);
  await new Promise<void>((ok) => s.listen(0, "127.0.0.1", () => ok()));
  return `http://127.0.0.1:${(s.address() as AddressInfo).port}`;
};
let gateway = "", sampledGateway = "", propagate = true;

before(async () => {
  // payments: a 400 ms call to the card provider, the slow part of every order.
  const payments = await listen(createServer(async (req, res) => {
    await span("payments", "POST /charges", parseTraceparent(req.headers.traceparent as string), async (s) => {
      await span("payments", "card provider charge", s, () => sleep(400));
      res.end("{}");
    });
  }));
  // orders: a database query, then a call to payments, passing the trace on (or not, to see what breaks).
  const orders = await listen(createServer(async (req, res) => {
    await span("orders", "POST /orders", parseTraceparent(req.headers.traceparent as string), async (s) => {
      await span("orders", "INSERT orders", s, () => sleep(15));
      await span("orders", "call payments", s, (c) =>
        fetch(`${payments}/charges`, { method: "POST", headers: propagate ? { traceparent: traceparent(c) } : {} }));
      res.end("{}");
    });
  }));
  const gw = (every: number) => createServer(async (req, res) => {
    await span("gateway", "POST /orders", parseTraceparent(req.headers.traceparent as string), async (s) => {
      await span("gateway", "check login", s, () => sleep(3));
      await fetch(`${orders}/orders`, { method: "POST", headers: { traceparent: traceparent(s) } });
      res.end("{}");
    }, every);
  });
  gateway = await listen(gw(1));
  sampledGateway = await listen(gw(10));
});
beforeEach(() => { collected.length = 0; propagate = true; });
after(() => { for (const s of servers) s.close(); });

test("one order becomes one trace: 7 spans in 3 services, all with one trace id, in a tree", async () => {
  await fetch(`${gateway}/orders`, { method: "POST" });
  const ids = new Set(collected.map((s) => s.traceId));
  const root = collected.filter((s) => s.parentId === null);
  const orphans = collected.filter((s) => s.parentId && !collected.some((p) => p.spanId === s.parentId));
  report(`${collected.length} spans in ${new Set(collected.map((s) => s.service)).size} services, ${ids.size} trace id, ${root.length} root, ${orphans.length} orphans`);
  assert.equal(collected.length, 7);
  assert.equal(ids.size, 1);
  assert.equal(root.length, 1);
  assert.equal(orphans.length, 0);
});

test("the trace names the slow step: the card provider, in payments", async () => {
  await fetch(`${gateway}/orders`, { method: "POST" });
  const s = slowestStep(collected);
  report(`slowest step: ${s.service} "${s.name}", ${(s.end - s.start).toFixed(0)} ms`);
  assert.equal(s.name, "card provider charge");
  assert.ok(s.end - s.start >= 400);
});

test("one service that doesn't pass the header on breaks the trace in two", async () => {
  propagate = false;
  await fetch(`${gateway}/orders`, { method: "POST" });
  const ids = new Set(collected.map((s) => s.traceId));
  report(`orders didn't forward traceparent: ${ids.size} separate traces for one order`);
  assert.equal(ids.size, 2);
});

test("sampling 1 in 10 at the gateway keeps whole traces, never parts of one", async () => {
  for (let i = 0; i < 100; i++) await fetch(`${sampledGateway}/orders`, { method: "POST" });
  const traces = new Map<string, number>();
  for (const s of collected) traces.set(s.traceId, (traces.get(s.traceId) ?? 0) + 1);
  report(`100 orders, sampled 1 in 10: ${traces.size} traces kept, sizes ${[...new Set(traces.values())].join(",")}`);
  assert.ok(traces.size >= 2 && traces.size <= 25, `${traces.size}`);
  assert.ok([...traces.values()].every((n) => n === 7));
});

test("the traceparent header has the W3C shape", async () => {
  await fetch(`${gateway}/orders`, { method: "POST" });
  const h = traceparent(collected[0]);
  report(`traceparent: ${h}`);
  assert.match(h, /^00-[0-9a-f]{32}-[0-9a-f]{16}-01$/);
});
