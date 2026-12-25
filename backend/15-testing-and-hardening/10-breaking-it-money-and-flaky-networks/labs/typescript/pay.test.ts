// Run through ../shared/with-postgres.sh.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { connect } from "node:net";
import type { AddressInfo } from "node:net";
import pg from "pg";
import { fakeProvider, payApi } from "./pay.ts";

const db = new pg.Pool({ max: 20 });
const schema = readFileSync(new URL("pay.sql", import.meta.url), "utf8");
const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
beforeEach(() => db.query(`DROP TABLE IF EXISTS payments, orders; ${schema}`));
after(() => db.end());

async function start(o: { idempotent: boolean; stopOnDisconnect: boolean }) {
  const provider = fakeProvider(200);
  const s = payApi(db, provider, o);
  await new Promise<void>((ok) => s.listen(0, "127.0.0.1", () => ok()));
  const port = (s.address() as AddressInfo).port;
  const pay = (order: number, key?: string, signal?: AbortSignal) =>
    fetch(`http://127.0.0.1:${port}/orders/${order}/pay`, { method: "POST", signal, headers: key ? { "idempotency-key": key } : {} })
      .then((r) => r.json(), () => ({ status: "connection dropped" }));
  return { provider, pay, port, close: () => s.close() };
}
const orderStatus = async (id: number) => (await db.query("SELECT status FROM orders WHERE id = $1", [id])).rows[0].status;

test("a double tap on Pay: two charges without a key, one with", async () => {
  const plain = await start({ idempotent: false, stopOnDisconnect: false });
  await Promise.all([plain.pay(1), plain.pay(1)]);
  plain.close();
  const keyed = await start({ idempotent: true, stopOnDisconnect: false });
  const answers = await Promise.all([keyed.pay(2, "checkout-2"), keyed.pay(2, "checkout-2")]);
  keyed.close();
  report(`double tap: ${plain.provider.charges.length} charges without a key; ${keyed.provider.charges.length} with, answers ${JSON.stringify(answers)}`);
  assert.equal(plain.provider.charges.length, 2);
  assert.equal(keyed.provider.charges.length, 1);
  assert.ok(answers.every((a: any) => a.status === "paid"));
});

test("refreshing while paying: the repeat waits for the first attempt and gets its answer", async () => {
  const a = await start({ idempotent: true, stopOnDisconnect: false });
  const first = a.pay(3, "checkout-3");
  await sleep(50);                                   // the customer refreshes 50 ms in
  const again = await a.pay(3, "checkout-3");
  await first;
  a.close();
  report(`refresh mid-payment: ${a.provider.charges.length} charge; the refresh got ${JSON.stringify(again)}`);
  assert.equal(a.provider.charges.length, 1);
  assert.deepEqual(again, { status: "paid", repeat: true });
});

test("the connection drops after the charge started: stopping leaves money taken and the order unpaid; carrying on doesn't", async () => {
  const results: Record<string, { charges: number; order: string }> = {};
  for (const [name, o, order] of [["stops on disconnect", { idempotent: false, stopOnDisconnect: true }, 1],
                                   ["carries on", { idempotent: true, stopOnDisconnect: false }, 4]] as const) {
    const a = await start(o);
    const ctl = new AbortController();
    const p = a.pay(order, "checkout-x", ctl.signal);
    await sleep(50);
    ctl.abort();                                     // the bus goes into a tunnel
    await p;
    await sleep(400);
    results[name] = { charges: a.provider.charges.length, order: await orderStatus(order) };
    a.close();
  }
  report(`dropped connection: ${Object.entries(results).map(([n, r]) => `${n}: ${r.charges} charge, order ${r.order}`).join("; ")}`);
  assert.deepEqual(results["stops on disconnect"], { charges: 1, order: "unpaid" });
  assert.deepEqual(results["carries on"], { charges: 1, order: "paid" });
});

test("a client that sends its headers too slowly is cut off after 2 seconds", async () => {
  const a = await start({ idempotent: true, stopOnDisconnect: false });
  const sock = connect(a.port, "127.0.0.1");
  sock.on("error", () => {});   // our next write can land just after the server hangs up
  const t = performance.now();
  sock.write("POST /orders/1/pay HTTP/1.1\r\nHost: x\r\n");   // and then nothing more
  const keepAlive = setInterval(() => sock.write("X-Slow: 1\r\n"), 500);
  await new Promise((ok) => sock.on("close", ok));
  clearInterval(keepAlive);
  const ms = performance.now() - t;
  a.close();
  report(`slow headers: server closed the connection after ${(ms / 1000).toFixed(1)} s`);
  assert.ok(ms >= 1500 && ms < 4000, `${ms}`);
});
