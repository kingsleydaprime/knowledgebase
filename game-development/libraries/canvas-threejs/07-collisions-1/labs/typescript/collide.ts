// Boxes, and whether two of them overlap.

export type Box = { x: number; y: number; w: number; h: number };   // x, y = top-left corner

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
