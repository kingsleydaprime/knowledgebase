// Run through ../shared/with-postgres.sh. jobs.sql, queue.ts and sms.ts are lesson 01's, copied here.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { FakeSms } from "./sms.ts";
import { claim, enqueue } from "./queue.ts";
import { Worker, backoffMs, type Claimed, type Options } from "./worker.ts";

const db = new pg.Pool({ max: 10 });
const file = (f: string) => readFileSync(new URL(f, import.meta.url), "utf8");
beforeEach(() => db.query(`DROP TABLE IF EXISTS jobs, orders, dishes; ${file("jobs.sql")} ${file("jobs-2.sql")}`));
after(() => db.end());
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const job = async (id = 1) => (await db.query("SELECT * FROM jobs WHERE id = $1", [id])).rows[0];
const report = (s: string) => console.log(`  # ${s}`);
const base: Options = { leaseMs: 300, heartbeat: false, maxAttempts: 5, baseDelayMs: 100, pollMs: 10 };
const text = (sms: FakeSms) => (j: Claimed) => sms.send(j.payload.phone, j.payload.text);
const one = () => enqueue(db, "sms", { phone: "08000000001", text: "order received" });

test("without a lease, a worker that dies holding a job leaves it 'running' for ever", async () => {
  await one();
  await claim(db);                                          // lesson 01's claim; then the worker dies
  await sleep(400);
  assert.equal(await claim(db), null, "no other worker can take it");
  assert.equal((await job()).status, "running");
});

test("with a lease, the job waits 300 ms, then another worker takes it as attempt 2", async () => {
  await one();
  const sms = new FakeSms(5);
  await new Worker(db, text(sms), base).claim();            // worker A claims it and dies
  const b = new Worker(db, text(sms), base);
  assert.equal(await b.runOne(), false, "still A's");
  await sleep(350);
  assert.equal(await b.runOne(), true);
  const j = await job();
  assert.equal(j.status, "done");
  assert.equal(j.attempts, 2);
  assert.equal(sms.total(), 1);
});

test("a slow job, 600 ms against a 300 ms lease: without a heartbeat it runs twice", async () => {
  await one();
  const sms = new FakeSms(5);
  const slow = async (j: Claimed) => { await sleep(600); await sms.send(j.payload.phone, j.payload.text); };
  const a = new Worker(db, slow, base);
  const b = new Worker(db, slow, base);
  const first = a.runOne();
  await sleep(50);
  b.start();
  await first;
  await sleep(100);
  await b.stop();
  report(`no heartbeat: ${sms.total()} texts, A lost ${a.lost} job, attempts ${(await job()).attempts}`);
  assert.equal(sms.total(), 2, "the customer got 2 texts");
  assert.equal(a.lost, 1, "A's finish matched no row: B held the job by then");
  assert.equal((await job()).attempts, 2);
});

test("the same slow job with a heartbeat every 100 ms runs once", async () => {
  await one();
  const sms = new FakeSms(5);
  const slow = async (j: Claimed) => { await sleep(600); await sms.send(j.payload.phone, j.payload.text); };
  const a = new Worker(db, slow, { ...base, heartbeat: true });
  const b = new Worker(db, slow, { ...base, heartbeat: true });
  const first = a.runOne();
  await sleep(50);
  b.start();
  await first;
  await sleep(100);
  await b.stop();
  assert.equal(sms.total(), 1);
  assert.equal(a.lost, 0);
  const j = await job();
  assert.equal(j.status, "done");
  assert.equal(j.attempts, 1);
});

test("the provider fails 3 times: retried after 100, 200 and 400 ms, done on attempt 4", async () => {
  await one();
  const sms = new FakeSms(5);
  const at: number[] = [];
  const flaky = async (j: Claimed) => {
    at.push(performance.now());
    if (at.length <= 3) throw new Error("SMS provider unavailable");
    await sms.send(j.payload.phone, j.payload.text);
  };
  const w = new Worker(db, flaky, base);
  w.start();
  while ((await job()).status !== "done") await sleep(20);
  await w.stop();
  const gaps = at.slice(1).map((t, i) => t - at[i]);
  report(`gaps between attempts: ${gaps.map((g) => g.toFixed(0)).join(", ")} ms`);
  assert.deepEqual([1, 2, 3].map((n) => backoffMs(n, 100)), [100, 200, 400]);
  gaps.forEach((g, i) => assert.ok(g >= backoffMs(i + 1, 100) - 5 && g < backoffMs(i + 1, 100) + 80, `${g}`));
  const j = await job();
  assert.equal(j.attempts, 4);
  assert.equal(j.last_error, "SMS provider unavailable", "kept from the last failure");
  assert.equal(sms.total(), 1);
});

test("a provider that always fails: 5 attempts, then 'failed', and no more tries", async () => {
  await one();
  let calls = 0;
  const down = async () => { calls++; throw new Error("SMS provider unavailable"); };
  const w = new Worker(db, down, { ...base, baseDelayMs: 20 });
  w.start();
  while ((await job()).status !== "failed") await sleep(20);
  await sleep(200);
  await w.stop();
  const j = await job();
  assert.equal(j.attempts, 5);
  assert.equal(calls, 5);
  assert.equal(j.last_error, "SMS provider unavailable");
  assert.equal(await new Worker(db, down, base).runOne(), false, "a failed job is never claimed again");
});

test("stop() while 20 jobs wait: the job in hand finishes, none is left 'running'", async () => {
  for (let i = 0; i < 20; i++) await one();
  const w = new Worker(db, () => sleep(100), base);
  w.start();
  await sleep(250);
  await w.stop();
  const { rows } = await db.query("SELECT status, count(*)::int AS n FROM jobs GROUP BY status");
  const n = Object.fromEntries(rows.map((r) => [r.status, r.n]));
  report(`after stop: ${JSON.stringify(n)}`);
  assert.equal(n.running ?? 0, 0);
  assert.equal(n.done, 3, "jobs 1 and 2 finished before stop(); job 3 was in hand and finished too");
  assert.equal(n.queued, 17);
});
