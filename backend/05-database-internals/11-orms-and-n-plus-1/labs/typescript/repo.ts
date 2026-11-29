import pg from "pg";

// A client that counts the queries it sends, so we can see what a page of the API really costs.
export class CountingDb {
  queries = 0;
  db: pg.Client;
  constructor(db: pg.Client) {
    this.db = db;
  }
  async query(sql: string, params: unknown[] = []) {
    this.queries++;
    return (await this.db.query(sql, params)).rows;
  }
}

// The shape every ORM gives you: an order object whose customer is loaded the first time you ask for it.
export class Order {
  id: number; dish: string; customerId: number; db: CountingDb;
  constructor(row: any, db: CountingDb) {
    this.id = Number(row.id); this.dish = row.dish; this.customerId = Number(row.customer_id); this.db = db;
  }
  async customer(): Promise<{ id: number; name: string }> { // lazy: one query, every time it's called
    const [row] = await this.db.query("SELECT id, name FROM customers WHERE id = $1", [this.customerId]);
    return { id: Number(row.id), name: row.name };
  }
}

// GET /orders?limit=50 the easy way: 1 query for the orders, then 1 more per order for its customer.
export async function pageLazy(db: CountingDb, limit: number) {
  const rows = await db.query("SELECT id, dish, customer_id FROM orders ORDER BY id LIMIT $1", [limit]);
  const out = [];
  for (const r of rows) {
    const o = new Order(r, db);
    out.push({ id: o.id, dish: o.dish, customer: (await o.customer()).name });
  }
  return out;
}

// Fix 1: one query with a JOIN.
export async function pageJoined(db: CountingDb, limit: number) {
  const rows = await db.query(
    `SELECT o.id, o.dish, c.name FROM orders o JOIN customers c ON c.id = o.customer_id ORDER BY o.id LIMIT $1`, [limit]);
  return rows.map((r: any) => ({ id: Number(r.id), dish: r.dish, customer: r.name }));
}

// Fix 2: two queries. The orders, then every customer they need at once. This is what ORMs do when you
// ask them to load the relation up front (Prisma `include`, Django `prefetch_related`).
export async function pageBatched(db: CountingDb, limit: number) {
  const rows = await db.query("SELECT id, dish, customer_id FROM orders ORDER BY id LIMIT $1", [limit]);
  const ids = [...new Set(rows.map((r: any) => r.customer_id))];
  const people = await db.query("SELECT id, name FROM customers WHERE id = ANY($1)", [ids]);
  const name = new Map(people.map((p: any) => [p.id, p.name]));
  return rows.map((r: any) => ({ id: Number(r.id), dish: r.dish, customer: name.get(r.customer_id) }));
}
