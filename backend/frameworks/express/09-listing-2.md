---
id: 784eb19f-ebba-435d-b21d-ae7cacff706a
---

# Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen

The menu pages nicely with page numbers. But the kitchen's list of pending orders changes every minute. So what happens to "page 2" when the list moves under it, and what should the kitchen use instead?

## Before you start
<!-- bite: 4737df5f-92b2-4273-8dd7-9c84ef4f2f2a -->

You should have the menu's filters, sorting and offset pages from [[backend/frameworks/express/09-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1]].

After this lesson you will be able to:

1. Say exactly when offset pagination skips or repeats items.
2. Page through a busy, changing list with cursor pagination.
3. Add the indexes that keep both kinds of list fast, and match the cursor's precision to the column's.

## What cursor pagination is
<!-- bite: 5e830104-8835-449c-9de9-66df2b3b231e -->

Cursor pagination pages a list by **bookmark** instead of by page number: each page comes with a cursor that says "the last item you saw", and the next request asks for the items after it.

This is part 2 of 2. We break offset pagination on purpose, build cursors for the kitchen's orders, and add the indexes that make them fast.

## Where we stopped
<!-- bite: e594605d-af7a-4a5c-911f-fefd5916ce49 -->

Part 1 gave the menu page numbers, and the menu rarely changes, so they work. The kitchen screen is different: it shows pending orders, oldest first, 20 at a time, while new orders arrive and old ones are marked ready.

## Terms used in this lesson
<!-- bite: 96350dc1-8cce-4b8e-b25d-bfd07982f6c8 -->

1. **Cursor pagination**: This is also called **keyset pagination**. Instead of a page number, each page comes with a **cursor**, a bookmark that says "the last item you saw". The next request says "items after this bookmark".

## Step 1: where offset pagination breaks
<!-- bite: 65143391-f153-49ba-8312-7d35919f3892 -->

Now the kitchen screen. Try it with offset pagination in your head first.

The cook opens page 1 of pending orders, oldest first: orders 1–20. While she's cooking, order 7 is marked ready, so it's no longer pending. She taps "next": page 2 is "skip 20, take 20". But everything after order 7 moved up one place. Order 21 is now the 20th pending order, so it sits on page 1, which she's already seen. **Order 21 is skipped.** Nobody cooks it. A customer waits forever.

Turn it around: new orders keep arriving, and a list sorted newest first shifts *down*, so the same order appears on two pages. Either way, page numbers on a changing list lie.

There's a second, slower problem. `OFFSET 50000` makes Postgres read and throw away 50,000 rows to give you 20. The deeper you page, the slower it gets.

## Seeing the skipped order
<!-- bite: 392299df-1231-430c-8dc1-6f88c0d0f758 -->

Here is the kitchen's list from the step above, worked through: 45 pending orders, 20 per page.

![On a changing list offset skips: the cook sees pending orders 1 to 20, order 7 is marked ready, page 2 (skip 20) starts at order 22 so order 21 is never cooked, while a cursor saying after order 20 starts at 21](../../images/ex-offset-vs-cursor.svg)

## Step 2: cursor pagination for orders
<!-- bite: d2e8b9bc-aee0-417d-9f33-e28f26462bc3 -->

The fix: instead of "skip 20", say "after the last one I saw".

The kitchen sorts by `created_at`, oldest first, with `id` as the tie-breaker. The bookmark is the `created_at` and `id` of the last order on the page. The next page is "orders that come after that pair":

```sql
SELECT * FROM orders
 WHERE status = $1
   AND (created_at, id) > ($2, $3)
 ORDER BY created_at ASC, id ASC
 LIMIT $4
```

`(created_at, id) > ($2, $3)` compares the pair, like comparing dates first, then the id when dates are equal. No skipping, no counting. Orders marked ready behind the bookmark don't move it. New orders arrive *after* it, so they'll show up when the cook gets there. And it's just as fast on page 5,000 as on page 1, with the right index.

The client shouldn't have to care what's inside the bookmark, so we pack it into one opaque piece of text. `src/shared/cursor.ts`:

```ts
import { z } from "zod";
import { AppError } from "./errors.ts";

const CursorSchema = z.object({ t: z.iso.datetime(), id: z.string().regex(/^\d+$/) });
export type Cursor = z.infer<typeof CursorSchema>;

export function encodeCursor(cursor: Cursor) {
  return Buffer.from(JSON.stringify(cursor)).toString("base64url");
}

export function decodeCursor(text: string): Cursor {
  try {
    return CursorSchema.parse(JSON.parse(Buffer.from(text, "base64url").toString("utf8")));
  } catch {
    throw new AppError("invalid", "bad-cursor", "The cursor is not valid. Start again from the first page.");
  }
}
```

A cursor is the JSON `{"t":"2026-11-21T12:00:00.000Z","id":"482"}` in **base64url**, a way of writing any data as letters, digits, `-` and `_` so it's safe in a URL. It isn't secret (anyone can decode it), but it's *opaque*: clients just pass it back. And because it's decoded with zod, a tampered cursor is a clean 400.

The orders query schema:

```ts
// src/orders/orders.schemas.ts
export const ListOrdersQuerySchema = z.object({
  status: z.enum(["pending", "ready", "collected"]).optional(),
  limit: z.coerce.number().int().min(1).max(100).default(20),
  cursor: z.string().max(200).optional(),
});
```

The repository method, in `orders.pg-repository.ts`:

```ts
async listOldestFirst({ status, limit, after }) {
  const where: string[] = [];
  const values: unknown[] = [];
  const add = (value: unknown) => {
    values.push(value);
    return `$${values.length}`;
  };

  if (status) where.push(`status = ${add(status)}`);
  if (after) where.push(`(created_at, id) > (${add(after.t)}, ${add(after.id)})`);

  const { rows } = await pool.query<OrderRow>(
    `SELECT * FROM orders
      ${where.length ? `WHERE ${where.join(" AND ")}` : ""}
      ORDER BY created_at ASC, id ASC
      LIMIT ${add(limit + 1)}`,
    values,
  );

  const hasMore = rows.length > limit;
  const items = rows.slice(0, limit).map(toOrder);
  const last = items.at(-1);
  return { items, next: hasMore && last ? { t: last.createdAt, id: last.id } : null };
},
```

The trick in that last part: we ask for **one more** than the limit. If 21 rows come back for a limit of 20, we know there's another page without a second count query, we send back 20, and the 20th becomes the next bookmark. If 20 or fewer come back, this was the last page and `next` is `null`.

The route:

```ts
router.get("/", kitchenOnly, async (req, res) => {
  const query = validate(ListOrdersQuerySchema, req.query, "query");
  const page = await ordersService.listOldestFirst({
    status: query.status,
    limit: query.limit,
    after: query.cursor ? decodeCursor(query.cursor) : undefined,
  });
  res.json({
    data: page.items,
    meta: { limit: query.limit, nextCursor: page.next ? encodeCursor(page.next) : null },
  });
});
```

```bash
curl -s -H "X-Staff-Key: jollof123" "http://localhost:3000/orders?status=pending&limit=2"
# { "data": [ ...2 orders... ], "meta": { "limit": 2, "nextCursor": "eyJ0IjoiMjAy..." } }

curl -s -H "X-Staff-Key: jollof123" "http://localhost:3000/orders?status=pending&limit=2&cursor=eyJ0IjoiMjAy..."
```

There's no `total` and no "jump to page 9". That's the trade: cursors give you correct, fast "next, next, next", which is exactly what a kitchen screen or an infinite-scroll feed needs. Offset gives you "page 9 of 12", which suits a menu that rarely changes.

## Step 3: indexes, so it stays fast
<!-- bite: 0de72b61-64ae-40e4-95a6-4e0118881824 -->

A filter or sort with no index makes Postgres read the whole table. At 50 rows you won't notice. At 500,000 you will. `migrations/004_listing_indexes.sql`:

```sql
-- Store order times to the millisecond, so a cursor can hold them exactly (see below).
ALTER TABLE orders ALTER COLUMN created_at TYPE timestamptz(3);

CREATE INDEX orders_status_created_id_idx ON orders (status, created_at, id);
CREATE INDEX dishes_price_idx ON dishes (price_naira);
```

