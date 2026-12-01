// Run through ../shared/with-postgres.sh.
import { after, afterEach, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { phone, server } from "./chat.ts";

const db = new pg.Pool({ max: 10 });
const schema = readFileSync(new URL("chat.sql", import.meta.url), "utf8");
const report = (s: string) => console.log(`  # ${s}`);
const running: { stop(): Promise<void> }[] = [];
const start = async (shared = true) => { const s = await server(db, shared); running.push(s); return s; };
beforeEach(() => db.query(`DROP TABLE IF EXISTS messages, chats; ${schema} INSERT INTO chats (id) VALUES (512);`));
afterEach(async () => { await Promise.all(running.splice(0).map((s) => s.stop())); });
after(() => db.end());

const pause = (ms: number) => new Promise((r) => setTimeout(r, ms));
async function until(check: () => boolean, ms = 3000) {
  for (const end = Date.now() + ms; !check(); await pause(10)) if (Date.now() > end) throw new Error("timed out waiting");
}
const seqs = (p: ReturnType<typeof phone>) => p.shown.map((m) => m.seq);

test("two servers that don't share: the rider on the other server gets nothing", async () => {
  const [s1, s2] = [await start(false), await start(false)];
  const ada = phone("ada"), tunde = phone("tunde");
  await s1.connect(ada, 512);
  await s2.connect(tunde, 512);
  for (let i = 1; i <= 3; i++) await s1.send(512, "ada", `a-${i}`, `message ${i}`);
  await pause(200);
  report(`not shared: Ada (server 1) sees ${ada.shown.length}, Tunde (server 2) sees ${tunde.shown.length}`);
  assert.equal(ada.shown.length, 3);
  assert.equal(tunde.shown.length, 0);
});

test("two servers listening on PostgreSQL: both phones get every message", async () => {
  const [s1, s2] = [await start(), await start()];
  const ada = phone("ada"), tunde = phone("tunde");
  await s1.connect(ada, 512);
  await s2.connect(tunde, 512);
  const t = Date.now();
  for (let i = 1; i <= 3; i++) await s1.send(512, "ada", `a-${i}`, `message ${i}`);
  await until(() => tunde.shown.length === 3 && ada.shown.length === 3);
  report(`shared: Ada sees ${ada.shown.length}, Tunde sees ${tunde.shown.length}, within ${Date.now() - t} ms`);
});

test("50 messages sent at once through both servers: every phone shows 1 to 50 in the same order", async () => {
  const [s1, s2] = [await start(), await start()];
  const ada = phone("ada"), tunde = phone("tunde");
  await s1.connect(ada, 512);
  await s2.connect(tunde, 512);
  await Promise.all(Array.from({ length: 50 }, (_, i) =>
    i % 2 ? s2.send(512, "tunde", `t-${i}`, `tunde ${i}`) : s1.send(512, "ada", `a-${i}`, `ada ${i}`)));
  await until(() => ada.shown.length === 50 && tunde.shown.length === 50);
  const same = ada.shown.every((m, i) => m.body === tunde.shown[i].body);
  report(`Ada: ${seqs(ada).slice(0, 5).join(",")}…${seqs(ada).at(-1)}; Tunde: ${seqs(tunde).slice(0, 5).join(",")}…${seqs(tunde).at(-1)}; same order on both: ${same}`);
  assert.deepEqual(seqs(ada), Array.from({ length: 50 }, (_, i) => i + 1));
  assert.deepEqual(seqs(tunde), seqs(ada));
  assert.ok(same);
});

test("a message resent after a lost reply is stored and shown once", async () => {
  const s1 = await start();
  const ada = phone("ada");
  await s1.connect(ada, 512);
  const first = await s1.send(512, "tunde", "t-7", "I'm outside");
  const again = await s1.send(512, "tunde", "t-7", "I'm outside");    // the phone didn't hear back, so it resent
  await pause(200);
  const stored = Number((await db.query("SELECT count(*) AS n FROM messages")).rows[0].n);
  report(`sent twice with the same id: numbers ${first} and ${again}; stored ${stored}; Ada sees ${ada.shown.length}`);
  assert.equal(again, first);
  assert.equal(stored, 1);
  assert.equal(ada.shown.length, 1);
});

test("the rider loses signal for 5 messages and reconnects to the other server: he gets them, in order, once", async () => {
  const [s1, s2] = [await start(), await start()];
  const ada = phone("ada"), tunde = phone("tunde");
  await s1.connect(ada, 512);
  await s2.connect(tunde, 512);
  for (let i = 1; i <= 3; i++) await s1.send(512, "ada", `a-${i}`, `before ${i}`);
  await until(() => tunde.shown.length === 3);
  s2.disconnect(tunde, 512);                                          // into a tunnel
  for (let i = 4; i <= 8; i++) await s1.send(512, "ada", `a-${i}`, `while away ${i}`);
  await pause(200);
  const whileAway = tunde.shown.length;
  await s1.connect(tunde, 512);                                       // back, through the other server
  await s1.send(512, "ada", "a-9", "after");
  await until(() => tunde.shown.length === 9);
  report(`Tunde saw ${whileAway} before the tunnel; after reconnecting: ${seqs(tunde).join(",")}`);
  assert.equal(whileAway, 3);
  assert.deepEqual(seqs(tunde), [1, 2, 3, 4, 5, 6, 7, 8, 9]);
});
