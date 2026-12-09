// The level is a grid of 32-pixel tiles, written as text.

export const TILE = 32;

export type Level = { rows: string[]; cols: number; height: number };

export function parseLevel(text: string): Level {
  const rows = text.trim().split("\n").map((r) => r.trim());
  const cols = rows[0].length;
  for (const r of rows) {
    if (r.length !== cols) throw new Error(`every row needs ${cols} tiles, one has ${r.length}`);
  }
  return { rows, cols, height: rows.length };
}

// Which tile a pixel coordinate falls in.
export function toTile(px: number): number {
  return Math.floor(px / TILE);
}

export function tileAt(level: Level, tx: number, ty: number): string {
  if (tx < 0 || tx >= level.cols) return "#";          // the sides are walls
  if (ty < 0 || ty >= level.height) return ".";        // open sky above, a drop below
  return level.rows[ty][tx];
}

export function isSolid(level: Level, tx: number, ty: number): boolean {
  return tileAt(level, tx, ty) === "#";
}

// Every tile of one kind, as tile coordinates: the start, the puff-puff, the goats.
export function find(level: Level, kind: string): { tx: number; ty: number }[] {
  const found: { tx: number; ty: number }[] = [];
  level.rows.forEach((row, ty) => {
    for (let tx = 0; tx < row.length; tx++) if (row[tx] === kind) found.push({ tx, ty });
  });
  return found;
}
