// No services needed: the server runs inside this process and its log lines are collected in an array.
import { test } from "node:test";
import assert from "node:assert/strict";
import type { AddressInfo } from "node:net";
import { logger, withRequestLog, type Logger } from "./log.ts";

const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// Mama Put's order handler, logging each step. The order from 08000000042 is slow at the payment step.
async function placeOrder(phone: string, say: (msg: string) => void) {
  say("order received");
  await sleep(Math.random() * 10);
  say("price looked up");
  await sleep(phone.endsWith("0042") ? 300 : Math.random() * 10);
  say("payment taken");
  await sleep(Math.random() * 5);
  say("order saved");
}
async function serve(make: (lines: string[]) => ReturnType<typeof withRequestLog>, requests: number) {
  const lines: string[] = [];
  const server = make(lines);
  await new Promise<void>((ok) => server.listen(0, "127.0.0.1", () => ok()));
  const url = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  await Promise.all(Array.from({ length: requests }, (_, i) =>
    fetch(`${url}/orders?phone=0800${String(i).padStart(7, "0")}`, { method: "POST" })));
  server.close();
  return { lines, url };
}
const phoneOf = (u?: string) => new URL(u ?? "/", "http://x").searchParams.get("phone") ?? "";

test("plain text lines from 100 concurrent orders can't be told apart", async () => {
  const { lines } = await serve((out) => withRequestLog(logger(() => {}), async (req, res) => {
    await placeOrder(phoneOf(req.url), (msg) => out.push(`${new Date().toISOString()} INFO ${msg}`));
    res.end("{}");
  }), 100);
  const slowStory = lines.filter((l) => l.includes("payment taken"));
  report(`text logs: ${lines.length} lines; ${slowStory.length} say "payment taken", and none says which order`);
  assert.equal(lines.length, 400);
  assert.ok(lines.every((l) => !l.includes("0042")));
});

test("JSON lines with a request id: one filter gives the slow order's whole story, in order", async () => {
  const { lines } = await serve((out) => withRequestLog(logger((l) => out.push(l)), async (req, res, log) => {
    await placeOrder(phoneOf(req.url), (msg) => log.info(msg));
    res.end("{}");
  }), 100);
  const parsed = lines.map((l) => JSON.parse(l));
  const slowest = parsed.filter((l) => l.msg === "request finished").sort((a, b) => b.ms - a.ms)[0];
  const story = parsed.filter((l) => l.request_id === slowest.request_id).map((l) => l.msg);
  report(`slowest request ${slowest.ms} ms, ${slowest.path}; its lines: ${story.join(" → ")}`);
  assert.match(slowest.path, /0042/);
  assert.deepEqual(story, ["order received", "price looked up", "payment taken", "order saved", "request finished"]);
});

test("a request id sent by the caller is kept, and sent back", async () => {
  const lines: string[] = [];
  const server = withRequestLog(logger((l) => lines.push(l)), async (_, res) => { res.end("{}"); });
  await new Promise<void>((ok) => server.listen(0, "127.0.0.1", () => ok()));
  const r = await fetch(`http://127.0.0.1:${(server.address() as AddressInfo).port}/menu`, { headers: { "x-request-id": "gw-7f3a" } });
  server.close();
  report(`sent x-request-id gw-7f3a; answer header ${r.headers.get("x-request-id")}; log line id ${JSON.parse(lines[0]).request_id}`);
  assert.equal(r.headers.get("x-request-id"), "gw-7f3a");
  assert.equal(JSON.parse(lines[0]).request_id, "gw-7f3a");
});

test("levels: debug lines are dropped at info, kept at debug", () => {
  const atInfo: string[] = [], atDebug: string[] = [];
  for (const [out, min] of [[atInfo, "info"], [atDebug, "debug"]] as const) {
    const log: Logger = logger((l) => out.push(l), min);
    for (let i = 0; i < 10; i++) { log.debug("cache lookup", { key: `menu:${i}` }); log.info("order saved"); }
  }
  report(`20 calls: ${atInfo.length} lines at info, ${atDebug.length} at debug`);
  assert.equal(atInfo.length, 10);
  assert.equal(atDebug.length, 20);
});

test("secrets in logged fields are redacted at any depth", () => {
  const out: string[] = [];
  logger((l) => out.push(l)).info("payment request", {
    headers: { authorization: "Bearer eyJhbGciOi.real.token", "content-type": "application/json" },
    body: { phone: "08011111111", card: { number: "4084084084084081", cvv: "408" } },
  });
  report(`logged: ${out[0]}`);
  assert.ok(!out[0].includes("eyJhbGciOi") && !out[0].includes("4084084084084081") && !out[0].includes('"408"'));
  assert.match(out[0], /\[redacted\]/);
});
