// No services needed: the app instances, the proxy and the customers all run inside this process.
import { test } from "node:test";
import assert from "node:assert/strict";
import type { Server } from "node:http";
import type { AddressInfo } from "node:net";
import { startApp } from "./app.ts";
import { proxy } from "./proxy.ts";
import { ask } from "./client.ts";
import { canary, judge } from "./canary.ts";
import { bucket, isOn } from "./flags.ts";

const report = (s: string) => console.log(`  # ${s}`);
const listen = (s: Server) => new Promise<string>((ok) => s.listen(0, "127.0.0.1", () => ok(`http://127.0.0.1:${(s.address() as AddressInfo).port}`)));
async function asks(url: string, n: number) { const out: string[] = []; for (let i = 0; i < n; i++) out.push(await ask(url)); return out; }

test("a 10% canary gets exactly 100 of 1,000 requests", async () => {
  const stable = await Promise.all([1, 2, 3].map(() => startApp("v1", 0)));
  const next = await startApp("v2", 0);
  const p = proxy([]);
  canary(p, stable, next, 10);
  const answers = await asks(await listen(p.server), 1000);
  const v2 = answers.filter((a) => a === "v2").length;
  report(`10% canary: ${v2} of 1000 answered by v2`);
  assert.equal(v2, 100);
  p.server.close(); for (const a of [...stable, next]) await a.stop();
});

test("a broken canary is taken out after 200 requests: 20 failed, against 200 for a full rollout", async () => {
  const stable = await Promise.all([1, 2, 3].map(() => startApp("v1", 0)));
  const broken = await startApp("v2", 0, true);
  const p = proxy([]);
  const url = await listen(p.server);
  canary(p, stable, broken, 10);
  const first = await asks(url, 200);
  const rate = judge(p, stable, first, "v2");
  const after = await asks(url, 800);
  const failed = [...first, ...after].filter((a) => a.includes("FAIL")).length;
  p.set([{ url: broken.url, weight: 1 }]);     // the same release, sent to everyone
  const full = (await asks(url, 200)).filter((a) => a.includes("FAIL")).length;
  report(`broken canary: error rate ${rate}, ${failed} of 1000 failed in all; full rollout: ${full} of 200 failed`);
  assert.equal(rate, 1);
  assert.equal(failed, 20);
  assert.equal(full, 200);
  p.server.close(); for (const a of [...stable, broken]) await a.stop();
});

test("a feature flag at 10% and 50% of 1,000 users, the same answer every time", () => {
  const users = Array.from({ length: 1000 }, (_, i) => `user-${i + 1}`);
  const at10 = users.filter((u) => isOn("new-checkout", u, 10));
  const at50 = users.filter((u) => isOn("new-checkout", u, 50));
  report(`new-checkout: ${at10.length} users at 10%, ${at50.length} at 50%; user-1 is in bucket ${bucket("new-checkout:user-1")}`);
  assert.equal(at10.length, 107);
  assert.equal(at50.length, 509);
  assert.ok(at10.every((u) => at50.includes(u)));                 // raising the percent only adds users
  assert.ok(users.every((u) => isOn("new-checkout", u, 10) === isOn("new-checkout", u, 10)));
});
