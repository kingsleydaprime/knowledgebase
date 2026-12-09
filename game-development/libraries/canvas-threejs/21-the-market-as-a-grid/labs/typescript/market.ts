// The market map: text into stalls, items and starts; cells to and from world positions.
export const CELL = 2;   // each cell is 2 m square
export const ITEM_NAMES: Record<string, string> = { T: "tomatoes", Y: "yam", O: "onions", R: "rice", F: "fish" };

export type Cell = { col: number; row: number };
export type Market = {
  rows: string[];
  cols: number;
  stalls: Cell[];
  items: (Cell & { code: string })[];
  ada: Cell;
  goats: Cell[];
  exit: Cell;
};

export function parseMarket(text: string): Market {
  const rows = text.trim().split("\n").map((line) => line.trim());
  const cols = rows[0].length;
  const m: Market = { rows, cols, stalls: [], items: [], ada: { col: 0, row: 0 }, goats: [], exit: { col: 0, row: 0 } };
  rows.forEach((line, row) => {
    if (line.length !== cols) throw new Error(`row ${row} is ${line.length} wide, not ${cols}`);
    [...line].forEach((ch, col) => {
      if (ch === "#") m.stalls.push({ col, row });
      else if (ch in ITEM_NAMES) m.items.push({ col, row, code: ch });
      else if (ch === "P") m.ada = { col, row };
      else if (ch === "G") m.goats.push({ col, row });
      else if (ch === "E") m.exit = { col, row };
    });
  });
  return m;
}

// The centre of a cell on the floor (y = 0), and the cell a floor position is in.
export const cellToWorld = (c: Cell): { x: number; z: number } => ({ x: c.col * CELL + CELL / 2, z: c.row * CELL + CELL / 2 });
export const worldToCell = (x: number, z: number): Cell => ({ col: Math.floor(x / CELL), row: Math.floor(z / CELL) });

// Outside the map counts as blocked, so nothing walks off the edge.
export function blocked(m: Market, col: number, row: number): boolean {
  if (row < 0 || row >= m.rows.length || col < 0 || col >= m.cols) return true;
  return m.rows[row][col] === "#";
}
