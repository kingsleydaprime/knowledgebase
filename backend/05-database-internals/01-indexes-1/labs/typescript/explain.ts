import pg from "pg";

export type Plan = { node: string; index?: string; rows: number; pages: number };

// Runs the query for real under EXPLAIN ANALYZE and keeps the three numbers that matter here:
// how the database found the rows, how many it returned, and how many 8 KB pages it touched.
export async function explain(db: pg.Client, sql: string, params: unknown[] = []): Promise<Plan> {
  const { rows } = await db.query(`EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) ${sql}`, params);
  const top = rows[0]["QUERY PLAN"][0].Plan;
  return {
    node: top["Node Type"],
    index: top["Index Name"],
    rows: top["Actual Rows"],
    pages: top["Shared Hit Blocks"] + top["Shared Read Blocks"],
  };
}
