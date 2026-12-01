import { createHash, randomBytes, scryptSync, timingSafeEqual } from "node:crypto";

// The first way: one fast hash, no salt. The same password always gives the same hash.
export const hashFast = (pw: string) => createHash("sha256").update(pw).digest("hex");

// The careful way: scrypt, slow on purpose, with 16 random bytes of salt stored beside the hash.
// N is scrypt's cost. Doubling it doubles the work for us at login, and for anyone guessing.
const N = 16384, KEYLEN = 32;

export function hashPassword(pw: string, salt = randomBytes(16), n = N): string {
  return `scrypt$${n}$${salt.toString("hex")}$${scryptSync(pw, salt, KEYLEN, { N: n }).toString("hex")}`;
}

export function checkPassword(pw: string, stored: string): boolean {
  const [scheme, n, saltHex, hashHex] = stored.split("$");
  if (scheme !== "scrypt") return false;
  const want = Buffer.from(hashHex, "hex");
  const got = scryptSync(pw, Buffer.from(saltHex, "hex"), want.length, { N: Number(n) });
  return timingSafeEqual(got, want);   // takes the same time however many bytes match
}

// A hash made with older, cheaper settings gets redone the next time its owner logs in.
export const needsRehash = (stored: string) => Number(stored.split("$")[1]) < N;

// Login answers the same words, after the same work, whether the email is unknown or the password is wrong.
const DUMMY = hashPassword("no-such-customer");
export function logIn(users: Map<string, string>, email: string, pw: string) {
  const stored = users.get(email.trim().toLowerCase());
  const matches = checkPassword(pw, stored ?? DUMMY);
  return stored !== undefined && matches ? "welcome" : "wrong email or password";
}
