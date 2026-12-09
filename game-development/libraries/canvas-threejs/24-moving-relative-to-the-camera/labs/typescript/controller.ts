// Keys into a direction relative to the camera, one step of walking, and which way Ada faces.
import { normalize, toRadians, vec, type Vec3 } from "./space.ts";

export const WALK_SPEED = 4;   // m/s

// At yaw 0 the camera looks along -z, and its right is +x.
export const forwardOf = (yaw: number): Vec3 => vec(-Math.sin(toRadians(yaw)), 0, -Math.cos(toRadians(yaw)));
export const rightOf = (yaw: number): Vec3 => vec(Math.cos(toRadians(yaw)), 0, -Math.sin(toRadians(yaw)));

// ix: D is +1, A is -1. iz: W is +1, S is -1. Normalised, so diagonals aren't faster.
export function moveDirection(ix: number, iz: number, cameraYaw: number): Vec3 {
  const f = forwardOf(cameraYaw), r = rightOf(cameraYaw);
  return normalize(vec(r.x * ix + f.x * iz, 0, r.z * ix + f.z * iz));
}

export function walk(pos: Vec3, dir: Vec3, dt: number): Vec3 {
  return vec(pos.x + dir.x * WALK_SPEED * dt, pos.y, pos.z + dir.z * WALK_SPEED * dt);
}

// The yaw, in degrees, that turns a model facing -z to face along dir.
export const facingYaw = (dir: Vec3): number => (Math.atan2(-dir.x, -dir.z) * 180) / Math.PI;
