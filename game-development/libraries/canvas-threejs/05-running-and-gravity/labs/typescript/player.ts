// Ada: running and jumping, with a flat floor for now (tiles come in lesson 08).
import type { Input } from "./input.ts";

export const GRAVITY = 1800;      // px/s², pulling down
export const RUN_SPEED = 220;     // px/s, top running speed
export const RUN_ACCEL = 2000;    // px/s², speeding up while a direction is held
export const STOP_DECEL = 2400;   // px/s², slowing down when nothing is held
export const JUMP_SPEED = 620;    // px/s, upward speed at take-off
export const MAX_FALL = 900;      // px/s, never fall faster than this
export const FLOOR_Y = 288;       // the top of the rooftop strip

export type Player = { x: number; y: number; w: number; h: number; vx: number; vy: number; onGround: boolean };

export function newPlayer(x: number, y: number): Player {
  return { x, y, w: 20, h: 28, vx: 0, vy: 0, onGround: false };
}

// Move v towards target by at most maxDelta, without overshooting.
export function approach(v: number, target: number, maxDelta: number): number {
  return v < target ? Math.min(v + maxDelta, target) : Math.max(v - maxDelta, target);
}

export function updatePlayer(p: Player, input: Input, dt: number): void {
  const dir = (input.isHeld("right") ? 1 : 0) - (input.isHeld("left") ? 1 : 0);
  p.vx = approach(p.vx, dir * RUN_SPEED, (dir !== 0 ? RUN_ACCEL : STOP_DECEL) * dt);

  if (p.onGround && input.wasPressed("jump")) {
    p.vy = -JUMP_SPEED;
    p.onGround = false;
  }

  p.vy = Math.min(p.vy + GRAVITY * dt, MAX_FALL);   // velocity first…
  p.x += p.vx * dt;                                 // …then position
  p.y += p.vy * dt;

  if (p.y + p.h >= FLOOR_Y) {                       // the floor
    p.y = FLOOR_Y - p.h;
    p.vy = 0;
    p.onGround = true;
  }
}
