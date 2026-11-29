import pg from "pg";

// Run one schema change, but give up after `ms` milliseconds if it can't get its lock, instead of
// queueing in front of every other query on the table. Retry it later, when the table is quieter.
export async function safely(db: pg.ClientBase, ddl: string, ms = 2000): Promise<"done" | "gave up"> {
  await db.query("BEGIN");
  try {
    await db.query(`SET LOCAL lock_timeout = '${ms}ms'`);
    await db.query(ddl);
    await db.query("COMMIT");
    return "done";
  } catch (err: any) {
    await db.query("ROLLBACK");
    if (err.code === "55P03") return "gave up"; // lock_not_available
    throw err;
  }
}

// Fill a new column in small batches, each its own short transaction, so no batch holds row locks for long.
export async function backfill(db: pg.ClientBase, batch = 1000): Promise<number> {
  let batches = 0;
  for (;;) {
    const { rowCount } = await db.query(
      `UPDATE orders SET phone_e164 = '+234' || substr(phone, 2)
       WHERE id IN (SELECT id FROM orders WHERE phone_e164 IS NULL ORDER BY id LIMIT $1)`, [batch]);
    if (rowCount === 0) return batches;
    batches++;
  }
}