Why that `ALTER`? Here's a bug that would have bitten us. Postgres stores times to the **microsecond** (`12:00:00.123456`). A JavaScript `Date`, and so `toISOString()`, only keeps **milliseconds** (`12:00:00.123`). The bookmark would hold a time slightly *earlier* than the real row, so `(created_at, id) > (bookmark)` would be true for the last order of the page itself, and every page would start by repeating it. `timestamptz(3)` tells Postgres to keep only milliseconds, so the database and the cursor hold exactly the same value. A bookmark must be exact, or it isn't a bookmark.

The orders index matches the kitchen's query exactly: filter by `status`, then walk in `created_at, id` order from the bookmark. Postgres can jump straight to the bookmark and read the next 21 entries. [[databases/index|Databases]] explains how indexes work inside.

(The `ILIKE '%egusi%'` search can't use an ordinary index, because the match can start anywhere in the name. For a menu of 50 dishes that's fine. For a big catalogue you'd add Postgres's `pg_trgm` extension and a trigram index, or use full-text search. That's the moment to look it up, not before.)

## The TypeScript in this lesson
<!-- bite: dcf8e929-c519-4587-870a-545e1cdaa93c -->

1. **`Buffer.from(...).toString("base64url")`**: `Buffer` is Node's type for raw bytes. Here: turn text into bytes, then the bytes into URL-safe base64.
2. **`catch { ... }` with no `(err)`**: When you don't need the error itself, you can leave the brackets out.
3. **`items.at(-1)`**: The last item of an array (`-1` counts from the end). It's `undefined` if the array is empty, which is why we check `last` before using it.

## Your project so far
<!-- bite: 7be5812b-2966-4860-b6ae-77d8517a142e -->

```text
mama-put-api/
├── .env  ·  .env.example  ·  .gitignore  ·  package.json  ·  tsconfig.json
├── migrations/
│   ├── 001_create_dishes.sql
│   ├── 002_create_orders.sql
│   ├── 003_add_dish_description.sql   ← from lesson 08's practice
│   └── 004_listing_indexes.sql        ← NEW: millisecond order times, and indexes for the kitchen list and price filter
└── src/
    ├── server.ts  ·  app.ts
    ├── db/        pool.ts · transaction.ts · migrate.ts · seed.ts
    ├── menu/
    │   ├── menu.schemas.ts            ← ListMenuQuerySchema: page, limit, filters, q, sort, fields
    │   ├── menu.types.ts              ← MenuListOptions, Page<T>; list() takes options
    │   ├── menu.repository.ts         ← in-memory list() does the same filtering in plain code
    │   ├── menu.pg-repository.ts      ← list(): safe WHERE, ORDER BY with a tie-breaker, LIMIT/OFFSET, total
    │   ├── menu.service.ts
    │   └── menu.routes.ts             ← GET / returns { data, meta: { page, limit, total, totalPages } }
    ├── orders/
    │   ├── orders.schemas.ts          ← ListOrdersQuerySchema: status, limit, cursor
    │   ├── orders.types.ts            ← listOldestFirst() on OrdersRepository
    │   ├── orders.repository.ts
    │   ├── orders.pg-repository.ts    ← listOldestFirst(): keyset query, limit + 1
    │   ├── orders.service.ts
    │   ├── orders.service.test.ts
    │   └── orders.routes.ts           ← GET / (kitchen only) returns { data, meta: { nextCursor } }
    └── shared/
        ├── cursor.ts                  ← NEW: encodeCursor, decodeCursor
        ├── pick.ts                    ← NEW: field selection
        └── errors.ts · request-id.ts · validate.ts · log-requests.ts
            kitchen-only.ts · not-found.ts · error-handler.ts
```

(From here on, folders that didn't change are shown on one line.)

## Common mistakes
<!-- bite: c72bf1aa-7765-45a2-8b3a-799fdccf48cc -->

1. **Offset pagination on a list that changes all the time.** Items get skipped or repeated. Use a cursor.
2. **Cursors that leak or can be forged into something harmful.** Decode and validate them like any other input.
3. **A cursor less precise than the column.** Microseconds in the database, milliseconds in the cursor, and every page repeats its last item. Make them match.
4. **Filters with no index.** Fast on your laptop, slow in production. Add the index with the filter.

## Check your understanding
<!-- bite: 637dfcd0-d651-477c-812c-4e7b6450b409 -->

Try each one before you open the answer.

1. <!-- q: open id="d2e54b06" -->
   Why does the kitchen use a cursor while the menu uses page numbers?

   <details><summary>Answer</summary>

   Orders change all the time (new ones arrive, old ones are marked ready), so page numbers would skip or repeat orders. A cursor marks a real position in the list. The menu rarely changes, and customers like "page 2 of 3".

   </details>

2. <!-- q: mcq id="75a3d95e" -->
   Why does `listOldestFirst` fetch `limit + 1` rows?

   - [x] To know whether there's a next page without running a count
   - [ ] To make up for a row Postgres might lose
   - [ ] So the first row can be the cursor
   - [ ] Because LIMIT starts counting at zero

   <details><summary>Answer</summary>

   If the extra row exists, there's another page; we drop it and use the last kept order as the bookmark. No count query needed.

   </details>

3. <!-- q: exact id="07816b11" answer="22" -->
   The kitchen has pending orders 1 to 45, oldest first, 20 per page. The cook loads page 1 (orders 1-20). Then order 7 is marked ready. With offset pagination (skip 20, take 20), which order is first on page 2?

   <details><summary>Answer</summary>

   Order 22. With order 7 gone, order 21 moved up into the first twenty, which the cook has already seen, so it's skipped.

   </details>

4. <!-- q: exact id="acb494d3" answer="21" -->
   Same kitchen, but with a cursor: page 2 asks for orders after order 20. Which order comes first?

   <details><summary>Answer</summary>

   Order 21. The bookmark is a real position, so removing order 7 behind it changes nothing.

   </details>

5. <!-- q: mcq id="c49686ff" -->
   Postgres stores `created_at` to the microsecond, and the cursor holds a JavaScript time to the millisecond. What goes wrong?

   - [x] Every page starts by repeating the last order of the page before
   - [ ] Every page skips one order
   - [ ] The cursor fails to decode
   - [ ] Nothing; a millisecond is close enough

   <details><summary>Answer</summary>

   The bookmark is slightly earlier than the real row, so `(created_at, id) > bookmark` is true for the last order of the page itself. That's why the migration makes the column `timestamptz(3)`.

   </details>

## Practice
<!-- bite: 58476ac4-0cd7-4634-be1b-524557176f3d -->

1. Give `GET /orders` a `sort` parameter that allows only `createdAt` and `-createdAt` (newest first for the "recent orders" screen). With `-createdAt`, the cursor condition must flip to `<`. Make both directions work.
2. Add `fields` to `GET /orders`, using the same `fieldList` helper.

**Done when** paging through pending orders newest first, while marking some of them ready in another terminal, never skips or repeats an order; and `fields=id,status` works on orders.

## Before moving on
<!-- bite: 9527aa98-5a0e-4b37-bf29-b7dee9059265 -->

Mama Put's lists are now fast, safe and predictable: pages for the menu, bookmarks for the kitchen, and filters, search, sorting and field selection that the client controls but can never turn into SQL.

Now Mama has a new problem, and it's a happy one. Paystack works in **kobo**, not naira, and the phone app team wants prices as `{ amount, currency }` so they can show "₦1,500.00" properly. That changes the shape of every dish in every response. But last month's app, still on thousands of customers' phones, expects `priceNaira`. Change it, and their app breaks. Don't change it, and the new app can't move forward. That's what API versioning is for.

**Next:** [[backend/frameworks/express/10-versioning-1|Versioning 1]]. What counts as a breaking change, the ways to say which version you want, and one service shown two ways.

## Related
<!-- bite: 42c417b5-1cfe-4ab3-9b90-9f514eb45eb4 -->

- [[backend/frameworks/express/09-listing-1|Previous: Pagination, Filtering, Searching, Sorting and Field Selection 1]]
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — designing resources and their query parameters
- [[databases/index|Databases]] — indexes, and why keyset pagination is fast

## About this lesson
<!-- bite: ef01c309-0a6a-4b8b-a8ad-53169ca30449 -->

**Level:** Intermediate. Lesson 09, part 2 of 2 on listing, in [[backend/frameworks/express/index|Express]]. Covers where offset pagination breaks, keyset (cursor) pagination with opaque cursors and `limit + 1`, matching the cursor's precision to the column, and indexes for the kitchen list. Split from the single "Pagination, Filtering, Searching, Sorting and Field Selection" lesson on 2026-12-09.
