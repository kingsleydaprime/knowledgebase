---
id: 29c8dabe-ca7f-4307-9b21-4a7128798655
---

# Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen

**Cursor pagination, also called keyset pagination, is getting a list in pages where each page starts after the last item you saw.**

## Before you start
<!-- bite: 65655cfe-2859-4f67-bca5-6df9fe49bbbb -->

You should have `QueryReader` and `SqlParts` from [[backend/frameworks/drogon/03-designing-the-api-properly/020-listing-1|020 — Pagination, Filtering, Searching, Sorting and Field Selection 1]], and the `KitchenOnly` filter from [[backend/frameworks/drogon/02-the-core-backend/018-transactions-and-isolation-1|018 — Transactions and Isolation 1]].

After this lesson you will be able to:

1. Show how page numbers skip rows when a list changes.
2. Page through a changing list with a cursor.
3. Know whether there's a next page without counting.
4. Add an index that matches the query.

## What cursor pagination is
<!-- bite: 90eda7e3-34fb-4ca7-8d85-312edaaa7441 -->

The menu now comes in numbered pages. The kitchen needs a list too: pending orders, oldest first. It's the busiest list in the app, and it changes while the cook is reading it.

A page number means "skip the first $20$". But the first $20$ of **what**? By the time the cook taps "next", some of those orders are cooked and gone, and everything behind them has moved up.

So we stop counting. Each page comes with a small piece of text, the **cursor**, which means "you stopped here". The client sends it back, and the next page starts right after it.

## Think of it like this
<!-- bite: a5b289ed-7407-40f9-8872-a9c156762fb4 -->

You're reading a long WhatsApp chat, and you remember where you stopped: "the message where Bola sent the address". Tomorrow you scroll to that message and carry on.

You wouldn't remember "I read 212 messages". If somebody deleted ten, you'd start in the wrong place.

**Where the picture stops working:** if Bola deletes that message, you're lost. A cursor isn't, because it holds the time and the number of the last order. "After that time" makes sense even when the order itself has gone.

## Terms used in this lesson
<!-- bite: 4d97ebf8-f4f2-4d42-89ea-903abba4e021 -->

1. **Cursor**: This is the bookmark that says which item you saw last.
2. **Opaque**: This means the client passes a value back without reading it or building its own.
3. **Base64url**: This is a way to write any text using only characters that are safe in a URL.
4. **Index**: This is a sorted structure beside a table, like the index at the back of a book, so Postgres can find rows without reading them all.
5. **Microsecond**: This is a millionth of a second, the smallest step in Postgres's clock.

## Step 1: watch a page number skip orders
<!-- bite: 58aa9a3b-b940-4866-b10d-a2051cbbee79 -->

The kitchen screen shows $5$ orders on a page. Page 1 shows orders $1$ to $5$. The cook finishes orders $2$ and $4$, so they aren't pending any more. Then he taps "next", which asks for `OFFSET 5`.

![Page 1 shows orders 1 to 5, then 2 and 4 are finished: skipping 5 starts page 2 at order 8, so 6 and 7 are never shown, and a cursor after order 5 starts at 6](../../../images/drogon4-skip.svg)

The list has moved up by two. Skipping five now skips orders $1, 3, 5, 6, 7$, so page 2 starts at order $8$. Nobody ever sees orders $6$ and $7$, and two customers wait for food that no one is cooking.

Nothing failed. Every answer was a 200. That's what makes this bug so expensive.

## Step 2: say "after this one" in SQL
<!-- bite: 80f67299-cf5a-476e-acab-f63caef2e229 -->

The kitchen sorts by time, then by id, because two orders can arrive in the same instant. So "after this one" compares both:

```sql
SELECT ... FROM orders
 WHERE status = 'pending' AND (created_at, id) > ($2, $3)
 ORDER BY created_at, id
 LIMIT 21
```

`(created_at, id) > ($2, $3)` means "a later time, or the same time and a bigger id". It's the way you'd look up a name in a register: surname first, then first name.

It doesn't matter what happened to the rows before it. They aren't counted, so they can't move anything.

The columns in the comparison and in the `ORDER BY` must be the same, in the same order. If they aren't, you'll skip rows again.

## Step 2: an exact time
<!-- bite: 65a5daa1-8ca5-4b35-941c-0b0673785f8e -->

