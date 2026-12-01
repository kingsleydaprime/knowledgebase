import type pg from "pg";

export type Outcome = { schedule: string; due: Date; status: "claimed" | "skipped: still running"; id?: number; missed: number };

// Every copy of the scheduler calls tick every few seconds. The row lock means only one copy handles a due
// schedule; the others skip it. Missed slots are run once, for the latest one, and a slot that comes due while
// the last run's lease still holds is skipped rather than run on top of it. The lab passes `now` so the test
// controls time; in production use PostgreSQL's now(), so copies whose clocks drift still agree.
export async function tick(db: pg.Pool, copy: string, now: Date): Promise<Outcome[]> {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const due = await c.query(
      "SELECT name, every_s, lease_s, next_due, lease_until FROM schedules WHERE next_due <= $1 FOR UPDATE SKIP LOCKED", [now]);
    const out: Outcome[] = [];
    for (const s of due.rows) {
      const every = s.every_s * 1000;
      const missed = Math.floor((now.getTime() - s.next_due.getTime()) / every);   // slots passed with nobody running them
      const slot = new Date(s.next_due.getTime() + missed * every);              // the latest due slot stands for them all
      const next = new Date(slot.getTime() + every);
      if (s.lease_until && s.lease_until > now) {                                // the last run is still going
        await c.query("UPDATE schedules SET next_due = $2 WHERE name = $1", [s.name, next]);
        out.push({ schedule: s.name, due: slot, status: "skipped: still running", missed });
        continue;
      }
      const r = await c.query(
        "INSERT INTO runs (schedule, due, copy, started) VALUES ($1, $2, $3, $4) ON CONFLICT (schedule, due) DO NOTHING RETURNING id",
        [s.name, slot, copy, now]);
      const id = r.rows[0]?.id === undefined ? undefined : Number(r.rows[0].id);
      await c.query("UPDATE schedules SET next_due = $2, lease_until = $3, run_id = $4 WHERE name = $1",
        [s.name, next, id === undefined ? null : new Date(now.getTime() + s.lease_s * 1000), id ?? null]);
      if (id !== undefined) out.push({ schedule: s.name, due: slot, status: "claimed", id, missed });
    }
    await c.query("COMMIT");
    return out;
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}

// A run reports that it finished. The lease is cleared only if it's still this run's: a run that was given up
// for dead and finishes late must not end the lease of the run that replaced it.
export async function finish(db: pg.Pool, id: number, now: Date) {
  await db.query("UPDATE runs SET finished = $2 WHERE id = $1", [id, now]);
  await db.query("UPDATE schedules SET lease_until = NULL, run_id = NULL WHERE run_id = $1", [id]);
}
