import type pg from "pg";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// A stand-in for another service (the kitchen, SMS, loyalty points): it takes `ms` to do its job, can be down,
// and records which orders it handled.
export type Service = { name: string; ms: number; down: boolean; handled: number[] };
export const service = (name: string, ms: number): Service => ({ name, ms, down: false, handled: [] });
async function handle(s: Service, orderId: number) {
  await sleep(s.ms);
  if (s.down) throw new Error(`${s.name} is down`);
  s.handled.push(orderId);
}

// Calls: the order service tells every other service what to do, one after another, and waits for each.
// It has to know all of them, its answer takes as long as all of them together, and any one being down
// turns the customer's order into an error, after the order was saved and the others had acted on it.
export async function placeOrderWithCalls(db: pg.Pool, phone: string, services: Service[]) {
  const { rows: [o] } = await db.query("INSERT INTO orders (phone) VALUES ($1) RETURNING id", [phone]);
  for (const s of services) await handle(s, o.id);
  return Number(o.id);
}

// An event: the order service saves the order and says "order placed", in one transaction, and answers.
// It doesn't know who's listening.
export async function placeOrderWithEvent(db: pg.Pool, phone: string) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const { rows: [o] } = await c.query("INSERT INTO orders (phone) VALUES ($1) RETURNING id", [phone]);
    await c.query("INSERT INTO events (type, data) VALUES ('order_placed', $1)", [{ order: Number(o.id), phone }]);
    await c.query("COMMIT");
    return Number(o.id);
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}

// A subscriber: handle, oldest first, every event it hasn't handled yet, recording each one as it goes.
// Stops at the first failure and leaves that event for next time. Returns how many it handled.
export async function deliver(db: pg.Pool, s: Service) {
  let n = 0;
  for (;;) {
    const { rows: [e] } = await db.query(`
      SELECT id, data FROM events e
       WHERE NOT EXISTS (SELECT 1 FROM deliveries d WHERE d.subscriber = $1 AND d.event_id = e.id)
       ORDER BY id LIMIT 1`, [s.name]);
    if (!e) return n;
    try {
      await handle(s, e.data.order);
    } catch {
      return n;
    }
    await db.query("INSERT INTO deliveries VALUES ($1, $2)", [s.name, e.id]);
    n++;
  }
}
