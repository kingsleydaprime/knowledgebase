// The camera: which 640 × 352 window of the level is on screen.
import type { Box } from "./collide.ts";

export const VIEW_W = 640;
export const VIEW_H = 352;
export const DEAD_ZONE = 64;   // Ada can move 64 px either side of the middle before the camera follows

export type Camera = { x: number; y: number };

export function follow(cam: Camera, target: Box, levelWidth: number): void {
  const centre = target.x + target.w / 2;
  const left = cam.x + VIEW_W / 2 - DEAD_ZONE;
  const right = cam.x + VIEW_W / 2 + DEAD_ZONE;
  if (centre < left) cam.x -= left - centre;
  else if (centre > right) cam.x += centre - right;
  cam.x = Math.max(0, Math.min(cam.x, levelWidth - VIEW_W));   // never show past the level's ends
}

// Where a point in the level appears on the screen.
export function toScreen(cam: Camera, x: number, y: number): { sx: number; sy: number } {
  return { sx: Math.round(x - cam.x), sy: Math.round(y - cam.y) };
}
