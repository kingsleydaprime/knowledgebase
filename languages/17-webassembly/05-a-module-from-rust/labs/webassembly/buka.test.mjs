import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { initSync, thanks, total } from "./glue/buka.js";

const { memory } = initSync({ module: readFileSync("glue/buka_bg.wasm") });

test("a name in capitals", () => assert.equal(thanks("Adunni"), "Thank you, ADUNNI"));
test("letters beyond a to z change too", () => assert.equal(thanks("ẹba"), "Thank you, ẸBA"));
test("a long name is fine", () => assert.equal(thanks("a".repeat(1000)).length, 1011));
test("three lines", () => assert.equal(total("2x1500 1x800 3x500"), 5300));
test("an empty order costs 0", () => assert.equal(total("  "), 0));
test("300 plates are 300 plates", () => assert.equal(total("300x1500"), 450000));
test("a line we can't read is named", () => {
  for (const line of ["fish", "2x", "x500", "-1x500", "2x1.5", "3x2000000000"]) {
    assert.throws(() => total(`1x800 ${line}`), { message: `I can't read ${line}` });
  }
});
test("the biggest bill, and one more", () => {
  assert.equal(total("1x4294967295"), 4294967295);
  assert.throws(() => total("1x4294967295 1x1"), { message: "this bill is too big" });
});
test("the memory is given back", () => {
  const before = memory.buffer.byteLength;
  for (let i = 0; i < 100_000; i++) thanks("Adunni");
  assert.equal(memory.buffer.byteLength, before);
});
