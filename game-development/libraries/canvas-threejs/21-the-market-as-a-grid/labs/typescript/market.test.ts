import { test } from "node:test";
import assert from "node:assert/strict";
import { blocked, cellToWorld, parseMarket, worldToCell } from "./market.ts";

// game-development/data/market.txt
const MARKET = `
############
#P.....#..T#
#.##.#.#.#.#
#.##.#...#.#
#....###.#.#
#Y#.......O#
#.#.##.##..#
#...#R..#G.#
#F#...#....#
#####E######
`;

test("the market has 63 stall cells, 5 items, one goat, and Ada at (1, 1)", () => {
  const m = parseMarket(MARKET);
  assert.equal(m.cols, 12);
  assert.equal(m.rows.length, 10);
  assert.equal(m.stalls.length, 63);
  assert.deepEqual(m.items.map((i) => i.code).sort(), ["F", "O", "R", "T", "Y"]);
  assert.deepEqual(m.ada, { col: 1, row: 1 });
  assert.deepEqual(m.goats, [{ col: 9, row: 7 }]);
  assert.deepEqual(m.exit, { col: 5, row: 9 });
});

test("cells to world: Ada's cell is centred at (3, 3), the exit at (11, 19), the tomatoes at (21, 3)", () => {
  const m = parseMarket(MARKET);
  assert.deepEqual(cellToWorld(m.ada), { x: 3, z: 3 });
  assert.deepEqual(cellToWorld(m.exit), { x: 11, z: 19 });
  assert.deepEqual(cellToWorld(m.items.find((i) => i.code === "T")!), { x: 21, z: 3 });
});

test("world to cell: (7.9, 4.1) is in cell (3, 2)", () => {
  assert.deepEqual(worldToCell(7.9, 4.1), { col: 3, row: 2 });
  assert.deepEqual(worldToCell(12.5, 0.4), { col: 6, row: 0 });
});

test("stalls and the outside are blocked; walkways aren't", () => {
  const m = parseMarket(MARKET);
  assert.equal(blocked(m, 0, 0), true);
  assert.equal(blocked(m, 2, 2), true);
  assert.equal(blocked(m, 1, 1), false);
  assert.equal(blocked(m, -1, 3), true);
  assert.equal(blocked(m, 4, 10), true);
});

test("a ragged map is refused", () => {
  assert.throws(() => parseMarket("####\n#.#\n####"), /row 1 is 3 wide/);
});