The cursor needs the order's time, so `Order` gets one more field, `std::string createdAt`, and the store's `kColumns` gets one more column:

```cpp
const std::string kColumns =
    "id, dish_id, quantity, total_naira, status, "
    "to_char(created_at AT TIME ZONE 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS.US\"Z\"') AS placed_at";
```

That gives text such as `2026-12-22T11:06:03.123456Z`. `orderFrom` reads it as a string, and `orderJson` sends it as `createdAt`.

1. **Keep all six digits.** If you cut the time to seconds, the order you stopped at is "after" the cursor again, and every page starts by repeating one.
2. **Don't call it `created_at`.** In `ORDER BY`, Postgres uses the name from the `SELECT` first. It would sort the text, and the index we're about to add couldn't help.

## Step 3: pack the cursor
<!-- bite: 60406fa2-e2a4-4c47-928d-8a43857921aa -->

The client shouldn't care what's inside, so `src/shared/Cursor.h` packs both values into one piece of text:

```cpp
struct Cursor
{
    std::string time;
    std::string id;
};

inline std::string packCursor(const std::string &time, int64_t id)
{
    return drogon::utils::base64EncodeUnpadded(time + "|" + std::to_string(id), true);
}

inline std::optional<Cursor> unpackCursor(const std::string &text)
{
    const std::string plain = drogon::utils::base64Decode(text);
    const size_t bar = plain.find('|');
    if (bar == std::string::npos) return std::nullopt;
    return Cursor{plain.substr(0, bar), plain.substr(bar + 1)};
}
```

The `true` asks for the URL-safe alphabet. It isn't a secret: anyone can unpack it.

## Step 3: a cursor someone has changed
<!-- bite: 7b8488d0-10d9-42a6-a373-8fb9012cc6fd -->

Drogon's `base64Decode` never complains. It skips any character it doesn't know and gives you what's left. So a damaged cursor can still unpack into a "time" that isn't a time.

You could check every digit yourself. But Postgres already knows exactly what a time and a `bigint` look like, so let it do the checking:

```cpp
catch (const drogon::orm::DataException &)
{
    throw shared::AppError(shared::ErrorKind::Invalid, "bad-cursor",
                           "That cursor isn't valid. Start again from the first page.");
}
```

Put that error in `Errors.h` as `badCursor()`. Postgres gives every "this value makes no sense" error a code that starts with `22`, and Drogon turns all of those into a `DataException`. The other values in this query were checked by our own code, so the cursor is the only one that can cause it.

## Step 4: the store
<!-- bite: 8d26ecdd-aea5-4b4a-ad68-e1d26ea8415b -->

```cpp
drogon::Task<std::vector<Order>> PostgresOrdersStore::find(OrderQuery query)
{
    shared::SqlParts parts;
    if (!query.status.empty())
        parts.conditions.push_back("status = " + parts.add(query.status));
    if (query.after) {
        const auto time = parts.add(query.after->time), id = parts.add(query.after->id);
        parts.conditions.push_back("(created_at, id) > (" + time + "::timestamptz, " + id + "::bigint)");
    }
    const std::string where = parts.where(), limit = parts.add(std::to_string(query.limit + 1));
    try {
        std::vector<Order> orders;
        for (const auto &row : co_await shared::db()->execSqlCoro(
                 "SELECT " + kColumns + " FROM orders" + where + " ORDER BY created_at, id LIMIT " + limit,
                 std::as_const(parts.values)))
            orders.push_back(orderFrom(row));
        co_return orders;
    }
    catch (const drogon::orm::DataException &) { throw shared::badCursor(); }
}
```

Look at the limit: it's **one more** than the page needs.

## Step 4: one extra row answers the question
<!-- bite: ec9c35ae-257f-42b9-9869-276b3bdbb883 -->

How does the client know there's another page? Counting every order for each screen would be slow. The extra row tells us for free:

```cpp
auto orders = co_await ordersService().find(query);
Json::Value json;
json["meta"]["limit"] = query.limit;
if (orders.size() > static_cast<size_t>(query.limit))
{
    orders.resize(query.limit);  // the extra row was only a question
    json["meta"]["nextCursor"] = shared::packCursor(orders.back().createdAt, orders.back().id);
}
json["data"] = shared::orderListJson(orders);
callback(drogon::HttpResponse::newHttpJsonResponse(json));
```

