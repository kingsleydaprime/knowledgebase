---
id: c3968109-baaf-4d1a-8780-ab1ee1d52eb9
---

# Pagination 2: Cursors That Hold Their Place

**Cursor pagination asks for "the items after the last one I saw" instead of "skip N items", so pages stay correct while the list changes and stay fast at any depth.**

## What cursor pagination is
<!-- bite: 3ccad872-09f7-4c11-9cc3-2cf6a09b418e -->

[[backend/03-api-engineering/04-pagination-1/index|Pagination 1]] ended on one idea: an offset is a position, and positions move. A cursor isn't a position. It's the last item the client saw, or rather that item's sort key: "newest first, and I've seen down to the order made at minute 480 with id 8".

The next page is everything that sorts after that key. New orders at the top don't change what comes after order 8. Orders leaving don't either, not even order 8 itself. And a database with the right index can jump straight to that key, so page 1,000 costs the same as page 1.

This is also called **keyset pagination**, because the cursor is a set of key values.

## Before you start
<!-- bite: ee6f9ebd-50ab-45e2-97df-c96341c526cb -->

You should have finished [[backend/03-api-engineering/04-pagination-1/index|Pagination 1]]: you have `api/offset.ts` and you've watched offset pages repeat and skip orders.

After this lesson you will be able to:

1. Write the "after this cursor" query with a row comparison, and the index it needs.
2. Make an opaque cursor and refuse a broken one.
3. Return the next page as a cursor and a `Link` header.
4. Choose between page numbers and cursors for a given screen.

## Where we stopped
<!-- bite: 5d06ee49-e27a-4c7e-b0ef-878bad27549a -->

`GET /v2/orders?page=2&size=3` works, but it repeats and skips orders while the kitchen is busy, and gets slower the deeper you go. Today we add `api/cursor.ts` and switch the orders list to cursors.

## Think of it like this
<!-- bite: 0f12300a-760f-4274-ac61-37266d7024f6 -->

You're reading a long book and someone keeps adding pages at the front. If you remember "I was on page 47", you'll reread or miss things. If you put a bookmark in, you go back to exactly where you were, whatever happened to the pages in front.

**Where the picture stops working.** A bookmark is a thing sitting in the book: if someone tears out the page it's in, the bookmark falls out. A cursor is a *description* of where you were ("just after order 8, made at minute 480"). Even if order 8 is gone, the database can still find the first order that comes after it.

## Terms used in cursor pagination
<!-- bite: e227a606-3e1f-4d5d-a350-9450a1651187 -->

1. **Cursor**: This is a short string that tells the server where the last page ended. The client gets it with one page and sends it back for the next.
2. **Keyset pagination**: This is paging by the values of the sort key ("after `created_at` 480, `id` 8") instead of by a count of rows to skip.
3. **Sort key**: This is the columns the list is sorted by, here `created_at` and `id`.
4. **Opaque**: This means the client treats the cursor as a meaningless string. It never reads it or builds one, so the server can change what's inside.
5. **Composite index**: This is a database index on more than one column, such as `(created_at, id)`, kept in that sort order.
6. **`Link` header**: This is an HTTP header that carries links to related URLs, here the next page with `rel="next"`.

## The query: everything after the cursor
<!-- bite: 6d5158f0-b27b-4b47-8dc9-b595f3905880 -->

Page 1 ended at order 8, made at minute 480. Page 2 is:

```sql
SELECT * FROM orders WHERE status = 'pending'
  AND (created_at, id) < (480, 8)
ORDER BY created_at DESC, id DESC
LIMIT 3;
```

`(created_at, id) < (480, 8)` compares the pair the way you compare words in a dictionary: first by time, and only when the times are equal, by id. So it means "older than minute 480, or made at minute 480 with a smaller id". That's exactly "comes after order 8" in newest-first order, ties included. This is why the tie-breaker from Pagination 1 matters even more here: without `id` in the key, two orders made in the same minute as order 8 would both be skipped or both be repeated.

## Why the cursor holds its place
<!-- bite: 5aa06612-b02e-46b2-9bc1-74a4a5c0f6c6 -->

The query never mentions a position, only order 8's key. So whatever happens at the top of the list, page 2 starts in the same place:

![A cursor remembers the last order seen, not a position: after 11 arrives and 9 and 8 are paid, page 2 still starts at 7](../../images/ba-cursor-holds.svg)

## The index that makes it fast
<!-- bite: 2fd97dba-ff9e-4d66-8554-399cc8c8761e -->

```sql
CREATE INDEX orders_pending_newest ON orders (created_at DESC, id DESC) WHERE status = 'pending';
```

An index keeps rows sorted by its columns, in a tree. To find "the first row after (480, 8)" the database goes down the tree, a few steps, like looking up a word in a dictionary, then reads the next 3 rows in order. It never counts past the rows before the cursor.

![Rows the database reads for one page of 20: offset reads every row it skips (20, 2,000, 20,000); a cursor reads 20 at any depth](../../images/ba-rows-read.svg)

