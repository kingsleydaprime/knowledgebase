// Run through ../shared/with-rabbitmq.sh. sms.ts is lesson 01's, copied here.
import { afterEach, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import amqp from "amqplib";
import { FakeSms } from "./sms.ts";
import { Permanent, consumeSorting, deathReason, declareWithDeadLetters, type Sms } from "./deadletter.ts";

const url = process.env.AMQP_URL!;
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const report = (s: string) => console.log(`  # ${s}`);
const phone = (i: number) => "080" + String(i).padStart(8, "0");
let conn: amqp.ChannelModel;
let ch: amqp.Channel;

beforeEach(async () => {
  conn = await amqp.connect(url);
  ch = await conn.createChannel();
  for (const q of ["sms", "sms.dead"]) await ch.deleteQueue(q);
});
afterEach(() => conn.close());

// 1 bad text first, then 9 good ones.
const batch: Sms[] = [{ phone: "not a phone", text: "order received" },
  ...Array.from({ length: 9 }, (_, i) => ({ phone: phone(i + 1), text: "order received" }))];
const publishAll = () => { for (const m of batch) ch.sendToQueue("sms", Buffer.from(JSON.stringify(m))); };

// A handler with a temporary-looking failure for the bad phone: it throws a plain Error, so it's retried.
function handlerFor(sms: FakeSms, calls: Map<string, number>, permanent: boolean) {
  return async (m: Sms) => {
    calls.set(m.phone, (calls.get(m.phone) ?? 0) + 1);
    if (!/^0\d{10}$/.test(m.phone)) throw permanent ? new Permanent("invalid phone number") : new Error("send failed");
    await sms.send(m.phone, m.text);
  };
}

test("a classic queue, reject with requeue: the bad text comes back for ever, and the 9 behind it wait", async () => {
  await ch.assertQueue("sms");
  publishAll();
  const sms = new FakeSms(5);
  const calls = new Map<string, number>();
  const c = await conn.createChannel();
  await consumeSorting(c, "sms", handlerFor(sms, calls, false));
  await sleep(1000);
  await c.close();
  report(`classic: bad text tried ${calls.get("not a phone")} times in 1 second, ${sms.total()} good texts sent`);
  assert.ok(calls.get("not a phone")! > 100, "a redelivery loop");
  assert.ok(sms.total() < 9, "the good ones are stuck behind it");
});

test("a quorum queue with no settings: RabbitMQ 4's default delivery limit of 20 drops the bad text", async () => {
  await ch.assertQueue("sms", { durable: true, arguments: { "x-queue-type": "quorum" } });
  publishAll();
  const sms = new FakeSms(5);
  const calls = new Map<string, number>();
  const c = await conn.createChannel();
  await consumeSorting(c, "sms", handlerFor(sms, calls, false));
  await sleep(2000);
  await c.close();
  report(`quorum default: bad text tried ${calls.get("not a phone")} times, ${sms.total()} good texts`);
  assert.equal(calls.get("not a phone"), 21, "the first delivery and 20 returns");
  assert.equal(sms.total(), 9);
  assert.equal((await ch.checkQueue("sms")).messageCount, 0, "and the bad one is simply gone");
});

test("delivery limit 3 with a dead-letter exchange: 4 tries, then the bad text waits in sms.dead", async () => {
  await declareWithDeadLetters(ch, 3);
  publishAll();
  const sms = new FakeSms(5);
  const calls = new Map<string, number>();
  const c = await conn.createChannel();
  await consumeSorting(c, "sms", handlerFor(sms, calls, false));
  await sleep(1500);
  await c.close();
  const dead = await ch.get("sms.dead");
  assert.ok(dead);
  report(`limit 3: tried ${calls.get("not a phone")} times, dead-lettered for ${deathReason(dead)}`);
  assert.equal(calls.get("not a phone"), 4);
  assert.equal(sms.total(), 9);
  assert.equal(JSON.parse(dead.content.toString()).phone, "not a phone");
  assert.equal(deathReason(dead), "delivery_limit");
});

test("the trap: nack with requeue doesn't count towards the limit, so the bad text comes back for ever", async () => {
  await declareWithDeadLetters(ch, 3);
  publishAll();
  let tries = 0;
  const c = await conn.createChannel();
  await c.prefetch(1);
  await c.consume("sms", (msg) => {
    if (!msg) return;
    if (JSON.parse(msg.content.toString()).phone !== "not a phone") return c.ack(msg);
    tries++;
    c.nack(msg, false, true);
  });
  await sleep(1000);
  const dead = await ch.get("sms.dead");
  await c.close();
  report(`limit 3, but nack: tried ${tries} times in 1 second, dead-lettered: ${dead !== false}`);
  assert.ok(tries > 20, "far past the limit of 3");
  assert.equal(dead, false, "and nothing in sms.dead");
});

test("a Permanent error: rejected on the first try, straight to sms.dead", async () => {
  await declareWithDeadLetters(ch, 3);
  publishAll();
  const sms = new FakeSms(5);
  const calls = new Map<string, number>();
  const c = await conn.createChannel();
  await consumeSorting(c, "sms", handlerFor(sms, calls, true));
  await sleep(1000);
  await c.close();
  const dead = await ch.get("sms.dead");
  assert.ok(dead);
  assert.equal(calls.get("not a phone"), 1);
  assert.equal(sms.total(), 9);
  assert.equal(deathReason(dead), "rejected");
});
