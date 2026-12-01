// Run through ../shared/with-postgres.sh.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import pg from "pg";
import { expandContract as ec, renameInOneStep, versions, type Version } from "./migrate.ts";

const db = new pg.Pool({ max: 10 });
const report = (s: string) => console.log(`  # ${s}`);
beforeEach(async () => {
  await db.query("DROP TABLE IF EXISTS orders; CREATE TABLE orders (id bigserial PRIMARY KEY, phone text NOT NULL)");
  for (let i = 0; i < 200; i++) await versions.v1.place(db, "0801" + String(i).padStart(7, "0"));   // orders from before
});
after(() => db.end());

// A rolling deploy: the old and the new release both serve traffic for a while. Each places 50 orders and
// reads back every one, its own and the other's. Counts errors, and reads that came back without a phone.
async function bothRunning(old: Version, next: Version) {
  let errors = 0, missing = 0;
  const ids: number[] = [];
  const work = async (v: Version, tag: string) => {
    for (let i = 0; i < 50; i++) {
      try { ids.push(await v.place(db, `${tag}${i}`)); } catch { errors++; }
    }
  };
  await Promise.all([work(old, "0802"), work(next, "0803")]);
  const old200 = (await db.query("SELECT id FROM orders ORDER BY id LIMIT 200")).rows.map((r) => Number(r.id));
  for (const v of [old, next]) {
    for (const id of [...old200, ...ids]) {
      try { if ((await v.phoneOf(db, id)) === null) missing++; } catch { errors++; }
    }
  }
  return { errors, missing };
}

test("rename in one step: while the old release is still running, its every query fails", async () => {
  await db.query(renameInOneStep);
  const r = await bothRunning(versions.v1, versions.v4);
  report(`renamed, v1 and v4 running together: ${r.errors} errors, ${r.missing} reads without a phone`);
  assert.ok(r.errors >= 50 + 250, `${r.errors}`);   // all of v1's inserts and reads
});

test("expand and contract: four releases, each running beside the last, with no errors and nothing missing", async () => {
  const stages: [string, string | null, Version, Version][] = [
    ["expand, then v1 → v2", ec.expand, versions.v1, versions.v2],
    ["backfill, then v2 → v3", ec.backfill, versions.v2, versions.v3],
    ["relax, then v3 → v4", ec.relax, versions.v3, versions.v4],
  ];
  for (const [name, sql, old, next] of stages) {
    if (sql) await db.query(sql);
    const r = await bothRunning(old, next);
    report(`${name}: ${r.errors} errors, ${r.missing} reads without a phone`);
    assert.deepEqual(r, { errors: 0, missing: 0 }, name);
  }
  await db.query(ec.contract);
  const r = await bothRunning(versions.v4, versions.v4);
  report(`contract, only v4 left: ${r.errors} errors, ${r.missing} missing`);
  assert.deepEqual(r, { errors: 0, missing: 0 });
});

test("halfway through expand and contract, rolling back one release is safe", async () => {
  await db.query(ec.expand);
  await db.query(ec.backfill);
  const r = await bothRunning(versions.v3, versions.v2);   // v3 had a bug; back to v2 while v3 drains
  report(`rolled back from v3 to v2: ${r.errors} errors, ${r.missing} missing`);
  assert.deepEqual(r, { errors: 0, missing: 0 });
});

test("skipping the backfill: the release that reads the new column finds old orders without a phone", async () => {
  await db.query(ec.expand);
  const r = await bothRunning(versions.v2, versions.v3);
  report(`no backfill, v2 → v3: ${r.errors} errors, ${r.missing} reads without a phone`);
  assert.equal(r.errors, 0);
  assert.ok(r.missing >= 200, `${r.missing}`);
});
