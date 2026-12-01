import { test } from "node:test";
import assert from "node:assert/strict";
import { checkKey, createKey, revoke, rotate, type KeyRow } from "./apikeys.ts";

const report = (s: string) => console.log(`  # ${s}`);
const HOUR = 3600_000;
const T0 = Date.UTC(2026, 11, 1, 9, 0, 0);
const idOf = (key: string) => key.split("_")[2];

test("the key is shown once, and the stored row doesn't contain it", () => {
  const rows = new Map<string, KeyRow>();
  const key = createKey(rows, "Buka Express", ["orders:write"], T0);
  const row = rows.get(idOf(key))!;
  report(`key given to Buka Express: ${key.slice(0, 20)}… (${key.length} characters)`);
  report(`stored: ${JSON.stringify({ ...row, hash: row.hash.slice(0, 16) + "…" })}`);
  assert.match(key, /^mp_live_[0-9a-f]{8}_[A-Za-z0-9_-]{43}$/);
  assert.ok(!JSON.stringify(row).includes(key.split("_").slice(3).join("_")));
});

test("no key or a wrong key is 401; the right key without the scope is 403", () => {
  const rows = new Map<string, KeyRow>();
  const key = createKey(rows, "Buka Express", ["orders:write"], T0);
  const wrong = key.slice(0, -1) + (key.endsWith("A") ? "B" : "A");
  const cases = [
    ["no header", checkKey(rows, undefined, "orders:write", T0)],
    ["one character changed", checkKey(rows, `Bearer ${wrong}`, "orders:write", T0)],
    ["right key, menu:write", checkKey(rows, `Bearer ${key}`, "menu:write", T0)],
    ["right key, orders:write", checkKey(rows, `Bearer ${key}`, "orders:write", T0)],
  ] as const;
  for (const [name, r] of cases) report(`${name}: ${r.ok ? `ok, ${r.owner}` : `${r.status} ${r.reason}`}`);
  assert.deepEqual(cases.map(([, r]) => (r.ok ? 200 : r.status)), [401, 401, 403, 200]);
  assert.equal(rows.get(idOf(key))!.lastUsed, T0);
});

test("rotation: both keys work for a day, then only the new one", () => {
  const rows = new Map<string, KeyRow>();
  const oldKey = createKey(rows, "Buka Express", ["orders:write"], T0);
  const newKey = rotate(rows, idOf(oldKey), T0 + HOUR);
  const at = (key: string, h: number) => (checkKey(rows, `Bearer ${key}`, "orders:write", T0 + h * HOUR).ok ? "works" : "refused");
  report(`hour 2: old ${at(oldKey, 2)}, new ${at(newKey, 2)}; hour 26: old ${at(oldKey, 26)}, new ${at(newKey, 26)}`);
  assert.deepEqual([at(oldKey, 2), at(newKey, 2), at(oldKey, 26), at(newKey, 26)], ["works", "works", "refused", "works"]);
});

test("a leaked key is revoked at once", () => {
  const rows = new Map<string, KeyRow>();
  const key = createKey(rows, "Buka Express", ["orders:write"], T0);
  revoke(rows, idOf(key), T0 + HOUR);
  const r = checkKey(rows, `Bearer ${key}`, "orders:write", T0 + HOUR);
  report(`after revoking: ${r.ok ? "works" : `${r.status} ${r.reason}`}`);
  assert.equal(r.ok, false);
});