Without the index, the database sorts the whole table for every page, and the cursor buys you correctness but not speed. Check with `EXPLAIN` that the query uses it; [[databases/17-the-query-pipeline-1|The Query Pipeline]] shows how to read the plan.

## Making the cursor
<!-- bite: e9df4db7-c5c8-4d63-aedf-b2eee48b3d7d -->

The cursor holds only the sort key of the last item, encoded so it's a short, URL-safe string:

![Making a cursor: take the last order's sort key (createdAt and id), encode it as base64url, and the client sends it back as ?after=](../../images/ba-cursor-anatomy.svg)

**Opaque is not secret.** Anyone can decode base64url and see `{"createdAt":480,"id":8}`. That's fine: it's only telling them where the page ended. Encoding it is a message to client developers, "don't build these yourself", so you can change what's inside later (add a field, change the sort) without breaking them. If a tampered cursor could do harm, sign it with an HMAC and refuse any cursor whose signature doesn't match.

## Step 1: cursor pages
<!-- bite: 95c2eba9-a1f9-44f9-9627-5ec630a1d6a7 -->

In `api/`, create `cursor.ts`. It uses the `OrderTable` and `newestFirst` from `offset.ts`, and finds the cursor's place with a binary search, the way an index would:

```ts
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
```

## Step 1: what each piece does
<!-- bite: 73132464-2a9b-4a3a-9197-cd3d35a16d7d -->

1. **`encodeCursor`** keeps only the sort key of an order, never the whole order, and turns it into base64url.
2. **`decodeCursor`** checks that what comes back is two whole numbers. A broken or made-up cursor gives `null`, which becomes a 400 problem, never an exception.
3. **`pageAfter`** with no cursor is page 1. With a cursor, the binary search finds the first row that sorts after the cursor's key, using the same `newestFirst` as the table. It finds that place even if the cursor's own order has left the list. Then it reads `limit` rows, and only those are counted.
4. **`nextCursor`** is the key of the last item on this page, or `null` on the last page, so the client knows to stop.
5. **`nextLink`** builds a `Link` header with the next page's URL, so a client can follow it without knowing how cursors work.

## Step 2: switch the orders list to cursors
<!-- bite: 9d970b85-763a-4caf-a99d-62e1e5f191e0 -->

In `orders.ts`, `GET /v2/orders` now reads `limit` and `after`:

```ts
const q = new URL(req.url ?? "/", "http://x").searchParams;
const limit = Number(q.get("limit") ?? "20");
if (!Number.isInteger(limit) || limit < 1 || limit > 100) return sendProblem(res, problems.badPage("limit must be 1 to 100"));
const after = q.has("after") ? decodeCursor(q.get("after")!) : null;
if (q.has("after") && !after) return sendProblem(res, problems.badPage("after is not a cursor we gave you"));
const page = pageAfter(table, after, limit);
res.writeHead(200, { "Content-Type": "application/json", ...nextLink("/v2/orders", limit, page.nextCursor) })
  .end(JSON.stringify({ items: page.items.map(toV2), nextCursor: page.nextCursor }));
```

The cursor goes in the body (`nextCursor`) and in the header (`Link`). Phone apps tend to read the body; generic HTTP tools and some client libraries follow `Link`.

**Done when** `?limit=3` returns three orders and a `nextCursor`, `?after=junk` returns a 400 problem, and the last page's `nextCursor` is `null`.

## Step 3: predict, then walk the pages
<!-- bite: 22992a98-03d9-4e77-8f60-157ddd7fb568 -->

Start the server with orders 1 to 10, then:

```bash
curl -s 'localhost:8080/v2/orders?limit=3'
```

Copy the `nextCursor`. Now pay order 9 and order 8 (`PATCH` them to `"paid"`, so they leave the pending list), and create a new order. Before you ask for page 2 with `&after=<the cursor>`, write down the ids you expect.

<details><summary>What you should see</summary>

Page 1 is 10, 9, 8, and the cursor is `eyJjcmVhdGVkQXQiOjQ4MCwiaWQiOjh9` if order 8 was made at minute 480 (`{"createdAt":480,"id":8}`; yours depends on your times). Page 2 is 7, 6, 5. The new order isn't there (it's newer than page 1, so it'll be on page 1 next time the screen starts from the top), and 9 and 8 leaving changed nothing, though 8 was the cursor's own order.

</details>

Keep following `nextCursor` until it's `null`.

**Done when** you've walked every page, every order you didn't pay appeared exactly once, and you can say why the new order didn't.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py pagination-2/typescript` runs the tests and checks this page still shows the same code. The tests include two orders made in the same minute, walked one page at a time, to check the tie-breaker.

## What cursors can't do
<!-- bite: 7a9fa4f3-14d4-4833-881b-5bafb46303cb -->

A cursor only knows "after here". So, with cursors alone:

1. **No "jump to page 7"**, and no "page 3 of 40". There are no page numbers.
2. **Going back** needs its own cursor: "before the first item on this page" with the comparison and sort turned round (`>` and `ASC`), then the page reversed. Most feeds only go forward.
3. **The sort is fixed into the cursor.** If the client changes the sort (cheapest first), the old cursor means nothing. Start again from page 1, and put the sort in the cursor so the server can refuse a mismatch.
4. **New items at the top aren't on later pages.** That's correct for "keep scrolling", but the screen needs to reload page 1, or be told about new orders (the [[backend/02-networking-and-protocols/10-real-time-1/index|real-time lessons]] push them).

## Choosing between them
<!-- bite: d51c78db-c612-4eb5-915a-7cf29d31de68 -->

1. **Live lists that grow at the top**, such as the kitchen's pending orders, a feed, notifications: **cursors**.
2. **Anything a program walks to the end**, such as a partner's sync or an export: **cursors**, because deep pages stay fast.
3. **Admin tables with page numbers** over data that doesn't change much: **page numbers** are fine.
4. **Public APIs:** start with cursors. Moving from page numbers to cursors later is a breaking change; the other way round is rarely needed.

## Check your understanding
<!-- bite: 62b0cf8c-4d85-4450-bece-ea0dd149c723 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5a8e2c47" -->
   The client's cursor says the last order it saw was made at minute 300 with id 12. Which order comes first on the next page, newest first?

   - [ ] minute 300, id 15
   - [x] minute 300, id 5
   - [ ] minute 310, id 2
   - [ ] minute 300, id 12

   <details><summary>Answer</summary>

   Minute 300, id 5. Pages hold everything with `(created_at, id) < (300, 12)`: same minute with a smaller id comes right after, before anything older. Id 15 at minute 300 and anything at minute 310 sort before the cursor; id 12 is the cursor itself.

   </details>

2. <!-- q: mcq id="c3d71f90" -->
   Page 1 ended at order 8. Before the client asks for page 2, order 8 is paid and leaves the list. What does page 2 start with?

   - [ ] an error, because the cursor's order is gone
   - [ ] order 8
   - [x] the first order that sorts after order 8's time and id
   - [ ] page 1 again

   <details><summary>Answer</summary>

   The first order after order 8's key. The cursor stores the values (time and id), not a pointer to the row, so the query `(created_at, id) < (480, 8)` works whether or not order 8 is still there.

   </details>

3. <!-- q: exact id="0e6b93d4" answer="20" -->
   With an index on `(created_at, id)`, how many rows does the database read to serve page 1,000 of 20 with a cursor?

   <details><summary>Answer</summary>

   20, plus a few index steps to find the cursor's place: the same as page 1. With `OFFSET` it would be 20,000.

   </details>

4. <!-- q: gap id="7f4a2b18" answers="opaque;Link" -->
   The client should treat the cursor as ___, never reading or building one, and the server can also send the next page's URL in a ___ header with `rel="next"`.

   <details><summary>Answer</summary>

   Opaque, and the `Link` header.

   </details>

5. <!-- q: open id="e2c58d61" -->
   Your cursor is base64url of `{"createdAt":480,"id":8}`. A security review says "users can decode this". Is that a problem? When would you sign it?

   <details><summary>Answer</summary>

   Usually not: it only says where a page ended, and the user could see those orders anyway. Encoding is about stopping clients from depending on what's inside, not about secrecy. Sign it (HMAC) when the cursor holds something a user mustn't change, such as a filter that limits them to their own branch's orders; then refuse any cursor whose signature doesn't match. Better still, apply that kind of filter from the user's login, never from the cursor.

   </details>

## Before moving on
<!-- bite: 4625ad20-eac0-4c02-ae28-fcd82a7824c4 -->

The orders list is now correct and fast. But one client can still ask for it a thousand times a second, by accident (a retry loop) or on purpose, and slow Mama Put down for everyone. [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting 1]] decides how many requests each client gets, and what to answer when they've used them up.