If it came back, there's more, so we drop it and send a `nextCursor` that points at the last order we **kept**. If it didn't, this is the last page, and there's no `nextCursor`.

`std::vector::resize` needs `Order` to have default values, so give its numbers `= 0` in `Order.h`.

## Step 4: the route
<!-- bite: 947a035a-d431-4b27-9504-f355ba554edb -->

```cpp
ADD_METHOD_TO(OrdersController::listOrders, "/orders", drogon::Get, "KitchenOnly");
```

`parseOrderQuery` reads three parameters: `status` (`pending` or `ready`), `limit` ($1$ to $100$, default $20$) and `cursor` (at most $200$ characters). Then try it:

```bash
KEY="X-Staff-Key: demo-staff-key"
curl -s -H "$KEY" "localhost:8080/orders?status=pending&limit=2"
# copy nextCursor from the answer, then:
curl -s -H "$KEY" "localhost:8080/orders?status=pending&limit=2&cursor=<paste it here>"
```

The client keeps the same filters, adds the cursor, and stops when there's no `nextCursor`.

**Done when** no order appears twice, a cursor of `abc` gives a 400 with `bad-cursor`, and the API has $15 + 1 = 16$ operations.

## Step 5: an index that matches
<!-- bite: 0e7918d3-9fcb-404e-a693-474f373bdbb9 -->

Without help, Postgres reads every order ever placed to find the pending ones, then sorts them. The kitchen refreshes this screen all day. So here's `db/migrations/004_list_indexes.sql`:

```sql
-- the kitchen's list: one status, then oldest first
CREATE INDEX orders_status_created_idx ON orders (status, created_at, id);

-- "contains" searches on dish names
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX dishes_name_trgm_idx ON dishes USING gin (name gin_trgm_ops);
```

The first index is in the same order as the question: the status, then the time, then the id. Postgres goes straight to the cursor's place, reads $21$ entries, and stops.

The second one helps the menu's `q`. A normal index is like a dictionary: it can find names that **start** with "rice", but not names that contain it.

**Done when** `bash db/migrate.sh` prints `applied 004_list_indexes.sql`. How do you know they're used? That's the next lesson.

## Offset or cursor?
<!-- bite: dd56ea7c-e097-4620-989c-4da0fdb7b4b9 -->

| | Page numbers | Cursor |
|---|---|---|
| Jump to page $9$ | Yes | No |
| Show "page 2 of 12" | Yes | No |
| Correct while the list changes | No | Yes |
| Speed on a late page | Slower and slower | Always the same |
| In Mama Put | the menu | the orders |

Neither one is better. Ask whether the list changes while people read it, and whether they need to jump.

## Worked example 1: which orders are lost?
<!-- bite: ddf5ff0d-c5c6-4df0-be34-b46910f5254b -->

**What we know.** A screen shows $4$ on a page. Orders $1$ to $12$ are pending. After page 1, orders $1$, $2$ and $3$ are finished.

**Unknown.** What page 2 shows with `OFFSET 4` $= ?$

$$
\begin{aligned}
\text{still pending} &= 4, 5, 6, 7, 8, 9, 10, 11, 12 \\
\text{skipped} &= 4, 5, 6, 7 \\
\text{page 2} &= \mathbf{8, 9, 10, 11}
\end{aligned}
$$

![After orders 1, 2 and 3 are finished, skipping 4 hides orders 5, 6 and 7, and a cursor after order 4 shows 5 to 8](../../../images/drogon4-lost-orders.svg)

**In words.** The cook has seen $4$, but never sees $5$, $6$ or $7$. Three orders left the front, so three are lost. A cursor after order $4$ gives $5, 6, 7, 8$.

## Worked example 2: reading to the end
<!-- bite: 522e6e90-a196-47b8-9ce4-6451b03aa98d -->

**What we know.** $27$ orders are pending, and the limit is $10$. **Unknown.** The cursors sent $= ?$

| Page | Asked for | Came back | Shown | `nextCursor`? |
|---|---|---|---|---|
| 1 | $11$ | $11$ | $10$ | yes |
| 2 | $11$ | $11$ | $10$ | yes |
| 3 | $11$ | $7$ | $7$ | **no** |

