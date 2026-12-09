// The goat: walks up and down its rooftop, turning at walls and drops.
import { type Body, moveX, moveY } from "./collide.ts";
import { type Level, TILE, isSolid, toTile } from "./level.ts";
import { GRAVITY, MAX_FALL } from "./player.ts";

export const PATROL_SPEED = 60;   // px/s

export type Goat = Body & { dir: 1 | -1; alive: boolean };

export function newGoat(tx: number, ty: number): Goat {
  const w = 24, h = 20;
  return {
    x: tx * TILE + (TILE - w) / 2, y: (ty + 1) * TILE - h, w, h,
    vx: 0, vy: 0, onGround: false, dir: -1, alive: true,
  };
}

// Is there a wall in front, or no floor in front? Then turn round.
export function blockedAhead(g: Goat, level: Level): boolean {
  const aheadX = g.dir > 0 ? g.x + g.w + 1 : g.x - 1;
  const tx = toTile(aheadX);
  const feet = toTile(g.y + g.h - 1);
  return isSolid(level, tx, feet) || !isSolid(level, tx, feet + 1);
}

export function updateGoat(g: Goat, level: Level, dt: number): void {
  if (!g.alive) return;
  if (blockedAhead(g, level)) g.dir = g.dir === 1 ? -1 : 1;
  g.vx = g.dir * PATROL_SPEED;
  g.vy = Math.min(g.vy + GRAVITY * dt, MAX_FALL);
  g.onGround = false;
  moveX(g, level, g.vx * dt);
  moveY(g, level, g.vy * dt);
}
