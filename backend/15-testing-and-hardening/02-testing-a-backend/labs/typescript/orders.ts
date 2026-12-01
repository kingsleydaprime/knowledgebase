import type pg from "pg";

// What the order code needs from storage, so a test can hand it the real database or a fake.
export interface OrderRepo {
  addOrder(phone: string, totalKobo: number): Promise<void>;
  addCustomer(email: string): Promise<void>;
  spentBy(phone: string): Promise<number>;
}

// The real one. Two things PostgreSQL does that a fake easily doesn't: sum() of an integer column is a bigint,
// which the pg driver returns as a string (a bigint can be bigger than a JavaScript number can hold exactly),
// and a unique index on lower(email) refuses Ada@x.ng when ada@x.ng exists.
export const schema = `
  CREATE TABLE orders (id bigserial PRIMARY KEY, phone text NOT NULL, total_kobo int NOT NULL);
  CREATE TABLE customers (id bigserial PRIMARY KEY, email text NOT NULL);
  CREATE UNIQUE INDEX customers_email ON customers (lower(email));`;
export function pgRepo(db: pg.Pool | pg.PoolClient): OrderRepo {
  return {
    async addOrder(phone, total) { await db.query("INSERT INTO orders (phone, total_kobo) VALUES ($1, $2)", [phone, total]); },
    async addCustomer(email) { await db.query("INSERT INTO customers (email) VALUES ($1)", [email]); },
    async spentBy(phone) {
      const { rows } = await db.query("SELECT coalesce(sum(total_kobo), 0) AS spent FROM orders WHERE phone = $1", [phone]);
      return rows[0].spent;       // the bug: this is the string "5000", typed as a number
    },
  };
}

// A fake, the kind written in five minutes to make tests fast. It agrees with the real one on everything
// its author thought of.
export function fakeRepo(): OrderRepo {
  const orders: { phone: string; total: number }[] = [];
  const emails = new Set<string>();
  return {
    async addOrder(phone, total) { orders.push({ phone, total }); },
    async addCustomer(email) { if (emails.has(email)) throw new Error("duplicate email"); emails.add(email); },
    async spentBy(phone) { return orders.filter((o) => o.phone === phone).reduce((t, o) => t + o.total, 0); },
  };
}

// The rule under test, for a loyalty message: what a customer will have spent after their next order.
// This is the line where a string turns "5000" + 1500 into "50001500".
export async function spentAfter(repo: OrderRepo, phone: string, nextOrderKobo: number) {
  return (await repo.spentBy(phone)) + nextOrderKobo;
}
