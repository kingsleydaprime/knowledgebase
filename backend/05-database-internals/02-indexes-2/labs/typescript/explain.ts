import pg from "pg";

export type Plan = { steps: string[]; scanned: number; rows: number; pages: number };

// Runs the query under EXPLAIN ANALYZE. `steps` is the plan from the top down, with the index name where
// one is used, e.g. ["Limit", "Index Scan Backward on orders_kitchen_idx"]. `scanned` is how many rows the
// bottom step found; `rows` is how many came out of the top.
export async function explain(db: pg.Client, sql: string, params: unknown[] = []): Promise<Plan> {
  const { rows } = await db.query(`EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) ${sql}`, params);
  const top = rows[0]["QUERY PLAN"][0].Plan;
  const steps: string[] = [];
  let n = top;
  for (;;) {
    const dir = n["Scan Direction"] === "Backward" ? " Backward" : "";
    steps.push(n["Index Name"] ? `${n["Node Type"]}${dir} on ${n["Index Name"]}` : n["Node Type"]);
    if (!n.Plans) break;
    n = n.Plans[0];
  }
  return {
    steps,
    scanned: n["Actual Rows"],
    rows: top["Actual Rows"],
    pages: top["Shared Hit Blocks"] + top["Shared Read Blocks"],
  };
}
