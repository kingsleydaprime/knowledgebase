import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const { instance } = await WebAssembly.instantiate(readFileSync("bill.wasm"));
const { total, each, left, days } = instance.exports;

test("under ten plates, no money off", () => assert.equal(total(1550, 9), 13950));
test("at ten plates, 500 off", () => assert.equal(total(1550, 10), 15000));

test("shares and leftovers make the whole bill again", () => {
  assert.equal(each(15000, 7) * 7 + left(15000, 7), 15000);
});
test("nobody can share with zero people", () => {
  assert.throws(() => each(15000, 0), WebAssembly.RuntimeError);
});

test("the goal is reached exactly on day 4", () => assert.equal(days(1000, 100), 4));
test("one naira more needs one day more", () => assert.equal(days(1001, 100), 5));
test("the loop always runs once", () => assert.equal(days(0, 100), 1));
