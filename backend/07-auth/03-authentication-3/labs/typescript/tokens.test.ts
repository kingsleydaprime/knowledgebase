import { test } from "node:test";
import assert from "node:assert/strict";
import { RefreshTokens, issue, peek, verify, verifyTrusting } from "./tokens.ts";

const report = (s: string) => console.log(`  # ${s}`);
const KEY = "a-32-byte-secret-from-config-0001";
const T0 = Date.UTC(2026, 11, 1, 9, 0, 0);
const MIN = 60_000;
const b64 = (o: object) => Buffer.from(JSON.stringify(o)).toString("base64url");

test("a token is three dotted parts, and anyone can read the middle one", () => {
  const t = issue("7", "customer", KEY, T0);
  const [h, b, s] = t.split(".");
  report(`token: ${h.slice(0, 12)}….${b.slice(0, 12)}….${s.slice(0, 12)}…`);
  report(`payload, read with no key: ${JSON.stringify(peek(t))}`);
  assert.equal(t.split(".").length, 3);
  assert.deepEqual(peek(t), { sub: "7", role: "customer", iat: T0 / 1000, exp: T0 / 1000 + 900 });
  assert.equal(verify(t, KEY, T0 + MIN)?.sub, "7");
});

test("changing the payload breaks the signature", () => {
  const [h, , s] = issue("7", "customer", KEY, T0).split(".");
  const forged = `${h}.${b64({ sub: "7", role: "admin", iat: T0 / 1000, exp: T0 / 1000 + 900 })}.${s}`;
  report(`role changed to admin, old signature kept: ${verify(forged, KEY, T0)}`);
  assert.equal(verify(forged, KEY, T0), null);
  assert.equal(verify(issue("7", "customer", "another-key", T0), KEY, T0), null);
});

test('alg "none": the trusting verifier accepts an admin token with no signature; the careful one refuses', () => {
  const forged = `${b64({ alg: "none", typ: "JWT" })}.${b64({ sub: "7", role: "admin", iat: 0, exp: 4102444800 })}.`;
  report(`trusting: ${JSON.stringify(verifyTrusting(forged, KEY))}`);
  report(`careful:  ${verify(forged, KEY, T0)}`);
  assert.equal(verifyTrusting(forged, KEY)?.role, "admin");
  assert.equal(verify(forged, KEY, T0), null);
});

test("a token works until it expires, and logging out doesn't stop it", () => {
  const t = issue("7", "customer", KEY, T0);
  const at = (m: number) => (verify(t, KEY, T0 + m * MIN) ? "accepted" : "refused");
  report(`after logout at minute 1: minute 2 ${at(2)}, minute 14 ${at(14)}, minute 15 ${at(15)}`);
  assert.equal(at(14), "accepted");
  assert.equal(at(15), "refused");
  assert.equal(verify("not.a.token", KEY, T0), null);
  assert.equal(verify("garbage", KEY, T0), null);
});

test("refresh tokens rotate, and a stolen one used twice ends the whole family", () => {
  const store = new RefreshTokens();
  const r1 = store.issue("7", T0);
  const first = store.use(r1, T0 + 15 * MIN);
  assert.ok(first && first !== "reused");
  const r2 = first.next;
  report("Ada refreshes with r1 and gets r2");
  const thief = store.use(r1, T0 + 16 * MIN);
  report(`the thief replays r1: ${thief}; Ada's r2 now: ${store.use(r2, T0 + 30 * MIN)}`);
  assert.equal(thief, "reused");
  assert.equal(store.use(r2, T0 + 30 * MIN), null);
});
