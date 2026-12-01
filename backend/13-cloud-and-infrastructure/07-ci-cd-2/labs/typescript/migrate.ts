import type pg from "pg";

// Renaming orders.phone to orders.customer_phone. During a rolling deploy the old and new versions of the
// code run at the same time, against the same database, for minutes. Each version is how one release of
// Mama Put's code places and reads orders.
export type Version = {
  place: (db: pg.Pool, phone: string) => Promise<number>;
  phoneOf: (db: pg.Pool, id: number) => Promise<string | null>;
};
const insert = async (db: pg.Pool, sql: string, args: unknown[]) => Number((await db.query(sql, args)).rows[0].id);
const read = async (db: pg.Pool, col: string, id: number) =>
  (await db.query(`SELECT ${col} AS p FROM orders WHERE id = $1`, [id])).rows[0]?.p ?? null;

export const versions: Record<string, Version> = {
  // The release running today: only knows `phone`.
  v1: { place: (db, p) => insert(db, "INSERT INTO orders (phone) VALUES ($1) RETURNING id", [p]),
        phoneOf: (db, id) => read(db, "phone", id) },
  // Writes both columns, still reads the old one. Safe beside v1.
  v2: { place: (db, p) => insert(db, "INSERT INTO orders (phone, customer_phone) VALUES ($1, $1) RETURNING id", [p]),
        phoneOf: (db, id) => read(db, "phone", id) },
  // Writes both, reads the new one. Safe beside v2, once old rows are backfilled.
  v3: { place: (db, p) => insert(db, "INSERT INTO orders (phone, customer_phone) VALUES ($1, $1) RETURNING id", [p]),
        phoneOf: (db, id) => read(db, "customer_phone", id) },
  // Only knows the new column. Safe beside v3, once `phone` may be left empty.
  v4: { place: (db, p) => insert(db, "INSERT INTO orders (customer_phone) VALUES ($1) RETURNING id", [p]),
        phoneOf: (db, id) => read(db, "customer_phone", id) },
};

// The one-step way: rename the column, then deploy code that uses the new name.
export const renameInOneStep = "ALTER TABLE orders RENAME COLUMN phone TO customer_phone";

// Expand and contract: each migration only adds what the next release needs, or removes what no running
// release uses any more. Each runs between two rolling deploys.
export const expandContract = {
  expand: "ALTER TABLE orders ADD COLUMN customer_phone text",                           // before v2
  backfill: "UPDATE orders SET customer_phone = phone WHERE customer_phone IS NULL",       // before v3
  relax: "ALTER TABLE orders ALTER COLUMN phone DROP NOT NULL",                            // before v4
  contract: "ALTER TABLE orders DROP COLUMN phone",                                        // after v4 is everywhere
};
