// A* on the market grid: the shortest four-way path between two cells, or null if there's none.
import { blocked, type Cell, type Market } from "./market.ts";

const key = (c: Cell) => `${c.col},${c.row}`;
const manhattan = (a: Cell, b: Cell) => Math.abs(a.col - b.col) + Math.abs(a.row - b.row);
const STEPS = [[1, 0], [-1, 0], [0, 1], [0, -1]];

export function findPath(m: Market, start: Cell, goal: Cell): Cell[] | null {
  const open = [{ cell: start, g: 0, f: manhattan(start, goal) }];
  const bestG = new Map<string, number>([[key(start), 0]]);
  const cameFrom = new Map<string, Cell>();
  while (open.length > 0) {
    open.sort((a, b) => a.f - b.f);                      // smallest f first (a heap is faster; this is clearer)
    const { cell, g } = open.shift()!;
    if (g > bestG.get(key(cell))!) continue;            // a shorter way here turned up later
    if (cell.col === goal.col && cell.row === goal.row) {
      const path = [cell];
      for (let k = key(cell); cameFrom.has(k); k = key(path[0])) path.unshift(cameFrom.get(k)!);
      return path;
    }
    for (const [dc, dr] of STEPS) {
      const next = { col: cell.col + dc, row: cell.row + dr };
      if (blocked(m, next.col, next.row)) continue;
      const g2 = g + 1;
      if (g2 < (bestG.get(key(next)) ?? Infinity)) {
        bestG.set(key(next), g2);
        cameFrom.set(key(next), cell);
        open.push({ cell: next, g: g2, f: g2 + manhattan(next, goal) });
      }
    }
  }
  return null;
}
