// Run through ../shared/with-postgres.sh. Two connections, `a` and `b`, play two requests arriving together;
// the test steps them in a fixed order so the race happens every time.
import { after, before, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { readStock, sellAtomic, sellIfUnchanged, sellLocked, sellReadThenWrite } from "./sell.ts";

const a = new pg.Client();
const b = new pg.Client();
const shop = readFileSync(new URL("shop.sql", import.meta.url), "utf8");

before(async () => { await a.connect(); await b.connect(); });
beforeEach(async () => {
  await a.query("DROP TABLE IF EXISTS payments, orders, stock");
  await a.query(shop);
});
after(async () => { await a.end(); await b.end(); });

const portions = async () => (await a.query("SELECT portions FROM stock WHERE dish = 'jollof'")).rows[0].portions;

// Is connection `who` stuck waiting for a lock right now?
async function waiting(who: pg.Client): Promise<boolean> {
  const pid = (who as any).processID;
  const { rows } = await a.query("SELECT wait_event_type FROM pg_stat_activity WHERE pid = $1", [pid]);
  return rows[0]?.wait_event_type === "Lock";
}
const tick = () => new Promise((r) => setTimeout(r, 100));

test("read, then write: both requests read 1 plate and both sell it", async () => {
  await a.query("BEGIN"); await b.query("BEGIN");
  const readA = await a.query("SELECT portions FROM stock WHERE dish = 'jollof'");
  const readB = await b.query("SELECT portions FROM stock WHERE dish = 'jollof'");
  assert.deepEqual([readA.rows[0].portions, readB.rows[0].portions], [1, 1]);
  await a.query("UPDATE stock SET portions = 0 WHERE dish = 'jollof'");
  await a.query("COMMIT");
  await b.query("UPDATE stock SET portions = 0 WHERE dish = 'jollof'"); // a waited for nothing: a is done
  await b.query("COMMIT");
  assert.equal(await portions(), 0); // the pot says 0 ...
  // ... but both requests went on to take payment for a plate: 2 plates sold, 1 in the pot.
});

test("the same race through sellReadThenWrite: 2 sold", async () => {
  await a.query("BEGIN"); await b.query("BEGIN");
  // Both read before either writes. b's UPDATE waits for a's lock, then writes its own stale answer.
  const pA = sellReadThenWrite(a, "jollof");
  const pB = sellReadThenWrite(b, "jollof");
  const soldA = await pA;
  await a.query("COMMIT");
  const soldB = await pB;
  await b.query("COMMIT");
  assert.deepEqual([soldA, soldB, await portions()], [true, true, 0]);
});

test("atomic UPDATE: the second request waits, then finds nothing left", async () => {
  await a.query("BEGIN"); await b.query("BEGIN");
  assert.equal(await sellAtomic(a, "jollof"), true);
  const pB = sellAtomic(b, "jollof");
  await tick();
  assert.equal(await waiting(b), true, "b waits for a's row lock");
  await a.query("COMMIT");
  assert.equal(await pB, false); // re-checked portions >= 1 on the new row: 0
  await b.query("COMMIT");
  assert.equal(await portions(), 0);
});

test("SELECT ... FOR UPDATE: the second request waits at the read, then sees 0", async () => {
  await a.query("BEGIN"); await b.query("BEGIN");
  assert.equal(await sellLocked(a, "jollof"), true);
  const pB = sellLocked(b, "jollof");
  await tick();
  assert.equal(await waiting(b), true);
  await a.query("COMMIT");
  assert.equal(await pB, false);
  await b.query("COMMIT");
});

test("version column: no waiting; the second write sees the version moved and sells nothing", async () => {
  const seenA = await readStock(a, "jollof");
  const seenB = await readStock(b, "jollof");
  assert.deepEqual(seenA, { portions: 1, version: 1 });
  assert.equal(await sellIfUnchanged(a, "jollof", seenA), "sold");
  assert.equal(await sellIfUnchanged(b, "jollof", seenB), "changed: read again and retry");
  assert.equal(await sellIfUnchanged(b, "jollof", await readStock(b, "jollof")), "sold out");
  assert.equal(await portions(), 0);
});
