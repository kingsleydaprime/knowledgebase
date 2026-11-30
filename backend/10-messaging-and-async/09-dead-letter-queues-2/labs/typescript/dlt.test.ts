// Run through ../shared/with-kafka.sh.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { Kafka, Partitioners, logLevel } from "kafkajs";
import { byError, consumeWithDlt, deadLetters, redrive, type Order } from "./dlt.ts";

const kafka = new Kafka({ clientId: "mama-put", brokers: [process.env.KAFKA_BROKERS!], logLevel: logLevel.NOTHING });
const admin = kafka.admin();
const producer = kafka.producer({ createPartitioner: Partitioners.DefaultPartitioner });
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const report = (s: string) => console.log(`  # ${s}`);
const until = async (ok: () => boolean, ms = 30_000) => {
  for (const t = Date.now(); !ok(); await sleep(100)) if (Date.now() - t > ms) throw new Error("timed out");
};

// 20 orders on one partition. Offsets 5 and 12 have phones written +234…, which the handler doesn't accept yet;
// offset 17 is for a dish that isn't on the menu.
const orders: Order[] = Array.from({ length: 20 }, (_, i) => ({ id: i, phone: "080" + String(i).padStart(8, "0"), dish: "jollof" }));
orders[5].phone = "+2348000000005";
orders[12].phone = "+2348000000012";
orders[17].dish = "ofada stew";
const menu = new Set(["jollof", "egusi", "suya"]);

async function topicOfOrders(topic: string) {
  await admin.createTopics({ topics: [{ topic, numPartitions: 1 }, { topic: `${topic}.dlt`, numPartitions: 1 }],
                             waitForLeaders: true });
  await producer.send({ topic, messages: orders.map((o) => ({ key: o.phone, value: JSON.stringify(o) })) });
}
// The handler: it accepts 11-digit numbers starting with 0, and, once `normalise` is on, +234 numbers too.
const handler = (handled: Set<number>, o: { normalise: boolean }) => async (order: Order) => {
  let phone = order.phone;
  if (o.normalise && phone.startsWith("+234")) phone = "0" + phone.slice(4);
  if (!/^0\d{10}$/.test(phone)) throw new Error("invalid phone number");
  if (!menu.has(order.dish)) throw new Error(`unknown dish: ${order.dish}`);
  handled.add(order.id);
};
const committed = async (groupId: string, topic: string) =>
  Number((await admin.fetchOffsets({ groupId, topics: [topic] }))[0].partitions[0].offset);

before(async () => { await admin.connect(); await producer.connect(); });
after(async () => { await producer.disconnect(); await admin.disconnect(); });

test("no dead-letter topic: the order at offset 5 fails for ever, and the 14 after it wait", async () => {
  await topicOfOrders("orders-stuck");
  const handled = new Set<number>();
  const consumer = kafka.consumer({ groupId: "sms-stuck", retry: { retries: 2 } });
  await consumer.connect();
  await consumer.subscribe({ topic: "orders-stuck", fromBeginning: true });
  const handle = handler(handled, { normalise: false });
  await consumer.run({ eachMessage: async ({ message }) => handle(JSON.parse(message.value!.toString())) });
  await sleep(8000);
  await consumer.disconnect();
  const at = await committed("sms-stuck", "orders-stuck");
  report(`stuck: handled ${[...handled].sort((a, b) => a - b).join(",")}; committed offset ${at}`);
  assert.deepEqual([...handled].sort((a, b) => a - b), [0, 1, 2, 3, 4]);
  assert.ok(at <= 5, `${at}`);
});

test("with a dead-letter topic: 17 orders handled, 3 set aside with their reason and origin, nothing waiting", async () => {
  await topicOfOrders("orders");
  const handled = new Set<number>();
  const consumer = await consumeWithDlt(kafka, producer, "sms", "orders", handler(handled, { normalise: false }), 3);
  await until(() => handled.size === 17);
  await sleep(6000);                                        // let the group commit
  await consumer.disconnect();
  assert.equal(await committed("sms", "orders"), 20, "the consumer got to the end");
  const letters = await deadLetters(kafka, "orders", 3);
  report(`dead letters: ${letters.map((l) => `${l.from} ${l.error}`).join("; ")}`);
  assert.deepEqual(letters.map((l) => l.from), ["orders/0@5", "orders/0@12", "orders/0@17"]);
  assert.deepEqual(byError(letters), { "invalid phone number": 2, "unknown dish: ofada stew": 1 });
});

test("redrive after the fix: the 2 phone numbers go back and are handled; the ofada stew order stays", async () => {
  const handled = new Set<number>();
  const fixedHandler = handler(handled, { normalise: true });
  const consumer = await consumeWithDlt(kafka, producer, "sms", "orders", fixedHandler, 3); // carries on from 20
  const letters = await deadLetters(kafka, "orders", 3);
  const sent = await redrive(producer, "orders", letters, (l) => l.error === "invalid phone number");
  assert.equal(sent, 2);
  await until(() => handled.size === 2);
  await consumer.disconnect();
  assert.deepEqual([...handled].sort((a, b) => a - b), [5, 12]);
  const ends = await admin.fetchTopicOffsets("orders");
  assert.equal(Number(ends[0].high), 22, "redriven orders went to the end, as offsets 20 and 21");
});
