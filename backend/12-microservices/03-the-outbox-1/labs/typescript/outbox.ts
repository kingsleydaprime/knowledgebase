import type pg from "pg";

// A stand-in for a broker such as RabbitMQ or Kafka from section 10: it keeps what it was sent, and can be down.
export class FakeBroker {
  published: { topic: string; payload: any }[] = [];
  down = false;
  async publish(topic: string, payload: any) {
    if (this.down) throw new Error("broker unavailable");
    this.published.push({ topic, payload });
  }
}

// `crash` stands in for the process dying at the worst moment: a deploy, an out-of-memory kill, a power cut.
export class Crash extends Error {}

// Two steps: commit the order, then publish its event. A crash between them leaves an order nobody hears of.
export async function placeOrderDualWrite(db: pg.Pool, broker: FakeBroker, phone: string, total: number, crash = false) {
  const { rows: [o] } = await db.query("INSERT INTO orders (phone, total_kobo) VALUES ($1, $2) RETURNING id", [phone, total]);
  if (crash) throw new Crash();
  await broker.publish("orders", { type: "order_placed", order: Number(o.id), total });
  return Number(o.id);
}

// One step: the order and its event are written in one transaction. Publishing is the relay's job, later.
export async function placeOrderWithOutbox(db: pg.Pool, phone: string, total: number) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const { rows: [o] } = await c.query("INSERT INTO orders (phone, total_kobo) VALUES ($1, $2) RETURNING id", [phone, total]);
    await c.query("INSERT INTO outbox (topic, payload) VALUES ('orders', $1)",
                  [{ type: "order_placed", order: Number(o.id), total }]);
    await c.query("COMMIT");
    return Number(o.id);
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}

// The relay: publish unsent outbox rows, oldest first, marking each sent after the broker has it. If the broker
// is down it stops and tries again next run. A crash after publishing but before marking means that row is
// published again next run: the outbox gives at-least-once, never less. Returns how many it published.
export async function relay(db: pg.Pool, broker: FakeBroker, o: { batch: number; crashAfterPublish?: (id: number) => boolean }) {
  const { rows } = await db.query("SELECT id, topic, payload FROM outbox WHERE sent_at IS NULL ORDER BY id LIMIT $1", [o.batch]);
  let n = 0;
  for (const r of rows) {
    try {
      await broker.publish(r.topic, r.payload);
    } catch {
      return n;
    }
    if (o.crashAfterPublish?.(Number(r.id))) throw new Crash();
    await db.query("UPDATE outbox SET sent_at = now() WHERE id = $1", [r.id]);
    n++;
  }
  return n;
}
