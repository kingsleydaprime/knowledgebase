import pg from "pg";

type Db = pg.Pool | pg.PoolClient;

// "Does `to` depend on `from` alone?" If it does, every value of `from` has exactly one value of `to`.
// This returns the values of `from` that break that rule, with every different `to` they have.
// An empty list means the data agrees (today) that `from` decides `to`.
export async function breaks(db: Db, table: string, from: string, to: string) {
  const t = pg.escapeIdentifier(table), f = pg.escapeIdentifier(from), v = pg.escapeIdentifier(to);
  const { rows } = await db.query(
    `SELECT ${f} AS key, array_agg(DISTINCT ${v} ORDER BY ${v}) AS seen
     FROM ${t} GROUP BY ${f} HAVING count(DISTINCT ${v}) > 1 ORDER BY ${f}`);
  return rows as { key: unknown; seen: unknown[] }[];
}
