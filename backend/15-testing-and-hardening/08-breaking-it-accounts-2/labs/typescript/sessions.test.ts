// Run through ../shared/with-postgres.sh.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import type { AddressInfo } from "node:net";
import pg from "pg";
import { accountsApi } from "./sessions.ts";

const db = new pg.Pool({ max: 10 });
const schema = readFileSync(new URL("sessions.sql", import.meta.url), "utf8");
const report = (s: string) => console.log(`  # ${s}`);
beforeEach(() => db.query(`DROP TABLE IF EXISTS sessions, customers; ${schema}`));
after(() => db.end());

async function api(mode: "signed" | "stored", noStore = true) {
  const s = accountsApi(db, mode, { noStore });
  await new Promise<void>((ok) => s.listen(0, "127.0.0.1", () => ok()));
  const base = `http://127.0.0.1:${(s.address() as AddressInfo).port}`;
  const call = (path: string, method = "GET", cookie?: string, accept = "application/json") =>
    fetch(base + path, { method, redirect: "manual", headers: { accept, ...(cookie ? { cookie } : {}) } });
  const login = async () => (await call("/login", "POST")).headers.get("set-cookie")!.split(";")[0];
  return { call, login, close: () => s.close() };
}

test("signed out: the API answers 401 and a browser is sent to log in; neither sees the address", async () => {
  const a = await api("stored");
  const json = await a.call("/account"), page = await a.call("/account", "GET", undefined, "text/html");
  a.close();
  report(`signed out: API ${json.status}; browser ${page.status} to ${page.headers.get("location")}`);
  assert.equal(json.status, 401);
  assert.equal(page.status, 302);
  assert.equal(page.headers.get("location"), "/login?next=%2Faccount");
});

test("the account page says no-store, so the back button after logout can't show it from the browser's cache", async () => {
  for (const noStore of [false, true]) {
    const a = await api("stored", noStore);
    const r = await a.call("/account", "GET", await a.login());
    a.close();
    report(`${noStore ? "fixed" : "first version"}: Cache-Control ${r.headers.get("cache-control") ?? "(none)"}`);
    assert.equal(r.headers.get("cache-control"), noStore ? "no-store" : null);
  }
});

test("after logout, a copied signed token still works for a week; a stored session stops at once", async () => {
  const results: Record<string, number> = {};
  for (const mode of ["signed", "stored"] as const) {
    const a = await api(mode);
    const cookie = await a.login();
    await a.call("/logout", "POST", cookie);
    results[mode] = (await a.call("/account", "GET", cookie)).status;   // someone kept a copy of the cookie
    a.close();
  }
  report(`the same cookie after logout: signed ${results.signed}, stored ${results.stored}`);
  assert.deepEqual(results, { signed: 200, stored: 401 });
});

test("changing the password ends the other sessions; deleting the account ends them all", async () => {
  const a = await api("stored");
  const phone = await a.login(), laptop = await a.login();
  await a.call("/password", "POST", laptop);
  const phoneAfterPassword = (await a.call("/account", "GET", phone)).status;
  const laptopAfterPassword = (await a.call("/account", "GET", laptop)).status;
  await a.call("/account", "DELETE", laptop);
  const laptopAfterDelete = (await a.call("/account", "GET", laptop)).status;
  const left = Number((await db.query("SELECT count(*) AS n FROM sessions")).rows[0].n);
  a.close();
  report(`after a new password: phone ${phoneAfterPassword}, laptop ${laptopAfterPassword}; after deleting: laptop ${laptopAfterDelete}, sessions left ${left}`);
  assert.deepEqual([phoneAfterPassword, laptopAfterPassword, laptopAfterDelete, left], [401, 200, 401, 0]);
});
