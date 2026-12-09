import { test } from "node:test";
import assert from "node:assert/strict";
import { freshSave, load, recordFinish, SAVE_KEY, store } from "./save.ts";

// A fake localStorage: a Map with the two methods the game uses.
function fakeStorage(start?: string) {
  const m = new Map<string, string>();
  if (start !== undefined) m.set(SAVE_KEY, start);
  return { getItem: (k: string) => m.get(k) ?? null, setItem: (k: string, v: string) => void m.set(k, v) };
}

test("nothing saved: a fresh save", () => {
  assert.deepEqual(load(fakeStorage()), freshSave());
});

test("a version 1 save is upgraded, keeping the best time", () => {
  const save = load(fakeStorage(JSON.stringify({ version: 1, bestTime: 41.3 })));
  assert.equal(save.version, 2);
  assert.deepEqual(save.bestTimes, { level1: 41.3 });
  assert.equal(save.puffPuff, 0);
});

test("a version 1 save with no best time gives empty best times", () => {
  assert.deepEqual(load(fakeStorage(JSON.stringify({ version: 1, bestTime: null }))).bestTimes, {});
});

test("broken JSON and unknown versions give a fresh save instead of a crash", () => {
  assert.deepEqual(load(fakeStorage('{"version": 2, "bestTi')), freshSave());
  assert.deepEqual(load(fakeStorage(JSON.stringify({ version: 5 }))), freshSave());
});

test("a faster finish is a new best; a slower one isn't; and it round-trips", () => {
  const storage = fakeStorage();
  const save = freshSave();
  assert.ok(recordFinish(save, "level1", 41.3));
  assert.ok(recordFinish(save, "level1", 39.8));
  assert.ok(!recordFinish(save, "level1", 44.0));
  store(storage, save);
  assert.equal(load(storage).bestTimes.level1, 39.8);
});
