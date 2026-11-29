import pg from "pg";

type Db = pg.Pool | pg.PoolClient;

// How many different answers the database gives to "where does this customer live?".
// One fact stored once can only have one answer. Copied into many rows, it can have several.
export async function addressesOf(db: Db, phone: string): Promise<string[]> {
  const { rows } = await db.query(
    "SELECT DISTINCT address FROM orders WHERE phone = $1 ORDER BY address", [phone]);
  return rows.map((r) => r.address);
}

// The "change my address" endpoint, written two ways against the wide table.
// rowCount is how many rows the UPDATE changed.
export async function moveCustomer(db: Db, phone: string, address: string): Promise<number> {
  const r = await db.query("UPDATE orders SET address = $2 WHERE phone = $1", [phone, address]);
  return r.rowCount ?? 0;
}

export async function moveCustomerOnLatestOrder(db: Db, phone: string, address: string): Promise<number> {
  const r = await db.query(
    `UPDATE orders SET address = $2
     WHERE id = (SELECT max(id) FROM orders WHERE phone = $1)`, [phone, address]);
  return r.rowCount ?? 0;
}

// 8 KB pages the tables' rows take on disk (not counting their indexes).
export async function pages(db: Db, ...tables: string[]): Promise<number> {
  let total = 0;
  for (const t of tables) {
    const { rows } = await db.query("SELECT pg_relation_size($1) / 8192 AS n", [t]);
    total += Number(rows[0].n);
  }
  return total;
}
