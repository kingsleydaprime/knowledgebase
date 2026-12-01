import type pg from "pg";

// The code the pipeline checks: placing an order refuses a portion count below 1.
export async function placeOrder(db: pg.Pool, phone: string, portions: number) {
  if (!Number.isInteger(portions) || portions < 1) throw new Error("portions must be at least 1");
  const { rows } = await db.query("INSERT INTO orders (phone, portions) VALUES ($1, $2) RETURNING id", [phone, portions]);
  return Number(rows[0].id);
}
