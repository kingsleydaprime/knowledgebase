import type pg from "pg";

// An event as a subscriber receives it. `id` is unique per event; `version` is the shape of `data`.
export type Event = { id: number; type: string; version: number; data: any };

// ---- Duplicates: the same event delivered twice

// Adds 10 points every time it's called, so a second delivery of the same event adds 10 more.
export async function awardNaive(db: pg.Pool, e: Event) {
  await db.query(`INSERT INTO loyalty_points VALUES ($1, 10)
                  ON CONFLICT (phone) DO UPDATE SET points = loyalty_points.points + 10`, [phone(e)]);
}

// Records the event's id and adds the points in one transaction. A second delivery finds the id already there
// and does nothing, so applying an event twice has the same effect as applying it once.
export async function awardOnce(db: pg.Pool, e: Event) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const seen = await c.query("INSERT INTO processed VALUES ('loyalty', $1) ON CONFLICT DO NOTHING", [e.id]);
    if (seen.rowCount === 1) {
      await c.query(`INSERT INTO loyalty_points VALUES ($1, 10)
                     ON CONFLICT (phone) DO UPDATE SET points = loyalty_points.points + 10`, [phone(e)]);
    }
    await c.query("COMMIT");
  } catch (err) {
    await c.query("ROLLBACK");
    throw err;
  } finally {
    c.release();
  }
}

// ---- Order: events for one order arriving in the wrong order

// Sets whatever status arrived last.
export async function statusNaive(db: pg.Pool, e: Event) {
  await db.query(`INSERT INTO order_status VALUES ($1, $2, $3)
                  ON CONFLICT (order_id) DO UPDATE SET status = EXCLUDED.status, seq = EXCLUDED.seq`,
                 [e.data.order, e.data.status, e.data.seq]);
}

// Sets the status only if this event comes later in the order's own sequence than the one already applied.
export async function statusInSequence(db: pg.Pool, e: Event) {
  await db.query(`INSERT INTO order_status VALUES ($1, $2, $3)
                  ON CONFLICT (order_id) DO UPDATE SET status = EXCLUDED.status, seq = EXCLUDED.seq
                  WHERE order_status.seq < EXCLUDED.seq`,
                 [e.data.order, e.data.status, e.data.seq]);
}

// ---- Shape: order_placed changed from version 1 to version 2
//   v1: { order, phone, total_kobo }
//   v2: { order, customer: { phone }, total: { amount: kobo, currency } }

// Turn any version into the newest, so the rest of the subscriber is written once, for version 2 only.
export function upcast(e: Event): Event {
  if (e.type === "order_placed" && e.version === 1) {
    const { order, phone, total_kobo } = e.data;
    return { ...e, version: 2, data: { order, customer: { phone }, total: { amount: total_kobo, currency: "NGN" } } };
  }
  return e;
}

// The phone number, read the version 2 way.
export function phone(e: Event): string {
  return e.data.customer.phone;
}
