import { test } from "node:test";
import assert from "node:assert/strict";
import { FakeProvider, checkIdToken, finishLogin, startLogin, type Client, type Person } from "./oauth.ts";

const report = (s: string) => console.log(`  # ${s}`);
const T0 = Date.UTC(2026, 11, 1, 10, 0, 0);
const ada: Person = { sub: "naija|1001", email: "ada@gmail.example", email_verified: true };
const tunde: Person = { sub: "naija|6660", email: "tunde@mail.example", email_verified: true };

function setup() {
  const provider = new FakeProvider();
  const cfg: Client = { clientId: "mama-put", clientSecret: "s3cret-from-config", redirectUri: "https://mamaput.example/auth/callback",
                        authUrl: "https://id.naija.example/authorize", issuer: provider.issuer, publicKey: provider.publicKey };
  provider.register("mama-put", cfg.clientSecret, [cfg.redirectUri]);
  return { provider, cfg };
}

test("the whole flow: Ada logs in with Naija ID", () => {
  const { provider, cfg } = setup();
  const { url, pending } = startLogin(cfg);
  report(`1. to the provider: ${url.toString().slice(0, 90)}…`);
  const callback = provider.authorize(url, ada, T0);
  report(`2. back with a code: ${callback.slice(0, 70)}…`);
  const who = finishLogin(cfg, provider, callback, pending, T0 + 2000);
  report(`3. checked ID token: ${JSON.stringify(who)}`);
  assert.deepEqual(who, ada);
});

test("login CSRF: Tunde's callback opened in Ada's browser is refused, because the state isn't hers", () => {
  const { provider, cfg } = setup();
  const tundes = startLogin(cfg);
  const tundesCallback = provider.authorize(tundes.url, tunde, T0);      // Tunde stops here and doesn't use it
  const adas = startLogin(cfg);                                         // Ada's browser has its own pending login
  const r = finishLogin(cfg, provider, tundesCallback, adas.pending, T0);
  report(`Ada's browser opens Tunde's link: ${JSON.stringify(r)}`);
  assert.equal(r, "state doesn't match");
  report(`with no pending login at all: ${JSON.stringify(finishLogin(cfg, provider, tundesCallback, undefined, T0))}`);
});

test("a stolen code is useless without the verifier, and a used code doesn't work again", () => {
  const { provider, cfg } = setup();
  const adas = startLogin(cfg);
  const callback = provider.authorize(adas.url, ada, T0);
  const thief = startLogin(cfg);   // the thief's own pending login: right state for the URL they build, wrong verifier
  const stolen = new URL(callback);
  stolen.searchParams.set("state", thief.pending.state);
  const r1 = finishLogin(cfg, provider, stolen.toString(), thief.pending, T0);
  report(`thief swaps the code without Ada's verifier: ${JSON.stringify(r1)}`);
  assert.equal(r1, "invalid_grant");

  const fresh = startLogin(cfg);
  const cb = provider.authorize(fresh.url, ada, T0);
  assert.deepEqual(finishLogin(cfg, provider, cb, fresh.pending, T0), ada);
  const r2 = finishLogin(cfg, provider, cb, fresh.pending, T0 + 5000);
  report(`the same code a second time: ${JSON.stringify(r2)}`);
  assert.equal(r2, "invalid_grant");
});

test("the redirect URI must match exactly: one trailing slash is refused", () => {
  const { provider, cfg } = setup();
  const { url } = startLogin({ ...cfg, redirectUri: cfg.redirectUri + "/" });
  const r = provider.authorize(url, ada, T0);
  report(`redirect_uri ending in "/": ${r}`);
  assert.match(r, /^error/);
});

test("an ID token made for another app, or an old one, is refused", () => {
  const { provider, cfg } = setup();
  const other: Client = { ...cfg, clientId: "chop-chop", clientSecret: "other", redirectUri: "https://chopchop.example/cb" };
  provider.register("chop-chop", "other", [other.redirectUri]);
  const o = startLogin(other);
  const cb = new URL(provider.authorize(o.url, ada, T0));
  const res = provider.token(new URLSearchParams({ code: cb.searchParams.get("code")!, client_id: "chop-chop", client_secret: "other",
                                                   redirect_uri: other.redirectUri, code_verifier: o.pending.verifier }), T0);
  assert.ok("id_token" in res);
  const asMamaPut = checkIdToken(cfg, res.id_token, o.pending.nonce, T0);
  const late = checkIdToken(other, res.id_token, o.pending.nonce, T0 + 301_000);
  report(`Chop Chop's token sent to Mama Put: ${JSON.stringify(asMamaPut)}; to Chop Chop 5 minutes later: ${JSON.stringify(late)}`);
  assert.equal(asMamaPut, "made for another app");
  assert.equal(late, "expired");
});
