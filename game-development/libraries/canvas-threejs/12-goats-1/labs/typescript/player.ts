// Ada: running, gravity, jumping, and the small tricks that make jumping feel fair.
import { type Body, moveX, moveY } from "./collide.ts";
import type { Input } from "./input.ts";
import { type Level, TILE } from "./level.ts";

export const GRAVITY = 1800;      // px/s², pulling down
export const RUN_SPEED = 220;     // px/s, top running speed
export const RUN_ACCEL = 2000;    // px/s², speeding up while a direction is held
export const STOP_DECEL = 2400;   // px/s², slowing down when nothing is held
export const JUMP_SPEED = 620;    // px/s, upward speed at take-off
export const MAX_FALL = 900;      // px/s, never fall faster than this
export const COYOTE_STEPS = 6;    // can still jump for 6 steps (0.1 s) after leaving a ledge
export const BUFFER_STEPS = 6;    // a jump pressed up to 6 steps before landing still counts
export const JUMP_CUT = 0.5;      // letting go of jump early halves the upward speed

export type Player = Body & { coyote: number; buffer: number; facing: 1 | -1 };

export function newPlayer(tx: number, ty: number): Player {
  const w = 20, h = 28;
  return {
    x: tx * TILE + (TILE - w) / 2, y: (ty + 1) * TILE - h, w, h,
    vx: 0, vy: 0, onGround: false, coyote: 0, buffer: 0, facing: 1,
  };
}

// Move v towards target by at most maxDelta, without overshooting.
export function approach(v: number, target: number, maxDelta: number): number {
  return v < target ? Math.min(v + maxDelta, target) : Math.max(v - maxDelta, target);
}

export function updatePlayer(p: Player, input: Input, level: Level, dt: number): void {
  // 1. Running
  const dir = (input.isHeld("right") ? 1 : 0) - (input.isHeld("left") ? 1 : 0);
  p.vx = approach(p.vx, dir * RUN_SPEED, (dir !== 0 ? RUN_ACCEL : STOP_DECEL) * dt);
  if (dir !== 0) p.facing = dir as 1 | -1;

  // 2. Jumping: remember the press for a few steps, allow it for a few steps after the ledge
  if (input.wasPressed("jump")) p.buffer = BUFFER_STEPS;
  if (p.buffer > 0 && p.coyote > 0) {
    p.vy = -JUMP_SPEED;
    p.buffer = 0;
    p.coyote = 0;
  }
  if (input.wasReleased("jump") && p.vy < 0) p.vy *= JUMP_CUT;   // a short tap, a short hop

  // 3. Gravity, then move: x first, then y
  p.vy = Math.min(p.vy + GRAVITY * dt, MAX_FALL);
  p.onGround = false;
  moveX(p, level, p.vx * dt);
  moveY(p, level, p.vy * dt);

  // 4. Count the timers down
  p.coyote = p.onGround ? COYOTE_STEPS : Math.max(0, p.coyote - 1);
  p.buffer = Math.max(0, p.buffer - 1);
}
