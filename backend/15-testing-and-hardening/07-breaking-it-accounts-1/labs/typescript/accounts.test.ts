// Run through ../shared/with-postgres.sh.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { logIn, requestReset, resetPassword, signUp, signUpCheckThenInsert } from "./accounts.ts";

const db = new pg.Pool({ max: 20 });
const schema = readFileSync(new URL("accounts.sql", import.meta.url), "utf8");
const report = (s: string) => console.log(`  # ${s}`);
beforeEach(() => db.query(`DROP TABLE IF EXISTS reset_links, customers; ${schema}`));
after(() => db.end());
const at = (iso: string) => new Date(iso);
const accounts = async (email: string) => Number((await db.query("SELECT count(*) AS n FROM customers WHERE lower(email) = lower($1)", [email])).rows[0].n);

test("10 signups for one email at the same moment: check-then-insert makes several accounts (or fails on the index); the fix makes one", async () => {
  await db.query("DROP INDEX customers_email");                   // the first version had no unique index
  const naive = await Promise.all(Array.from({ length: 10 }, () => signUpCheckThenInsert(db, "ada@mamaput.example", "pw")));
  const naiveAccounts = await accounts("ada@mamaput.example");
  await db.query("TRUNCATE customers CASCADE; CREATE UNIQUE INDEX customers_email ON customers (lower(email))");
  const fixed = await Promise.all(Array.from({ length: 10 }, (_, i) => signUp(db, i % 2 ? "Ada@MamaPut.example" : "ada@mamaput.example", "pw")));
  report(`check-then-insert: ${naiveAccounts} accounts; with the unique index: ${await accounts("ada@mamaput.example")} account, answers ${[...new Set(fixed)].join(" / ")}`);
  assert.ok(naiveAccounts > 1, `${naiveAccounts}`);
  assert.equal(await accounts("ada@mamaput.example"), 1);
  assert.equal(fixed.filter((r) => r === "created").length, 1);
});

test("20 password guesses: only 5 are checked before the lock, and then even the right password waits", async () => {
  await signUp(db, "bola@mamaput.example", "jollof-rice");
  const now = at("2026-11-30T12:00:00Z");
  const answers = [];
  for (let i = 0; i < 20; i++) answers.push((await logIn(db, "bola@mamaput.example", `guess-${i}`, now)).message);
  const rightWhileLocked = await logIn(db, "bola@mamaput.example", "jollof-rice", now);
  const rightLater = await logIn(db, "bola@mamaput.example", "jollof-rice", at("2026-11-30T12:16:00Z"));
  report(`guesses: ${answers.filter((a) => a === "wrong email or password").length} checked, ${answers.filter((a) => a.startsWith("too many")).length} refused; right password while locked: ${rightWhileLocked.ok}; 16 minutes later: ${rightLater.ok}`);
  assert.equal(answers.filter((a) => a === "wrong email or password").length, 5);
  assert.equal(rightWhileLocked.ok, false);
  assert.equal(rightLater.ok, true);
});

test("an unknown email and a wrong password get the same words, so emails can't be discovered", async () => {
  await signUp(db, "chidi@mamaput.example", "egusi");
  const now = at("2026-11-30T12:00:00Z");
  const unknown = await logIn(db, "nobody@mamaput.example", "x", now), wrong = await logIn(db, "chidi@mamaput.example", "x", now);
  report(`unknown email: "${unknown.message}"; wrong password: "${wrong.message}"`);
  assert.equal(unknown.message, wrong.message);
});

test("reset links: 3 an hour, a newer link cancels older ones, links last 30 minutes, work once, and aren't stored as themselves", async () => {
  await signUp(db, "dayo@mamaput.example", "old");
  const t0 = at("2026-11-30T12:00:00Z");
  const links = [];
  for (let i = 0; i < 5; i++) links.push(await requestReset(db, "dayo@mamaput.example", t0));
  const issued = links.filter(Boolean) as string[];
  const older = await resetPassword(db, issued[0], "new-1", t0);
  const late = await resetPassword(db, issued[2], "new-2", at("2026-11-30T12:31:00Z"));
  const fresh = await requestReset(db, "dayo@mamaput.example", at("2026-11-30T13:05:00Z"));
  const ok = await resetPassword(db, fresh!, "new-3", at("2026-11-30T13:06:00Z"));
  const again = await resetPassword(db, fresh!, "new-4", at("2026-11-30T13:07:00Z"));
  const stored = (await db.query("SELECT token_hash FROM reset_links")).rows.map((r) => r.token_hash);
  report(`5 requests → ${issued.length} links; the first after a newer one: "${older}"; the newest after 31 min: "${late}"; a fresh one: "${ok}", then again: "${again}"`);
  assert.equal(issued.length, 3);
  assert.equal(older, "link expired or already used");
  assert.equal(late, "link expired or already used");
  assert.equal(ok, "password changed");
  assert.equal(again, "link expired or already used");
  assert.ok(!stored.includes(fresh!));
  assert.equal((await logIn(db, "dayo@mamaput.example", "new-3", at("2026-11-30T13:08:00Z"))).ok, true);
});
