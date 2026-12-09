import { test } from "node:test";
import assert from "node:assert/strict";
import { advance, DT, newLoop } from "./loop.ts";

test("frames of 10, 10, 10 and 50 ms run 0, 1, 0 and 3 steps", () => {
  const loop = newLoop();
  const steps: number[] = [];
  const alphas: number[] = [];
  for (const frameTime of [0.010, 0.010, 0.010, 0.050]) {
    let n = 0;
    alphas.push(advance(loop, frameTime, () => n++));
    steps.push(n);
  }
  assert.deepEqual(steps, [0, 1, 0, 3]);
  assert.deepEqual(alphas.map((a) => Math.round(a * 10) / 10), [0.6, 0.2, 0.8, 0.8]);
  console.log(`  # steps ${steps.join(", ")}; ${(loop.acc * 1000).toFixed(2)} ms left over`);
});

test("every step gets exactly DT, never the frame time", () => {
  const loop = newLoop();
  const seen: number[] = [];
  advance(loop, 0.05, (dt) => seen.push(dt));
  assert.ok(seen.length > 0 && seen.every((dt) => dt === DT));
});

test("a 2-second stall runs at most 15 steps, not 120", () => {
  const loop = newLoop();
  let n = 0;
  advance(loop, 2.0, () => n++);
  assert.ok(n <= 15, `ran ${n} steps`);
  console.log(`  # a 2 s stall ran ${n} steps`);
});
