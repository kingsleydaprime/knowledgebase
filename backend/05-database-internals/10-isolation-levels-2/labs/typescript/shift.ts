import pg from "pg";

export type Level = "REPEATABLE READ" | "SERIALIZABLE";

// A cook asks to go home. Allowed only if someone else is still on shift. `pause` lets a test hold the
// transaction between the check and the change, where a second request can slip in.
export async function goHome(db: pg.Client, cook: string, level: Level, pause = async () => {}): Promise<boolean> {
  await db.query(`BEGIN ISOLATION LEVEL ${level}`);
  try {
    const { rows } = await db.query("SELECT count(*)::int AS n FROM cooks WHERE on_shift AND name <> $1", [cook]);
    await pause();
    if (rows[0].n === 0) {
      await db.query("ROLLBACK");
      return false;
    }
    await db.query("UPDATE cooks SET on_shift = false WHERE name = $1", [cook]);
    await db.query("COMMIT");
    return true;
  } catch (err) {
    await db.query("ROLLBACK");
    throw err;
  }
}

// Serializable may refuse a transaction with code 40001 ("could not serialize access"). That isn't a bug:
// it means "run me again". Retry a few times, waiting a little longer and a little randomly each time.
export async function withRetry<T>(work: () => Promise<T>, tries = 5): Promise<{ result: T; attempts: number }> {
  for (let attempt = 1; ; attempt++) {
    try {
      return { result: await work(), attempts: attempt };
    } catch (err: any) {
      if (err.code !== "40001" || attempt === tries) throw err;
      await new Promise((r) => setTimeout(r, Math.random() * 20 * 2 ** attempt));
    }
  }
}
