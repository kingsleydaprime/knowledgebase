import { createHmac, timingSafeEqual } from "node:crypto";
import type pg from "pg";

export type ProviderEvent = { id: string; type: "authorized" | "captured" | "refunded" | "failed"; ref: string; amount_kobo: number };
const FEE = 0.015;                                   // the provider keeps 1.5% of each captured payment

// The provider signs every webhook with a secret only it and Mama Put know.
export const signEvent = (body: string, secret: string) => createHmac("sha256", secret).update(body).digest("hex");
export function verify(body: string, signature: string, secret: string) {
  const good = Buffer.from(signEvent(body, secret)), given = Buffer.from(signature);
  return good.length === given.length && timingSafeEqual(good, given);
}

// A payment only moves forward: created → authorized → captured → refunded, or to failed before capture.
// An event that would move it backwards (a late "authorized" after "captured") changes nothing.
const RANK: Record<string, number> = { created: 0, authorized: 1, captured: 2, refunded: 3 };
const allowed = (from: string, to: string) =>
  to === "failed" ? from === "created" || from === "authorized" : from !== "failed" && RANK[to] > RANK[from];

// Write one movement of money. Refuses unless the entries add up to zero, so the ledger can't be unbalanced.
async function post(c: pg.PoolClient, txn: string, entries: [string, number][]) {
  if (entries.reduce((t, [, a]) => t + a, 0) !== 0) throw new Error(`unbalanced: ${txn}`);
  for (const [account, amount] of entries) {
    await c.query("INSERT INTO ledger (txn, account, amount_kobo) VALUES ($1, $2, $3)", [txn, account, amount]);
  }
}

// Apply one webhook: verify it, skip it if seen before, move the payment if the move is allowed, and post the
// money in the same transaction. Returns what happened, for the test and for the logs.
export async function handleWebhook(db: pg.Pool, body: string, signature: string, secret: string) {
  if (!verify(body, signature, secret)) return "rejected: bad signature";
  const e: ProviderEvent = JSON.parse(body);
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const fresh = await c.query("INSERT INTO provider_events (id) VALUES ($1) ON CONFLICT DO NOTHING", [e.id]);
    if (fresh.rowCount === 0) { await c.query("ROLLBACK"); return "skipped: already applied"; }
    const { rows: [p] } = await c.query("SELECT * FROM payments WHERE ref = $1 FOR UPDATE", [e.ref]);
    if (!p || !allowed(p.status, e.type)) { await c.query("COMMIT"); return `ignored: ${p?.status ?? "unknown"} → ${e.type}`; }
    await c.query("UPDATE payments SET status = $2 WHERE ref = $1", [e.ref, e.type]);
    const fee = Math.round(p.amount_kobo * FEE);
    if (e.type === "captured") {
      await post(c, `capture:${e.ref}`, [["customer_card", -p.amount_kobo], ["mama_put_revenue", p.amount_kobo - fee], ["provider_fees", fee]]);
    } else if (e.type === "refunded") {
      // The customer gets everything back; Mama Put bears the fee, as most providers don't return it.
      await post(c, `refund:${e.ref}`, [["customer_card", p.amount_kobo], ["mama_put_revenue", -p.amount_kobo]]);
    }
    await c.query("COMMIT");
    return `applied: ${p.status} → ${e.type}`;
  } catch (err) {
    await c.query("ROLLBACK");
    throw err;
  } finally {
    c.release();
  }
}

// Compare captured payments with the provider's settlement report for the day, both ways.
export async function reconcile(db: pg.Pool, report: { ref: string; amount_kobo: number }[]) {
  const { rows } = await db.query("SELECT ref, amount_kobo FROM payments WHERE status IN ('captured', 'refunded')");
  const ours = new Map(rows.map((r) => [r.ref, r.amount_kobo]));
  const theirs = new Map(report.map((r) => [r.ref, r.amount_kobo]));
  const problems: string[] = [];
  for (const [ref, amount] of theirs) {
    if (!ours.has(ref)) problems.push(`${ref}: captured at the provider, not here (a missed webhook?)`);
    else if (ours.get(ref) !== amount) problems.push(`${ref}: amount ${ours.get(ref)} here, ${amount} at the provider`);
  }
  for (const ref of ours.keys()) if (!theirs.has(ref)) problems.push(`${ref}: captured here, not at the provider`);
  return problems;
}
