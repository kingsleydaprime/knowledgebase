// Ada is a circle on the floor; stalls are boxes. Push her out of any she overlaps.
import { blocked, CELL, type Market, worldToCell } from "./market.ts";

export const ADA_RADIUS = 0.4;   // m

export type Box2 = { minX: number; minZ: number; maxX: number; maxZ: number };

export const cellBox = (col: number, row: number): Box2 => ({
  minX: col * CELL, minZ: row * CELL, maxX: col * CELL + CELL, maxZ: row * CELL + CELL,
});

export function pushOut(x: number, z: number, b: Box2, radius = ADA_RADIUS): { x: number; z: number } {
  const nx = Math.min(Math.max(x, b.minX), b.maxX);   // the box's nearest point to the centre
  const nz = Math.min(Math.max(z, b.minZ), b.maxZ);
  const dx = x - nx, dz = z - nz;
  const d = Math.hypot(dx, dz);
  if (d >= radius || d === 0) return { x, z };         // clear (or the centre is inside: can't tell which way)
  const k = (radius - d) / d;                          // stretch (dx, dz) until it's exactly radius long
  return { x: x + dx * k, z: z + dz * k };
}

// Check the 3 × 3 cells around Ada and push her out of every stall among them.
export function collideWithMarket(m: Market, x: number, z: number): { x: number; z: number } {
  const c = worldToCell(x, z);
  let p = { x, z };
  for (let row = c.row - 1; row <= c.row + 1; row++) {
    for (let col = c.col - 1; col <= c.col + 1; col++) {
      if (blocked(m, col, row)) p = pushOut(p.x, p.z, cellBox(col, row));
    }
  }
  return p;
}
