---
id: 9d7c6a51-764b-44c3-9af5-0a59ae0b645d
---

# Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen

**Cursor pagination pages a list by bookmark instead of by page number: each page carries a cursor for the last item you saw, and the next request asks for the items after it.**

## Before you start
<!-- bite: 4ccf2d2d-7e94-4806-85b1-dec6983cbe36 -->

You should have the menu's filters, sorting and offset pages from [[backend/frameworks/spring-boot/03-designing-the-api-properly/018-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1]], with `Order.createdAt` (from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]]) already readable.

After this lesson you will be able to:

1. Say exactly when offset pagination skips or repeats items.
2. Page through a busy, changing list with cursor pagination, in Spring JDBC shape.
3. Add the index that keeps the kitchen's pages fast, and match the cursor's precision to the column's.

## What cursor pagination is
<!-- bite: 4199fa8d-1da1-4ebe-8a7f-2d7e027f19cd -->

The menu pages nicely with page numbers. But the kitchen's list of pending orders changes every minute. So what happens to "page 2" when the list moves under it, and what should the kitchen use instead? The cursor says "the last item you saw", so new orders arriving at the top can't push items onto the wrong page.

This is part 2 of 2. We break offset pagination on purpose, build cursors for the kitchen's orders, and add the index that makes them fast.

## Where we stopped
<!-- bite: 01d8c886-883c-4d24-9267-544dd7b5d5f0 -->

Part 1 gave the menu page numbers, and the menu rarely changes, so they work. The kitchen screen is different: it shows pending orders, oldest first, 20 at a time, while new orders arrive and old ones are marked ready. It has no list route at all yet. This lesson adds one, with a bookmark instead of a page number.

## Terms used in this lesson
<!-- bite: e2fdd9b8-447d-4158-ad99-9ae5495b69fa -->

1. **Cursor pagination**: This is also called **keyset pagination**. Instead of a page number, each page comes with a **cursor**, a bookmark that says "the last item you saw". The next request says "items after this bookmark".
2. **Opaque**: This means the client can hold the value and pass it back without understanding or editing what is inside it.

## Step 1: where offset pagination breaks
<!-- bite: c3fc5028-a4d4-4448-87fb-24ad10a75b0c -->

Now the kitchen screen. Try it with offset pagination in your head first.

