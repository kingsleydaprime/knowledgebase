import { test } from "node:test";
import assert from "node:assert/strict";
import { touch } from "./combat.ts";
import { newGoat, think } from "./enemy.ts";

// Ada's box, with her centre `dx` px to the right of the goat's centre and her feet `up` px higher.
const adaNear = (g: { x: number; y: number; w: number; h: number }, dx: number, up = 0) =>
  ({ x: g.x + g.w / 2 + dx - 10, y: g.y + g.h - 28 - up, w: 20, h: 28 });

test("patrol → chase within 160 px; stays patrol at 200", () => {
  const g = newGoat(12, 7);
  think(g, adaNear(g, 200));
  assert.equal(g.state, "patrol");
  think(g, adaNear(g, 150));
  assert.equal(g.state, "chase");
});

test("chasing at 200 keeps chasing; past 240 it gives up", () => {
  const g = newGoat(12, 7);
  g.state = "chase";
  think(g, adaNear(g, 200));
  assert.equal(g.state, "chase");
  think(g, adaNear(g, 250));
  assert.equal(g.state, "patrol");
});

test("Ada 96 px higher, on a platform, isn't chased", () => {
  const g = newGoat(12, 7);
  think(g, adaNear(g, 100, 96));
  assert.equal(g.state, "patrol");
});

test("stomp from above, hurt from the side, hurt from too low", () => {
  const goat = { x: 388, y: 236, w: 24, h: 20, alive: true };
  assert.equal(touch({ x: 390, y: 210, w: 20, h: 28, vy: 300 }, 234, goat), "stomp");
  assert.equal(touch({ x: 370, y: 228, w: 20, h: 28, vy: 0 }, 256, goat), "hurt");
  assert.equal(touch({ x: 390, y: 214, w: 20, h: 28, vy: 300 }, 248, goat), "hurt");
  assert.equal(touch({ x: 300, y: 228, w: 20, h: 28, vy: 0 }, 256, goat), "none");
});
