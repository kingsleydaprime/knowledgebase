// Which picture of Ada to draw: pick the animation from what she's doing,
// then the frame from how long she's been doing it.

export const FRAME = 32;   // each picture in the sheet is 32 × 32 px

export type AnimName = "idle" | "run" | "jump" | "fall";
type Anim = { row: number; frames: number; fps: number };

export const ANIMS: Record<AnimName, Anim> = {
  idle: { row: 0, frames: 2, fps: 2 },
  run: { row: 1, frames: 6, fps: 12 },
  jump: { row: 2, frames: 1, fps: 1 },
  fall: { row: 3, frames: 1, fps: 1 },
};

export function pickAnim(p: { vx: number; vy: number; onGround: boolean }): AnimName {
  if (!p.onGround) return p.vy < 0 ? "jump" : "fall";
  return Math.abs(p.vx) > 10 ? "run" : "idle";
}

export type Animator = { name: AnimName; time: number };

// Call once per step. Switching animation starts the new one from its first frame.
export function tick(a: Animator, name: AnimName, dt: number): void {
  if (name !== a.name) { a.name = name; a.time = 0; } else a.time += dt;
}

// The part of the sheet to copy for the current frame.
export function sourceRect(a: Animator): { sx: number; sy: number } {
  const anim = ANIMS[a.name];
  const frame = Math.floor(a.time * anim.fps) % anim.frames;
  return { sx: frame * FRAME, sy: anim.row * FRAME };
}
