import { test } from "node:test";
import assert from "node:assert/strict";
import { cameraTarget, damp, dampShare } from "./followcam.ts";
import { vec, type Vec3 } from "./space.ts";

const r3 = (v: Vec3) => [v.x, v.y, v.z].map((n) => Math.round(n * 1000) / 1000 + 0);

test("Ada at (3, 0, 3): the camera sits at (3, 4, 8.196) at yaw 0 and (8.196, 4, 3) at yaw 90", () => {
  assert.deepEqual(r3(cameraTarget(vec(3, 0, 3), 0)), [3, 4, 8.196]);
  assert.deepEqual(r3(cameraTarget(vec(3, 0, 3), 90)), [8.196, 4, 3]);
});

test("k = 10 at 60 Hz closes 0.1535 of the gap: 2 m becomes 1.693 m", () => {
  assert.equal(Math.round(dampShare(10, 1 / 60) * 10000) / 10000, 0.1535);
  const after = damp(vec(0, 0, 0), vec(2, 0, 0), 10, 1 / 60);
  assert.equal(Math.round((2 - after.x) * 1000) / 1000, 1.693);
});

test("one second at 60 Hz and one second at 144 Hz leave the same gap", () => {
  let a = vec(0, 0, 0), b = vec(0, 0, 0);
  const target = vec(2, 0, 0);
  for (let i = 0; i < 60; i++) a = damp(a, target, 10, 1 / 60);
  for (let i = 0; i < 144; i++) b = damp(b, target, 10, 1 / 144);
  assert.ok(Math.abs(a.x - b.x) < 1e-9);
  assert.ok(2 - a.x < 0.0001);
});
