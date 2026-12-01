// Run through ../shared/with-postgres.sh.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { placeOrder, project, rebuild, waitFor, writeOrder, type Item } from "./projector.ts";

const db = new pg.Pool({ max: 10 });
const schema = readFileSync(new URL("events.sql", import.meta.url), "utf8");
const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
beforeEach(() => db.query(`DROP TABLE IF EXISTS projector, dish_sales, order_events, order_items, orders, dishes; ${schema}`));
after(() => db.end());

const jollof: Item[] = [{ dishId: 1, portions: 2 }];
const n = async (sql: string) => Number((await db.query(sql)).rows[0]?.n ?? 0);
const screen = () => n("SELECT coalesce(sum(portions), 0) AS n FROM dish_sales");
const truth = () => n("SELECT coalesce(sum(portions), 0) AS n FROM order_items");

test("the read model is behind until the projector next runs", async () => {
  const loop = setInterval(() => project(db, { safe: true }).catch(() => {}), 200);
  await sleep(300);
  const t = performance.now();
  await placeOrder(db, "08011111111", jollof);
  const straightAway = await screen();
  while ((await screen()) < 2) await sleep(10);
  const lag = Math.round(performance.now() - t);
  clearInterval(loop);
  report(`straight after the order the screen showed ${straightAway} portions; it showed 2 after ${lag} ms`);
  assert.equal(straightAway, 0);
  assert.ok(lag <= 450, `${lag}`);
});

test("a broken projector doesn't stop orders; once fixed, it catches up exactly", async () => {
  for (let i = 0; i < 20; i++) await placeOrder(db, "08022222222", jollof);
  await assert.rejects(project(db, { safe: true, fail: true }));
  const placed = await n("SELECT count(*) AS n FROM orders");
  const shown = await screen();
  await project(db, { safe: true });
  report(`projector broken: ${placed} orders placed, screen showed ${shown} portions; fixed: ${await screen()} of ${await truth()}`);
  assert.equal(placed, 20);
  assert.equal(shown, 0);
  assert.equal(await screen(), await truth());
});

test("reading your own write: wait until the projector has passed your transaction", async () => {
  const loop = setInterval(() => project(db, { safe: true }).catch(() => {}), 200);
  const tx = await placeOrder(db, "08033333333", jollof);
  const before = await screen();
  const caughtUp = await waitFor(db, tx, 2000);
  const afterWait = await screen();
  clearInterval(loop);
  report(`read straight away: ${before} portions; after waitFor: ${afterWait}`);
  assert.equal(before, 0);
  assert.ok(caughtUp);
  assert.equal(afterWait, 2);
});

test("an event committed late: following ids skips it for ever; following transactions doesn't", async () => {
  for (const safe of [false, true]) {
    await db.query(`DROP TABLE IF EXISTS projector, dish_sales, order_events, order_items, orders, dishes; ${schema}`);
    const slow = await db.connect();
    await slow.query("BEGIN");
    await writeOrder(slow, "08044444444", jollof);   // takes the lower event id, then waits before COMMIT
    await placeOrder(db, "08055555555", jollof);     // takes the higher id and commits first
    await project(db, { safe });
    await slow.query("COMMIT");
    slow.release();
    await project(db, { safe });
    await project(db, { safe });
    report(`${safe ? "following transactions" : "following ids"}: screen ${await screen()} portions, orders ${await truth()}`);
    if (safe) assert.equal(await screen(), await truth());
    else assert.ok((await screen()) < (await truth()));
  }
});

test("a read model can be thrown away and rebuilt from the events", async () => {
  for (let i = 0; i < 50; i++) await placeOrder(db, "08066666666", [{ dishId: 1 + (i % 6), portions: 1 + (i % 2) }]);
  await project(db, { safe: true });
  await db.query("UPDATE dish_sales SET portions = 0");   // a bad deploy corrupted it
  await rebuild(db);
  report(`after a rebuild: screen ${await screen()} portions, orders ${await truth()}`);
  assert.equal(await screen(), await truth());
});
