import { createHash, createHmac, randomBytes, timingSafeEqual } from "node:crypto";

export type Claims = { sub: string; role: string; iat: number; exp: number };
const b64 = (o: object) => Buffer.from(JSON.stringify(o)).toString("base64url");
const unb64 = (s: string) => JSON.parse(Buffer.from(s, "base64url").toString());
const mac = (data: string, key: string) => createHmac("sha256", key).update(data).digest("base64url");
const secs = (ms: number) => Math.floor(ms / 1000);

// A token is three parts: header.payload.signature. The signature covers the first two.
export function issue(sub: string, role: string, key: string, now: number, ttlSec = 15 * 60): string {
  const head = b64({ alg: "HS256", typ: "JWT" });
  const body = b64({ sub, role, iat: secs(now), exp: secs(now) + ttlSec });
  return `${head}.${body}.${mac(`${head}.${body}`, key)}`;
}

// Anyone can read a token: the payload is only encoded, not encrypted.
export const peek = (token: string) => unb64(token.split(".")[1]);

// The trusting verifier lets the token say how it was signed, including "not at all".
export function verifyTrusting(token: string, key: string): Claims | null {
  const [head, body, sig] = token.split(".");
  if (unb64(head).alg === "none") return unb64(body);
  return mac(`${head}.${body}`, key) === sig ? unb64(body) : null;
}

// The careful verifier: it decides the algorithm, compares in constant time, and checks expiry.
export function verify(token: string, key: string, now: number): Claims | null {
  try {
    const [head, body, sig, extra] = token.split(".");
    if (extra !== undefined || unb64(head).alg !== "HS256") return null;
    const want = Buffer.from(mac(`${head}.${body}`, key)), got = Buffer.from(sig ?? "");
    if (got.length !== want.length || !timingSafeEqual(got, want)) return null;
    const c: Claims = unb64(body);
    return typeof c.exp === "number" && c.exp > secs(now) ? c : null;
  } catch {
    return null;   // not base64url, not JSON: not a token
  }
}

// Refresh tokens: long-lived, random, stored as hashes, and each one works once.
// A refresh token used a second time was copied, so every token in its family is ended.
type Row = { sub: string; family: string; used: boolean; exp: number };
const sha = (s: string) => createHash("sha256").update(s).digest("hex");

export class RefreshTokens {
  private rows = new Map<string, Row>();
  issue(sub: string, now: number, family = randomBytes(8).toString("hex")): string {
    const token = randomBytes(32).toString("base64url");
    this.rows.set(sha(token), { sub, family, used: false, exp: now + 30 * 24 * 3600_000 });
    return token;
  }
  use(token: string, now: number): { sub: string; next: string } | "reused" | null {
    const row = this.rows.get(sha(token));
    if (!row || row.exp <= now) return null;
    if (row.used) {
      for (const [h, r] of this.rows) if (r.family === row.family) this.rows.delete(h);
      return "reused";
    }
    row.used = true;
    return { sub: row.sub, next: this.issue(row.sub, now, row.family) };
  }
}
