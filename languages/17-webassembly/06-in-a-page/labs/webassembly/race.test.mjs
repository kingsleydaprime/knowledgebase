import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import * as plain from "./plain.mjs";
import { makeRaces, median, run } from "./race.mjs";

const { instance } = await WebAssembly.instantiate(readFileSync("race.wasm"));
const wasm = instance.exports;
const letters = new Uint8Array(wasm.memory.buffer, wasm.text.value, 1000);
const read = (order) => wasm.total(new TextEncoder().encodeInto(order, letters).written);

test("the middle time, not the average", () => assert.equal(median([9, 100, 8, 10, 9.5]), 9.5));
test("all three read an order the same way", () => {
  for (const [order, cost] of [["2x1500 1x800 3x500", 5300], ["1x5", 5], ["300x1500", 450000]]) {
    assert.deepEqual([plain.totalSplit(order), plain.total(order), read(order)], [cost, cost, cost]);
  }
});
test("₦5 can be paid in 4 ways", () => assert.deepEqual([plain.ways(5), wasm.ways(5)], [4, 4]));
test("the ways agree with counting one by one", () => {
  for (let bill = 0; bill <= 60; bill++) {
    let count = 0;
    for (let fives = 0; fives * 5 <= bill; fives++) {
      for (let twos = 0; fives * 5 + twos * 2 <= bill; twos++) count++;  // the rest is paid with ₦1
    }
    assert.deepEqual([plain.ways(bill), wasm.ways(bill)], [count, count]);
  }
});
test("a bill that is too big is refused", () => assert.throws(() => wasm.ways(100_001), WebAssembly.RuntimeError));
test("runners with different answers stop the race", () => {
  assert.throws(() => run({ name: "x", runners: { a: () => 1, b: () => 2 } }), /the answers differ/);
});
test("every race has one answer", () => { for (const race of makeRaces(wasm)) run(race); });
