// Run through ../shared/with-postgres.sh. Ada and Bayo ask to go home at the same moment, on two connections.
import { after, before, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { goHome, withRetry } from "./shift.ts";

const ada = new pg.Client();
const bayo = new pg.Client();
const setup = readFileSync(new URL("kitchen.sql", import.meta.url), "utf8");
const onShift = async () =>
  (await ada.query("SELECT name FROM cooks WHERE on_shift ORDER BY name")).rows.map((r) => r.name);

before(async () => { await ada.connect(); await bayo.connect(); });
beforeEach(async () => { await ada.query("DROP TABLE IF EXISTS cooks"); await ada.query(setup); });
after(async () => { await ada.end(); await bayo.end(); });

// Both check before either changes anything: each sees the other still on shift.
function race(level: "REPEATABLE READ" | "SERIALIZABLE") {
  let bothChecked!: () => void;
  const ready = new Promise<void>((r) => { bothChecked = r; });
  let checks = 0;
  const pause = async () => { if (++checks === 2) bothChecked(); await ready; };
  return Promise.allSettled([goHome(ada, "Ada", level, pause), goHome(bayo, "Bayo", level, pause)]);
}

test("Repeatable Read: both checks pass, both go home, nobody is cooking", async () => {
  const [a, b] = await race("REPEATABLE READ");
  assert.deepEqual([a, b].map((r) => r.status === "fulfilled" && r.value), [true, true]);
  assert.deepEqual(await onShift(), []);
});

test("Serializable: one goes home, the other is refused with 40001", async () => {
  const [a, b] = await race("SERIALIZABLE");
  const ok = [a, b].filter((r) => r.status === "fulfilled");
  const refused = [a, b].filter((r) => r.status === "rejected") as PromiseRejectedResult[];
  assert.deepEqual([ok.length, refused.length], [1, 1]);
  assert.equal(refused[0].reason.code, "40001");
  assert.equal((await onShift()).length, 1);
});

test("Serializable with a retry: the second cook runs again, sees they're the last, and stays", async () => {
  let bothChecked!: () => void;
  const ready = new Promise<void>((r) => { bothChecked = r; });
  let checks = 0;
  const pause = async () => { checks++; if (checks === 2) bothChecked(); if (checks <= 2) await ready; };
  const [a, b] = await Promise.all([
    withRetry(() => goHome(ada, "Ada", "SERIALIZABLE", pause)),
    withRetry(() => goHome(bayo, "Bayo", "SERIALIZABLE", pause)),
  ]);
  const results = [a, b].map((r) => [r.result, r.attempts]).sort();
  assert.deepEqual(results, [[false, 2], [true, 1]]); // one went home first time; the other retried and stayed
  assert.equal((await onShift()).length, 1);
});

test("without Serializable: lock every row the check reads, with FOR UPDATE", async () => {
  // The rule spans rows, so no single-row UPDATE can check it. The usual fix without Serializable is to
  // lock what the check reads: here, every on-shift cook, FOR UPDATE.
  await ada.query("BEGIN"); await bayo.query("BEGIN");
  await ada.query("SELECT name FROM cooks WHERE on_shift FOR UPDATE");
  const bayoCheck = bayo.query("SELECT name FROM cooks WHERE on_shift FOR UPDATE"); // waits for Ada
  await ada.query("UPDATE cooks SET on_shift = false WHERE name = 'Ada'");
  await ada.query("COMMIT");
  const { rows } = await bayoCheck;
  assert.deepEqual(rows.map((r) => r.name), ["Bayo"]); // only Bayo left: Bayo must stay
  await bayo.query("COMMIT");
});
