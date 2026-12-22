---
id: 73f68c57-20e7-4486-b238-0a15c3c9b1db
---

# Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen

**Cursor pagination pages a list by bookmark instead of by page number: each page comes with a cursor that says "the last item you saw", and the next request asks for the items after it.**

## Before you start
<!-- bite: a7664a04-154b-4c36-a4d4-52d907e5efe8 -->

You should have the menu's filters, sorting and offset pages from [[backend/frameworks/fastapi/03-designing-the-api-properly/017-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1]].

After this lesson you will be able to:

1. Say exactly when offset pagination skips or repeats items.
2. Page through a busy, changing list with cursor pagination.
3. Add the index that keeps the kitchen list fast, and match the cursor's precision to the column's.

## What cursor pagination is
<!-- bite: cb3d0d63-f8e9-42f2-babf-d1739b1352b6 -->

The menu pages nicely with page numbers. But the kitchen's list of pending orders changes every minute. So what happens to "page 2" when the list moves under it, and what should the kitchen use instead?

This is part 2 of 2. We break offset pagination on purpose, build cursors for the kitchen's orders, and add the index that makes them fast.

## Where we stopped
<!-- bite: da44aa85-578e-427b-90d1-e0a22edc2b8b -->

Part 1 gave the menu page numbers, and the menu rarely changes, so they work. The kitchen screen is different: it shows pending orders, oldest first, 20 at a time, while new orders arrive and old ones are marked ready.

## Terms used in this lesson
<!-- bite: d66f3026-7ee7-4afb-b774-1e10fd44311a -->

1. **Cursor pagination**: This is also called **keyset pagination**. Instead of a page number, each page comes with a **cursor**, a bookmark that says "the last item you saw". The next request says "items after this bookmark".
2. **Keyset**: This is the pair of values the bookmark holds — here `(created_at, id)` — compared as a pair in SQL: an item is "after" the bookmark when its pair is greater. Dates first, then the id when dates tie.

## Step 1: where offset pagination breaks
<!-- bite: 6534ff94-1937-4df9-9a4d-adb7f664deea -->

Now the kitchen screen. Try it with offset pagination in your head first.

The cook opens page 1 of pending orders, oldest first: orders 1–20. While she's cooking, order 7 is marked ready, so it's no longer pending. She taps "next": page 2 is "skip 20, take 20". But everything after order 7 moved up one place. Order 21 is now the 20th pending order, so it sits on page 1, which she's already seen. **Order 21 is skipped.** Nobody cooks it. A customer waits forever.

Turn it around: new orders keep arriving, and a list sorted newest first shifts *down*, so the same order appears on two pages. Either way, page numbers on a changing list lie.

There's a second, slower problem. `OFFSET 50000` makes Postgres read and throw away 50,000 rows to give you 20. The deeper you page, the slower it gets.

## Seeing the skipped order
<!-- bite: cc46eb5b-54a4-46f7-ba01-b454facdf56b -->

Here is the kitchen's list from the step above, worked through: 45 pending orders, 20 per page.

![On a changing list offset skips: the cook sees pending orders 1 to 20, order 7 is marked ready, page 2 (skip 20) starts at order 22 so order 21 is never cooked, while a cursor saying after order 20 starts at 21](../../../images/fa-offset-vs-cursor.svg)

## Step 2: cursor pagination for orders
<!-- bite: 4cf38954-6ceb-46a6-8793-7439af704ccb -->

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

The client shouldn't have to care what's inside the bookmark, so we pack it into one opaque piece of text. `app/shared/cursor.py`:

```python
import base64
import binascii
import json
from datetime import datetime

from pydantic import BaseModel, ValidationError

from app.shared.errors import AppError


class Cursor(BaseModel):
    t: datetime
    id: int


def encode_cursor(cursor: Cursor) -> str:
    raw = json.dumps(
        {"t": cursor.t.isoformat(), "id": cursor.id}, separators=(",", ":")
    ).encode()
    return base64.urlsafe_b64encode(raw).decode()


def decode_cursor(text: str) -> Cursor:
    try:
        padded = text + "=" * (-len(text) % 4)
        data = json.loads(base64.urlsafe_b64decode(padded.encode()).decode())
        return Cursor.model_validate(data)
    except (binascii.Error, ValueError, ValidationError):
        raise AppError(
            "rule_broken",
            "bad-cursor",
            "The cursor is not valid. Start again from the first page.",
        )
```

