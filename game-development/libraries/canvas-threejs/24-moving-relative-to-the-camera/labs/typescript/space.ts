// Market Maze's 3D maths: vectors, turning about y, and a parent's transform.
export type Vec3 = { x: number; y: number; z: number };

export const vec = (x: number, y: number, z: number): Vec3 => ({ x, y, z });

export function length(v: Vec3): number {
  return Math.hypot(v.x, v.y, v.z);
}

export function normalize(v: Vec3): Vec3 {
  const n = length(v);
  return n > 0 ? vec(v.x / n, v.y / n, v.z / n) : vec(0, 0, 0);
}

export const toRadians = (degrees: number): number => (degrees * Math.PI) / 180;

// Turn a point about the y axis. A positive angle turns +z towards +x (Three.js does the same).
export function rotateY(v: Vec3, degrees: number): Vec3 {
  const t = toRadians(degrees);
  const c = Math.cos(t), s = Math.sin(t);
  return vec(v.x * c + v.z * s, v.y, -v.x * s + v.z * c);
}

// A child's world position: scale, then turn, then move by the parent's position.
export function toWorld(local: Vec3, parentPos: Vec3, parentYaw = 0, parentScale = 1): Vec3 {
  const scaled = vec(local.x * parentScale, local.y * parentScale, local.z * parentScale);
  const turned = rotateY(scaled, parentYaw);
  return vec(turned.x + parentPos.x, turned.y + parentPos.y, turned.z + parentPos.z);
}
