import pg from "pg";

// Runs `work` inside one transaction on one client from the pool: COMMIT if it finishes, ROLLBACK if it
// throws. The client goes back to the pool either way.
export async function withTransaction<T>(pool: pg.Pool, work: (db: pg.PoolClient) => Promise<T>): Promise<T> {
  const db = await pool.connect();
  try {
    await db.query("BEGIN");
    const result = await work(db);
    await db.query("COMMIT");
    return result;
  } catch (err) {
    await db.query("ROLLBACK");
    throw err;
  } finally {
    db.release();
  }
}

// Placing an order is three writes that must all happen or none: take the plates from the pot, record the
// order, record the payment.
export async function placeOrder(db: pg.ClientBase, dish: string, plates: number, kobo: number): Promise<number> {
  await db.query("UPDATE stock SET portions = portions - $2 WHERE dish = $1", [dish, plates]);
  const { rows } = await db.query("INSERT INTO orders (dish, plates) VALUES ($1, $2) RETURNING id", [dish, plates]);
  await db.query("INSERT INTO payments (order_id, kobo) VALUES ($1, $2)", [rows[0].id, kobo]);
  return Number(rows[0].id);
}
