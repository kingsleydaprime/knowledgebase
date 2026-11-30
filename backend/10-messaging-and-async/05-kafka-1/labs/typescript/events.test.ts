// Run through ../shared/with-kafka.sh.
import { after, before, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import type { Producer } from "kafkajs";
import { connect, producer, publish, readAll, type OrderEvent, type Read } from "./events.ts";

const kafka = connect([process.env.KAFKA_BROKERS!]);
const admin = kafka.admin();
let p: Producer;
let topic = "";
let n = 0;
const report = (s: string) => console.log(`  # ${s}`);
const phone = (i: number) => "080" + String(i).padStart(8, "0");

// 25 customers, 12 events each, sent in the order they happen: everyone's 1st event, then everyone's 2nd …
const events: OrderEvent[] = [];
for (let seq = 1; seq <= 12; seq++)
  for (let i = 1; i <= 25; i++) events.push({ phone: phone(i), seq, type: seq === 1 ? "placed" : "updated", kobo: 250000 });

before(async () => { await admin.connect(); p = await producer(kafka); });
after(async () => { await p.disconnect(); await admin.disconnect(); });
beforeEach(async () => {
  topic = `orders-${++n}`;
  await admin.createTopics({ topics: [{ topic, numPartitions: 3 }], waitForLeaders: true });
});

const byPhone = (reads: Read[]) => {
  const m = new Map<string, Read[]>();
  for (const r of reads) m.set(r.event.phone, [...(m.get(r.event.phone) ?? []), r]);
  return m;
};

test("keyed by phone: each customer's 12 events sit in one partition, in order; the split is 120, 120, 60", async () => {
  await publish(p, topic, events, true);
  const reads = await readAll(kafka, topic, `read-${topic}`, 300);
  for (const [, rs] of byPhone(reads)) {
    assert.equal(new Set(rs.map((r) => r.partition)).size, 1, "one partition");
    const seqs = rs.sort((a, b) => a.offset - b.offset).map((r) => r.event.seq);
    assert.deepEqual(seqs, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], "in the order sent");
  }
  const sizes = [0, 1, 2].map((q) => reads.filter((r) => r.partition === q).length);
  report(`partition sizes ${sizes.join(", ")}`);
  assert.deepEqual(sizes, [120, 120, 60], "murmur2 of the 25 phones, modulo 3: 10, 10 and 5 customers");
});

test("no key: each customer's events are spread over all 3 partitions", async () => {
  await publish(p, topic, events, false);
  const reads = await readAll(kafka, topic, `read-${topic}`, 300);
  const spread = [...byPhone(reads).values()].filter((rs) => new Set(rs.map((r) => r.partition)).size === 3).length;
  const sizes = [0, 1, 2].map((q) => reads.filter((r) => r.partition === q).length);
  report(`no key: partition sizes ${sizes.join(", ")}, ${spread} of 25 customers in all 3`);
  assert.equal(spread, 25);
  assert.deepEqual(sizes, [100, 100, 100], "one partition after another");
});

test("reading doesn't remove: a second group reads all 300 again, and the end offsets add up to 300", async () => {
  await publish(p, topic, events, true);
  assert.equal((await readAll(kafka, topic, `first-${topic}`, 300)).length, 300);
  assert.equal((await readAll(kafka, topic, `second-${topic}`, 300)).length, 300);
  const ends = await admin.fetchTopicOffsets(topic);
  assert.equal(ends.reduce((s, o) => s + Number(o.high), 0), 300);
});

test("offsets count from 0 in each partition, with no gaps", async () => {
  await publish(p, topic, events, true);
  const reads = await readAll(kafka, topic, `read-${topic}`, 300);
  for (const q of [0, 1, 2]) {
    const offs = reads.filter((r) => r.partition === q).map((r) => r.offset).sort((a, b) => a - b);
    assert.deepEqual(offs, offs.map((_, i) => i));
  }
});
