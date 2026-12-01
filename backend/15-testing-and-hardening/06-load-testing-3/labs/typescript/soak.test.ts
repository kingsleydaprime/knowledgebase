// No services needed: the server runs as a child process with --expose-gc. Takes about two minutes.
import { test } from "node:test";
import assert from "node:assert/strict";
import { fork } from "node:child_process";
import { connectMany, tokenPool } from "./pool.ts";

const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
async function server(env: Record<string, string> = {}) {
  const port = 20000 + Math.floor(Math.random() * 40000);
  const p = fork(new URL("./server.ts", import.meta.url).pathname, [String(port)], { execArgv: ["--expose-gc"], env: { ...process.env, ...env } });
  await new Promise((ok) => p.once("message", ok));
  return { base: `http://127.0.0.1:${port}`, ws: `ws://127.0.0.1:${port}/live`, stop: () => p.kill() };
}
const stats = async (base: string) => (await fetch(`${base}/stats`)).json();
// `perSecond` menu requests a second for `seconds`, sampling live heap every 5 seconds.
async function soak(base: string, token: () => string, perSecond: number, seconds: number) {
  const heaps: number[] = [];
  for (let s = 0; s < seconds; s++) {
    await Promise.all(Array.from({ length: perSecond }, () => fetch(`${base}/menu`, { headers: { authorization: `Bearer ${token()}` } })));
    if (s % 5 === 0) heaps.push((await stats(base)).heap);
    await sleep(Math.max(0, 1000 - 50));
  }
  return heaps;
}

test("logging in on every request measures the password hash, not the menu; a token pool measures the menu", async () => {
  const s = await server();
  let t = performance.now();
  for (let i = 0; i < 20; i++) {
    const { token } = await (await fetch(`${s.base}/login`, { method: "POST" })).json();
    await fetch(`${s.base}/menu`, { headers: { authorization: `Bearer ${token}` } });
  }
  const perLogin = (performance.now() - t) / 20;
  const token = await tokenPool(s.base, 20);
  t = performance.now();
  for (let i = 0; i < 20; i++) await fetch(`${s.base}/menu`, { headers: { authorization: `Bearer ${token()}` } });
  const perPooled = (performance.now() - t) / 20;
  s.stop();
  report(`per menu request: ${perLogin.toFixed(1)} ms logging in each time, ${perPooled.toFixed(1)} ms from a pool of 20 tokens`);
  assert.ok(perPooled * 5 < perLogin, `${perPooled} vs ${perLogin}`);
});

test("a 10-second test can't see the leak; a 60-second soak shows live memory climbing steadily", async () => {
  const s = await server({ LEAK: "1" });
  const token = await tokenPool(s.base, 20);
  const heaps = await soak(s.base, token, 100, 60);
  s.stop();
  const short = heaps[2] - heaps[0], long = heaps.at(-1)! - heaps[0];
  const perHour = (long / 60) * 3600 / 1e6;
  report(`live heap: +${(short / 1e6).toFixed(2)} MB after 10 s, +${(long / 1e6).toFixed(2)} MB after 60 s; at this rate about ${perHour.toFixed(0)} MB an hour`);
  assert.ok(long > 3 * short && long > 1e6, `${long} vs ${short}`);
  assert.ok(heaps.every((h, i) => i === 0 || h >= heaps[i - 1] - 2e5), heaps.join(","));   // only ever up
});

test("500 WebSocket connections: one broadcast reaches all of them within a second", async () => {
  const s = await server();
  const before = (await stats(s.base)).heap;
  const c = await connectMany(s.ws, 500);
  const open = await stats(s.base);
  const t = Date.now();
  await fetch(`${s.base}/broadcast`, { method: "POST" });
  while (c.received.length < 500 && Date.now() - t < 5000) await sleep(10);
  const slowest = Math.max(...c.received) - t;
  c.close();
  s.stop();
  report(`${open.sockets} sockets open, about ${((open.heap - before) / 500 / 1024).toFixed(1)} KB of heap each; broadcast reached ${c.received.length} in ${slowest} ms`);
  assert.equal(open.sockets, 500);
  assert.equal(c.received.length, 500);
  assert.ok(slowest < 1000, `${slowest}`);
});
