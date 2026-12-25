// Run through ../shared/with-rabbitmq.sh, which gives RABBIT_CONTAINER and RUNNER so the test can restart the broker.
import { beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import amqp from "amqplib";
import { declareSms, orderTopics, publish, publishConfirmed } from "./reliable.ts";

const url = process.env.AMQP_URL!;
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const phone = (i: number) => "080" + String(i).padStart(8, "0");
const report = (s: string) => console.log(`  # ${s}`);
const texts = (n: number) => Array.from({ length: n }, (_, i) => ({ phone: phone(i + 1), text: "order received" }));

async function connect() {
  for (let i = 0; ; i++) {
    try {
      const conn = await amqp.connect(url);
      return { conn, ch: await conn.createChannel() };
    } catch (e) {
      if (i > 60) throw e;
      await sleep(500);                                     // the broker is still starting
    }
  }
}
async function waiting(q: string) {
  const { conn, ch } = await connect();
  try { return (await ch.checkQueue(q)).messageCount; } finally { await conn.close(); }
}
// How many times the broker has finished starting, from its log. It accepts connections a little before that, and a
// quorum queue made in between may not survive the next restart.
function startups() {
  const r = spawnSync(process.env.RUNNER!, ["logs", process.env.RABBIT_CONTAINER!], { encoding: "utf8", maxBuffer: 2 ** 26 });
  return (r.stdout + r.stderr).split("Server startup complete").length - 1;
}
async function restartBroker() {
  const before = startups();
  execFileSync(process.env.RUNNER!, ["restart", process.env.RABBIT_CONTAINER!]);
  for (let i = 0; startups() === before; i++) {
    if (i > 180) throw new Error("the broker didn't finish starting in 90 seconds");
    await sleep(500);
  }
  await sleep(2000);                                        // let its queues recover
}

beforeEach(async () => {
  const { conn, ch } = await connect();
  for (const q of ["sms", "audit", "yaba-kitchen"]) await ch.deleteQueue(q);
  await conn.close();
});

async function survives(kind: "classic" | "quorum", persistent: boolean) {
  const { conn, ch } = await connect();
  await declareSms(ch, kind);
  for (const m of texts(100)) publish(ch, m, persistent);
  await sleep(500);
  await conn.close();
  await restartBroker();
  const left = await waiting("sms");
  report(`${kind} queue, persistent ${persistent}: ${left} of 100 after a restart`);
  return left;
}

test("a classic durable queue keeps itself through a restart, but not messages published without persistent", async () => {
  assert.equal(await survives("classic", false), 0);
});

test("the same queue with persistent messages keeps all 100", async () => {
  assert.equal(await survives("classic", true), 100);
});

test("a quorum queue keeps all 100, whatever the publisher asked for", async () => {
  assert.equal(await survives("quorum", false), 100);
});

test("a full queue refusing new messages: without confirms the publisher can't tell", async () => {
  const { conn, ch } = await connect();
  await ch.assertQueue("sms", { durable: true, arguments: { "x-max-length": 10, "x-overflow": "reject-publish" } });
  const said = texts(100).map((m) => publish(ch, m, true));
  await sleep(500);
  assert.ok(said.every(Boolean), "publish returned true 100 times");
  assert.equal(await waiting("sms"), 10, "90 were dropped");
  await conn.close();
});

test("with publisher confirms, the same 100 come back as 10 acked and 90 refused", async () => {
  const conn = await amqp.connect(url);
  const ch = await conn.createConfirmChannel();
  await ch.assertQueue("sms", { durable: true, arguments: { "x-max-length": 10, "x-overflow": "reject-publish" } });
  const r = await publishConfirmed(ch, "sms", texts(100));
  report(`confirms: ${r.acked} acked, ${r.refused.length} refused, first refused ${r.refused[0]?.phone}`);
  assert.equal(r.acked, 10);
  assert.equal(r.refused.length, 90);
  assert.equal(r.refused[0].phone, phone(11), "we know exactly which ones to send again");
  await conn.close();
});

test("topic routing: 7 order events reach sms 3 times, audit 7 and the Yaba kitchen 3", async () => {
  const { conn, ch } = await connect();
  await orderTopics(ch);
  const keys = ["order.placed.yaba", "order.placed.ikeja", "order.placed.lekki", "order.cancelled.yaba",
                "order.cancelled.ikeja", "order.refunded.yaba", "order.placed.yaba.express"];
  for (const k of keys) ch.publish("order-events", k, Buffer.from(k));
  await sleep(500);
  await conn.close();
  assert.equal(await waiting("sms"), 3, "order.placed.* needs exactly 3 words");
  assert.equal(await waiting("audit"), 7);
  assert.equal(await waiting("yaba-kitchen"), 3, "*.*.yaba misses the 4-word key");
});
