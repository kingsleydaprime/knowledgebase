// Boxes, and moving a box through the tile map without passing into solid tiles.
import { type Level, TILE, isSolid, toTile } from "./level.ts";

export type Box = { x: number; y: number; w: number; h: number };   // x, y = top-left corner
export type Body = Box & { vx: number; vy: number; onGround: boolean };

const EPS = 0.001;  // so a box that exactly touches a tile edge isn't counted as inside it

// Two boxes overlap when they overlap on x AND on y.
export function overlaps(a: Box, b: Box): boolean {
  return a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
}

// How far they overlap on each axis (0 when they don't touch on that axis).
export function overlapAmount(a: Box, b: Box): { dx: number; dy: number } {
  const dx = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
  const dy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
  return { dx: Math.max(0, dx), dy: Math.max(0, dy) };
}

// Move along x only. If the box ends up inside a solid tile, push it back to the tile's edge.
export function moveX(b: Body, level: Level, dx: number): boolean {
  b.x += dx;
  const top = toTile(b.y);
  const bottom = toTile(b.y + b.h - EPS);
  if (dx > 0) {
    const tx = toTile(b.x + b.w - EPS);
    for (let ty = top; ty <= bottom; ty++) {
      if (isSolid(level, tx, ty)) { b.x = tx * TILE - b.w; b.vx = 0; return true; }
    }
  } else if (dx < 0) {
    const tx = toTile(b.x);
    for (let ty = top; ty <= bottom; ty++) {
      if (isSolid(level, tx, ty)) { b.x = (tx + 1) * TILE; b.vx = 0; return true; }
    }
  }
  return false;
}

// Move along y only. Landing on a tile sets onGround.
export function moveY(b: Body, level: Level, dy: number): boolean {
  b.y += dy;
  const left = toTile(b.x);
  const right = toTile(b.x + b.w - EPS);
  if (dy > 0) {
    const ty = toTile(b.y + b.h - EPS);
    for (let tx = left; tx <= right; tx++) {
      if (isSolid(level, tx, ty)) { b.y = ty * TILE - b.h; b.vy = 0; b.onGround = true; return true; }
    }
  } else if (dy < 0) {
    const ty = toTile(b.y);
    for (let tx = left; tx <= right; tx++) {
      if (isSolid(level, tx, ty)) { b.y = (ty + 1) * TILE; b.vy = 0; return true; }
    }
  }
  return false;
}
