import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { makeReceipt } from "./receipt.mjs";

const { instance } = await WebAssembly.instantiate(readFileSync("receipt.wasm"));
const { receipt } = makeReceipt(instance.exports);
const { memory, sum } = instance.exports;

test("a name and three prices", () => {
  assert.deepEqual(receipt("Adunni", [1500, 800, 500]), { thanks: "Thank you, ADUNNI", total: 2800 });
});
test("a shorter name leaves nothing of the longer one", () => {
  assert.equal(receipt("Bo", [100]).thanks, "Thank you, BO");
});
test("no prices make 0", () => assert.equal(receipt("Bo", []).total, 0));
test("only a to z change", () => assert.equal(receipt("`az{ ẹba", [1]).thanks, "Thank you, `AZ{ ẹBA"));
test("the longest name that fits doesn't touch the prices", () => {
  assert.equal(receipt("a".repeat(245), [1500, 800]).total, 2300);
  assert.throws(() => receipt("a".repeat(246), [1]), RangeError);
});
test("the last four bytes may be read, one step further may not", () => {
  assert.equal(memory.buffer.byteLength, 65536);
  assert.equal(sum(65532, 1), 0);
  assert.throws(() => sum(65533, 1), WebAssembly.RuntimeError);
});
