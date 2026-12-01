import { test } from "node:test";
import assert from "node:assert/strict";
import { PROVIDERS, authUrl, readTokens, readTrusting, redirectUriFor, refreshDue, sameRedirect } from "./providers.ts";

const report = (s: string) => console.log(`  # ${s}`);
const APP = "http://localhost:3000";
const T0 = Date.UTC(2026, 11, 1, 10, 0, 0), MIN = 60_000, DAY = 24 * 60 * MIN;

test("one table, three login URLs: TikTok says client_key, Facebook sends config_id instead of scope", () => {
  const urls = Object.fromEntries(Object.values(PROVIDERS).map((p) => [p.name, new URL(authUrl(p, APP, "st", "ch")).searchParams]));
  for (const [name, q] of Object.entries(urls)) report(`${name}: ${[...q.keys()].join(", ")}`);
  assert.equal(urls.tiktok.get("client_key"), "tt-456");
  assert.equal(urls.tiktok.get("client_id"), null);
  assert.equal(urls.facebook.get("config_id"), "cfg-2024");
  assert.equal(urls.facebook.get("scope"), null);
  assert.equal(urls.x.get("scope"), "tweet.write offline.access");
});

test("redirect addresses: TikTok gets the https tunnel, the rest keep localhost, and matching is exact", () => {
  const uris = Object.values(PROVIDERS).map((p) => `${p.name}: ${redirectUriFor(p, APP)}`);
  for (const u of uris) report(u);
  assert.ok(redirectUriFor(PROVIDERS.tiktok, APP).startsWith("https://"));
  assert.ok(redirectUriFor(PROVIDERS.x, APP).startsWith("http://localhost"));
  const reg = "https://mamaput.example/api/v1/accounts/callback/x";
  const tries = [reg, reg + "/", reg.replace("https", "http"), reg + "?from=app", reg.toUpperCase()];
  const matches = tries.map((t) => sameRedirect(reg, t));
  report(`exact, trailing slash, http, query, capitals: ${matches.join(", ")}`);
  assert.deepEqual(matches, [true, false, false, false, false]);
});

test("a failure sent as 200: the trusting reader stores undefined; the careful one stops", () => {
  const body = { error: { code: "access_token_invalid", message: "The code has expired" }, data: {} };
  const trusting = readTrusting(200, body), careful = readTokens(200, body, T0);
  report(`trusting: ${JSON.stringify(trusting)} (accessToken is ${trusting.accessToken})`);
  report(`careful:  ${JSON.stringify(careful)}`);
  assert.equal(trusting.ok, true);
  assert.equal(trusting.accessToken, undefined);
  assert.deepEqual(careful, { ok: false, error: "access_token_invalid" });
  const good = readTokens(200, { error: { code: "ok" }, access_token: "tok", refresh_token: "ref", expires_in: 86400 }, T0);
  report(`a success that says error.code "ok": ${JSON.stringify(good)}`);
  assert.equal(good.ok && good.expiresAt, T0 + DAY);
  assert.deepEqual(readTokens(400, { error: "invalid_grant" }, T0), { ok: false, error: "invalid_grant" });
});

test("refresh windows: Facebook a week early, X a minute early", () => {
  const cases: [string, boolean][] = [
    ["facebook, expires in 6 days", refreshDue(PROVIDERS.facebook, T0 + 6 * DAY, T0)],
    ["facebook, expires in 8 days", refreshDue(PROVIDERS.facebook, T0 + 8 * DAY, T0)],
    ["x, expires in 30 minutes", refreshDue(PROVIDERS.x, T0 + 30 * MIN, T0)],
    ["x, expires in 30 seconds", refreshDue(PROVIDERS.x, T0 + 30_000, T0)],
  ];
  for (const [what, due] of cases) report(`${what}: ${due ? "refresh now" : "not yet"}`);
  assert.deepEqual(cases.map(([, d]) => d), [true, false, false, true]);
});
