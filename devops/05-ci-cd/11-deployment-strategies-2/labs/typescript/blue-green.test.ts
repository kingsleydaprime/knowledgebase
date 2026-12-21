// No services needed: the app instances, the proxy and the customers all run inside this process.
import { test } from "node:test";
import assert from "node:assert/strict";
import type { Server } from "node:http";
import type { AddressInfo } from "node:net";
import { startApp, type App } from "./app.ts";
import { proxy } from "./proxy.ts";
import { ask, traffic } from "./client.ts";
import { blueGreen, flip } from "./blue-green.ts";

const BOOT_MS = 1000;
const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const listen = (s: Server) => new Promise<string>((ok) => s.listen(0, "127.0.0.1", () => ok(`http://127.0.0.1:${(s.address() as AddressInfo).port}`)));
const healthy = async (a: App) => !(await ask(a.url)).includes("FAIL");

async function setUp() {
  const blue = await Promise.all([1, 2, 3].map(() => startApp("v1", 0)));
  const p = proxy(blue.map((a) => ({ url: a.url, weight: 1 })));
  return { blue, p, url: await listen(p.server) };
}

test("blue-green: none fail, and every answer after the flip is v2", async () => {
  const { blue, p, url } = await setUp();
  const t = traffic(url);
  await sleep(300);
  const green = await blueGreen(p, blue, "v2", BOOT_MS, healthy);
  await sleep(300);
  await t.stop();
  const failed = t.answers.filter((a) => a.includes("FAIL")).length;
  const firstV2 = t.answers.indexOf("v2");
  const v1After = t.answers.slice(firstV2).filter((a) => a === "v1").length;
  report(`blue-green: ${failed} failed in ${t.answers.length}; ${v1After} v1 answers after the first v2`);
  assert.equal(failed, 0);
  assert.equal(v1After, 0);
  p.server.close(); for (const a of [...blue, ...green]) await a.stop();
});

test("going back is one flip: v1 again in milliseconds, against a full redeploy of 1 second", async () => {
  const { blue, p, url } = await setUp();
  const green = await blueGreen(p, blue, "v2", BOOT_MS, healthy);
  assert.equal(await ask(url), "v2");
  const t = performance.now();
  flip(p, blue);
  const back = await ask(url);
  const ms = performance.now() - t;
  report(`rollback by flip: answered ${back} after ${ms.toFixed(0)} ms`);
  assert.equal(back, "v1");
  assert.ok(ms < 100, `${ms}`);
  p.server.close(); for (const a of [...blue, ...green]) await a.stop();
});

test("a broken green fails its check, and customers never see it", async () => {
  const { blue, p, url } = await setUp();
  const t = traffic(url);
  await sleep(300);
  const broken = (v: string, ms: number) => startApp(v, ms, true);
  // The same deploy, but every green instance answers every request with a 500.
  await assert.rejects(blueGreen(p, blue, "v2", BOOT_MS, healthy, broken));
  await sleep(300);
  await t.stop();
  const notV1 = t.answers.filter((a) => a !== "v1").length;
  report(`broken green: ${t.answers.length} answers, ${notV1} that weren't a working v1`);
  assert.equal(notV1, 0);
  p.server.close(); for (const a of blue) await a.stop();
});
