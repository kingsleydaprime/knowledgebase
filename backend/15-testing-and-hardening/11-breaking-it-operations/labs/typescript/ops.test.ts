// Run through ../shared/with-postgres.sh, which puts pg_dump, pg_restore and createdb's settings in the environment.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import pg from "pg";
import { backup, handleError, me, placeOrder, restoreInto, sendEmails } from "./ops.ts";

const db = new pg.Pool({ max: 10 });
const schema = readFileSync(new URL("ops.sql", import.meta.url), "utf8");
const report = (s: string) => console.log(`  # ${s}`);
const dir = mkdtempSync(join(tmpdir(), "mama-put-backup-"));
before(async () => {
  await db.query(`DROP TABLE IF EXISTS emails, orders, customers; ${schema}`);
  await db.query(`INSERT INTO customers (email, name, password_hash, staff_notes)
                  SELECT 'c' || g || '@mamaput.example', 'Customer ' || g, 'scrypt$' || md5(g::text), 'refund abuse?'
                    FROM generate_series(1, 50) g`);
  for (let i = 1; i <= 200; i++) await placeOrder(db, 1 + (i % 50), 1000 + i);
});
after(async () => { await db.end(); rmSync(dir, { recursive: true, force: true }); });

test("every order queues exactly one receipt; a mail outage delays them, and none is lost", async () => {
  const sent: string[] = [];
  let down = true;
  const mailer = async (to: string) => { if (down) throw new Error("mail provider unavailable"); sent.push(to); };
  await sendEmails(db, mailer);
  const afterOutage = sent.length;
  down = false;
  await sendEmails(db, mailer);
  const { rows: [{ pending }] } = await db.query("SELECT count(*) FILTER (WHERE status = 'pending')::int AS pending FROM emails");
  report(`200 orders: ${afterOutage} sent during the outage, ${sent.length} after it, ${pending} still pending`);
  assert.equal(afterOutage, 0);
  assert.equal(sent.length, 200);
  assert.equal(pending, 0);
});

test("an unexpected error: the careful answer has only an id; the log has the details under the same id", async () => {
  const error = await db.query("SELECT * FROM payments_secret_table").then(() => null, (e) => e);
  const lines: any[] = [];
  const careless = handleError(error, (l) => lines.push(l), false), careful = handleError(error, (l) => lines.push(l), true);
  report(`careless body: ${JSON.stringify(careless.body).slice(0, 80)}…; careful body: ${JSON.stringify(careful.body)}`);
  assert.match(JSON.stringify(careless.body), /payments_secret_table/);
  assert.doesNotMatch(JSON.stringify(careful.body), /payments_secret_table|stack|at /);
  assert.ok(lines.some((l) => l.error_id === careful.body.error_id && /payments_secret_table/.test(l.message)));
});

test("GET /me: the whole row leaks the password hash and staff notes; the allowlist doesn't", async () => {
  const careless = await me(db, 1, false), careful = await me(db, 1, true);
  report(`careless fields: ${Object.keys(careless).join(", ")}; careful fields: ${Object.keys(careful).join(", ")}`);
  assert.ok("password_hash" in careless && "staff_notes" in careless);
  assert.deepEqual(Object.keys(careful), ["id", "email", "name"]);
});

test("restoring the backups: a dump of only orders can't be restored on its own; a full dump restores everything", async () => {
  backup(join(dir, "orders-only.dump"), ["orders"]);
  backup(join(dir, "full.dump"));
  let partial = "";
  try { restoreInto("restore_partial", join(dir, "orders-only.dump")); partial = "restored"; }
  catch (e) { partial = String((e as { stderr?: Buffer }).stderr ?? e).split("\n").find((l) => /error/i.test(l)) ?? "failed"; }
  restoreInto("restore_full", join(dir, "full.dump"));
  const check = new pg.Pool({ database: "restore_full" });
  const count = async (p: pg.Pool, t: string) => Number((await p.query(`SELECT count(*) AS n FROM ${t}`)).rows[0].n);
  const sum = async (p: pg.Pool) => Number((await p.query("SELECT sum(total_kobo) AS s FROM orders")).rows[0].s);
  const original = [await count(db, "customers"), await count(db, "orders"), await sum(db)];
  const restored = [await count(check, "customers"), await count(check, "orders"), await sum(check)];
  await check.end();
  report(`orders-only dump: ${partial}; full dump restored ${restored.join(" / ")} against ${original.join(" / ")} (customers / orders / total)`);
  assert.notEqual(partial, "restored");
  assert.deepEqual(restored, original);
});
