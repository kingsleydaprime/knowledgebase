import type pg from "pg";

export type Dbs = { orders: pg.Pool; payments: pg.Pool; kitchen: pg.Pool };
export type Order = { id: number; phone: string; dish: string; portions: number; totalKobo: number };
type Step = { name: string; run: (o: Order) => Promise<void>; undo: (o: Order) => Promise<void> };
export class Crash extends Error {}

async function tx(db: pg.Pool, f: (c: pg.PoolClient) => Promise<void>) {
  const c = await db.connect();
  try { await c.query("BEGIN"); await f(c); await c.query("COMMIT"); }
  catch (e) { await c.query("ROLLBACK"); throw e; }
  finally { c.release(); }
}

// The steps from Sagas 1, now each safe to run more than once, because after a crash the orchestrator can't
// know whether a step it started had committed. Each step records what it did, keyed by the order id, and
// does nothing if the record is already there. `idempotent: false` gives the Sagas 1 payment, for comparison.
export function steps(db: Dbs, opt: { idempotent: boolean }): Step[] {
  return [
    {
      name: "create order",
      run: (o) => tx(db.orders, async (c) => { await c.query(
        "INSERT INTO orders VALUES ($1, $2, $3, $4, $5, 'pending') ON CONFLICT (id) DO NOTHING",
        [o.id, o.phone, o.dish, o.portions, o.totalKobo]); }),
      undo: (o) => tx(db.orders, async (c) => { await c.query("UPDATE orders SET status = 'cancelled' WHERE id = $1", [o.id]); }),
    },
    {
      name: "take payment",
      run: (o) => tx(db.payments, async (c) => {
        if (opt.idempotent) {
          const r = await c.query("INSERT INTO payments VALUES ($1, $2, 'taken') ON CONFLICT DO NOTHING", [o.id, o.totalKobo]);
          if (r.rowCount === 0) return;                                  // already taken: nothing to do
        }
        await c.query("UPDATE wallets SET balance_kobo = balance_kobo - $2 WHERE phone = $1", [o.phone, o.totalKobo]);
      }),
      undo: (o) => tx(db.payments, async (c) => {
        const r = await c.query("UPDATE payments SET status = 'refunded' WHERE order_id = $1 AND status = 'taken'", [o.id]);
        if (r.rowCount === 1) {                                          // only refund what was taken, once
          await c.query("UPDATE wallets SET balance_kobo = balance_kobo + $2 WHERE phone = $1", [o.phone, o.totalKobo]);
        }
      }),
    },
    {
      name: "reserve portions",
      run: (o) => tx(db.kitchen, async (c) => {
        const r = await c.query("INSERT INTO reservations VALUES ($1, $2, $3) ON CONFLICT DO NOTHING", [o.id, o.dish, o.portions]);
        if (r.rowCount === 0) return;
        const s = await c.query("UPDATE stock SET portions = portions - $2 WHERE dish = $1 AND portions >= $2", [o.dish, o.portions]);
        if (s.rowCount === 0) throw new Error(`${o.dish} sold out`);   // rolls back the reservation too
      }),
      undo: (o) => tx(db.kitchen, async (c) => {
        const r = await c.query("DELETE FROM reservations WHERE order_id = $1 RETURNING portions", [o.id]);
        if (r.rowCount === 1) await c.query("UPDATE stock SET portions = portions + $2 WHERE dish = $1", [o.dish, r.rows[0].portions]);
      }),
    },
    {
      name: "confirm order",
      run: (o) => tx(db.orders, async (c) => { await c.query("UPDATE orders SET status = 'confirmed' WHERE id = $1", [o.id]); }),
      undo: async () => {},
    },
  ];
}

export async function startSaga(db: Dbs, o: Order) {
  await db.orders.query("INSERT INTO sagas (id, data) VALUES ($1, $2)", [o.id, o]);
}

// Move a saga on until it's done or undone, saving its position after every step. `crashAfter` stops the
// process right after a step's transaction committed and before its progress was saved: the worst moment.
export async function advance(db: Dbs, sagaId: number, s: Step[], crashAfter?: string) {
  for (;;) {
    const { rows: [g] } = await db.orders.query("SELECT * FROM sagas WHERE id = $1", [sagaId]);
    if (g.status !== "running") return g.status as string;
    const o: Order = g.data;
    if (g.direction === "forward") {
      if (g.step === s.length) { await save(db, sagaId, g.step, "forward", "done"); continue; }
      try {
        await s[g.step].run(o);
      } catch (e) {
        if (e instanceof Crash) throw e;
        await save(db, sagaId, g.step - 1, "back", "running");          // start undoing what was done
        continue;
      }
      if (crashAfter === s[g.step].name) throw new Crash();
      await save(db, sagaId, g.step + 1, "forward", "running");
    } else {
      if (g.step < 0) { await save(db, sagaId, g.step, "back", "undone"); continue; }
      await s[g.step].undo(o);                                          // a compensation must not give up: retry it
      if (crashAfter === `undo ${s[g.step].name}`) throw new Crash();
      await save(db, sagaId, g.step - 1, "back", "running");
    }
  }
}
async function save(db: Dbs, id: number, step: number, direction: string, status: string) {
  await db.orders.query("UPDATE sagas SET step = $2, direction = $3, status = $4, updated_at = now() WHERE id = $1",
                        [id, step, direction, status]);
}

// After a restart: find every saga still running whose last progress is older than `stale`, and resume it.
export async function resumeStuck(db: Dbs, s: Step[], stale: string) {
  const { rows } = await db.orders.query(
    "SELECT id FROM sagas WHERE status = 'running' AND updated_at < now() - $1::interval ORDER BY id", [stale]);
  for (const r of rows) await advance(db, Number(r.id), s);
  return rows.length;
}
