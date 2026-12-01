import { createHash, randomBytes } from "node:crypto";

// The first way, for comparison: the next number as the session id.
let next = 1000;
export const guessableId = () => String(next++);

export type Session = { customerId: number; createdAt: number; lastSeen: number };
export const IDLE_MS = 30 * 60_000;                 // ends after 30 minutes with no requests
export const ABSOLUTE_MS = 7 * 24 * 60 * 60_000;    // and 7 days after login, however busy
const sha = (s: string) => createHash("sha256").update(s).digest("hex");

// The careful way: 32 random bytes as the id, and the store keeps only a hash of it,
// so someone who reads the sessions table still can't use what they read.
export class Sessions {
  private byHash = new Map<string, Session>();

  start(customerId: number, now: number): string {
    const id = randomBytes(32).toString("base64url");
    this.byHash.set(sha(id), { customerId, createdAt: now, lastSeen: now });
    return id;
  }

  // Who this id belongs to, or null. A session past either limit is deleted on the spot.
  check(id: string | undefined, now: number): number | null {
    const s = id ? this.byHash.get(sha(id)) : undefined;
    if (!s) return null;
    if (now - s.lastSeen > IDLE_MS || now - s.createdAt > ABSOLUTE_MS) {
      this.byHash.delete(sha(id!));
      return null;
    }
    s.lastSeen = now;
    return s.customerId;
  }

  end(id: string) { this.byHash.delete(sha(id)); }
  endAllFor(customerId: number) {
    for (const [h, s] of this.byHash) if (s.customerId === customerId) this.byHash.delete(h);
  }
  storedKeys() { return [...this.byHash.keys()]; }
}

// The cookie that carries the id: page scripts can't read it, it only travels over HTTPS,
// and it isn't sent with requests that other sites start.
export const sessionCookie = (id: string) =>
  `sid=${id}; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=${ABSOLUTE_MS / 1000}`;
export const clearCookie = "sid=; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=0";

export function readCookie(header: string | undefined, name = "sid"): string | undefined {
  for (const part of (header ?? "").split(";")) {
    const [k, ...v] = part.trim().split("=");
    if (k === name) return v.join("=");
  }
}
