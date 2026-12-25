import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";

// Run the module, and give back what it said and how it ended.
function shop(...words) {
  const { stdout, stderr, status, error } = spawnSync("wasmtime", words, { encoding: "utf8" });
  if (error) throw error;
  return { said: stdout, problem: stderr, status };
}

// A folder of our own that the module sees as "orders".
function folderWith(text) {
  const folder = mkdtempSync(join(tmpdir(), "orders-"));
  writeFileSync(join(folder, "day.txt"), text);
  return `${folder}::orders`;
}

test("a whole day", () => {
  const { said, status } = shop("--dir", "orders", "shop.wasm", "orders/monday.txt");
  assert.equal(status, 0);
  assert.match(said, /3x500: ₦5300\n.*₦2500\n.*₦3400\nThe whole day: ₦11200\n$/);
});
test("a day that is too big for 32 bits", () => {
  const { said } = shop("--dir", folderWith("1x4294967295\n1x4294967295\n"), "shop.wasm", "orders/day.txt");
  assert.match(said, /The whole day: ₦8589934590\n$/);
});
test("a line we can't read is named, and it counts as a failure", () => {
  const { problem, status } = shop("--dir", folderWith("1x800\n2x1500 fish\n"), "shop.wasm", "orders/day.txt");
  assert.deepEqual([problem, status], ["I can't read this order: 2x1500 fish\n", 1]);
});
test("no file name", () => {
  const { problem, status } = shop("shop.wasm");
  assert.match(problem, /^which file\?/);
  assert.equal(status, 1);
});
test("without the folder, it can't open the file", () => {
  assert.equal(shop("shop.wasm", "orders/monday.txt").status, 1);
});
test("with the folder, it still can't climb out of it", () => {
  const { problem, status } = shop("--dir", "orders", "shop.wasm", "orders/../shop.sh");
  assert.match(problem, /Operation not permitted/);
  assert.equal(status, 1);
});
