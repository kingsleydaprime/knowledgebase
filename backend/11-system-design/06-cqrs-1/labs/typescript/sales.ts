import type pg from "pg";

export type Item = { dishId: number; portions: number };
export type Row = { dish: string; portions: number; takings_kobo: number };

// The query side, read from the write tables: today's sales by dish, worked out from every item sold today.
// It's correct, and it reads more rows with every order placed.
export async function salesFromOrders(db: pg.Pool): Promise<Row[]> {
  const { rows } = await db.query(`
    SELECT d.name AS dish, sum(i.portions)::int AS portions, sum(i.portions * d.price_kobo)::int AS takings_kobo
      FROM orders o JOIN order_items i ON i.order_id = o.id JOIN dishes d ON d.id = i.dish_id
     WHERE o.placed_at >= current_date
     GROUP BY d.name ORDER BY takings_kobo DESC, dish`);
  return rows;
}

// The same screen read from its own table: at most one row per dish, already added up.
export async function salesFromReadModel(db: pg.Pool): Promise<Row[]> {
  const { rows } = await db.query(`
    SELECT dish, portions, takings_kobo::int AS takings_kobo FROM dish_sales
     WHERE day = current_date ORDER BY takings_kobo DESC, dish`);
  return rows;
}

// The command side: place an order. With `readModel`, the same transaction also adds the order to dish_sales,
// so the two can never disagree: both are saved, or neither is.
export async function placeOrder(db: pg.Pool, phone: string, items: Item[], o: { readModel: boolean; failReadModel?: boolean }) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const { rows } = await c.query("INSERT INTO orders (phone) VALUES ($1) RETURNING id", [phone]);
    for (const it of items) {
      await c.query("INSERT INTO order_items VALUES ($1, $2, $3)", [rows[0].id, it.dishId, it.portions]);
    }
    if (o.readModel) {
      if (o.failReadModel) throw new Error("bug in the read model update");
      for (const it of items) {
        await c.query(`
          INSERT INTO dish_sales SELECT current_date, name, $2, $2 * price_kobo FROM dishes WHERE id = $1
          ON CONFLICT (day, dish) DO UPDATE SET portions = dish_sales.portions + EXCLUDED.portions,
                                                takings_kobo = dish_sales.takings_kobo + EXCLUDED.takings_kobo`,
          [it.dishId, it.portions]);
      }
    }
    await c.query("COMMIT");
    return rows[0].id as number;
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}

// Fill the read model once from what's already there: needed the day a read model is added to a live system.
export async function backfill(db: pg.Pool) {
  await db.query(`
    INSERT INTO dish_sales
    SELECT o.placed_at::date, d.name, sum(i.portions), sum(i.portions * d.price_kobo)
      FROM orders o JOIN order_items i ON i.order_id = o.id JOIN dishes d ON d.id = i.dish_id
     GROUP BY 1, 2
    ON CONFLICT (day, dish) DO NOTHING`);
}
