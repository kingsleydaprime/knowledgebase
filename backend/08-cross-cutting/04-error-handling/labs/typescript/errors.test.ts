import { after, test } from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import { once } from "node:events";
import type { AddressInfo } from "node:net";
import { call, conflict, handle, notFound, type Route } from "./errors.ts";

const report = (s: string) => console.log(`  # ${s}`);
const logs: Record<string, unknown>[] = [];
const hangingDatabase = () => new Promise<never>(() => {});            // never answers

const route: Route = async (req) => {
  if (req.url === "/orders/99") throw notFound("order");
  if (req.url === "/orders/1/pay") throw conflict("INSUFFICIENT_FUNDS", "Your wallet has ₦500 and this order is ₦3,000");
  if (req.url === "/menu") return { status: 200, body: await call("the menu database", 300, hangingDatabase) };
  if (req.url === "/boom") throw new Error("connect ECONNREFUSED 10.0.0.5:5432 (pool mamaput_rw)");
  return { status: 200, body: { ok: true } };
};
const server = http.createServer(handle(route, (e) => logs.push(e)));
server.listen(0);
await once(server, "listening");
after(() => server.close());
const base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;

// Before: every handler with its own try/catch, written on different days by different people.
const before = [
  JSON.stringify({ error: "order not found" }),
  JSON.stringify({ message: "Insufficient funds", success: false }),
  "Error: connect ECONNREFUSED 10.0.0.5:5432\n    at TCPConnectWrap.afterConnect",
];

test("expected failures: one shape, a stable code, and the trace id in the body and the header", async () => {
  const shapes = new Set<string>();
  for (const path of ["/orders/99", "/orders/1/pay", "/boom"]) {
    const res = await fetch(base + path);
    const body = await res.json();
    shapes.add(Object.keys(body).join(","));
    assert.equal(body.traceId, res.headers.get("x-trace-id"));
    report(`${path}: ${res.status} ${body.code}, "${body.title}"`);
  }
  const beforeShapes = new Set(before.map((b) => { try { return Object.keys(JSON.parse(b)).join(","); } catch { return "plain text"; } }));
  report(`error shapes: ${beforeShapes.size} with a try/catch per handler, ${shapes.size} through handle()`);
  assert.equal(beforeShapes.size, 3);
  assert.equal(shapes.size, 1);
});

test("a database that doesn't answer gives 503 with Retry-After after 300 ms, not a hung request", async () => {
  const t = Date.now();
  const res = await fetch(base + "/menu");
  const ms = Date.now() - t;
  report(`/menu: ${res.status}, Retry-After ${res.headers.get("retry-after")}, after ${ms} ms`);
  assert.equal(res.status, 503);
  assert.equal(res.headers.get("retry-after"), "5");
  assert.ok(ms >= 300 && ms < 1500);
});

test("a bug: the client sees a plain 500; the log has the details under the same trace id", async () => {
  const res = await fetch(base + "/boom");
  const text = await res.text();
  const { traceId } = JSON.parse(text);
  const entry = logs.find((l) => l.traceId === traceId)!;
  report(`client: ${text}`);
  report(`log: level ${entry.level}, error starts "${String(entry.error).split("\n")[0]}"`);
  assert.ok(!text.includes("ECONNREFUSED") && !text.includes("10.0.0.5"));
  assert.equal(entry.level, "error");
  assert.match(String(entry.error), /ECONNREFUSED 10\.0\.0\.5[\s\S]*\n\s+at /);   // the message and the stack
});
