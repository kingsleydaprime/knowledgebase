import { test } from "node:test";
import assert from "node:assert/strict";
import { findPath } from "./astar.ts";
import { blocked, type Cell, parseMarket } from "./market.ts";

const MARKET = parseMarket(`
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

const steps = (p: Cell[] | null) => (p ? p.length - 1 : -1);

test("the small grid: round the wall in 7 steps", () => {
  const small = parseMarket("......\n..#...\n..#...\n......");
  assert.equal(steps(findPath(small, { col: 0, row: 1 }, { col: 5, row: 1 })), 7);
});

test("the goat at (9, 7) reaches Ada at (1, 1) in 14 steps", () => {
  const path = findPath(MARKET, MARKET.goats[0], MARKET.ada)!;
  assert.equal(steps(path), 14);
  assert.deepEqual(path[0], { col: 9, row: 7 });
  assert.deepEqual(path[path.length - 1], { col: 1, row: 1 });
});

test("every step moves one cell onto a walkway", () => {
  const path = findPath(MARKET, MARKET.goats[0], MARKET.ada)!;
  for (let i = 1; i < path.length; i++) {
    const d = Math.abs(path[i].col - path[i - 1].col) + Math.abs(path[i].row - path[i - 1].row);
    assert.equal(d, 1);
    assert.equal(blocked(MARKET, path[i].col, path[i].row), false);
  }
});

test("from Ada's start: yam 4, fish 7, rice 12, exit 12, tomatoes 13, onions 13", () => {
  const to = (code: string) => steps(findPath(MARKET, MARKET.ada, MARKET.items.find((i) => i.code === code)!));
  assert.deepEqual([to("Y"), to("F"), to("R"), to("T"), to("O")], [4, 7, 12, 13, 13]);
  assert.equal(steps(findPath(MARKET, MARKET.ada, MARKET.exit)), 12);
});

test("a cell walled in on every side has no path", () => {
  const shut = parseMarket(".....\n.###.\n.#.#.\n.###.\n.....");
  assert.equal(findPath(shut, { col: 0, row: 0 }, { col: 2, row: 2 }), null);
});
