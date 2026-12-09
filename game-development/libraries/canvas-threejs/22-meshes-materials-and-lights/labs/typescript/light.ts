// Lambert lighting with an ambient floor: what Three.js's MeshLambertMaterial works out per pixel.
import { normalize, type Vec3 } from "./space.ts";

export const AMBIENT = 0.25;   // light that reaches every face, standing in for light bounced off everything else

// How directly a surface faces the light: 1 head-on, 0 side-on or facing away.
export function lambert(normal: Vec3, toLight: Vec3): number {
  const n = normalize(normal), l = normalize(toLight);
  return Math.max(0, n.x * l.x + n.y * l.y + n.z * l.z);
}

// The share of the surface's colour that shows.
export const shade = (normal: Vec3, toLight: Vec3): number => AMBIENT + (1 - AMBIENT) * lambert(normal, toLight);