![27 orders at 10 a page: two pages get 11 rows back and send a cursor, and the last gets 7 and sends none](../../../images/drogon4-extra-row.svg)

**In words.** Page 3 has $27 - 10 - 10 = 7$, so it's the last. That's $\mathbf{2}$ cursors.

## Worked example 3: the price of a late page
<!-- bite: 7be5798f-244f-43f7-8e91-f757235f6846 -->

**What we know.** Each page has $20$ orders, and the client wants page $500$.

**Unknown.** The rows Postgres walks through with each method $= ?$

$$
\begin{aligned}
\text{offset} &= (500 - 1) \times 20 + 20 = 9980 + 20 = \mathbf{10000} \\
\text{cursor} &= 20 + 1 = \mathbf{21}
\end{aligned}
$$

![Page 500 with an offset walks through 10000 rows, and with a cursor it reads 21](../../../images/drogon4-late-page.svg)

**In words.** `OFFSET` doesn't jump. It reads every skipped row and throws it away. The cursor starts in the right place.

## Common mistakes
<!-- bite: 9a4a27f8-9a08-441a-aae3-ecdb49b17ed2 -->

1. **Cutting the cursor's time to seconds.** The last order comes back at the top of the next page.
2. **Sorting by one thing and comparing another.** The `ORDER BY` and the comparison must match exactly.
3. **Pointing the cursor at the extra row.** That order is then skipped. Point at the last one you **show**.
4. **Changing the filters in the middle.** A cursor belongs to one question. For a new question, start again without it.
5. **Putting something private in it.** Base64 is a way of writing, not a lock.

## Check your understanding
<!-- bite: a5c6430b-faed-4471-8508-c8ef37fba245 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f7a0c5d3" -->
   A news app shows the newest stories first, with page numbers. Three new stories arrive after a reader loads page 1. What do they see on page 2?

   - [ ] Three stories are missing
   - [x] Three stories they've already read
   - [ ] An error
   - [ ] Exactly the right stories

   <details><summary>Answer</summary>

   The new stories push everything down by three, so the last three from page 1 are now at the top of page 2. When rows leave the front you miss some, and when rows arrive you see some twice.

   </details>

2. <!-- q: mcq id="20d9be4f" -->
   A page holds $15$ messages, and the query asks for $16$. All $16$ come back. What should the server do?

   - [ ] Send all $16$
   - [x] Send $15$, with a cursor pointing at the $15$th
   - [ ] Send $15$, with a cursor pointing at the $16$th
   - [ ] Send $15$ and no cursor

   <details><summary>Answer</summary>

   The extra row only proves there's more. If the cursor pointed at the $16$th, the next page would start after it, and nobody would see it.

   </details>

3. <!-- q: mcq id="8c61f3a7" -->
   A query runs `ORDER BY created_at, id` with one status. Which index lets Postgres read the rows already in order?

   - [ ] `(id, created_at, status)`
   - [ ] `(created_at)`
   - [x] `(status, created_at, id)`
   - [ ] `(status)`

   <details><summary>Answer</summary>

   It finds the one status first, and inside it the entries are already sorted by time and id.

   </details>

4. <!-- q: gap id="b5e2708d" answers="opaque" -->
   A cursor is ___: the client passes it back as it came, without reading it or building its own.

   <details><summary>Answer</summary>

   Opaque. That leaves you free to change what's inside it later.

   </details>

5. <!-- q: open id="4f90da26" -->
   Two payments are saved in the same microsecond, and a list pages through payments using only the time as its cursor. What can go wrong, and what fixes it?

   <details><summary>Answer</summary>

   If the first of the two ends a page, the next page asks for times **after** that one, so the second payment is skipped. Add the `id` to the sort and to the comparison. No two rows share an id, so every row has its own place.

   </details>

## Check your understanding: worked problems
<!-- bite: f4585988-aea8-4b02-9aff-b53a26f95043 -->

1. <!-- q: exact id="d3870b5e" answer="13" -->
   A screen shows $6$ tasks on a page. Tasks $1$ to $20$ are open. After page 1, six of the first $6$ are closed. With `OFFSET 6`, which task is first on page 2?

   <details><summary>Answer</summary>

   Tasks $7$ to $20$ are still open. Skipping six hides $7$ to $12$, so page 2 starts at $\mathbf{13}$.

   </details>