A cursor is the JSON `{"t":"2026-11-21T12:00:00+00:00","id":20}` in **base64url**, a way of writing any data as URL-safe text. It isn't secret (anyone can decode it), but it's *opaque*: clients just pass it back. And because it's decoded through the `Cursor` model, a tampered cursor is a clean refusal: our 422 problem with code `bad-cursor` (door-adjacent, in this API's 422-for-input-failures dialect — there is no `invalid` kind, as Errors 1 pinned). Note the timestamp is the one Python hands back from asyncpg, microseconds and timezone included, and `isoformat()`/`model_validate` round-trip it exactly — more on why that matters in Step 3.

The orders query model, in `app/orders/models.py`:

```python
class ListOrdersQuery(BaseModel):
    status: OrderStatus | None = None
    limit: int = Field(20, ge=1, le=100)
    cursor: str | None = Field(default=None, max_length=200)
```

The repository method, in `app/orders/pg_repository.py` (the protocol gains `list_oldest_first`; the result is a small dataclass beside `Page` from part 1):

```python
from dataclasses import dataclass

from app.shared.cursor import Cursor


@dataclass
class CursorPage:
    items: list[Order]
    next: Cursor | None


async def list_oldest_first(
    self, status: OrderStatus | None, limit: int, after: Cursor | None
) -> CursorPage:
    where: list[str] = []
    values: list = []

    def add(value) -> str:
        values.append(value)
        return f"${len(values)}"

    if status is not None:
        where.append(f"status = {add(status)}")
    if after is not None:
        where.append(f"(created_at, id) > ({add(after.t)}, {add(after.id)})")

    where_sql = f"WHERE {' AND '.join(where)}" if where else ""
    async with self._pool.acquire() as conn:
        rows = await conn.fetch(
            f"""SELECT * FROM orders
                 {where_sql}
                ORDER BY created_at ASC, id ASC
                LIMIT {add(limit + 1)}""",
            *values,
        )

    has_more = len(rows) > limit
    items = [to_order(row) for row in rows[:limit]]
    last = items[-1] if items else None
    next_cursor = (
        Cursor(t=last.created_at, id=last.id) if has_more and last is not None else None
    )
    return CursorPage(items=items, next=next_cursor)
```

The trick in that last part: we ask for **one more** than the limit. If 21 rows come back for a limit of 20, we know there's another page without a second count query, we send back 20, and the 20th becomes the next bookmark. If 20 or fewer come back, this was the last page and `next` is `None`. The in-memory repository implements the same method in plain code (filter, sort by `(created_at, id)`, slice), so tests stay database-free. And the route, staff-keyed like the summary:

```python
@orders_router.get("", dependencies=[Depends(kitchen_only)])
async def list_orders(query: Annotated[ListOrdersQuery, Query()]):
    after = decode_cursor(query.cursor) if query.cursor else None
    page = await orders_service.list_oldest_first(query.status, query.limit, after)
    return {
        "data": page.items,
        "meta": {
            "limit": query.limit,
            "nextCursor": encode_cursor(page.next) if page.next else None,
        },
    }
```

```bash
curl -s -H "X-Staff-Key: jollof123" "http://127.0.0.1:8000/orders?status=pending&limit=2"
# { "data": [ ...2 orders... ], "meta": { "limit": 2, "nextCursor": "eyJ0IjoiMjAy..." } }

curl -s -H "X-Staff-Key: jollof123" "http://127.0.0.1:8000/orders?status=pending&limit=2&cursor=eyJ0IjoiMjAy..."
```

There's no `total` and no "jump to page 9". That's the trade: cursors give you correct, fast "next, next, next", which is exactly what a kitchen screen or an infinite-scroll feed needs. Offset gives you "page 9 of 12", which suits a menu that rarely changes.

## Step 3: indexes, so it stays fast
<!-- bite: 7d7a8c00-793c-4699-ad4e-08a761182725 -->

A filter or sort with no index makes Postgres read the whole table. At 50 rows you won't notice. At 500,000 you will. This is the one new migration in this batch — `migrations/004_listing_indexes.sql`:

```sql
CREATE INDEX orders_status_created_id_idx ON orders (status, created_at, id);
```

```bash
uv run python scripts/migrate.py
# applied 004_listing_indexes.sql
```

Why no second statement to shrink the timestamp column, where Express needed `timestamptz(3)`? That Express migration existed because JavaScript `Date` keeps only milliseconds while Postgres stores microseconds, so a JS-built bookmark was slightly earlier than the real row and every page repeated its last item. Python has no such gap: asyncpg returns `datetime` values with full microsecond precision, `isoformat()` serialises all six digits, and `Cursor.model_validate` parses them back to the same instant. The bookmark Postgres compares against is bit-for-bit the value it stored. A bookmark must be exact, or it isn't a bookmark — and here exactness comes free. (If you ever round-trip a cursor through JavaScript, this changes; the precision rule doesn't.)

