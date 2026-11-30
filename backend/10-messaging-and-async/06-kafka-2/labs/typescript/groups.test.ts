// Run through ../shared/with-kafka.sh.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { Kafka, Partitioners, logLevel } from "kafkajs";
import { member, reader, type Event } from "./groups.ts";

const kafka = new Kafka({ clientId: "mama-put", brokers: [process.env.KAFKA_BROKERS!], logLevel: logLevel.NOTHING });
const admin = kafka.admin();
const producer = kafka.producer({ createPartitioner: Partitioners.DefaultPartitioner });
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const report = (s: string) => console.log(`  # ${s}`);
const phone = (i: number) => "080" + String(i).padStart(8, "0");
const until = async (ok: () => boolean, ms = 60_000) => {
  for (const t = Date.now(); !ok(); await sleep(100)) if (Date.now() - t > ms) throw new Error("timed out");
};

before(async () => { await admin.connect(); await producer.connect(); });
after(async () => { await producer.disconnect(); await admin.disconnect(); });

async function topicWith(topic: string, partitions: number, n: number) {
  await admin.createTopics({ topics: [{ topic, numPartitions: partitions }], waitForLeaders: true });
  const messages = Array.from({ length: n }, (_, i) => {
    const e: Event = { phone: phone((i % 25) + 1), seq: i, kobo: 100_000 + (i % 7) * 50_000 };
    return { key: e.phone, value: JSON.stringify(e) };
  });
  await producer.send({ topic, messages });
}

test("members joining one by one: 3 partitions shared 3, then 2+1, then 1+1+1, then 1+1+1 with one idle", async () => {
  await topicWith("orders-group", 3, 30);
  const members = [];
  const shares: string[] = [];
  for (let k = 1; k <= 4; k++) {
    members.push(await member(kafka, "kitchen", "orders-group", async () => {}));
    await until(() => members.reduce((s, m) => s + m.assigned.length, 0) === 3 &&
                      members.filter((m) => m.assigned.length > 0).length === Math.min(k, 3));
    const sizes = members.map((m) => m.assigned.length).sort((a, b) => b - a);
    shares.push(sizes.join("+"));
  }
  report(`shares as members join: ${shares.join(", ")}`);
  assert.deepEqual(shares, ["3", "2+1", "1+1+1", "1+1+1+0"]);
  for (const m of members) await m.consumer.disconnect();
});

async function crashAndRestart(commit: "after" | "before") {
  const topic = `receipts-${commit}`;
  await topicWith(topic, 1, 100);
  const handled = new Map<number, number>();
  const handle = async (_: Event, offset: number) => { handled.set(offset, (handled.get(offset) ?? 0) + 1); };
  const first = await reader(kafka, `sms-${commit}`, topic, handle, { commit, every: 25, crashAt: 60 });
  await until(() => handled.size >= 60);
  await sleep(500);
  await first.disconnect();
  const second = await reader(kafka, `sms-${commit}`, topic, handle, { commit, every: 25 });
  await until(() => handled.has(99));
  await sleep(500);
  await second.disconnect();
  const twice = [...handled.values()].filter((n) => n === 2).length;
  const never = 100 - handled.size;
  report(`commit ${commit}: ${twice} handled twice, ${never} never handled`);
  return { twice, never };
}

test("commit after the work, crash at offset 60: offsets 50 to 59 are handled twice, none lost", async () => {
  assert.deepEqual(await crashAndRestart("after"), { twice: 10, never: 0 });
});

test("commit before the work, the same crash: offsets 60 to 74 are never handled", async () => {
  assert.deepEqual(await crashAndRestart("before"), { twice: 0, never: 15 });
});

test("replay: reset a group to the start and it rebuilds the same daily total from all 300 events", async () => {
  await topicWith("orders-replay", 3, 300);
  let total = 0;
  let seen = 0;
  const count = async (e: Event) => { total += e.kobo; seen++; };
  const m1 = await member(kafka, "takings", "orders-replay", count);
  await until(() => seen === 300);
  const first = total;
  await m1.consumer.disconnect();
  total = 0;                                                // the report is rebuilt from nothing
  seen = 0;
  await admin.resetOffsets({ groupId: "takings", topic: "orders-replay", earliest: true });
  const m2 = await member(kafka, "takings", "orders-replay", count);
  await until(() => seen === 300);
  await m2.consumer.disconnect();
  report(`takings: ₦${first / 100} the first time, ₦${total / 100} after the replay`);
  assert.equal(total, first);
  assert.equal(first, 300 * 100_000 + [...Array(300).keys()].reduce((s, i) => s + (i % 7) * 50_000, 0));
});
