import pg from "pg";

// `n` requests arrive at once; each needs the database for `ms` milliseconds. Returns, for each request,
// how long it waited for a connection and how long it took in all.
export async function burst(pool: pg.Pool, n: number, ms: number) {
  const start = performance.now();
  return Promise.all(Array.from({ length: n }, async () => {
    const t0 = performance.now();
    const db = await pool.connect();
    const waited = performance.now() - t0;
    try {
      await db.query("SELECT pg_sleep($1)", [ms / 1000]);
    } finally {
      db.release(); // always, even if the query throws
    }
    return { waited, total: performance.now() - start };
  }));
}

// What the pool looks like right now: connections open, connections free, requests queued.
export const poolState = (pool: pg.Pool) =>
  ({ open: pool.totalCount, idle: pool.idleCount, waiting: pool.waitingCount });
