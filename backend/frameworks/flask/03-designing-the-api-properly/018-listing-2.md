---
id: 48573cb9-b62e-4796-9e66-a789b531975e
---

# Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen

**Cursor pagination pages a list by bookmark instead of by page number: each page comes with a cursor that says "the last item you saw", and the next request asks for the items after it.**

## Before you start
<!-- bite: 0be79ff7-22b2-4395-b121-55a072011f60 -->

You should have the menu's filters, sorting and offset pages from [[backend/frameworks/flask/03-designing-the-api-properly/017-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1]].

After this lesson you will be able to:

1. Say exactly when offset pagination skips or repeats items.
2. Page through a busy, changing list with cursor pagination.
3. Add the indexes that keep both kinds of list fast, and match the cursor's precision to the column's.

## What cursor pagination is
<!-- bite: 6486459c-d994-4ee6-8df9-a6969acac4b8 -->

The menu pages nicely with page numbers. But the kitchen's list of pending orders changes every minute. So what happens to "page 2" when the list moves under it, and what should the kitchen use instead?

This is part 2 of 2. We break offset pagination on purpose, build cursors for the kitchen's orders, and add the indexes that make them fast.

## Where we stopped
<!-- bite: 968a5a88-9f58-495e-8887-18bb9a6d4f73 -->

Part 1 gave the menu page numbers, and the menu rarely changes, so they work. The kitchen screen is different: it shows pending orders, oldest first, 20 at a time, while new orders arrive and old ones are marked ready.

## Terms used in this lesson
<!-- bite: 59919cd1-dd39-402c-b653-e581cc61089f -->

1. **Cursor pagination**: This is also called **keyset pagination**. Instead of a page number, each page comes with a **cursor**, a bookmark that says "the last item you saw". The next request says "items after this bookmark".
2. **Opaque cursor**: This is a bookmark packed into one piece of text the client treats as unreadable — base64url here — and simply passes back. It is not secret (anyone can decode it), but it is validated like any other input before use.

## Step 1: where offset pagination breaks
<!-- bite: 2206950c-8a04-417e-a351-45c1cae0a09a -->

Now the kitchen screen. Try it with offset pagination in your head first.

The cook opens page 1 of pending orders, oldest first: orders 1–20. While she's cooking, order 7 is marked ready, so it's no longer pending. She taps "next": page 2 is "skip 20, take 20". But everything after order 7 moved up one place. Order 21 is now the 20th pending order, so it sits on page 1, which she's already seen. **Order 21 is skipped.** Nobody cooks it. A customer waits forever.

Turn it around: new orders keep arriving, and a list sorted newest first shifts *down*, so the same order appears on two pages. Either way, page numbers on a changing list lie.

There's a second, slower problem. `OFFSET 50000` makes Postgres read and throw away 50,000 rows to give you 20. The deeper you page, the slower it gets.

## Seeing the skipped order
<!-- bite: 4f2cea96-a24c-4e90-8ddc-f89a2fa12b2b -->

Here is the kitchen's list from the step above, worked through: 45 pending orders, 20 per page.

![On a changing list offset skips: the cook sees pending orders 1 to 20, order 7 is marked ready, page 2 (skip 20) starts at order 22 so order 21 is never cooked, while a cursor saying after order 20 starts at order 21](../../../images/fl-cursor-skip.svg)

## Step 2: cursor pagination for orders
<!-- bite: fdca543a-3bc1-41a3-a2ea-ccd4ba38f56b -->

The fix: instead of "skip 20", say "after the last one I saw".

The kitchen sorts by `created_at`, oldest first, with `id` as the tie-breaker. The bookmark is the `created_at` and `id` of the last order on the page. The next page is "orders that come after that pair":

```sql
SELECT id, dish_id, quantity, total_naira, status, created_at FROM orders
 WHERE status = %s
   AND (created_at, id) > (%s, %s)
 ORDER BY created_at ASC, id ASC
 LIMIT %s
```

`(created_at, id) > (%s, %s)` compares the pair, like comparing dates first, then the id when dates are equal. No skipping, no counting. Orders marked ready behind the bookmark don't move it. New orders arrive *after* it, so they'll show up when the cook gets there. And it's just as fast on page 5,000 as on page 1, with the right index.

The client shouldn't have to care what's inside the bookmark, so we pack it into one opaque piece of text. `app/shared/cursor.py`:

