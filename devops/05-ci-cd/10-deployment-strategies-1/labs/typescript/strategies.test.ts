// No services needed: the app instances, the proxy and the customers all run inside this process.
import { test } from "node:test";
import assert from "node:assert/strict";
import type { Server } from "node:http";
import type { AddressInfo } from "node:net";
import { startApp } from "./app.ts";
import { proxy } from "./proxy.ts";
import { traffic } from "./client.ts";
import { recreate, rolling } from "./strategies.ts";

const BOOT_MS = 1000;
const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const listen = (s: Server) => new Promise<string>((ok) => s.listen(0, "127.0.0.1", () => ok(`http://127.0.0.1:${(s.address() as AddressInfo).port}`)));

async function setUp() {
  const v1 = await Promise.all([1, 2, 3].map(() => startApp("v1", 0)));
  const p = proxy(v1.map((a) => ({ url: a.url, weight: 1 })));
  return { v1, p, url: await listen(p.server) };
}

test("recreate: about 50 requests fail while v2 boots", async () => {
  const { v1, p, url } = await setUp();
  const t = traffic(url);
  await sleep(300);
  const v2 = await recreate(p, v1, "v2", BOOT_MS);
  await sleep(300);
  await t.stop();
  const failed = t.answers.filter((a) => a === "FAIL").length;
  report(`recreate: ${failed} of ${t.answers.length} failed; last answer ${t.answers.at(-1)}`);
  assert.ok(failed >= 30 && failed <= 70, `${failed}`);
  assert.equal(t.answers.at(-1), "v2");
  p.server.close(); for (const a of v2) await a.stop();
});

test("rolling: none fail, but v1 and v2 answer side by side for about 2 seconds", async () => {
  const { v1, p, url } = await setUp();
  const t = traffic(url);
  await sleep(300);
  const start = performance.now();
  const v2 = await rolling(p, v1, "v2", BOOT_MS);
  const took = performance.now() - start;
  await sleep(300);
  await t.stop();
  const failed = t.answers.filter((a) => a.includes("FAIL")).length;
  const firstV2 = t.answers.indexOf("v2");
  const v1After = t.answers.slice(firstV2).filter((a) => a === "v1").length;
  report(`rolling: ${failed} failed in ${t.answers.length}; ${v1After} v1 answers after the first v2; took ${took.toFixed(0)} ms`);
  assert.equal(failed, 0);
  assert.ok(v1After > 0, `${v1After}`);
  assert.ok(took >= 2900 && took < 4000, `${took}`);
  assert.equal(t.answers.at(-1), "v2");
  p.server.close(); for (const a of v2) await a.stop();
});
