import { test } from "node:test";
import assert from "node:assert/strict";
import { find, isSolid, parseLevel, tileAt, toTile } from "./level.ts";

const LEVEL1 = `
  ........................................
  ........................................
  ................*.*.....................
  ...............#####.........*..........
  ........*.............###...###.......F.
  .......###.......................######.
  ..*...........................*.........
  .P...####...G..##.........#####.........
  ########..##########...########...######
  ########..##########...########...######
  ########..##########...########...######
`;

test("level 1 is 40 by 11 tiles", () => {
  const level = parseLevel(LEVEL1);
  assert.equal(level.cols, 40);
  assert.equal(level.height, 11);
});

test("pixels to tiles round down", () => {
  assert.deepEqual([toTile(100), toTile(200)], [3, 6]);
  assert.deepEqual([toTile(32), toTile(64)], [1, 2]);
  assert.equal(toTile(31.9), 0);
  assert.equal(toTile(-1), -1);
});

test("what's solid, inside and outside the map", () => {
  const level = parseLevel(LEVEL1);
  assert.ok(isSolid(level, 0, 8));          // the first rooftop
  assert.ok(!isSolid(level, 8, 8));         // the first gap
  assert.ok(isSolid(level, -1, 3));         // left of the map: a wall
  assert.ok(!isSolid(level, 5, 11));        // below the map: a drop
  assert.equal(tileAt(level, 5, -1), ".");  // above the map: sky
});

test("find the start, the goat, six puff-puff and the flag", () => {
  const level = parseLevel(LEVEL1);
  assert.deepEqual(find(level, "P"), [{ tx: 1, ty: 7 }]);
  assert.deepEqual(find(level, "G"), [{ tx: 12, ty: 7 }]);
  assert.equal(find(level, "*").length, 6);
  assert.deepEqual(find(level, "F"), [{ tx: 38, ty: 4 }]);
});

test("rows of different lengths are refused", () => {
  assert.throws(() => parseLevel("...\n.."), /every row needs 3 tiles/);
});
