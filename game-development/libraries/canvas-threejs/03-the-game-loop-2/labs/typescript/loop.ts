// The fixed-timestep loop: the game always moves in steps of exactly 1/60 s,
// however fast or slow the screen draws.

export const DT = 1 / 60;        // one simulation step, in seconds
export const MAX_FRAME = 0.25;   // never catch up more than a quarter of a second

export type Loop = { acc: number };  // time waiting to be simulated

export function newLoop(): Loop {
  return { acc: 0 };
}

// Feed in how long the last frame took. Runs `step` 0, 1 or more times
// and returns how far we are towards the next step (0 to 1), for drawing.
export function advance(loop: Loop, frameTime: number, step: (dt: number) => void): number {
  loop.acc += Math.min(frameTime, MAX_FRAME);
  while (loop.acc >= DT) {
    step(DT);
    loop.acc -= DT;
  }
  return loop.acc / DT;
}
