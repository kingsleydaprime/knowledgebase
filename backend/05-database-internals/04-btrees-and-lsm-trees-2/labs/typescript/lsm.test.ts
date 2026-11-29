import { test } from "node:test";
import assert from "node:assert/strict";
import { LsmStore } from "./lsm.ts";

// A day of Mama Put: 10,000 orders, each written 4 times as it moves from pending to cooking to ready to paid.
const STAGES = ["pending", "cooking", "ready", "paid"];
const key = (n: number) => `order:${String(n).padStart(5, "0")}`;

function busyDay(): LsmStore {
  const db = new LsmStore(1000);
  for (const stage of STAGES) for (let n = 1; n <= 10_000; n++) db.put(key(n), stage);
  return db;
}

test("40,000 writes with room for 1,000 in memory make 40 runs", () => {
  const db = busyDay();
  assert.equal(db.runs.length, 40);
  assert.equal(db.memtable.size, 0);
  assert.equal(db.written.flushed, 40_000);
});

test("the newest copy wins, and is found in the newest runs", () => {
  const db = busyDay();
  assert.deepEqual(db.get(key(10_000)), { value: "paid", runsChecked: 1 });
  assert.deepEqual(db.get(key(1)), { value: "paid", runsChecked: 10 }); // order 1 was paid in the 10th-newest run
});

test("a key that isn't there makes the read check every run", () => {
  const db = busyDay();
  assert.deepEqual(db.get(key(99_999)), { value: undefined, runsChecked: 40 });
});

test("a delete is a tombstone that hides the older copies", () => {
  const db = busyDay();
  db.delete(key(42));
  assert.equal(db.memtable.get(key(42)), null);
  assert.deepEqual(db.get(key(42)), { value: undefined, runsChecked: 0 });
  assert.ok(db.runs.some((run) => run.some(([k]) => k === key(42))), "the old copies are still on disk");
});

test("compaction leaves one run, one copy per key, and no tombstones", () => {
  const db = busyDay();
  db.delete(key(42));
  db.flush();
  assert.equal(db.runs.length, 41);
  db.compact();
  assert.equal(db.runs.length, 1);
  assert.equal(db.runs[0].length, 9_999);
  assert.deepEqual(db.get(key(1)), { value: "paid", runsChecked: 1 });
  assert.deepEqual(db.get(key(42)), { value: undefined, runsChecked: 1 });
  // entries written to disk: 40,001 by flushes, then 9,999 again by compaction
  assert.deepEqual(db.written, { flushed: 40_001, compacted: 9_999 });
});

// Step 4's answer: a read that skips every run whose key range can't hold the key.
function runsOpened(db: LsmStore, k: string): number {
  let opened = 0;
  for (const run of db.runs) {
    if (k < run[0][0] || k > run[run.length - 1][0]) continue;
    opened++;
    if (run.some(([rk]) => rk === k)) break;
  }
  return opened;
}

test("your turn: a range check skips almost every run when keys arrive in order", () => {
  const db = busyDay();
  assert.equal(runsOpened(db, "order:99999"), 0);
  assert.equal(runsOpened(db, "order:05000a"), 0); // between two runs' ranges
  assert.equal(runsOpened(db, key(1)), 1);
});

test("your turn: with random keys every run covers the whole range, so a missing key opens all 40", () => {
  const db = new LsmStore(1000);
  const ids = Array.from({ length: 10_000 }, (_, i) => crypto.randomUUID());
  for (const stage of STAGES) for (const id of ids) db.put(id, stage);
  assert.equal(db.runs.length, 40);
  assert.equal(runsOpened(db, crypto.randomUUID()), 40);
});