## Related
<!-- bite: c581010e-03da-4292-acc6-5ad1b9b7d168 -->

- [[backend/frameworks/express/03-designing-the-api-properly/018-listing-2|Express: listing]] · [[backend/frameworks/net-http/03-designing-the-api-properly/019-listing-3|net/http: listing]]: cursor pagination and its index on the full Mama Put API.
- [[databases/12-b-trees-and-indexes-1/index|B-trees and indexes]]: why an index lets the database jump to the cursor.
- [[backend/02-networking-and-protocols/10-real-time-1/index|Real-time 1]]: telling a screen about new orders instead of making it reload page 1.

## About this lesson
<!-- bite: 60d928be-6bf7-4487-bce0-b9cb5e19d679 -->

- **Level:** intermediate. Part 2 of 2 on pagination, in backend section 03.
- **Checked:** the lab shows page 2 unchanged after a new order and after the cursor's own order leaves, walks every page with a tie in the sort key and sees every order exactly once, reads 20 rows for page 1,000 of 20 in a table of 100,000, round-trips the cursor `eyJjcmVhdGVkQXQiOjQ4MCwiaWQiOjh9`, and refuses a junk cursor; `scripts/diagrams/backend_api.py` asserts the same pages, row counts and cursor string for the pictures. The binary search stands in for the index lookup; the lab doesn't run Postgres.
