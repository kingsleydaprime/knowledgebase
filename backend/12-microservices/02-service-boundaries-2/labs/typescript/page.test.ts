// No services needed: the four "services" are HTTP servers inside this process.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { mamaPut } from "./fakes.ts";
import { pageChatty, pageDegrading, pageParallel } from "./page.ts";

const MS = 15;
const report = (s: string) => console.log(`  # ${s}`);
let mp: Awaited<ReturnType<typeof mamaPut>>;
let urls: { orders: string; menu: string; payments: string; customers: string };
const timed = async (f: () => Promise<unknown>) => { const t = performance.now(); await f(); return performance.now() - t; };
const calls = () => Object.values(mp).reduce((n, s) => n + s.state.calls, 0);

before(async () => {
  mp = await mamaPut(MS);
  urls = { orders: mp.orders.url, menu: mp.menu.url, payments: mp.payments.url, customers: mp.customers.url };
  await pageParallel(urls, 512);   // warm up
});
after(() => { for (const s of Object.values(mp)) s.close(); });

test("chatty: 7 calls one after another; coarse and parallel: 4 calls, 2 deep", async () => {
  let c = calls();
  await pageChatty(urls, 512);
  const chattyCalls = calls() - c;
  c = calls();
  await pageParallel(urls, 512);
  const parallelCalls = calls() - c;
  // Best of 5, taking turns: other programs on the machine can slow any single run.
  let chatty = Infinity, parallel = Infinity;
  for (let i = 0; i < 5; i++) {
    chatty = Math.min(chatty, await timed(() => pageChatty(urls, 512)));
    parallel = Math.min(parallel, await timed(() => pageParallel(urls, 512)));
  }
  report(`chatty: ${chattyCalls} calls, ${chatty.toFixed(0)} ms; coarse and parallel: ${parallelCalls} calls, ${parallel.toFixed(0)} ms`);
  assert.equal(chattyCalls, 7);
  assert.equal(parallelCalls, 4);
  assert.ok(chatty >= 7 * MS, `${chatty}`);
  assert.ok(parallel < 3 * MS + 10, `${parallel}`);
  assert.deepEqual(await pageChatty(urls, 512), await pageParallel(urls, 512));
});

test("payments down: the plain page fails; the degrading page shows the payment as unknown", async () => {
  mp.payments.state.down = true;
  await assert.rejects(pageParallel(urls, 512));
  const page = await pageDegrading(urls, 512);
  mp.payments.state.down = false;
  report(`payments down: degrading page ${JSON.stringify(page)}`);
  assert.equal(page.payment, "unknown");
  assert.deepEqual(page.dishes, ["jollof", "egusi", "suya", "moi moi"]);
});

test("orders down: no version can show the page, because the order is the page", async () => {
  mp.orders.state.down = true;
  await assert.rejects(pageDegrading(urls, 512));
  mp.orders.state.down = false;
});
