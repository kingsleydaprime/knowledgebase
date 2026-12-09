import { test } from "node:test";
import assert from "node:assert/strict";
import { follow, toScreen } from "./camera.ts";

const LEVEL_W = 1280;
const ada = (centre: number) => ({ x: centre - 10, y: 228, w: 20, h: 28 });

test("past the dead zone's right edge by 16: the camera moves 16", () => {
  const cam = { x: 0, y: 0 };
  follow(cam, ada(400), LEVEL_W);
  assert.equal(cam.x, 16);
});

test("inside the dead zone: the camera stays", () => {
  const cam = { x: 100, y: 0 };
  follow(cam, ada(380), LEVEL_W);
  assert.equal(cam.x, 100);
});

test("clamped at both ends of the level", () => {
  const start = { x: 0, y: 0 };
  follow(start, ada(100), LEVEL_W);
  assert.equal(start.x, 0);
  const end = { x: 500, y: 0 };
  follow(end, ada(1260), LEVEL_W);
  assert.equal(end.x, 640);
});

test("level to screen: a goat at 900 with the camera at 640 is drawn at 260", () => {
  assert.deepEqual(toScreen({ x: 640, y: 0 }, 900, 236), { sx: 260, sy: 236 });
});