The index matches the kitchen's query exactly: filter by `status`, then walk in `created_at, id` order from the bookmark. Postgres can jump straight to the bookmark and read the next 21 entries. [[databases/index|Databases]] explains how indexes work inside; [[backend/frameworks/fastapi/03-designing-the-api-properly/019-indexes-and-query-plans-1|Indexes and Query Plans 1]] makes Postgres show its working on this very table.

(The `ILIKE '%egusi%'` search from part 1 can't use an ordinary index, because the match can start anywhere in the name. For a menu of 50 dishes that's fine. For a big catalogue you'd add Postgres's `pg_trgm` extension and a trigram index, or use full-text search. That's the moment to look it up, not before.)

## The Python in this lesson
<!-- bite: 38d2b6d4-8d29-48a2-a1bd-3d6dea26393d -->

1. **`base64.urlsafe_b64encode(raw).decode()`**: Bytes to URL-safe text (`-` and `_` instead of `+` and `/`). `encode()` on the JSON string makes the bytes; `decode()` on the base64 result makes the text the client carries.
2. **`text + "=" * (-len(text) % 4)`**: Restores base64 padding before decoding, so cursors that travelled without trailing `=` (stripped by some clients or URLs) still decode. A malformed length lands in the same refusal as any other bad cursor.
3. **`except (binascii.Error, ValueError, ValidationError)`**: One refusal for every decoding failure mode — bad base64, bad JSON (`JSONDecodeError` is a `ValueError`), wrong shape. The cursor is input; input fails as one clean domain error.
4. **`Cursor(t=last.created_at, id=last.id)`**: The bookmark is built from the item's own stored values, never from anything the client sent — which is why the precision round-trip in Step 3 matters.
5. **`dataclass CursorPage`**: The repository's internal result: a page of items plus the next bookmark, mirroring part 1's `Page` but without a total (cursors don't count).
6. **`rows[:limit]` after fetching `limit + 1`**: The extra row is evidence, not data — sliced away before mapping, never sent.

## Your project so far
<!-- bite: 78ec5122-2fe6-49bd-8495-5bb0e3dcdf9f -->

```text
mama-put/
├── migrations/
│   ├── 001_create_dishes.sql
│   ├── 002_create_orders.sql
│   ├── 003_add_dish_description.sql   ← from Data with PostgreSQL 1's practice
│   └── 004_listing_indexes.sql        ← NEW: the kitchen list index (status, created_at, id)
└── app/
    ├── menu/                     ← unchanged this lesson (part 1's listing)
    ├── orders/
    │   ├── models.py             ← ListOrdersQuery (status, limit, cursor)
    │   ├── repository.py         ← CursorPage; list_oldest_first on the protocol
    │   ├── pg_repository.py      ← list_oldest_first(): keyset query, limit + 1
    │   ├── service.py            ← list_oldest_first pass-through
    │   └── routes.py             ← GET / (staff) returns { data, meta: { limit, nextCursor } }
    └── shared/
        ├── cursor.py             ← NEW: Cursor model, encode_cursor, decode_cursor
        └── pick.py · errors.py · ...
```

(From here on, folders that didn't change are shown on one line.)

## Common mistakes
<!-- bite: 477ca618-76f1-4fb5-af9f-334e09dc7d66 -->

1. **Offset pagination on a list that changes all the time.** Items get skipped or repeated. Use a cursor.
2. **Cursors that leak or can be forged into something harmful.** Decode and validate them like any other input; ours raises `bad-cursor` on anything malformed.
3. **A cursor less precise than the column.** Microseconds in the database, a rounded time in the cursor, and every page repeats its last item. In Python the full `datetime` round-trips — keep it that way, and never rebuild a cursor from a formatted string.
4. **Filters with no index.** Fast on your laptop, slow in production. Add the index with the filter — `004` with the query, not after the incident.

## Check your understanding
<!-- bite: 7282d4be-46a9-411b-81b6-e474ef0a9ce1 -->

Try each one before you open the answer.

1. <!-- q: open id="9dad1686" -->
   Why does the kitchen use a cursor while the menu uses page numbers?

   <details><summary>Answer</summary>

   Orders change all the time (new ones arrive, old ones are marked ready), so page numbers would skip or repeat orders. A cursor marks a real position in the list. The menu rarely changes, and customers like "page 2 of 3".

   </details>

2. <!-- q: mcq id="abf74a50" -->
   Why does `list_oldest_first` fetch `limit + 1` rows?

   - [x] To know whether there's a next page without running a count
   - [ ] To make up for a row Postgres might lose
   - [ ] So the first row can be the cursor
   - [ ] Because LIMIT starts counting at zero

   <details><summary>Answer</summary>

   If the extra row exists, there's another page; we drop it and use the last kept order as the bookmark. No count query needed.

   </details>

3. <!-- q: exact id="cec6f62e" answer="22" -->
   The kitchen has pending orders 1 to 45, oldest first, 20 per page. The cook loads page 1 (orders 1-20). Then order 7 is marked ready. With offset pagination (skip 20, take 20), which order is first on page 2?

   <details><summary>Answer</summary>

   Order 22. With order 7 gone, order 21 moved up into the first twenty, which the cook has already seen, so it's skipped.

   </details>

4. <!-- q: exact id="1c9a5278" answer="21" -->
   Same kitchen, but with a cursor: page 2 asks for orders after order 20. Which order comes first?

   <details><summary>Answer</summary>

   Order 21. The bookmark is a real position, so removing order 7 behind it changes nothing.

   </details>

5. <!-- q: mcq id="1ff5cbb2" -->
   A previous implementation built its cursor from a JavaScript-style millisecond timestamp, while Postgres stores microseconds. Adjusted to Python, what is still true?

   - [x] If the cursor's instant is even slightly earlier than the stored row, every page starts by repeating the last order of the page before — so the cursor must carry the full-precision `datetime`
   - [ ] Every page skips one order
   - [ ] The cursor fails to decode
   - [ ] Nothing; a millisecond is close enough

   <details><summary>Answer</summary>

   The bookmark is slightly earlier than the real row, so `(created_at, id) > bookmark` is true for the last order of the page itself. Python avoids the trap by round-tripping asyncpg's full-precision `datetime` through `isoformat()` — which is why no `timestamptz(3)` migration is needed here.

   </details>

## Practice
<!-- bite: fe9884fa-1282-4cdd-80e4-9fed8009f8e2 -->

1. Give `GET /orders` a `sort` parameter allowing only `created_at` and `-created_at` (newest first for the "recent orders" screen). With `-created_at`, the cursor condition must flip to `<` and the order to `DESC` — make both directions work, with the bookmark still built from the page's last item.
2. Add `fields` selection to `GET /orders` using the same `pick` helper and allow-list discipline as the menu (order fields: `id`, `dish_id`, `quantity`, `total_naira`, `status`, `created_at`).

**Done when** paging through pending orders newest first, while marking some of them ready in another terminal, never skips or repeats an order; and `fields=id,status` works on orders.

## Before moving on
<!-- bite: a321688c-0643-442a-bcb1-ab02dfece6be -->

Mama Put's lists are now fast, safe and predictable: pages for the menu, bookmarks for the kitchen, and filters, search, sorting and field selection that the client controls but can never turn into SQL.

But "fast with the right index" is a promise made at 40 orders. Nobody has seen the index work, or what happens without it.

**Next:** [[backend/frameworks/fastapi/03-designing-the-api-properly/019-indexes-and-query-plans-1|Indexes and Query Plans 1: Reading Mama Put's Plans]]. Half a million test orders, and Postgres's own account of how it answers the kitchen.

## Related
<!-- bite: 7b05e393-40be-418b-bac2-94a66c547842 -->

- [[backend/frameworks/fastapi/03-designing-the-api-properly/017-listing-1|Previous: Pagination, Filtering, Searching, Sorting and Field Selection 1]]
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — designing resources and their query parameters
- [[databases/index|Databases]] — indexes, and why keyset pagination is fast

## About this lesson
<!-- bite: 342f13b5-de0b-4d6f-8b3f-dedb17e5430e -->

- **Not run yet:** written from [[backend/frameworks/express/03-designing-the-api-properly/018-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2]] in FastAPI/asyncpg idiom, and not run. Two pinned differences: cursors are built with `base64.urlsafe_b64encode` over JSON carrying full-precision `datetime`s (no `timestamptz(3)` migration needed, unlike Express's millisecond `Date`), and a tampered cursor answers 422 `bad-cursor` from our `AppError` kinds. **One new migration in this batch:** `004_listing_indexes.sql` (the `(status, created_at, id)` index), applied by the lesson-011 runner. Live-check risks: cursor round-trip precision through `isoformat()`/Pydantic, tuple comparison `(created_at, id) > ($n, $m)` parameter typing in asyncpg, and `limit + 1` has-more behaviour at page boundaries.
- **Level:** Intermediate. Lesson 18, part 2 of 2 on listing, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers where offset pagination breaks, keyset (cursor) pagination with opaque cursors and `limit + 1`, matching the cursor's precision to the column, and the index for the kitchen list.
