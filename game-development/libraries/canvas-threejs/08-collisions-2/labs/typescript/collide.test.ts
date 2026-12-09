import { test } from "node:test";
import assert from "node:assert/strict";
import { moveX, moveY } from "./collide.ts";
import { parseLevel } from "./level.ts";

// A wall in column 5 (x 160 to 192) and a floor in row 2 (y 64 to 96).
const level = parseLevel(`
  .....#....
  .....#....
  ##########
`);
const body = (x: number, y: number, vx = 0, vy = 0) => ({ x, y, w: 20, h: 28, vx, vy, onGround: false });

test("running into the wall: pushed back to x = 140", () => {
  const ada = body(138, 36, 220);
  assert.ok(moveX(ada, level, 220 / 60));        // 3.67 px: right edge 161.67, inside column 5
  assert.equal(ada.x, 140);
  assert.equal(ada.vx, 0);
});

test("falling onto the floor at 900 px/s: lands at y = 36, on the ground", () => {
  const ada = body(40, 34, 0, 900);
  assert.ok(moveY(ada, level, 900 / 60));        // 15 px: feet from 62 to 77, inside row 2
  assert.equal(ada.y, 36);
  assert.ok(ada.onGround && ada.vy === 0);
});

test("standing still: sinks 0.5 px, is pushed back, and is on the ground again", () => {
  const ada = body(40, 36, 0, 30);
  moveY(ada, level, 30 / 60);
  assert.equal(ada.y, 36);
  assert.ok(ada.onGround);
});

test("touching the wall exactly is not inside it", () => {
  const ada = body(140, 36);
  assert.ok(!moveX(ada, level, 0.0));
  assert.equal(ada.x, 140);
});
