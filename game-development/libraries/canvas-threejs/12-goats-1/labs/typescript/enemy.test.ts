import { test } from "node:test";
import assert from "node:assert/strict";
import { find, parseLevel } from "./level.ts";
import { newGoat, updateGoat } from "./enemy.ts";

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

test("the goat starts at (388, 236) on tile (12, 7)", () => {
  const level = parseLevel(LEVEL1);
  const { tx, ty } = find(level, "G")[0];
  const g = newGoat(tx, ty);
  assert.deepEqual([g.x, g.y], [388, 236]);
});

test("it patrols between the drop at column 9 and the wall at column 15", () => {
  const level = parseLevel(LEVEL1);
  const g = newGoat(12, 7);
  let left = Infinity, right = -Infinity, turns = 0, dir = g.dir;
  for (let i = 0; i < 60 * 20; i++) {          // 20 seconds
    updateGoat(g, level, 1 / 60);
    left = Math.min(left, g.x);
    right = Math.max(right, g.x + g.w);
    if (g.dir !== dir) { turns++; dir = g.dir; }
  }
  assert.ok(left >= 319 && right <= 480, `walked from ${left} to ${right}`);
  assert.ok(turns >= 4);
  assert.equal(g.y, 236);                       // never fell off
  console.log(`  # patrolled x ${left.toFixed(1)} to ${right.toFixed(1)}, turned ${turns} times`);
});
