import { test } from "node:test";
import assert from "node:assert/strict";
import { encodeDish, hex, varint } from "./protobuf.ts";

test("150 is the two bytes 96 01", () => {
  assert.deepEqual(varint(150), [0x96, 0x01]);
  assert.deepEqual(varint(1), [0x01]);
  assert.deepEqual(varint(300), [0xac, 0x02]);
});

test("a dish is 9 bytes of protobuf and 24 of JSON", () => {
  const bytes = encodeDish(150, "Suya");
  assert.equal(hex(bytes), "08 96 01 12 04 53 75 79 61");
  assert.equal(bytes.length, 9);
  assert.equal(JSON.stringify({ id: 150, name: "Suya" }).length, 24);
});
