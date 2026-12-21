// Is this feature on for this user? Each user hashes to a bucket from 0 to 99, the same one every time, so a
// user never flips between old and new from one page to the next, and raising the percent only adds users.
export function isOn(feature: string, userId: string, percent: number) {
  return bucket(`${feature}:${userId}`) < percent;
}

// FNV-1a, 32 bits: a fast hash that spreads similar ids like user-1 and user-2 far apart.
export function bucket(key: string) {
  let h = 0x811c9dc5;
  for (const ch of key) {
    h ^= ch.charCodeAt(0);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h % 100;
}
