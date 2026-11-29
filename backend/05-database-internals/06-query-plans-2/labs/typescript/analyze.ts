import pg from "pg";

export type Step = {
  node: string; on?: string;
  guess: number; actual: number; loops: number; // rows the planner expected, rows it got (per loop)
  pages: number; children: Step[];
};

// Runs the query under EXPLAIN ANALYZE and keeps, for every step, the planner's guess next to what happened.
export async function explainAnalyze(db: pg.Client, sql: string): Promise<{ top: Step; ms: number }> {
  const { rows } = await db.query(`EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) ${sql}`);
  const out = rows[0]["QUERY PLAN"][0];
  return { top: toStep(out.Plan), ms: out["Execution Time"] };
}

function toStep(n: any): Step {
  return {
    node: n["Node Type"], on: n["Index Name"] ?? n["Relation Name"],
    guess: n["Plan Rows"], actual: n["Actual Rows"], loops: n["Actual Loops"],
    pages: n["Shared Hit Blocks"] + n["Shared Read Blocks"],
    children: (n.Plans ?? []).map(toStep),
  };
}

// The step whose guess was furthest from the truth, either way. On a tie it keeps the deeper step: a bad
// guess starts at the bottom and is copied upwards, so the deepest one is where it began.
export function worstGuess(step: Step): { step: Step; off: number } {
  const off = Math.max(step.actual, 1) / Math.max(step.guess, 1);
  let worst = { step, off: Math.max(off, 1 / off) };
  for (const c of step.children) {
    const w = worstGuess(c);
    if (w.off >= worst.off) worst = w;
  }
  return worst;
}
