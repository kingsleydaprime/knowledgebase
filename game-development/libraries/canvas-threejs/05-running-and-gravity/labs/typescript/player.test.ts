import { test } from "node:test";
import assert from "node:assert/strict";
import { Input } from "./input.ts";
import { FLOOR_Y, newPlayer, updatePlayer } from "./player.ts";

const DT = 1 / 60;

function standing() {
  const p = newPlayer(100, FLOOR_Y - 28);
  const input = new Input();
  updatePlayer(p, input, DT);           // settle onto the floor
  input.endStep();
  return { p, input };
}

test("holding right: +33.3 px/s per step, 220 on the 7th step", () => {
  const { p, input } = standing();
  input.keyDown("ArrowRight");
  const speeds: number[] = [];
  for (let i = 0; i < 8; i++) { updatePlayer(p, input, DT); input.endStep(); speeds.push(p.vx); }
  assert.ok(Math.abs(speeds[0] - 33.333) < 0.01);
  assert.ok(speeds[5] < 220 && speeds[6] === 220);
});

test("a held jump peaks 101.7 px up after 20 steps, below the formula's 106.8", () => {
  const { p, input } = standing();
  const start = p.y;
  input.keyDown("Space");
  let highest = 0, apexStep = 0;
  for (let i = 1; i <= 60; i++) {
    updatePlayer(p, input, DT); input.endStep();
    if (start - p.y > highest) { highest = start - p.y; apexStep = i; }
  }
  assert.equal(Math.round(highest * 10) / 10, 101.7);
  assert.equal(apexStep, 20);
  console.log(`  # jump peaked ${highest.toFixed(2)} px up, on step ${apexStep}`);
});

test("one press jumps once, even while the key stays down", () => {
  const { p, input } = standing();
  input.keyDown("Space");
  let takeOffs = 0;
  for (let i = 0; i < 120; i++) {
    const wasOnGround = p.onGround;
    updatePlayer(p, input, DT); input.endStep();
    if (wasOnGround && p.vy < 0) takeOffs++;
  }
  assert.equal(takeOffs, 1);
});
