import type pg from "pg";

// One step of a saga: an ordinary transaction in one service, and the transaction that undoes it.
export type Step = { name: string; run: () => Promise<void>; undo: () => Promise<void> };

// The orchestrator: run each step in turn. If one fails, undo the steps already done, newest first, and stop.
// `after` is called after each step that succeeds, so a test can look at the world halfway through.
export async function runSaga(steps: Step[], after?: (step: string) => Promise<void>) {
  const done: Step[] = [];
  const log: string[] = [];
  for (const s of steps) {
    try {
      await s.run();
    } catch (e) {
      log.push(`${s.name} failed: ${(e as Error).message}`);
      for (const d of done.reverse()) { await d.undo(); log.push(`${d.name} undone`); }
      return { ok: false, log };
    }
    done.push(s);
    log.push(`${s.name} done`);
    await after?.(s.name);
  }
  return { ok: true, log };
}

export type Dbs = { orders: pg.Pool; payments: pg.Pool; kitchen: pg.Pool };
export type Order = { id: number; phone: string; dish: string; portions: number; totalKobo: number };

// Placing an order is four steps in three services. Each run and each undo is one transaction in one database.
export function placeOrderSaga(db: Dbs, o: Order): Step[] {
  return [
    {
      name: "create order",
      run: async () => { await db.orders.query("INSERT INTO orders VALUES ($1, $2, $3, $4, $5, 'pending')",
                                               [o.id, o.phone, o.dish, o.portions, o.totalKobo]); },
      undo: async () => { await db.orders.query("UPDATE orders SET status = 'cancelled' WHERE id = $1", [o.id]); },
    },
    {
      name: "take payment",
      run: async () => {
        const c = await db.payments.connect();
        try {
          await c.query("BEGIN");
          await c.query("UPDATE wallets SET balance_kobo = balance_kobo - $2 WHERE phone = $1", [o.phone, o.totalKobo]);
          await c.query("INSERT INTO payments VALUES ($1, $2, 'taken')", [o.id, o.totalKobo]);
          await c.query("COMMIT");
        } catch (e) {
          await c.query("ROLLBACK");
          throw new Error("payment declined");
        } finally {
          c.release();
        }
      },
      // A refund is a new transaction, not an undo of the old one: the payment happened, and the record says so.
      undo: async () => {
        const c = await db.payments.connect();
        try {
          await c.query("BEGIN");
          await c.query("UPDATE wallets SET balance_kobo = balance_kobo + $2 WHERE phone = $1", [o.phone, o.totalKobo]);
          await c.query("UPDATE payments SET status = 'refunded' WHERE order_id = $1", [o.id]);
          await c.query("COMMIT");
        } finally {
          c.release();
        }
      },
    },
    {
      name: "reserve portions",
      run: async () => {
        const r = await db.kitchen.query("UPDATE stock SET portions = portions - $2 WHERE dish = $1 AND portions >= $2",
                                         [o.dish, o.portions]);
        if (r.rowCount === 0) throw new Error(`${o.dish} sold out`);
      },
      undo: async () => { await db.kitchen.query("UPDATE stock SET portions = portions + $2 WHERE dish = $1", [o.dish, o.portions]); },
    },
    {
      name: "confirm order",
      run: async () => { await db.orders.query("UPDATE orders SET status = 'confirmed' WHERE id = $1", [o.id]); },
      undo: async () => {},
    },
  ];
}
