// The goat: walks up and down its rooftop, and charges when Ada comes close.
import { type Body, type Box, moveX, moveY } from "./collide.ts";
import { type Level, TILE, isSolid, toTile } from "./level.ts";
import { GRAVITY, MAX_FALL } from "./player.ts";

export const PATROL_SPEED = 60;   // px/s
export const CHASE_SPEED = 110;   // px/s
export const NOTICE = 160;        // starts chasing when Ada is this close (px, sideways)
export const GIVE_UP = 240;       // stops chasing when she gets this far away
export const SAME_LEVEL = 48;     // and only if she's roughly on its level (px, up or down)

export type GoatState = "patrol" | "chase";
export type Goat = Body & { state: GoatState; dir: 1 | -1; alive: boolean };

export function newGoat(tx: number, ty: number): Goat {
  const w = 24, h = 20;
  return {
    x: tx * TILE + (TILE - w) / 2, y: (ty + 1) * TILE - h, w, h,
    vx: 0, vy: 0, onGround: false, state: "patrol", dir: -1, alive: true,
  };
}

// Is there a wall in front, or no floor in front? Then turn round.
export function blockedAhead(g: Goat, level: Level): boolean {
  const aheadX = g.dir > 0 ? g.x + g.w + 1 : g.x - 1;
  const tx = toTile(aheadX);
  const feet = toTile(g.y + g.h - 1);
  return isSolid(level, tx, feet) || !isSolid(level, tx, feet + 1);
}

// The state machine: what the goat is doing decides how it reacts.
export function think(g: Goat, ada: Box): void {
  const dx = (ada.x + ada.w / 2) - (g.x + g.w / 2);
  const dy = Math.abs((ada.y + ada.h) - (g.y + g.h));
  const sees = dy <= SAME_LEVEL;
  if (g.state === "patrol" && sees && Math.abs(dx) <= NOTICE) g.state = "chase";
  else if (g.state === "chase" && (!sees || Math.abs(dx) > GIVE_UP)) g.state = "patrol";
  if (g.state === "chase") g.dir = dx >= 0 ? 1 : -1;
}

export function updateGoat(g: Goat, ada: Box, level: Level, dt: number): void {
  if (!g.alive) return;
  think(g, ada);
  if (blockedAhead(g, level)) {
    if (g.state === "patrol") g.dir = g.dir === 1 ? -1 : 1;   // patrolling: turn round
    else { g.vx = 0; return; }                                // chasing: stop at the edge, don't jump off
  }
  g.vx = g.dir * (g.state === "chase" ? CHASE_SPEED : PATROL_SPEED);
  g.vy = Math.min(g.vy + GRAVITY * dt, MAX_FALL);
  g.onGround = false;
  moveX(g, level, g.vx * dt);
  moveY(g, level, g.vy * dt);
}
