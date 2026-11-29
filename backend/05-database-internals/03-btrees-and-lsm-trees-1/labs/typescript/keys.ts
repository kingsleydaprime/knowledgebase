import pg from "pg";

export type Shape = { pages: number; leafPages: number; fullness: number; levels: number };

// How big an index is and how full its leaves are, from the pgstattuple extension.
export async function shape(db: pg.Client, index: string): Promise<Shape> {
  const { rows } = await db.query(
    "SELECT index_size / 8192 AS pages, leaf_pages, avg_leaf_density, tree_level FROM pgstatindex($1)", [index]);
  const r = rows[0];
  return { pages: Number(r.pages), leafPages: Number(r.leaf_pages),
           fullness: Number(r.avg_leaf_density), levels: Number(r.tree_level) + 1 };
}

// Inserts n orders whose id comes from `newId` (an SQL expression) and returns how many pages the insert
// changed ("dirtied"): every one of them has to be written back to disk later.
export async function pagesDirtied(db: pg.Client, table: string, newId: string, n: number): Promise<number> {
  await db.query("CHECKPOINT"); // start clean: every page is already on disk
  const { rows } = await db.query(
    `EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON)
     INSERT INTO ${table} SELECT ${newId}, 'suya' FROM generate_series(1, ${n})`);
  return rows[0]["QUERY PLAN"][0].Plan["Shared Dirtied Blocks"];
}
