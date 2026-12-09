import { test } from "node:test";
import assert from "node:assert/strict";
import { cellBox, collideWithMarket, pushOut } from "./collide3d.ts";
import { parseMarket } from "./market.ts";

const r4 = (p: { x: number; z: number }) => [p.x, p.z].map((n) => Math.round(n * 10000) / 10000 + 0);
const stall = cellBox(2, 1);   // x 4 to 6, z 2 to 4

test("a stall cell is a 2 m box", () => {
  assert.deepEqual(stall, { minX: 4, minZ: 2, maxX: 6, maxZ: 4 });
});

test("0.1 m into the side: pushed straight back out to (3.6, 3)", () => {
  assert.deepEqual(r4(pushOut(3.7, 3.0, stall)), [3.6, 3]);
});

test("at the corner: pushed out diagonally to (3.7172, 1.7172)", () => {
  assert.deepEqual(r4(pushOut(3.8, 1.8, stall)), [3.7172, 1.7172]);
});

test("0.5 m away: not touching, not moved", () => {
  assert.deepEqual(pushOut(3.5, 3.0, stall), { x: 3.5, z: 3.0 });
});

test("in the market, walking into the stall at cell (2, 2) from the left stops at x = 3.6", () => {
  const m = parseMarket(`
############
#P.....#..T#
#.##.#.#.#.#
#.##.#...#.#
#....###.#.#
#Y#.......O#
#.#.##.##..#
#...#R..#G.#
#F#...#....#
#####E######`);
  assert.deepEqual(r4(collideWithMarket(m, 3.75, 5.0)), [3.6, 5]);
});
