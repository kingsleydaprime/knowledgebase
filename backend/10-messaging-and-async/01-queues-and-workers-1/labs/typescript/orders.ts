import pg from "pg";
import type { FakeSms } from "./sms.ts";
import { enqueue } from "./queue.ts";

// Before: the request saves the order, then texts the customer, and only then answers.
export async function placeOrderInline(db: pg.Pool, sms: FakeSms, phone: string, dish: string) {
  const { rows } = await db.query("INSERT INTO orders (phone, dish) VALUES ($1, $2) RETURNING id", [phone, dish]);
  await sms.send(phone, `Mama Put: order ${rows[0].id} received`);
  return rows[0].id;
}

// After: the request saves the order and a job in one transaction, and answers. A worker sends the text later.
export async function placeOrder(db: pg.Pool, phone: string, dish: string) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const { rows } = await c.query("INSERT INTO orders (phone, dish) VALUES ($1, $2) RETURNING id", [phone, dish]);
    await enqueue(c, "sms", { phone, text: `Mama Put: order ${rows[0].id} received` });
    const left = await c.query(
      "UPDATE dishes SET portions = portions - 1 WHERE dish = $1 AND portions > 0", [dish]);
    if (left.rowCount === 0) throw new Error(`${dish} is sold out`); // ROLLBACK removes the order and the job
    await c.query("COMMIT");
    return rows[0].id;
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}
