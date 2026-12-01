// Test helper: a fresh, empty PostgreSQL database per service, all in the one throwaway cluster
// that ../shared/with-postgres.sh started.
import pg from "pg";

export async function freshDatabases(...names: string[]) {
  const admin = new pg.Client();
  await admin.connect();
  for (const n of names) {
    await admin.query(`DROP DATABASE IF EXISTS ${n} WITH (FORCE)`);
    await admin.query(`CREATE DATABASE ${n}`);
  }
  await admin.end();
  return Object.fromEntries(names.map((n) => [n, new pg.Pool({ database: n, max: 10 })])) as Record<string, pg.Pool>;
}
