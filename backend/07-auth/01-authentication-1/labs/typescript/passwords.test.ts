import { test } from "node:test";
import assert from "node:assert/strict";
import { checkPassword, hashFast, hashPassword, logIn, needsRehash } from "./passwords.ts";

const report = (s: string) => console.log(`  # ${s}`);
const COMMON = ["123456", "password", "qwerty", "iloveyou", "jollof123", "abc123", "naija4life", "000000"];

test("fast and unsalted: Ada and Bola get the same hash, and a list of common passwords cracks both", () => {
  const rows = { ada: hashFast("jollof123"), bola: hashFast("jollof123") };
  report(`ada:  ${rows.ada.slice(0, 16)}…`);
  report(`bola: ${rows.bola.slice(0, 16)}…`);
  assert.equal(rows.ada, rows.bola);
  const table = new Map(COMMON.map((pw) => [hashFast(pw), pw]));   // made once, used on every leaked database
  const cracked = Object.entries(rows).map(([who, h]) => `${who}=${table.get(h)}`);
  report(`cracked with one lookup each: ${cracked.join(", ")}`);
  assert.deepEqual(cracked, ["ada=jollof123", "bola=jollof123"]);
});

test("salted scrypt: the same password gives two different hashes, and both still check", () => {
  const ada = hashPassword("jollof123"), bola = hashPassword("jollof123");
  report(`ada:  ${ada.slice(0, 50)}…`);
  report(`bola: ${bola.slice(0, 50)}…`);
  assert.notEqual(ada, bola);
  assert.ok(checkPassword("jollof123", ada) && checkPassword("jollof123", bola));
  assert.ok(!checkPassword("jollof124", ada));
  assert.equal(ada.split("$").length, 4);
});

test("each guess costs a guesser thousands of times more with scrypt", () => {
  let t = performance.now();
  for (let i = 0; i < 10_000; i++) hashFast(`guess${i}`);
  const fastPerSec = 10_000 / ((performance.now() - t) / 1000);
  const salt = Buffer.alloc(16);
  t = performance.now();
  for (let i = 0; i < 5; i++) hashPassword(`guess${i}`, salt);
  const slowPerSec = 5 / ((performance.now() - t) / 1000);
  report(`one core: ${Math.round(fastPerSec).toLocaleString()} SHA-256 guesses a second, ${slowPerSec.toFixed(1)} scrypt guesses a second`);
  report(`scrypt is ${Math.round(fastPerSec / slowPerSec).toLocaleString()} times slower per guess`);
  assert.ok(fastPerSec / slowPerSec > 100);
});

test("an unknown email and a wrong password get the same answer, after the same amount of hashing", () => {
  const users = new Map([["ada@mamaput.example", hashPassword("jollof123")]]);
  const time = (email: string, pw: string) => {
    const t = performance.now();
    const answer = logIn(users, email, pw);
    return { answer, ms: performance.now() - t };
  };
  const right = time(" Ada@MamaPut.example", "jollof123"), wrong = time("ada@mamaput.example", "nope"), unknown = time("tunde@mamaput.example", "nope");
  report(`right password: "${right.answer}"`);
  report(`wrong password: "${wrong.answer}" in ${wrong.ms.toFixed(0)} ms; unknown email: "${unknown.answer}" in ${unknown.ms.toFixed(0)} ms`);
  assert.equal(right.answer, "welcome");
  assert.equal(wrong.answer, unknown.answer);
});

test("a hash made with older, cheaper settings is flagged for redoing at the next login", () => {
  const old = hashPassword("jollof123", undefined, 1024);
  report(`old hash N=${old.split("$")[1]}: needs rehash ${needsRehash(old)}; new hash: needs rehash ${needsRehash(hashPassword("jollof123"))}`);
  assert.ok(checkPassword("jollof123", old));
  assert.ok(needsRehash(old));
  assert.ok(!needsRehash(hashPassword("jollof123")));
});
