import { test } from "node:test";
import assert from "node:assert/strict";
import { ABSOLUTE_MS, IDLE_MS, Sessions, clearCookie, guessableId, readCookie, sessionCookie } from "./sessions.ts";

const report = (s: string) => console.log(`  # ${s}`);
const MIN = 60_000, DAY = 24 * 60 * MIN;
const ADA = 7, BOLA = 8;

test("a counter as the id: Bola logs in, takes one away from her id, and has Ada's", () => {
  const adas = guessableId(), bolas = guessableId();
  const guess = String(Number(bolas) - 1);
  report(`Ada got ${adas}, Bola got ${bolas}, Bola tries ${guess}: ${guess === adas ? "it's Ada's" : "no match"}`);
  assert.equal(guess, adas);
});

test("a random id is 32 bytes, and the store holds only its hash", () => {
  const s = new Sessions();
  const id = s.start(ADA, 0);
  report(`cookie value: ${id} (${Buffer.from(id, "base64url").length * 8} bits)`);
  assert.equal(Buffer.from(id, "base64url").length, 32);
  const [key] = s.storedKeys();
  report(`stored key: ${key.slice(0, 24)}…; logging in with the stored key: ${s.check(key, 1)}`);
  assert.equal(s.check(id, 1), ADA);
  assert.equal(s.check(key, 2), null);
});

test("idle for 31 minutes ends the session; busy, it still ends after 7 days", () => {
  const s = new Sessions();
  const quiet = s.start(ADA, 0);
  assert.equal(s.check(quiet, 29 * MIN), ADA);
  assert.equal(s.check(quiet, 29 * MIN + IDLE_MS + 1), null);
  report("quiet: alive at 29 minutes, gone 30 minutes after that");
  const busy = s.start(ADA, 0);
  let t = 0, lastAlive = 0;
  while (t < 8 * DAY) { t += 20 * MIN; if (s.check(busy, t) === ADA) lastAlive = t; else break; }
  report(`busy (a request every 20 minutes): last answered at day ${(lastAlive / DAY).toFixed(2)}, refused at day ${(t / DAY).toFixed(2)}`);
  assert.ok(lastAlive <= ABSOLUTE_MS && t > ABSOLUTE_MS);
});

test("logging out ends this session; a password change ends every session the customer has", () => {
  const s = new Sessions();
  const phone = s.start(ADA, 0), laptop = s.start(ADA, 0), tablet = s.start(ADA, 0), bolas = s.start(BOLA, 0);
  s.end(phone);
  assert.equal(s.check(phone, 1), null);
  assert.equal(s.check(laptop, 1), ADA);
  s.endAllFor(ADA);
  const left = [laptop, tablet].map((id) => s.check(id, 2));
  report(`after logout on the phone and a password change: Ada's sessions ${left.join(", ")}; Bola's ${s.check(bolas, 2)}`);
  assert.deepEqual(left, [null, null]);
  assert.equal(s.check(bolas, 2), BOLA);
});

test("the cookie has its four protections, and the id reads back out of a Cookie header", () => {
  const set = sessionCookie("abc");
  report(`Set-Cookie: ${set}`);
  for (const flag of ["HttpOnly", "Secure", "SameSite=Lax", "Max-Age=604800"]) assert.ok(set.includes(flag), flag);
  assert.ok(clearCookie.includes("Max-Age=0"));
  assert.equal(readCookie("theme=dark; sid=abc=; lang=yo"), "abc=");
  assert.equal(readCookie("theme=dark"), undefined);
});