The cook opens page 1 of pending orders, oldest first: orders 1–20. While she is cooking, order 7 is marked ready, so it is no longer pending. She taps "next": page 2 is "skip 20, take 20" (`LIMIT 20 OFFSET 20`, in Listing 1's SQL). But everything after order 7 moved up one place. Order 21 is now the 20th pending order, so it sits on the first twenty, which she has already seen. **Order 21 is skipped.** Nobody cooks it. A customer waits forever.

Turn it around: new orders keep arriving, and a list sorted newest first shifts *down*, so the same order appears on two pages. Either way, page numbers on a changing list lie.

There is a second, slower problem. `OFFSET 50000` makes Postgres read and throw away 50,000 rows to give you 20. The deeper you page, the slower it gets.

## Seeing the skipped order
<!-- bite: 6b7c2ef0-883d-49e3-b2e8-22b24700d8fa -->

Here is the kitchen's list from the step above, worked through: 45 pending orders, 20 per page.

![On a changing list offset pagination skips: the cook sees pending orders 1 to 20, order 7 is marked ready, and page 2 (skip 20) starts at order 22 so order 21 is never cooked, while a cursor saying after order 20 starts at order 21.](../../../images/sb4-offset-vs-cursor.svg)

## Step 2: cursor pagination for orders
<!-- bite: d140f474-c6a1-497f-847f-cec59e1c2d63 -->

The fix: instead of "skip 20", say "after the last one I saw".

The kitchen always sorts by `created_at`, oldest first, with `id` as the tie-breaker. So there's no `sort` parameter here. The bookmark is the `created_at` and `id` of the last order on the page. The next page is "orders that come after that pair":

```sql
SELECT id, dish_id, quantity, total_naira, status, created_at FROM orders
 WHERE status = :status
   AND (created_at, id) > (:afterT, :afterId)
 ORDER BY created_at ASC, id ASC
 LIMIT :limitPlusOne
```

`(created_at, id) > (:afterT, :afterId)` compares the pair, like comparing dates first, then the id when dates are equal. No skipping, no counting. Orders marked ready behind the bookmark do not move it. New orders arrive *after* it, so they will show up when the cook gets there. And it is just as fast on page 5,000 as on page 1, with the right index (Step 3).

The client shouldn't have to care what's inside the bookmark, so we pack it into one opaque piece of text. Java has everything we need built in. `orders/OrderCursor.java`:

```java
package com.mamaput.mamaput.orders;

import java.nio.charset.StandardCharsets;
import java.time.OffsetDateTime;
import java.util.Base64;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public record OrderCursor(OffsetDateTime t, long id) {

    private static final Pattern SHAPE =
            Pattern.compile("^\\{\"t\":\"(\\d{4}-[^\"]+)\",\"id\":(\\d+)\\}$");

    public String encode() {
        String json = "{\"t\":\"" + t.toString() + "\",\"id\":" + id + "}";
        return Base64.getUrlEncoder().withoutPadding()
                .encodeToString(json.getBytes(StandardCharsets.UTF_8));
    }

    public static OrderCursor decode(String text) {
        try {
            String json = new String(Base64.getUrlDecoder().decode(text),
                    StandardCharsets.UTF_8);
            Matcher match = SHAPE.matcher(json);
            if (!match.matches()) {
                throw new BadCursorException();
            }
            long id = Long.parseLong(match.group(2));
            if (id <= 0) {
                throw new BadCursorException();
            }
            return new OrderCursor(OffsetDateTime.parse(match.group(1)), id);
        } catch (BadCursorException e) {
            throw e;
        } catch (RuntimeException e) {
            throw new BadCursorException();
        }
    }
}
```

A cursor is the JSON text `{"t":"2026-11-21T12:20:00.123456Z","id":20}` in **base64url**, a way of writing any data as letters, digits, `-` and `_` so it is safe in a URL — here `eyJ0IjoiMjAyNi0xMS0yMVQxMjoyMDowMC4xMjM0NTZaIiwiaWQiOjIwfQ`, the bookmark after order 20 in the worked example. It is not secret (anyone can decode it), but it is *opaque*: clients just pass it back. `decode` only accepts text in exactly this shape, and anything else is a `400 bad-cursor`. The `\\d{4}-` part asks for a four-digit year. Without it, a client could send the year 999999999: Java accepts that, Postgres doesn't, and the answer is a 500. The refusal is one more small exception:

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadCursorException extends ApiException {

    public BadCursorException() {
        super(ErrorKind.INVALID, "bad-cursor",
                "The cursor is not valid. Start again from the first page.");
    }
}
```

The query has three parts: a status, a page size, and the bookmark. The bookmark arrives as text and is decoded once:

```java
package com.mamaput.mamaput.orders;

public record ListOrdersQuery(String status, int limit, OrderCursor after) {

    public static ListOrdersQuery of(String status, int limit, String cursorText) {
        OrderCursor after = cursorText == null ? null : OrderCursor.decode(cursorText);
        return new ListOrdersQuery(status, limit, after);
    }
}
```

And the page the repository hands back — items, plus the next bookmark or `null`:

```java
package com.mamaput.mamaput.orders;

import java.util.List;

public record CursorPage(List<Order> items, OrderCursor next) {
}
```

`OrdersRepository` gains one method, and `OrdersService` passes it through:

```java
    CursorPage listOldestFirst(ListOrdersQuery query);
```

```java
    public CursorPage listOldestFirst(ListOrdersQuery query) {
        return ordersRepository.listOldestFirst(query);
    }
```

## Step 3: the repository, the route and the meta
<!-- bite: 852a7fe2-0a03-426f-9be9-284ae93625ac -->

In `PgOrdersRepository`, the query is built the same way as in part 1:

```java
    @Override
    public CursorPage listOldestFirst(ListOrdersQuery query) {
        Map<String, Object> params = new HashMap<>();
        List<String> where = new ArrayList<>();
        if (query.status() != null) {
            where.add("status = :status");
            params.put("status", query.status());
        }
        if (query.after() != null) {
            where.add("(created_at, id) > (:afterT, :afterId)");
            params.put("afterT", query.after().t());
            params.put("afterId", query.after().id());
        }
        String whereSql = where.isEmpty() ? "" : "WHERE " + String.join(" AND ", where);
        params.put("limitPlusOne", query.limit() + 1);

        List<Order> rows = jdbc.query(
                "SELECT " + COLUMNS + " FROM orders " + whereSql
                        + " ORDER BY created_at ASC, id ASC LIMIT :limitPlusOne",
                params,
                (rs, rowNum) -> toOrder(rs));

        boolean hasMore = rows.size() > query.limit();
        List<Order> items = hasMore ? rows.subList(0, query.limit()) : rows;
        OrderCursor next = null;
        if (hasMore) {
            Order last = items.get(items.size() - 1);
            next = new OrderCursor(last.createdAt(), last.id());
        }
        return new CursorPage(items, next);
    }
```

The trick in that last part: we ask for **one more** than the limit. If 21 rows come back for a limit of 20, we know there is another page without a second count query, we send back 20, and the 20th becomes the next bookmark. If 20 or fewer come back, this was the last page and `next` is `null`.

The in-memory version does the same in plain Java:

<details><summary>The in-memory listOldestFirst</summary>

```java
    @Override
    public synchronized CursorPage listOldestFirst(ListOrdersQuery query) {
        List<Order> rows = orders.stream()
                .filter(order -> query.status() == null || order.status().equals(query.status()))
                .filter(order -> query.after() == null || isAfter(order, query.after()))
                .sorted(Comparator.comparing(Order::createdAt).thenComparing(Order::id))
                .limit(query.limit() + 1)
                .toList();
        if (rows.size() <= query.limit()) {
            return new CursorPage(rows, null);
        }
        Order last = rows.get(query.limit() - 1);
        return new CursorPage(rows.subList(0, query.limit()), new OrderCursor(last.createdAt(), last.id()));
    }

    private static boolean isAfter(Order order, OrderCursor cursor) {
        int byTime = order.createdAt().compareTo(cursor.t());
        return byTime > 0 || (byTime == 0 && order.id() > cursor.id());
    }
```

</details>

Now the route. Add `@Validated` to the `OrdersController` class first (from `org.springframework.validation.annotation`), so that a bad `limit` gives our own `invalid-request` problem:

```java
    @GetMapping
    public Envelope<List<Order>> listOrders(
            @RequestParam(required = false)
            @Pattern(regexp = "pending|ready|collected",
                    message = "status must be pending, ready or collected") String status,
            @RequestParam(defaultValue = "20") @Min(1) @Max(100) int limit,
            @RequestParam(required = false) @Size(max = 200) String cursor) {
        ListOrdersQuery query = ListOrdersQuery.of(status, limit, cursor);
        CursorPage page = ordersService.listOldestFirst(query);
        Map<String, Object> meta = new LinkedHashMap<>();
        meta.put("limit", query.limit());
        meta.put("nextCursor", page.next() == null ? null : page.next().encode());
        return new Envelope<>(page.items(), meta);
    }
```

This `meta` holds less than the menu's. There's no `total`, because counting all the orders on every refresh costs time, and the number is old a moment later anyway. It has just two keys: the `limit`, and `nextCursor`, which is `null` on the last page. That's the trade. Cursors give you a correct and fast "next, next, next", which is what a kitchen screen needs. Page numbers give you "page 9 of 12", which suits a menu that rarely changes.

One warning: `KitchenOnlyInterceptor` lets every `GET` pass, so for now anyone can read this list. The lessons on logging in close it.

```bash
curl -s "http://localhost:8080/orders?status=pending&limit=2"
# { "data": [ ...2 orders... ], "meta": { "limit": 2, "nextCursor": "eyJ0I..." } }

curl -s "http://localhost:8080/orders?status=pending&limit=2&cursor=eyJ0I..."
curl -s "http://localhost:8080/orders?cursor=garbage"     # 400 bad-cursor
```

## Seeing cursor pages
<!-- bite: 4b80f2a4-77d0-42a9-aeac-53ce8a99638d -->

The same 45 pending orders, walked by bookmark at 20 per page. Each fetch asks for 21 rows; the last page asks for 21 and only 5 arrive, which is how the repository knows `nextCursor` is `null` without counting anything.

![Cursor pages over 45 pending orders, 20 per page: each request fetches limit plus one rows and sends 20, bookmarking the twentieth, and the last page fetches only 5 so nextCursor comes back null with no total claimed.](../../../images/sb4-cursor-pages.svg)

## Step 4: indexes, so it stays fast
<!-- bite: 07577524-8256-4739-a71f-08ae87ee12f4 -->

A filter or sort with no index makes Postgres read the whole table. At 50 rows you will not notice. At 500,000 you will — the next lesson shows it. `V003` is already taken (Data with PostgreSQL 1 added the dish description), so this is `src/main/resources/db/migration/V004__orders_listing_indexes.sql`:

```sql
CREATE INDEX orders_status_created_id_idx ON orders (status, created_at, id);
```

The index matches the kitchen's query exactly: filter by `status`, then walk in `created_at, id` order from the bookmark. Postgres can jump straight to the bookmark and read the next 21 entries.

One detail matters here: **the bookmark must be as exact as the column.** Postgres stores times down to the **microsecond** (`12:20:00.123456`). If the bookmark kept only milliseconds (`.123`), the last order of each page would look *newer* than its own bookmark, and every page would repeat it. Java's `OffsetDateTime` keeps all the microseconds, so nothing is lost.

An index like this can't help the menu's search, `ILIKE '%egusi%'`, because the match can start anywhere in the name. Indexes and Query Plans 2 comes back to that.

## The Java in this lesson
<!-- bite: 3f0816ec-b5b2-427b-b999-b2311b2dbb18 -->

1. **`Base64.getUrlEncoder().withoutPadding()`**: Writes base64 with only letters, digits, `-` and `_`, so it's safe in a URL. `getUrlDecoder()` reads it back.
2. **`Pattern` + `Matcher.matches()`**: The decoded text must match our own shape exactly before we read anything from it.
3. **`catch (BadCursorException e) { throw e; } catch (RuntimeException e)`**: Our own refusals go straight through. Every other failure (bad base64, a time that isn't a time, an id too big) becomes the same `400`.
4. **`rows.subList(0, query.limit())`**: The first `limit` rows, without the extra one.
5. **A `LinkedHashMap` for `meta`**: Keeps its keys in the order you added them, and allows a `null` value. `Map.of` doesn't.

## Your project so far
<!-- bite: 9ed6bc4b-0088-47d1-8586-9c300d995447 -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── orders/
    │   ├── OrderCursor.java          ← NEW: (t, id) bookmark, JDK Base64url encode/decode
    │   ├── BadCursorException.java   ← NEW: INVALID bad-cursor
    │   ├── ListOrdersQuery.java      ← NEW: (status, limit, after) via of(...)
    │   ├── CursorPage.java           ← NEW: (items, next)
    │   ├── OrdersRepository.java     ← + listOldestFirst(ListOrdersQuery)
    │   ├── PgOrdersRepository.java   ← named binds, fixed ORDER BY, LIMIT limit+1
    │   ├── InMemoryOrdersRepository.java ← same filtering/sorting/trimming in plain code
    │   ├── OrdersService.java        ← listOldestFirst pass-through
    │   └── OrdersController.java     ← GET / with meta { limit, nextCursor }
```

Only the changed and new files are shown, plus the migration:

```text
src/main/resources/db/migration/
└── V004__orders_listing_indexes.sql   ← NEW: (status, created_at, id)
```

Orders list now pages by bookmark. The menu keeps its page numbers — different lists, different jobs.

## Common pitfalls
<!-- bite: a093c5bf-04a4-4700-a447-d20872b158f4 -->

1. **Offset pagination on a list that changes all the time.** Items get skipped or repeated. Use a cursor.
2. **Cursors that leak or can be forged into something harmful.** Decode and validate them like any other input; a tampered cursor is a `400`, never a query.
3. **A cursor less precise than the column.** Microseconds in the database, milliseconds in the cursor, and every page repeats its last item. Make them match. In Java, `OffsetDateTime` does it for you.
4. **Filters with no index.** Fast on your laptop, slow in production. Add the index with the filter.
5. **Sending a `total` with every page of a bookmark list.** Counting costs time, and the number is soon wrong. `nextCursor: null` already says "that was the last page".
6. **Building `meta` with `Map.of` and a null.** `Map.of` throws on null values. A documented `null` needs a map that allows one.

## Check your understanding
<!-- bite: 1038fc9e-6ad9-4571-85d4-f3b7b238b851 -->

Try each one before you open the answer.

1. <!-- q: open id="e8dcdb630c52" -->
   Why does the kitchen use a cursor while the menu uses page numbers?

   <details><summary>Answer</summary>

   Orders change all the time (new ones arrive, old ones are marked ready), so page numbers would skip or repeat orders. A cursor marks a real position in the list. The menu rarely changes, and customers like "page 2 of 3".

   </details>

2. <!-- q: mcq id="a33adf6b6230" -->
   Why does `listOldestFirst` fetch `limit + 1` rows?

   - [x] To know whether there is a next page without running a count
   - [ ] To make up for a row Postgres might lose
   - [ ] So the first row can be the cursor
   - [ ] Because `LIMIT` starts counting at zero

   <details><summary>Answer</summary>

   If the extra row exists, there is another page; we drop it and use the last kept order as the bookmark. No count query needed — which is also why `meta` carries no `total`.

   </details>

3. <!-- q: exact id="462453c62496" answer="22" -->
   The kitchen has pending orders 1 to 45, oldest first, 20 per page. The cook loads page 1 (orders 1–20). Then order 7 is marked ready. With offset pagination (skip 20, take 20), which order is first on page 2?

   <details><summary>Answer</summary>

   Order 22. With order 7 gone, order 21 moved up into the first twenty, which the cook has already seen, so it is skipped.

   </details>

4. <!-- q: exact id="c2f7aab33e88" answer="21" -->
   Same kitchen, but with a cursor: page 2 asks for orders after order 20. Which order comes first?

   <details><summary>Answer</summary>

   Order 21. The bookmark is a real position, so removing order 7 behind it changes nothing.

   </details>

5. <!-- q: mcq id="f2f7dff0af1d" -->
   A client sends `GET /orders?cursor=garbage`. What happens?

   - [x] `400 bad-cursor`, from `BadCursorException`, before any SQL runs
   - [ ] `500`: the base64 decoder's exception escapes to the catch-all
   - [ ] An empty page with `nextCursor: null`
   - [ ] The first page again, silently

   <details><summary>Answer</summary>

   `decode` turns every failure — undecodable text, wrong shape, bad timestamp — into `BadCursorException`, an `INVALID` api exception the advice answers `400` with code `bad-cursor` and the sentence "Start again from the first page."

   </details>

6. <!-- q: open id="573daf02c3c4" -->
   Why does this route's `meta` have no `total`, when Listing 1's menu `meta` insists on one?

   <details><summary>Answer</summary>

   The menu gets its total from `count(*) OVER ()`, on rows it reads anyway. Here we fetch `limit + 1` rows so that we never have to count. `nextCursor: null` says where the list ends.

   </details>

## Practice
<!-- bite: 41b6d012-8b90-4833-9ae6-8b18b11b370a -->

1. Give `GET /orders` a `sort` parameter that allows only `createdAt` and `-createdAt` (newest first for the "recent orders" screen), parsed the way Listing 1 parses sorts — against an allow-list, in the query factory. With `-createdAt`, the cursor condition must flip to `<` and the order to `created_at DESC, id DESC`. Make both directions work.
2. Add `fields` to `GET /orders`, following Listing 1's field selection for orders.

**Done when** paging through pending orders newest first, while marking some of them ready in another terminal, never skips or repeats an order; and a tampered cursor still answers `400 bad-cursor` in both directions.

## Before moving on
<!-- bite: 432cf6e5-97e9-40a2-a96d-ac226fc944ea -->

Mama Put's lists are now fast, safe and predictable: pages for the menu, bookmarks for the kitchen, and filters, search, sorting and field selection that the client controls but can never turn into SQL.

But "fast with the right index" is a promise made at 40 orders. Nobody has seen the index work, or what happens without it.

**Next:** [[backend/frameworks/spring-boot/03-designing-the-api-properly/020-indexes-and-query-plans-1|Indexes and Query Plans 1: Reading Mama Put's Plans]]. Half a million test orders, and Postgres's own account of how it answers the kitchen.

## Related
<!-- bite: 76129348-62ed-4f4a-bfb0-fecaeebb8086 -->

- [[backend/frameworks/spring-boot/03-designing-the-api-properly/018-listing-1|Previous: Pagination, Filtering, Searching, Sorting and Field Selection 1]]
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — designing resources and their query parameters
- [[databases/index|Databases]] — indexes, and why keyset pagination is fast

## About this lesson
<!-- bite: 4a0ba320-b5f9-4d71-8c39-83e7fecf01ba -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. With 45 pending orders and order 7 marked ready after page 1, `OFFSET 20` started at order 22 and the cursor page started at 21. The last page held 5 orders and a `null` cursor. 45 orders with exactly the same time still came back once each, in order. Then two things were changed on purpose. Comparing only `created_at` lost 38 of those 45 orders, and dropping the four-digit year check turned a bad cursor into a 500. Not run: the practice tasks, and the in-memory version, which was only compiled.
- **Level:** Intermediate. Lesson 19, part 2 of 2 on listing, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers where offset pagination breaks on a changing list, keyset (cursor) pagination with an opaque JDK-encoded bookmark and `limit + 1`, a `meta` with no total, matching cursor precision to the column, and the kitchen index.
