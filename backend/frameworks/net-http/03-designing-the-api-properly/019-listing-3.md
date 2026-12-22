---
id: fb687dd8-b850-477d-86db-8b37e40b51c1
---

# Pagination, Filtering, Searching, Sorting and Field Selection 3: Cursors for the Kitchen

**Cursor pagination is paging by bookmark instead of by count.**

## Before you start
<!-- bite: d56b03c9-a9d4-45df-988a-c4f871940b7f -->

You should have the `httpx.Query` reader, `WriteList` and the `internal/listing` package from [[backend/frameworks/net-http/03-designing-the-api-properly/017-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1: Designing the Query and Checking It]] and [[backend/frameworks/net-http/03-designing-the-api-properly/018-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2: The Menu's List in SQL, Pages and Picked Fields]].

After this lesson you will be able to:

1. Explain why offset pagination skips or repeats items on a list that keeps changing.
2. Page through the kitchen's orders with a cursor, built from `(created_at, id)`.
3. Keep a cursor exact to the microsecond.
4. Add the indexes that keep the order list and the menu search fast at any size.

## What cursor pagination is
<!-- bite: 48e7bacc-0a3c-49ba-96c5-02c1a89270e1 -->

The menu pages nicely with page numbers. But the kitchen's list of pending orders changes every minute. So what happens to "page 2" when the list moves under it, and what should the kitchen use instead? **Each page comes with a cursor, a short piece of text that means "the last item you saw", and the client sends it back to ask for the items after it.** It's also called keyset pagination, because the bookmark holds the values of the sort columns (the "key") of the last item.

This is part 3 of 3. We watch page numbers lose an order, give the kitchen a cursor instead, and add the indexes that keep both lists fast.

## Where we stopped
<!-- bite: dcf9180a-0358-4568-8c9f-f352f4c94bfd -->

Parts 1 and 2 gave the menu filters, search, sorting, field selection and page numbers. The kitchen still has no list of its own: `GET /orders` doesn't exist yet, and it's about to be the busiest list in the app.

## Terms used in this lesson
<!-- bite: 71289686-fd54-40d8-8000-a9d95892ecac -->

1. **Cursor**: This is a bookmark for "the last item you saw", sent to the client with a page and sent back for the next one.
2. **Opaque**: This means the client isn't meant to read or build the value, only to pass it back as it came.
3. **Base64url**: This is a way of writing any bytes with only letters, digits, `-` and `_`, so the result is safe in a URL.
4. **Index**: This is a structure the database keeps beside a table, like the index at the back of a book, so it can find rows without reading every one.
5. **Trigram**: This is a three-letter piece of a word. "egusi" has the trigrams "egu", "gus" and "usi" (plus a few for its start and end), and a trigram index finds names by those pieces.

## Step 1: where offset pagination breaks
<!-- bite: ab81f2d7-9e0c-43eb-9f50-1fc74e2e5569 -->

Offset pagination is fine for the menu, which changes a few times a day. For the kitchen's order list, it's broken, and it's worth seeing why.

The kitchen screen shows pending orders, oldest first, 20 per page. It loads page 1 (`offset=0`): orders 1 to 20. While the cook is reading, orders 3 and 7 are marked ready, so they're no longer pending. Now the cook taps "next" (`offset=20`). The list has shifted up by two, so items 21 and 22 slid into page 1's positions. Page 2 starts at what used to be item 23. **Orders 21 and 22 were never shown.** Two customers wait forever for food nobody started.

New orders arriving cause the opposite bug when sorting newest first: items slide down, and the cook sees some twice.

The cause is that "skip 20" is counted from the top of a list that keeps moving. The fix is to stop counting, and put a finger on the last order actually seen: "orders after **this one**". That's a cursor.

## Seeing the skipped order
<!-- bite: 52fcc2e1-1a6f-4c67-862b-a72579ebc00d -->

The kitchen's pending orders, 20 to a page, with orders 3 and 7 marked ready between page 1 and page 2.

![Pending orders 1 to 40, 20 to a page: page 1 shows orders 1 to 20; orders 3 and 7 are then marked ready; with offset=20 page 2 starts at order 23, because the list moved up by two, so orders 21 and 22 are never shown; with a cursor pointing at order 20, page 2 starts at the first pending order after it, order 21, and nothing is skipped](../../../images/nh-offset-skip.svg)

## Step 2: cursor pagination for orders
<!-- bite: c6118577-019d-43de-af36-e95c231ad5f5 -->

The kitchen's list is sorted by `created_at`, then `id` (two orders can share a time). So "after this one" means: after this `(created_at, id)` pair. Postgres can compare pairs directly:

```sql
WHERE (created_at, id) > ($1, $2)
ORDER BY created_at, id
```

That reads "rows whose time is later, or the same time with a bigger id". It's exact, it doesn't care what happened to the rows before the finger, and with the right index (step 3) it's fast at any depth: Postgres jumps straight to the bookmark instead of counting.

The client shouldn't need to know what's inside the bookmark, so we pack it into one piece of text. Make `internal/listing/cursor.go`:

```go
package listing

import (
	"encoding/base64"
	"encoding/json"
	"time"
)

type Cursor struct {
	Time time.Time `json:"t"`
	ID   int64     `json:"id"`
}

func (c Cursor) Encode() string {
	b, _ := json.Marshal(c)
	return base64.RawURLEncoding.EncodeToString(b)
}

func DecodeCursor(s string) (Cursor, bool) {
	b, err := base64.RawURLEncoding.DecodeString(s)
	if err != nil {
		return Cursor{}, false
	}
	var c Cursor
	if err := json.Unmarshal(b, &c); err != nil || c.ID < 1 || c.Time.IsZero() {
		return Cursor{}, false
	}
	return c, true
}
```

## Step 2: what's inside the cursor
<!-- bite: f07ed912-ec86-4d6c-ab24-1b8b239d5c83 -->

A cursor is the JSON `{"t":"2026-11-21T12:00:00.123456Z","id":482}` in **base64url**, a way of writing any data with only letters, digits, `-` and `_`, so it's safe in a URL. It isn't secret (anyone can decode it), but it's **opaque**: clients just pass it back. A cursor that's been tampered with fails to decode or fails the checks, and becomes a 400.

## Step 2: a cursor must be exact
<!-- bite: 6ea83f81-c36e-44d4-8091-a35d7a6c5939 -->

Look at the time in that cursor: six digits after the seconds. Postgres stores time to the **microsecond**, and a bookmark must be exact, or `(created_at, id) > (bookmark)` might be true for the very order the bookmark points at, and every page would start by repeating it. Go's `time.Time` holds nanoseconds, and `encoding/json` writes times in the **RFC 3339 with nanoseconds** format, so the full value survives the trip. Here's the trap: if you ever format a cursor time yourself with `time.RFC3339` instead of `time.RFC3339Nano`, the fraction of a second is **dropped**, and you get exactly that repeating bug. Let `encoding/json` do it, or use `RFC3339Nano`.

## Step 2: the orders store
<!-- bite: 45a5aaa9-eacf-4fe0-9a47-42b37b4130bb -->

The orders store gets a list method, in `internal/orders/postgres.go`:

```go
type ListQuery struct {
	Status Status
	After  *listing.Cursor
	Limit  int
}

func (s *PostgresStore) List(ctx context.Context, q ListQuery) ([]Order, error) {
	var where []string
	var args []any
	add := func(condition string, value ...any) {
		args = append(args, value...)
		where = append(where, condition)
	}

	if q.Status != "" {
		add(fmt.Sprintf("status = $%d", len(args)+1), q.Status)
	}
	if q.After != nil {
		n := len(args)
		add(fmt.Sprintf("(created_at, id) > ($%d, $%d)", n+1, n+2), q.After.Time, q.After.ID)
	}

	sql := "SELECT " + orderColumns + " FROM orders"
	if len(where) > 0 {
		sql += " WHERE " + strings.Join(where, " AND ")
	}
	args = append(args, q.Limit+1)
	sql += fmt.Sprintf(" ORDER BY created_at, id LIMIT $%d", len(args))

	rows, err := s.pool.Query(ctx, sql, args...)
	if err != nil {
		return nil, fmt.Errorf("list orders: %w", err)
	}
	defer rows.Close()

	orders := []Order{}
	for rows.Next() {
		o, err := scanOrder(rows)
		if err != nil {
			return nil, err
		}
		orders = append(orders, o)
	}
	return orders, rows.Err()
}
```

Notice `LIMIT q.Limit+1`. We ask for **one more** than the page size. If it comes back, there's a next page, and we drop it before sending; if it doesn't, this is the last page. That's how we know whether to send a cursor, without a second query to count.

## Step 2: the orders handler
<!-- bite: 032de961-c749-4bc1-aaa0-64756e932358 -->

Add `List(ctx, ListQuery) ([]Order, error)` to the `orders.Store` interface, a pass-through `List` on the service, and the handler, in `internal/orders/handlers.go`:

```go
type cursorMeta struct {
	Limit      int    `json:"limit"`
	NextCursor string `json:"nextCursor,omitempty"`
}

func (h *Handler) list(w http.ResponseWriter, r *http.Request) error {
	q := httpx.NewQuery(r)
	lq := ListQuery{
		Status: Status(q.OneOf("status", "pending", "ready", "collected")),
		Limit:  q.Int("limit", 20, 1, 100),
	}
	if raw := q.String("cursor", 200); raw != "" {
		c, ok := listing.DecodeCursor(raw)
		if !ok {
			return apperr.New(apperr.Invalid, "bad-cursor", "The cursor is not valid. Start again from the first page.")
		}
		lq.After = &c
	}
	if err := q.Err(); err != nil {
		return err
	}

	orders, err := h.svc.List(r.Context(), lq)
	if err != nil {
		return err
	}

	meta := cursorMeta{Limit: lq.Limit}
	if len(orders) > lq.Limit {
		orders = orders[:lq.Limit]
		last := orders[len(orders)-1]
		meta.NextCursor = listing.Cursor{Time: last.CreatedAt, ID: last.ID}.Encode()
	}
	return httpx.WriteList(w, orders, meta)
}
```

And register it for the kitchen only: `mux.Handle("GET /orders", staff(httpx.HandlerFunc(h.list)))`.

## Step 2: trying the cursor
<!-- bite: 5750c479-2b9b-4972-9165-0c28bc82ccc6 -->

```bash
curl -s -H "X-Staff-Key: mama-secret" "localhost:8080/orders?status=pending&limit=2"
# {"data":[{...},{...}],"meta":{"limit":2,"nextCursor":"eyJ0IjoiMjAyNi0xMS0yMVQ..."}}

curl -s -H "X-Staff-Key: mama-secret" "localhost:8080/orders?status=pending&limit=2&cursor=eyJ0IjoiMjAyNi0xMS0yMVQ..."
```

The client keeps the same filters, adds the cursor, and repeats until there's no `nextCursor`.

## Seeing limit + 1
<!-- bite: 74c0f325-024c-4dfb-8221-018879cadaf9 -->

How the handler knows there's a next page without counting.

![With limit=2 the store asks Postgres for 3 rows. Three come back, orders 21, 22 and 23, so there is a next page: the handler keeps 21 and 22, drops 23, and sends nextCursor pointing at order 22. On the last page only 2 rows come back for a LIMIT of 3, so there is no next page and no nextCursor](../../../images/nh-limit-plus-one.svg)

## Offset or cursor?
<!-- bite: f21ef611-c02a-43ba-87a0-11206389379f -->


There's no `total` and no "jump to page 9". That's the trade: cursors give you correct, fast "next, next, next", which is exactly what a kitchen screen or an infinite-scroll feed needs. Offset gives you "page 9 of 12", which suits a menu that rarely changes. Use each where it fits.

## Step 3: indexes, so it stays fast
<!-- bite: 245242c8-2c3c-4e83-b324-af04819a74b1 -->

With 40 dishes, none of this needs an index. With 500,000 orders, `WHERE status = 'pending' ORDER BY created_at, id` makes Postgres read the whole table and sort it, for every refresh of every kitchen screen. Indexes fix that. `migrations/004_list_indexes.sql` ([[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]'s practice used `003`):

```sql
-- The kitchen's list: filter by status, then walk in (created_at, id) order.
CREATE INDEX orders_status_created_idx ON orders (status, created_at, id);

-- Any-case "contains" search on dish names.
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX dishes_name_trgm_idx ON dishes USING gin (name gin_trgm_ops);
```

## Step 3: why those columns, in that order
<!-- bite: 9bd069b6-dc56-4044-87b1-0dbc19b26e1f -->

1. **The orders index** has the columns in the same order as the query uses them: first the `status` filter, then the sort. Postgres can jump to "pending", then read in order, starting right at the cursor, and stop after 21 rows. The cost of the query no longer depends on how many orders exist.
2. **The trigram index** helps `ILIKE '%egusi%'`. A normal index can only help searches that start at the beginning of the text; a **trigram** index breaks names into three-letter pieces, so "contains" searches can use it too. `pg_trgm` is an extension that comes with Postgres; `CREATE EXTENSION` switches it on.

## Seeing the index
<!-- bite: faab3463-113c-4214-885e-dce318ec130f -->

The kitchen's query on 500,000 orders, without and with `orders_status_created_idx`.

![WHERE status = 'pending' ORDER BY created_at, id LIMIT 21 on 500,000 orders: without an index Postgres reads all 500,000 rows, keeps the 500 pending ones and sorts them, on every refresh; with the index on (status, created_at, id) it jumps to the pending entries, already in order, starts at the cursor and stops after 21 rows](../../../images/nh-status-index.svg)

## Step 3: checking Postgres uses them
<!-- bite: acf4a5b2-64ec-433a-a4b8-970e7c7b6eed -->

Run `make migrate`. To see whether Postgres uses an index, put `EXPLAIN` before a query in `psql` (`docker exec -it mama-put-db psql -U postgres mama_put`) and look for `Index Scan` instead of `Seq Scan`. With a tiny table, Postgres may still choose to read it all, because that's faster for 40 rows; it switches as the table grows.

## The Go in this lesson
<!-- bite: afc6b020-4ebd-426b-b730-df273bf551d6 -->

1. **`base64.RawURLEncoding`**: Base64 with the URL-safe alphabet (`-` and `_`) and no `=` padding at the end.
2. **`func DecodeCursor(s string) (Cursor, bool)`**: The "comma ok" shape: a value and a `bool` saying whether it worked. Used when the only failure is "not valid", so an error would say nothing more.
3. **`add := func(condition string, value ...any)`**: A variadic closure, so the cursor's condition can append two values at once.
4. **`orders[:lq.Limit]`** and **`orders[len(orders)-1]`**: A slice of the first `Limit` items, and the last item. Slicing doesn't copy; it's a view of the same items.
5. **`Status(q.OneOf(...))`**: Converts a `string` to the `Status` type, which is allowed because `Status` is built on `string`.
6. **`time.RFC3339Nano`**: The layout for times with up to nine digits after the seconds. `encoding/json` uses it for `time.Time`; `time.RFC3339` drops the fraction.

## Your project so far
<!-- bite: 0d996b8e-4a8a-45a0-b48f-d6a6817a2c60 -->

```text
mama-put/
├── migrations/
│   └── 004_list_indexes.sql     ← NEW: (status, created_at, id) and a trigram index
└── internal/
    ├── listing/
    │   └── cursor.go            ← NEW: Cursor, Encode, DecodeCursor
    └── orders/
        ├── postgres.go          ← ListQuery, List with a cursor and LIMIT n+1
        ├── service.go           ← Store.List, and a pass-through List
        └── handlers.go          ← GET /orders for the kitchen, nextCursor in meta
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: d698099c-62b9-4004-8493-bf7408a75142 -->

1. **Offset pagination on a list that changes all the time.** Items get skipped or repeated. Use a cursor.
2. **A cursor less precise than the column.** `time.RFC3339` drops fractions of a second, and every page repeats its last item. Use `RFC3339Nano`, or let `encoding/json` format it.
3. **A cursor that isn't the whole sort key.** `created_at` alone isn't unique; two orders in the same microsecond and one is skipped. Put `id` in the cursor and in the `ORDER BY`.
4. **Trusting a cursor from the client.** It's opaque, not secret. Decode it, check it, and answer 400 if it's wrong.
5. **An index in the wrong column order.** `(created_at, status)` can't help "pending, by time" nearly as well as `(status, created_at, id)`.

## Check your understanding
<!-- bite: 12f94314-6f6b-4e25-b038-2f20e6c86920 -->

Try each one before you open the answer.

1. <!-- q: open id="025b784d" -->
   The kitchen shows pending orders 20 to a page, oldest first, using `offset`. After it loads page 1 (orders 1 to 20), orders 5, 9 and 12 are marked ready. Which orders does page 2 (`offset=20`) never show?

   <details><summary>Answer</summary>

   Orders 21, 22 and 23. Three orders left the list, so everything moved up by three: 21, 22 and 23 now sit in positions 18 to 20, which page 1 already covered. Page 2 starts at order 24.

   </details>

2. <!-- q: mcq id="6ea3b3d4" -->
   With `limit=20`, why does the orders store ask Postgres for 21 rows?

   - [x] If the 21st comes back there's a next page, without a second query to count
   - [ ] Because `LIMIT` in Postgres counts from 0
   - [ ] So the cursor can point at the 21st order
   - [ ] To fill the page if one order is cancelled

   <details><summary>Answer</summary>

   The extra row is only a test. If it comes back, there's more, so the handler drops it and sends a cursor pointing at the 20th. If it doesn't, this is the last page and there's no `nextCursor`.

   </details>

3. <!-- q: open id="125ddb5d" -->
   The kitchen loads page 1 of pending orders with a cursor, then three of those orders are marked ready, then it loads page 2 with the cursor. Is anything skipped? Why?

   <details><summary>Answer</summary>

   No. The cursor says "after this `(created_at, id)`", and it doesn't matter what happened to rows before it. Page 2 starts with the first pending order after the bookmark, whatever happened above it.

   </details>

4. <!-- q: mcq id="2f4e2c40" -->
   An order was created at `12:00:00.123456`. Its cursor time is formatted with `time.RFC3339`, giving `12:00:00`. What goes wrong on the next page?

   - [x] The same order comes back first, because its real time is after the bookmark's
   - [ ] The next order is skipped
   - [ ] Postgres refuses the query
   - [ ] Nothing: Postgres rounds both times the same way

   <details><summary>Answer</summary>

   `(12:00:00.123456, id) > (12:00:00, id)` is true, so the bookmarked order is "after" its own bookmark and repeats at the top of every page. `time.RFC3339Nano`, which `encoding/json` uses, keeps the microseconds.

   </details>

5. <!-- q: gap id="158c315a" answers="(status, created_at, id)|status, created_at, id" -->
   For `WHERE status = 'pending' ORDER BY created_at, id`, the index columns should be, in order: ___.

   <details><summary>Answer</summary>

   `(status, created_at, id)`: first the column the `WHERE` matches exactly, then the sort columns in the same order as the `ORDER BY`. Postgres jumps to "pending" and reads already in order.

   </details>

## Practice
<!-- bite: 6d6f79da-7ca7-4476-9d7d-886b0db787fd -->

1. Add a `createdAfter` filter to `GET /orders`, an RFC 3339 time, so the kitchen can ask for "today's orders". Add a `Time` method to `httpx.Query` that uses `time.Parse(time.RFC3339Nano, ...)`.
2. Write a test for `listing.Cursor`: encode a cursor with a time that has microseconds (`time.Date(2026, 11, 21, 12, 0, 0, 123456000, time.UTC)`), decode it, and check the time is **equal** (`Equal`, not `==`) to the original. Then try it with `time.RFC3339` formatting in place of `encoding/json`, and watch it fail.
3. Run `EXPLAIN` on the kitchen's query in `psql` before and after `make migrate`.

**Done when** `make test` passes, and paging through 50 pending orders with `limit=7` shows each exactly once, even if you mark some ready halfway.

## Before moving on
<!-- bite: 20faa415-bf63-48a5-976f-5c1f16b7a8c1 -->

Mama Put's lists now do what each client actually needs. The menu pages by number, with a total; the busy kitchen list pages by cursor and never skips a customer; and two indexes are in place.

But are they being used? With 40 dishes and a few hundred orders, Postgres may still read every row, and you can't tell from the outside. It's time to give the database half a million orders and read its own account of what it does.

**Next:** [[backend/frameworks/net-http/03-designing-the-api-properly/020-indexes-and-query-plans-1|Indexes and Query Plans 1: Reading Mama Put's Plans]]. Half a million test orders, and Postgres's own account of how it answers the kitchen.

## Related
<!-- bite: e5cc5585-3015-4e92-847d-ad53f052996a -->

- [[backend/05-database-internals/01-indexes-1/index|Indexes 1]] — what an index is, in any framework
- [[databases/index|Databases]] — indexes and `EXPLAIN`, in depth
- [[backend/frameworks/express/03-designing-the-api-properly/018-listing-2|The same lesson in Express]]
- [[backend/frameworks/net-http/03-designing-the-api-properly/018-listing-2|Previous: Pagination, Filtering, Searching, Sorting and Field Selection 2: The Menu's List in SQL, Pages and Picked Fields]]

## About this lesson
<!-- bite: ec6c346c-4535-43b9-8e4b-d72745ed7f12 -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, pictures, quiz) without running the code again.
- **Level:** Intermediate. Lesson 19, part 3 of 3 on lists, in [[backend/frameworks/net-http/index|net/http]]. Covers why offset pagination skips orders on a changing list, cursor pagination on `(created_at, id)`, an opaque base64url cursor kept exact to the microsecond, `LIMIT n+1`, and the `(status, created_at, id)` and trigram indexes. Written for Go 1.24 or later, pgx v5 and PostgreSQL 17.
- **History:** split from the old lesson *Pagination, Filtering, Searching, Sorting and Field Selection* on 2026-12-10; brought to the standard on 2026-12-11.
