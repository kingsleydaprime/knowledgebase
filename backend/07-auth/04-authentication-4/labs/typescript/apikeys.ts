import { createHash, randomBytes, timingSafeEqual } from "node:crypto";

export type KeyRow = {
  id: string; owner: string; scopes: string[]; hash: string;
  createdAt: number; expiresAt: number | null; lastUsed: number | null;
};
const sha = (s: string) => Buffer.from(createHash("sha256").update(s).digest("hex"));

// A key looks like mp_live_3f9a1c27_<43 random characters>. The prefix says whose key it is
// to anyone who finds it (and to secret scanners); the id finds the row; only a hash of the key is kept.
export function createKey(rows: Map<string, KeyRow>, owner: string, scopes: string[], now: number) {
  const id = randomBytes(4).toString("hex");
  const key = `mp_live_${id}_${randomBytes(32).toString("base64url")}`;
  rows.set(id, { id, owner, scopes, hash: sha(key).toString(), createdAt: now, expiresAt: null, lastUsed: null });
  return key;   // shown to the partner once; never stored, never shown again
}

export type Check = { ok: true; owner: string } | { ok: false; status: 401 | 403; reason: string };

export function checkKey(rows: Map<string, KeyRow>, header: string | undefined, scope: string, now: number): Check {
  const key = header?.startsWith("Bearer ") ? header.slice(7) : "";
  const row = rows.get(key.split("_")[2] ?? "");
  if (!row || !timingSafeEqual(sha(key), Buffer.from(row.hash))) return { ok: false, status: 401, reason: "unknown key" };
  if (row.expiresAt !== null && now >= row.expiresAt) return { ok: false, status: 401, reason: "key expired" };
  if (!row.scopes.includes(scope)) return { ok: false, status: 403, reason: `key lacks ${scope}` };
  row.lastUsed = now;
  return { ok: true, owner: row.owner };
}

// Rotating: the new key works at once, and the old one keeps working for a day, so the partner can switch over.
export function rotate(rows: Map<string, KeyRow>, oldId: string, now: number, overlapMs = 24 * 3600_000) {
  const old = rows.get(oldId)!;
  old.expiresAt = now + overlapMs;
  return createKey(rows, old.owner, old.scopes, now);
}

export const revoke = (rows: Map<string, KeyRow>, id: string, now: number) => { rows.get(id)!.expiresAt = now; };
