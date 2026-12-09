import { test } from "node:test";
import assert from "node:assert/strict";
import { facingYaw, moveDirection, walk } from "./controller.ts";
import { vec, type Vec3 } from "./space.ts";

const r4 = (v: Vec3) => [v.x, v.y, v.z].map((n) => Math.round(n * 10000) / 10000 + 0);

test("W + D at camera yaw 0 walks along (0.7071, 0, -0.7071): no faster on the diagonal", () => {
  assert.deepEqual(r4(moveDirection(1, 1, 0)), [0.7071, 0, -0.7071]);
});

test("at camera yaw 90, W walks along -x, D along -z and S along +x", () => {
  assert.deepEqual(r4(moveDirection(0, 1, 90)), [-1, 0, 0]);
  assert.deepEqual(r4(moveDirection(1, 0, 90)), [0, 0, -1]);
  assert.deepEqual(r4(moveDirection(0, -1, 90)), [1, 0, 0]);
});

test("no keys, no movement", () => {
  assert.deepEqual(r4(moveDirection(0, 0, 45)), [0, 0, 0]);
});

test("one 1/60 s step of W from (3, 0, 3) at yaw 0 reaches z = 2.9333", () => {
  assert.deepEqual(r4(walk(vec(3, 0, 3), moveDirection(0, 1, 0), 1 / 60)), [3, 0, 2.9333]);
});

test("walking along +x faces yaw -90; walking along -z faces yaw 0", () => {
  assert.equal(Math.round(facingYaw(vec(1, 0, 0))), -90);
  assert.equal(Math.round(facingYaw(vec(0, 0, -1))) + 0, 0);   // "+ 0": atan2 gives -0 here
});
