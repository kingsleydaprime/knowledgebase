// Measuring frames, and drawing only what the camera can see.
import { TILE } from "./level.ts";

export const BUDGET_MS = 1000 / 60;   // 16.67 ms per frame at 60 frames a second

// The last N frame times, kept in a ring: the oldest is overwritten, nothing is allocated per frame.
export class FrameStats {
  times: Float64Array;
  count = 0;
  next = 0;

  constructor(size: number) {
    this.times = new Float64Array(size);
  }

  add(ms: number): void {
    this.times[this.next] = ms;
    this.next = (this.next + 1) % this.times.length;
    this.count = Math.min(this.count + 1, this.times.length);
  }

  worst(): number {
    let w = 0;
    for (let i = 0; i < this.count; i++) w = Math.max(w, this.times[i]);
    return w;
  }

  overBudget(): number {
    let n = 0;
    for (let i = 0; i < this.count; i++) if (this.times[i] > BUDGET_MS) n++;
    return n;
  }
}

// The tile columns the camera can see: draw these, skip the rest.
export function visibleColumns(camX: number, viewW: number, levelCols: number): { first: number; last: number } {
  const first = Math.max(0, Math.floor(camX / TILE));
  const last = Math.min(levelCols - 1, Math.floor((camX + viewW - 1) / TILE));
  return { first, last };
}
