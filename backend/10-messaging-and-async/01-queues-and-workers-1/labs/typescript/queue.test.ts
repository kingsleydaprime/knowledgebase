// Run through ../shared/with-postgres.sh.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { FakeSms } from "./sms.ts";
import { placeOrder, placeOrderInline } from "./orders.ts";
import { claim, claimNaive, enqueue, work } from "./queue.ts";

const db = new pg.Pool({ max: 10 });
const schema = readFileSync(new URL("jobs.sql", import.meta.url), "utf8");
beforeEach(() => db.query(`DROP TABLE IF EXISTS jobs, orders, dishes; ${schema}`));
after(() => db.end());
const phone = (i: number) => "080" + String(i).padStart(8, "0");
const count = async (sql: string) => Number((await db.query(sql)).rows[0].n);
const timed = async (f: () => Promise<unknown>) => { const t = performance.now(); await f(); return performance.now() - t; };
const report = (s: string) => console.log(`  # ${s}`);

async function fill(n: number) {
  for (let i = 1; i <= n; i++) await enqueue(db, "sms", { phone: phone(i), text: "order received" });
}
const send = (sms: FakeSms) => (job: any) => sms.send(job.payload.phone, job.payload.text);

test("50 orders: texting inside the request takes 50 × 20 ms; adding a job takes a few ms each", async () => {
  const sms = new FakeSms(20);
  const inline = await timed(async () => { for (let i = 1; i <= 50; i++) await placeOrderInline(db, sms, phone(i), "jollof"); });
  const queued = await timed(async () => { for (let i = 1; i <= 50; i++) await placeOrder(db, phone(i), "jollof"); });
  report(`inline ${inline.toFixed(0)} ms, queued ${queued.toFixed(0)} ms`);
  assert.ok(inline >= 1000, `${inline}`);
  assert.ok(queued < inline / 2, `${queued}`);
  assert.equal(sms.total(), 50, "only the inline orders texted");
  assert.equal(await count("SELECT count(*) AS n FROM jobs WHERE status = 'queued'"), 50);
});

test("the SMS provider is down: inline, the customer gets an error for an order that was saved", async () => {
  const sms = new FakeSms(5);
  sms.down = true;
  await assert.rejects(placeOrderInline(db, sms, phone(1), "jollof"), /SMS provider unavailable/);
  assert.equal(await count("SELECT count(*) AS n FROM orders"), 1, "saved anyway");
  await placeOrder(db, phone(2), "jollof");                 // with a job, the order doesn't need the provider
  assert.equal(await count("SELECT count(*) AS n FROM jobs"), 1);
});

test("sold out: the transaction rolls back, and takes the order's job with it", async () => {
  await placeOrder(db, phone(1), "egusi");                  // the last portion
  await assert.rejects(placeOrder(db, phone(2), "egusi"), /sold out/);
  assert.equal(await count("SELECT count(*) AS n FROM orders"), 1);
  assert.equal(await count("SELECT count(*) AS n FROM jobs"), 1, "no text for the order that wasn't placed");
});

test("4 naive workers on 100 jobs: most customers get 4 texts", async () => {
  await fill(100);
  const sms = new FakeSms(20);
  await Promise.all([1, 2, 3, 4].map(() => work(db, send(sms), claimNaive)));
  const twice = [...sms.sent.values()].filter((n) => n > 1).length;
  report(`naive: ${sms.total()} texts for 100 jobs, ${twice} customers texted more than once`);
  assert.ok(sms.total() >= 380 && sms.total() <= 400, `${sms.total()}`);
  assert.ok(twice >= 95, `${twice}`);
});

test("4 workers claiming with SKIP LOCKED: every customer gets exactly 1 text", async () => {
  await fill(100);
  const sms = new FakeSms(20);
  const each = await Promise.all([1, 2, 3, 4].map(() => work(db, send(sms))));
  report(`SKIP LOCKED: jobs per worker ${each.join(", ")}`);
  assert.equal(sms.total(), 100);
  assert.equal(sms.sent.size, 100);
  assert.ok([...sms.sent.values()].every((n) => n === 1));
  assert.equal(each.reduce((a, b) => a + b, 0), 100);
  assert.ok(each.every((n) => n >= 15), "all four shared the work");
  assert.equal(await count("SELECT count(*) AS n FROM jobs WHERE status = 'done'"), 100);
});

test("1 worker against 4: the same 100 jobs in about a quarter of the time", async () => {
  await fill(100);
  const one = await timed(() => work(db, send(new FakeSms(20))));
  await db.query("UPDATE jobs SET status = 'queued'");
  const sms = new FakeSms(20);
  const four = await timed(() => Promise.all([1, 2, 3, 4].map(() => work(db, send(sms)))));
  report(`1 worker ${one.toFixed(0)} ms, 4 workers ${four.toFixed(0)} ms`);
  assert.ok(one >= 2000, `${one}`);
  assert.ok(four < one / 3, `${four}`);
  assert.equal(sms.total(), 100);
});

test("a claim locks only the row it takes: while one is held, another worker still gets the next job", async () => {
  await fill(3);
  const c = await db.connect();
  await c.query("BEGIN");
  const held = await c.query("SELECT id FROM jobs WHERE status = 'queued' ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED");
  assert.equal(held.rows[0].id, "1");
  const next = await claim(db);                             // a different connection, a different worker
  assert.equal(next?.id, "2", "skipped job 1, didn't wait for it");
  await c.query("ROLLBACK");
  c.release();
});

test("FOR UPDATE without SKIP LOCKED: a second claim waits for the lock, then takes job 2", async () => {
  await fill(3);
  const c = await db.connect();
  await c.query("BEGIN");
  await c.query("SELECT id FROM jobs WHERE status = 'queued' ORDER BY id LIMIT 1 FOR UPDATE");
  const t = performance.now();
  const waiting = db.query(`
    UPDATE jobs SET status = 'running'
    WHERE id = (SELECT id FROM jobs WHERE status = 'queued' ORDER BY id LIMIT 1 FOR UPDATE)
    RETURNING id`);
  await new Promise((z) => setTimeout(z, 300));
  await c.query("UPDATE jobs SET status = 'running' WHERE id = 1");
  await c.query("COMMIT");                                  // the first worker's claim of job 1 ends
  c.release();
  const { rows } = await waiting;
  assert.ok(performance.now() - t >= 290, "it waited for the lock on job 1");
  assert.equal(rows[0].id, "2", "then passed over job 1, no longer queued, and took job 2");
});
