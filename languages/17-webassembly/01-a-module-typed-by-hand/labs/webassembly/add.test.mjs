import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const bytes = readFileSync("add.wasm");
const { instance } = await WebAssembly.instantiate(bytes);
const { add } = instance.exports;

test("the module is 41 bytes", () => assert.equal(bytes.length, 41));

test("it adds two plates", () => assert.equal(add(1500, 800), 2300));

test("a number below zero works too", () => assert.equal(add(1500, -2000), -500));

test("past the biggest number, it starts again from the bottom", () => {
  assert.equal(add(2147483647, 1), -2147483648);
});

test("the part after the point is thrown away", () => assert.equal(add(1500.75, 800.75), 2300));
