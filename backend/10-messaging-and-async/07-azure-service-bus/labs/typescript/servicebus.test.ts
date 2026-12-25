// Run through ../shared/with-servicebus.sh, which starts the emulator with the queues and topic in
// ../shared/servicebus-config.json: sms, orders (sessions), payments (duplicate detection), reminders,
// and the topic order-events with subscriptions sms (everything) and yaba-kitchen (area = 'yaba').
import { after, test } from "node:test";
import assert from "node:assert/strict";
import { connect, handleOne, readSession, remindAt } from "./servicebus.ts";

const client = connect(process.env.SERVICEBUS_CONNECTION!);
after(() => client.close());
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const report = (s: string) => console.log(`  # ${s}`);
const phone = (i: number) => "080" + String(i).padStart(8, "0");
const send = async (queue: string, messages: any[]) => {
  const s = client.createSender(queue);
  await s.sendMessages(messages);
  await s.close();
};
const drain = async (queue: string, sub?: string) => {
  const r = sub ? client.createReceiver(queue, sub) : client.createReceiver(queue);
  const got = await r.receiveMessages(100, { maxWaitTimeInMs: 2000 });
  for (const m of got) await r.completeMessage(m);
  await r.close();
  return got;
};

test("a text that succeeds is completed, and the queue is empty", async () => {
  await send("sms", [{ body: { phone: phone(1), text: "order received" } }]);
  const r = client.createReceiver("sms");
  assert.equal((await handleOne(r, async () => {})).result, "done");
  assert.equal((await handleOne(r, async () => {})).result, "nothing");
  await r.close();
});

test("a text that always fails: delivered 3 times, then moved to the dead-letter sub-queue", async () => {
  await send("sms", [{ body: { phone: "not a phone", text: "order received" } }]);
  const r = client.createReceiver("sms");
  const fail = async () => { throw new Error("invalid phone number"); };
  const counts = [];
  for (let i = 0; i < 3; i++) counts.push((await handleOne(r, fail)).deliveryCount);
  report(`delivery counts: ${counts}`);
  assert.deepEqual(counts, [0, 1, 2], "deliveries before this one");
  assert.equal((await handleOne(r, fail)).result, "nothing", "no fourth delivery");
  await r.close();
  const dlq = client.createReceiver("sms", { subQueueType: "deadLetter" });
  const [dead] = await dlq.receiveMessages(1, { maxWaitTimeInMs: 2000 });
  report(`dead-lettered: ${dead?.deadLetterReason}`);
  assert.equal(dead.body.phone, "not a phone");
  assert.equal(dead.deadLetterReason, "MaxDeliveryCountExceeded");
  await dlq.completeMessage(dead);
  await dlq.close();
});

test("a lock that isn't renewed: after 5 seconds the message is delivered again", async () => {
  await send("sms", [{ body: { phone: phone(2), text: "order received" } }]);
  const a = client.createReceiver("sms", { maxAutoLockRenewalDurationInMs: 0 });
  const [held] = await a.receiveMessages(1, { maxWaitTimeInMs: 2000 });
  assert.equal(held.deliveryCount, 0);
  const b = client.createReceiver("sms");
  assert.equal((await b.receiveMessages(1, { maxWaitTimeInMs: 1000 })).length, 0, "locked to a");
  await sleep(5500);
  const [again] = await b.receiveMessages(1, { maxWaitTimeInMs: 2000 });
  assert.equal(again.deliveryCount, 1);
  await b.completeMessage(again);
  await a.close();
  await b.close();
});

test("by default the SDK renews the lock: 7 seconds later the message is still a's", async () => {
  await send("sms", [{ body: { phone: phone(4), text: "order received" } }]);
  const a = client.createReceiver("sms");
  const [held] = await a.receiveMessages(1, { maxWaitTimeInMs: 2000 });
  const b = client.createReceiver("sms");
  await sleep(6000);
  assert.equal((await b.receiveMessages(1, { maxWaitTimeInMs: 1000 })).length, 0, "past the 5-second lock, and still locked");
  await a.completeMessage(held);
  await a.close();
  await b.close();
});

test("sessions: one receiver gets one customer's 4 events, in order; the next gets another customer", async () => {
  const messages = [];
  for (let seq = 1; seq <= 4; seq++)
    for (let i = 1; i <= 3; i++) messages.push({ body: { phone: phone(i), seq }, sessionId: phone(i) });
  await send("orders", messages);
  const first = await readSession(client, "orders", 10);
  const second = await readSession(client, "orders", 10);
  report(`sessions: ${first.sessionId} got seqs ${first.bodies.map((b) => b.seq)}, then ${second.sessionId}`);
  assert.deepEqual(first.bodies.map((b) => b.seq), [1, 2, 3, 4]);
  assert.ok(first.bodies.every((b) => b.phone === first.sessionId));
  assert.notEqual(second.sessionId, first.sessionId);
  await readSession(client, "orders", 10);                  // the third customer, to leave the queue empty
});

test("a topic with two subscriptions: sms gets all 6 events, yaba-kitchen only the 3 from Yaba", async () => {
  const areas = ["yaba", "ikeja", "yaba", "lekki", "yaba", "ikeja"];
  await send("order-events", areas.map((area, i) => ({ body: { id: i + 1 }, applicationProperties: { area } })));
  assert.equal((await drain("order-events", "sms")).length, 6);
  assert.equal((await drain("order-events", "yaba-kitchen")).length, 3);
});

test("a reminder scheduled 3 seconds ahead: invisible at first, delivered after", async () => {
  await remindAt(client, "reminders", { phone: phone(3), text: "your food is ready" }, new Date(Date.now() + 3000));
  const r = client.createReceiver("reminders");
  assert.equal((await r.receiveMessages(1, { maxWaitTimeInMs: 1000 })).length, 0);
  await sleep(2500);
  const [m] = await r.receiveMessages(1, { maxWaitTimeInMs: 3000 });
  assert.equal(m.body.text, "your food is ready");
  await r.completeMessage(m);
  await r.close();
});

test("duplicate detection: the same payment sent twice with one messageId is delivered once", async () => {
  await send("payments", [{ body: { order: 42, kobo: 250000 }, messageId: "pay-order-42" }]);
  await send("payments", [{ body: { order: 42, kobo: 250000 }, messageId: "pay-order-42" }]); // a retry
  assert.equal((await drain("payments")).length, 1);
});
