import pg from "pg";

export type Step = { node: string; on?: string; cost: number; rows: number; children: Step[] };

// Asks for the plan without running the query (plain EXPLAIN) and keeps, for every step: what it is,
// which table or index it reads, its estimated total cost and the rows it expects to produce.
export async function plan(db: pg.Client, sql: string, params: unknown[] = []): Promise<Step> {
  const { rows } = await db.query(`EXPLAIN (FORMAT JSON) ${sql}`, params);
  return toStep(rows[0]["QUERY PLAN"][0].Plan);
}

function toStep(n: any): Step {
  return {
    node: n["Node Type"],
    on: n["Index Name"] ?? n["Relation Name"],
    cost: n["Total Cost"],
    rows: n["Plan Rows"],
    children: (n.Plans ?? []).map(toStep),
  };
}

// The plan as indented lines, the way EXPLAIN prints it: children under their parent.
export function show(step: Step, depth = 0): string[] {
  const on = step.on ? ` on ${step.on}` : "";
  const line = `${"  ".repeat(depth)}${step.node}${on}  cost=${step.cost} rows=${step.rows}`;
  return [line, ...step.children.flatMap((c) => show(c, depth + 1))];
}
