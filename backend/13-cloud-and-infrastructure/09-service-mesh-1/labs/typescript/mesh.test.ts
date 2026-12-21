// No services needed: the menu service and the sidecars are HTTP servers inside this process.
import { test } from "node:test";
import assert from "node:assert/strict";
import type { Server } from "node:http";
import type { AddressInfo } from "node:net";
import { flakyMenu } from "./menu.ts";
import { sidecar } from "./sidecar.ts";

const report = (s: string) => console.log(`  # ${s}`);
const listen = (s: Server) => new Promise<string>((ok) => s.listen(0, "127.0.0.1", () => ok(`http://127.0.0.1:${(s.address() as AddressInfo).port}`)));

// The orders app's own code: a plain fetch, no retries, no timeout, no ids. Only the address changes.
async function callMenu(base: string, n: number, method = "GET") {
  let failed = 0;
  for (let i = 0; i < n; i++) {
    const r = await fetch(`${base}/dishes/1`, { method, body: method === "POST" ? "{}" : undefined });
    await r.arrayBuffer();
    if (r.status >= 500) failed++;
  }
  return failed;
}

test("straight to the menu service: 20 of 100 calls fail", async () => {
  const menu = await flakyMenu(5, 3000);
  const failed = await callMenu(menu.url, 100);
  report(`no sidecar: ${failed} of 100 failed; the menu saw ${menu.state.seen}`);
  assert.equal(failed, 20);
  menu.close();
});

test("through a sidecar that retries once: none fail, and the menu sees 124", async () => {
  const menu = await flakyMenu(5, 3000);
  const sc = sidecar({ target: menu.url, retries: 1, timeoutMs: 500 });
  const failed = await callMenu(await listen(sc.server), 100);
  report(`sidecar, 1 retry: ${failed} of 100 failed, ${sc.stats.retried} retried; the menu saw ${menu.state.seen}`);
  assert.equal(failed, 0);
  assert.equal(sc.stats.retried, 24);
  assert.equal(menu.state.seen, 124);
  sc.server.close(); menu.close();
});

test("a POST is never retried, so the sidecar can't hide its failures", async () => {
  const menu = await flakyMenu(5, 3000);
  const sc = sidecar({ target: menu.url, retries: 1, timeoutMs: 500 });
  const failed = await callMenu(await listen(sc.server), 100, "POST");
  report(`sidecar, 100 POSTs: ${failed} failed, ${sc.stats.retried} retried`);
  assert.equal(failed, 20);
  assert.equal(sc.stats.retried, 0);
  sc.server.close(); menu.close();
});

test("a slow call: about 3 s straight, cut to about 1 s (two 500 ms tries) by the sidecar", async () => {
  const menu = await flakyMenu(1000, 3000);
  const sc = sidecar({ target: menu.url, retries: 1, timeoutMs: 500 });
  const base = await listen(sc.server);
  let t = performance.now();
  await (await fetch(`${menu.url}/slow`)).arrayBuffer();
  const straight = performance.now() - t;
  t = performance.now();
  const r = await fetch(`${base}/slow`);
  await r.arrayBuffer();
  const cut = performance.now() - t;
  report(`slow call: ${straight.toFixed(0)} ms straight; through the sidecar ${r.status} after ${cut.toFixed(0)} ms`);
  assert.ok(straight >= 2900, `${straight}`);
  assert.equal(r.status, 504);
  assert.ok(cut >= 950 && cut < 1500, `${cut}`);
  sc.server.close(); menu.close();
});

test("every request reaches the menu with an id, though the app never set one", async () => {
  const menu = await flakyMenu(1000, 0);
  const sc = sidecar({ target: menu.url, retries: 1, timeoutMs: 500 });
  const r = await fetch(`${await listen(sc.server)}/dishes/1`);
  await r.arrayBuffer();
  report(`the menu saw x-request-id ${menu.state.lastId}; the app got back ${r.headers.get("x-request-id")}`);
  assert.match(menu.state.lastId, /^[0-9a-f-]{36}$/);
  assert.equal(r.headers.get("x-request-id"), menu.state.lastId);
  sc.server.close(); menu.close();
});