2. <!-- q: exact id="69af14c2" answer="4" -->
   A list has $92$ rows and a limit of $20$. A client follows the cursors to the end. How many times does it receive a `nextCursor`?

   <details><summary>Answer</summary>

   The pages have $20, 20, 20, 20$ and $12$. Every page but the last sends one, so $\mathbf{4}$.

   </details>

3. <!-- q: exact id="0eb7c59a" answer="2500" -->
   With `OFFSET`, how many rows does Postgres walk through to return page $50$ of a list with $50$ on each page?

   <details><summary>Answer</summary>

   It skips $49 \times 50 = 2450$, then reads $50$ more: $2450 + 50 = \mathbf{2500}$.

   </details>

4. <!-- q: exact id="a16c8df0" answer="3" -->
   A list has exactly $30$ rows and a limit of $10$. The server asks for one extra row each time. How many pages does the client load before there's no cursor?

   <details><summary>Answer</summary>

   Page 1 and page 2 get $11$ rows. Page 3 asks for $11$ and gets $10$, so there's no cursor, and no empty fourth page. That's $\mathbf{3}$.

   </details>

## Practice
<!-- bite: 8676212d-7dac-459d-968c-b92c5960e633 -->

1. **See the bug.** Write the kitchen's query with `OFFSET` in `psql`. Load page 1, mark two orders ready, then load page 2. Which orders are missing?
2. **Break the clock.** Change `SS.US` to `SS` and page through orders with `limit=1`. What happens? Put it back.
3. **Read a cursor.** Run `echo "<your cursor>" | tr '_-' '/+' | base64 -d`.

**Done when** you can name the skipped orders, you've seen the same order come back again and again, and you can read the time inside a cursor.

## Your project so far
<!-- bite: b3723899-c2e4-4f9e-96d7-d0eed8479486 -->

```text
mama-put-api/
├── db/migrations/
│   └── 004_list_indexes.sql     ← NEW: the kitchen's index, and one for searching
└── src/
    ├── shared/
    │   ├── Cursor.h             ← NEW: packCursor and unpackCursor
    │   ├── Errors.h             ← gains badCursor
    │   └── Responses.h          ← createdAt in orderJson; gains orderListJson
    └── orders/
        ├── Order.h              ← createdAt, default values, OrderQuery
        ├── OrdersStore.h        ← find in the interface
        ├── PostgresOrdersStore.*   ← placed_at in kColumns; find with a cursor
        └── OrdersService.*, OrdersController.*   ← GET /orders for the kitchen
```

Only the changed files are shown.

## Before moving on
<!-- bite: 54973e42-1450-4ec2-af08-c662c33e18c7 -->

We added two indexes and said they'd help. We never checked. With forty orders everything is fast, so you can't tell by looking. How do you find out what Postgres really does?

**Next:** [[backend/frameworks/drogon/03-designing-the-api-properly/022-indexes-and-query-plans-1|022 — Indexes and Query Plans 1: Reading Mama Put's Plans]].

## Related
<!-- bite: dfb92902-c571-4fa5-b955-b635b721b6e7 -->

- [[backend/frameworks/net-http/03-designing-the-api-properly/019-listing-3|The same step in Go]] — the same cursor, packed as JSON
- [[backend/frameworks/aspnet-core/03-designing-the-api-properly/020-listing-2|The same step in ASP.NET Core]] — a cursor that holds only the id
- [[backend/frameworks/drogon/03-designing-the-api-properly/020-listing-1|020 — Pagination, Filtering, Searching, Sorting and Field Selection 1]] — page numbers, for lists that hold still

## About this lesson
<!-- bite: 58f8ddac-0c7a-4732-a3cc-94c565ce299b -->

- **Not run yet:** written on 2026-12-22 from the Drogon 1.9.14 source (`Utilities.cc`, where `base64Decode` skips unknown characters and reads both alphabets; `PgConnection.h`, where every error code starting with 22 becomes a `DataException`). Still to check: the code compiles, no order repeats across pages, `cursor=abc` gives `bad-cursor`, and migration 004 applies. The numbers are asserted in `scripts/diagrams/drogon_batch4.py`.
- **Level:** Intermediate. Lesson 021 of [[backend/frameworks/drogon/index|Drogon]]. Covers where page numbers skip orders, cursor pagination, and indexes.
