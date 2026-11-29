import pg from "pg";

// Sends writes to the primary and reads to the replica, except when the replica hasn't yet
// replayed this user's last write: then that user's read goes to the primary.
export class Router {
  primary: pg.Pool;
  replica: pg.Pool;
  lastWrite = new Map<string, string>();     // user → the primary's WAL position after their last write
  sent = { primary: 0, replica: 0 };

  constructor(primary: pg.Pool, replica: pg.Pool) {
    this.primary = primary;
    this.replica = replica;
  }

  async write(user: string, sql: string, params: unknown[] = []) {
    const result = await this.primary.query(sql, params);
    const { rows } = await this.primary.query("SELECT pg_current_wal_lsn() AS lsn");
    this.lastWrite.set(user, rows[0].lsn);
    this.sent.primary++;
    return result;
  }

  async read(user: string, sql: string, params: unknown[] = []) {
    const needed = this.lastWrite.get(user);
    if (needed && !(await this.replicaHas(needed))) {
      this.sent.primary++;
      return this.primary.query(sql, params);
    }
    this.sent.replica++;
    return this.replica.query(sql, params);
  }

  async replicaHas(lsn: string): Promise<boolean> {
    const { rows } = await this.replica.query("SELECT pg_last_wal_replay_lsn() >= $1::pg_lsn AS ok", [lsn]);
    return rows[0].ok;
  }
}
