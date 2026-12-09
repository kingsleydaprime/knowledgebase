import { test } from "node:test";
import assert from "node:assert/strict";
import { pickAnim, sourceRect, tick } from "./anim.ts";

test("the animation comes from what Ada is doing", () => {
  assert.equal(pickAnim({ vx: 0, vy: -300, onGround: false }), "jump");
  assert.equal(pickAnim({ vx: 0, vy: 250, onGround: false }), "fall");
  assert.equal(pickAnim({ vx: 220, vy: 0, onGround: true }), "run");
  assert.equal(pickAnim({ vx: 5, vy: 0, onGround: true }), "idle");
});

test("the frame comes from the time: run at 0.30 s is sx 96, sy 32", () => {
  assert.deepEqual(sourceRect({ name: "run", time: 0.30 }), { sx: 96, sy: 32 });
  assert.deepEqual(sourceRect({ name: "run", time: 0.50 }), { sx: 0, sy: 32 });   // looped round
  assert.deepEqual(sourceRect({ name: "idle", time: 0.75 }), { sx: 32, sy: 0 });
  assert.deepEqual(sourceRect({ name: "jump", time: 3 }), { sx: 0, sy: 64 });
});

test("changing animation starts the new one from frame 0", () => {
  const a = { name: "run" as const, time: 0.4 } as { name: "run" | "jump" | "idle" | "fall"; time: number };
  tick(a, "jump", 1 / 60);
  assert.deepEqual(a, { name: "jump", time: 0 });
  tick(a, "jump", 1 / 60);
  assert.ok(Math.abs(a.time - 1 / 60) < 1e-12);
});
