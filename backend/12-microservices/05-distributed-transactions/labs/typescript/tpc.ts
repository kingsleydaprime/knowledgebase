import type pg from "pg";

export type Order = { id: number; phone: string; totalKobo: number };

// Two-phase commit across two databases, with this code as the coordinator.
// Phase 1 (prepare): each database does its part and promises it can commit, writing that promise to disk.
//                    A prepared transaction survives restarts and keeps its row locks until it's resolved.
// Phase 2 (commit):  only once both have promised does the coordinator tell both to commit.
// `crashAfterPrepare` stops between the phases, as a coordinator that dies there would.
export async function placeAndPay(orders: pg.Pool, payments: pg.Pool, o: Order, opt: { crashAfterPrepare?: boolean } = {}) {
  const a = await orders.connect(), b = await payments.connect();
  const gid = `order-${o.id}`;
  const prepared: string[] = [];
  try {
    await a.query("BEGIN");
    await a.query("INSERT INTO orders VALUES ($1, $2, $3)", [o.id, o.phone, o.totalKobo]);
    await b.query("BEGIN");
    await b.query("UPDATE wallets SET balance_kobo = balance_kobo - $2 WHERE phone = $1", [o.phone, o.totalKobo]);

    await a.query(`PREPARE TRANSACTION '${gid}-orders'`);
    prepared.push(`${gid}-orders`);
    await b.query(`PREPARE TRANSACTION '${gid}-payments'`);
    prepared.push(`${gid}-payments`);
    if (opt.crashAfterPrepare) return "coordinator died";

    await a.query(`COMMIT PREPARED '${gid}-orders'`);
    await b.query(`COMMIT PREPARED '${gid}-payments'`);
    return "committed";
  } catch (e) {
    // A database that hadn't prepared is rolled back as usual; one that had is rolled back by its global id.
    for (const [c, name] of [[a, `${gid}-orders`], [b, `${gid}-payments`]] as const) {
      if (prepared.includes(name)) await c.query(`ROLLBACK PREPARED '${name}'`);
      else await c.query("ROLLBACK").catch(() => {});
    }
    throw e;
  } finally {
    a.release();
    b.release();
  }
}

// What an operator, or a recovering coordinator, sees: transactions prepared and never resolved.
// The view lists every database on the server, so ask only for this one.
export async function inDoubt(db: pg.Pool) {
  const { rows } = await db.query("SELECT gid, prepared FROM pg_prepared_xacts WHERE database = current_database() ORDER BY gid");
  return rows.map((r) => r.gid as string);
}

// The same two changes as two ordinary transactions, one after the other: no promise between them.
export async function placeAndPayTwoCommits(orders: pg.Pool, payments: pg.Pool, o: Order) {
  await orders.query("INSERT INTO orders VALUES ($1, $2, $3)", [o.id, o.phone, o.totalKobo]);
  await payments.query("UPDATE wallets SET balance_kobo = balance_kobo - $2 WHERE phone = $1", [o.phone, o.totalKobo]);
}
