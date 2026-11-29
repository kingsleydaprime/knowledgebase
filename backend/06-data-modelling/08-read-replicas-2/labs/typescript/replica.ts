import pg from "pg";

type Db = pg.Pool | pg.PoolClient | pg.Client;

// The two halves of an order endpoint, each given the database it should use.
export async function placeOrder(db: Db, phone: string, dish: string): Promise<number> {
  const { rows } = await db.query("INSERT INTO orders (phone, dish) VALUES ($1, $2) RETURNING id", [phone, dish]);
  return Number(rows[0].id);
}

export async function getOrder(db: Db, id: number) {
  const { rows } = await db.query("SELECT id, phone, dish FROM orders WHERE id = $1", [id]);
  return rows[0] ?? null;            // null becomes a 404
}

// How far behind the replica is, in bytes of WAL: what the primary has written minus what the replica has replayed.
export async function lagBytes(primary: Db, replica: Db): Promise<number> {
  const p = (await primary.query("SELECT pg_current_wal_lsn() AS lsn")).rows[0].lsn;
  const r = (await replica.query("SELECT pg_last_wal_replay_lsn() AS lsn")).rows[0].lsn;
  const { rows } = await primary.query("SELECT pg_wal_lsn_diff($1, $2) AS bytes", [p, r]);
  return Number(rows[0].bytes);
}

// Wait until the replica has replayed everything the primary had written when we asked.
export async function waitForReplica(primary: Db, replica: Db, timeoutMs = 5000) {
  const target = (await primary.query("SELECT pg_current_wal_lsn() AS lsn")).rows[0].lsn;
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    const { rows } = await replica.query("SELECT pg_last_wal_replay_lsn() >= $1::pg_lsn AS done", [target]);
    if (rows[0].done) return;
    await new Promise((r) => setTimeout(r, 10));
  }
  throw new Error("replica did not catch up in time");
}