```python
import base64
import json

from pydantic import BaseModel, ValidationError

from app.shared.errors import AppError


class Cursor(BaseModel):
    t: str  # created_at as ISO text — see the precision note below
    id: int


def encode_cursor(cursor: Cursor) -> str:
    raw = json.dumps(cursor.model_dump()).encode()
    return base64.urlsafe_b64encode(raw).decode()


def decode_cursor(text: str) -> Cursor:
    try:
        data = json.loads(base64.urlsafe_b64decode(text.encode()))
        return Cursor.model_validate(data)
    except Exception:
        raise AppError(
            "invalid",
            "bad-cursor",
            "The cursor is not valid. Start again from the first page.",
        ) from None
```

A cursor is the JSON `{"t": "2026-11-21T12:00:00.123456+00:00", "id": 482}` in **base64url**, a way of writing any data as letters, digits, `-` and `_` so it's safe in a URL. It isn't secret (anyone can decode it), but it's *opaque*: clients just pass it back. And because it's decoded through a pydantic model, a tampered cursor is a clean 400 `bad-cursor` problem, raised as an `AppError` the handler already knows how to shape.

The orders query schema (the door model from Input Validation 1, doing its job again):

```python
# app/orders/schemas.py
class ListOrdersQuery(BaseModel):
    model_config = ConfigDict(extra="ignore")

    status: Literal["pending", "ready", "collected"] | None = None
    limit: int = Field(default=20, ge=1, le=100)
    cursor: str | None = Field(default=None, max_length=200)
```

The repository method, in `app/orders/pg_repository.py`:

```python
    def list_oldest_first(self, status, limit, after):
        where_parts = []
        params = []
        if status is not None:
            where_parts.append("status = %s")
            params.append(status)
        if after is not None:
            where_parts.append("(created_at, id) > (%s, %s)")
            params.extend([after.t, after.id])

        where_sql = f"WHERE {' AND '.join(where_parts)}" if where_parts else ""
        params.append(limit + 1)

        with self._pool.connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    f"SELECT id, dish_id, quantity, total_naira, status, created_at "
                    f"FROM orders {where_sql} "
                    "ORDER BY created_at ASC, id ASC LIMIT %s",
                    params,
                )
                rows = cur.fetchall()

        has_more = len(rows) > limit
        items = rows[:limit]
        last = items[-1] if items else None
        next_cursor = (
            Cursor(t=last["created_at"].isoformat(), id=last["id"])
            if has_more and last is not None
            else None
        )
        return items, next_cursor
```

The trick in that last part: we ask for **one more** than the limit. If 21 rows come back for a limit of 20, we know there's another page without a second count query, we send back 20, and the 20th becomes the next bookmark. If 20 or fewer come back, this was the last page and `next_cursor` is `None`.

The route (staff-only, like the summary):

```python
    @orders_bp.get("")
    @kitchen_only
    def list_orders():
        query = parse_query(ListOrdersQuery)
        after = decode_cursor(query.cursor) if query.cursor else None
        items, next_cursor = orders_service.list_oldest_first(
            query.status, query.limit, after
        )
        return ok(
            items,
            meta={
                "limit": query.limit,
                "nextCursor": encode_cursor(next_cursor) if next_cursor else None,
            },
        )
```

```bash
curl -s -H "X-Staff-Key: jollof123" "http://127.0.0.1:5000/orders?status=pending&limit=2"
# { "data": [ ...2 orders... ], "meta": { "limit": 2, "nextCursor": "eyJ0IjoiMjAy..." } }

curl -s -H "X-Staff-Key: jollof123" "http://127.0.0.1:5000/orders?status=pending&limit=2&cursor=eyJ0IjoiMjAy..."
```

There's no `total` and no "jump to page 9". That's the trade: cursors give you correct, fast "next, next, next", which is exactly what a kitchen screen or an infinite-scroll feed needs. Offset gives you "page 9 of 12", which suits a menu that rarely changes.

## Step 3: indexes, so it stays fast
<!-- bite: 16453121-254d-4caf-83f9-517485534ffb -->

A filter or sort with no index makes Postgres read the whole table. At 50 rows you won't notice. At 500,000 you will. `migrations/004_listing_indexes.sql` — the next number in the sequence (after `003` from Data with PostgreSQL 1's practice, if you did it; the runner applies whatever files are present, in name order):

```sql
-- Store order times to the millisecond, so a cursor can hold them exactly (see below).
ALTER TABLE orders ALTER COLUMN created_at TYPE timestamptz(3);

CREATE INDEX orders_status_created_id_idx ON orders (status, created_at, id);
CREATE INDEX dishes_price_idx ON dishes (price_naira);
```

Why that `ALTER`? Here's a bug that would have bitten the JavaScript sibling subject. Postgres stores times to the **microsecond** (`12:00:00.123456`). A JavaScript `Date`, and so `toISOString()`, only keeps **milliseconds** (`12:00:00.123`). The bookmark would hold a time slightly *earlier* than the real row, so `(created_at, id) > (bookmark)` would be true for the last order of the page itself, and every page would start by repeating it. `timestamptz(3)` tells Postgres to keep only milliseconds, so the database and the cursor hold exactly the same value. A bookmark must be exact, or it isn't a bookmark.

