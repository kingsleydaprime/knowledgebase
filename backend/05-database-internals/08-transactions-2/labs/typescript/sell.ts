import pg from "pg";

// Four ways to sell one plate. Each runs inside a transaction the caller has started on `db`,
// and returns true if a plate was sold.

// 1. Read, decide in code, write back. Two requests at once can both read 1 and both sell.
export async function sellReadThenWrite(db: pg.ClientBase, dish: string): Promise<boolean> {
  const { rows } = await db.query("SELECT portions FROM stock WHERE dish = $1", [dish]);
  if (rows[0].portions < 1) return false;
  await db.query("UPDATE stock SET portions = $2 WHERE dish = $1", [dish, rows[0].portions - 1]);
  return true;
}

// 2. One atomic statement: the check and the change happen together, on the row as it is now.
export async function sellAtomic(db: pg.ClientBase, dish: string): Promise<boolean> {
  const { rowCount } = await db.query(
    "UPDATE stock SET portions = portions - 1 WHERE dish = $1 AND portions >= 1", [dish]);
  return rowCount === 1;
}

// 3. Lock the row while reading it: a second request waits here until the first commits.
export async function sellLocked(db: pg.ClientBase, dish: string): Promise<boolean> {
  const { rows } = await db.query("SELECT portions FROM stock WHERE dish = $1 FOR UPDATE", [dish]);
  if (rows[0].portions < 1) return false;
  await db.query("UPDATE stock SET portions = portions - 1 WHERE dish = $1", [dish]);
  return true;
}

// 4. Optimistic: remember the version you read; the write only counts if nobody changed it since.
export async function readStock(db: pg.ClientBase, dish: string): Promise<{ portions: number; version: number }> {
  const { rows } = await db.query("SELECT portions, version FROM stock WHERE dish = $1", [dish]);
  return rows[0];
}

export async function sellIfUnchanged(db: pg.ClientBase, dish: string, seen: { portions: number; version: number }) {
  if (seen.portions < 1) return "sold out";
  const { rowCount } = await db.query(
    "UPDATE stock SET portions = portions - 1, version = version + 1 WHERE dish = $1 AND version = $2",
    [dish, seen.version]);
  return rowCount === 1 ? "sold" : "changed: read again and retry";
}
