// Run through ../shared/with-rabbitmq.sh. sms.ts is lesson 01's, copied here.
import { afterEach, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import amqp from "amqplib";
import { FakeSms } from "./sms.ts";
import { consume, open, orderFanout, publishSms } from "./rabbit.ts";

const url = process.env.AMQP_URL!;
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const phone = (i: number) => "080" + String(i).padStart(8, "0");
const report = (s: string) => console.log(`  # ${s}`);
let admin: { conn: amqp.ChannelModel; ch: amqp.Channel };
const waiting = async (q: string) => (await admin.ch.checkQueue(q)).messageCount;

beforeEach(async () => {
  admin = await open(url);
  for (const q of ["sms", "kitchen"]) await admin.ch.deleteQueue(q);
  await admin.ch.deleteExchange("orders");
  await admin.ch.deleteExchange("menu-updates");
});
afterEach(() => admin.conn.close());

async function fill(n: number) {
  await admin.ch.assertQueue("sms");
  for (let i = 1; i <= n; i++) publishSms(admin.ch, "sms", { phone: phone(i), text: "order received" });
  while ((await waiting("sms")) < n) await sleep(20);
}

test("100 messages and one consumer with manual acks: 100 texts, and the queue is empty", async () => {
  await fill(100);
  const sms = new FakeSms(5);
  const c = await open(url);
  await consume(c.ch, "sms", (s) => sms.send(s.phone, s.text), { ack: "manual", prefetch: 1 });
  while (sms.total() < 100) await sleep(20);
  await sleep(100);
  assert.equal(sms.total(), 100);
  assert.equal(await waiting("sms"), 0);
  await c.conn.close();
});

test("auto ack: the consumer dies after 200 ms, and every message it hadn't sent is lost", async () => {
  await fill(100);
  const sms = new FakeSms(20);
  let alive = true;
  const c = await open(url);
  await consume(c.ch, "sms", async (s) => { if (alive) await sms.send(s.phone, s.text); }, { ack: "auto", prefetch: 0 });
  await sleep(200);
  alive = false;                                            // the process dies
  await c.conn.close();
  await sleep(100);
  report(`auto ack: ${sms.total()} texted, ${await waiting("sms")} still in the queue`);
  assert.ok(sms.total() >= 5 && sms.total() <= 15, `${sms.total()}`);
  assert.equal(await waiting("sms"), 0, "the rest were already counted as done");
});

test("manual ack: the same death puts every unfinished message back in the queue", async () => {
  await fill(100);
  const sms = new FakeSms(20);
  let alive = true;
  const c = await open(url);
  await consume(c.ch, "sms", async (s) => { if (alive) await sms.send(s.phone, s.text); }, { ack: "manual", prefetch: 10 });
  await sleep(200);
  alive = false;
  await c.conn.close();
  await sleep(100);
  const back = await waiting("sms");
  report(`manual ack: ${sms.total()} texted, ${back} back in the queue`);
  assert.ok(sms.total() >= 5 && sms.total() <= 15, `${sms.total()}`);
  assert.ok(sms.total() + back >= 100 && sms.total() + back <= 101, "nothing lost; at most one sent and requeued");
});

async function race(prefetch: number) {
  await admin.ch.assertQueue("sms");
  const slow = new FakeSms(100);
  const fast = new FakeSms(10);
  const a = await open(url);
  const b = await open(url);
  await consume(a.ch, "sms", (s) => slow.send(s.phone, s.text), { ack: "manual", prefetch });
  await consume(b.ch, "sms", (s) => fast.send(s.phone, s.text), { ack: "manual", prefetch });
  const t = performance.now();
  for (let i = 1; i <= 100; i++) publishSms(admin.ch, "sms", { phone: phone(i), text: "order received" });
  while (slow.total() + fast.total() < 100) await sleep(10);
  const ms = performance.now() - t;
  await a.conn.close();
  await b.conn.close();
  report(`prefetch ${prefetch}: slow ${slow.total()}, fast ${fast.total()}, ${ms.toFixed(0)} ms`);
  return { slow: slow.total(), fast: fast.total(), ms };
}

test("no prefetch limit, a slow and a fast consumer: 50 each, and the slow one sets the pace", async () => {
  const r = await race(0);
  assert.equal(r.slow, 50);
  assert.equal(r.fast, 50);
  assert.ok(r.ms >= 5000, `${r.ms}`);
});

test("prefetch 1: the fast consumer takes most of the work, and it's done about 5 times sooner", async () => {
  const r = await race(1);
  assert.ok(r.fast >= 80, `${r.fast}`);
  assert.ok(r.ms < 2000, `${r.ms}`);
});

test("a fanout exchange copies each order to the sms and kitchen queues", async () => {
  await orderFanout(admin.ch);
  for (let i = 1; i <= 3; i++) admin.ch.publish("orders", "", Buffer.from(JSON.stringify({ id: i })));
  await sleep(200);
  assert.equal(await waiting("sms"), 3);
  assert.equal(await waiting("kitchen"), 3);
});

test("publishing to an exchange with no queue bound to it: the messages are dropped without an error", async () => {
  await admin.ch.assertExchange("menu-updates", "fanout");
  const accepted = [1, 2, 3, 4, 5].map((i) => admin.ch.publish("menu-updates", "", Buffer.from(String(i))));
  assert.ok(accepted.every(Boolean), "publish said yes every time");
  await admin.ch.assertQueue("kitchen");
  await admin.ch.bindQueue("kitchen", "menu-updates", "");
  await sleep(200);
  assert.equal(await waiting("kitchen"), 0, "nothing was kept for a queue that didn't exist yet");
});
