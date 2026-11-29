import pg from "pg";

type Db = pg.Pool | pg.PoolClient;

// Which tables a query really read, and how many pages, from EXPLAIN ANALYZE.
// On a partitioned table, the partitions the planner couldn't rule out are the ones listed.
export async function scanned(db: Db, sql: string, params: unknown[] = []) {
  const { rows } = await db.query(`EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) ${sql}`, params);
  const top = rows[0]["QUERY PLAN"][0].Plan;
  const tables: string[] = [];
  const walk = (node: any) => {
    if (node["Relation Name"]) tables.push(node["Relation Name"]);
    for (const child of node.Plans ?? []) walk(child);
  };
  walk(top);
  return { tables: tables.sort(), pages: top["Shared Hit Blocks"] + top["Shared Read Blocks"] };
}
