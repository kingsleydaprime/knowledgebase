import { test } from "node:test";
import assert from "node:assert/strict";
import { length, normalize, rotateY, toRadians, toWorld, vec, type Vec3 } from "./space.ts";

// Round to 3 places; "+ 0" turns -0 into 0 so deepEqual doesn't trip on it.
const r3 = (v: Vec3) => [v.x, v.y, v.z].map((n) => Math.round(n * 1000) / 1000 + 0);

const stall = vec(7, 0, 5);
const sign = vec(0, 1.8, 1);

test("distance and direction: (4, 0, 3) has length 5 and points along (0.8, 0, 0.6)", () => {
  assert.equal(length(vec(4, 0, 3)), 5);
  assert.deepEqual(r3(normalize(vec(4, 0, 3))), [0.8, 0, 0.6]);
  assert.deepEqual(r3(normalize(vec(0, 0, 0))), [0, 0, 0]);
});

test("90 degrees is 1.5708 radians, and turning (0, 0, 2) by 90 gives (2, 0, 0)", () => {
  assert.equal(Math.round(toRadians(90) * 10000) / 10000, 1.5708);
  assert.deepEqual(r3(rotateY(vec(0, 0, 2), 90)), [2, 0, 0]);
});

test("the sign on the stall at (7, 0, 5), turned 0, 90, 180 and 30 degrees", () => {
  assert.deepEqual(r3(toWorld(sign, stall)), [7, 1.8, 6]);
  assert.deepEqual(r3(toWorld(sign, stall, 90)), [8, 1.8, 5]);
  assert.deepEqual(r3(toWorld(sign, stall, 180)), [7, 1.8, 4]);
  assert.deepEqual(r3(toWorld(sign, stall, 30)), [7.5, 1.8, 5.866]);
});

test("scale 1.5 carries the sign higher and further out", () => {
  assert.deepEqual(r3(toWorld(sign, stall, 0, 1.5)), [7, 2.7, 6.5]);
});

test("moving first and turning second swings the sign round the world's origin", () => {
  assert.deepEqual(r3(rotateY(vec(7, 1.8, 6), 90)), [6, 1.8, -7]);
});
