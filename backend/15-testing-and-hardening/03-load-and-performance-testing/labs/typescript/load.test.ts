// No services needed: the menu server runs as a child process on this machine.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { fork, type ChildProcess } from "node:child_process";
import { closedLoad, openLoad, summary } from "./load.ts";

const report = (s: string) => console.log(`  # ${s}`);
const fmt = (s: ReturnType<typeof summary>) =>
  `${s.requests} requests (${s.perSecond.toFixed(0)}/s), errors ${(s.errors * 100).toFixed(0)}%, p50 ${s.p50.toFixed(0)} ms, p95 ${s.p95.toFixed(0)} ms, p99 ${s.p99.toFixed(0)} ms`;
let server: ChildProcess, url = "";
before(async () => {
  const port = 20000 + Math.floor(Math.random() * 40000);
  server = fork(new URL("./server.ts", import.meta.url).pathname, [String(port)]);
  await new Promise((ok) => server.once("message", ok));
  url = `http://127.0.0.1:${port}/menu`;
});
after(() => server.kill());

test("smoke test: 1 request a second for 5 seconds, every answer fine and quick", async () => {
  const s = summary(await openLoad(url, 1, 5), 5);
  report(`smoke: ${fmt(s)}`);
  assert.equal(s.errors, 0);
  assert.ok(s.p99 < 60, `${s.p99}`);
});

test("average load: 30 a second, 60% of capacity, for 10 seconds: p99 stays low", async () => {
  const s = summary(await openLoad(url, 30, 10), 10);
  report(`average load: ${fmt(s)}`);
  assert.equal(s.errors, 0);
  assert.ok(s.p99 < 150, `${s.p99}`);
});

test("overload at 80 a second: 4 closed-model users see a mild slowdown; an open-model crowd sees the queue", async () => {
  const closed = summary(await closedLoad(url, 4, 8), 8);
  const open = summary(await openLoad(url, 80, 8), 8);
  report(`closed, 4 users: ${fmt(closed)}`);
  report(`open, 80/s: ${fmt(open)}`);
  assert.ok(closed.p99 < 200, `${closed.p99}`);
  assert.ok(open.p99 > 5 * closed.p99, `${open.p99} vs ${closed.p99}`);
  assert.ok(closed.perSecond <= 55, `${closed.perSecond}`);
});
