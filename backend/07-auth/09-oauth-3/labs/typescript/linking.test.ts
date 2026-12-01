import { test } from "node:test";
import assert from "node:assert/strict";
import { Db, forgot, forgotTrusting, setPassword, signIn, signInTrusting, tokenOk, tokenOkMs } from "./linking.ts";

const report = (s: string) => console.log(`  # ${s}`);
const who = (r: unknown) => (typeof r === "string" ? r : `user ${(r as { id: number }).id}`);

test("a provider that doesn't say the email is verified: the trusting way hands over Ada's account", () => {
  const db = new Db();
  const ada = db.addUser("ada@mail.ng", "scrypt$…");
  const claim = { provider: "smallid", sub: "s-666", email: "ada@mail.ng" };   // no email_verified at all
  const t = signInTrusting(db, claim);
  report(`trusting (=== false): ${who(t)}${t === ada ? ", which is Ada" : ""}`);
  assert.equal(t, ada);
  const db2 = new Db();
  db2.addUser("ada@mail.ng", "scrypt$…");
  const c = signIn(db2, claim);
  report(`careful (!== true): ${who(c)}`);
  assert.equal(typeof c, "string");
});

test("an OR lookup finds two people when Ada's provider email changes to Bola's", () => {
  const make = () => {
    const db = new Db();
    const ada = db.addUser("ada@mail.ng");
    db.link(ada.id, "google", "g-1");
    db.addUser("bola@mail.ng", "scrypt$…");
    return db;
  };
  const moved = { provider: "google", sub: "g-1", email: "bola@mail.ng", email_verified: true };
  const t = signInTrusting(make(), moved), c = signIn(make(), moved);
  report(`Ada signs in with Google, whose email is now bola@mail.ng: trusting → ${who(t)} (Bola), careful → ${who(c)} (Ada)`);
  assert.equal((t as { id: number }).id, 2);
  assert.equal((c as { id: number }).id, 1);
});

test("the unique index: one Google account can't be linked to two users", () => {
  const db = new Db();
  db.addUser("ada@mail.ng"); db.addUser("bola@mail.ng");
  db.link(1, "google", "g-1");
  assert.throws(() => db.link(2, "google", "g-1"), /duplicate key/);
  report("linking google:g-1 to user 2 as well: refused by the index");
  const ada = signIn(db, { provider: "github", sub: "gh-9", email: "ADA@mail.ng", email_verified: true });
  report(`a second provider with a verified email links to Ada: ${who(ada)}, ${[...db.accounts.keys()].join(", ")}`);
  assert.equal((ada as { id: number }).id, 1);
});

test("the reverse direction: a Google-only customer who wants a password", () => {
  const db = new Db();
  const chidi = db.addUser("chidi@mail.ng");   // signed up with Google: no password
  const t = forgotTrusting(db, "chidi@mail.ng"), c = forgot(db, "chidi@mail.ng");
  report(`trusting: "${t.message}", sent to ${t.sentTo}`);
  report(`careful:  "${c.message}", sent to ${c.sentTo} (a "${c.kind}" link)`);
  assert.equal(t.sentTo, null);
  assert.deepEqual([c.sentTo, c.kind], ["chidi@mail.ng", "set"]);
  const check = (pw: string, h: string) => h === `hash(${pw})`;
  const now = new Date("2026-12-01T12:00:00Z");
  assert.equal(setPassword(chidi, undefined, "hash(egusi)", now, check), "changed");
  assert.equal(setPassword(chidi, undefined, "hash(ogbono)", now, check), "current password is wrong");
  assert.equal(setPassword(chidi, "egusi", "hash(ogbono)", now, check), "changed");
});

test("a password change ends older tokens, but not the one issued in the same second", () => {
  const db = new Db();
  const ada = db.addUser("ada@mail.ng", "hash(old)");
  ada.passwordChangedAt = new Date("2026-12-01T12:00:00.400Z");
  const fresh = Date.parse("2026-12-01T12:00:00Z") / 1000;   // the new token handed back by the change, iat in whole seconds
  const stolen = Date.parse("2026-12-01T11:59:00Z") / 1000;
  report(`milliseconds compared: fresh ${tokenOkMs(ada, fresh)}, stolen ${tokenOkMs(ada, stolen)}`);
  report(`seconds compared:      fresh ${tokenOk(ada, fresh)}, stolen ${tokenOk(ada, stolen)}`);
  assert.deepEqual([tokenOkMs(ada, fresh), tokenOkMs(ada, stolen)], [false, false]);
  assert.deepEqual([tokenOk(ada, fresh), tokenOk(ada, stolen)], [true, false]);
});
