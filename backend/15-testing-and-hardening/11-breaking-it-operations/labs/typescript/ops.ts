import { execFileSync } from "node:child_process";
import { randomUUID } from "node:crypto";
import type pg from "pg";

// ---- Emails that must go out: queued with the change, sent by a worker that retries.

export async function placeOrder(db: pg.Pool, customerId: number, total: number) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    await c.query("INSERT INTO orders (customer_id, total_kobo) VALUES ($1, $2)", [customerId, total]);
    await c.query(`INSERT INTO emails (to_address, template)
                   SELECT email, 'order-receipt' FROM customers WHERE id = $1`, [customerId]);
    await c.query("COMMIT");
  } catch (e) { await c.query("ROLLBACK"); throw e; } finally { c.release(); }
}
// Send pending emails through `send`. A failure leaves the email pending for the next run.
export async function sendEmails(db: pg.Pool, send: (to: string, template: string) => Promise<void>) {
  const { rows } = await db.query("SELECT * FROM emails WHERE status = 'pending' ORDER BY id");
  for (const e of rows) {
    try {
      await send(e.to_address, e.template);
      await db.query("UPDATE emails SET status = 'sent', attempts = attempts + 1 WHERE id = $1", [e.id]);
    } catch {
      await db.query("UPDATE emails SET attempts = attempts + 1 WHERE id = $1", [e.id]);
    }
  }
}

// ---- Errors: logged in full with an id, answered with only the id.

export function handleError(e: unknown, log: (line: object) => void, careful: boolean) {
  const id = randomUUID().slice(0, 8);
  log({ level: "error", error_id: id, message: (e as Error).message, stack: (e as Error).stack });
  return careful
    ? { status: 500, body: { error: "something went wrong", error_id: id } }
    : { status: 500, body: { error: (e as Error).message, stack: (e as Error).stack } };
}

// ---- Private data: answer with an allowlist of fields, never the whole row.

const PUBLIC_FIELDS = ["id", "email", "name"] as const;
export async function me(db: pg.Pool, id: number, careful: boolean) {
  const { rows: [c] } = await db.query("SELECT * FROM customers WHERE id = $1", [id]);
  return careful ? Object.fromEntries(PUBLIC_FIELDS.map((k) => [k, c[k]])) : c;
}

// ---- Backups: a dump is only a backup once it has been restored somewhere and checked.

export function backup(file: string, tables?: string[]) {
  execFileSync("pg_dump", ["--format=custom", `--file=${file}`, ...(tables ?? []).flatMap((t) => ["--table", t])]);
}
export function restoreInto(database: string, file: string) {
  execFileSync("createdb", [database]);
  execFileSync("pg_restore", ["--no-owner", `--dbname=${database}`, file]);
}
