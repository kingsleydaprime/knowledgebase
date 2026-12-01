import pg from "pg";

export class FakeBroker {
  published: { id: number; payload: any }[] = [];
  async publish(id: number, payload: any) { this.published.push({ id, payload }); }
}

// Add an event to the outbox, as placeOrderWithOutbox did, on its own here so the relay has work.
export async function addEvent(db: pg.Pool, payload: any) {
  await db.query("INSERT INTO outbox (topic, payload) VALUES ('orders', $1)", [payload]);
}

// One pass of the relay: take up to `batch` unsent rows, publish them, mark them sent, in one transaction.
//   lock "none":  any number of relays can take the same rows, and each publishes them.
//   lock "skip":  FOR UPDATE SKIP LOCKED: each row goes to one relay, as with section 10's job table.
export async function relayOnce(db: pg.Pool, broker: FakeBroker, o: { batch: number; lock: "none" | "skip" }) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const { rows } = await c.query(`SELECT id, payload FROM outbox WHERE sent_at IS NULL ORDER BY id LIMIT $1
                                    ${o.lock === "skip" ? "FOR UPDATE SKIP LOCKED" : ""}`, [o.batch]);
    for (const r of rows) await broker.publish(Number(r.id), r.payload);
    if (rows.length) await c.query("UPDATE outbox SET sent_at = now() WHERE id = ANY($1)", [rows.map((r) => r.id)]);
    await c.query("COMMIT");
    return rows.length;
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}

// A relay that only publishes while it holds a PostgreSQL advisory lock, so of several copies one is the
// leader and publishes everything in order; if it dies, its connection closes, the lock is released, and
// another copy takes over on its next try.
export async function leaderRelay(broker: FakeBroker, db: pg.Pool) {
  const me = new pg.Client();
  await me.connect();
  return {
    async tryOnce() {
      const { rows: [{ got }] } = await me.query("SELECT pg_try_advisory_lock(4242) AS got");
      if (!got) return -1;                                   // someone else is the leader
      let n = 0, k;
      while ((k = await relayOnce(db, broker, { batch: 100, lock: "none" })) > 0) n += k;
      return n;
    },
    die: () => me.end(),                                     // the connection closes: the lock goes with it
  };
}

// Wait for NOTIFY instead of polling: run a pass whenever an outbox row is committed, and every `fallbackMs`
// anyway, in case a notification was missed while the relay was reconnecting.
export async function listeningRelay(db: pg.Pool, broker: FakeBroker, fallbackMs: number) {
  const listener = new pg.Client();
  await listener.connect();
  let running = Promise.resolve();
  const pass = () => { running = running.then(() => relayOnce(db, broker, { batch: 100, lock: "skip" })).then(() => {}); };
  listener.on("notification", pass);
  await listener.query("LISTEN outbox");
  const timer = setInterval(pass, fallbackMs);
  return { stop: async () => { clearInterval(timer); await running; await listener.end(); } };
}

// Delete rows sent more than `olderThan` ago. Unsent rows are never deleted.
export async function cleanup(db: pg.Pool, olderThan: string) {
  const r = await db.query("DELETE FROM outbox WHERE sent_at < now() - $1::interval", [olderThan]);
  return r.rowCount ?? 0;
}
