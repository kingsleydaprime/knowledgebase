import { test } from "node:test";
import assert from "node:assert/strict";
import { overlapAmount, overlaps } from "./collide.ts";

const A = { x: 40, y: 40, w: 60, h: 50 };

test("overlapping by 20 on each axis", () => {
  const B = { x: 80, y: 70, w: 60, h: 50 };
  assert.ok(overlaps(A, B));
  assert.deepEqual(overlapAmount(A, B), { dx: 20, dy: 20 });
});

test("touching at an edge is not overlapping", () => {
  const B = { x: 100, y: 60, w: 60, h: 50 };
  assert.ok(!overlaps(A, B));
  assert.deepEqual(overlapAmount(A, B), { dx: 0, dy: 30 });
});

test("overlapping on x but not on y is not overlapping", () => {
  const B = { x: 70, y: 110, w: 60, h: 40 };
  assert.ok(!overlaps(A, B));
  assert.deepEqual(overlapAmount(A, B), { dx: 30, dy: 0 });
});

test("Ada standing exactly on a rooftop tile only touches it", () => {
  const ada = { x: 38, y: 228, w: 20, h: 28 };      // feet at 256
  const roof = { x: 32, y: 256, w: 32, h: 32 };
  assert.ok(!overlaps(ada, roof));
});
