import { type Order, OrderTable, newestFirst } from "./offset.ts";

export type Cursor = { createdAt: number; id: number };

// The client gets this as an opaque string and sends it back. It never builds one itself.
export function encodeCursor(o: Order): string {
  return Buffer.from(JSON.stringify({ createdAt: o.createdAt, id: o.id })).toString("base64url");
}

export function decodeCursor(s: string): Cursor | null {
  try {
    const c = JSON.parse(Buffer.from(s, "base64url").toString());
    return Number.isInteger(c.createdAt) && Number.isInteger(c.id) ? { createdAt: c.createdAt, id: c.id } : null;
  } catch {
    return null;
  }
}

// SELECT ... WHERE (created_at, id) < ($1, $2) ORDER BY created_at DESC, id DESC LIMIT $3
// An index on (created_at, id) lets the database jump straight to the cursor, then read `limit` rows.
export function pageAfter(table: OrderTable, after: Cursor | null, limit: number) {
  let start = 0;
  if (after) {
    const key: Order = { id: after.id, dish: "", createdAt: after.createdAt };
    let lo = 0;
    let hi = table.rows.length;
    while (lo < hi) { // binary search, like an index: the first row that comes after the cursor
      const mid = (lo + hi) >> 1;
      if (newestFirst(table.rows[mid], key) <= 0) lo = mid + 1;
      else hi = mid;
    }
    start = lo;
  }
  const items = table.rows.slice(start, start + limit);
  table.rowsRead += items.length;
  const more = start + limit < table.rows.length;
  return { items, nextCursor: more ? encodeCursor(items[items.length - 1]) : null };
}

// The next page's full URL, so the client just follows it.
export function nextLink(path: string, limit: number, cursor: string | null): Record<string, string> {
  return cursor ? { Link: `<${path}?limit=${limit}&after=${cursor}>; rel="next"` } : {};
}
