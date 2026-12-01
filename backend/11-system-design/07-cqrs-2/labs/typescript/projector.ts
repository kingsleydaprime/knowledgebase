import type pg from "pg";

export type Item = { dishId: number; portions: number };

// The command side writes the order, its items and an "order placed" event, in one transaction. The event
// carries each dish's name and the price charged, so the read side never has to look them up later.
// Returns the transaction id, so a caller can wait until the read side has caught up with it.
export async function writeOrder(c: pg.PoolClient, phone: string, items: Item[]) {
  const { rows: [o] } = await c.query("INSERT INTO orders (phone) VALUES ($1) RETURNING id, placed_at::date AS day", [phone]);
  const lines = [];
  for (const it of items) {
    await c.query("INSERT INTO order_items VALUES ($1, $2, $3)", [o.id, it.dishId, it.portions]);
    const { rows: [d] } = await c.query("SELECT name, price_kobo FROM dishes WHERE id = $1", [it.dishId]);
    lines.push({ dish: d.name, portions: it.portions, takings_kobo: it.portions * d.price_kobo });
  }
  const { rows: [e] } = await c.query(
    "INSERT INTO order_events (type, data) VALUES ('order_placed', $1) RETURNING tx",
    [{ order: o.id, day: o.day, lines }]);
  return e.tx as string;
}

export async function placeOrder(db: pg.Pool, phone: string, items: Item[]) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const tx = await writeOrder(c, phone, items);
    await c.query("COMMIT");
    return tx;
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}

// The projector: read the events it hasn't seen, add them to dish_sales, and move its position, all in one
// transaction, so a crash halfway repeats nothing and skips nothing. Returns how many events it applied.
//   safe: false  follows event ids: "everything after id 41". An event whose transaction commits late, after a
//                higher id was already projected, is skipped for ever.
//   safe: true   follows transactions: "every event from a transaction older than the oldest still running".
//                Those can't change any more, so nothing committed late is missed.
export async function project(db: pg.Pool, o: { safe: boolean; fail?: boolean }) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const { rows: [pos] } = await c.query("SELECT last_id, below_tx FROM projector WHERE name = 'dish_sales' FOR UPDATE");
    let events;
    if (o.safe) {
      const { rows: [{ xmin }] } = await c.query("SELECT pg_snapshot_xmin(pg_current_snapshot()) AS xmin");
      ({ rows: events } = await c.query(
        "SELECT id, data FROM order_events WHERE tx >= $1::xid8 AND tx < $2::xid8 ORDER BY tx, id", [pos.below_tx, xmin]));
      await c.query("UPDATE projector SET below_tx = $1::xid8 WHERE name = 'dish_sales'", [xmin]);
    } else {
      ({ rows: events } = await c.query("SELECT id, data FROM order_events WHERE id > $1 ORDER BY id", [pos.last_id]));
      if (events.length > 0) {
        await c.query("UPDATE projector SET last_id = $1 WHERE name = 'dish_sales'", [events.at(-1).id]);
      }
    }
    if (o.fail && events.length > 0) throw new Error("bug in the projector");
    for (const e of events) {
      for (const l of e.data.lines) {
        await c.query(`
          INSERT INTO dish_sales VALUES ($1, $2, $3, $4)
          ON CONFLICT (day, dish) DO UPDATE SET portions = dish_sales.portions + EXCLUDED.portions,
                                                takings_kobo = dish_sales.takings_kobo + EXCLUDED.takings_kobo`,
          [e.data.day, l.dish, l.portions, l.takings_kobo]);
      }
    }
    await c.query("COMMIT");
    return events.length;
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}

// Wait until the read side includes the transaction `tx`: the way to read your own write from a read model.
export async function waitFor(db: pg.Pool, tx: string, timeoutMs: number) {
  const end = Date.now() + timeoutMs;
  while (Date.now() < end) {
    const { rows } = await db.query("SELECT below_tx > $1::xid8 AS done FROM projector WHERE name = 'dish_sales'", [tx]);
    if (rows[0].done) return true;
    await new Promise((z) => setTimeout(z, 20));
  }
  return false;
}

// Rebuild the read model from nothing: empty it, move the position back to the start, and project every event.
export async function rebuild(db: pg.Pool) {
  await db.query("TRUNCATE dish_sales; UPDATE projector SET last_id = 0, below_tx = '0' WHERE name = 'dish_sales'");
  while ((await project(db, { safe: true })) > 0);
}
