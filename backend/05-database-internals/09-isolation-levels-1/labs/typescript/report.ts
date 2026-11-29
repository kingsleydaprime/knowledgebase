import pg from "pg";

export type Level = "READ COMMITTED" | "REPEATABLE READ";

// The end-of-day report: total takings, then the number of payments, then their average, in one
// transaction at the given isolation level. Between the two queries, `meanwhile` runs, standing in for
// a customer paying on another connection at that very moment.
export async function dailyReport(db: pg.Client, level: Level, meanwhile: () => Promise<void>) {
  await db.query(`BEGIN ISOLATION LEVEL ${level}`);
  try {
    const total = Number((await db.query("SELECT sum(kobo) AS k FROM payments")).rows[0].k);
    await meanwhile();
    const count = Number((await db.query("SELECT count(*) AS n FROM payments")).rows[0].n);
    await db.query("COMMIT");
    return { total, count, average: total / count };
  } catch (err) {
    await db.query("ROLLBACK");
    throw err;
  }
}
