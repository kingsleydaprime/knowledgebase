export type Order = { id: number; dish: string; createdAt: number };

// Newest first, like the kitchen screen. Equal times are broken by id, so the order never wobbles.
export function newestFirst(a: Order, b: Order): number {
  return b.createdAt - a.createdAt || b.id - a.id;
}

// A pretend table of pending orders that counts how many rows each query makes the database read.
export class OrderTable {
  rows: Order[] = [];
  rowsRead = 0;

  insert(o: Order): void {
    this.rows.push(o);
    this.rows.sort(newestFirst);
  }

  remove(id: number): void { // the order was paid, so it leaves the pending list
    this.rows = this.rows.filter((o) => o.id !== id);
  }

  // SELECT ... ORDER BY created_at DESC, id DESC LIMIT $limit OFFSET $offset
  offsetPage(offset: number, limit: number): Order[] {
    this.rowsRead += Math.min(offset + limit, this.rows.length); // it walks past every skipped row
    return this.rows.slice(offset, offset + limit);
  }
}

// ?page=2&size=20 -> offset 20. Refuse anything silly before it reaches the database.
export function parsePage(query: URLSearchParams): { offset: number; limit: number } | { error: string } {
  const page = Number(query.get("page") ?? "1");
  const size = Number(query.get("size") ?? "20");
  if (!Number.isInteger(page) || page < 1) return { error: "page must be a whole number from 1" };
  if (!Number.isInteger(size) || size < 1 || size > 100) return { error: "size must be a whole number from 1 to 100" };
  return { offset: (page - 1) * size, limit: size };
}
