// The follow camera: where it wants to sit behind Ada, and how it eases there.
import { toRadians, vec, type Vec3 } from "./space.ts";

export const CAM_DISTANCE = 6;    // m from the look point
export const CAM_PITCH = 30;      // degrees, tilted down
export const LOOK_HEIGHT = 1;     // the camera aims 1 m above Ada's feet
export const CAM_STIFFNESS = 10;  // k: bigger catches up faster

export const lookPoint = (ada: Vec3): Vec3 => vec(ada.x, ada.y + LOOK_HEIGHT, ada.z);

// Back along the camera's own forward direction, and up.
export function cameraTarget(ada: Vec3, yawDegrees: number): Vec3 {
  const t = toRadians(yawDegrees), p = toRadians(CAM_PITCH);
  const look = lookPoint(ada);
  const back = CAM_DISTANCE * Math.cos(p);
  return vec(look.x + back * Math.sin(t), look.y + CAM_DISTANCE * Math.sin(p), look.z + back * Math.cos(t));
}

// The share of the gap to close this step: the same share per second at any frame rate.
export const dampShare = (k: number, dt: number): number => 1 - Math.exp(-k * dt);

export function damp(from: Vec3, to: Vec3, k: number, dt: number): Vec3 {
  const s = dampShare(k, dt);
  return vec(from.x + (to.x - from.x) * s, from.y + (to.y - from.y) * s, from.z + (to.z - from.z) * s);
}
