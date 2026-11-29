import pg from "pg";

type Db = pg.Pool | pg.PoolClient;

// "2026-03" → the partition's name and its range, in Lagos time.
function month(m: string) {
  const [y, mo] = m.split("-").map(Number);
  const next = mo === 12 ? `${y + 1}-01` : `${y}-${String(mo + 1).padStart(2, "0")}`;
  return { name: `orders_${m.replace("-", "_")}`, from: `${m}-01 00:00+01`, to: `${next}-01 00:00+01` };
}

// Make a month's partition. Run it from a scheduled job well before the month starts.
export async function createMonth(db: Db, m: string) {
  const { name, from, to } = month(m);
  await db.query(`CREATE TABLE IF NOT EXISTS ${pg.escapeIdentifier(name)} PARTITION OF orders
                  FOR VALUES FROM (${pg.escapeLiteral(from)}) TO (${pg.escapeLiteral(to)})`);
}

// Throw a whole month away: take it out of orders, then drop the table. No row-by-row delete.
export async function dropMonth(db: Db, m: string) {
  const name = pg.escapeIdentifier(month(m).name);
  await db.query(`ALTER TABLE orders DETACH PARTITION ${name}`);
  await db.query(`DROP TABLE ${name}`);
}