In *this* subject the Python side is lossless either way — `datetime.isoformat()` keeps microseconds, and `last["created_at"]` arrives from psycopg as a full-precision `datetime` — so the repeat bug cannot arise from our own cursor code. The column is still aligned to milliseconds, deliberately: a bookmark produced or consumed by a millisecond-precision client (a browser, the phone app) then holds exactly what the column holds, whichever side rounds. Precision is a contract between the column and *every* cursor writer, not just ours.

The orders index matches the kitchen's query exactly: filter by `status`, then walk in `created_at, id` order from the bookmark. Postgres can jump straight to the bookmark and read the next 21 entries. [[databases/index|Databases]] explains how indexes work inside.

(The `ILIKE '%egusi%'` search can't use an ordinary index, because the match can start anywhere in the name. For a menu of 50 dishes that's fine. For a big catalogue you'd add Postgres's `pg_trgm` extension and a trigram index, or use full-text search. That's the moment to look it up, not before.)

## The Python in this lesson
<!-- bite: f223626b-b7a6-455b-a5d4-779798bd2e8a -->

1. **`base64.urlsafe_b64encode(raw).decode()`**: Bytes to URL-safe text. `urlsafe` uses `-` and `_` instead of `+` and `/`, so the cursor survives query strings untouched. Decoding reverses it; garbage in raises, which `decode_cursor` converts to the 400.
2. **`Cursor.model_validate(data)`**: The tampered-cursor guard. Base64 decodes anything; the model admits only `{"t": str, "id": int}` shapes. `id` as a lax int also refuses `"482"`-as-string forgery? No — lax mode coerces it, which is fine: the shape is honest either way. What it refuses is missing/wrong-typed fields.
3. **`params.extend([after.t, after.id])` with `after.t` as text**: psycopg sends the ISO string and Postgres casts it to `timestamptz` for the comparison — lossless at microsecond precision, and after migration 004 the column itself is millisecond-exact.
4. **`rows[:limit]` with `limit + 1` fetched**: The extra row is the has-next-page signal, dropped before responding. No `count(*)` query, no second round trip.
5. **`last["created_at"].isoformat()`**: The row's `datetime` (psycopg-built) rendered losslessly. `isoformat()` emits microseconds when they're nonzero, nothing when they're zero — both exact.

## Your project so far
<!-- bite: 94f2ddd1-b1af-4ce9-a07b-bffd2cd3cfd1 -->

```text
mama-put/
├── migrations/
│   ├── 001_create_dishes.sql
│   ├── 002_create_orders.sql
│   ├── 003_add_dish_description.sql   ← from Data with PostgreSQL 1's practice
│   └── 004_listing_indexes.sql        ← NEW: millisecond order times, and indexes for the kitchen list and price filter
└── app/
    ├── menu/                        (unchanged from Listing 1)
    ├── orders/
    │   ├── schemas.py               ← ListOrdersQuery: status, limit, cursor
    │   ├── pg_repository.py       ← list_oldest_first(): keyset query, limit + 1
    │   ├── service.py
    │   └── routes.py              ← GET / (kitchen only) returns { data, meta: { nextCursor } }
    └── shared/
        └── cursor.py              ← NEW: encode_cursor, decode_cursor (base64url + door model)
```

## Common mistakes
<!-- bite: 4ae0b4cf-277d-4ea2-819e-7a87e4459169 -->

1. **Offset pagination on a list that changes all the time.** Items get skipped or repeated. Use a cursor.
2. **Cursors that leak or can be forged into something harmful.** Decode and validate them like any other input — a bookmark is still user-supplied text.
3. **A cursor less precise than the column.** Microseconds in the database, milliseconds in the cursor, and every page repeats its last item. Make them match (migration 004) — for *every* client that writes cursors, not just yours.
4. **Filters with no index.** Fast on your laptop, slow in production. Add the index with the filter.

## Check your understanding
<!-- bite: e43d6876-bfc5-4c35-b660-dbe18fd8904f -->

Try each one before you open the answer.

1. <!-- q: open id="b7c4baee" -->
   Why does the kitchen use a cursor while the menu uses page numbers?

   <details><summary>Answer</summary>

   Orders change all the time (new ones arrive, old ones are marked ready), so page numbers would skip or repeat orders. A cursor marks a real position in the list. The menu rarely changes, and customers like "page 2 of 3".

   </details>

2. <!-- q: mcq id="369d3a57" -->
   Why does `list_oldest_first` fetch `limit + 1` rows?

   - [x] To know whether there's a next page without running a count
   - [ ] To make up for a row Postgres might lose
   - [ ] So the first row can be the cursor
   - [ ] Because LIMIT starts counting at zero

   <details><summary>Answer</summary>

   If the extra row exists, there's another page; we drop it and use the last kept order as the bookmark. No count query needed.

   </details>

3. <!-- q: exact id="f0beede5" answer="22" -->
   The kitchen has pending orders 1 to 45, oldest first, 20 per page. The cook loads page 1 (orders 1-20). Then order 7 is marked ready. With offset pagination (skip 20, take 20), which order is first on page 2?

   <details><summary>Answer</summary>

   Order 22. With order 7 gone, order 21 moved up into the first twenty, which the cook has already seen, so it's skipped.

   </details>

4. <!-- q: exact id="b0eb53cc" answer="21" -->
   Same kitchen, but with a cursor: page 2 asks for orders after order 20. Which order comes first?

   <details><summary>Answer</summary>

   Order 21. The bookmark is a real position, so removing order 7 behind it changes nothing.

   </details>

5. <!-- q: mcq id="93dfa341" -->
   Postgres stores `created_at` to the microsecond. A client writes cursors at millisecond precision. What goes wrong, and why does migration 004 fix it for everyone?

   - [x] The bookmark is slightly earlier than the real row, so `(created_at, id) > bookmark` is true for the last order of the page itself — every page repeats it. `timestamptz(3)` makes the column hold exactly what such a cursor holds
   - [ ] Every page skips one order
   - [ ] The cursor fails to decode
   - [ ] Nothing; a millisecond is close enough

   <details><summary>Answer</summary>

   Python's own cursor is lossless (`datetime.isoformat()` keeps microseconds), so our server cannot mint the truncated bookmark — but a millisecond client can. Aligning the column to milliseconds makes the value every cursor can hold exact, whichever side writes it.

   </details>

6. <!-- q: gap id="84babc79" answers="nextCursor" -->
   In the orders list response, the bookmark for the next page travels in `meta` under the name ___.

   <details><summary>Answer</summary>

   `nextCursor` (or `null` on the last page). The client passes it back verbatim as the `cursor` query parameter; it never needs to know what's inside.

   </details>

## Practice
<!-- bite: 46a721e7-fa57-43d5-bad4-6a2841ace27a -->

1. Give `GET /orders` a `sort` parameter that allows only `created_at` and `-created_at` (newest first for the "recent orders" screen). With `-created_at`, the cursor condition must flip to `<`. Make both directions work.
2. Add `fields` to `GET /orders`, using the same `pick` helper from Listing 1.

**Done when** paging through pending orders newest first, while marking some of them ready in another terminal, never skips or repeats an order; and `fields=id,status` works on orders.

## Before moving on
<!-- bite: 7b68f63c-5a03-43c9-9a07-ffb0f6f8da7e -->

Mama Put's lists are now fast, safe and predictable: pages for the menu, bookmarks for the kitchen, and filters, search, sorting and field selection that the client controls but can never turn into SQL.

But "fast with the right index" is a promise made at 40 orders. Nobody has seen the index work, or what happens without it.

**Next:** [[backend/frameworks/flask/03-designing-the-api-properly/019-indexes-and-query-plans-1|Indexes and Query Plans 1: Reading Mama Put's Plans]]. Half a million test orders, and Postgres's own account of how it answers the kitchen.

## Related
<!-- bite: 2c4bbbd5-5434-4d37-b5dc-55390335bcbe -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — designing resources and their query parameters
- [[backend/frameworks/flask/03-designing-the-api-properly/017-listing-1|Previous: Pagination, Filtering, Searching, Sorting and Field Selection 1]]
- [[databases/index|Databases]] — indexes, and why keyset pagination is fast

## About this lesson
<!-- bite: 89853e88-5b12-49ef-a1ab-fffa035e1e59 -->

- **Not run yet:** written from [[backend/frameworks/express/03-designing-the-api-properly/018-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2]] in Flask idiom (base64url cursors validated by a pydantic model, psycopg keyset query, Python-microsecond precision named honestly against the JavaScript-truncation bug), and not run as a whole. Verified in scratch while writing on a scratch Postgres: cursor walks with no skip/repeat while an earlier order leaves the pending set, `limit + 1` end detection, tampered-cursor 400s, and migration 004's index shaping the kitchen query. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official run queued in LIVE-RUNS).
- **Level:** Intermediate. Lesson 18, part 2 of 2 on listing, in [[backend/frameworks/flask/index|Flask]]. Covers where offset pagination breaks, keyset (cursor) pagination with opaque validated cursors and `limit + 1`, matching cursor precision to the column for every client, and indexes for the kitchen list.
