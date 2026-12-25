import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { makeOrder } from "./order.mjs";

const { instance } = await WebAssembly.instantiate(readFileSync("order.wasm"));
const { order } = makeOrder(instance.exports);

test("a name and three lines", () => {
  assert.deepEqual(order("Adunni", [[2, 1500], [1, 800], [3, 500]]), { thanks: "Thank you, ADUNNI", total: 5300 });
});
test("no lines make 0", () => assert.equal(order("Bo", []).total, 0));
test("only a to z change", () => assert.equal(order("`az{ ẹba", []).thanks, "Thank you, `AZ{ ẹBA"));
test("255 plates still fit in one byte", () => assert.equal(order("Bo", [[255, 100000]]).total, 25500000));
test("the longest name doesn't touch the plates", () => {
  assert.equal(order("a".repeat(53), [[2, 1500]]).total, 3000);
  assert.throws(() => order("a".repeat(54), []), RangeError);
});
test("twenty lines fit, one more doesn't", () => {
  assert.equal(order("Bo", Array(20).fill([1, 100])).total, 2000);
  assert.throws(() => order("Bo", Array(21).fill([1, 100])), RangeError);
});
